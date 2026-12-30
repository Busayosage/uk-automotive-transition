# UK Automotive Transition | BYD Competitive Intelligence
**Seun Oseola · Independent analytics portfolio project**  
**Stage 4 — final development QA completed 30 December 2026 · 2019 Q1–2026 Q2 core registration coverage**

A progressive business intelligence project investigating UK automotive electrification, BYD's position in the market, the sustainability of its growth and the risks behind strategic decisions. It combines data preparation, SQL reconciliation, Power BI modelling, competitive analysis and a reproducible scenario simulator.

![Stage 4 BYD Intelligence hub — Q2 2026](evidence/stage4/hub-000.jpg)

## Start here
| Deliverable | What to explore |
|---|---|
| [Executive brief](docs/stage4/executive-brief.pdf) | Key findings, six decision priorities and the 2027 planning range |
| [Stage 4 presentation (9 pages)](evidence/stage4/presentation-9-pages.pdf) | Intelligence hub and eight competitive-intelligence pages |
| [Full dashboard (20 pages)](evidence/stage4/dashboard-20-pages.pdf) | Complete executive, market, regional, brand and Stage 4 report |
| [Decision simulator](stage4/START_HERE.md) | Offline browser-based sensitivity model, Python calculations, SQL checks, DAX and expected results |
| [Final QA and validation](docs/stage4/validation-report.md) | Acceptance, sensitivity, reconciliation and presentation evidence |
| [Data dictionary & DAX inventory](docs/stage4/data-dictionary-dax-inventory.xlsx) | 58 tables, 458 columns, 444 measures and 18 relationships |
| [AS-IS and TO-BE process maps (PDF)](process/stage4-process-maps.pdf) · [Editable diagrams](process/stage4-process-maps.md) | Current local workflow and proposed controlled Azure refresh |
| [Final development checkpoint](docs/stage4/development-checkpoint.md) | Model architecture, rebuild steps and historical handover |

The PDFs are static captures of the validated desktop report, not live Power BI reports. The standalone simulator can be downloaded and opened offline; the complete Stage 4 PBIP project, local data folder, cache and recovery archive are deliberately not distributed here.

## Executive findings — Q2 2026

| Metric | Result |
|---|---:|
| UK first registrations (all fuels) | 538,867 (+13.98% YoY) |
| UK battery-electric registrations | 147,185 (27.31% share) |
| BYD first registrations (all fuels) | 16,434 (+62.42% YoY; +6,316 cars) |
| BYD UK market share | 3.05% (+0.91 percentage points YoY) |
| SEAL + SEALION groups | 75.59% of BYD volume; 76.69% of YoY gain |
| BYD lead over Tesla (all fuels) | 452 registrations |

Growth is predominantly share-led: approximately 1,415 additional registrations reflect UK market expansion and 4,901 higher BYD share (77.6% of the 6,316-unit gain). The model-group contribution and market-share decomposition describe the same gain from different perspectives; they must not be added.

The two leading model groups contributed 82.11% of rolling annual growth. The remaining range's YoY contribution rose from 484 in Q1 to 1,472 in Q2, even as overall growth narrowed from +12,063 to +6,316. One should monitor subsequent quarters rather than infer a lasting trend from one change.

## Decision support: sensitivity rather than false precision

Five controls test UK registration volume, BYD market share, PHEV volume, BEV volume and SEALION volume. At the Q2 base, holding other assumptions fixed, a 20% decline in PHEVs reduces BYD volume by about 1,585 cars; the BEV volume uplift needed to offset it is 19.2%. Tesla is held fixed only for appropriate observed-period comparisons.

Illustrative 2027 planning cases use the rolling year to June 2026 as a starting mix:

| Planning case | UK market adjustment | BYD share adjustment | Illustrative registrations |
|---|---:|---:|---:|
| Lower | −5% | −0.75 pp | 50,472 |
| Central | 0% | 0 pp | 69,449 |
| Higher | +5% | +0.75 pp | 90,058 |

These are conditional scenarios, not probabilistic forecasts. Four annual backtests are insufficient to establish forecasting reliability; the historical trend method missed the 2025 total by 44,888 registrations.

## Development journey

| Stage | Capability delivered | Repository evidence |
|---|---|---|
| 1 — Foundation | Spreadsheet exploration, Python preparation, local SQL Server checks, initial report | [Stage 1 review](docs/stage1-review.md), [PBIX baseline](powerbi/UK_Automotive_Transition_Stage1.pbix), [Python](prepare_registrations.py), [SQL](sql/), [original process map](process/UK_Automotive_Reporting_AS_IS.drawio) |
| 2 — Executive reporting | Four-page redesign, synchronised quarter selection, navigation, dynamic DAX narrative, development validation | [Stage 2 checkpoint](docs/stage2-summary.md) |
| 3 — Market research | Expanded brand/model detail, stock, regional charging, manufacturer context and monthly market pulse; broader evidence and data checks | [Full dashboard pages 1–10 and 20](evidence/stage4/dashboard-20-pages.pdf) |
| 4 — Competitive intelligence | Product concentration, peer position, share bridge, growth sustainability, interactive scenario modelling, forecast reliability, decision recommendations, sources and checks | [Technical package](stage4/), [Stage 4 QA](docs/stage4/validation-report.md) |

The previous Stage 1/2 files remain intact. Stage 3 is documented through its retained pages in the final report capture; the separate Stage 3 and 4 PBIP projects are not included.

## Validation and reproducibility

The final Power BI handover recorded:

| Validation group | Result |
|---|---:|
| Simulator acceptance | 19/19 |
| Simulator sensitivity | 132/132 |
| Package validation groups | 27/27 |
| Archived Azure reconciliation | 12/12 |
| Archived Azure pipeline runs | 19 (4 manual, 15 scheduled) |

The final report was saved, closed and reopened on the hub at 2026 Q2. Stage 4 now reads local CSVs via the `LocalDataFolder` parameter; historical Azure evidence is not a live connection.

The standalone Stage 4 extension was independently rerun during repository preparation: 14/14 distributed file hashes matched, SQL checks executed for 342 make/period rows and 294 changes, and all four generated tables matched byte-for-byte. This does not rerun the Power BI desktop tests or verify fresh source releases.

### Run the supplied simulator checks
Python 3.10+ with SQLite window functions; no external services or credentials.

```bash
cd stage4
python analysis/verify.py
```

To use the interactive simulator, download or clone the repository and open `stage4/BYD_Stage4_Simulator.html` locally. See [method, assumptions and limitations](stage4/START_HERE.md). The original package instructions refer to its earlier pre-integration checkpoint; consult the final QA report for subsequent Desktop verification. The supplied DAX illustrates the original extension, not a replacement for the 444-measure final Power BI model.

The original Stage 1 preparation still requires its intermediate make/fuel/quarter CSV (24,780 rows, 30 quarters), which is not supplied. Read [Stage 1 review](docs/stage1-review.md) and [the historical README](https://github.com/Busayosage/uk-automotive-transition/blob/37cfa3b98d83b91870cf121e7db6657d2e53f590/README.md) for setup details. SQL imports were manual at that checkpoint.

## Architecture and publication boundaries

- **Implemented:** source collection, preparation/reconciliation, local-file Power BI semantic model with 20 pages, analytical modelling and review. Historical Azure Blob and SQL pipeline evidence is retained separately.
- **Proposed:** scheduled ingestion, private versioned landing, governed transformation, curated promotion, Power BI Service refresh, quality gates and controlled release. See [process maps](process/stage4-process-maps.md). No new cloud deployment or hosted report is claimed.
- **Sources:** [DfT/DVLA vehicle licensing statistics](https://www.gov.uk/government/statistical-data-sets/vehicle-licensing-statistics-data-files), including VEH0160; separate stock and charging inputs, monthly SMMT and manufacturer reporting context are documented on dashboard page 20. Retain source attribution and respect each publisher's reuse terms. No raw third-party downloads, local cache, credentials or complete recovery archive are distributed.
- **Interpretation:** first registrations are not identical to SMMT new-car sales and may include used imports. Stock snapshots must not be added across quarters. SMMT and DfT denominators remain separate. Registrations do not establish buyer switching, causes, profitability or UK economic impact. SEAL/SEALION are generic multi-fuel model groups. This is independent portfolio work, not an official BYD report.

**Tools:** Python · SQLite · SQL Server · Power Query · Power BI · DAX · Azure (historical evidence and proposed future architecture) · GitHub.

