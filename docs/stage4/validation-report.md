> Public documentation copy of the original 30 December 2026 handover. Machine-local download paths are shortened; historical publication status is as of the checkpoint.

# Stage 4 – Final quality assurance and validation report

**Date:** 30 December 2026, 14:25 UK time
**Scope:** final presentation and usability QA after your independent review, carried out on screen in Power BI Desktop on the Stage 4 copy only.
**Result:** all requested changes are made and verified, and all 20 pages were reviewed individually.
**Unchanged by request:** the analytical calculations. The simulator still matches 19/19 acceptance cases and 132/132 sensitivity results.
**Not done, as instructed:** no publishing, no Azure reconnection, no subscription change, no GitHub push, no process-map change.

---

## 1. Backup taken before any change

| Item | Value |
|---|---|
| File | `Stage4_work_2026-12-30/backups\Stage4_project_before_QA_2026-12-30_1335.tgz` |
| Contents | 1,084 files: the full Stage 4 project and `data_local` |
| SHA-256 | `e84269cc73498ac0e1e48f0fa5c7428b960a60e701c0cd9174b52d2f534e5822` (also saved as `.sha256` beside the file) |
| Restored Stage 3 copy | Untouched. Its 72 files still match their recorded checksums. |

---

## 2. Changes by review item

### 2.1 BYD Intelligence hub

**Opening page and default quarter**
- The report now opens on the hub. Verified after save, close and reopen at 14:22.
- The default quarter is 2026 Q2 on the hub and every page. Reset returns every page to 2026 Q2.

**Consistent cards**
- All seven cards share one grid.
- Every card has the same order: title, "Latest quarter" label, headline, description, a light strip, then the Open button.
- Card 7 now uses a card visual like the others, instead of a left-aligned text box.

**Fixed vs selector-driven figures**
- **Large teal headline:** always the latest quarter (labelled "Latest quarter · 2026 Q2").
- **Light strip beneath it:** follows the quarter selector (labelled "At selected quarter · …").
- **Cards 6 and 7:** their strips state that the figure is fixed (2022–2025 backtest; evidence as at 2026 Q2).
- **Explained twice:** in the "How to read Stage 4" panel and in the sidebar note.
- **Tested at 2026 Q1:** the strips changed (83.6%, 85.3%, +11,459, +12,200 → +12,063, −2,260) while the headlines stayed at the 2026 Q2 values.

**Formatting consistency:** the top-two mix now shows two decimals (75.59%), matching page 2.

**Design:** the navy, teal and white palette, the sidebar and the car illustration are unchanged.

### 2.2 Growth sustainability

**Stacked column chart**
- Every column now shows a total above it: 2,022 · 2,813 · 7,998 · 8,492 · 13,588 · 12,200 · 12,063 · 6,316.
- Share-effect segment labels now appear on every column, including 2025 Q3 (13,455), 2025 Q4 (12,141) and 2026 Q1 (11,459). The labels were missing because the columns were too narrow for them; the columns are now wider.

**Contrast**
- Labels inside the teal segments are now white.
- Market-effect segments are light grey with navy labels.
- Totals are navy.

**Rest of the range**
- A new callout reads "Rest of range: +484 (2026 Q1) → +1,472 (2026 Q2) · 3.0×".
- The two compared quarters are teal and all other columns light blue-grey.
- The callout and the highlight move with the quarter selector.

### 2.3 Market share decomposition

**Plain-English labels**
- The waterfall steps are now "Last year → Market expansion → Market-share gain → Total".
- Hovering a bar shows what the step means.

**Explanation panel ("Market expansion vs market-share gain")**
- Defines market expansion and market-share gain.
- Explains why the share of gain can be below 0% (the make lost share and grew only because the market grew).
- Explains why it can be above 100% (share gains exceeded the net change because the market effect was negative).
- Notes that small net changes give extreme percentages.

**Peer bridge table**
- **Conditional formatting:** Share % is orange below 0%, navy above 100% and teal from 0 to 100%.
- **New "Reading" column:** one plain-language line per make, for example "Share fell; market carried it" and "Share loss outweighed market".
- **Calculations unchanged:** values match the approved figures (MG 62.7%, BYD 77.6%, Tesla 74.9%, VW −123.9%, Kia −179.2%; rolling year BYD 96.0%).

### 2.4 Interactive scenario modelling

**Chart subtitle:** shortened to "Other fuels: market and share rescaling only", so it is no longer cut off.

**Custom vs preset mode**
- A banner at the top of the Assumptions panel shows the mode:
  - **Custom:** teal "CUSTOM MODE · sliders active".
  - **Preset:** amber "PRESET MODE · PHEV −20% · sliders ignored".
- Every slider has a status chip that switches between ACTIVE (teal) and IGNORED (amber).

**Reset:** after a preset was selected and the PHEV slider moved to −30, Reset returned Custom mode and set all five sliders to 0.

**Retained calculations**
- The Tesla gap is retained: −1,133 at PHEV −20% with Tesla held at 15,982, and hidden for 2027.
- The BEV offset is retained: 19.2% at PHEV −20%.

**Revalidated on the page and in DAX query view:** 19/19 acceptance cases and 132/132 sensitivity results.

### 2.5 Strategic recommendations

**New layout:** the wide seven-column table became six cards in a 3 × 2 grid, with no scrolling.

**Each card shows:**
- a numbered title;
- a **risk or opportunity** line (amber for risk, teal for opportunity);
- labelled lines for **Evidence, Implication, Action, KPI** and **Data needed**.

**Wording kept:** the evidence text is unchanged. The new risk/opportunity lines restate the existing evidence and make no new claims:
1. Growth relies on two model groups.
2. One model-fuel pair carries the gain.
3. The lead over Tesla is narrow.
4. MG is gaining in both BYD fuel segments.
5. Charging gaps, to be confirmed (opportunity).
6. False precision in 2027 planning.

**Reference date:** "Evidence as at 2026 Q2 · figures from pages 1–6" is shown on the page.

---

## 3. Full dashboard review (20 pages, checked on screen)

| # | Page | Findings | Action and status |
|---|---|---|---|
| 1 | Executive Overview | Donut centre shows Power BI's automatic "16K" | Kept (built-in label; exact figure is in the KPI). No other issues. |
| 2 | UK Market Overview | None (chart labels in thousands, as stated) | OK |
| 3 | BYD Performance | None | OK |
| 4 | More Analysis | Stage 4 button and header aligned | OK |
| 5 | BYD Performance Detail | ATTO 3 hidden by table scroll; fleet label dark on navy | Fixed (row padding; labels outside bars) |
| 6 | Brands and Models | Matrix scrolled sideways and hid Total | Fixed (value column widths). MG model list and 12-make chart still scroll because of list length. |
| 7 | Vehicle Stock | SORN KPI label truncated | Fixed ("SORN 52,609 · off road, not scrapped") |
| 8 | Regional Charging | Lists of 359 authorities scroll (labelled "scroll for all 359") | Inherent; kept |
| 9 | Manufacturer Context | Long caution text in the UK context table scrolls; JLR figures keep reported decimals | Kept (source wording and reported units) |
| 10 | Monthly Market Pulse | None | OK |
| 11 | S4 BYD Intelligence | See 2.1 | Fixed |
| 12 | S4 Product Concentration | None | OK |
| 13 | S4 Competitive Positioning | None | OK |
| 14 | S4 Share Decomposition | See 2.3 | Fixed |
| 15 | S4 Growth Sustainability | See 2.2 | Fixed |
| 16 | S4 Scenario Modelling | See 2.4 | Fixed |
| 17 | S4 Forecast Reliability | Mean errors rounded (13,667.3) | Fixed (14,239.50 and 13,667.25) |
| 18 | S4 Recommendations | See 2.5 | Fixed |
| 19 | S4 Data and Checks | Count lacked thousands separator; sidebar note out of date | Fixed (2,250; note updated) |
| 20 | Validation and Sources | Text said "Azure SQL and private Azure Blob; no local file sources" | Fixed; see below |

**Page 20 wording fix.** The page now states the current local architecture and keeps Azure as historical evidence. The pipeline label reads "Azure log (archived) 8 Dec 10:59 UTC · 19 runs". The header wraps onto two lines but is fully visible. The Expected and Actual columns are stored as text in the Stage 3 checks table and keep their raw format.

**Applied on every page**
- **Navigation:** sidebar buttons, hub Open buttons, back buttons and the More Analysis button were all used during the review.
- **Reset:** tested on the hub, page 5 (sliders) and page 1, where chart sorting and filters are kept.
- **Filter interactions:** the quarter selector drives every Stage 4 page and the hub strips. The period selector (pages 3 and 5) is synced. The Stage 3 make selector is unaffected.
- **Azure wording:** remaining Stage 3 text measures that described a live Azure refresh now describe the local copy and label Azure as archived.

---

## 4. Validation results (DAX query view, 14:18)

| Check | Result |
|---|---|
| Simulator acceptance | 19 / 19 |
| Simulator sensitivity | 132 / 132 |
| Package validation groups | 27 / 27 |
| Archived reconciliation (run 7A95B66D) | 12 / 12 |
| Archived pipeline runs | 19 (4 manual, 15 scheduled) |

**Key figures returned (2026 Q2)**

| Area | Figures |
|---|---|
| BYD volume | 16,434 BYD cars |
| SEAL + SEALION | 75.59% of volume; 76.69% of growth; 82.11% rolling |
| Share and Tesla | share 3.05%; +452 lead over Tesla |
| Top-two-group mix | 75.59% |
| Decomposition | market +1,414.7; share +4,901.3 |
| Rest of range | 484 → 1,472 |
| Forecast reliability | mean errors 14,239.5 / 13,667.25; 2027 range 50,472 – 90,058 |

---

## 5. Save, close and reopen

| Step | Result |
|---|---|
| Saved | From the hub at 14:22 |
| Window | Closed, then reopened from the `.pbip` |
| On reopening | Opened on BYD Intelligence; quarter 2026 Q2; cached data shown; no refresh needed |

---

## 6. Deliverables

| Deliverable | File, in `Stage4_work_2026-12-30/final_2026-12-30\` |
|---|---|
| Final Stage 4 Power BI project | `..\Stage4_project\UK_Automotive_Transition_Stage4.pbip` |
| Screenshots of all 20 pages | `screens\01_…jpg` to `20_…jpg` (1456 × 819, the canvas at full screen resolution) |
| 20-page dashboard PDF | `UK_Automotive_Stage4_dashboard_20_pages.pdf` |
| 9-page Stage 4 presentation PDF | `UK_Automotive_Stage4_presentation_9_pages.pdf` (hub plus 8 pages) |
| Final validation report | this file |
| Updated development checkpoint | `STAGE4_DEVELOPMENT_CHECKPOINT_FINAL_2026-12-30.md` |
| Data dictionary and DAX inventory | `UK_Automotive_Stage4_Data_Dictionary_and_DAX_Inventory.xlsx` (58 tables, 458 columns, 444 measures, 18 relationships) |
| Verified recovery backup | `..\backups\UK_Automotive_Stage4_recovery_2026-12-30.zip` plus manifest (see checkpoint) |

---

## 7. Known limitations

- **PDFs:** both are compiled from the verified screen captures. Power BI's own Export to PDF opens in Word from your temp folder, which I did not access because it holds unrelated private files.
- **Long lists still scroll:** Regional Charging (359 areas), Validation checks (52 and 24 rows), Stage 4 package checks (27), and the long Stage 3 model lists.
- **Donut centre:** the Executive Overview donut centre keeps Power BI's automatic "16K".
