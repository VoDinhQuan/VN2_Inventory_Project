# Triển khai Retail Analytics Redesign — 04/12/2026

Nhánh `ui/retail-redesign-20261204`, base `c443cbba`; workspace sạch trước sửa, giữ tag V1 `v1-freeze-20261201` tại `4083d592`. Đây là phạm vi giao diện, không triển khai nghiên cứu V2 hoặc thay đổi phương pháp đã đóng băng. Kết quả kiểm thử chi tiết nằm trong `QA_REPORT.md` và các XML/JSON/ảnh cùng run.

## Nguồn thiết kế và dữ liệu

Đã đọc yêu cầu, AGENTS, status, README, cấu trúc dashboard, services, theme và tests. Ban đầu chưa tìm thấy HTML; người dùng chỉ Downloads và file mới xuất hiện với mtime 18:49:54. Đã đọc toàn bộ, xem ảnh Chrome 1440px và lưu nguyên bản ở `preview_reference.html`; nguồn/SHA ở `preview_source.json`. Bản HTML tự ghi rõ dùng dữ liệu minh họa và chưa kết nối database. Chỉ tham khảo bố cục, không dùng các chuỗi minh họa làm kết quả thực nghiệm.

Ứng dụng đọc SQLite đã bàn giao, Forecasts, SimulationResults, InventoryStates/Pipeline và PurchaseOrders. Cấu hình/mô hình vẫn là năm đại diện có sẵn và đủ 16 cấu hình nâng cao, không chọn lại bằng Official Test. Lịch sử chỉ dùng trên trang dữ liệu, score chính thức tuần 3–8 dùng trên tổng quan/so sánh, snapshot/đơn có chú thích khởi tạo/tuần quyết định. Không tạo dữ liệu doanh nghiệp trực tuyến.

## Thay đổi cụ thể

| Nhóm | Trước | Sau |
|---|---|---|
| Shell | Tiêu đề đơn, menu phẳng, canvas gần trắng | Thanh workspace trắng, menu ba nhóm/sáu trang, active xanh, canvas slate, nguồn mô phỏng và hướng dẫn |
| Design system | CSS trộn trong helper, một số selector framework | CSS file dùng key ứng dụng/ARIA công khai, theme native, tokens tái sử dụng, card/chart/section nhất quán |
| Tổng quan | Hai đồ thị chi phí và hai đồ thị đối chứng | Chi phí tuần + cơ cấu, actual/forecast một horizon + nhận định bên cạnh, dải tiết kiệm kèm chênh lệch fill rate; đối chứng chi tiết mở khi cần |
| Dữ liệu | Bảng lịch sử đóng sẵn | Hồ sơ khoảng lịch sử, nhóm phân tích, tra cứu/CSV mở sẵn; giữ phân phối/phân nhóm/checksum nâng cao |
| Dự báo | Metric trước biểu đồ, bảng nối tiếp | H1–H3 kèm ngày đích, biểu đồ cạnh panel metric, hướng dẫn đọc trước bảng chi tiết |
| So sánh | Bảng trước các đồ thị | Mục tiêu riêng, lưới sai số/cost/service/trade-off, nhận định và bảng 5/16 phía sau; giữ SHAP/runtime |
| Tồn kho | Các đồ thị chính xếp dọc | Hai hàng KPI, lưới diễn biến–chi phí và luồng hàng–top sản phẩm, nhóm tra cứu và quy tắc trạng thái |
| Đặt hàng | Giải thích dưới bảng dài | Tìm kiếm + positive cùng hàng, panel giải thích trước danh sách, click dòng cập nhật đúng SKU, full-template CSV độc lập bộ lọc |

Các thay đổi nằm trong Graduation shell/views, component/style dùng chung và một service aggregate chỉ đọc. `dashboard/app.py` chỉ đổi docstring để chỉ đúng entry hiện hành, giữ logic Enterprise/12 trang và tests đối chiếu. `run_dashboard.bat` tiếp tục mở `dashboard/graduation_app.py`.

## Quy tắc actual/forecast mới

Không cộng ba horizons vì nhiều forecast dùng cùng actual. `demand_comparison()` chọn một horizon cố định, kiểm khóa Store–Product–target_week duy nhất, giao score window với ngày lọc, chỉ cộng các cặp khớp có actual/prediction và báo coverage. Không dùng imputation. H3 mặc định vì sáu origins quyết định cho đủ sáu target weeks 3–8; H1/H2 có ít tuần hơn, ứng dụng không tạo forecast bổ sung. Đây là đối chiếu hiển thị, không thay công thức metric nghiên cứu hay selection rationale.

Số ngày trên trục chuỗi ngắn lấy trực tiếp ngày VN2. Tooltip có ngày đầy đủ; actual navy, forecast xanh, thiếu hàng đỏ. Tiết kiệm dương xanh, chi phí tăng đỏ; không suy ra chiến thắng trên mọi mục tiêu. Thông báo trống khác 0; forecast cuối kỳ thiếu giữ NA.

## Bảo toàn và khả năng chạy

`protected_before.json` lưu 2.113 SHA trước sửa, gồm dữ liệu/reference, src/config nghiên cứu, model bundles, results, DB, thesis và bằng chứng cũ. Không sửa nguồn nghiên cứu, artifacts, simulator, policy, protocol hoặc đơn Official đã lưu. Các lần pytest có training fixtures/What-if trong phạm vi QA, không phải training/tuning nghiên cứu hoặc Official Test mới. File/báo cáo run mới tách riêng, không ghi đè acceptance gate cũ, baseline snapshot hoặc đóng 19 findings nghiên cứu.

Các lỗi trình bày phát hiện khi xem ảnh đã sửa: CSS áp nhầm cỡ chữ vào giá trị KPI, auto tick Plotly hiện ngày Chủ nhật cạnh tuần dữ liệu, màu tích cực cố định cho dải so sánh. Lần chạy verifier bằng PowerShell redirect có `NativeCommandError` từ dòng WARNING trên stderr; không dùng exit đó làm nghiệm thu. Chạy lại bằng subprocess thu exit code/log riêng; giữ bằng chứng lần đầu. Một lệnh clone harness bị lỗi quote trước khi ghi file, đã sửa bằng Copy-Item; không ảnh hưởng research hoặc file người dùng.

Chạy bằng launcher hoặc lệnh trong `docs/RETAIL_REDESIGN_GUIDE.md`. Tài liệu design ở `docs/RETAIL_REDESIGN_DESIGN_SYSTEM.md`. Chưa xác nhận cài sạch, accessibility toàn diện, bảo mật triển khai public, hoặc đã khắc phục cold deep link trên server/profile mới. Ưu tiên URL gốc → sidebar; không tuyên bố giao diện khớp pixel prototype hoặc đã sẵn sàng bảo vệ vô điều kiện.
