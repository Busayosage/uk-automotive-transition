# Stage 4 · BYD competitive market intelligence

**Proposed workflow · 30 December 2026** · [Process maps](../process/README.md) · [Stage 3 baseline](stage3-summary.md)

## Should BYD UK plan around two model groups?

SEAL had the higher registration total. SEALION delivered the larger increase. The next question is whether this pattern persists across quarters and fuels, and what evidence would justify changing stock or sales priorities.

[Stage 3 model table](../evidence/stage3/screenshots/Stage3_v2_06_Brands_and_Models.png) · DfT/DVLA VEH0160, UK car first registrations across all fuels.

| Model group | Q2 2025 | Q2 2026 | Change | Share of net increase |
|---|---:|---:|---:|---:|
| SEAL | 6,488 | 7,828 | +1,340 | 21.2% |
| SEALION | 1,090 | 4,594 | +3,504 | 55.5% |
| Other BYD groups | 2,540 | 4,012 | +1,472 | 23.3% |
| **All BYD** | **10,118** | **16,434** | **+6,316** | **100.0%** |

Together the two groups contributed **4,844 ÷ 6,316 = 76.7% of the net increase**. Their share of current registrations was **12,422 ÷ 16,434 = 75.6%**. These ratios answer different questions. Both groups include battery-electric and plug-in hybrid registrations.

## First deliverable · Quarterly reconciliation

1. Protect the restored Stage 3 project. Work in a separate local copy and retain the existing Azure connection definitions in the original.
2. Inventory the 18 Blob-backed tables and 5 SQL queries. Match each to a dated local file, local SQL view or documented historical log. Flag missing evidence. Keep historic pipeline events dated and never create simulated successful loads.
3. Check the local inputs against the archived checksums, row counts, schema and coverage before refreshing the copy. Record any data revisions separately.
4. From the detailed data, independently sum SEAL, SEALION and every remaining BYD group, including missing model labels. Compare their combined total with the separate make-level data for all 30 quarters. Investigate missing groups, duplicates and changes to model names.
5. For each of the 26 year-on-year comparisons, calculate the unit change by group and fuel. Subtract the sum of the group changes from BYD’s make-level change. Save the results by quarter with the source version and residual. Require zero unexplained difference in every row.
6. Show only unit changes when net growth is zero or negative. Leave growth rates blank when the prior count is zero or missing. Flag the first 4 quarters as lacking prior-year data. If other groups decline, a contribution can exceed 100%.

## Commercial analysis and evidence limits

| Question | Measure or decision test |
|---|---|
| Which makes gained share? | Use all UK registrations as the denominator. Rank changes in percentage points. Check make-label changes before attributing movements. Simultaneous changes cannot establish switching. |
| How did peers perform? | Compare BYD, Tesla, MG, Kia, Hyundai and Volkswagen over identical periods. Separate all fuels, battery electric and plug-in hybrid. Label segment share and within-brand mix distinctly. |
| Is growth broadening? | Compare contributions by group and fuel across quarters and rolling years. Divide the sum of annual unit changes by the matching total change. Avoid averaging quarterly percentages. |
| Who is buying? | Require a reliable private and fleet breakdown by make, period and definition. Until then, record a gap. A company keeper alone cannot establish a fleet purchase. |
| Where is further investigation worthwhile? | Compare registered plug-in cars with revised July charging provision across the 359 matched areas. Keep October separate. Require brand-level and utilisation evidence before inferring local BYD demand. |
| What could change in 2027? | Specify lower, central and higher market and BYD share assumptions. Test earlier periods using only information available at each cutoff. Report absolute errors for UK and BYD volumes and share against a same-quarter-last-year baseline. |
| What action follows? | For each recommendation state the finding, caveat, proposed action and success measure. For example, check SEALION order intake and cancellation rates by fuel before changing inventory. |

## Power BI and publication checks

- Retain the 11-page baseline, car illustration, five-button sidebar and dynamic commentary. Put new views behind **More analysis**. Keep full-history charts independent of the quarter selector.
- Test the 7 existing resets, new navigation, quarter sync, make isolation on BYD pages and dates on regional and monthly views. Confirm the selected make explicitly because the recovered Vehicle Stock page opened on MG.
- Refresh from the local inputs in the copy. Save, close and reopen. Verify the [Stage 3 benchmarks](stage3-summary.md) and all quarterly differences, then archive the evidence and update GitHub.
- After review, prepare a short narrated walkthrough and a LinkedIn caption that explains the strongest supported finding. Verify the official BYD UK tag in the main post and record the URL, date and engagement after 48–72 hours. The earlier [Stage 3 publication](https://www.linkedin.com/feed/update/urn:li:activity:7538616305713725441/) and [follow-up](https://lnkd.in/p/ecRn-r7Y) are separate milestones.

The Stage 4 report, local refresh and publication remain planned. Current Azure access and Power BI Service refresh are independent checks.
