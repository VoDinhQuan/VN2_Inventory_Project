# Kế hoạch Graduation Edition

Base UI đã xác minh: `36a8658d`, nhánh mới `ui/graduation-edition`; workspace sạch trước chỉnh sửa. Dữ liệu/source nghiên cứu/config/models/results/database được hash trước ở `reports/graduation_edition/20261202_graduation/frozen_before.json`.

Tạo entry `dashboard/graduation_app.py` riêng và 6 trang, giữ nguyên entry Enterprise `dashboard/app.py`, toàn bộ 12 views/tests/reports cũ để rollback. Tái sử dụng SQLite read-only, services, chart/table components, simulator và exporter đã kiểm chứng; không fit model/đổi policy/Official decisions. Mặc định model chỉ ở trang cần thiết, ba filters chung store/product/date. Năm cấu hình đại diện do người dùng chỉ định, không chọn theo thành tích; toàn bộ16 vẫn truy cập chi tiết.

Nghiệm thu: AppTest 6 trang/filters/empty/error; KPI và so sánh đối chiếu DB; trace và CSV chuẩn đủ template không âm/nguyên; full pytest khi assets đủ; server + trình duyệt local nếu khả dụng; frozen SHA trước/sau; tài liệu/demo3–5phút, cập nhật status/changelog. Không Phase14–18/merge/push.
