# Stage 3 technical summary

The 11-page report preserves the Stage 2 layout and adds detail pages through **More analysis**. The [December workflow](../process/UK_Automotive_Stage3_AS_IS.svg) shows how the [Azure pipeline](../azure_pipeline/README.md) and separate research files supplied the report.

## Recovery checkpoint · 29 December 2026

The 9 December backup and 11 December updates restored the project. The recovery inventory counted **11 pages, 476 visual objects, 7 reset bookmarks, 32 tables, 13 relationships and 260 DAX measures**. The measure tables contain 75 and 179 measures. Another 3 are on `uk_quarterly` and 3 on `brand_fuel_quarterly`.

Power BI Desktop opened the working copy with cached data. The Executive Overview matched Q2 2026, 538,867 UK first registrations, 147,185 battery-electric registrations, 16,434 BYD registrations, 3.05% share and 62.42% growth. Navigation, quarter changes, commentary and reset were checked. Vehicle Stock opened with MG selected. The archived BYD view can be reproduced by selecting BYD.

The table of validation results below records the original build. The recovery check did not rerun the entire test suite or refresh Azure. [Stage 4](stage4-plan.md) will use a separate project copy.

## Report structure (11 pages)

| Page | Period | Content |
|---|---|---|
| Executive Overview | DfT quarterly | UK and BYD KPIs, BEV-share history, BYD vs peers (BEV), BYD fuel mix, executive takeaway |
| UK Market Overview | DfT quarterly | National KPIs, BEV-share history, year-on-year comparison, selected peer group; links to SMMT monthly, licensed fleet, public charging |
| BYD Performance | DfT quarterly | BYD KPIs, history, fuel mix table, fuel comparison, BEV peers; link to detail |
| BYD Performance · detail | DfT quarterly + VEH0120 | Fixed to BYD: fuel waterfall, model × fuel matrix, model-group table, licensed fleet by fuel |
| More analysis (hub) | each tile states its period | Routes to the six analysis pages |
| Brands and Models | DfT quarterly | Any of 12 detailed makes: fuel waterfall, model × fuel matrix, model table, 12-make comparison |
| Vehicle Stock | VEH0120 quarter-end snapshots | Licensed and SORN fleet; snapshots never summed across quarters |
| Regional Charging | Cars end 2026 Q2; chargers 1 Jul 2026 | 359 matched local authorities; 1 Oct shown separately for the same areas |
| Manufacturer Context | Company financial years | JLR, Aston Martin and BYD group accounts in original currencies; dated UK industrial context |
| Monthly Market Pulse | SMMT Oct and Nov 2026 | Kept separate from DfT quarterly first registrations |
| Validation and Sources | — | Power BI checks, source register, research checks, charger revisions, exclusions, Azure load status |

## Selected findings (2026 Q2 vs 2025 Q2 unless stated)

* UK car first registrations 538,867 (+13.98%); battery-electric 147,185 (+40.48%); BEV share 27.31% (+5.15 pp).
* BYD 16,434 registrations across all fuels (+62.42%), 3.05% of the UK total (+0.91 pp). The +6,316 increase splits into petrol plug-in hybrid +3,203, battery electric +2,859 and petrol hybrid +254. Battery electric was 50.24% of BYD's own registrations and 5.61% of all UK BEVs.
* BYD's generic SEAL model group (7,828) combines 2,843 battery-electric and 4,985 plug-in hybrid registrations, so model-group names must not be read as a single powertrain.
* Licensed BYD cars at the end of 2026 Q2: 95,613 (+229.51% on a year earlier); 59.0% battery electric; 259 SORN.
* Public charging (359 matched authorities): 2,959,088 registered plug-in cars at the end of 2026 Q2 and 120,432 public chargers on 1 Jul 2026 — 24.6 plug-in cars per public charger, 23.8% rapid (50 kW+). On 1 Oct the same areas had 124,006 chargers (+3,574). Barnsley and Sheffield are excluded because the vehicle and charger files use different boundary-code vintages.
* SMMT November 2026 (monthly, separate series): 159,681 new cars (+5.6%), battery-electric share 34.26%, BYD 6,049 (3.79%, +30.5%); January–November BYD 80,519 (3.92%, +84.1%).

These are descriptive registration, stock and provision figures. They do not show why buyers chose BYD, which manufacturers lost customers, charger utilisation or UK economic contribution.

## Validation (Power BI, this build)

| Set | Result |
|---|---|
| Model checks against the research CSVs | 53 / 53 |
| Fix and coverage checks | 17 / 17 |
| UI tests (navigation, sync, 7 resets, tooltips, edge cases, save/reopen) | 20 / 20 |
| Detailed comparison exports | 301,080 cells, 0 mismatches |
| Stage 2 benchmarks (regression) | 34 / 34 |
| Research-preparation checks (prepared CSVs, not Power BI tests) | 52 / 52 |

## Azure load and refresh status

| Item | Status |
|---|---|
| Manual loads (first load, repeat-load skip, bad-file rejection, 12 reconciliation checks) | Verified 8 Dec 2026 — see [azure-implementation.md](azure-implementation.md#stage-3-azure-sql-pipeline-8-december-2026) |
| Power BI Desktop refresh from Azure SQL | **Verified 9 Dec 2026**: all five Azure SQL queries refreshed without errors; after save, close and reopen the 2026 Q2 Executive Overview showed 538,867 UK registrations, 147,185 battery-electric and 16,434 BYD, with trend, peer and fuel-mix charts populated |
| Scheduled (timer) Azure loads | **Verified** — 8 timer runs every 3 hours, 8 Dec 15:16 to 9 Dec 12:16 UTC, each skipping the already-loaded file; no failures |
| Load-safety fixes (retryable failures, partial-file rejection, separate staging for overlapping runs) | Fixed and tested 9 Dec 2026 (21 tests passed on SQL Server 2022); **deployed to Azure 9 Dec 2026**, post-deployment run verified |
| Research CSV tables | **Done 10 Dec 2026** — 17 CSVs in private Blob `reporting/stage3/`, SHA-256 verified 17/17; 18 Power BI tables switched to Azure Blob; no local file sources |
| Power BI Desktop refresh from Azure SQL + Blob | **Verified 10 Dec 2026** — refresh succeeded; saved, closed, reopened; 538,867 / 147,185 / 16,434 and all pages populated |
| Scheduled loads after the load-safety deployment | **Verified** — 6 timer runs, 9 Dec 15:16 to 10 Dec 06:16 UTC, no errors |
| Power BI service publication and scheduled refresh | Unconfirmed. Free account access was confirmed on 18 December. Service publication and refresh history still need separate evidence. |

## Screenshots

See [evidence/stage3/screenshots](../evidence/stage3/screenshots).
