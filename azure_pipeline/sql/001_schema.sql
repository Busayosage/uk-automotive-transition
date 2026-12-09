/* UK Automotive Transition - Azure SQL schema for the Blob -> Python -> SQL pipeline.
   Idempotent: safe to run more than once. No credentials in this file. */

IF SCHEMA_ID('etl') IS NULL EXEC('CREATE SCHEMA etl');
IF SCHEMA_ID('stg') IS NULL EXEC('CREATE SCHEMA stg');
IF SCHEMA_ID('rpt') IS NULL EXEC('CREATE SCHEMA rpt');
GO

/* One row per pipeline execution (scheduled or manual). */
IF OBJECT_ID('etl.load_run') IS NULL
CREATE TABLE etl.load_run (
    run_id          UNIQUEIDENTIFIER NOT NULL CONSTRAINT pk_load_run PRIMARY KEY,
    trigger_type    VARCHAR(20)      NOT NULL,          -- timer | manual
    started_utc     DATETIME2(0)     NOT NULL,
    finished_utc    DATETIME2(0)     NULL,
    status          VARCHAR(20)      NOT NULL,          -- running | loaded | skipped | rejected | failed | no_files
    files_seen      INT              NOT NULL DEFAULT 0,
    files_loaded    INT              NOT NULL DEFAULT 0,
    files_skipped   INT              NOT NULL DEFAULT 0,
    files_rejected  INT              NOT NULL DEFAULT 0,
    message         NVARCHAR(2000)   NULL
);

/* One row per distinct source file content ever promoted. The SHA-256 key makes re-loads idempotent. */
IF OBJECT_ID('etl.source_file') IS NULL
CREATE TABLE etl.source_file (
    sha256              CHAR(64)       NOT NULL CONSTRAINT pk_source_file PRIMARY KEY,
    blob_name           NVARCHAR(400)  NOT NULL,
    blob_last_modified  DATETIME2(0)   NULL,
    byte_size           BIGINT         NOT NULL,
    row_count           INT            NOT NULL,
    quarter_min         CHAR(7)        NOT NULL,
    quarter_max         CHAR(7)        NOT NULL,
    first_run_id        UNIQUEIDENTIFIER NOT NULL,
    promoted_utc        DATETIME2(0)   NOT NULL,
    is_current          BIT            NOT NULL
);

/* Every file decision in every run: loaded, skipped (already loaded) or rejected. */
IF OBJECT_ID('etl.file_event') IS NULL
CREATE TABLE etl.file_event (
    event_id     BIGINT IDENTITY(1,1) CONSTRAINT pk_file_event PRIMARY KEY,
    run_id       UNIQUEIDENTIFIER NOT NULL,
    blob_name    NVARCHAR(400)    NOT NULL,
    sha256       CHAR(64)         NOT NULL,
    decision     VARCHAR(20)      NOT NULL,   -- loaded | skipped_duplicate | rejected | failed
    reason       NVARCHAR(2000)   NULL,
    rows_read    INT              NULL,
    event_utc    DATETIME2(0)     NOT NULL
);

/* Reconciliation results written by each load: expected (source file) vs actual (SQL). */
IF OBJECT_ID('etl.reconciliation') IS NULL
CREATE TABLE etl.reconciliation (
    run_id      UNIQUEIDENTIFIER NOT NULL,
    check_name  VARCHAR(100)     NOT NULL,
    expected    DECIMAL(19,4)    NULL,
    actual      DECIMAL(19,4)    NULL,
    passed      BIT              NOT NULL,
    CONSTRAINT pk_reconciliation PRIMARY KEY (run_id, check_name)
);

/* Staging: rows of each run, kept apart by run_id. A run only ever deletes its own rows, so
   overlapping runs (timer + manual) cannot remove each other's staging data. */
IF OBJECT_ID('stg.first_registrations') IS NULL
CREATE TABLE stg.first_registrations (
    run_id               UNIQUEIDENTIFIER NOT NULL,
    make                 NVARCHAR(100)    NOT NULL,
    fuel                 NVARCHAR(100)    NOT NULL,
    quarter              CHAR(7)          NOT NULL,
    first_registrations  INT              NOT NULL
);

IF NOT EXISTS (SELECT 1 FROM sys.indexes WHERE name = 'ix_stg_first_registrations_run'
               AND object_id = OBJECT_ID('stg.first_registrations'))
CREATE INDEX ix_stg_first_registrations_run ON stg.first_registrations (run_id);

/* Reporting tables read by Power BI. Primary keys block duplicate facts. */
IF OBJECT_ID('rpt.first_registrations') IS NULL
CREATE TABLE rpt.first_registrations (
    make                 NVARCHAR(100) NOT NULL,
    fuel                 NVARCHAR(100) NOT NULL,
    quarter              CHAR(7)       NOT NULL,
    first_registrations  INT           NOT NULL,
    source_sha256        CHAR(64)      NOT NULL,
    run_id               UNIQUEIDENTIFIER NOT NULL,
    CONSTRAINT pk_rpt_first_registrations PRIMARY KEY (quarter, make, fuel)
);

IF OBJECT_ID('rpt.brand_fuel_quarterly') IS NULL
CREATE TABLE rpt.brand_fuel_quarterly (
    quarter        CHAR(7)       NOT NULL,
    make           NVARCHAR(100) NOT NULL,
    fuel           NVARCHAR(100) NOT NULL,
    registrations  INT           NOT NULL,
    CONSTRAINT pk_rpt_brand_fuel_quarterly PRIMARY KEY (quarter, make, fuel)
);

IF OBJECT_ID('rpt.uk_quarterly') IS NULL
CREATE TABLE rpt.uk_quarterly (
    quarter              CHAR(7)       NOT NULL CONSTRAINT pk_rpt_uk_quarterly PRIMARY KEY,
    total_registrations  INT           NOT NULL,
    bev_registrations    INT           NOT NULL,
    bev_share            FLOAT         NOT NULL
);

IF OBJECT_ID('rpt.dim_quarter') IS NULL
CREATE TABLE rpt.dim_quarter (
    quarter         CHAR(7) NOT NULL CONSTRAINT pk_rpt_dim_quarter PRIMARY KEY,
    year            INT     NOT NULL,
    quarter_number  INT     NOT NULL,
    quarter_start   DATE    NOT NULL,
    quarter_sort    INT     NOT NULL
);
GO

/* Promote one validated staging batch.

   Called inside the loader's transaction: nothing here is permanent until the loader has
   also reconciled the promoted tables and committed. If anything fails (an error here, a
   reconciliation mismatch, a lost connection) the whole transaction rolls back, the
   previous report data stays in place and no etl.source_file row is written, so the same
   file is picked up again by the next run.

   An exclusive application lock (held until the caller's transaction ends) serialises
   promotions from overlapping runs. Outcome: 'promoted' or 'already_loaded' (another run
   promoted the same content first). */
CREATE OR ALTER PROCEDURE etl.usp_promote
    @run_id             UNIQUEIDENTIFIER,
    @sha256             CHAR(64),
    @expected_rows      INT,
    @blob_name          NVARCHAR(400),
    @blob_last_modified DATETIME2(0),
    @byte_size          BIGINT,
    @quarter_min        CHAR(7),
    @quarter_max        CHAR(7)
AS
BEGIN
    SET NOCOUNT ON;
    SET XACT_ABORT ON;
    BEGIN TRANSACTION;

    DECLARE @lock INT;
    EXEC @lock = sp_getapplock @Resource = N'uk_automotive_promote', @LockMode = N'Exclusive',
                               @LockOwner = N'Transaction', @LockTimeout = 120000;
    IF @lock < 0
        THROW 51000, 'could not obtain the promotion lock within 120 seconds', 1;

    IF EXISTS (SELECT 1 FROM etl.source_file WHERE sha256 = @sha256)
    BEGIN
        DELETE FROM stg.first_registrations WHERE run_id = @run_id;
        COMMIT TRANSACTION;
        SELECT CAST('already_loaded' AS VARCHAR(20)) AS outcome;
        RETURN;
    END;

    DECLARE @staged INT = (SELECT COUNT(*) FROM stg.first_registrations WHERE run_id = @run_id);
    IF @staged <> @expected_rows
    BEGIN
        DECLARE @msg NVARCHAR(400) = CONCAT('partial staging batch: expected ', @expected_rows,
                                            ' rows for this run, found ', @staged, '; report data not replaced');
        THROW 51001, @msg, 1;
    END;

    DELETE FROM rpt.first_registrations;
    INSERT INTO rpt.first_registrations (make, fuel, quarter, first_registrations, source_sha256, run_id)
    SELECT make, fuel, quarter, first_registrations, @sha256, @run_id
    FROM stg.first_registrations WHERE run_id = @run_id;

    DELETE FROM rpt.brand_fuel_quarterly;
    INSERT INTO rpt.brand_fuel_quarterly (quarter, make, fuel, registrations)
    SELECT quarter, make, fuel, SUM(first_registrations)
    FROM stg.first_registrations WHERE run_id = @run_id
    GROUP BY quarter, make, fuel;

    DELETE FROM rpt.uk_quarterly;
    INSERT INTO rpt.uk_quarterly (quarter, total_registrations, bev_registrations, bev_share)
    SELECT quarter,
           SUM(first_registrations),
           SUM(CASE WHEN fuel = 'Battery electric' THEN first_registrations ELSE 0 END),
           CAST(SUM(CASE WHEN fuel = 'Battery electric' THEN first_registrations ELSE 0 END) AS FLOAT)
               / NULLIF(SUM(first_registrations), 0)
    FROM stg.first_registrations WHERE run_id = @run_id
    GROUP BY quarter;

    DELETE FROM rpt.dim_quarter;
    INSERT INTO rpt.dim_quarter (quarter, year, quarter_number, quarter_start, quarter_sort)
    SELECT DISTINCT quarter,
           CAST(LEFT(quarter, 4) AS INT),
           CAST(RIGHT(quarter, 1) AS INT),
           DATEFROMPARTS(CAST(LEFT(quarter, 4) AS INT), (CAST(RIGHT(quarter, 1) AS INT) - 1) * 3 + 1, 1),
           CAST(LEFT(quarter, 4) AS INT) * 10 + CAST(RIGHT(quarter, 1) AS INT)
    FROM stg.first_registrations WHERE run_id = @run_id;

    /* Recorded only together with the promoted data: a failed load leaves no row, so it stays retryable. */
    UPDATE etl.source_file SET is_current = 0 WHERE is_current = 1;
    INSERT INTO etl.source_file (sha256, blob_name, blob_last_modified, byte_size, row_count, quarter_min,
                                 quarter_max, first_run_id, promoted_utc, is_current)
    VALUES (@sha256, @blob_name, @blob_last_modified, @byte_size, @expected_rows, @quarter_min,
            @quarter_max, @run_id, SYSUTCDATETIME(), 1);

    DELETE FROM stg.first_registrations WHERE run_id = @run_id;
    COMMIT TRANSACTION;
    SELECT CAST('promoted' AS VARCHAR(20)) AS outcome;
END;
GO

/* Read-only reconciliation view used by Power BI's Validation page and the evidence export. */
CREATE OR ALTER VIEW rpt.v_pipeline_status AS
SELECT TOP (1000)
    r.run_id, r.trigger_type, r.started_utc, r.finished_utc, r.status,
    r.files_seen, r.files_loaded, r.files_skipped, r.files_rejected, r.message
FROM etl.load_run r
ORDER BY r.started_utc DESC;
GO
