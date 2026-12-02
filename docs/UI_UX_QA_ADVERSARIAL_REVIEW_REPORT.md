# Báo cáo Đánh giá Đối nghịch & Kiểm định UI/UX, Chức năng và Tính nhất quán Số liệu (`VN2 Intelligence`)

- **Phạm vi kiểm tra:** Toàn bộ 12 trang Streamlit trong `dashboard/` trên nhánh cô lập `ui/enterprise-dashboard-redesign` (dựa từ `v2/phase13-independent-audit`, chưa merge/push `main`)
- **Bộ bằng chứng thực thi:** [`reports/ui_review/20261202_adversarial_audit/`](../reports/ui_review/20261202_adversarial_audit/)
  - Ảnh Review-Before (`36` ảnh `1440×900` top+mid, `1366×768`, `1920×1080`, `whatif` post-submit): `screenshots_review_before/`
  - Ảnh Review-After (`37` ảnh bổ sung `orders_1440_trace.png`): `screenshots_review_after/`
  - JSON kiểm định trình duyệt & số liệu: [`adversarial_audit_after.json`](../reports/ui_review/20261202_adversarial_audit/adversarial_audit_after.json)
  - Smoke Agent API: [`smoke_after/agent_smoke.json`](../reports/ui_review/20261202_adversarial_audit/smoke_after/agent_smoke.json)
  - Kết quả Pytest sau chỉnh sửa cuối: [`test_results_after.xml`](../reports/ui_review/20261202_adversarial_audit/test_results_after.xml)
- **Kết luận nghiệm thu (theo phạm vi kiểm chứng):** **PASS có điều kiện (Scoped PASS)** — 0 lỗi Critical, toàn bộ 4 lỗi High và 5 lỗi Medium phát hiện trong vòng kiểm tra đối nghịch đã được sửa trực tiếp và kiểm chứng lại đạt chuẩn; 1 điểm Low về CSS font tiêu đề `h1` của Streamlit Emotion (`"Source Sans", sans-serif` vs body `Inter / Be Vietnam Pro / Segoe UI`) và 1 giới hạn phạm vi chụp ảnh Chrome ở `explain` giữ mặc định `EXP01` (nhánh ML SHAP được kiểm bằng `AppTest`) được công khai minh bạch.

---

## 1. Phân loại các vấn đề phát hiện trước khi sửa (`Review-Before`) & Trạng thái xử lý

Quá trình khởi chạy trình duyệt Chrome Headless, cuộn toàn trang (`scrollTop = 900`, `1850`), chạy tương tác What-if và rà soát toàn bộ mã nguồn đã phát hiện **12 vấn đề thực tế** (0 Critical, 4 High, 5 Medium, 3 Low):

| Mã | Mức độ | Mô tả vấn đề phát hiện ở bản Review-Before | Nguyên nhân | Trạng thái & Cách khắc phục |
|---|---|---|---|---|
| **H-01** | **High** | Biểu đồ *Lịch hàng đang về* ở `inventory` vẽ khung trục rỗng `-1..1` trên tuần `2024-06-03` | `InventoryPipeline` chứa dòng `quantity = 0` nên `not pipeline.empty` vẫn đúng | **Đã sửa** ([`inventory.py`](../dashboard/pages/views/inventory.py)): kiểm tra `quantity.sum() > 0`, hiển thị `empty_state("Pipeline trống", ...)` |
| **H-02** | **High** | Nhãn văn bản trên scatter plot `policies` và `compare` đè chồng lên nhau (`EXP06/07`, `EXP08/08N`, `EXP03B/04S/06S`, `EXP05S/05MS`) | `textposition="top center"` áp cho mọi điểm kể cả tọa độ trùng hoặc quá gần | **Đã sửa** ([`charts.py`](../dashboard/styles/charts.py), [`policies.py`](../dashboard/pages/views/policies.py), [`compare.py`](../dashboard/pages/views/compare.py)): tạo `prepare_scatter_labels()` gộp điểm trùng (`EXP06 / EXP07`, `EXP08 / EXP08N`), đặt nhãn hướng tâm ra ngoài cụm và chừa biên X/Y |
| **H-03** | **High** | Phụ đề biểu đồ *Đối chiếu Zero vs Stockout* ở `quality` hardcode `"30.097 ô sales=0"` ngay cả khi người dùng lọc 1 cửa hàng | Chuỗi literal cố định không tính theo `frame` lọc | **Đã sửa** ([`quality.py`](../dashboard/pages/views/quality.py)): tính động `zero_in_stock_true` trên `frame` lọc |
| **H-04** | **High** | Khi chạy What-if trùng Baseline MA26 (`Δ = 0,0 EUR`), KPI card tô nền ĐỎ cho `0,0 EUR` và XANH cho `0,00 đ.pt` | Chuỗi định dạng Việt Nam kèm `delta_color="inverse"` khiến Streamlit tô màu cảnh báo khi bằng `0` | **Đã sửa** ([`whatif.py`](../dashboard/pages/views/whatif.py)): chuyển `delta_color="off"` và `delta_arrow="off"` khi `abs(diff) < 1e-9` |
| **M-01** | **Medium** | Ở độ phân giải Laptop `1366×768`, cả 4 ô bộ lọc (`Cửa hàng`, `Sản phẩm`, `Phạm vi tuần`, `Phân khúc`) bị cắt dấu `...` | Nhãn mặc định dài (`Tất cả cửa hàng`) và tỷ lệ cột hẹp | **Đã sửa** ([`filters.py`](../dashboard/components/filters.py)): rút nhãn mặc định về `"Tất cả"` (giữ nguyên `"Cửa hàng {x}"` / `"Sản phẩm {x}"` để tương thích Agent API) và chỉnh tỷ lệ `[0.25, 0.13, 0.13, 0.23, 0.15, 0.11]` |
| **M-02** | **Medium** | 3 thẻ Executive Insights trên `overview` có đáy cao thấp lệch nhau (`~215px` vs `~180px` vs `~168px`) | `min-height: 168px` không đồng bộ khi Card 1 dài hơn Card 3 | **Đã sửa** ([`insights.py`](../dashboard/components/insights.py)): dùng `st.container(border=True, height="stretch")` + `st.space("stretch")` kéo 3 thẻ thẳng hàng tuyệt đối |
| **M-03** | **Medium** | Nhãn trục X biểu đồ Lead time trên `orders` dùng `\n` (bị xoay chéo sát đáy) và bảng `orders_workbench` chưa nhấp chọn thẳng để đồng bộ xuống Decision Trace | Plotly yêu cầu `<br>` để ngắt dòng; `data_table` chưa truyền `on_select="rerun"` | **Đã sửa** ([`orders.py`](../dashboard/pages/views/orders.py), [`decisions_ui.py`](../dashboard/components/decisions_ui.py)): đổi `<br>`, nối chọn dòng bảng (`on_select="rerun"`) sang `orders_detail_sku`, thêm `&nbsp;đv` tránh rớt đơn vị |
| **M-04** | **Medium** | Bảng `failure_cases.csv` (`explain`) và `file_inventory.csv` (`quality`) để tên cột thô (`Store`, `Product`, `scope`, `None`) | Thiếu ánh xạ trong `LABELS` và chưa xử lý `NaN` cột `negative_cells` | **Đã sửa** ([`common.py`](../dashboard/components/common.py), [`tables.py`](../dashboard/components/tables.py), [`explain.py`](../dashboard/pages/views/explain.py), [`quality.py`](../dashboard/pages/views/quality.py)): Việt hóa nhãn, hiển thị `"N/A (flag bool)"` và ưu tiên lọc theo `experiment_id` |
| **M-05** | **Medium** | `explore` bỏ trống cột phải nếu lọc chuỗi toàn 0; `demand` phần SKU detail dùng 5 cột chật + dấu `.` kiểu Mỹ | Thiếu `else: empty_state(...)` và chưa gọi `format_number()` | **Đã sửa** ([`explore.py`](../dashboard/pages/views/explore.py), [`demand.py`](../dashboard/pages/views/demand.py)): bổ sung `empty_state`, chia lưới `3+2` và dùng `format_number()` |
| **L-01** | **Low** | Chữ pha trộn Anh–Việt (`across Experiments`, `across horizons`) & hardcode `16` cấu hình trong `policy_insights` | Chuỗi sót từ bản trước | **Đã sửa** ([`compare.py`](../dashboard/pages/views/compare.py), [`forecast.py`](../dashboard/pages/views/forecast.py), [`insights.py`](../dashboard/services/insights.py)) |
| **L-02** | **Low** | Dead-code gán `sql = ...` hai lần liên tiếp trong `official_forecast_metrics_by_run` | Dư thừa khi sửa query lọc cặp | **Đã sửa** ([`data.py`](../dashboard/services/data.py)) |
| **L-03** | **Low** | Heatmap độ nhạy Phase 8 ở `whatif` chưa chú thích rõ phạm vi cố định 599 SKU; font tiêu đề `h1` của Streamlit vẫn render `"Source Sans"` | Tên card chưa nêu `Toàn danh mục 599 SKU`; Streamlit Emotion gán `headingFont` ở specificity cao | **Đã sửa tên/phụ đề** ([`whatif.py`](../dashboard/pages/views/whatif.py)); ghi nhận `h1Font = "Source Sans"` là Low cosmetic observation |

---

## 2. Đánh giá chi tiết theo 16 Tiêu chí của Hội đồng Review

1. **Không còn phong cách Streamlit mặc định:** Sidebar Deep Navy `#0F172A`, Logo SVG vector, Top Header đóng khung thẻ trắng bo góc `#FFFFFF` trên nền `#F1F5F9`, biểu đồ Plotly chuẩn hóa với hộp hover tối `#0F172A`, bảng dùng `ProgressColumn` và tô màu ngữ nghĩa.
2. **Sidebar, Header & Bộ lọc toàn cục:** Sidebar 263px phân 5 nhóm chức năng, chỉ có điều hướng + thẻ trạng thái `V1 Frozen` / `V2 Pending`. Bộ lọc toàn cục đặt ngay đầu workspace (top ~257px trên `1440×900`, ~233px trên `1920×1080`), giữ state qua `persist_state="session"`, có Popover Phân khúc và nút Đặt lại.
3. **Tính nhất quán Design System:** Toàn bộ tokens màu sắc tập trung tại `dashboard/styles/tokens.py` và `.streamlit/config.toml`; kết quả static scan `static_scan_hits = []` xác nhận **0** class nội bộ dễ vỡ (`st-emotion`, `use_container_width`) và **0** CSS trùng lặp ở các trang.
4. **Khoảng trắng, layout & font:** Top margin giảm còn `9px` (`headerTop: 9`). Toàn bộ 12 trang `1440×900`, 6 trang `1366×768` và 4 trang `1920×1080` đều có `clippedCount = 0` và `scrollWidth <= viewport`. `bodySize = 14px`, `h1Size = 30px`; ghi nhận trung thực `bodyFont = Inter / Be Vietnam Pro / Segoe UI`, riêng `h1Font` do cơ chế theme heading của Streamlit là `"Source Sans", sans-serif` (hiển thị dấu tiếng Việt chính xác, đồng nhất trên mọi trang).
5. **KPI cards đầy đủ ngữ cảnh:** Có icon, đơn vị, định dạng số Việt Nam (`.` nghìn, `,` thập phân), giải thích công thức qua `help`, sparkline tuần và so sánh delta trực tiếp với `EXP01` trên cùng phạm vi lọc; delta bằng 0 hiển thị trung tính `"off"`.
6. **Biểu đồ trả lời câu hỏi nghiệp vụ:** Mỗi biểu đồ đều gắn tiêu đề câu hỏi nghiệp vụ, phụ đề diễn giải ranh giới khoa học và loại bỏ chồng chéo nhãn (`compare_1440_mid.png`, `policies_1440_mid.png`) cũng như trục rỗng giả (`inventory_1440_mid.png`).
7. **Bảng dữ liệu dễ đọc & tìm kiếm:** Có `searchable=True`, cột khóa pinned (`experiment_id`, `store_id`, `product_id`), thanh tiến trình `Fill rate`, tô màu mức rủi ro heuristic, xuất CSV UTF-8 BOM ở mọi bảng chính.
8. **Trang Đề xuất đặt hàng (`orders.py`) giải thích được quyết định:** Thể hiện đủ chuỗi On-hand + Pipeline → Dự báo H1–H3 → Tồn dự kiến trước hàng mới → Công thức policy → Số lượng đặt nguyên, cho phép nhấp dòng từ `orders_workbench` đồng bộ sang `RecommendationCard` & `Decision Trace` thay số từng SKU (`orders_1440_trace.png`).
9. **Chức năng hoạt động thật:** `scripts/smoke_dashboard.py` chạy trực tiếp trên server thật xác nhận `SMOKE_EXIT = 0`, **28/28 checks** (lọc Cửa hàng/Sản phẩm/Run/Ngày, tải 599 cặp Orders CSV, chạy What-if + tải ZIP, chạy grid lịch sử 5 candidate, quét SHA-256 trên ổ đĩa, tải trọn bộ ZIP/JSON/Manual HTTP `200`).
10. **Không dữ liệu giả / hardcoded metrics:** Static scan và review toàn bộ 12 view xác nhận `0` placeholder/fake data; nhãn `V2 Pending` / `Dữ liệu mô phỏng lịch sử` được công bố rõ ràng.
11. **Tính nhất quán số liệu với DB & Artifacts:** Kiểm toán độc lập ghi nhận sai số tuyệt đối tối đa:
    - So với raw SQLite (`SimulationResults` + `InventoryStates` cả `16` runs): Cost `9.09e-13`, Fill rate `0.0`, Lost sales `0.0`, Average inventory `0.0`.
    - So với `results/official_test/.../comparison.csv`: Cost `9.09e-13`, MAE `4.44e-16`.
    - So với raw `Forecasts` + `WeeklySales`: MAE/RMSE/WAPE/Bias `0.0`.
    - Đối soát `PurchaseOrders` (8 bộ mẫu `EXP01/03/06S/08` × 2 origins × 599 SKUs): `order_mismatches = 0`.
12. **Filter state & Navigation:** Giữ nguyên filter state khi chuyển qua lại 12 trang, reset sạch về mặc định 599 cặp (được kiểm trong `test_global_filter_reset_and_segment_filter` và `test_filter_persistence_across_inventory_and_quality`).
13. **Độ phân giải `1366×768` & `1920×1080`:** Đã chụp ảnh trực tiếp và đo DOM cả hai độ phân giải — `overflow = False`, `clippedCount = 0`, toàn bộ thanh lọc toàn cục hiển thị đầy đủ nhãn `"Tất cả"`, khoảng ngày và `"Phân khúc"`.
14. **Tiếng Việt, encoding & font:** `badText = false` (`0` ký tự `\ufffd`, `0` chuỗi `NaN`/`undefined` lọt ra giao diện), tiêu đề cột bảng đã Việt hóa đầy đủ.
15. **Lỗi Python, Console & Hiệu năng:** `0` lỗi JS (`js_exceptions = []`), `0` lỗi Streamlit (`errors = 0`), log server không có traceback ứng dụng (chỉ có pattern ngắt kết nối WinError 10054 chuẩn của Windows khi client test đóng socket). Tổng thời gian tải tuần tự 12 trang trên `1440×900` đạt **52,410s** (nhanh hơn đáng kể so với `77,463s` trước nâng cấp).
16. **Bảo toàn kết quả nghiên cứu & frozen V1:** Khớp SHA-256 **100%** với `baseline_hashes.json` (`database/vn2.sqlite3`, `18` tệp `reference/`, `165` tệp `models/phase6/*.joblib`); `src/`, `results/` và báo cáo Phase 0–13.1 nguyên vẹn.

---

## 3. Tóm tắt Kết quả Kiểm thử Sau Sửa lỗi Cuối

| Bộ kiểm thử | Kết quả sau chỉnh sửa cuối |
|---|---|
| `mypy dashboard --ignore-missing-imports --follow-imports=silent --explicit-package-bases` | **0 lỗi / 37 tệp** (`exit 0`) |
| `pytest -q` toàn dự án ([`test_results_after.xml`](../reports/ui_review/20261202_adversarial_audit/test_results_after.xml)) | **227 passed, 0 failed, 0 skipped** trong `215,16s` (3 warning pre-existing V1) |
| Agent API Smoke Test ([`agent_smoke.json`](../reports/ui_review/20261202_adversarial_audit/smoke_after/agent_smoke.json)) | **PASS (`28/28` checks / `12` trang / `6` downloads HTTP 200)** |
| Chrome Headless CDP Audit ([`adversarial_audit_after.json`](../reports/ui_review/20261202_adversarial_audit/adversarial_audit_after.json)) | **PASS** (`1440×900` × 12 trang, `1366×768` × 6 trang, `1920×1080` × 4 trang, `whatif` submit — `0` lỗi JS, `0` clipping) |
| Kiểm tra SHA-256 Bất biến (`reference/`, DB, `models/phase6/`) | **100% khớp** `baseline_hashes.json` |
