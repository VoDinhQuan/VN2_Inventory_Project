# Hướng dẫn sử dụng VN2 Intelligence (UI V2)

> Tài liệu hướng dẫn vận hành **VN2 Intelligence — Retail Demand Forecasting & Inventory Optimization** (Phiên bản giao diện V2 Enterprise). Hệ thống đóng vai trò nền tảng hỗ trợ ra quyết định (Decision Support System) phục vụ nghiên cứu thực nghiệm và trình diễn bảo vệ đề tài trên bộ dữ liệu VN2.

---

## 1. Khởi động hệ thống

Từ thư mục gốc dự án (`VN2_Inventory_Project`), chạy một trong hai lệnh sau:

- **Windows Batch (khuyến nghị):**
  ```bat
  run_dashboard.bat
  ```
- **Hoặc chạy trực tiếp bằng môi trường `.venv`:**
  ```powershell
  .venv\Scripts\python.exe -m streamlit run dashboard/app.py --server.address=127.0.0.1
  ```

---

## 2. Điều hướng & Bộ lọc toàn cục (Global Filter Bar)

### 2.1. Thanh điều hướng bên trái (Sidebar)
Các trang được tổ chức theo quy trình lập kế hoạch chuỗi cung ứng gồm 5 nhóm:
- **WORKSPACE**: `Tổng quan hệ thống` — bảng điều khiển điều hành cấp cao.
- **DATA INTELLIGENCE**: `Khám phá dữ liệu`, `Chất lượng dữ liệu`, `Phân tích nhu cầu`.
- **FORECASTING**: `Dự báo nhu cầu`, `So sánh mô hình`, `Giải thích mô hình`.
- **INVENTORY PLANNING**: `Quản lý tồn kho`, `Đề xuất đặt hàng`, `Mô phỏng và tối ưu chính sách`, `Phân tích What-if`.
- **REPORTING**: `Xuất báo cáo và giới thiệu`.

Phía cuối sidebar luôn hiển thị trạng thái phiên bản hiện tại (`V1 Frozen` · `V2 Pending`).

### 2.2. Thanh bộ lọc dùng chung trên đầu Workspace
Ngay bên dưới tiêu đề trang là thanh lọc áp dụng xuyên suốt khi bạn chuyển trang:
1. **Mô hình / chính sách (`scope_run`)**: Chọn một trong 16 cấu hình thực nghiệm V1 đã đóng băng (mặc định là `EXP01 · official · Benchmark chính thức`).
2. **Cửa hàng (`scope_store`)**: Lọc toàn bộ chỉ số, biểu đồ và bảng theo một cửa hàng cụ thể (`0`–`66`).
3. **Sản phẩm (`scope_product`)**: Chỉ liệt kê các sản phẩm thực tế có bán tại cửa hàng đang chọn (tối đa `599` cặp Store–Product hợp lệ).
4. **Phạm vi tuần (`scope_dates`)**: Giới hạn khoảng ngày (bắt đầu vào thứ Hai) trong khung 165 tuần (`2021-04-12` → `2024-06-03`).
5. **Phân khúc (`Popover`)**: Lọc nhanh theo `Nhóm sản phẩm`, `Phân hạng ABC–XYZ` và `Nhóm nhu cầu SBC` (`Smooth`, `Erratic`, `Intermittent`, `Lumpy`).
6. **Đặt lại (`Đặt lại`)**: Đưa toàn bộ bộ lọc về phạm vi mặc định của dự án.

> **Lưu ý:** Việc thay đổi bộ lọc chỉ truy vấn lại dữ liệu đã lưu trong `database/vn2.sqlite3` (read-only), **không** huấn luyện lại mô hình và **không** làm thay đổi Official Test.

---

## 3. Hướng dẫn nhanh từng phân hệ nghiệp vụ

### 3.1. Theo dõi hiệu quả tổng thể (`Tổng quan hệ thống`)
- Xem 6 KPI điều hành trong **Score Window (Week 3–8 giao bộ lọc ngày)** cùng sparkline tuần và chênh lệch so với mốc `EXP01` trên cùng phạm vi.
- Đọc 3 thẻ **Nhận định điều hành tự động** để nắm cấu hình chi phí thấp nhất (`EXP03`, `4.012,4 EUR`), Fill rate cao nhất (`EXP01`, `89,75%`), đánh đổi Cost–Service và mức tập trung Lost sales.
- Xem 4 biểu đồ chi phí tuần, cơ cấu Holding/Shortage, ma trận đánh đổi 16 thực nghiệm và Top 10 SKU rủi ro cao nhất.

### 3.2. Khám phá, kiểm định & phân đoạn dữ liệu (`Khám phá dữ liệu`, `Chất lượng dữ liệu`, `Phân tích nhu cầu`)
- **Khám phá dữ liệu**: Theo dõi 157 tuần lịch sử (`94.043` quan sát) và tùy chọn bật thêm 8 tuần Official Test hậu kiểm; phân tích Pareto và cấu trúc Store Format / Product Group.
- **Chất lượng dữ liệu**: Kiểm tra 0 missing sales/flag, phân biệt rành mạch `sales = 0` (`40.614` dòng) với cờ `In Stock = False` (`10.517` dòng) và nhấn **Quét checksum SHA-256** để xác minh tính toàn vẹn tệp gốc.
- **Phân tích nhu cầu**: Đọc biểu đồ phân đoạn **SBC (`ADI` vs `CV²`)** giải thích lý do 85,3% chuỗi thuộc nhóm gián đoạn/thưa (`Intermittent`/`Lumpy`), kết hợp ma trận `ABC–XYZ` theo sản lượng.

### 3.3. Phân tích dự báo & minh bạch mô hình (`Dự báo nhu cầu`, `So sánh mô hình`, `Giải thích mô hình`)
- **Dự báo nhu cầu**: Chọn `Forecast origin` và cặp `Store–Product` để xem đường lịch sử, dự báo `H1–H3`, khoảng phân vị thô (nếu có) và đối chiếu `Actual` hậu kiểm; kiểm tra `MAE`, `RMSE`, `WAPE` theo horizon.
- **So sánh mô hình**: Đối chiếu 16 cấu hình trên cùng thước đo độ chính xác và chi phí tồn kho; sắp xếp Leaderboard và tải CSV.
- **Giải thích mô hình**: Xem công thức giải tích cho Baseline/Heuristic (`EXP01`–`EXP03`) hoặc chuyển `scope_run` sang `EXP06` / `EXP06S` / `EXP08` để xem Top 20 Feature Importance, nhóm đặc trưng và Native SHAP trên 256 mẫu Rolling OOF H1.

### 3.4. Điều hành tồn kho, Đặt hàng & Kịch bản (`Quản lý tồn kho`, `Đề xuất đặt hàng`, `Chính sách`, `What-if`)
- **Quản lý tồn kho**: Chọn tuần snapshot mô phỏng để xem `On-hand`, `In-transit`, `Inventory Position`, lịch hàng dự kiến cập kho (`InventoryPipeline`) và bảng kiểm soát tồn từng SKU.
- **Đề xuất đặt hàng (Workbench)**:
  1. Chọn `Forecast origin` và lọc theo mức rủi ro heuristic (`Critical`, `High Risk`, `Medium Risk`, `Excess Stock`, `Stable`) hoặc trạng thái đơn (`Cần đặt (>0)`).
  2. Quan sát sơ đồ **Inventory Decision Flow 4 bước** để hiểu cách tính từ On-hand + Pipeline → Dự báo H1–H3 → Công thức Policy → Số lượng đặt nguyên không âm.
  3. Nhấn chọn một dòng trong bảng **Danh sách đề xuất đặt hàng** để xem **RecommendationCard** và bảng **Thay số trực tiếp vào công thức** ở bên dưới.
  4. Tải **VN2 Order Submission CSV** (bảo đảm đủ 599 cặp đúng thứ tự chuẩn, số nguyên ≥ 0).
- **Mô phỏng và tối ưu chính sách**: Chọn mục tiêu phân tích (`Chi phí tối thiểu`, `Dịch vụ cao nhất`, `Cân bằng Cost–Service`) để xem đường biên Pareto thực nghiệm V1 và bề mặt nhạy grid trên `MA26` lịch sử. (Tối ưu ràng buộc Service-Level V2 được dán nhãn rõ là chưa triển khai).
- **Phân tích What-if**: Điều chỉnh tham số (`holding_cost`, `shortage_cost`, `lead_time`, `safety_factor`, `coverage`, `quantile`, `policy`) và nhấn **Chạy mô phỏng What-if** để mô phỏng trực tiếp 2 kịch bản (Baseline `MA26` vs Candidate) trên lịch sử thực với 26 tuần warm-up.

### 3.5. Xuất báo cáo (`Xuất báo cáo và giới thiệu`)
- Tải gói ZIP tổng hợp (`VN2_decision_report.zip` gồm 3 CSV đã lọc + `provenance.json`), từng báo cáo CSV riêng lẻ hoặc tải chính tài liệu hướng dẫn này.

---

## 4. Lưu ý khoa học bắt buộc khi diễn giải số liệu

1. **Dữ liệu mô phỏng lịch sử**: Không phải dữ liệu kho vận ERP trực tuyến (Real-time/Live).
2. **Doanh số quan sát ≠ Nhu cầu tiềm ẩn**: `In Stock = False` phản ánh giai đoạn nghi ngờ stockout/censoring nhưng không xác định được lượng cầu bị mất thực sự; tuyệt đối không quy mọi tuần `sales = 0` thành hết hàng.
3. **Phân loại rủi ro đặt hàng là Heuristic**: Nhãn `Critical` / `High Risk` được tính từ dự báo điểm (`point forecast`) và giả định tuyến tính, không phải xác suất stockout đã hiệu chỉnh.
4. **Ranh giới V1 vs V2**: V1 (Phase 0–13.1) đã đóng băng đầy đủ. Các năng lực V2 chưa có kết quả huấn luyện sẽ hiển thị rõ trạng thái chưa triển khai.
