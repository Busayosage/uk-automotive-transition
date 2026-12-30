# UK Automotive Transition — Azure load pipeline

Private Blob landing → Python validation → Azure SQL (staging → reporting) → Power BI.

```
DfT/DVLA CSV ──► Blob: stukautoseun2026/source  (private, UK South)
                    │  timer (Azure Functions, Flex Consumption, UK South, managed identity)
                    ▼
              pipeline/validate.py   schema · labels · quarter format · integer, non-negative counts
                    │                duplicate keys · contiguous quarters · published benchmarks
                    │                completeness: trailing newline · full make×fuel grid per quarter
                    │                · starts 2019 Q1 · benchmark quarters present
                    │  loader guard: not smaller than the current report data
          bad ──────┼──► source/quarantine/<run_id>/<file> + etl.file_event (reason)
          seen ─────┼──► skipped (same SHA-256 already promoted) + etl.file_event
                    ▼
              Azure SQL  sql-ukauto-seun2026 / ukautomotive  (Sweden Central, free offer, Entra-only)
              stg.first_registrations (rows tagged by run_id)
                    │   ─► etl.usp_promote + 12 reconciliation checks, ONE transaction ─► rpt.* tables
                    │      committed only if every check passes; etl.source_file written in the same commit
                    ▼
              Power BI (Stage 3 report): brand_fuel_quarterly, uk_quarterly, dim_quarter, pipeline_runs
```

## Components

| Item | Name | Notes |
|---|---|---|
| Resource group | `rg-uk-automotive-dev` | existing (UK South) |
| Storage | `stukautoseun2026` | existing; containers `source`, `reporting` (private) |
| SQL server | `sql-ukauto-seun2026` | Sweden Central; Microsoft Entra-only authentication; TLS 1.2 |
| Database | `ukautomotive` | General Purpose serverless, free offer, auto-pause 60 min, **pauses instead of billing when the free monthly allowance is used** |
| Function App | `func-ukauto-seun2026` | Python 3.11, Flex Consumption (UK South), system-assigned managed identity |
| Functions | `scheduled_load` (timer, `LOAD_SCHEDULE`), `run_now` (HTTP, function key) | |

Access: the Function App identity has *Storage Blob Data Contributor* on the storage account and `db_datareader`, `db_datawriter`, `EXECUTE ON SCHEMA::etl` in the database. No passwords, storage keys or connection strings are in code, settings files or this repository.

## Why Sweden Central

Azure SQL creation was previously blocked. On 8 Dec 2026 the subscription's SQL capability API returned
"Subscriptions are restricted from provisioning in this region" for UK South and UK West, and
"Provisioning is restricted in this region" for North Europe, West Europe, Germany West Central, Switzerland North, East US and East US 2.
Sweden Central, France Central and Central US returned *Available*. Sweden Central (EU) was chosen; storage and compute stay in UK South.

## Idempotency and failure handling

* Each file is identified by SHA-256. A file whose hash is in `etl.source_file` is skipped, so re-running the same source never duplicates facts.
* **Failed loads stay retryable.** `etl.source_file` is written by `etl.usp_promote` inside the same transaction as the promoted data, and the loader runs the 12 reconciliation checks in that transaction before committing. A SQL error, a reconciliation mismatch or a lost connection rolls everything back: the previous report data stays, no "loaded" record is written, the file stays in `source/` and the next run tries it again. The failure is recorded in `etl.file_event` (`failed`) and failed checks in `etl.reconciliation`.
* **Partial files are rejected before report data is replaced.** File level: the file must end with a newline, every quarter must contain the same make × fuel grid, coverage must start at 2019 Q1 and include the benchmark quarters, and the benchmark totals must match. Loader level: a file with fewer rows or a narrower quarter range than the current report data is rejected (override with `ALLOW_SMALLER_FILE=true` for a deliberate reload). SQL level: `etl.usp_promote` refuses a staging batch whose row count differs from the validated file.
* **Overlapping runs keep their staging rows separate.** Staged rows carry the run's `run_id`; a run only deletes its own rows (plus rows left by runs that have finished or are more than two hours old). Promotions are serialised with an exclusive application lock held until commit; if two runs carry the same file, the second sees it was just promoted and records `skipped_duplicate`.
* Primary keys on every reporting table block duplicate keys even if code changes.
* Invalid files are moved to `source/quarantine/<run_id>/` with the exact reasons in `etl.file_event`.
* A changed file (new hash) that passes validation is loaded as a new vintage; the benchmark checks stop a file that contradicts the published 2025 Q2/2026 Q2 totals.

## Tests

```
SOURCE_CSV=<prepared first-registrations CSV> \
TEST_SQL_CONN="Driver={ODBC Driver 18 for SQL Server};Server=localhost;UID=sa;PWD=<local test password>;TrustServerCertificate=yes" \
python -m pytest tests -q
```

* `tests/test_validate.py` — 9 validator tests using the real source file and deliberately broken inputs.
* `tests/test_loader_sql.py` — 12 integration tests that run the real loader and `sql/001_schema.sql` against a SQL Server engine (a throwaway database it creates and drops; Blob storage is replaced by an in-memory container): failed-load retry (SQL error during promotion, reconciliation failure, crash after staging), partial files (cut at a line boundary, mid-line, mid-quarter, latest quarter missing, whole makes missing, short staging batch) and overlapping runs (different files, same file, active run's staging preserved). Skipped when `TEST_SQL_CONN` or `SOURCE_CSV` is not set.

## Cost controls

* SQL: free offer (100,000 vCore seconds, 32 GB data, 32 GB backup per month) with *AutoPause* on exhaustion — no overage billing.
* Functions: Flex Consumption, no always-ready instances, Application Insights disabled.
* Blob: ~1.5 MB.
* Subscription: Azure free trial with spending limit (credit expires 11 Dec 2026). See `docs/AZURE_COSTS_AND_DECISION.md`.

## Deploy

See `infra/deploy.sh` (Azure Cloud Shell). `infra/runsql.py` runs SQL files using the signed-in Azure CLI identity.
