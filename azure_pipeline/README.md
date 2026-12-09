# UK Automotive Transition — Azure load pipeline

Private Blob landing → Python validation → Azure SQL (staging → reporting) → Power BI.

```
DfT/DVLA CSV ──► Blob: stukautoseun2026/source  (private, UK South)
                    │  timer (Azure Functions, Flex Consumption, UK South, managed identity)
                    ▼
              pipeline/validate.py   schema · labels · quarter format · integer, non-negative counts
                    │                duplicate keys · contiguous quarters · published benchmarks
          bad ──────┼──► source/quarantine/<run_id>/<file> + etl.file_event (reason)
          seen ─────┼──► skipped (same SHA-256 already promoted) + etl.file_event
                    ▼
              Azure SQL  sql-ukauto-seun2026 / ukautomotive  (Sweden Central, free offer, Entra-only)
              stg.first_registrations ─► etl.usp_promote (one transaction) ─► rpt.* tables
                    │                    etl.reconciliation: 12 source-vs-SQL checks per load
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

* Each file is identified by SHA-256. A file whose hash is already in `etl.source_file` is skipped, so re-running the same source never duplicates facts.
* Primary keys on every reporting table block duplicate keys even if code changes.
* Promotion runs in one transaction (`etl.usp_promote`); the previous good version stays until commit.
* Invalid files are moved to `source/quarantine/<run_id>/` with the exact reasons in `etl.file_event`.
* After each load, 12 reconciliation checks compare SQL with totals computed from the source file (row count, total, per-quarter totals and BEV, duplicate keys, brand-fuel vs UK total, dimension rows, published benchmarks).
* A changed file (new hash) that passes validation is loaded as a new vintage; the benchmark checks stop a file that contradicts the published 2025 Q2/2026 Q2 totals.

## Tests

`python -m pytest tests -q` — 9 validator tests using the real source file and deliberately broken inputs.

## Cost controls

* SQL: free offer (100,000 vCore seconds, 32 GB data, 32 GB backup per month) with *AutoPause* on exhaustion — no overage billing.
* Functions: Flex Consumption, no always-ready instances, Application Insights disabled.
* Blob: ~1.5 MB.
* Subscription: Azure free trial with spending limit (credit expires 11 Dec 2026). See `docs/AZURE_COSTS_AND_DECISION.md`.

## Deploy

See `infra/deploy.sh` (Azure Cloud Shell). `infra/runsql.py` runs SQL files using the signed-in Azure CLI identity.
