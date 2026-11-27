# Phase 2 — Kế hoạch và nghiệm thu

Đọc AGENTS, PROJECT_STATUS, kết quả Phase 1, README và toàn bộ ba script VN2 trước khi triển khai. Checksum reference khớp manifest Phase 1 trước thao tác.

1. Phân tích tất cả hàm official simulator, benchmark và replay; chốt timing đầu tuần k → nhận đầu k+2, trạng thái cung cấp cuối k−1.
2. Copy byte-identical source và CSV vào thư mục tạm, chạy đúng lệnh README `python vn2_play.py vn2_benchmark.py` bằng venv hiện tại; lưu stdout/stderr, sáu orders và manifest. Không chỉnh source hoặc tham số benchmark.
3. Simulator riêng dùng lịch arrival tuyệt đối, configurable lead time/review/cost, không backorder; policy chỉ nhận history tới k−1 và bản sao trạng thái.
4. Adapter tải official module trong namespace tạm/cô lập; parity dùng chính orders do official CLI sinh. So mọi trường trạng thái cho 599 SKU × 8 tuần và weekly/setup/score, không tối ưu theo test.
5. Exporter validate integer/nonnegative/finite, khóa/coverage, reindex theo template; roundtrip kiểm tra bằng official validator.
6. Kiểm thử thủ công một SKU nhiều tuần với expected độc lập, edge cases, lead time/review, pipeline/conservation, policy as-of, submission và parity. Chạy toàn bộ pytest, cập nhật tài liệu/trạng thái, dừng trước Phase 3.

Tiêu chí: setup 913,8 EUR, score 4.334,0 EUR theo README chỉ dùng làm assertion bên ngoài thuật toán; simulator riêng không chứa các hằng kết quả. Parity đơn vị tồn kho/đơn/sales bằng nhau chính xác; chi phí abs tolerance 1e−9, relative tolerance 0, so cả tổng chưa làm tròn. Reference checksum bất biến. Mọi dữ liệu test/chi tiết trạng thái nằm riêng reports/benchmark/, không làm đầu vào lựa chọn mô hình hay policy.

Đổi cost/lead time/review được gắn nhãn what-if, không gọi là kết quả VN2 chính thức. Cô lập ở đây là copy dữ liệu/source và subprocess Python với môi trường sanitized, flags −B/−E/−s; không phải sandbox/container bảo mật hay môi trường dependency mới. Không dùng −I vì Python sẽ bỏ script directory khỏi import path, làm hỏng import tương đối theo thiết kế script chính thức.
