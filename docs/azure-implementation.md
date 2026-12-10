# Azure implementation
## Purpose
Azure is part of the project's intended delivery architecture: Python preparation, Azure Blob Storage, Azure SQL and Power BI. The current milestone implements cloud file storage alongside a working local database/reporting path.

## Work completed
On 11 November 2026, Azure Blob Storage was deployed and two private containers were created:
- source: the prepared make/fuel/quarter input CSV.
- reporting: the three Python reporting outputs.

The files were uploaded manually through the Azure portal. The source container holds an extracted/prepared CSV, rather than the untouched DfT download.

| Container | Blob | Size displayed in portal | Last modified displayed, 11 November 2026 |
|---|---|---:|---|
| source | first_registrations_all_brands_quarterly.csv | 742.34 KiB | 08:32:56 |
| reporting | brand_fuel_quarterly.csv | 766.54 KiB | 08:33:45 |
| reporting | dim_quarter.csv | 1.02 KiB | 08:33:44 |
| reporting | uk_quarterly.csv | 1.29 KiB | 08:33:44 |

The portal container listing shows anonymous access level Private for source and reporting. Upload listings show Block blob, Hot (Inferred) and Available lease state. These are development-time observations, not a fresh live check of the Azure account.

## Evidence
The project retains three original Azure portal screenshots from 11 November 2026:
- 08:27:31: container listing, including source and reporting with Private anonymous access.
- 08:37:55: source container showing its uploaded input CSV.
- 08:37:20: reporting container showing the three output CSVs.

The following original screenshots document the development milestone. They are preserved unchanged and show the recorded portal state on 11 November 2026, rather than a fresh live inspection.

### Private containers
![Azure portal showing private source and reporting containers](../evidence/azure/private-containers.png)

### Prepared input uploaded to source
![Azure source container showing the prepared first-registration input CSV](../evidence/azure/source-upload.png)

### Reporting outputs uploaded
![Azure reporting container showing the three reporting CSVs](../evidence/azure/reporting-uploads.png)

## Implemented and planned paths
| Component | Current implementation | Remaining work |
|---|---|---|
| Python preparation | Local validation and three reporting outputs | Further automation as needed |
| Azure Blob Storage | Two private containers and four manual CSV uploads | Automate upload/version handling |
| Database | Local SQL Server Express, manually imported reporting CSVs, SQL checks | Deploy Azure SQL and load validated tables |
| Power BI | Import from local SQL Server | Configure the chosen cloud connection and refresh |
| Orchestration | Manual execution and upload | Implement and test scheduling, credentials and failure handling |

The Blob copies are a cloud storage milestone. The current Power BI report does not read from Blob or Azure SQL, and the local SQL database was not populated through an automated Blob pipeline.

## Azure SQL blocker and continuation
Azure SQL deployment encountered subscription/region restrictions during attempts involving UK South, UK West and North Europe. Registration of the Microsoft.Sql resource provider was addressed, but deployment remained blocked. No Azure SQL server/database or paid subscription upgrade was completed.

Local SQL Server was used to continue validation, modelling and reporting while the cloud database work remained open. Resolving Azure deployment eligibility, implementing the cloud load and testing refresh remain part of the wider project.

## Publication boundary
The screenshots include the storage resource name, container names, blob filenames and upload details. No access-key values, secret connection strings or subscription identifiers are shown. No deployment template or cloud automation script is presented as an implemented deliverable; the storage setup and uploads were manual.

## Stage 3: Azure SQL pipeline (8 December 2026)

The Azure SQL blocker was investigated with the subscription's SQL capability API. UK South and UK West returned "Subscriptions are restricted from provisioning in this region"; North Europe, West Europe, Germany West Central, Switzerland North, East US and East US 2 returned "Provisioning is restricted in this region". Sweden Central, France Central and Central US were available. The database was therefore deployed in **Sweden Central**; storage and compute remain in UK South.

| Component | Resource | Configuration |
|---|---|---|
| Landing | `stukautoseun2026/source` (existing, private) | prepared DfT make/fuel/quarter CSV |
| Scheduler and validation | Function App `func-ukauto-seun2026` (Python 3.11, Flex Consumption, UK South) | timer trigger, managed identity, no stored secrets |
| Database | `sql-ukauto-seun2026/ukautomotive` (Sweden Central) | serverless free offer, auto-pause, Microsoft Entra-only sign-in |
| Report | Stage 3 Power BI model | `brand_fuel_quarterly`, `uk_quarterly`, `dim_quarter` read from `rpt.*`; run log from `rpt.v_pipeline_status` |

### Test evidence (recorded in Azure SQL `etl.*` tables)

| Test | Run (UTC) | Result |
|---|---|---|
| First load | 2026-12-08 10:59, manual | 24,780 rows loaded; source SHA-256 `231334e4…6c6e5b` matches the local prepared file |
| Repeat load | 2026-12-08 11:00, manual | identical file skipped; 24,780 rows and 0 duplicate keys remain |
| Bad file | 2026-12-08 11:00, manual | rejected — "line 201: negative count -5; line 24782: duplicate key ('2021 Q2', 'AC', 'Petrol')"; moved to `source/quarantine/<run_id>/`; reporting tables unchanged |
| Reconciliation | first load | 12 of 12 checks passed: rows, total (14,520,002), per-quarter totals and BEV, quarter count, duplicate keys, brand/fuel vs UK total, dimension rows, 2025 Q2 and 2026 Q2 benchmarks |
| Scheduled runs | 2026-12-08 15:16 → 2026-12-09 12:16, timer | verified — 8 timer runs every 3 hours (`0 15 */3 * * *`, started at :16), each saw 1 file and skipped it as already loaded; status `skipped`, no failures |
| Power BI refresh | 2026-12-09, Power BI Desktop | passed — all five Azure SQL queries refreshed without errors after a single-address client firewall rule was added; values matched after save, close and reopen (538,867 UK, 147,185 BEV, 16,434 BYD for 2026 Q2) |

### Load-safety fixes (9 December 2026, review of PR #1)

Three review findings were fixed in `loader.py`, `validate.py` and `001_schema.sql`:

| Finding | Fix |
|---|---|
| A failed load could be recorded as loaded and then skipped for good | `etl.source_file` is written inside the promotion transaction; promotion and the 12 reconciliation checks commit together or roll back together |
| A partial CSV could replace the report data | completeness rules (trailing newline, full make × fuel grid per quarter, coverage from 2019 Q1, benchmark quarters present), a guard against files smaller than the current data, and a staged-row-count check in `etl.usp_promote` |
| Overlapping runs could delete each other's staging rows | staging rows are deleted only by their own `run_id`; promotions are serialised with an application lock; a second run with the same file records `skipped_duplicate` |

Tests: `azure_pipeline/tests` — 21 passed (9 validator + 12 SQL integration tests) on SQL Server 2022 with ODBC Driver 18, using the real prepared source file (SHA-256 `231334e4…6c6e5b`). The same 12 integration scenarios run against the PR #1 code failed, for example a failed promotion left a "loaded" record (file never retried), a file missing all of 2026 Q2 (23,954 rows) was loaded, and two overlapping runs caused a reconciliation failure or a primary-key error.

**Deployed 9 December 2026 (UTC):** from Cloud Shell, the PR branch (commit `4ab3298`) was cloned, `001_schema.sql` was re-applied (`etl.usp_promote` now has 8 parameters; staging index created; report data unchanged at 24,780 rows / 14,520,002) and the function package was published with a remote build (deployment `ad11648b…`, health check passed). Post-deployment manual run at 14:08 UTC: HTTP 200, the loaded file was skipped as a duplicate, report unchanged, staging empty, one current source file. A live partial-file test in Azure was not run (uploading a test file needs Blob write access); the scenario is covered by the integration tests.

### Research files moved to Blob and Power BI refresh (10 December 2026)

| Step | Result |
|---|---|
| Upload | 17 research CSVs uploaded to private Blob `reporting/stage3/` (07:40 UTC) |
| Checksums | Each blob downloaded back in Cloud Shell (Entra sign-in, read-only) and checked with `sha256sum -c` against the local values: 17/17 OK, sizes identical (07:43 UTC) |
| Power BI sources | 18 tables (22 references) changed from local `File.Contents` to `AzureStorage.BlobContents`; 0 local file sources remain |
| Desktop refresh | Succeeded with an organisational-account Blob credential; saved 08:07, closed and reopened; 2026 Q2 figures unchanged |
| Scheduled runs after the fixes | 6 timer runs, 9 Dec 15:16 to 10 Dec 06:16 UTC, all completed (file already loaded, skipped), no errors |
| Power BI service publication | Not yet done |

The deployment commands are in [azure_pipeline/infra/deploy.sh](../azure_pipeline/infra/deploy.sh). Free trial credit for the subscription expires on 11 December 2026; see [azure_pipeline/docs/AZURE_COSTS_AND_DECISION.md](../azure_pipeline/docs/AZURE_COSTS_AND_DECISION.md).
