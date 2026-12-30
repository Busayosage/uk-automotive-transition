# BYD UK | Stage 4 decision simulator

Seun Oseola · 30 December 2026 · Extension to the existing BYD_Stage4 analysis

## Start here

Open BYD_Stage4_Simulator.html in a browser. It runs offline. Start on 2026 Q2 and click Actual, −10%, −20% and −30%. Reset returns all 5 controls to zero. For the 2027 illustrations, choose Rolling year ending 2026 Q2, then choose Lower, Central or Higher. Changing the period clears adjustments. Export scenario CSV saves the selected assumptions and result.

**First task for Claude Desktop** — Extract into a separate BYD_Stage4_Extension folder beside BYD_Stage4. Read this file. Review analysis/verify.py and analysis/calculate.py, then run python analysis/verify.py in the extension folder. Compare the 3 supplied input CSVs byte for byte with the same names in BYD_Stage4/data. Return the checks and a proposed layout for Seun to review. Leave Power BI, Azure, GitHub, Google Drive and the restored files unchanged at this step.

## What management should watch

- **Product dependence.** In Q2 2026, SEAL and SEALION together accounted for 4,844 of BYD’s 6,316 additional registrations (76.7%). Track the remaining groups separately. They contributed 1,472, up from 484 in Q1. These are generic model groups spanning fuels.
- **Competition.** BYD’s UK share rose by 0.91 percentage points year on year, Tesla’s by 0.80 and MG’s by 0.78. MG added 6,740 registrations, more than BYD. BYD led Tesla by 452 units. Holding Tesla fixed at 15,982 and all other BYD fuels constant, a fall of 452 plug-in hybrids (about 5.7%) would erase that lead. No buyer switching can be inferred.
- **Market expansion and share.** If BYD had kept its 2025 Q2 share, it would have registered about 11,533 cars. Of the 6,316 increase, 1,415 reflects a larger UK market and 4,901 reflects higher share. The 77.6% share effect and the 76.7% model contribution describe the same gain from different angles. Never add them.
- **Momentum.** BYD’s year-on-year increase narrowed from 12,063 in Q1 to 6,316 in Q2. The share effect fell from 11,459 to 4,901 as the market effect grew from 604 to 1,415. Check subsequent quarters before treating that change as persistent.
- **Resilience.** A 20% reduction in BYD plug-in hybrids costs roughly 1,585 cars. A 19.2% increase in battery-electric volume would offset it. Compare that requirement with dealer orders, delivery capacity and margin data before shifting stock. Those inputs are outside this dataset.
- **Forecast reliability.** The 2027 illustrations give 50,472, 69,449 or 90,058 registrations. The previous package’s backtest.csv shows that the historical trend method missed BYD’s 2025 total by 44,888 cars. With only 4 annual tests, use these as planning scenarios. No probabilities are assigned.

## Method and limits

Source is the existing Stage 4 DfT/DVLA VEH0160 UK car first-registration extracts, 2019 Q1 through 2026 Q2. Three frozen copies from the original data folder are in inputs. Their original digests are listed in parent_hashes.txt. All national shares use the whole UK market. Each rolling year sums 4 quarters and compares against the previous non-overlapping year. Never sum overlapping periods. Registration data cannot isolate consumer demand from supply or explain motives.

For each make, market effect equals prior-year share × change in UK registrations. Share effect equals current UK registrations × change in share. Their sum equals the observed change. This order gives the interaction to share. An equal split assigns about 4,601 of BYD’s Q2 gain to share (72.8%). Missing prior periods stay blank. Show the share fraction only for positive gains, retaining signed effects when one offsets the other.

The simulator scales the starting mix to the adjusted UK market and BYD share. It rounds the UK total to whole units and limits the starting share to 0–100%. Then it applies independent BYD plug-in hybrid (PHEV) and battery-electric (BEV) percentage changes. The SEALION slider applies to the adjusted SEALION portion of each fuel. For example, a 20% PHEV decline and a 20% SEALION decline leave 64% of SEALION PHEVs. Other fuels receive only the initial rescaling. The UK denominator remains fixed after the market adjustment. The rest of the market absorbs the difference. There is no assumed automatic substitution between BYD fuels. The comparison holds Tesla at its recorded volume.

The 2027 cases use the 12 months ending June 2026 as the starting mix. Lower uses −5% UK volume and −0.75 percentage points of share, Central holds both fixed, Higher uses +5% and +0.75 points. All 3 reset fuel and model adjustments. A further slider change switches back to a custom sensitivity against the recorded period. Scenario shares use unrounded BYD units. Counts round at the end. Blank rates mean there is no valid denominator.

## Power BI build after review

1. Use a new offline Stage 4 project copy. Preserve the 11 restored pages, filters and 7 reset bookmarks. Keep the original concentration view in the Stage 4 plan. Add the simulator under More Analysis. Label archived pipeline logs by date or mark unavailable if they cannot be extracted. Keep external connections and publication out of this work.
2. Import data/impact.csv as **S4 Impact**. Use UTF-8, comma separator, English decimal point, blank as null. Keep Quarter, Period, Start and PeriodKey as text. Use whole numbers for observed counts and decimals for effects, ratios, shares and percentage-point changes. This snapshot table stays disconnected. Use one PeriodKey per selection and filter the page to Units > 0. Start with “2026 Q2 | Quarter”. Avoid cross-filtering from make and date controls.
3. Add each expression from powerbi/Simulator.dax separately, creating the 5 parameter tables first. Use each Value in a single-selection slicer. Enter −20 for a 20% decline and 25 basis points for +0.25 percentage points. The share input is in basis points. Multiply SharePP in acceptance.csv by 100 for that slicer. The other controls take whole percentages. Reset to zero. Format shares as percentages, ShareMovePP and S4 Share Change PP as numbers with a pp suffix. Display whole vehicles. Use 2027 labels only for the 3 specified rolling-year presets and hide the Tesla gap for them.
4. Put recorded growth, market effect and share effect above the controls. Keep scenario volume, change, market share, BEV offset and gap vs fixed Tesla together. Label recorded and simulated metrics separately. For peer comparisons use data/peer_bridge.csv with the selected Quarter and Period. Its UK totals repeat for each of 6 makes. Never aggregate them across makes.
5. Validate against data/acceptance.csv (19 cases) and data/sensitivity.csv (132 rows for 33 nonzero BYD periods). These are expected results. The HTML and Python calculations have been checked independently of Power BI. The DAX and actual report refresh still require Desktop testing. Verify totals, filters, reset and save/reopen in the copy. Capture screenshots and report mismatches before publication.

## Reproduction

Python 3.10+ with SQLite window functions is sufficient. Run python analysis/verify.py to validate the package and regenerate the 4 data tables in a temporary directory. No network or credentials are needed. Running analysis/calculate.py directly overwrites the 4 derived tables in that copy. The HTML includes a fixed snapshot of those data and does not refresh automatically.
