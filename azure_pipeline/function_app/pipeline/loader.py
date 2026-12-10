"""Blob -> validation -> Azure SQL loader.

Authentication uses Microsoft Entra ID only (managed identity in Azure, `az login` locally):
no storage keys, SQL passwords or connection strings are stored in code or settings.

Settings (environment variables / Function App settings):
  STORAGE_ACCOUNT_URL   https://<account>.blob.core.windows.net
  SOURCE_CONTAINER      source
  SQL_SERVER            <server>.database.windows.net
  SQL_DATABASE          <database>
"""
from __future__ import annotations

import logging
import os
import struct
import time
import uuid
from datetime import datetime, timezone

from .validate import BENCHMARKS, validate_bytes

log = logging.getLogger("uk_automotive_pipeline")
SQL_COPT_SS_ACCESS_TOKEN = 1256
QUARANTINE_PREFIX = "quarantine/"


def _utc() -> datetime:
    return datetime.now(timezone.utc).replace(tzinfo=None, microsecond=0)


def _credential():
    from azure.identity import DefaultAzureCredential
    return DefaultAzureCredential(exclude_interactive_browser_credential=True)


def sql_connect(credential, retries: int = 6):
    """Connect with an Entra token. Retries cover serverless auto-resume (error 40613)."""
    import pyodbc
    server, database = os.environ["SQL_SERVER"], os.environ["SQL_DATABASE"]
    conn_str = (
        "Driver={ODBC Driver 18 for SQL Server};"
        f"Server=tcp:{server},1433;Database={database};"
        "Encrypt=yes;TrustServerCertificate=no;Connection Timeout=60;"
    )
    last = None
    for attempt in range(retries):
        token = credential.get_token("https://database.windows.net/.default").token.encode("utf-16-le")
        packed = struct.pack(f"<I{len(token)}s", len(token), token)
        try:
            return pyodbc.connect(conn_str, attrs_before={SQL_COPT_SS_ACCESS_TOKEN: packed})
        except pyodbc.Error as exc:  # database resuming, transient network
            last = exc
            wait = 10 * (attempt + 1)
            log.warning("SQL connect attempt %s failed (%s); retrying in %ss", attempt + 1, exc, wait)
            time.sleep(wait)
    raise last


def _reconcile(cur, vr) -> list[tuple[str, float, float, bool]]:
    """Compare the promoted SQL tables with the totals computed from the source file.

    Runs inside the promotion transaction, so it sees the new data before anyone else does.
    """
    checks = []

    def add(name, expected, actual):
        checks.append((name, float(expected), float(actual), float(expected) == float(actual)))

    cur.execute("SELECT COUNT(*), COALESCE(SUM(CAST(first_registrations AS BIGINT)),0) FROM rpt.first_registrations")
    n, total = cur.fetchone()
    add("row_count_source_vs_sql", len(vr.rows), n)
    add("registrations_total_source_vs_sql", vr.total, total)

    cur.execute("SELECT COUNT(*) FROM (SELECT quarter, make, fuel FROM rpt.first_registrations GROUP BY quarter, make, fuel HAVING COUNT(*) > 1) d")
    add("duplicate_keys_in_sql", 0, cur.fetchone()[0])

    cur.execute("SELECT quarter, total_registrations, bev_registrations FROM rpt.uk_quarterly")
    sql_q = {q.strip(): (t, b) for q, t, b in cur.fetchall()}
    mism = sum(1 for q, t in vr.quarter_totals.items() if sql_q.get(q, (None,))[0] != t)
    mism_bev = sum(1 for q in vr.quarter_totals if sql_q.get(q, (None, None))[1] != vr.quarter_bev.get(q, 0))
    add("quarter_totals_mismatches", 0, mism)
    add("quarter_bev_mismatches", 0, mism_bev)
    add("quarter_count_source_vs_sql", len(vr.quarter_totals), len(sql_q))

    cur.execute("SELECT COALESCE(SUM(CAST(registrations AS BIGINT)),0) FROM rpt.brand_fuel_quarterly")
    add("brand_fuel_total_vs_uk_total", vr.total, cur.fetchone()[0])

    cur.execute("SELECT COUNT(*) FROM rpt.dim_quarter")
    add("dim_quarter_rows", len(vr.quarter_totals), cur.fetchone()[0])

    for q, (t, b) in BENCHMARKS.items():
        actual_t, actual_b = sql_q.get(q, (-1, -1))
        add(f"benchmark_{q.replace(' ', '_')}_total", t, actual_t)
        add(f"benchmark_{q.replace(' ', '_')}_bev", b, actual_b)
    return checks


def _write_checks(cur, run_id, checks):
    for name, exp, act, ok in checks:
        cur.execute("INSERT INTO etl.reconciliation (run_id, check_name, expected, actual, passed) VALUES (?,?,?,?,?)",
                    run_id, name, exp, act, 1 if ok else 0)


def _event(cur, run_id, blob_name, sha256, decision, reason, rows):
    cur.execute("INSERT INTO etl.file_event (run_id, blob_name, sha256, decision, reason, rows_read, event_utc) "
                "VALUES (?,?,?,?,?,?,?)", run_id, blob_name, sha256, decision, (reason or "")[:2000], rows, _utc())


def _quarter_key(q: str) -> int:
    return int(q[:4]) * 4 + int(q[-1]) - 1


def _shrink_reason(cur, vr) -> str | None:
    """Reject a file that would replace the current report data with less data.

    A valid-looking but incomplete export (for example one that lost whole makes or the
    latest quarter) must not silently shrink the report. Set ALLOW_SMALLER_FILE=true for a
    deliberate one-off reload of a smaller file.
    """
    if os.environ.get("ALLOW_SMALLER_FILE", "").lower() == "true":
        return None
    cur.execute("SELECT row_count, quarter_min, quarter_max, blob_name FROM etl.source_file WHERE is_current = 1")
    cur_row = cur.fetchone()
    if not cur_row:
        return None
    rows, qmin, qmax, name = cur_row
    problems = []
    if len(vr.rows) < rows:
        problems.append(f"{len(vr.rows)} rows vs {rows} in the current data")
    if _quarter_key(vr.quarter_max) < _quarter_key(qmax.strip()):
        problems.append(f"ends at {vr.quarter_max} vs {qmax.strip()}")
    if _quarter_key(vr.quarter_min) > _quarter_key(qmin.strip()):
        problems.append(f"starts at {vr.quarter_min} vs {qmin.strip()}")
    if problems:
        return f"partial file: smaller than the current report data ({name}): " + "; ".join(problems)
    return None


def _quarantine(container, blob_name, data, run_id) -> str:
    target = f"{QUARANTINE_PREFIX}{run_id}/{blob_name}"
    container.get_blob_client(target).upload_blob(data, overwrite=True)
    try:
        container.delete_blob(blob_name)
    except Exception as exc:  # already moved by an overlapping run
        if type(exc).__name__ != "ResourceNotFoundError":
            raise
    return target


def _cleanup_staging(cur, run_id=None):
    """Delete this run's staged rows, or (run_id=None) rows left by runs that are no longer active."""
    if run_id is not None:
        cur.execute("DELETE FROM stg.first_registrations WHERE run_id = ?", run_id)
        return
    cur.execute("DELETE s FROM stg.first_registrations s LEFT JOIN etl.load_run r ON r.run_id = s.run_id "
                "WHERE r.run_id IS NULL OR r.status <> 'running' OR r.started_utc < DATEADD(hour, -2, SYSUTCDATETIME())")


def run(trigger_type: str = "timer", container=None, conn=None, hooks=None) -> dict:
    """One pipeline run. `container`, `conn` and `hooks` are for tests; Azure uses the defaults."""
    hooks = hooks or {}
    if container is None:
        from azure.storage.blob import BlobServiceClient
        credential = _credential()
        blob_service = BlobServiceClient(os.environ["STORAGE_ACCOUNT_URL"], credential=credential)
        container = blob_service.get_container_client(os.environ.get("SOURCE_CONTAINER", "source"))
    own_conn = conn is None
    if own_conn:
        conn = sql_connect(_credential())

    run_id = uuid.uuid4()
    summary = {"run_id": str(run_id), "trigger_type": trigger_type, "files": []}
    conn.autocommit = True
    cur = conn.cursor()
    cur.execute("INSERT INTO etl.load_run (run_id, trigger_type, started_utc, status) VALUES (?,?,?,'running')",
                run_id, trigger_type, _utc())
    _cleanup_staging(cur)

    seen = loaded = skipped = rejected = 0
    messages = []
    try:
        blobs = sorted((b for b in container.list_blobs() if "/" not in b.name and b.name.lower().endswith(".csv")),
                       key=lambda b: b.last_modified)
        for blob in blobs:
            seen += 1
            try:
                data = container.download_blob(blob.name).readall()
            except Exception as exc:
                if type(exc).__name__ == "ResourceNotFoundError":  # moved by an overlapping run
                    seen -= 1
                    continue
                raise
            vr = validate_bytes(data)

            cur.execute("SELECT first_run_id FROM etl.source_file WHERE sha256 = ?", vr.sha256)
            existing = cur.fetchone()
            if existing:
                skipped += 1
                _event(cur, run_id, blob.name, vr.sha256, "skipped_duplicate",
                       f"identical content already loaded by run {existing[0]}", len(vr.rows))
                summary["files"].append({"blob": blob.name, "decision": "skipped_duplicate", "sha256": vr.sha256})
                continue

            reason = vr.reason if not vr.ok else _shrink_reason(cur, vr)
            if reason:
                rejected += 1
                target = _quarantine(container, blob.name, data, run_id)
                _event(cur, run_id, blob.name, vr.sha256, "rejected", f"{reason} | moved to {target}", len(vr.rows))
                summary["files"].append({"blob": blob.name, "decision": "rejected", "reason": reason, "moved_to": target})
                messages.append(f"rejected {blob.name}")
                continue

            # 1. Stage this run's rows (tagged with run_id; other runs' rows are never touched).
            conn.autocommit = False
            cur.fast_executemany = True
            cur.executemany("INSERT INTO stg.first_registrations (run_id, make, fuel, quarter, first_registrations) VALUES (?,?,?,?,?)",
                            [(run_id, m, f, q, c) for (m, f, q, c) in vr.rows])
            conn.commit()
            if "after_stage" in hooks:
                hooks["after_stage"](run_id)

            # 2. Promote + reconcile in ONE transaction; commit only if every check passes.
            checks = []
            try:
                cur.execute("EXEC etl.usp_promote @run_id=?, @sha256=?, @expected_rows=?, @blob_name=?, "
                            "@blob_last_modified=?, @byte_size=?, @quarter_min=?, @quarter_max=?",
                            run_id, vr.sha256, len(vr.rows), blob.name,
                            blob.last_modified.replace(tzinfo=None, microsecond=0), vr.byte_size,
                            vr.quarter_min, vr.quarter_max)
                outcome = cur.fetchone()[0]
                if outcome == "already_loaded":
                    conn.commit()
                    conn.autocommit = True
                    skipped += 1
                    _event(cur, run_id, blob.name, vr.sha256, "skipped_duplicate",
                           "identical content promoted by an overlapping run", len(vr.rows))
                    summary["files"].append({"blob": blob.name, "decision": "skipped_duplicate", "sha256": vr.sha256})
                    continue
                if "before_reconcile" in hooks:
                    hooks["before_reconcile"](run_id)
                checks = _reconcile(cur, vr)
                failed = [c[0] for c in checks if not c[3]]
                if failed:
                    raise RuntimeError(f"reconciliation failed: {failed}")
                _write_checks(cur, run_id, checks)
                _event(cur, run_id, blob.name, vr.sha256, "loaded", "reconciliation passed", len(vr.rows))
                conn.commit()
            except Exception as exc:
                try:
                    conn.rollback()  # previous report data and source_file stay as they were
                except Exception:
                    pass
                conn.autocommit = True
                if checks:
                    _write_checks(cur, run_id, checks)
                _event(cur, run_id, blob.name, vr.sha256, "failed",
                       f"{type(exc).__name__}: {exc} | rolled back; file left in place for the next run", len(vr.rows))
                raise
            finally:
                if not conn.autocommit:
                    conn.autocommit = True
                _cleanup_staging(cur, run_id)
            loaded += 1
            summary["files"].append({"blob": blob.name, "decision": "loaded", "rows": len(vr.rows)})

        status = ("no_files" if seen == 0 else "loaded" if loaded else "rejected" if rejected else "skipped")
    except Exception as exc:  # recorded, then re-raised so the Functions host marks the run failed
        try:
            conn.rollback()
        except Exception:
            pass
        conn.autocommit = True
        try:
            _cleanup_staging(cur, run_id)
        except Exception:
            pass
        status = "failed"
        messages.append(f"{type(exc).__name__}: {exc}"[:1500])
        _finish(cur, run_id, status, seen, loaded, skipped, rejected, messages)
        if own_conn:
            conn.close()
        raise
    _finish(cur, run_id, status, seen, loaded, skipped, rejected, messages)
    summary.update(status=status, files_seen=seen, files_loaded=loaded, files_skipped=skipped, files_rejected=rejected)
    log.info("pipeline run %s", summary)
    if own_conn:
        conn.close()
    return summary


def _finish(cur, run_id, status, seen, loaded, skipped, rejected, messages):
    cur.execute("UPDATE etl.load_run SET finished_utc=?, status=?, files_seen=?, files_loaded=?, files_skipped=?, "
                "files_rejected=?, message=? WHERE run_id=?",
                _utc(), status, seen, loaded, skipped, rejected, "; ".join(messages)[:2000] or None, run_id)
