# Kế hoạch redesign VN2 Intelligence — 04/12/2026

Base `c443cbba`, nhánh `ui/retail-redesign-20261204`; workspace sạch trước sửa. Giữ tag V1 `4083d592`, không push/merge. Phạm vi là sáu trang Graduation đang được launcher sử dụng. Entry Enterprise 12 trang được giữ cho các luồng/tests đối chiếu; không chuyển dữ liệu hoặc chức năng nghiên cứu.

1. Chụp hiện trạng, lưu SHA-256 riêng cho tài sản được bảo vệ. Ban đầu chưa có HTML ở các vị trí kiểm tra, đã hỏi đường dẫn; sau phản hồi người dùng tìm thấy file mới tại Downloads (mtime 18:49:54 ngày 04/12), đã đọc đầy đủ/chụp Chrome/lưu SHA riêng và đối chiếu thiết kế. Chỉ dùng bố cục, không dùng số/biểu đồ minh họa trong prototype.
2. Design system chung: canvas slate, sidebar navy, header và nhãn nguồn, bộ lọc đồng bộ, card KPI có ngữ cảnh, panel biểu đồ/bảng nhất quán.
3. Tổ chức lại sáu trang theo nhiệm vụ: quan sát → đối chiếu → hành động. Tổng quan bổ sung actual/forecast riêng từng horizon để tránh đếm trùng nhu cầu; mặc định H3 vì có đủ tuần 3–8 (H1/H2 thiếu các tuần cuối do chỉ có 6 origins). Lịch sử tách khỏi score tuần 3–8. Chỉ đọc SQLite và artifacts đã lưu.
4. Kiểm tra dropdown phụ thuộc cửa hàng, dates/empty/reset, forecast origins/H1–H3, bảng so sánh, snapshot, chọn dòng giải thích, CSV đủ template bất kể bộ lọc, mục nâng cao giữ nguyên khả năng truy cập.
5. AppTest/regression + full pytest, type check, HTTP Agent API, Chrome sáu trang tại 1280/1440/1920, xem ảnh thật và kiểm console. So sánh SHA trước/sau. Không chạy train hoặc Official decisions mới.
6. Hướng dẫn sử dụng, QA/manifest run mới, cập nhật README/PROJECT_STATUS/CHANGELOG, commit local và dừng.

Nghiệm thu: đủ sáu trang, số liệu đối soát SQL, KPI không hardcode, không trùng forecast actual, filters/CSV đúng, không lỗi runtime/JS/tràn ngang trên desktop được kiểm, các tests liên quan đạt, tài sản nghiên cứu và bằng chứng cũ nguyên vẹn. Không xem UI pass là nghiên cứu đã khắc phục 19 findings, hoặc chứng nhận production/accessibility toàn diện.
