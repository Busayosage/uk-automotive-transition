"""Integration tests: the real loader and SQL schema against a real SQL Server engine.

Covers the three load-safety cases:
  * failed loads stay retryable (nothing is recorded as loaded unless the data was promoted and reconciled);
  * partial CSVs are rejected before the report data is replaced;
  * overlapping runs keep their staging rows separate.

Needs:
  TEST_SQL_CONN  ODBC connection string to a SQL Server / Azure SQL instance where the test may create
                 and drop the database named in TEST_SQL_DB (default ukauto_pipeline_test).
  SOURCE_CSV     the prepared first-registrations CSV (not in the repository).
Both are skipped when not set. Blob storage is replaced by an in-memory container with the same methods.

Example (local SQL Server 2022 in Docker):
  docker run -d -e ACCEPT_EULA=Y -e MSSQL_SA_PASSWORD=... -p 1433:1433 mcr.microsoft.com/mssql/server:2022-latest
  TEST_SQL_CONN="Driver={ODBC Driver 18 for SQL Server};Server=localhost;UID=sa;PWD=...;TrustServerCertificate=yes" \
  SOURCE_CSV=.../first_registrations_all_brands_quarterly.csv python -m pytest tests -q
"""
from __future__ import annotations

import os
import re
import sys
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "function_app"))
from pipeline import loader  # noqa: E402
from pipeline.validate import sha256_bytes  # noqa: E402

pyodbc = pytest.importorskip("pyodbc")
CONN = os.environ.get("TEST_SQL_CONN")
DB = os.environ.get("TEST_SQL_DB", "ukauto_pipeline_test")
SOURCE = Path(os.environ.get("SOURCE_CSV", Path(__file__).resolve().parent / "data" / "first_registrations_all_brands_quarterly.csv"))
SCHEMA = Path(__file__).resolve().parents[1] / "sql" / "001_schema.sql"
ROWS = 24_780

pytestmark = pytest.mark.skipif(not CONN or not SOURCE.exists(), reason="TEST_SQL_CONN and SOURCE_CSV are required")


# ----------------------------------------------------------------------------- in-memory Blob container
class ResourceNotFoundError(Exception):
    pass


class _Blob:
    def __init__(self, name, last_modified):
        self.name, self.last_modified = name, last_modified


class _Download:
    def __init__(self, data):
        self._data = data

    def readall(self):
        return self._data


class _BlobClient:
    def __init__(self, container, name):
        self._c, self._name = container, name

    def upload_blob(self, data, overwrite=False):
        with self._c.lock:
            self._c.files[self._name] = (data, datetime.now(timezone.utc))


class FakeContainer:
    def __init__(self, files: dict[str, bytes]):
        self.lock = threading.Lock()
        base = datetime(2026, 12, 9, tzinfo=timezone.utc)
        self.files = {n: (d, base + timedelta(seconds=i)) for i, (n, d) in enumerate(files.items())}

    def list_blobs(self):
        with self.lock:
            return [_Blob(n, m) for n, (_, m) in self.files.items()]

    def download_blob(self, name):
        with self.lock:
            if name not in self.files:
                raise ResourceNotFoundError(name)
            return _Download(self.files[name][0])

    def get_blob_client(self, name):
        return _BlobClient(self, name)

    def delete_blob(self, name):
        with self.lock:
            if name not in self.files:
                raise ResourceNotFoundError(name)
            del self.files[name]

    def root_files(self):
        return sorted(n for n in self.files if "/" not in n)

    def quarantined(self):
        return sorted(n for n in self.files if n.startswith("quarantine/"))


# ----------------------------------------------------------------------------- database fixtures
def _connect(database=None):
    cs = CONN + (f";Database={database}" if database else "")
    return pyodbc.connect(cs, autocommit=True)


@pytest.fixture(scope="session")
def database():
    master = _connect()
    master.execute(f"IF DB_ID('{DB}') IS NOT NULL BEGIN ALTER DATABASE [{DB}] SET SINGLE_USER WITH ROLLBACK IMMEDIATE; DROP DATABASE [{DB}]; END")
    master.execute(f"CREATE DATABASE [{DB}]")
    conn = _connect(DB)
    for _ in range(2):  # applied twice: the schema script must be safe to re-run
        for batch in re.split(r"^\s*GO\s*$", SCHEMA.read_text(), flags=re.M):
            if batch.strip():
                conn.execute(batch)
    conn.close()
    yield DB
    master.execute(f"ALTER DATABASE [{DB}] SET SINGLE_USER WITH ROLLBACK IMMEDIATE; DROP DATABASE [{DB}]")
    master.close()


@pytest.fixture()
def db(database):
    conn = _connect(database)
    for t in ["etl.load_run", "etl.source_file", "etl.file_event", "etl.reconciliation", "stg.first_registrations",
              "rpt.first_registrations", "rpt.brand_fuel_quarterly", "rpt.uk_quarterly", "rpt.dim_quarter"]:
        conn.execute(f"DELETE FROM {t}")
    conn.execute("IF OBJECT_ID('rpt.trg_test_fail') IS NOT NULL DROP TRIGGER rpt.trg_test_fail")
    yield conn
    conn.execute("IF OBJECT_ID('rpt.trg_test_fail') IS NOT NULL DROP TRIGGER rpt.trg_test_fail")
    conn.close()


def new_conn():
    return _connect(DB)


def scalar(conn, sql, *args):
    return conn.execute(sql, *args).fetchone()[0]


# ----------------------------------------------------------------------------- source variants
GOOD = SOURCE.read_bytes() if SOURCE.exists() else b""


def variant(delta: int) -> bytes:
    """A valid revision of the source: one 2019 Q1 count changed (benchmarks untouched)."""
    lines = GOOD.decode("utf-8-sig").split("\n")
    make, fuel, quarter, count = lines[1].split(",")
    assert quarter == "2019 Q1"
    lines[1] = ",".join([make, fuel, quarter, str(int(count) + delta)])
    return "\n".join(lines).encode()


def report_state(conn):
    return (scalar(conn, "SELECT COUNT(*) FROM rpt.first_registrations"),
            scalar(conn, "SELECT COALESCE(SUM(CAST(first_registrations AS BIGINT)),0) FROM rpt.first_registrations"),
            scalar(conn, "SELECT MIN(source_sha256) FROM rpt.first_registrations"),
            scalar(conn, "SELECT MAX(source_sha256) FROM rpt.first_registrations"),
            scalar(conn, "SELECT COUNT(*) FROM rpt.uk_quarterly"),
            scalar(conn, "SELECT COUNT(*) FROM rpt.dim_quarter"))


def load_baseline(conn):
    c = FakeContainer({"first_registrations.csv": GOOD})
    s = loader.run("manual", container=c, conn=new_conn())
    assert s["status"] == "loaded", s
    state = report_state(conn)
    assert state[0] == ROWS and state[2] == state[3] == sha256_bytes(GOOD)
    return state


def run_expect_failure(container, **kw):
    with pytest.raises(Exception) as exc:
        loader.run("manual", container=container, conn=new_conn(), **kw)
    return exc.value


# ============================================================================= 1. failed loads stay retryable
def test_sql_error_during_promotion_is_rolled_back_and_retried(db):
    before = load_baseline(db)
    new = variant(1)
    c = FakeContainer({"revision.csv": new})
    db.execute("CREATE TRIGGER rpt.trg_test_fail ON rpt.uk_quarterly AFTER INSERT AS THROW 50999, 'simulated SQL failure during promotion', 1;")

    err = run_expect_failure(c)
    assert "simulated SQL failure" in str(err)
    assert report_state(db) == before                                   # previous report data intact
    assert scalar(db, "SELECT COUNT(*) FROM etl.source_file WHERE sha256 = ?", sha256_bytes(new)) == 0
    assert c.root_files() == ["revision.csv"]                           # file left in place
    assert scalar(db, "SELECT COUNT(*) FROM stg.first_registrations") == 0
    assert scalar(db, "SELECT TOP 1 decision FROM etl.file_event WHERE sha256 = ? ORDER BY event_id DESC", sha256_bytes(new)) == "failed"
    assert scalar(db, "SELECT TOP 1 status FROM etl.load_run ORDER BY started_utc DESC, run_id") in ("failed",)

    db.execute("DROP TRIGGER rpt.trg_test_fail")
    s = loader.run("manual", container=c, conn=new_conn())             # next run retries the same file
    assert s["status"] == "loaded" and s["files_loaded"] == 1
    st = report_state(db)
    assert st[0] == ROWS and st[2] == st[3] == sha256_bytes(new) and st[1] == before[1] + 1
    assert scalar(db, "SELECT COUNT(*) FROM etl.reconciliation WHERE run_id = ? AND passed = 1", s["run_id"]) == 12
    assert scalar(db, "SELECT COUNT(*) FROM etl.reconciliation WHERE run_id = ? AND passed = 0", s["run_id"]) == 0


def test_reconciliation_failure_is_rolled_back_and_retried(db, monkeypatch):
    before = load_baseline(db)
    new = variant(2)
    c = FakeContainer({"revision.csv": new})
    real = loader._reconcile

    def failing(cur, vr):
        checks = real(cur, vr)
        name, exp, act, _ = checks[0]
        return [(name, exp, act + 1, False)] + checks[1:]

    monkeypatch.setattr(loader, "_reconcile", failing)
    err = run_expect_failure(c)
    assert "reconciliation failed" in str(err)
    assert report_state(db) == before
    assert scalar(db, "SELECT COUNT(*) FROM etl.source_file WHERE sha256 = ?", sha256_bytes(new)) == 0
    assert scalar(db, "SELECT COUNT(*) FROM etl.reconciliation WHERE passed = 0") == 1  # failure evidence kept
    assert c.root_files() == ["revision.csv"]

    monkeypatch.setattr(loader, "_reconcile", real)
    s = loader.run("manual", container=c, conn=new_conn())
    assert s["status"] == "loaded" and report_state(db)[2] == sha256_bytes(new)


def test_crash_after_staging_is_retried(db):
    before = load_baseline(db)
    new = variant(3)
    c = FakeContainer({"revision.csv": new})

    def crash(run_id):
        raise ConnectionError("simulated host restart after staging")

    run_expect_failure(c, hooks={"after_stage": crash})
    assert report_state(db) == before
    assert scalar(db, "SELECT COUNT(*) FROM etl.source_file WHERE sha256 = ?", sha256_bytes(new)) == 0
    assert scalar(db, "SELECT COUNT(*) FROM stg.first_registrations") == 0
    s = loader.run("manual", container=c, conn=new_conn())
    assert s["status"] == "loaded" and report_state(db)[2] == sha256_bytes(new)


# ============================================================================= 2. partial CSVs are rejected
def _lines():
    return GOOD.decode("utf-8-sig").split("\n")


def _assert_rejected_unchanged(db, before, data, expect):
    c = FakeContainer({"partial.csv": data})
    s = loader.run("manual", container=c, conn=new_conn())
    assert s["status"] == "rejected" and s["files_rejected"] == 1, s
    reason = s["files"][0]["reason"]
    assert expect in reason, reason
    assert report_state(db) == before                              # report data not replaced
    assert scalar(db, "SELECT COUNT(*) FROM etl.source_file") == 1  # only the baseline
    assert c.root_files() == [] and len(c.quarantined()) == 1
    return reason


def test_partial_cut_at_line_boundary_rejected(db):
    before = load_baseline(db)
    lines = _lines()
    cut = "\n".join(lines[: int(len(lines) * 0.6)]) + "\n"
    _assert_rejected_unchanged(db, before, cut.encode(), "partial file")


def test_partial_cut_mid_line_rejected(db):
    before = load_baseline(db)
    _assert_rejected_unchanged(db, before, GOOD[:-3], "does not end with a newline")


def test_partial_cut_mid_quarter_rejected(db):
    before = load_baseline(db)
    lines = _lines()
    # Keep the header and every row up to part-way through the 2026 Q2 block of the last make.
    cut = "\n".join(lines[:-40]) + "\n"
    _assert_rejected_unchanged(db, before, cut.encode(), "partial file")


def test_missing_latest_quarter_rejected(db):
    before = load_baseline(db)
    kept = [l for l in _lines() if ",2026 Q2," not in l]
    _assert_rejected_unchanged(db, before, "\n".join(kept).encode(), "benchmark quarter 2026 Q2 is missing")


def test_file_smaller_than_current_data_rejected(db):
    """Whole makes dropped (all zero in the benchmark quarters): passes file-level rules, caught by the loader guard."""
    before = load_baseline(db)
    lines = _lines()
    totals = {}
    for l in lines[1:]:
        if l:
            m, f, q, n = l.split(",")
            if q in ("2025 Q2", "2026 Q2"):
                totals[m] = totals.get(m, 0) + int(n)
    zero_makes = sorted(m for m, t in totals.items() if t == 0)[:3]
    assert zero_makes
    kept = [l for l in lines if not l or l.split(",")[0] not in zero_makes]
    data = "\n".join(kept).encode()
    reason = _assert_rejected_unchanged(db, before, data, "smaller than the current report data")
    assert f"vs {ROWS} in the current data" in reason


def test_partial_staging_batch_is_never_promoted(db):
    before = load_baseline(db)
    conn = new_conn()
    run_id = "11111111-1111-1111-1111-111111111111"
    conn.execute("INSERT INTO stg.first_registrations (run_id, make, fuel, quarter, first_registrations) "
                 "SELECT ?, make, fuel, quarter, first_registrations FROM rpt.first_registrations "
                 "WHERE quarter <> '2026 Q2'", run_id)
    with pytest.raises(pyodbc.Error) as exc:
        conn.execute("EXEC etl.usp_promote ?, ?, ?, 'x.csv', NULL, 1, '2019 Q1', '2026 Q2'", run_id, "f" * 64, ROWS).fetchall()
    assert "partial staging batch" in str(exc.value)
    assert report_state(db) == before
    assert scalar(db, "SELECT COUNT(*) FROM etl.source_file WHERE sha256 = ?", "f" * 64) == 0
    conn.close()


# ============================================================================= 3. overlapping runs
def _run_two(c1, c2, barrier_check=None):
    barrier = threading.Barrier(2, timeout=60)
    observed, results, errors = {}, {}, {}

    def after_stage(run_id):
        observed[str(run_id)] = scalar(new_conn(), "SELECT COUNT(*) FROM stg.first_registrations WHERE run_id = ?", run_id)
        barrier.wait()                     # both runs have staged before either promotes
        if barrier_check:
            barrier_check(run_id)
        observed["total_staged_at_overlap"] = scalar(new_conn(), "SELECT COUNT(*) FROM stg.first_registrations")

    def go(name, c):
        try:
            results[name] = loader.run("manual", container=c, conn=new_conn(), hooks={"after_stage": after_stage})
        except Exception as exc:  # pragma: no cover - surfaced by the assertions
            errors[name] = exc

    threads = [threading.Thread(target=go, args=("a", c1)), threading.Thread(target=go, args=("b", c2))]
    [t.start() for t in threads]
    [t.join(180) for t in threads]
    return results, errors, observed


def test_overlapping_runs_keep_staging_separate(db):
    load_baseline(db)
    a, b = variant(4), variant(5)
    results, errors, observed = _run_two(FakeContainer({"a.csv": a}), FakeContainer({"b.csv": b}))
    assert not errors, errors
    assert {r["status"] for r in results.values()} == {"loaded"}
    # Each run saw exactly its own staged rows, and both batches coexisted.
    per_run = [v for k, v in observed.items() if k != "total_staged_at_overlap"]
    assert per_run == [ROWS, ROWS]
    assert observed["total_staged_at_overlap"] >= ROWS
    for r in results.values():
        assert scalar(db, "SELECT COUNT(*) FROM etl.reconciliation WHERE run_id = ? AND passed = 1", r["run_id"]) == 12
    st = report_state(db)
    assert st[0] == ROWS and st[2] == st[3] and st[2] in (sha256_bytes(a), sha256_bytes(b))
    assert scalar(db, "SELECT COUNT(*) FROM etl.source_file WHERE is_current = 1") == 1
    assert scalar(db, "SELECT sha256 FROM etl.source_file WHERE is_current = 1") == st[2]
    assert scalar(db, "SELECT COUNT(*) FROM stg.first_registrations") == 0


def test_overlapping_runs_with_the_same_file(db):
    load_baseline(db)
    same = variant(6)
    results, errors, observed = _run_two(FakeContainer({"x.csv": same}), FakeContainer({"x.csv": same}))
    assert not errors, errors
    decisions = sorted(r["files"][0]["decision"] for r in results.values())
    assert decisions == ["loaded", "skipped_duplicate"]
    assert scalar(db, "SELECT COUNT(*) FROM etl.source_file WHERE sha256 = ?", sha256_bytes(same)) == 1
    assert report_state(db)[2] == sha256_bytes(same)
    assert scalar(db, "SELECT COUNT(*) FROM stg.first_registrations") == 0


def test_new_run_does_not_clear_an_active_runs_staging(db):
    load_baseline(db)
    other = "22222222-2222-2222-2222-222222222222"
    db.execute("INSERT INTO etl.load_run (run_id, trigger_type, started_utc, status) VALUES (?, 'manual', SYSUTCDATETIME(), 'running')", other)
    db.execute("INSERT INTO stg.first_registrations (run_id, make, fuel, quarter, first_registrations) VALUES (?, 'X', 'Petrol', '2026 Q2', 1)", other)
    loader.run("manual", container=FakeContainer({}), conn=new_conn())  # a run that starts while `other` is active
    assert scalar(db, "SELECT COUNT(*) FROM stg.first_registrations WHERE run_id = ?", other) == 1
    db.execute("UPDATE etl.load_run SET status = 'failed' WHERE run_id = ?", other)
    loader.run("manual", container=FakeContainer({}), conn=new_conn())  # leftovers of finished runs are cleaned
    assert scalar(db, "SELECT COUNT(*) FROM stg.first_registrations WHERE run_id = ?", other) == 0
