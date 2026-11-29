# Chương 5. Phân tích, thiết kế và xây dựng hệ thống

## 5.1. Bài toán hệ thống và yêu cầu

Retail Inventory Intelligence – VN2 Decision Support System là hệ thống hỗ trợ quyết định (DSS) nghiên cứu local. Hệ thống giúp người dùng xem dữ liệu đã kiểm định, đối chiếu forecast/actual, giải thích đề xuất đặt, so policy và chạy What-if trên lịch sử. Nguồn yêu cầu là rule VN2 và các chức năng đã triển khai; không tuyên bố đã khảo sát doanh nghiệp hoặc nhận nghiệm thu người dùng thật.

Stakeholders gồm người lập kế hoạch, người vận hành pipeline và người phản biện kết quả. Các actor này mô tả vai trò sử dụng, **không là phân quyền tài khoản đã triển khai**. Dashboard không có đăng nhập/RBAC, ERP, thanh toán hoặc gửi đơn tới nhà cung cấp. PurchaseOrders là dòng quyết định mô phỏng.

**Bảng 5.1. Yêu cầu nghiệp vụ và hiện thực**

| Nhu cầu | Chức năng hiện có | Bằng chứng |
|---|---|---|
| Hiểu nguồn và chất lượng | Audit/load, quality views, checksum | Data Audit; data_loader; trang quality |
| Ra quyết định có xét độ trễ | H1–H3, pipeline, projection, target/order trace | inventory_engine, policies, orders page |
| So sánh công bằng | Common scopes, official score window, model/policy IDs | experiment_tracking, DB, compare page |
| Truy vết và báo cáo | Manifest/model/source context, CSV và report export | repositories, export, submission tests |
| Đánh giá giả định | Historical MA26 What-if với controls thật | scenario service, whatif page, smoke |

Nguồn: `docs/SRS.md`, `docs/USE_CASE_SPECIFICATION.md`, source Phase 9–11. SRS Phase 9 ghi scope thời điểm CLI; chương này bổ sung lớp UI đã hoàn thành Phase 10, không chép các mục “chưa có dashboard” thành trạng thái hiện tại.

Các yêu cầu phi chức năng được kiểm tra trong phạm vi local: dữ liệu bất biến, reproducibility, read-only query, error/empty states, ràng buộc khóa, config/path portable và phản hồi có cache. Chưa có bằng chứng SLA, high availability, tải nhiều người dùng hoặc pentest. Không dùng cụm “production-quality” như chứng nhận đã vượt qua các kiểm tra chưa chạy.

## 5.2. Kiến trúc và module

**Hình 5.1. Kiến trúc hiện tại từ UI tới dữ liệu và pipeline nghiên cứu**

```mermaid
flowchart LR
  U["Người dùng local / hội đồng"] --> UI["Streamlit: 12 trang, Plotly, filters đồng bộ"]
  UI --> DS["Dashboard services: cache / read-only / as-of"]
  DS --> DB[("SQLite: observations + generated facts + provenance")]
  DS --> FA[("Frozen model và result artifacts")]
  DS --> WI["What-if historical MA26 / warm-up riêng"]
  WI --> ENG["Policies + Inventory Engine"]
  OP["Operator CLI"] --> AUD["Data Audit / causal features / training / validation"]
  RAW[("Reference bất biến")] --> AUD
  AUD --> FA
  FA --> IMP["Validated import + reconciliation"] --> DB
  OP --> QA["QA: manifest / leakage / parity / tests"]
  QA --> RAW & FA & DB
  DS --> EX["Báo cáo / CSV VN2 mô phỏng"]
```

Nguồn: tổng hợp theo `dashboard/app.py`, `dashboard/services/`, `src/` và validated import Phase11; source sơ đồ: `reports/thesis/diagrams/current_system.mmd`.


Sơ đồ5.1 mô tả hệ thống hiện tại: UI truy cập SQLite/repositories và model/result artifacts qua `dashboard/services/`, rồi trình bày bằng components/pages. App không huấn luyện lại khi thay filter. Cache data có revision/TTL, mỗi query mở connection read-only, inference resource có lock. Pipeline train vẫn đọc files, SQLite là projection hậu nghiệm chứ không âm thầm thay nguồn train.

**Hình 5.2. Kiến trúc hệ thống**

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

Nguồn: `docs/diagrams/architecture.mmd`. Sơ đồ có thể chỉnh sửa; lớp giao diện Streamlit Phase10 được giải thích bổ sung trong nội dung chương.


Sơ đồ5.2 lưu chi tiết backend ở Phase9 để truy vết quá trình hiện thực; các đường UI hiện tại được mô tả ở Hình5.1.

**Bảng 5.2. Phân công module thực tế**

| Module | Trách nhiệm |
|---|---|
| config, data_loader, data_audit | Paths/schema/keys/split và audit |
| preprocessing, stockout_handler, features, targets | Raw/effective/weights, as-of feature và nhãn |
| baselines, forecasting, model_training, models | Fit/inference/schema và multi-horizon estimators |
| inventory_state, inventory_engine, policies, optimization | Tồn/pipeline/timing/decision/grid |
| official_adapter, submission | So nguồn chính thức và đúng template order |
| experiment_tracking, metrics | Freeze/replay/manifest và metric |
| database, repositories | Schema/import/query/reconciliation |
| qa, validated_import, feature_panel_v2 | Boundary kiểm chứng và bản sửa không thay frozen research |
| dashboard/services, components, pages | Data/inference/scenario services và trình bày |

Nguồn: inventory source ở `source_read_inventory.json`. Coupling service tới FrozenForecaster trong script runner vẫn là nợ kỹ thuật; chưa refactor source frozen chỉ để sơ đồ đẹp hơn.

## 5.3. Use cases và các luồng xử lý

**Hình 5.3. Use case của lớp CLI/repository đã triển khai ở Phase9**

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

Nguồn: `docs/diagrams/use_cases.mmd`. Sơ đồ có thể chỉnh sửa; lớp giao diện Streamlit Phase10 được giải thích bổ sung trong nội dung chương.


Các use case lõi được truy cập qua CLI/Python và các màn hình tương ứng. Người vận hành audit/import; analyst tra cứu/dự báo/mô phỏng; reviewer so sánh và truy nguồn. UI không cung cấp mọi thao tác train hay import như một nút nghiệp vụ. Chi tiết precondition/postcondition/exception ở `docs/USE_CASE_SPECIFICATION.md`.

**Bảng 5.3. Đặc tả rút gọn use case đề xuất đặt hàng**

| Thành phần | Nội dung đã triển khai |
|---|---|
| Tiền điều kiện | Có run/artifact đúng checksum, origin và cặp hợp lệ, state/pipeline sẵn |
| Luồng chính | Chọn run/cặp/origin → tải inputs as-of → forecast/trace → so target−base → hiển thị/explain → export |
| Hậu điều kiện | Xem được receipts/target/orders; CSV đầy đủ template, không gửi đơn thật |
| Luồng lỗi | Thiếu model/DB/results hoặc scope rỗng: thông báo có hướng xử lý, không fake fallback |

Nguồn: `dashboard/services/decisions.py`, `src/order_explanation.py`, tests dashboard/submission. Export toàn bộ template không bị cắt theo SKU đang xem, tránh submission thiếu cặp.

**Hình 5.4. Activity nhập dữ liệu**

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

Nguồn: `docs/diagrams/activity_import.mmd`. Sơ đồ có thể chỉnh sửa; lớp giao diện Streamlit Phase10 được giải thích bổ sung trong nội dung chương.


Nhận xét: dữ liệu chỉ được commit sau validation và reconciliation; lỗi giữa transaction phải rollback, không để batch nửa chừng.

**Hình 5.5. Activity ra quyết định**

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

Nguồn: `docs/diagrams/activity_decision.mmd`. Sơ đồ có thể chỉnh sửa; lớp giao diện Streamlit Phase10 được giải thích bổ sung trong nội dung chương.


Nhận xét: lựa chọn policy không nhận realized demand tương lai. Simulator mới đọc demand sau khi quyết định được ghi ở runner chính thức.

**Hình 5.6. Sequence nhập snapshot**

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

Nguồn: `docs/diagrams/sequence_import.mmd`. Sơ đồ có thể chỉnh sửa; lớp giao diện Streamlit Phase10 được giải thích bổ sung trong nội dung chương.


Nhận xét: boundary Phase 11 bổ sung `validated_import` trước legacy importer trong sequence này; v1 giữ nguyên bytes để bảo toàn provenance. Reuse DB cần so values, không chỉ row counts.

**Hình 5.7. Sequence dự báo–đặt hàng**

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

Nguồn: `docs/diagrams/sequence_decision.mmd`. Sơ đồ có thể chỉnh sửa; lớp giao diện Streamlit Phase10 được giải thích bổ sung trong nội dung chương.


Nhận xét: forecast là đầu vào quyết định; actual dùng hậu kiểm/mô phỏng, không đi ngược vào feature của quyết định đã ghi.

## 5.4. Data flow và cơ sở dữ liệu

**Hình 5.8. DFD mức ngữ cảnh**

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

Nguồn: `docs/diagrams/dfd_context.mmd`. Sơ đồ có thể chỉnh sửa; lớp giao diện Streamlit Phase10 được giải thích bổ sung trong nội dung chương.


**Hình 5.9. DFD mức1**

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

Nguồn: `docs/diagrams/dfd_level1.mmd`. Sơ đồ có thể chỉnh sửa; lớp giao diện Streamlit Phase10 được giải thích bổ sung trong nội dung chương.


Nhận xét cho hai DFD: nguồn raw, artifacts generated và reports là các kho dữ liệu khác vai trò. DB không biến simulated inventory thành quan sát tồn kho doanh nghiệp.

**Hình 5.10. ERD database**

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

Nguồn: `docs/diagrams/erd.mmd`. Sơ đồ có thể chỉnh sửa; lớp giao diện Streamlit Phase10 được giải thích bổ sung trong nội dung chương.


SQLite được chọn vì quy mô local và khả năng kiểm constraint/truy vấn bằng file. Schema vật lý ở `database/schema.sql`, thiết kế logical/physical chi tiết tại `docs/DATABASE_DESIGN.md`. Các bảng STRICT có PK/FK/UNIQUE/CHECK và index phục vụ lọc run/cặp/time. WeeklySales và StockAvailability tách riêng; NULL giữ missing/unknown, không default0.

**Bảng 5.4. Grain và khóa chính của nhóm dữ liệu**

| Nhóm | Bảng và khóa tiêu biểu | Provenance |
|---|---|---|
| Thực thể/quan sát | Stores, Products, StoreProducts(SP), WeeklySales/StockAvailability(SP, date), RawInitialStates(SP, as_of) | Source artifact, split và calendar |
| Registry | Models, ModelArtifacts, InventoryPolicies, Artifacts, ImportBatches | Config/hash/cutoff/imported_at |
| Run context | SimulationRuns, RunModels, RunArtifacts | run_id/model_id/policy_id, flags scope, seed/commit |
| Forecasts | Run/model/policy+SP+origin+horizon+quantile | target/fit/flags cutoff, artifact; generation time nếu thật có |
| Inventory | InventoryStates(run, SP, as_of), InventoryPipeline(+arrival) | Generated/simulated, context qua FK |
| Orders/results/metrics | PurchaseOrders, SimulationResults, ExperimentMetrics | Decision/arrival/scoring period và source |

Nguồn: SQL schema/physical schema QA. Surrogate hay sentinel kỹ thuật không được nhầm là business keys: quantile−1 biểu diễn point forecast, horizon0 của metric là tổng hợp. Hierarchy snapshot có phụ thuộc bắc cầu nên không tuyên bố toàn schema đạt3NF/BCNF; đây là denormalization có chủ đích đã ghi lại.

DB hiện có 35 runs, 1.502.292 forecast rows và 818 metrics. Cùng số hàng chưa chứng minh đúng; QA so raw keys/values, official outputs, OOF và metric provenance. Không dùng import timestamp giả làm thời điểm forecast của OOF vốn không ghi timestamp đó.

## 5.5. UI/UX và hướng dẫn sử dụng

Giao diện tiếng Việt dùng navy/trắng/xám, xanh lá cho trạng thái tích cực và Plotly tương tác. Sidebar đồng bộ run/cửa hàng/sản phẩm/khoảng ngày; product phụ thuộc store để không chọn cặp không có thật. Filter theo tuần nghiệp vụ, không theo ngày máy chạy2026. Có loading, empty state và error state.

Các trang hiện có: Tổng quan; Khám phá; Chất lượng; Phân tích nhu cầu; Dự báo; Quản lý tồn kho; Đề xuất đặt hàng; Mô phỏng chính sách; So mô hình; What-if; Giải thích; Xuất báo cáo/giới thiệu. Tổng quan tính cost theo giao của bộ lọc với score window; không cộng setup vào primary score. Dự báo cho chọn origin và hiển thị actual sau origin như hậu kiểm, không như thông tin có trước khi đặt.

Trang orders thể hiện on-hand, transit, forecast H1–H3, projected stock, target, quantity và lý do. What-if cho đổi cost/L/safety/coverage/q/policy nhưng dùng historical MA26 và warm-up riêng; sidebar model không biến nó thành backtest final ML. Importance/SHAP hiện từ rolling OOF H1 với cutoff/sample ghi rõ; không phải local SHAP mọi SKU hoặc final weights.

Để chạy: `.venv/Scripts/python.exe -m streamlit run dashboard/app.py --server.address=127.0.0.1`. Chuẩn bị assets theo README; mở localhost, chọn scope, xem KPI trước khi thu hẹp cặp, rồi thử What-if và export. [Hướng dẫn chi tiết](../../docs/USER_MANUAL.md) và [kịch bản demo](../../docs/DEMO_SCRIPT.md) là phụ lục vận hành. Khi thiếu artifacts, app báo lỗi thay vì tạo random data. Các kiểm tra chức năng và giới hạn được lượng hóa ở Chương 6.
