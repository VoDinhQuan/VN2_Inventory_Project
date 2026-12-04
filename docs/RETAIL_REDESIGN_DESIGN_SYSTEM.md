# Design system Retail Analytics — 04/12/2026

Áp dụng cho sáu trang trong Graduation entry; tái sử dụng services SQLite và artifacts hiện có. Không đổi thuật toán, simulator, dữ liệu hoặc protocol đánh giá.

## Tokens và thành phần

| Vai trò | Giá trị/triển khai |
|---|---|
| Sidebar | Navy `#0F172A`, theme contrast đầy đủ, logo SVG và Material Symbols sẵn có |
| Canvas | `#F1F5F9` trong `.streamlit/config.toml` |
| Primary/actual | Forecast `#2563EB`, actual `#0F172A` |
| Surface | Trắng, viền `#E2E8F0`, radius 10px, bóng nhẹ |
| Ngữ nghĩa | Xanh `#059669` cho tiết kiệm dương; đỏ `#DC2626` cho chi phí tăng/thiếu hàng đã xảy ra; amber cho nguy cơ dự báo |
| Typography | Native sans-serif hỗ trợ tiếng Việt, base 14px, title 30px, card title 15–17px, metric 1,75rem; không tải font ngoài |
| Layout | Header mục đích/nguồn → bộ lọc chung → điều khiển trang → kết quả → chi tiết/nâng cao |

`dashboard/components/retail.py` tạo thanh workspace nền trắng, header và tiêu đề nhóm bằng native Streamlit. Sidebar chia ba nhóm như prototype, giữ đúng sáu trang. `dashboard/styles/retail.css` nhắm các container có key của ứng dụng và trạng thái liên kết ARIA công khai (chỉ trong shell có header này); không dùng `data-testid` hoặc private framework classes để trang trí. Theme quản lý canvas/typography/sidebar. `dashboard/graduation/professional.py` giữ metric, định dạng số Việt, Plotly panel và nhận định dùng chung, tham chiếu tokens hiện có.

KPI có help giải thích cách tính. Thẻ tổng quan/H1–H3 thêm ngữ cảnh danh mục/tuần đích. Đồ thị có panel/title/đơn vị/legend/tooltip; mốc ngày của chuỗi ngắn lấy trực tiếp ngày dữ liệu, không để auto-tick đánh lệch sang Chủ nhật. Bảng giữ kiểu số để sắp xếp, trạng thái dùng cả chữ và màu. Native bảng có định dạng số riêng của Streamlit (dấu thập phân có thể khác KPI/Plotly); không chuyển số thành chuỗi để tô đẹp.

## Tổ chức lại sáu trang

- Tổng quan: hàng tiêu đề + model picker, bốn KPI, dải chênh lệch chi phí/fill rate, hàng chi phí tỷ lệ 2:1, hàng actual/forecast + nhận định tỷ lệ 2:1, danh sách chú ý. Đối chiếu chi tiết đặt trong expander.
- Dữ liệu: hồ sơ nguồn/phạm vi, KPI quy mô và chất lượng, xu hướng tuần, hai bảng xếp hạng, tra cứu lịch sử mở sẵn, phân phối/phân nhóm/checksum mở khi cần.
- Dự báo: điều khiển model/pair và origin/lookback, ba thẻ có tuần đích, biểu đồ + panel metric tỷ lệ 2,3:1, hướng dẫn đọc và bảng forecast có CSV.
- So sánh: tách bốn mục tiêu, lưới đồ thị 2×2 trước bảng; tiếp theo là nhận định và tab 5/16 cấu hình. Nâng cao giữ khả năng truy xuất mọi kết quả.
- Tồn kho: model/snapshot, hai hàng KPI, lưới tồn–chi phí và đặt/nhận–top sản phẩm, quy tắc trạng thái, bảng tra cứu và policy comparison.
- Đặt hàng: tuần/origin, tìm kiếm + lọc positive cùng hàng, KPI quyết định, panel giải thích được cập nhật từ chọn dòng ở bảng bên dưới, full-template CSV, nâng cao.

## Ranh giới kỹ thuật

`dashboard/services/retail.py` chỉ bổ sung aggregate actual/forecast một horizon, dùng query read-only/cache-aware hiện có. Khóa vẫn Store–Product–target_week, không tạo Cartesian product. Hàm từ chối forecast trùng khóa và không điền actual thiếu; coverage được lưu cùng tổng. Không gọi training/inference mới khi đổi filter.

Entry Enterprise được giữ để không phá các regression và luồng đối chiếu. Launcher hiện hành không thay đổi. Không bổ sung đăng nhập, ERP, khách hàng hoặc thanh toán. Mục nâng cao chỉ tính khi mở, các dữ liệu truy vấn dùng cache theo revision SQLite.

Các ảnh desktop mới ở `reports/retail_redesign/20261204/`. File `VN2_Intelligence_Preview.html` đã được người dùng chỉ vị trí Downloads trong lúc làm; đã đọc đầy đủ và xem bản render Chrome 1440px. `preview_reference.html`, `preview_source.json` và `preview_1440.png` giữ nguyên bản tham khảo/checksum/ảnh. Áp dụng thanh workspace trắng, menu ba nhóm, navy/slate/cards và lưới 2:1; giữ native filters, date picker và model control theo từng trang để bảo toàn nghiệp vụ hiện có. Đây là bản triển khai có dữ liệu thật, không phải sao chép pixel hoặc các KPI/đồ thị minh họa của prototype.
