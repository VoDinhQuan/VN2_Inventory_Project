# VN2 Intelligence — Retail Demand Forecasting & Inventory Optimization

Khởi chạy từ project root:

```bat
run_dashboard.bat
```

Hoặc dùng trực tiếp `.venv`:

```powershell
.venv\Scripts\python.exe -m streamlit run dashboard/app.py --server.address=127.0.0.1
```

## Kiến trúc UI V2

- `app.py`: Khởi tạo `st.logo` (`assets/vn2_logo.svg`, `vn2_icon.svg`), `st.navigation` 5 nhóm / 12 trang (`pages/views/*.py`), `page_header`, thẻ trạng thái `V1 Frozen` / `V2 Pending` và thanh `Global Filter Bar` cố định đầu workspace.
- `.streamlit/config.toml` & `styles/` (`tokens.py`, `theme.py`, `charts.py`): Design tokens tập trung (Deep Navy sidebar `#0F172A`, canvas `#F1F5F9`, semantic palette, Plotly `plotly_white` + locale `vi`), không phụ thuộc selector CSS nội bộ Streamlit.
- `components/` (`layout.py`, `filters.py`, `metrics.py`, `alerts.py`, `insights.py`, `charts.py`, `tables.py`, `decisions_ui.py`, `states.py`, `common.py`): Bộ 19 thành phần Enterprise tái sử dụng trên cả 12 trang, hỗ trợ `persist_state="session"`, `st.column_config` và lọc phân khúc (`ProductGroup`, `ABC–XYZ`, `SBC`).
- `services/data.py`: Truy vấn SQLite read-only đẩy điều kiện xuống tầng SQL (`run_results`, `comparison`, `official_forecast_metrics_by_run`, `observations_scoped`, `forecasts_for_sku`, `pair_catalog_enriched`), cache theo DB revision, không fit lại mô hình.
- `services/insights.py`: Rule-based Business Insights Engine sinh nhận định điều hành, nhu cầu, đặt hàng và biên Pareto thực nghiệm hoàn toàn từ dữ liệu lọc thực tế.
- `services/decisions.py`: State as-of + `RISK_LEVEL_RULES` heuristic, decision trace thay số đúng công thức policy (`official`, `fixed_wos`, `order_up_to`, `safety_stock`, `projected`, `quantile`) và đối chiếu pipeline/orders đã khóa.
- `services/scenarios.py` & `services/whatif.py`: Mô phỏng lịch sử thuần MA26 với 26 tuần warm-up trên dữ liệu trước `HISTORY_END`, tách biệt hoàn toàn với Official Test.
- `utils/exports.py`: Xuất VN2 Order CSV đủ 599 cặp `Store–Product` nguyên không âm đúng thứ tự chuẩn, báo cáo CSV đã lọc và ZIP kèm `provenance.json`.

## Giới hạn & Kiểm chứng

- Dữ liệu hiển thị là **mô phỏng nghiên cứu và quan sát lịch sử V1 (đã đóng băng)** — không phải ERP thời gian thực. Các năng lực V2 chưa huấn luyện hiển thị nhãn `V2 Pending` / `V2 Chưa triển khai`.
- Tài liệu chi tiết: [DESIGN_SYSTEM.md](../docs/DESIGN_SYSTEM.md), [UI_UX_DESIGN_SPECIFICATION.md](../docs/UI_UX_DESIGN_SPECIFICATION.md), [USER_MANUAL_UI_V2.md](../docs/USER_MANUAL_UI_V2.md), [DASHBOARD_REDESIGN_REPORT.md](../docs/DASHBOARD_REDESIGN_REPORT.md) (giữ nguyên [USER_MANUAL.md](../docs/USER_MANUAL.md) cho phiên bản V1).
- Kiểm thử bằng `pytest`, `mypy dashboard`, `scripts/smoke_dashboard.py` (yêu cầu `--server.enableAgentApi=true` khi test, không bật mặc định) và Chrome headless CDP qua `reports/ui_redesign/20261202T094009_ui_v2/`.
