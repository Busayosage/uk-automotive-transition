# UK Automotive Transition

**Seun Oseola** · UK car first registrations from Q1 2019 to Q2 2026 · Updated 30 December 2026

BYD registered **16,434 cars** in the UK in Q2 2026, up **6,316** from a year earlier. The SEAL and SEALION groups contributed **4,844** of those additional registrations. How much of BYD’s growth depends on those two groups, and does the pattern hold over time?

[View the 11 report pages](evidence/stage3/screenshots) · [Check the figures](docs/stage3-summary.md) · [Explore the process maps](process/README.md) · [Read the Stage 4 plan](docs/stage4-plan.md)

![Stage 3 Executive Overview showing UK and BYD registration trends and fuel mix for Q2 2026](evidence/stage3/screenshots/Stage3_v2_01_Executive_Overview.png)

## Project milestones

| Stage | What changed | Evidence |
|---|---|---|
| 1 · Reporting baseline | Google Sheets checks, Python preparation, local SQL Server validation and a 3-page Power BI report | [Original process · tab 1](process/UK_Automotive_Reporting_AS_IS.drawio) · [Stage 1 PBIX](powerbi/UK_Automotive_Transition_Stage1.pbix) · [Review](docs/stage1-review.md) |
| 2 · Executive dashboard | Shared quarter controls, full-history charts, comparison labels and DAX commentary | [Stage 2 summary](docs/stage2-summary.md) |
| 3 · Market and infrastructure analysis | Added model groups, fleet snapshots, charging, manufacturer context and monthly comparisons. Tested a scheduled Azure load and refreshed Power BI Desktop. | [Dashboard and checks](docs/stage3-summary.md) · [Azure evidence](evidence/stage3/2026-12-10/) · [LinkedIn walkthrough](https://www.linkedin.com/feed/update/urn:li:activity:7538616305713725441/) |
| 4 · Competitive market intelligence | Proposed a separate local report to test growth concentration, peer performance and 2027 scenarios. Implementation is pending. | [Proposed workflow](process/UK_Automotive_Stage4_TO_BE.svg) · [Analysis and acceptance criteria](docs/stage4-plan.md) |

## What runs where

On 10 December 2026, Power BI Desktop refreshed from **5 Azure SQL queries** and **18 tables reading 17 private Blob CSVs**. The [Python function](azure_pipeline/README.md) validated the main registration file, skipped duplicates, quarantined invalid files and committed SQL changes only after 12 checks. The research CSVs followed a separate route to Power BI. See the [implementation history](docs/azure-implementation.md) and [Stage 3 map](process/UK_Automotive_Stage3_AS_IS.svg).

On 29 December the restored Stage 3 project opened from its local cache. The six headline checks matched. The recovery did not test current Azure availability. Power BI Service publication and scheduled report refresh remain unconfirmed. Stage 4 can proceed with local data.

**Repository scope.** The downloadable report is the Stage 1 PBIX. The Stage 3 project files and datasets remain outside this repository. The screenshots and load evidence document the later report.

## Q2 2026 compared with Q2 2025

The following values reconcile with the reporting CSVs and Power BI report.

| Metric | 2025 Q2 | 2026 Q2 | Change |
|---|---:|---:|---:|
| UK first registrations, all fuels | 472,763 | 538,867 | +13.98% |
| UK battery-electric registrations | 104,770 | 147,185 | +40.48% |
| UK BEV share | 22.16% | 27.31% | +5.15 percentage points |
| BYD first registrations, all fuels | 10,118 | 16,434 | +62.42% |
| BYD share of UK registrations, all fuels | 2.14% | 3.05% | +0.91 percentage points |

Battery-electric registrations grew faster than total registrations. A rise in BYD’s share cannot establish which brands buyers previously drove.

### BYD registrations by fuel

| Fuel category in the extract | 2025 Q2 | 2026 Q2 |
|---|---:|---:|
| Battery electric | 5,397 | 8,256 |
| Plug-in hybrid electric (petrol) | 4,721 | 7,924 |
| Hybrid electric (petrol) | 0 | 254 |
| **Total** | **10,118** | **16,434** |

Petrol plug-in hybrids added 3,203 registrations, battery-electric cars added 2,859 and petrol hybrids added 254. These changes sum to 6,316. Model groups can span more than one fuel type.

## Data and provenance

The [DfT and DVLA vehicle licensing files](https://www.gov.uk/government/statistical-data-sets/vehicle-licensing-statistics-data-files) provide the core quarterly series. The original pack recorded retrieval of `df_VEH0160_UK.csv` on 29 October 2026.

The preparation input has **24,780 rows**, at one **make × fuel × quarter** per row, over **30 quarters**. Its columns are `Make`, `Fuel`, `quarter` and `first_registrations`.

Stage 3 also uses vehicle stock (VEH0120), registered plug-in cars (VEH0142), public charging (EVCI0102), company reports and SMMT monthly releases. Stock is a quarter-end snapshot. SMMT monthly counts and DfT quarterly first registrations have separate definitions and dates.

## Reproducing the Stage 1 baseline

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
| [Editable process map](process/UK_Automotive_Reporting_AS_IS.drawio) | Original Google Sheets drawing on tab 1, Stage 3 on tab 2 and proposed Stage 4 on tab 3 |
| [Stage 1 Power BI report](powerbi/UK_Automotive_Transition_Stage1.pbix) | Stage 1 report with imported aggregate data |
| [Stage 1 validation](docs/stage1-review.md) | Model checks, reconciliation and limitations |
| [Stage 2 technical summary](docs/stage2-summary.md) | Redesigned pages, calculation behaviour, validation scope and remaining work |
| [Azure implementation](docs/azure-implementation.md) | November storage milestone and December deployment evidence |
| [Azure pipeline](azure_pipeline/) | Python function, SQL schema, tests and deployment scripts |
| [Process maps](process/) | Original workflow, Stage 3 delivery and proposed Stage 4 analysis |

For the Stage 1 workflow, script 01 creates the database. The original process used a manual SSMS import. The Stage 3 pipeline has its own [SQL schema](azure_pipeline/sql/001_schema.sql).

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

The [Stage 1 PBIX](powerbi/UK_Automotive_Transition_Stage1.pbix) contains imported data. Refreshing it requires a compatible local SQL Server database or a source change.

The Stage 1 PBIX was checked on 15 November 2026: its three report pages, six measures and two shared-quarter relationships match the documented build. Its 24,780 detailed records, national registration counts and 30-row quarter dimension match the reporting CSVs. The stored `bev_share` column differs by at most 6.91 × 10⁻⁹ from the CSV values; the displayed share measure calculates from registration counts. See the [review](docs/stage1-review.md) for the review boundary and file hashes.

## Limitations and publication controls

- First registrations may include used imports. They do not establish profitability, buyer motivations or the cause of a change in share.
- The [Stage 3 summary](docs/stage3-summary.md) explains model grouping, dates and geographic coverage. Reconciliation tests check internal consistency.
- Keep raw data, credentials, caches, backup archives and later Power BI binaries outside Git. Review any new public material separately.

Retain DfT/DVLA attribution. The original source publishers' rights and reuse terms apply to their material.
