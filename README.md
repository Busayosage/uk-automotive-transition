# UK Automotive Transition
## UK electrification and BYD market analysis

**Author: Seun Oseola**  
**Current milestone: Stage 3 — deeper analysis and Azure load pipeline (release review in progress)**  
**Last checkpoint: 10 December 2026**  
**Reporting coverage: 2019 Q1–2026 Q2**

### Stage 3 checkpoint

Stage 3 keeps the approved Stage 2 design and adds a **More analysis** hub with BYD detail, brands and models, vehicle stock, regional charging, manufacturer context and SMMT monthly pages, each labelled with its own data period. See the [Stage 3 technical summary](docs/stage3-summary.md) and [screenshots](evidence/stage3/screenshots).

The DfT registration tables now load through Azure: private Blob storage → a scheduled Azure Function that validates the file in Python → Azure SQL (staging → reporting, one transaction) → Power BI. Re-loading the same file is skipped by SHA-256, invalid files are quarantined with the exact reasons, and each load writes 12 reconciliation checks. Code, SQL and deployment commands: [azure_pipeline](azure_pipeline/README.md). Evidence: [docs/azure-implementation.md](docs/azure-implementation.md#stage-3-azure-sql-pipeline-8-december-2026).

**Power BI refresh from Azure SQL — verified 9 December 2026.** Power BI Desktop refreshed all five Azure SQL queries (`uk_quarterly`, `dim_quarter`, `brand_fuel_quarterly`, `pipeline_runs`, `pipeline_reconciliation`) without errors after a single-address client firewall rule was added. The project was saved, closed and reopened, and the 2026 Q2 Executive Overview still showed 538,867 UK first registrations, 147,185 battery-electric registrations and 16,434 BYD registrations, with the trend, peer and fuel-mix charts populated. **Scheduled Azure loads verified:** `etl.load_run` shows eight timer runs every three hours from 8 Dec 15:16 to 9 Dec 12:16 UTC, each finding the loaded file and correctly skipping it (no failures). Load-safety fixes from the PR #1 review were deployed on 9 Dec 2026; the six timer runs that followed (9 Dec 15:16 to 10 Dec 06:16 UTC) all completed without errors.

**All report sources now in Azure — 10 December 2026.** The 17 research CSVs the report reads were uploaded to private Blob storage (`reporting/stage3/`) and each was verified against its local SHA-256 (17/17 match). The 18 Power BI tables that read local files were switched to Azure Blob, so the report now has no local file sources (Azure SQL for the pipeline tables, Azure Blob for the research tables). Power BI Desktop refreshed successfully, and after save, close and reopen showed the same 2026 Q2 figures (538,867 / 147,185 / 16,434) with every page populated. **Not yet done:** publication to the Power BI service and a service-side scheduled refresh.

### Stage 2 checkpoint

The redesigned report now includes an **Executive Overview**, **UK Market Overview**, **BYD Performance** and **Validation** page. It adds consistent navigation, synchronised quarter selection, year-on-year comparisons, explanatory tooltips and DAX-generated insight text. Full-history trends retain the complete 2019 Q1–2026 Q2 context.

Development validation records report **34 benchmark checks**, **9 model checks** and **2,822 checks against separate calculations from the prepared data** passing. These are report-consistency checks, not a fresh verification of the original source release. See the [Stage 2 technical summary](docs/stage2-summary.md) for scope, definitions and evidence boundaries.

The downloadable PBIX below remains the preserved **Stage 1 baseline**. The Stage 2 report files and validation exports have not yet been added to this repository. Video demonstrations are prepared and awaiting final review; no Stage 2 video is published here.

### Business question

How is the UK car market shifting towards battery-electric vehicles, and how is BYD's registration presence changing?

This project combines spreadsheet exploration, Python preparation, Azure Blob Storage, local SQL Server validation and Power BI reporting. Stage 3 adds Azure SQL and an Azure Function load; scheduled loads are verified; service-side automated refresh in Power BI is not yet set up. The first reporting milestone focuses on national BEV adoption, selected-brand registration comparisons and BYD's growth and fuel mix. Broader questions about JLR, Aston Martin, model-level comparisons and economic contribution remain outside the current dashboard's completed analysis.

### Work completed

| Area | Work carried out | Status |
|---|---|---|
| Initial exploration | Imported the make/fuel/quarter extract into Google Sheets; checked record counts, labels, numeric values, negatives, duplicates and quarter coverage; built national and brand pivots | Completed during development |
| Python | Prepared national totals, BEV share, a detailed brand/fuel table and a quarter dimension; reconciled reporting totals | Original script included |
| SQL Server | Created the local database, manually imported the three CSVs using SSMS and checked totals, duplicate keys and quarter references | Original scripts included |
| Power BI | Preserved the Stage 1 baseline; developed the Stage 2 executive overview, redesigned detail pages, navigation and dynamic insights | Stage 1 PBIX included; Stage 2 documented, report files pending publication review |
| Process mapping | Mapped the spreadsheet reporting workflow, including validation and review loops | Original editable map included unchanged |
| Azure Blob | Created private source/reporting containers and manually uploaded the input CSV and three reporting CSVs | Completed as a storage step |
| Azure SQL and automated loading | Region restriction resolved by deploying Azure SQL in Sweden Central; scheduled Blob → Python → Azure SQL loads with validation, quarantine and reconciliation | Deployed in Stage 3; manual loads, scheduled timer runs and Power BI Desktop refresh verified (see azure_pipeline) |
| Publication | Versioned the Stage 1 baseline and documented the Stage 2 checkpoint | Stage 2 release review in progress |

### Azure cloud storage and delivery architecture

Azure Blob Storage is a completed part of Stage 1: two private containers hold the prepared input CSV and three reporting outputs, uploaded manually on 11 November 2026.

| Area | Completed work | Current boundary |
|---|---|---|
| Cloud storage | Private source and reporting containers; four uploaded CSVs | Manual storage step |
| Database and report | Local SQL Server validation and Power BI Import model | Local database connection |
| Azure SQL and refresh | Deployment attempts and resource-provider troubleshooting | Subscription/region blocker; not deployed or automated |

The [original Azure screenshots](docs/azure-implementation.md#evidence) show the private container settings and all four uploaded CSVs. The [Azure implementation record](docs/azure-implementation.md) documents the file inventory, deployment blocker and remaining work.

The working report uses local SQL Server. Blob storage is a parallel cloud copy at this milestone; an automated Blob-to-Azure-SQL-to-Power-BI pipeline remains to be implemented.

### Findings: 2026 Q2 compared with 2025 Q2

The following values reconcile with the reporting CSVs and Power BI report.

| Metric | 2025 Q2 | 2026 Q2 | Change |
|---|---:|---:|---:|
| UK first registrations, all fuels | 472,763 | 538,867 | +13.98% |
| UK battery-electric registrations | 104,770 | 147,185 | +40.48% |
| UK BEV share | 22.16% | 27.31% | +5.15 percentage points |
| BYD first registrations, all fuels | 10,118 | 16,434 | +62.42% |
| BYD share of UK registrations, all fuels | 2.14% | 3.05% | +0.91 percentage points |

Battery-electric registrations grew faster than the overall registration total in this comparison. BYD also increased its share of UK registrations. These observations describe changes in registrations; they do not establish the causes of those changes or which competitors lost customers to BYD.

BYD's fuel breakdown adds context:

| Fuel category in the extract | 2025 Q2 | 2026 Q2 |
|---|---:|---:|
| Battery electric | 5,397 | 8,256 |
| Plug-in hybrid electric (petrol) | 4,721 | 7,924 |
| Hybrid electric (petrol) | 0 | 254 |
| **Total** | **10,118** | **16,434** |

BYD's total growth includes multiple fuel types. Its all-fuel registrations must not be presented as entirely battery electric.

The overview compares five selected brands. For 2026 Q2, all-fuel totals are Kia 28,164; MG 24,733; Hyundai 21,212; BYD 16,434; and Tesla 15,982. This is a selected-brand comparison, not a ranking of the entire UK market or a matched BEV-only comparison.

### Data and provenance

The current report uses the DfT/DVLA vehicle first-registration extract recorded in the original data pack, particularly `df_VEH0160_UK.csv`.

Source collection: [DfT vehicle licensing statistics data files](https://www.gov.uk/government/statistical-data-sets/vehicle-licensing-statistics-data-files).

The source manifest records retrieval on 29 October 2026. The current dashboard does not use a monthly SMMT sales series.

The preparation input has **24,780 rows**, at one **make × fuel × quarter** per row, over **30 quarters**. Its columns are `Make`, `Fuel`, `quarter` and `first_registrations`.

The original data-pack inventory also lists separate model, vehicle-stock, regional, charging and manufacturer-financial extracts. Those are not integrated into the three-table Power BI model described here. The original October README describes that broader pack and is not a current completion report for the dashboard.

### Preparation and validation

The original `prepare_registrations.py`:

1. Reads the prepared make/fuel/quarter input relative to the script's directory.
2. Checks missing/blank labels, missing/non-numeric counts, negatives, fractional counts and duplicate keys; stops when these checks find issues.
3. Aggregates all-make/all-fuel national totals and battery-electric totals, then calculates BEV share.
4. Checks 2025 Q2 and 2026 Q2 against the spreadsheet benchmarks.
5. Creates three reporting CSVs and reconciles detailed registrations with national totals.
6. Checks dimension-quarter uniqueness and matching reporting coverage.

| Reporting table | Rows | Grain |
|---|---:|---|
| `uk_quarterly.csv` | 30 | National quarter |
| `brand_fuel_quarterly.csv` | 24,780 | Make/fuel/quarter |
| `dim_quarter.csv` | 30 | Quarter |

The reporting CSVs contain no missing detailed fields, duplicate make/fuel/quarter keys or differences between detailed and national quarterly totals. These are internal consistency checks, not independent verification of the original extraction.

In SSMS, duplicate-key, missing-quarter and national-total mismatch queries returned no exception rows in the validation results. The checks were executed in the local SQL Server environment.

### Repository files

| File | Purpose |
|---|---|
| [prepare_registrations.py](prepare_registrations.py) | Original preparation and reconciliation code |
| [01_create_database.sql](sql/01_create_database.sql) | Creates the database if absent and selects it |
| [02_validate_imports.sql](sql/02_validate_imports.sql) | Checks quarter count and minimum/maximum quarter-start dates |
| [03_validate_brand_totals.sql](sql/03_validate_brand_totals.sql) | Counts detailed rows and returns detailed-versus-national mismatches |
| [04_validate_keys.sql](sql/04_validate_keys.sql) | Returns duplicate detailed keys and fact quarters missing from the dimension |
| [.gitignore](.gitignore) | Exclusions for credentials, environments, local data and report binaries |
| [README.md](README.md) | Project objectives, findings and setup |
| [Original AS-IS map](process/UK_Automotive_Reporting_AS_IS.drawio) | Original Google Sheets process map, preserved unchanged |
| [Stage 1 Power BI report](powerbi/UK_Automotive_Transition_Stage1.pbix) | Stage 1 report with imported aggregate data |
| [Stage 1 validation](docs/stage1-review.md) | Model checks, reconciliation and limitations |
| [Stage 2 technical summary](docs/stage2-summary.md) | Redesigned pages, calculation behaviour, validation scope and remaining work |
| [Azure implementation](docs/azure-implementation.md) | Cloud storage work, upload inventory, deployment blocker and remaining architecture |

Script 01 creates the database only. Table creation/import was performed manually in SSMS; the repository does not yet supply a complete table-DDL/load pipeline.

### Running the preparation script

Development used Python 3.13 and pandas. Install pandas in your own virtual environment.

Place the existing intermediate file at:

`processed/first_registrations_all_brands_quarterly.csv`

Keep `prepare_registrations.py` at the repository root, then run:

```bash
python prepare_registrations.py
```

The script writes the three CSVs into `outputs/`. It expects the two benchmark quarters listed above. The intermediate input and the original extraction pack are not bundled here, so a clean clone alone is not sufficient to reproduce the complete raw-source-to-report process.

To reproduce the SQL checks, create/select `uk_automotive`, import the three reporting CSVs into their corresponding `dbo` tables with appropriate column types, then run scripts 02–04.

### Preserved Stage 1 model and report behaviour

The report connects to local SQL Server using Import mode. `dim_quarter[quarter]` filters both reporting facts through active, single-direction one-to-many relationships. There is no direct relationship between the two fact tables.

The quarter dimension contains `quarter`, `year`, `quarter_number`, `quarter_start` and `quarter_sort`. It is quarterly, not a daily calendar.

| Metric | Definition |
|---|---|
| UK total registrations | Sum of national total registrations |
| UK BEV registrations | Sum of national battery-electric registrations |
| UK BEV share | UK BEV registrations / UK total registrations |
| BYD total registrations | Sum of detailed registrations filtered to make BYD |
| BYD UK market share | BYD all-fuel registrations / UK all-fuel registrations |
| BYD YoY growth | (Selected quarter − same quarter one year earlier) / prior-year quarter |

The YoY measure uses an explicit prior-year quarter lookup and expects one selected quarter. Shares and YoY are formatted as percentages with two decimal places.

**UK Market Overview:** three national cards, BEV-share history and selected-brand all-fuel bars.

**BYD Performance:** total registrations, UK market share, YoY growth, registration history and fuel bars.

The quarter dropdown changes cards and breakdown bars. Full-history line charts deliberately retain all quarters. This behaviour was checked for 2025 Q2 and 2026 Q2. The report also retains a Validation page.

The original baseline is included at [powerbi/UK_Automotive_Transition_Stage1.pbix](powerbi/UK_Automotive_Transition_Stage1.pbix), together with the original editable map. The PBIX opens with imported data; refreshing requires a compatible local SQL Server database or changing the source. It is not a hosted interactive report. Dashboard screenshots are not yet included.

The Stage 1 PBIX was checked on 15 November 2026: its three report pages, six measures and two shared-quarter relationships match the documented build. Its 24,780 detailed records, national registration counts and 30-row quarter dimension match the reporting CSVs. The stored `bev_share` column differs by at most 6.91 × 10⁻⁹ from the CSV values; the displayed share measure calculates from registration counts. See the [review](docs/stage1-review.md) for the review boundary and file hashes.

### Process mapping

The original AS-IS map describes the earlier Google Sheets/pivot reporting workflow, including data-quality and report-review correction loops. It remains the baseline to review when documenting later Python, SQL and Power BI work.

The original map is published unchanged at [process/UK_Automotive_Reporting_AS_IS.drawio](process/UK_Automotive_Reporting_AS_IS.drawio). Its embedded progress note is historical. It describes the spreadsheet baseline, not the complete later Python/SQL/Power BI implementation. The preparation, SQL and Power BI sections above document the later implementation.

### Three-stage portfolio plan

1. **Stage 1 — working solution:** preserve and document the current preparation, SQL checks, report, original process map and findings; prepare a LinkedIn walkthrough.
2. **Stage 2 — dashboard design:** redesigned executive and detail pages implemented, with navigation, dynamic DAX insights and development validation recorded; release and video review in progress.
3. **Stage 3 — deeper analysis and delivery:** extend comparisons and business questions; implement and document refresh/deployment improvements as they are completed.

The Stage 2 redesign is implemented in the working report. Broader analysis and automated cloud delivery remain Stage 3 work; the overall research project is not complete.

### Limitations and publication controls

- First registrations are not identical to SMMT new-car sales and may include used imports.
- Registration counts support descriptive adoption analysis; they do not prove consumer motivations, profitability or economic impact.
- The current dashboard does not analyse individual vehicle models, despite separate model extracts appearing in the original pack inventory.
- Quarter comparisons and internal reconciliations do not independently authenticate every source observation.
- Private Azure Blob copies are a completed manual storage step, not an automated feed into the local SQL database.
- Raw downloads, local data folders, credentials, environments, SQL backups and other Power BI binaries are excluded by `.gitignore`. One exact exception permits the Stage 1 PBIX. It contains public aggregate reporting data and the local source name `localhost\\SQLEXPRESS` / `uk_automotive`. Project documentation and source code remain version-controlled.
- `.gitignore` does not remove files already tracked. Additional datasets or report binaries need their own review before publication.

Retain DfT/DVLA attribution. The original source publishers' rights and reuse terms apply to their material.
