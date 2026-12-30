# UK Automotive Transition — BYD Stage 4 process maps

**Author:** Seun Oseola  
**Checkpoint:** 30 December 2026

These diagrams document the current Stage 4 local reporting workflow and a proposed automated future state. The TO-BE design is not deployed and is not evidence of a live connection.

## AS-IS — current local analytical workflow

```mermaid
flowchart TD
    A["1. Source inputs<br/>DfT/DVLA, charging, SMMT and public company context"] --> B["2. Prepare and check<br/>Align periods, calculate indicators, verify totals and checksums"]
    B --> C["3. Local data snapshot<br/>42 CSVs in recovery archive, including Stage 4 data"]
    H["Historical Azure evidence<br/>19 archived runs; 12/12 archived reconciliation checks<br/>No live connection"] -.-> C
    C --> D["4. Build and refresh<br/>Stage 3 PBIP copy, generator scripts, LocalDataFolder"]
    D --> E["5. Semantic model and report<br/>58 tables, 444 measures, 18 relationships, 20 pages"]
    E --> F["6. Analytical and visual QA<br/>Acceptance, sensitivity, package, reconciliation, page review"]
    F --> G{"7. QA passes?"}
    G -- Yes --> I["8. Release-ready outputs<br/>PBIP, PDFs, data dictionary, executive brief"]
    G -- No --> J["Correct issues and retest"]
    J -.-> F
    classDef stage fill:#EAF4F4,stroke:#007D87,color:#163247
    classDef historical fill:#E8EFF2,stroke:#82969E,color:#163247
    classDef exception fill:#FFF4DD,stroke:#986019,color:#163247
    class A,B,C,D,E,F,G,I stage
    class H historical
    class J exception
```

**Validation recorded in the final QA report:** 19/19 simulator acceptance, 132/132 sensitivity, 27/27 package groups and 12/12 archived reconciliation checks. The 19 archived Azure runs are historical (4 manual and 15 scheduled). They are not evidence of a live connection in the Stage 4 copy.

**Current operation:** `LocalDataFolder` supplies the local CSVs. If the project is rebuilt, the existing generation scripts create the model/report from the restored Stage 3 copy; Power BI Desktop refresh and save follow. Release requires a manual review. The Stage 3 source copy is preserved.

## TO-BE — proposed controlled automated refresh

```mermaid
flowchart TD
    A["1. Release trigger<br/>Schedule or new approved data release"] --> B["2. Private raw landing<br/>Azure Blob, versioned snapshots and checksums"]
    B --> C["3. Transform and reconcile<br/>Orchestrated Python/SQL, schema and period rules"]
    C --> D{"4. Data checks pass?"}
    D -- No --> E["Quarantine and alert<br/>Keep last valid snapshot"]
    E -. Correct and rerun .-> C
    D -- Yes --> F["5. Promote curated data<br/>Azure SQL/reporting storage, retain rollback snapshot"]
    F --> G["6. Refresh Power BI<br/>Approved Service model refresh; reuse DAX and report"]
    G --> H{"7. Report checks pass?"}
    H -- No --> I["Hold release and rollback<br/>Alert analyst, investigate, retest"]
    I -. Correct and rerun .-> G
    H -- Yes --> J["8. Controlled release<br/>Human approval, version, latest period, QA outcome"]
    classDef stage fill:#EAF4F4,stroke:#007D87,color:#163247
    classDef exception fill:#FFF4DD,stroke:#986019,color:#163247
    class A,B,C,D,F,G,H,J stage
    class E,I exception
```

### Proposed controls and acceptance criteria

- **Ingestion:** use permitted source access, record source release dates, version raw inputs and make repeat runs idempotent.
- **Data quality:** check schema, quarter coverage, duplicates, reference mappings, totals, reconciliation and relevant source licences before promotion.
- **Model quality:** regression-test existing calculations and selected scenario outcomes, inspect filter interactions and confirm published view only after acceptance.
- **Security and resilience:** least-privilege access, managed secrets, private storage, alerts, run logs, lineage and a restorable last-approved snapshot.
- **Delivery:** confirm connector and refresh compatibility, service capacity/licensing, access permissions and budget before implementing. Human approval remains the final release gate.

The proposed workflow deliberately leaves vendor selection for orchestration, refresh frequency, infrastructure budget and production deployment decisions open until approved.

## Evidence basis

- *Stage 4 Final Development Checkpoint*, 30 December 2026, sections 1, 3 and 4.
- *Stage 4 Final Quality Assurance and Validation Report*, 30 December 2026, section 4.
- *UK Automotive Stage 4 dashboard*, pages 19–20 (data, checks, archived pipeline and sources).

This process map is based on the documented project, not an inspection of live Azure resources or a newly executed Power BI refresh. No cloud deployment, repository change or publication is performed by preparing these maps.
