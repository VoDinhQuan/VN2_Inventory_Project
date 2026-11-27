# Retail Inventory Intelligence — VN2

Chạy từ project root:

```powershell
.venv\Scripts\python.exe -m streamlit run dashboard/app.py
```

`app.py` tạo navigation và shared session filters; `pages/views/` chứa 12 script trang trực tiếp. Thư mục `pages/` vẫn đúng phạm vi yêu cầu, nhưng không đặt `.py` ngay cấp đó để tránh v1 auto-discovery chạy child page thiếu entrypoint. Native theme nằm ở `.streamlit/config.toml`; `styles/tokens.py` dùng cùng palette cho Plotly, không CSS selector nội bộ.

- `services/data.py`: SQLite read-only, parameter-bound cached queries theo DB revision, metrics và descriptive segmentation; không gọi fit.
- `services/decisions.py`: full-template as-of state + stored point forecasts/quantiles hoặc cached frozen inference cho missing-flags scenario; arithmetic phải khớp đơn đã lưu.
- `services/scenarios.py`: pure historical MA26 simulation, lead-time-compatible warm-up, no test inputs; `services/whatif.py` chỉ cache kết quả.
- `components/common.py`: format/Plotly/cards/table/shared filters. `persist_state="session"` giữ lựa chọn khi đổi trang; product options chỉ các cặp thật.
- `utils/exports.py`: full validated VN2 CSV và ZIP provenance; không ghi đè datasets/models/results/DB.

Lịch sử/test/generate/simulate được ghi nhãn riêng. Official results là replay đã hoàn tất; What-if luôn là historical scenario, không được dùng để sửa model/policy selection của experiment đã khóa. Không có login/RBAC hoặc mua hàng thật.

Hướng dẫn từng trang: [USER_MANUAL.md](../docs/USER_MANUAL.md). Test thường xuyên bằng AppTest và pure pytest. `scripts/smoke_dashboard.py` cần server localhost:8765 bật Agent API tạm thời (không bật trong config deploy); `scripts/check_dashboard_browser.py` dùng Chrome local headless/profile riêng, không sửa profile người dùng. Server kiểm thử được dừng sau nghiệm thu.
