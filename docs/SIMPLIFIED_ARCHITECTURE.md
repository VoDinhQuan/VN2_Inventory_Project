# Kiến trúc dễ đọc — Graduation Final

Ngày 03/12/2026. Tài liệu này cung cấp đường đọc ngắn cho hệ thống hiện có. Không thay cấu trúc thư mục, schema SQLite, đường dẫn bundle hoặc mã được pickle tham chiếu.

## 1. Một luồng chính

```mermaid
flowchart LR
    A[CSV VN2 gốc] --> B[Loader và kiểm định]
    B --> C[Historical long đã kiểm SHA]
    C --> D[Tiền xử lý và feature as-of]
    D --> E[LightGBM / CatBoost H1-H3]
    E --> F[Forecast artifacts]
    F --> G[Order-up-to và pipeline]
    G --> H[Simulator lost sales]
    H --> I[Kết quả đã khóa]
    I --> J[SQLite chỉ đọc]
    J --> K[VN2 Intelligence: 6 trang]
```

Các mũi tên huấn luyện/mô phỏng mô tả pipeline nghiên cứu đã chạy. Khi mở website, ứng dụng đọc SQLite/artifacts và dùng cache; không chạy lại toàn bộ pipeline. What-if là nhánh mô phỏng lịch sử được kích hoạt riêng bằng nút.

## 2. Đọc file theo đúng nhiệm vụ

| Nhóm | File nên đọc trước | Trách nhiệm |
|---|---|---|
| Đầu vào | `src/config.py`, `src/data_loader.py` | Đường dẫn tương đối, schema, khóa Store–Product, lịch tuần và tách historical/test |
| Tiền xử lý | `src/preprocessing.py`, `src/stockout_handler.py` | Cắt as-of trước xử lý; giữ raw, cờ nullable, raw/mask |
| Đặc trưng | `src/features.py`, `src/feature_pipeline.py`, `src/forecasting.py` | API tham chiếu và panel vector hóa V1; cùng quy ước origin/lag/scale trên lịch đầy đủ |
| Đối chứng | `src/baselines.py`, `src/backtesting.py` | MA26, Croston, rolling validation |
| Học máy | `src/model_training.py`, `src/models/lightgbm_model.py`, `src/models/catboost_model.py` | Direct H1–H3, schema categorical, temporal early stopping và refit |
| Lưu/đọc model | `src/model_registry.py`, `models/phase6/` | Bundle gồm estimator, schema, cutoff, params và metadata; chỉ load tài sản tin cậy đúng SHA |
| Đơn hàng | `src/policies/__init__.py`, `src/inventory_state.py` | Target ba tuần, inventory position và pipeline theo tuần nhận |
| Mô phỏng | `src/inventory_engine.py`, `src/official_adapter.py` | Conservation, lost sales, cost; parity trên cùng đơn |
| Đánh giá | `src/metrics.py`, `src/qa.py`, `results/` | Sai số và chi phí đúng phạm vi, journal/manifest |
| Database | `src/database.py`, `src/repositories/`, `database/schema.sql` | Projection của nguồn/kết quả, khóa và provenance |
| Website | `dashboard/graduation_app.py`, `dashboard/graduation/views.py` | Điều hướng và bố cục sáu trang |
| Service UI | `dashboard/services/data.py`, `graduation.py`, `professional.py`, `decisions.py` | SQL/cache, scope, so sánh và giải thích quyết định |
| Điểm mở ứng dụng | `run_dashboard.bat` | Double-click bằng chuột, dùng đúng venv và entry hiện tại |

Đường đọc tối thiểu: loader → preprocessing → forecasting/InputSchema → model_training → policies/InventoryState → inventory_engine → graduation service → sáu view. Chỉ đọc nhánh nâng cao khi cần giải thích một phụ lục.

## 3. Chính, nâng cao và legacy

**Luồng trình bày chính:** Official Benchmark, MA26, Croston, LightGBM Mask + Scaling, CatBoost Raw + Scaling; Order-up-to là policy trọng tâm, Benchmark có policy riêng.

**Nâng cao vẫn hoạt động:** SBA/ETS/seasonal naive, quantile, SHAP, ABC–XYZ/SBC, safety stock, projected, fixed weeks of supply, sensitivity và What-if. Chúng không bị xóa khỏi database, artifacts hoặc các mục mở rộng. Full 16 cấu hình vẫn giữ.

**Thành phần giữ để truy xuất:** `dashboard/app.py` và 12 trang Enterprise là entry cũ còn dùng được. `scripts/train_models.py` và runner Official Test V1 là mã nghiên cứu đã khóa, có giả định canonical/hardcode; không coi đổi một trường YAML là đã tạo mô hình mới. `src/feature_panel_v2.py` là correction riêng cho ADI khi thiếu dữ liệu, chưa được thay vào trọng số V1. Nó không chứng minh đã hoàn thành nghiên cứu Phase 14–20.

Có hai nơi tạo feature: API tham chiếu phục vụ inference và panel vector hóa phục vụ training V1. Đây là một ranh giới cần kiểm tính tương đương, không nên gộp/xóa khi chưa có protocol migration. `FrozenForecaster` nằm trong script runner nhưng được UI service tái sử dụng; chuyển lớp này có thể ảnh hưởng imports, nên nhiệm vụ hiện tại chỉ giải thích và kiểm nó.

`module_inventory.csv` trong audit mới liệt kê imports/definitions của mọi file Python được rà soát. Một module không xuất hiện trên đồ thị import tĩnh chưa đủ căn cứ xóa: ứng dụng còn `runpy`, page routing và bundle deserialization.

## 4. SQLite và nguồn gốc dữ liệu

```mermaid
erDiagram
    Stores ||--o{ StoreProducts : includes
    Products ||--o{ StoreProducts : includes
    StoreProducts ||--o{ WeeklySales : observed
    StoreProducts ||--o{ StockAvailability : observed
    StoreProducts ||--o{ RawInitialStates : source
    Models ||--o{ ModelArtifacts : serialized
    Models ||--o{ Forecasts : predicts
    InventoryPolicies ||--o{ SimulationRuns : uses
    SimulationRuns ||--o{ Forecasts : contains
    SimulationRuns ||--o{ InventoryStates : generates
    SimulationRuns ||--o{ InventoryPipeline : schedules
    SimulationRuns ||--o{ PurchaseOrders : records
    SimulationRuns ||--o{ SimulationResults : evaluates
    SimulationRuns ||--o{ ExperimentMetrics : summarizes
```

Đây là ERD giản lược các quan hệ nghiệp vụ; schema vật lý đầy đủ có thêm `Weeks`, `Artifacts`, các bảng liên kết và metadata import. Nguồn xác định PK/FK/index là `database/schema.sql` cùng physical inventory được kiểm trên SQLite thật, không dùng sơ đồ này thay DDL.

`RawInitialStates` là snapshot nguồn Week 0. `InventoryStates`/`InventoryPipeline` phản ánh các tuần mô phỏng được lưu; khi đối chiếu tuần đầu phải lấy tồn và hai slot pipeline ban đầu từ raw snapshot. Không tự điền pipeline ban đầu bằng 0 vì bảng generated chưa có Week 0.

Forecast có `run_id`, `model_id`, origin/target/horizon; kết quả/order gắn với run và policy thông qua khóa đã có. Không đổi schema để nhân bản kết quả. `historical`, `official_test` và `historical_what_if_not_official` cần được đọc theo scope gốc.

## 5. Ba việc sinh viên thường làm

1. **Mở phần mềm:** double-click `run_dashboard.bat`.
2. **Kiểm chứng bản bàn giao:** chạy script kiểm chứng chỉ đọc theo README; đọc kết quả mới và XML, không chỉ mở log cũ.
3. **Tìm nguồn một số:** từ bảng báo cáo → CSV trích xuất → nguồn artifact/SHA → manifest/SQLite. Không lấy ảnh biểu đồ làm nguồn duy nhất.

Huấn luyện lại và tái chạy Official Test là thao tác nghiên cứu riêng có thể ghi đè đầu ra legacy. Hướng dẫn này không yêu cầu thực hiện chúng để demo. Hệ thống local chưa có ERP, thanh toán, nhà cung cấp, phân quyền hoặc đồng bộ thời gian thực.
