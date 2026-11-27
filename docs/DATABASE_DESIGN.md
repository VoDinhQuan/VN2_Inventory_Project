# Thiết kế cơ sở dữ liệu — SQLite

## 1. Phạm vi và nguồn sự thật

SQLite là projection truy vấn của dữ liệu/artifacts đã kiểm định, không phải nguồn thay thế làm thay đổi thí nghiệm. File gốc, frozen manifests và bundles vẫn giữ nguyên ngoài DB. Phase 9 import toàn bộ observations lịch sử + test đã reveal, initial source snapshot, canonical 16 experiment Phase 8; tùy chọn OOF Phase 5–6 được chạy thật. Các bảng Phase 7/ablation/sensitivity được catalogue artifact để giữ nguyên scope, không ghép thành official cost hoặc tự tái tạo kết quả chưa lưu.

Nguồn Sales lịch sử là Week0; nguồn 8 tuần test là 8 cột mới của Week8 snapshot sau evaluation. Không nối chồng 9 snapshot cumulative. Flags lấy In Stock và tách split theo ngày. Import đối chiếu với verified historical_long và revealed_actuals của run đã hoàn tất; không tự điền missing hoặc phát sinh cặp.

## 2. Mô hình khái niệm và logical schema

[ERD chỉnh sửa được](diagrams/erd.mmd). Tên dưới đây là tên SQL thật; `SP` viết tắt cặp `(store_id,product_id)` chỉ trong phần giải thích, không phải một surrogate ID mới.

| Bảng | Grain và primary key | Quan hệ/ý nghĩa chính |
|---|---|---|
| SchemaInfo | Một dòng, singleton=1 | Version và fingerprint schema |
| ImportBatches | batch_id; unique fingerprint | Snapshot inputs/options đã commit, imported_at UTC, audit JSON |
| Artifacts | artifact_id; unique(path,sha256) | Đường tương đối/hash/kind, FK batch; raw/processed/generated/model/protocol/source |
| Weeks | week_start | Calendar Monday; unique(date,split); historical/official_test/projection |
| Stores | store_id | StoreFormat và Format đúng Master; FK source artifact |
| Products | product_id | ProductGroup/Division/Department/DepartmentGroup; FK source |
| StoreProducts | SP | FK stores/products; unique template_ordinal; chỉ 599 cặp thực |
| WeeklySales | SP + week_start | Nullable raw observed units, split, FK calendar/SP/source |
| StockAvailability | SP + week_start | Nullable 0/1 flag, split, FK calendar/SP/source |
| RawInitialStates | SP + as_of_week | Toàn bộ 10 trường nguồn ngoài SP; snapshot Week0, không giả lập lịch sử |
| Models | model_id | Algorithm/final/rolling_oof, family/config/cutoff/source |
| ModelArtifacts | model_id + artifact_id | Bundle theo horizon và fit cutoff; không lưu pickle blob |
| InventoryPolicies | policy_id | Family và snapshot tham số JSON có nguồn; inactive knobs có thể vẫn nằm trong snapshot |
| SimulationRuns | run_id; unique(source_run_id,experiment_id) | Primary model/policy, scope/flags/cost/L/review/score window/seed/commit/batch |
| RunModels | run_id + model_id + policy_id | Context primary/quantile auxiliary; FK(run,policy) chặn gán sai policy |
| RunArtifacts | run_id + artifact_id | Catalogue artifacts liên quan để truy vết; link không hàm ý mọi file là input của predictor |
| Forecasts | run/model/policy + SP + origin + horizon + quantile | Value, target, fit/flags cutoff, recorded generation time, source; context FK |
| InventoryStates | run_id + SP + as_of_week | Generated end inventory/cumulative costs; context/source |
| InventoryPipeline | run_id + SP + as_of_week + arrival_week | Normalized future receipts snapshot; FK generated state |
| PurchaseOrders | run_id + SP + decision_week | Simulated line quantity, model/policy/origin/arrival/time/source |
| SimulationResults | run_id + SP + week_start | Receipts/start/demand/served/lost/costs; FK generated state và context |
| ExperimentMetrics | run/model/policy + metric_name + scope + horizon + quantile | Value/unit/sample count/report period/source; context FK |

`RunModels` cho phép run dùng primary point model và auxiliary quantile model đúng provenance. EXP08 auxiliary cập nhật flags được lưu; không gán q outputs này cho EXP08N (chưa có artifact q riêng của kịch bản thiếu cờ). Point forecasts của hai scenario vẫn có context riêng. Model final và rolling OOF không dùng chung ID. Một `forecast_only` policy với name `not_applicable` chỉ biểu thị OOF không có policy tồn kho; không sinh SimulationResults/Orders giả cho các run này.

Bảng quan sát không có run_id/model_id/policy_id vì tồn tại độc lập thí nghiệm; các fact generated chính có đầy đủ context. InventoryPipeline kế thừa context thông qua FK InventoryStates, không nhân bản model/policy trên mỗi dòng pipeline. RunCostSummary trả primary model/policy và score window từ SimulationRuns.

## 3. Chuẩn hóa và lựa chọn có chủ đích

Tách StoreProducts tránh lặp store/product attributes trên từng quan sát và không sinh Cartesian product. Sales/availability tách riêng để giữ missing khác zero và unknown khác False. Initial source tách generated InventoryStates; không áp start−served=end lên placeholder ban đầu. Weekly generated result không lưu end_inventory lần nữa mà join InventoryStates; pipeline là bảng arrival rows thay vì giới hạn hai cột trong thiết kế tổng quát.

Hierarchy codes nằm cùng Products/Stores để đơn giản hóa schema đồ án, vẫn validate functional dependencies trước import. Vì có ProductGroup→Division→Department→DepartmentGroup và StoreFormat→Format, phần hierarchy là denormalization có chủ đích, không tuyên bố toàn schema đạt 3NF/BCNF. Đây là snapshot static do Master không có effective date; chưa hỗ trợ slowly changing dimensions hoặc suy diễn lịch sử hierarchy.

## 4. Kiểu dữ liệu và quy ước thời gian

- SQL STRICT: IDs/quantities INTEGER; chi phí/dự báo/metric REAL; dates/timestamps/JSON TEXT. JSON checked bằng json_valid. SQLite INTEGER key phù hợp mã số ẩn danh, không làm feature liên tục. Không lưu tên/địa chỉ/giá không có nguồn.
- week_start là ISO YYYY-MM-DD, canonical Monday qua Weeks CHECK. Các date fact là FK tới Weeks. Hai tuần projection sau Week8 phục vụ terminal pipeline, không có observed sales/stock flag giả. CSV cùng business week khác timestamp máy chạy 2026.
- forecast_origin là completed week mới nhất có thông tin, target=origin+7×horizon; fit_cutoff≤origin; flags_available_through≤origin. Với official forecasts, generated_at lưu timestamp **commit quyết định của batch** từ journal, không phải phép đo thời điểm inference từng dòng. generated_at NULL nếu artifacts OOF không ghi timestamp thực, không lấy giờ import giả làm giờ dự báo. imported_at riêng ở batch.
- Point quantile=-1, metric horizon=0 là sentinel kỹ thuật để unique key không bị lỗ hổng NULL uniqueness. Các forecast H chỉ 1–3; quantile hợp lệ trong (0,1). prediction_raw chỉ lưu khi artifact thực có để giữ rearrangement provenance.
- NULL raw unit/flag là unknown/missing; không default 0. Chi phí/demand quantities finite, nonnegative; units integer do STRICT. REAL có sai số floating point; đối soát monetary aggregate dùng atol 1e-8, không làm tròn hàng loạt để ép khớp score.

## 5. Physical schema, constraints và indexes

DDL executable duy nhất: [database/schema.sql](../database/schema.sql). `SchemaInfo` lưu SHA-256 của DDL và `PRAGMA user_version=1`; initialize cùng version/hash là idempotent, khác thì báo lỗi. Không có migration âm thầm.

PK và unique như logical table trên. Composite FK context chặn result gán model/policy không thuộc run; FK SP chặn cặp chưa tồn tại; FK date/split chặn gắn test week vào historical. SQLite không tự bật FK, vì vậy `connect()` luôn `PRAGMA foreign_keys=ON`. Không ON DELETE CASCADE; mặc định NO ACTION tránh xóa dây chuyền provenance.

CHECK quan trọng: nonnegative/finite; nullable boolean chỉ 0/1; forecast alignment; fit/flags cutoff; order origin lệch decision 7 ngày; arrival không trước decision; pipeline arrival sau snapshot; served+lost=demand và served≤start; score period không đảo; status đơn chỉ simulated. Cross-table cost rate, lead-time days và conservation end-state được kiểm tra bằng importer/reconciliation/tests, không tuyên bố các CHECK cục bộ đã tự chứng minh toàn bộ nghiệp vụ.

| Index thêm ngoài PK/unique | Query phục vụ |
|---|---|
| ix_storeproducts_product(product_id,store_id) | Drill down sản phẩm qua cửa hàng |
| ix_sales_split_week(split,week_start,store_id,product_id) | Lịch sử/test as-of và tổng theo tuần |
| ix_stock_split_week(split,week_start,store_id,product_id) | Flags đúng split/cutoff |
| ix_forecasts_lookup(run_id,store_id,product_id,target_week,horizon) | Tra forecast theo SKU/date |
| ix_forecasts_model(model_id,forecast_origin) | Model/origin lineage |
| ix_states_week(run_id,as_of_week) | Trajectory/position |
| ix_results_week(run_id,week_start) | Aggregate cost theo score window |
| ix_orders_arrival(run_id,arrival_week) | Hàng đang về/đơn theo arrival |
| ix_metrics_compare(scope,metric_name,horizon,run_id) | Bảng so sánh metric đúng scope |

Views: HistoricalObservations luôn split historical; InventoryPositions=on_hand+sum(pipeline); RunCostSummary aggregate trong score_start..score_end, fill có NULLIF khi demand=0. Không cộng setup vào score. Default PK B-tree/unique indexes do SQLite tạo; số liệu size/runtime thật ở báo cáo nghiệm thu, không dự đoán performance từ sơ đồ.

## 6. Transaction, idempotence và provenance

ImportBatches fingerprint từ SHA-256 inputs và options. Một database Phase9 chứa một projection đã đóng băng; cùng inputs trả summary sau kiểm tra counts/integrity, không duplicate. Khác input/options phải dùng DB mới. Metadata SchemaInfo được tạo atomic riêng; transaction import thất bại rollback batch/dimensions/facts nhưng giữ schema rỗng hợp lệ. Các quyết định/scenario không cập nhật đè.

Run/source artifacts lưu cả manifest, events và submissions hash; trước import xác minh completed journal, commit trước reveal, model/raw frozen checks, original result handover hashes. Cuối import kiểm tra SHA-256 input/reference không đổi. Các summary/CSV lịch sử từng có cùng baseline comparison được catalogue nhưng chỉ nhập metric canonical Phase5 một lần, không duplicate như Phase6 model mới.

Truy vết ví dụ: ExperimentMetrics(run/model/policy) → SimulationRuns(score window/commit) → RunModels/Models → ModelArtifacts → Artifacts(path,sha256), và fact.source_artifact_id → file gốc. Forecast row còn có origin/target/fit cutoff; PurchaseOrders có business decision/arrival và journal recorded_at. RunArtifacts là tập bằng chứng chung, không suy rằng file test đã là training input.

## 7. Lệnh sử dụng

```powershell
.venv\Scripts\python.exe scripts/init_database.py
.venv\Scripts\python.exe scripts/import_results.py --include-validation
.venv\Scripts\python.exe -m pytest -q
```

Nếu dùng DB đã import không validation thì không thêm tùy chọn validation vào cùng snapshot; chọn `--db database/another.sqlite3`. Default `database/vn2.sqlite3`, đường tương đối luôn theo ROOT; `VN2_DB_PATH` hoặc `--db` có thể đổi. Không có thao tác xóa DB hoặc force overwrite trong CLI. Dùng connection read-only để tra cứu, lưu ý opt-in test không thay thế security.

## 8. Physical column inventory tự động

Danh sách cột/type/nullability/PK/FK lấy trực tiếp bằng PRAGMA sau import được lưu trong `reports/database/physical_schema.json` và `reports/database/physical_schema.md`. Nó bổ sung DDL ở trên để tránh một schema tài liệu khác code. Report còn lưu sqlite_master indexes/views và row counts đối soát. Mermaid ERD tập trung quan hệ chính; FK ngày/provenance đầy đủ xem DDL/PRAGMA inventory.
