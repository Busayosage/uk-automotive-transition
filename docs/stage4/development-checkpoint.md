> Public documentation copy of the original 30 December 2026 handover. Machine-local download paths are shortened; historical publication status is as of the checkpoint.

# Stage 4 – Competitive Market Intelligence: final development checkpoint

**Status (30 Dec 2026, 14:30 UK time):** final QA complete; ready for independent review.
**Replaces:** `STAGE4_DEVELOPMENT_CHECKPOINT_2026-12-30.md` (05:55), which stays beside it for history.

## 1. Project state

| Item | State |
|---|---|
| Project | `Stage4_work_2026-12-30/Stage4_project\UK_Automotive_Transition_Stage4.pbip` |
| Opening page | S4 BYD Intelligence; default quarter 2026 Q2 |
| Pages | 20: 10 Stage 3 pages, BYD Intelligence hub, 8 Stage 4 pages, and Validation and Sources |
| Visuals | 992 |
| Bookmarks | 16 (each page's reset button) |
| Semantic model | 58 tables, 458 columns, 444 measures (260 Stage 2/3, 184 Stage 4), 18 relationships |
| Data | Local CSVs only, read through `LocalDataFolder`. Azure Blob and SQL are historical; the pipeline log is archived at `data_local\archived_pipeline` (19 runs, 12 reconciliation checks). |
| Validation | Simulator 19/19 acceptance and 132/132 sensitivity; package 27/27; reconciliation 12/12 |
| Restored Stage 3 copy | Unchanged (72/72 checksums) |
| GitHub, Azure, publishing, process map | Unchanged |

## 2. Change history in this phase

| Time (30 Dec) | Step |
|---|---|
| 04:52 | Approval to build Stage 4 |
| 05:55 | First build checkpoint (model, hub, 8 pages, bookmarks, pipeline reconciliation) |
| 13:35 | QA backup `backups\Stage4_project_before_QA_2026-12-30_1335.tgz` (SHA-256 `e84269cc…5822`) |
| 13:40 – 14:05 | QA changes, in three build rounds (see the validation report, section 2) |
| 14:18 | Validation query re-run in DAX query view |
| 14:22 | Saved on the hub; closed; reopened on the hub |

## 3. How the project is built (for rebuilds)

The model and report are generated from the Stage 3 PBIP by scripts in `build_scripts\`:

| Script | What it does |
|---|---|
| `gen_model.py` | Switches the sources to local CSVs; adds the Stage 4 tables, parameter tables and measures; updates the Stage 3 wording for the local copy |
| `gen_report.py` | Copies the Stage 3 report; adds the hub, the 8 pages, the reset bookmarks, the More Analysis button and the Stage 3 layout fixes |
| `rebuild.sh` | Runs both scripts and packages the result |
| `dictionary.py` | Generates the data dictionary and DAX inventory from the TMDL |

After any rebuild:
1. Open the project in Power BI Desktop.
2. Click **Refresh now** (about 45 seconds).
3. Save from the hub.

## 4. Recovery backup

| Item | Detail |
|---|---|
| Archive | `Stage4_work_2026-12-30/backups\UK_Automotive_Stage4_recovery_2026-12-30.zip` |
| Contents | Complete `Stage4_project` (PBIP, semantic model, report, cache, `data_local` with all 42 CSVs); `build_scripts`; `final_2026-12-30` (screenshots, PDFs, reports, data dictionary) |
| Verification | Every file was extracted to a test folder and its SHA-256 compared with the original. The result is in `UK_Automotive_Stage4_recovery_2026-12-30_VERIFY.txt`; the archive hash is in the matching `.sha256` file. |

**To restore:**
1. Extract the archive to any folder.
2. If the folder differs from `Stage4_work_2026-12-30/Stage4_project\data_local\`, set the `LocalDataFolder` parameter (Transform data > Edit parameters) to the new `data_local\` path.
3. Refresh.

## 5. Next steps

| Step | Owner |
|---|---|
| Independent analytical and visual review; executive business report | You |
| GitHub repository update | You, with my approval |
| AS-IS and TO-BE process maps | You |
| LinkedIn script | Both of us |
| Video recording | You |
| Video editing | Me and you |
| Publication and BYD engagement | Both of us |
| Azure reconnection, if wanted | After review only |
