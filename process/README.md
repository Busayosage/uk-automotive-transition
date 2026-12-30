# UK Automotive Transition process maps

[Open the 3-page map in draw.io](https://app.diagrams.net/#Uhttps%3A%2F%2Fraw.githubusercontent.com%2FBusayosage%2Fuk-automotive-transition%2Fstage3-azure-pipeline%2Fprocess%2FUK_Automotive_Reporting_AS_IS.drawio) · [View the editable file on GitHub](UK_Automotive_Reporting_AS_IS.drawio)

Use the tabs along the bottom to switch between the original drawing, the Stage 3 workflow and the proposed Stage 4 analysis. The draw.io link opens a copy. Save your edits and commit the revised file to keep GitHub up to date.

On tabs 2 and 3, each horizontal lane groups related work. Follow the green arrows through the decisions. Orange arrows lead to corrections, and dashed arrows show where to retry.

## 1. Original AS-IS · Google Sheets

The analyst extracted the CSV, checked the data, built UK and brand pivots and calculated market shares and annual changes. Failed checks returned to investigation. Report review returned errors for correction before sign-off. Tab 1 preserves all 20 shapes and 17 connectors in the original drawing.

## 2. Stage 3 AS-IS · December deployment

[Editable map](UK_Automotive_Stage3_AS_IS.drawio) · [Full-size preview](UK_Automotive_Stage3_AS_IS.svg) · [Recorded evidence](../evidence/stage3/2026-12-10/)

![Scheduled registration load and separate research inputs for Power BI Desktop](UK_Automotive_Stage3_AS_IS.svg)

Only the make, fuel and quarter file travelled through the [Python loader](../azure_pipeline/function_app/pipeline/loader.py) and [SQL promotion procedure](../azure_pipeline/sql/001_schema.sql). The 17 research files reached Power BI directly through private Blob storage. A successful timer run can mean the file was already present and the loader skipped it.

The 10 December Desktop refresh and the 29 December cached recovery are separate checks. [The technical summary](../docs/stage3-summary.md) records both.

## 3. Stage 4 TO-BE · Proposed local analysis

[Editable map](UK_Automotive_Stage4_TO_BE.drawio) · [Full-size preview](UK_Automotive_Stage4_TO_BE.svg) · [Stage 4 acceptance criteria](../docs/stage4-plan.md)

![Proposed local workflow from a protected Stage 3 copy through reconciliation and review](UK_Automotive_Stage4_TO_BE.svg)

After checking the inputs, reconcile the model groups to BYD totals for all 30 quarters and all 26 year-on-year changes. If any quarter fails, resolve its source or grouping difference before using the figures in the report. A live Azure audit can run independently.
