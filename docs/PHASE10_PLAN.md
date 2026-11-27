# Phase 10 — Kế hoạch và tiêu chí nghiệm thu

28/11/2026. Được người dùng cho phép xây ứng dụng Streamlit local, chạy server/smoke tests và dừng sau Phase 10. Không thay weights/selection hoặc ghi vào database/reference/frozen experiments.

- 12 trang tiếng Việt, navy/trắng/xám/xanh lá, Plotly tương tác, shared run/store/product/date filters, source/scope labels, loading/empty/error states.
- Services đọc SQLite read-only với cached queries có khóa revision; model inference dùng artifacts/cache khi cần, không train trên rerun. UI chỉ gọi services và trình bày.
- Forecasts/metrics/importance/SHAP từ artifacts thật. Dựng order trace as-of và đối chiếu với saved submissions; full VN2 CSV giữ toàn bộ template, không xuất subset dưới tên submission.
- What-if và finite grid riêng historical MA26, empirical past-only uncertainty, warm-up thích hợp L1–3; so cùng demand và quy tắc warm-up, không dùng official initial L2 cho lead khác. Không tuyên bố global optimum hoặc calibrated ML quantiles ở what-if.
- Kiểm thử data services/cutoff/metrics/submission/scenarios; AppTest mọi trang và widget/button chính; chạy real server localhost/agent API, kiểm tra logs. Thử trình duyệt headless local; nếu không kiểm tra được phải ghi rõ, không tự nhận đã duyệt trực quan.
- Nghiệm thu: KPI tính từ DB theo bộ lọc, actual/forecast origins rõ, không fake/random data; checksum raw/model/DB/frozen inputs trước-sau không đổi; tài liệu từng trang/lệnh chạy, status/changelog cập nhật, dừng trước Phase 11.
