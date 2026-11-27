# Quy tắc VN2 Inventory Project

- Chỉ làm giai đoạn được người dùng yêu cầu. Phase 8 đã được cho phép: freeze manifest, sequential Official Test và scientific diagnostics; không chỉnh params theo test, không chuyển phase sau khi chưa có yêu cầu mới.
- Trước mỗi giai đoạn đọc AGENTS.md, PROJECT_STATUS.md, kiểm tra Git và các tệp liên quan; ghi kế hoạch và tiêu chí nghiệm thu.
- Giữ nguyên reference/ và dữ liệu gốc; kiểm tra SHA-256 trước/sau thao tác. Không ghi đè thay đổi của người dùng.
- Dùng `.venv/Scripts/python.exe` (Python 3.11.9), không dùng Python mặc định khi chưa kiểm tra.
- Không bịa số liệu, nguồn, kết quả, KPI; phân biệt kết quả chạy thật với số công bố và kế hoạch.
- Doanh số quan sát khác nhu cầu tiềm ẩn; doanh số CSV là nhu cầu đầu vào mô phỏng VN2. Không quy mọi số 0 thành stockout. In Stock=False không xác định lượng cầu mất.
- Không xác định danh tính nhà bán lẻ ẩn danh.
- Không random split. Mọi feature, imputer, encoder, scaler và phân nhóm phải chỉ dùng thông tin có tại thời điểm dự báo.
- Không dùng Official Test Week 1–8 để chọn mô hình/tham số/chính sách. Cô lập tái lập benchmark; đóng băng cấu hình trước final test và ghi mọi lần đánh giá sau đó.
- In Stock có cả tuần test: bắt buộc cắt theo as-of-date. Không đưa cờ tương lai vào mô hình.
- Lost sales, không backorder; xét pipeline đang vận chuyển; đơn không âm, nguyên, đúng thứ tự Store–Product của template.
- Tách data, features, forecasting, policy, simulation, evaluation và dashboard. Type hints, docstrings, pathlib, logging, config, seed.
- Viết test giá trị kỳ vọng độc lập; chạy kiểm tra phù hợp từng giai đoạn. Không tuyên bố hoàn thành khi chưa kiểm chứng.
- Cập nhật PROJECT_STATUS.md, CHANGELOG.md và báo cáo tiếng Việt sau mỗi giai đoạn.
- Không push công khai, không ghi secrets, không chạy script ngoài không rõ nguồn gốc.
