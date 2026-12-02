# Professional Graduation — Báo cáo triển khai

Ngày 03/12/2026. Nhánh `ui/professional-graduation-edition`, tách từ `a170dd4e` khi workspace sạch. Không merge, push hoặc triển khai nghiên cứu Phase 14–18. Giao diện Graduation giữ 6 trang; entry Enterprise 12 trang vẫn được bảo toàn.

## Những thay đổi đã triển khai

- **Khung ứng dụng:** logo SVG riêng, biểu tượng Material, trạng thái điều hướng đang chọn, phiên bản và hướng dẫn ở sidebar. Mỗi trang có mô tả ngắn; ba bộ lọc chung và nút đặt lại. `run_dashboard.bat` mở đúng `dashboard/graduation_app.py`.
- **Thành phần dùng chung:** `dashboard/graduation/professional.py` tập trung màu sắc, CSS, thẻ KPI, giải thích chỉ số, biểu đồ, định dạng tiếng Việt và nhận xét. `DataTable` có thêm tùy chọn tô màu trạng thái; mặc định của Enterprise giữ nguyên.
- **Tổng quan:** bốn KPI, chi phí theo tuần, cơ cấu chi phí, biểu đồ chi phí–phục vụ và danh sách cần chú ý. Tối đa ba nhận xét mô tả từ kết quả đã lưu, không suy diễn nguyên nhân.
- **Phân tích dữ liệu:** bảy chỉ số tổng hợp, ba biểu đồ, bảng tìm kiếm và tải CSV. Phân nhóm và checksum chỉ tải khi mở phần nâng cao. Không đồng nhất doanh số bằng 0, cờ hết hàng và nhu cầu tiềm ẩn.
- **Dự báo:** ba thẻ H1–H3, lịch sử 13/26/52 tuần, vùng nền phân biệt giai đoạn dự báo, MAE/RMSE/WAPE và bảng sai số. Thẻ dùng một forecast origin; metric dùng riêng SKU và mọi origin trong khoảng target đang lọc. Không huấn luyện lại mô hình.
- **So sánh:** bốn mục tiêu độc lập, bốn biểu đồ, sắp xếp, tab năm đại diện và toàn bộ 16 cấu hình. Importance/SHAP sử dụng kết quả rolling OOF H1 có sẵn. Các biến thể ML là minh họa chi phí theo yêu cầu, không phải quy trình chọn mô hình mới trên test.
- **Tồn kho:** bốn KPI tại snapshot, ba biểu đồ, dự báo tại đúng origin, trạng thái theo quy tắc, tìm kiếm và tải bảng. Tuần cuối thiếu forecast hiển thị chưa có dữ liệu; không thay bằng 0 hoặc gọi số mô phỏng là tồn kho thời gian thực.
- **Đặt hàng:** bốn KPI theo phạm vi bảng, chọn dòng thực để xem đầu vào, cơ sở tính, tồn mục tiêu và lượng đặt. CSV luôn đủ template gốc. Policy khác và What-if lịch sử giữ trong mục mở rộng.

## Kiến trúc và tính đúng

Luồng đọc: giao diện → thành phần trình bày Graduation → services/repositories hiện có → SQLite và artifacts. `dashboard/services/professional.py` chỉ bổ sung truy vấn và quy tắc mô tả; không chứa training, lựa chọn mô hình hoặc tối ưu policy.

Inventory position và tồn kho dự kiến khi hàng đến được phân biệt theo công thức từng policy. Trace phải khớp `PurchaseOrders` trước khi xuất CSV; giao diện không tạo đơn nghiên cứu mới. Chi phí và độ chính xác trong trang so sánh cùng giao với tuần chấm điểm 3–8. Snapshot có thể gồm tuần khởi tạo 1–2 và được ghi rõ phạm vi.

Trạng thái tồn kho: lost sales > 0 là chưa đáp ứng; demand = 0 là không phát sinh nhu cầu; các trường hợp còn lại là đáp ứng đủ trong tuần mô phỏng. Trạng thái đặt hàng cảnh báo nếu có thiếu theo dự báo lead time/H3; khi không có cảnh báo nhưng order > 0 thì cần bổ sung; còn lại trung tính. Đây là quy tắc mô tả/heuristic, không phải xác suất rủi ro đã hiệu chỉnh. Chưa chọn dòng thì hiển thị dòng đầu và ghi rõ; chỉ số dòng ngoài phạm vi sau lọc được bỏ và yêu cầu chọn lại.

## Kiểm chứng và tài liệu

Full suite cuối: 307 test đạt, không failure/error/skip; 3 cảnh báo V1. HTTP smoke đạt 16 kiểm tra. Chrome kiểm 30 tổ hợp trang/kích thước và thao tác chọn dòng thực. Đối soát 16 cấu hình bằng SQL/NumPy, CSV 599 cặp và 538 checksum tài sản đã khóa đều đạt. Bằng chứng, sai số và giới hạn nằm trong [QA_REPORT.md](QA_REPORT.md).

Hướng dẫn hiện hành: [User Manual](../../docs/USER_MANUAL_GRADUATION.md), [Design System](../../docs/UI_DESIGN_SYSTEM.md). Bảng đối chiếu 12 → 6 và lịch sử baseline giữ ở [GRADUATION_EDITION.md](../../docs/GRADUATION_EDITION.md). README, trạng thái và changelog được cập nhật riêng; báo cáo nghiên cứu cũ giữ nguyên.

## Chạy và quay lại bản cũ

Chạy `run_dashboard.bat` hoặc `.venv/Scripts/python.exe -m streamlit run dashboard/graduation_app.py`. Đối chiếu Enterprise bằng `dashboard/app.py`; baseline Graduation ở nhánh `ui/graduation-edition`. Không cần khôi phục database hoặc model vì các tài sản này không thay đổi.

## Giới hạn

Kiểm chứng trên Windows, Python 3.11.9 và assets hiện có; chưa cài sạch trên máy khác, kiểm toán bảo mật triển khai công khai hoặc chứng nhận đa người dùng. Chưa diễn tập với sinh viên để xác nhận khả năng giải thích khi bảo vệ. Các hạn chế nghiên cứu, prior test exposure và 19 findings gốc được giữ nguyên. Mobile cần cuộn dọc, bảng có cuộn ngang nội bộ. Font Inter được ưu tiên nhưng Windows có thể dùng Segoe UI fallback; không tải hoặc đóng gói font ngoài.
