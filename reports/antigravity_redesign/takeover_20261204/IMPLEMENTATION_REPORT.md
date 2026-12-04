# Hoàn thiện trên nền Antigravity

Không xây lại dự án. Giữ shell, navigation, horizontal model filters, logo, layout hai vùng, card/chart/insight style và các trang đã có từ commit `0a0e51ff`. Entry vẫn `dashboard/graduation_app.py`, launcher không đổi, SQLite và artifact services tiếp tục chỉ đọc.

Sửa có mục tiêu trong bốn file:

- `dashboard/components/retail.py`: height native cho thanh workspace.
- `dashboard/graduation/professional.py`: alt không rỗng cho Plotly, tách mô tả accessibility khỏi header hiển thị.
- `dashboard/graduation/views.py`: nhãn cặp và tuần đúng bộ lọc/loại trang, date state không khai báo hai giá trị, grid metric co giãn, actual thiếu không thành 0, phục hồi projected inventory/lead-time loss trong giải thích, chú thích attribution policy, số cặp CSV từ template và màu stockout theo cờ thực tế.
- `dashboard/styles/retail.css`: chiều cao/bề ngang header và tương phản ghi chú sidebar; giữ phần lớn stylesheet Antigravity.

Sáu trang được giữ nguyên nhiệm vụ: tổng quan cost–service/forecast một horizon; dữ liệu lịch sử/lookup; forecasts H1–H3/origin/lookback; năm đại diện/16 configs; snapshots/luồng hàng/chi phí; orders/trace/full-template CSV. Các mục nâng cao, SHAP/runtime, policies và What-if lịch sử không bị xóa. Nút gửi đơn hoặc ERP không được bổ sung.

QA mới: `check_antigravity_takeover.py` dùng Playwright Chrome, profile/server riêng, chụp desktop, kiểm DOM/trace/data, native controls và downloads. `run_ui_acceptance.py` tạo bản sao độc lập cho frozen reference profile, giữ guard strict và dữ liệu live nguyên vẹn. Không sửa tests/nguồn nghiên cứu cũ để làm xanh kết quả.

`HANDOVER.md` được cập nhật sau các mốc kiểm kê, sửa lỗi, full-suite failure, tìm nguyên nhân reference, snapshot tests và kiểm tương tác. Hướng dẫn bổ sung `docs/ANTIGRAVITY_TAKEOVER_GUIDE.md`; logs/ảnh/version probe mới đều trong run này. Không ghi đè thư mục after_v1/before/prototype hoặc baseline Antigravity.

Kết quả nghiệm thu và giới hạn cuối đọc `QA_REPORT.md`; các lượt thất bại cũng giữ riêng. Thư mục workspace QA là các bản sao lớn, bị ignore cục bộ, không đưa vào Git. Raw Playwright traces cũng giữ local theo quy tắc ZIP hiện có; khi chuyển máy cần bàn giao artifact bundle hoặc chạy lại harness. Không push/merge hoặc chuyển nghiên cứu V2.
