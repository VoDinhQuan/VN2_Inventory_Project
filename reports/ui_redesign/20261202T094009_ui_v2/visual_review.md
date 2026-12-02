# Báo cáo Đánh giá Trực quan Before vs After (`visual_review.md`)

- **Run ID:** `20261202T094009_ui_v2`
- **Nhánh Git:** `ui/enterprise-dashboard-redesign`
- **Thời điểm chụp After cuối cùng (UTC):** `2026-12-02T10:25:34.243192+00:00`
- **Smoke Test Agent API (`scripts/smoke_dashboard.py`):** `returncode = 0` (`28` checks / `12` pages / `6` downloads HTTP 200, `0` lỗi backend)
- **Lỗi JavaScript trên trình duyệt (Chrome Headless CDP):** `0` (`js_exceptions: []`)

---

## 1. Đối chiếu trực quan Before vs After

### 1.1. App Shell, Điều hướng & Bộ lọc toàn cục
- **Before ([`before/overview_desktop_1440.png`](before/overview_desktop_1440.png))**:
  - Sidebar nền xám nhạt mặc định của Streamlit, liệt kê phẳng 12 liên kết không phân nhóm.
  - Bộ lọc dùng chung (`Mô hình / chính sách`, `Cửa hàng`, `Sản phẩm`) bị đẩy xuống tận nửa dưới sidebar; ở màn hình `1440×900`, chọn `Sản phẩm` chạm mép dưới khiến người dùng dễ bỏ sót hoặc phải cuộn sidebar.
  - Khoảng trắng đầu trang lớn; tiêu đề không có breadcrumb hệ thống, badge trạng thái nguồn dữ liệu hay dải ngữ cảnh cấu hình.
- **After ([`after/overview_desktop_1440.png`](after/overview_desktop_1440.png))**:
  - Sidebar Deep Navy `#0F172A`, logo thương hiệu **VN2 INTELLIGENCE** (`vn2_logo.svg`), 5 nhóm điều hướng rõ ràng (`WORKSPACE`, `DATA INTELLIGENCE`, `FORECASTING`, `INVENTORY PLANNING`, `REPORTING`) và thẻ trạng thái `V1 Frozen` / `V2 Pending`.
  - Vùng đầu trang gọn (`.st-key-vn2_top_header`) gồm Breadcrumb, badge `Dữ liệu mô phỏng lịch sử`, duy nhất một `H1`, phụ đề và Metadata Strip (`Phạm vi`, `Cấu hình`, `Mốc Score`).
  - Thanh **Global Filter Bar** (`.st-key-vn2_filter_bar`) đặt cố định ngay trên đầu workspace gồm `Mô hình / chính sách`, `Cửa hàng`, `Sản phẩm`, `Phạm vi tuần`, Popover `Phân khúc` và nút `Đặt lại`, duy trì trạng thái xuyên suốt 12 trang.

### 1.2. Trọng tâm nghiệp vụ — Executive Overview & Smart Replenishment
- **Tổng quan hệ thống (`overview`)**:
  - Before: 9 ô số đơn giản, không có đối chiếu benchmark theo cùng phạm vi, không có sparkline, không có bảng Insights, không có biểu đồ nào nhìn thấy trong khung `900px` đầu tiên (`plotly = 1`).
  - After: 3 KPI phạm vi + 6 KPI điều hành bố trí lưới `3×2` kèm icon, delta chuẩn xác so với `EXP01` và sparkline tuần; bên dưới là lưới 3 thẻ **Executive Insights** tự động và 4 biểu đồ Plotly (`plotly = 4`).
- **Đề xuất đặt hàng (`orders`)**:
  - Before ([`before/orders_desktop_1440.png`](before/orders_desktop_1440.png)): 6 metric thô và bảng kỹ thuật dày số thập phân (`0.6848`, `3.8517`), không có phân loại rủi ro, không có sơ đồ luồng quyết định, `plotly = 0`.
  - After ([`after/orders_desktop_1440.png`](after/orders_desktop_1440.png)): 6 KPI phân cấp rõ, 3 thẻ Insight đợt đặt hàng, sơ đồ **Inventory Decision Flow 4 bước** khớp đúng công thức policy đang chọn, 3 biểu đồ rủi ro/tập trung/Inventory Position (`plotly = 3`), bảng `DataTable` có tô màu mức rủi ro heuristic và chi tiết thay số công thức khi chọn dòng.

### 1.3. Tổng kết các lỗi bố cục đã phát hiện & khắc phục qua vòng kiểm tra ảnh
1. **Cắt chữ KPI trên lưới 5–6 cột (`policies`, `explore`, `demand`)**: Đã tách sang lưới 3 cột/hàng và rút gọn nhãn tiêu đề hợp lý → hết hoàn toàn hiện tượng cắt chữ `E...` / `...`.
2. **Mũi tên delta giả trên chuỗi tiếng Việt (`orders`, `quality`, `policies`, `explore`, `whatif`)**: Streamlit `1.67.0` phân tích dấu phẩy trong số định dạng Việt Nam và chuỗi ký tự dẫn đến vẽ mũi tên `↑`/`↓` ngoài ý muốn → Đã truyền tường minh `delta_arrow="off"` cho nhãn trung tính và `delta=0` khi chênh lệch bằng 0.
3. **Lệch chiều cao thẻ đa cột (`compare`, `insights`) & khoảng trống thừa (`explain`)**: Chuẩn hóa `min-height: 178px` có điều kiện khi `model_card` chứa metrics và `min-height: 168px` cho `insight_card`; khi `model_card` ở chế độ đơn trên trang `explain` không có metrics thì tự co gọn tự nhiên (`after/explain_desktop_1440.png`).
4. **Sidebar che màn hình di động (`390×844`)**: Đổi `initial_sidebar_state` từ `"expanded"` sang `"auto"` giúp desktop mở sẵn sidebar và mobile tự động thu gọn sidebar sau biểu tượng drawer, hiển thị trọn vẹn header và bộ lọc (`mobile/overview_390x844.png`, `mobile/orders_390x844.png`).

---

## 2. Kết quả Kiểm tra Đa kích thước Màn hình (`after_audit.json`)

| Viewport | Trang kiểm tra | `scrollWidth <= viewport` | Tràn ngang (`overflow`) | Trạng thái |
|---|---|---|---|---|
| Desktop `1440×900` | Toàn bộ 12 trang | `1440 <= 1440` | Không (`0` lỗi) | Đạt |
| Desktop `1920×1080` | `overview`, `orders` | `1920 <= 1920` | Không (`0` lỗi) | Đạt |
| Laptop `1366×768` | `overview`, `orders` | `1366 <= 1366` | Không (`0` lỗi) | Đạt |
| Tablet `768×1024` | `overview`, `orders` | `768 <= 768` | Không (`0` lỗi) | Đạt |
| Mobile `390×844` | `overview`, `orders`, `forecast`, `policies` | `390 <= 390` | Không (`0` lỗi) | Đạt |

*Lưu ý nhỏ ở chế độ rất hẹp `768×1024` / `1366×768`: một số nhãn phụ trên thanh bộ lọc 6 cột (`Cửa hàng`, `Phân khúc`) hoặc nút thứ 3 của segmented control trong `orders` ở `768px` có dấu `...` nhẹ do giữ 1 hàng lọc gọn trên desktop, nhưng không gây tràn khung (`scrollWidth == viewport`) và vẫn thao tác đầy đủ.*

---

## 3. So sánh Hiệu năng Thực thi Trước vs Sau (`performance_report.json`)

| Trang | Trước (`s`) | Sau (`s`) | Chênh lệch (`s`) | Biểu đồ Plotly (`Before → After`) |
|---|---:|---:|---:|---:|
| `overview` | 7,864 | 7,161 | -0,703 | 1 → 4 |
| `explore` | 4,574 | 6,406 | +1,832 | 2 → 5 |
| `quality` | 3,186 | 5,672 | +2,486 | 1 → 2 |
| `demand` | 5,297 | 5,418 | +0,121 | 4 → 5 |
| `forecast` | 4,774 | 5,879 | +1,105 | 1 → 3 |
| `inventory` | 3,359 | 5,108 | +1,749 | 1 → 4 |
| `orders` | 10,643 | 5,617 | -5,026 | 0 → 3 |
| `policies` | 6,724 | 5,152 | -1,572 | 1 → 2 |
| `compare` | 11,820 | 5,580 | -6,240 | 2 → 4 |
| `whatif` | 5,089 | 4,926 | -0,163 | 0 → 2 |
| `explain` | 4,906 | 4,438 | -0,468 | 0 → 0 |
| `export` | 9,227 | 5,615 | -3,612 | 0 → 0 |
| **Tổng 12 trang** | **77,463** | **66,972** | **-10,491 (-13,5%)** | **13 → 34 biểu đồ** |
