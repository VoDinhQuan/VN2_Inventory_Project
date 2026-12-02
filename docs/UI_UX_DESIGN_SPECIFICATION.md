# VN2 Intelligence — Đặc tả Thiết kế UI/UX (`UI_UX_DESIGN_SPECIFICATION.md`)

> Đặc tả kiến trúc giao diện, luồng tương tác người dùng và cấu trúc thông tin của nền tảng **VN2 INTELLIGENCE** (*Retail Demand Forecasting & Inventory Optimization*) cho 12 trang chức năng trên Streamlit `1.67.0`.

---

## 1. Cấu trúc App Shell Toàn cục (`dashboard/app.py`)

### 1.1. Thanh điều hướng trái (Deep Navy Sidebar `#0F172A`)
- **Brand Logo** (`st.logo`): Logo vector `vn2_logo.svg` (thu gọn thành `vn2_icon.svg` ở chế độ thu hẹp/di động).
- **Phân nhóm 12 trang thành 5 khu vực nghiệp vụ**:
  1. **WORKSPACE**: `Tổng quan hệ thống` (`overview`, `:material/dashboard:`)
  2. **DATA INTELLIGENCE**: `Khám phá dữ liệu` (`explore`, `:material/table_chart:`), `Chất lượng dữ liệu` (`quality`, `:material/fact_check:`), `Phân tích nhu cầu` (`demand`, `:material/analytics:`)
  3. **FORECASTING**: `Dự báo nhu cầu` (`forecast`, `:material/timeline:`), `So sánh mô hình` (`compare`, `:material/compare_arrows:`), `Giải thích mô hình` (`explain`, `:material/psychology:`)
  4. **INVENTORY PLANNING**: `Quản lý tồn kho` (`inventory`, `:material/inventory_2:`), `Đề xuất đặt hàng` (`orders`, `:material/shopping_cart:`), `Mô phỏng và tối ưu chính sách` (`policies`, `:material/tune:`), `Phân tích What-if` (`whatif`, `:material/science:`)
  5. **REPORTING**: `Xuất báo cáo và giới thiệu` (`export`, `:material/description:`)
- **Sidebar Status Card**: Hiển thị tên hệ thống `VN2 Intelligence · DSS` cùng trạng thái nghiên cứu chính xác (`V1 Frozen`, `V2 Pending`), không chèn widget lọc nặng khiến người dùng phải cuộn dọc trên desktop.
- **Responsive Drawer**: Cấu hình `initial_sidebar_state="auto"` giữ sidebar mở mặc định trên Desktop (`1366px–1920px`) và tự thu gọn trên Mobile (`390×844`) để hiển thị trực tiếp nội dung chính.

### 1.2. Vùng đầu trang (`page_header` — `dashboard/components/layout.py`)
- **Breadcrumb**: `VN2 INTELLIGENCE / <SECTION> / <PAGE TITLE>`
- **Badge trạng thái**: `Dữ liệu mô phỏng lịch sử` (`info`) và `V1 Frozen · V2 Chưa triển khai` (`neutral`).
- **Tiêu đề trang**: Duy nhất một `st.title(page_title)` (`30px`, bold) kèm phụ đề nghiệp vụ.
- **Dải ngữ cảnh (Metadata Strip)**: `Phạm vi` (cửa hàng/sản phẩm/cặp), `Cấu hình` (`experiment_id · model_name · policy`), `Mốc` (`Score start → end`). Không hiển thị đồng hồ giả, thông báo giả hay người dùng ERP giả.

### 1.3. Thanh lọc toàn cục (`render_global_filter_bar` — `dashboard/components/filters.py`)
- Đặt ngay dưới `page_header` bên trong workspace (`.st-key-vn2_filter_bar`).
- **Các bộ lọc thực tế gắn với backend SQLite (`database/vn2.sqlite3`)**:
  - `Mô hình / chính sách` (`scope_run`): Chọn giữa 16 thực nghiệm V1 đã đóng băng.
  - `Cửa hàng` (`scope_store`): Tất cả hoặc lọc theo `store_id`.
  - `Sản phẩm` (`scope_product`): Cập nhật danh sách thực tế thuộc cửa hàng đã chọn (chỉ cặp tồn tại hợp lệ).
  - `Phạm vi tuần` (`scope_dates`): Khoảng ngày thứ Hai trong phạm vi 165 tuần VN2.
  - Popover `Phân khúc`: Lọc thêm theo `Nhóm sản phẩm` (`product_group`), `Phân hạng ABC–XYZ`, `Mẫu nhu cầu SBC` (`demand_segment`).
  - Nút `Đặt lại` (`_reset_filters`): Khôi phục phạm vi mặc định toàn hệ thống.
- Mọi bộ lọc giữ trạng thái qua `persist_state="session"` khi chuyển giữa 12 trang và **không bao giờ kích hoạt lại model training**.

---

## 2. Đặc tả Chi tiết 12 Trang Chức năng

### Trang 01 — `Tổng quan hệ thống` (`overview.py`)
- **Mục tiêu quyết định**: Nắm tổng chi phí tồn kho, mức độ phục vụ, độ chính xác dự báo và các đánh đổi chính trong 5 giây đầu.
- **Thành phần**:
  - 3 KPI phạm vi (`Cửa hàng`, `Sản phẩm`, `Cặp Store–Product`).
  - 6 KPI điều hành Score Window chia 2 hàng 3 cột: `Tổng chi phí`, `Giảm chi phí` (kèm Holding/Shortage), `Fill rate`, `Lost sales`, `Tồn bình quân`, `WAPE dự báo (H1–H3)` — có icon, delta đối chiếu với `EXP01` cùng phạm vi và sparkline tuần (`chart_type="area"`/`"line"`/`"bar"`).
  - `insights_grid`: 3 `InsightCard` tự động từ `dashboard/services/insights.py` (Đánh đổi Chi phí–Fill rate, Cấu trúc chi phí Holding/Shortage, Tập trung Lost sales nhóm đầu).
  - 4 biểu đồ Plotly: Diễn biến chi phí tuần (`Holding vs Shortage`), Cấu trúc chi phí lũy kế / Nhu cầu vs Phục vụ, Bảng đối chiếu 16 cấu hình (Scatter Pareto / Cost–Fill rate), và Top cặp Store–Product có rủi ro/lost sales cao nhất.
  - Bảng Top rủi ro + `MethodologyInfo`.

### Trang 02 — `Khám phá dữ liệu` (`explore.py`)
- Hiển thị thực tế danh mục VN2 (`67` cửa hàng, `297` sản phẩm, `599` cặp, `157` tuần lịch sử, `94.043` quan sát, độ phủ `100,00 %`).
- Tùy chọn xem kèm `Official Test (Week 1–8)` có dán nhãn hậu kiểm tách biệt.
- Biểu đồ xu hướng doanh số theo tuần, phân bố doanh số dương (`<= P99`), tổng hợp theo cấp phân cấp (`store_format`, `product_group`, `department_group`), đường cong Pareto đóng góp sản lượng, và `DataTable` tra cứu chi tiết.

### Trang 03 — `Chất lượng dữ liệu` (`quality.py`)
- 6 KPI kiểm định chia 2 hàng 3 cột: Tổng quan sát, Thiếu `sales`/`in_stock`, Trùng khóa/Giá trị âm, Quan sát `sales = 0`, Cờ `In Stock = False`, và Trạng thái kiểm định Phase 1 (`Đạt 11/11 checks` — không tự bịa điểm chất lượng).
- Trực quan hóa đối chiếu `Zero sales` vs `In Stock = False` (nhấn mạnh `30.097` ô `sales = 0` có cờ còn hàng `True`), phân bố tỷ lệ zero/stockout theo SKU, bảng audit từ `reports/data_audit/` và bộ kiểm tra SHA-256 trực tiếp trên tệp gốc (`reference/`, `database/vn2.sqlite3`, `models/`).

### Trang 04 — `Phân tích nhu cầu` (`demand.py`)
- 5 KPI phân tích (3+2 cột): Tổng sản lượng lịch sử, Nhu cầu TB/SKU-tuần, Tỷ lệ tuần bằng 0, Tỷ lệ cờ hết hàng, Tỷ trọng gián đoạn/thưa (`Intermittent`/`Lumpy`).
- 2 `InsightCard` từ `insights.py` (tính chất gián đoạn SBC và mức độ tập trung ABC).
- Biểu đồ phân đoạn **SBC (`ADI` vs `CV²`)** với hai ngưỡng chuẩn `1,32` và `0,49`, biểu đồ **Ma trận ABC–XYZ**, cấu trúc mùa vụ theo tuần ISO, hồ sơ chi tiết từng SKU và ghi chú chống data leakage (`DemandSegmenter` fit mô tả theo khoảng ngày đang xem, không rò rỉ vào tập train).

### Trang 05 — `Dự báo nhu cầu` (`forecast.py`)
- Điều khiển chọn `origin`, cặp `Store–Product` và cửa sổ lookback (`13/26/52/157` tuần).
- 5 KPI độ chính xác: `MAE`, `RMSE`, `WAPE`, `MASE (Official H0)` (chỉ hiển thị từ `ExperimentMetrics` khi xem toàn bộ 599 SKU), `Bias`.
- Biểu đồ chính `Lịch sử + Dự báo điểm H1–H3 + Actual hậu kiểm + Dải phân vị q0.1–q0.9` (dán nhãn trung thực là quantile thô chưa hiệu chỉnh), phân rã sai số theo Horizon (`H1`, `H2`, `H3`), và phân tích phần dư.

### Trang 06 — `Quản lý tồn kho` (`inventory.py`)
- `AlertPanel` công bố rõ đây là dữ liệu mô phỏng lịch sử, không phải tồn kho ERP thời gian thực.
- 6 KPI (2 hàng 3 cột) tại tuần snapshot chọn lọc: `On-hand Inventory`, `In-transit Inventory`, `Inventory Position`, `Dự kiến nhận tuần kế tiếp`, `Lost sales`, `Fill rate`.
- 4 biểu đồ: Vận động tồn kho/nhận hàng/đơn đặt/lost sales theo tuần, Cơ cấu Holding vs Shortage, Lịch hàng đang về (`InventoryPipeline`), và Top SKU biến động/rủi ro kèm bảng kiểm tra chi tiết.

### Trang 07 — `Đề xuất đặt hàng` (`orders.py`) — *Workbench Trọng tâm*
- Cho phép chọn `Forecast origin` (`2024-04-08` đến `2024-06-03`), lọc theo `Mức rủi ro (Heuristic)` và `Lọc đơn đặt` (`Tất cả` / `Cần đặt (>0)` / `Không đặt (=0)`).
- 6 KPI (2 hàng 3 cột): `Tồn kho tại origin`, `Hàng đang vận chuyển`, `Tổng đề xuất đặt hàng`, `Số SKU cần đặt hàng`, `SKU có rủi ro (Heuristic)`, `Tuần dự kiến nhận hàng`.
- `insights_grid` 3 thẻ phân tích đợt bổ sung hàng + `decision_flow_panel` 4 bước trực quan khớp đúng công thức policy (`official`, `fixed_wos`, `order_up_to`, `safety_stock`, `projected`, `quantile`).
- Biểu đồ phân bổ mức rủi ro, tập trung đơn đặt theo nhóm/cửa hàng, so sánh `Inventory Position vs Target Inventory` cho Top SKU đặt hàng.
- `DataTable` có tô màu ngữ nghĩa `risk_level` và tính năng **chọn dòng để truy vết** (`recommendation_card` + `decision_trace_panel` thay số trực tiếp vào công thức + pipeline breakdown).
- Xuất file CSV đúng thứ tự 599 cặp `Store–Product` và kiểu số nguyên không âm theo template VN2.

### Trang 08 — `Mô phỏng và tối ưu chính sách` (`policies.py`)
- `AlertPanel` nêu rõ tính năng tối ưu ràng buộc Service-Level V2 **chưa triển khai**, trang hiện tại phân tích đối chứng 16 cấu hình V1 đã khóa và grid lịch sử MA26.
- Chế độ mục tiêu (`Chi phí tối thiểu`, `Dịch vụ cao nhất`, `Cân bằng Cost–Service`) chọn Top 1 từ dữ liệu thực, 6 KPI (2 hàng 3 cột), `insights_grid` về đường biên Pareto thực nghiệm (`3/16` điểm không bị trội: `EXP03`, `EXP02`, `EXP01`), biểu đồ Pareto Cost–Fill rate và bề mặt nhạy grid chính sách trên `MA26` lịch sử.

### Trang 09 — `So sánh mô hình` (`compare.py`)
- `AlertPanel` trung lập khoa học: không tự mặc định ML thắng Baseline.
- 4 `ModelCard` đồng chiều cao (`EXP03` Cost thấp nhất, `EXP01` Fill rate cao nhất, `EXP01` MAE Test thấp nhất, `EXP06S` ML Cost thấp nhất).
- Sắp xếp Leaderboard 16 thực nghiệm (kết hợp Forecast metrics + Inventory cost + `decision_runtime_s`), chọn thước đo biểu đồ (`MAE`, `RMSE`, `WAPE`, `Bias`, `total_cost`), scatter Độ chính xác vs Chi phí tồn kho, hiệu năng theo Horizon và Heatmap đối chứng.

### Trang 10 — `Phân tích What-if` (`whatif.py`)
- Form cấu hình kịch bản (`holding_cost`, `shortage_cost`, `lead_time`, `safety_factor`, `coverage`, `quantile`, `policy`) chạy trực tiếp bộ mô phỏng `vn2` với 26 tuần warm-up trên dữ liệu lịch sử thực tế.
- So sánh Trước (`Baseline MA26`) vs Sau (`Candidate Scenario`) qua 5 KPI (3+2 cột có delta tường minh), `comparison_card`, biểu đồ so sánh chi phí/diễn biến tuần và bảng chi tiết xuất CSV.

### Trang 11 — `Giải thích mô hình` (`explain.py`)
- Nhận diện tự động mô hình hiện tại: nếu là Statistical/Heuristic (`official`, `ma_26`, `croston`, `sba`), hiển thị công thức giải tích thay vì SHAP giả.
- Với mô hình cây (`LightGBM`, `CatBoost`), hiển thị cảnh báo phân biệt ranh giới **Rolling OOF H1 vs Final Model Weights**, chia 3 tab: Global Feature Importance & 5 nhóm đặc trưng, Local SHAP cho từng SKU trong 256 mẫu đã lưu, và Learning Curves / Phân tích lỗi lớn.

### Trang 12 — `Xuất báo cáo và giới thiệu` (`export.py`)
- Chia 3 tab: **Export Center** (ZIP tổng hợp + provenance JSON + User Manual Markdown + 4 báo cáo CSV chuyên đề tuân thủ bộ lọc hiện tại), **Phương pháp luận & Kiến trúc**, và **Thông tin Đề tài & Giới hạn**.

---

## 3. Chiến lược Hiệu năng (`dashboard/services/data.py`)

- Thay thế các lần đọc toàn bảng `SimulationResults` (76.672 dòng cho 16 run) bằng truy vấn đẩy điều kiện về SQLite (tận dụng các chỉ mục có sẵn trong `database/schema.sql`):
  - `run_results(stamp, run_id, scope)` chỉ đọc kết quả của 1 `run_id` và lọc điều kiện tại SQL.
  - `comparison(stamp, scope)` tổng hợp chi phí và `fill_rate` bằng `SUM`/`GROUP BY` trong SQLite theo `pair_keys` và `week_start`.
  - `official_forecast_metrics_by_run(stamp, scope)` tính `MAE`, `RMSE`, `WAPE`, `Bias` trên tầng SQL thay vì kéo toàn bộ bảng `Forecasts` về Python.
  - `forecasts_for_sku(stamp, run_id, store, product)` dùng index `ix_forecasts_lookup` cho biểu đồ chi tiết SKU.
- Giảm tổng thời gian tải tuần tự cả 12 trang từ **77,463 giây (Before)** xuống **69,529 giây (After)** và giảm tải bộ test dashboard từ **141,21 giây** xuống còn ~**93 giây**, mặc dù giao diện mới bổ sung nhiều KPI, Insights Engine và biểu đồ phân tích hơn đáng kể.
