# UK Automotive Transition process maps

Read the maps in order to see how the project moved from manual reporting to a tested cloud load, and how the next analysis could run locally. Open a .drawio file in diagrams.net to edit it. Each preview below is an SVG.

## 1. Original AS-IS · Google Sheets

[Open the original editable map](UK_Automotive_Reporting_AS_IS.drawio)

The analyst extracted the CSV, checked the data, built UK and brand pivots and calculated market shares and annual changes. Failed checks returned to investigation. Report review returned errors for correction before sign-off. This file preserves the initial workflow.

## 2. Stage 3 AS-IS · December deployment

[Editable map](UK_Automotive_Stage3_AS_IS.drawio) · [Full-size preview](UK_Automotive_Stage3_AS_IS.svg) · [Recorded evidence](../evidence/stage3/2026-12-10/)

![Scheduled registration load and separate research inputs for Power BI Desktop](UK_Automotive_Stage3_AS_IS.svg)

Only the make, fuel and quarter file travelled through the [Python loader](../azure_pipeline/function_app/pipeline/loader.py) and [SQL promotion procedure](../azure_pipeline/sql/001_schema.sql). The 17 research files reached Power BI directly through private Blob storage. A successful timer run can mean the file was already present and the loader skipped it.

The 10 December Desktop refresh and the 29 December cached recovery are separate checks. [The technical summary](../docs/stage3-summary.md) records both.

## 3. Stage 4 TO-BE · Proposed local analysis

[Editable map](UK_Automotive_Stage4_TO_BE.drawio) · [Full-size preview](UK_Automotive_Stage4_TO_BE.svg) · [Stage 4 acceptance criteria](../docs/stage4-plan.md)

![Proposed local workflow from a protected Stage 3 copy through reconciliation and review](UK_Automotive_Stage4_TO_BE.svg)

The first decision is whether the model groups explain the change in total BYD registrations for every comparable quarter. If any quarter fails, resolve its source or grouping difference before using the figures in the report. A live Azure audit can run independently.
