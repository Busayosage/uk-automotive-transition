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


def _reconcile(cur, run_id, vr) -> list[tuple[str, float, float, bool]]:
    """Compare the promoted SQL tables with the totals computed from the source file."""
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
        if q in sql_q:
            add(f"benchmark_{q.replace(' ', '_')}_total", t, sql_q[q][0])
            add(f"benchmark_{q.replace(' ', '_')}_bev", b, sql_q[q][1])

    for name, exp, act, ok in checks:
        cur.execute("INSERT INTO etl.reconciliation (run_id, check_name, expected, actual, passed) VALUES (?,?,?,?,?)",
                    run_id, name, exp, act, 1 if ok else 0)
    return checks


def run(trigger_type: str = "timer") -> dict:
    from azure.storage.blob import BlobServiceClient

    credential = _credential()
    blob_service = BlobServiceClient(os.environ["STORAGE_ACCOUNT_URL"], credential=credential)
    container = blob_service.get_container_client(os.environ.get("SOURCE_CONTAINER", "source"))

    run_id = uuid.uuid4()
    summary = {"run_id": str(run_id), "trigger_type": trigger_type, "files": []}
    conn = sql_connect(credential)
    conn.autocommit = True
    cur = conn.cursor()
    cur.execute("INSERT INTO etl.load_run (run_id, trigger_type, started_utc, status) VALUES (?,?,?,'running')",
                run_id, trigger_type, _utc())

    seen = loaded = skipped = rejected = 0
    messages = []
    try:
        blobs = sorted((b for b in container.list_blobs() if "/" not in b.name and b.name.lower().endswith(".csv")),
                       key=lambda b: b.last_modified)
        for blob in blobs:
            seen += 1
            data = container.download_blob(blob.name).readall()
            vr = validate_bytes(data)

            cur.execute("SELECT first_run_id FROM etl.source_file WHERE sha256 = ?", vr.sha256)
            existing = cur.fetchone()
            if existing:
                skipped += 1
                cur.execute("INSERT INTO etl.file_event (run_id, blob_name, sha256, decision, reason, rows_read, event_utc) "
                            "VALUES (?,?,?,'skipped_duplicate',?,?,?)",
                            run_id, blob.name, vr.sha256, f"identical content already loaded by run {existing[0]}",
                            len(vr.rows), _utc())
                summary["files"].append({"blob": blob.name, "decision": "skipped_duplicate", "sha256": vr.sha256})
                continue

            if not vr.ok:
                rejected += 1
                target = f"{QUARANTINE_PREFIX}{run_id}/{blob.name}"
                container.get_blob_client(target).upload_blob(data, overwrite=True)
                container.delete_blob(blob.name)
                cur.execute("INSERT INTO etl.file_event (run_id, blob_name, sha256, decision, reason, rows_read, event_utc) "
                            "VALUES (?,?,?,'rejected',?,?,?)",
                            run_id, blob.name, vr.sha256, f"{vr.reason} | moved to {target}", len(vr.rows), _utc())
                summary["files"].append({"blob": blob.name, "decision": "rejected", "reason": vr.reason, "moved_to": target})
                messages.append(f"rejected {blob.name}")
                continue

            # Stage, promote in one transaction, then reconcile.
            cur.fast_executemany = True
            conn.autocommit = False
            cur.execute("DELETE FROM stg.first_registrations")
            cur.executemany("INSERT INTO stg.first_registrations (run_id, make, fuel, quarter, first_registrations) VALUES (?,?,?,?,?)",
                            [(run_id, m, f, q, c) for (m, f, q, c) in vr.rows])
            cur.execute("INSERT INTO etl.source_file (sha256, blob_name, blob_last_modified, byte_size, row_count, quarter_min, "
                        "quarter_max, first_run_id, promoted_utc, is_current) VALUES (?,?,?,?,?,?,?,?,?,0)",
                        vr.sha256, blob.name, blob.last_modified.replace(tzinfo=None, microsecond=0), vr.byte_size,
                        len(vr.rows), vr.quarter_min, vr.quarter_max, run_id, _utc())
            conn.commit()
            cur.execute("EXEC etl.usp_promote @run_id = ?, @sha256 = ?", run_id, vr.sha256)
            conn.commit()
            checks = _reconcile(cur, run_id, vr)
            conn.commit()
            conn.autocommit = True
            failed = [c[0] for c in checks if not c[3]]
            loaded += 1
            cur.execute("INSERT INTO etl.file_event (run_id, blob_name, sha256, decision, reason, rows_read, event_utc) "
                        "VALUES (?,?,?,'loaded',?,?,?)",
                        run_id, blob.name, vr.sha256,
                        "reconciliation passed" if not failed else f"reconciliation FAILED: {failed}", len(vr.rows), _utc())
            summary["files"].append({"blob": blob.name, "decision": "loaded", "rows": len(vr.rows),
                                     "reconciliation_failed": failed})
            if failed:
                raise RuntimeError(f"reconciliation failed: {failed}")

        status = ("no_files" if seen == 0 else "loaded" if loaded else "rejected" if rejected else "skipped")
    except Exception as exc:  # recorded, then re-raised so the Functions host marks the run failed
        try:
            conn.rollback()
        except Exception:
            pass
        conn.autocommit = True
        status = "failed"
        messages.append(f"{type(exc).__name__}: {exc}"[:1500])
        _finish(cur, run_id, status, seen, loaded, skipped, rejected, messages)
        raise
    _finish(cur, run_id, status, seen, loaded, skipped, rejected, messages)
    summary.update(status=status, files_seen=seen, files_loaded=loaded, files_skipped=skipped, files_rejected=rejected)
    log.info("pipeline run %s", summary)
    conn.close()
    return summary


def _finish(cur, run_id, status, seen, loaded, skipped, rejected, messages):
    cur.execute("UPDATE etl.load_run SET finished_utc=?, status=?, files_seen=?, files_loaded=?, files_skipped=?, "
                "files_rejected=?, message=? WHERE run_id=?",
                _utc(), status, seen, loaded, skipped, rejected, "; ".join(messages)[:2000] or None, run_id)
