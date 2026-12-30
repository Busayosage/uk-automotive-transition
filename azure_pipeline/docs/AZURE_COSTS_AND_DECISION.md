# Azure cost check and decisions needed — 8 December 2026

## Trial coverage (verified 8 Dec 2026, read in the Azure portal)

* Subscription `Azure subscription 1`, directory OMNISYNCGRIDAI CO UK, status **Active**, Azure free trial with spending limit.
* Free credit shown: £152.50 (portal banner: "Your remaining $200.00 of free credit expires in 3 days") — expiry **11 December 2026**.
* Spend before this work: £0.00; forecast < £0.01.

## What was deployed (all inside the trial; no billing change)

| Resource | Pricing basis | Expected monthly cost |
|---|---|---|
| Azure SQL `ukautomotive` (serverless, free offer) | 100,000 vCore s + 32 GB data + 32 GB backup free per month; **AutoPause when exhausted** | £0 (cannot overrun) |
| SQL logical server | no charge | £0 |
| Function App (Flex Consumption, on demand, 2 GB) | ~30 s per daily run ≈ 1,800 GB-s/month vs 100,000 GB-s free grant (paid subscriptions only) | £0 on pay-as-you-go; charged to credit during the trial (pennies) |
| Blob storage (existing account, ~2 MB incl. function package) | Hot LRS | < £0.05 |
| Application Insights | disabled | £0 |

Schedule for evidence: every 3 hours (`0 15 */3 * * *`). After the two evidence runs it is set to once a day (`0 15 6 * * *`) so the serverless database wakes once a day (≈ 1,800–3,600 vCore s per wake → well inside 100,000/month).

## Decision 1 — keep the pipeline running after 11 December (needs your approval)

**Exact change:** in the Azure portal choose **Upgrade** on Azure subscription 1 and convert the free trial to **pay-as-you-go** (this removes the spending limit and requires a payment card on file).

* If you do **not** upgrade: on 11 Dec the subscription is disabled, scheduled runs stop, the report keeps the last loaded data, and Azure may delete the resources after the retention period. The Blob files and the SQL data are copies of files kept locally, so no source data is lost.
* If you **do** upgrade: expected cost with the settings above is **about £0–£0.10 per month**, because SQL is on the free offer with auto-pause (never billed) and the Function stays within the monthly free grant. Recommended guardrail: a £5 monthly budget alert on the subscription (free).

## Decision 2 — scheduled refresh in the Power BI Service (needs your approval)

The account `info@omnisyncgridai.co.uk` has no Power BI licence yet; app.powerbi.com redirects to **Microsoft Fabric (Free)** sign-up (£0). A free licence allows publishing to the private *My workspace* and configuring scheduled refresh there (not shareable with others).

**Exact change:** accept the Fabric (Free) sign-up for info@omnisyncgridai.co.uk, then publish the Stage 3 report privately to My workspace, set Azure SQL credentials (OAuth) and a daily scheduled refresh after the pipeline run.

Prerequisite for refresh without a gateway: the 15 Stage 3 research CSVs that are still read from the PC must be read from the private `reporting/stage3/` Blob folder (prepared: `Stage3_project/azure_upload_stage3/`, with SHA256SUMS). Alternative: install the free on-premises data gateway in personal mode on the PC (the PC must be on at refresh time).

Paid option, not required: Power BI Pro (US$14 per user per month, billed annually) — only needed to share the report securely with other licensed users.
