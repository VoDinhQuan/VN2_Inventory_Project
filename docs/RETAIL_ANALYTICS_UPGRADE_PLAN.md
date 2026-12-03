# Kế hoạch nâng cấp Retail Analytics — 03/12/2026

Base `376bc6d3`, workspace sạch; nhánh riêng `ui/retail-analytics-upgrade`. Entry đang được launcher sử dụng là `dashboard/graduation_app.py`; `dashboard/app.py` là bản Enterprise 12 trang để đối chiếu. Giữ backend, dữ liệu, model, simulator, policy và kết quả nghiên cứu.

## Công việc

1. Lưu checksum tài sản đã khóa và báo cáo UI trước; chụp baseline sáu trang trên Chrome.
2. Gọn sidebar, bỏ tên edition trang trí; typography và spacing dùng chung, giữ ba bộ lọc và reset.
3. Tổng quan so sánh một cấu hình người dùng chọn với Benchmark trên cùng phạm vi. Không gắn nhãn phương pháp đề xuất nếu chưa có căn cứ lựa chọn trong protocol.
4. Phân tích lịch sử: thêm tổng lượng bán, top sản phẩm, so sánh cửa hàng; phân phối ở phần mở rộng.
5. Dự báo: chuẩn hóa màu actual/forecast, chú thích metric. So sánh: highlight từng tiêu chí, runtime replay nếu artifact tồn tại và ghi rõ giới hạn timing.
6. Tồn kho: chi phí thành phần, mức phục vụ, số cặp thiếu và top chi phí. Đơn hàng: lọc chỉ cặp cần đặt, vẫn xuất đầy đủ template chính thức.
7. Chạy test giá trị độc lập, regression, type check, HTTP và Chrome. Kiểm ảnh thật mỗi trang ở 1280/1440; kiểm thêm 1920/tablet/mobile. Đối soát KPI/CSV/checksum; xuất báo cáo và hướng dẫn.

## Nghiệm thu

Sáu trang và luồng cũ hoạt động; không KPI giả, forecast thiếu không thay bằng 0; cost/fill cùng tuần chấm điểm giao bộ lọc; lost sales khác backorder và doanh số khác nhu cầu tiềm ẩn. Chọn dòng giải thích đúng cặp, CSV đủ template. Tests thực thi đạt, không lỗi runtime/tràn ngang toàn trang trong phạm vi kiểm tra. Giữ bằng chứng thất bại nếu có; báo rõ giới hạn. Không merge/push hoặc triển khai nghiên cứu mới.
