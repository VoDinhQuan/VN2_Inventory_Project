# Sơ đồ hệ thống — Phase 9

Nguồn chỉnh sửa chính là các file .mmd; các khối bên dưới được tổng hợp từ cùng nguồn để xem trong trình hỗ trợ Mermaid. Không có workflow auth/ERP hoặc dashboard chưa triển khai.

## activity_decision

[Nguồn activity_decision.mmd](activity_decision.mmd)

```mermaid
flowchart TD
  S(["Runner đã có model/policy/manifest khóa"])
  K["Chọn Week k; history chỉ tới k-1"]
  T{"k <= 6?"}
  F["Dự báo direct H1-H3 bằng weights cố định"]
  P["Tính position/projection với pipeline và lost sales"]
  O["Order = ceil max target - base, 0"]
  X["Export đúng template và journal hash cho mọi experiment"]
  Z["Order = 0; ghi decisions event"]
  D["Sau commit mới reveal demand/flags tuần k"]
  R["Nhận hàng đến hạn; bán; lost sales; tồn cuối; lên lịch hàng mới"]
  N{"k < 8?"}
  C["Score Week 3-8; setup riêng; official parity; reports"]
  E(["Kết thúc — giữ artifacts bất biến"])
  S --> K --> T
  T -- "Có" --> F --> P --> O --> X --> D
  T -- "Không" --> Z --> D
  D --> R --> N
  N -- "Có: k=k+1" --> K
  N -- "Không" --> C --> E
```

## activity_import

[Nguồn activity_import.mmd](activity_import.mmd)

```mermaid
flowchart TD
  S(["Bắt đầu CLI import"])
  V["Verify manifest, raw/model hashes và journal hoàn chỉnh"]
  G{"Schema/version và fingerprint hợp lệ?"}
  E(["Báo lỗi; không sửa nguồn"])
  I{"Đã có đúng fingerprint?"}
  C["Kiểm tra counts/integrity; không insert"]
  B["BEGIN IMMEDIATE"]
  L["Import artifacts, dimensions, observations, contexts và result facts"]
  Q["Đối soát raw/generated values, metrics, FK và hashes sau import"]
  P{"Tất cả đạt?"}
  R["ROLLBACK toàn batch"]
  W["COMMIT; ghi report JSON"]
  F(["Kết thúc"])
  S --> V --> G
  G -- "Không" --> E
  G -- "Có" --> I
  I -- "Có" --> C --> F
  I -- "Chưa" --> B --> L --> Q --> P
  P -- "Lỗi" --> R --> E
  L -. "exception" .-> R
  P -- "Đạt" --> W --> F
```

## architecture

[Nguồn architecture.mmd](architecture.mmd)

```mermaid
flowchart TD
  CLI["CLI scripts / Python calls — existing entrypoints"]
  RAW[("Immutable reference CSV / official source")]
  LOAD["Data loader / audit — schema and split gate"]
  FEAT["Preprocessing / features / targets — causal as-of"]
  FC["Baselines / LightGBM / CatBoost / quantile registry"]
  POL["Policies / inventory state and pipeline"]
  SIM["Inventory engine / official adapter / submission"]
  EV["Backtesting / metrics / experiment tracking"]
  ART[("Historical / models / OOF / orders / results / manifest files")]
  IMP["Phase9 importer — verify / transaction / reconcile"]
  DB[("SQLite STRICT / FK / WAL / indexed facts")]
  REPO["ObservationRepository / ExperimentRepository"]
  REP["CLI / SQL / Vietnamese docs and reports"]
  CLI --> LOAD & FC & EV & IMP
  RAW --> LOAD --> FEAT --> FC --> POL --> SIM --> EV
  FC & LOAD & EV --> ART
  ART & RAW --> IMP --> DB --> REPO --> REP
  ART --> REP
```

## dfd_context

[Nguồn dfd_context.mmd](dfd_context.mmd)

```mermaid
flowchart LR
  E1["E1 Analyst / Operator"]
  E2["E2 Reviewer"]
  E3["E3 VN2 reference và official source local"]
  P0(("P0 Inventory Decision Support"))
  E1 -- "Config / cutoff / CLI commands" --> P0
  E3 -- "CSV / hierarchy / initial / simulator rules" --> P0
  P0 -- "Audit, forecast, simulated orders, cost/service reports" --> E1
  P0 -- "Manifest, evidence và read-only result queries" --> E2
  E2 -- "Run / SKU / horizon selection" --> P0
```

## dfd_level1

[Nguồn dfd_level1.mmd](dfd_level1.mmd)

```mermaid
flowchart LR
  E1["E1 Analyst / Operator"]
  E2["E2 Reviewer"]
  D0[("D0 Reference raw / official code")]
  P1(("P1 Validate / normalize"))
  D1[("D1 Historical long / audit")]
  P2(("P2 Causal features / train / forecast"))
  D2[("D2 Models / OOF / frozen config")]
  P3(("P3 Policy / simulation / evaluation"))
  D3[("D3 Completed results / orders / manifests")]
  P4(("P4 Verify / import / reconcile"))
  D4[("D4 SQLite observations / registry / facts / lineage")]
  P5(("P5 Parameterized queries / reports"))
  E1 -- "Cutoffs, config, CLI" --> P1 & P2 & P3 & P4
  D0 -- "Observed data and schema" --> P1
  P1 --> D1 --> P2
  P2 --> D2 --> P3
  D0 -- "Initial state / sequential reveal / rules" --> P3
  P3 --> D3 --> P4
  D0 & D1 & D2 -- "Verified inputs / metadata" --> P4
  P4 --> D4 --> P5
  D3 -- "Plots / reports / source trace" --> P5
  E2 -- "Run / SKU / date query" --> P5
  P5 -- "Metrics / lineage / cost-service trade-off" --> E1 & E2
```

## erd

[Nguồn erd.mmd](erd.mmd)

```mermaid
erDiagram
  ImportBatches ||--o{ Artifacts : fingerprints
  ImportBatches ||--o{ SimulationRuns : imports
  Artifacts ||--o{ Stores : source
  Artifacts ||--o{ Products : source
  Stores ||--o{ StoreProducts : carries
  Products ||--o{ StoreProducts : stocked_at
  StoreProducts ||--o{ WeeklySales : observed
  StoreProducts ||--o{ StockAvailability : flagged
  StoreProducts ||--o{ RawInitialStates : source_snapshot
  Weeks ||--o{ WeeklySales : dates
  Weeks ||--o{ StockAvailability : dates
  Models ||--o{ ModelArtifacts : version_files
  Artifacts ||--o{ ModelArtifacts : checksum
  Models ||--o{ SimulationRuns : primary_model
  InventoryPolicies ||--o{ SimulationRuns : selected_policy
  SimulationRuns ||--o{ RunModels : permits_context
  Models ||--o{ RunModels : primary_or_auxiliary
  SimulationRuns ||--o{ RunArtifacts : provenance
  Artifacts ||--o{ RunArtifacts : linked
  RunModels ||--o{ Forecasts : contextualizes
  RunModels ||--o{ InventoryStates : contextualizes
  RunModels ||--o{ PurchaseOrders : contextualizes
  RunModels ||--o{ SimulationResults : contextualizes
  RunModels ||--o{ ExperimentMetrics : contextualizes
  StoreProducts ||--o{ Forecasts : predicted
  StoreProducts ||--o{ InventoryStates : simulated
  StoreProducts ||--o{ PurchaseOrders : simulated_order
  InventoryStates ||--o{ InventoryPipeline : future_arrivals
  InventoryStates ||--o| SimulationResults : weekly_outcome
  Artifacts ||--o{ Forecasts : source
  Artifacts ||--o{ ExperimentMetrics : source
  SimulationRuns {
    TEXT run_id PK
    TEXT source_run_id
    TEXT experiment_id
    TEXT primary_model_id FK
    TEXT policy_id FK
    TEXT scope
    TEXT score_start FK
    TEXT score_end FK
  }
  Forecasts {
    TEXT run_id PK,FK
    TEXT model_id PK,FK
    TEXT policy_id PK,FK
    INTEGER store_id PK,FK
    INTEGER product_id PK,FK
    TEXT forecast_origin PK,FK
    INTEGER horizon PK
    REAL quantile PK
    TEXT target_week FK
    REAL prediction
    TEXT fit_cutoff FK
  }
  InventoryPipeline {
    TEXT run_id PK,FK
    INTEGER store_id PK,FK
    INTEGER product_id PK,FK
    TEXT as_of_week PK,FK
    TEXT arrival_week PK,FK
    INTEGER quantity
  }
```

## sequence_decision

[Nguồn sequence_decision.mmd](sequence_decision.mmd)

```mermaid
sequenceDiagram
  actor A as Analyst
  participant R as Official runner
  participant F as FrozenForecaster / FeaturePipeline
  participant P as Policy / state copy
  participant J as Submission / hash journal
  participant D as Raw week reader
  participant S as InventoryEngine
  A->>R: Frozen config / initial state / model artifacts
  loop Weeks 1-8
    alt Weeks 1-6
      R->>F: History through k-1; flags cutoff
      F-->>R: H1-H3 / quantiles
      R->>P: Forecast, on-hand, pipeline
      P-->>R: Integer nonnegative order
      R->>J: Write 16 orders and decisions_committed
    else Weeks 7-8
      R->>J: decisions_committed with no new orders
    end
    R->>D: Read current demand and stock flags only now
    D-->>R: Revealed observation
    R->>S: Prior state, revealed demand, committed order
    S-->>R: Receipts / served / lost / end / pipeline / costs
    R->>J: week_revealed_and_simulated
  end
  R-->>A: Score Week3-8, setup, parity, artifacts
  Note over R,S: Existing Phase8 flow; Phase9 import does not replay this.
```

## sequence_import

[Nguồn sequence_import.mmd](sequence_import.mmd)

```mermaid
sequenceDiagram
  actor O as Operator
  participant CLI as import_results.py
  participant V as Frozen artifact validators
  participant I as repositories.importer
  participant DB as SQLite
  O->>CLI: --db / --run-dir / --include-validation
  CLI->>I: import_project(options)
  I->>V: Verify manifest, journal, input values, hashes
  V-->>I: Frozen inputs và completed run
  I->>DB: initialize; check version/schema hash
  I->>DB: Query fingerprint
  alt Cùng snapshot đã import
    DB-->>I: Stored summary
    I->>DB: Counts / integrity check
    I-->>CLI: idempotent_reuse = true
  else DB mới
    I->>DB: BEGIN IMMEDIATE
    I->>DB: Parameter-bound bulk inserts
    I->>DB: Reconciliation queries / FK / integrity
    I->>V: Recheck all input SHA-256
    alt Passed
      I->>DB: Save summary; COMMIT
      I-->>CLI: Actual audit counts / differences
    else Error
      I->>DB: ROLLBACK
      I-->>CLI: Exception, no partial batch
    end
  end
  CLI-->>O: JSON report or explicit failure
```

## use_cases

[Nguồn use_cases.mmd](use_cases.mmd)

```mermaid
flowchart LR
  A["Analyst / Planner"]
  O["Operator"]
  R["Reviewer"]
  subgraph SYS["VN2 DSS — CLI, Python và SQLite local"]
    U1(["UC01 Audit / load dữ liệu"])
    U2(["UC02 Init / import SQLite"])
    U3(["UC03 Query history as-of"])
    U4(["UC04 Forecast / OOF"])
    U5(["UC05 Policy / simulation / export"])
    U6(["UC06 Compare / trace experiments"])
    U7(["UC07 Query orders / position"])
    V(["Verify manifest / hashes / integrity"])
  end
  A --> U1 & U3 & U4 & U5 & U6 & U7
  O --> U1 & U2 & U5
  R --> U6 & U7
  U2 -. "include" .-> V
  U5 -. "include: freeze và parity" .-> V
  U4 -. "cùng quy tắc past-only" .-> U3
  U5 -. "include" .-> U4
  U7 -. "truy nguồn" .-> U6
```
