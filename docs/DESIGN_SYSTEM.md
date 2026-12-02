# VN2 Intelligence — Design System (`UI Redesign V2`)

> Tài liệu đặc tả hệ thống thiết kế thống nhất cho website hỗ trợ ra quyết định quản trị tồn kho bán lẻ **VN2 INTELLIGENCE** (*Retail Demand Forecasting & Inventory Optimization*). Mọi token, bảng màu và thành phần đều được định nghĩa tập trung, không lặp CSS rải rác theo từng trang và không phụ thuộc class nội bộ dễ vỡ giữa các phiên bản Streamlit.

---

## 1. Triết lý và Nguyên tắc thiết kế

1. **Enterprise Supply Chain Planning**: Giao diện lấy cảm hứng về phân cấp thông tin và mật độ điều hành của các nền tảng SAP Fiori, Microsoft Power BI và Oracle Supply Chain Planning (không sao chép tài sản độc quyền).
2. **Thống nhất qua Configuration-First**:
   - Cấu hình toàn cục được nạp qua [`.streamlit/config.toml`](../.streamlit/config.toml) (hỗ trợ chính thức trên Streamlit `1.67.0`).
   - Toàn bộ Design Tokens được quản lý trong [`dashboard/styles/tokens.py`](../dashboard/styles/tokens.py).
   - Shared CSS giới hạn ở phông chữ và keyed containers ổn định (`.st-key-vn2_top_header`, `.st-key-vn2_filter_bar`, `.st-key-vn2_sidebar_brand`) trong [`dashboard/styles/theme.py`](../dashboard/styles/theme.py).
3. **Màu sắc mang ngữ nghĩa nghiệp vụ (Semantic Consistency)**:
   - Màu xanh lá (`#059669`) biểu thị trạng thái ổn định (`Stable`), giảm chi phí hoặc ngưỡng đạt mục tiêu.
   - Màu đỏ (`#DC2626`) chỉ cảnh báo mức `Critical`, tăng chi phí/rủi ro thiếu hàng hoặc thiếu hụt.
   - Màu cam (`#D97706`) chỉ cảnh báo `High Risk` hoặc đánh đổi (trade-off) cần cân nhắc.
   - Không lạm dụng gradient neon, hiệu ứng nhấp nháy hoặc trang trí không phục vụ ra quyết định.

---

## 2. Hệ thống Màu sắc (Color Palette)

### 2.1. Surfaces, Brand & Neutral Palette

| Token (`tokens.py`) | Hex | Vai trò giao diện | Key trong `.streamlit/config.toml` |
|---|---|---|---|
| `SIDEBAR_BG` | `#0F172A` | Nền Deep Navy sidebar | `[theme.sidebar].backgroundColor` |
| `SIDEBAR_SURFACE` | `#1E293B` | Thẻ thông tin trạng thái DSS & nền phụ sidebar | `[theme.sidebar].secondaryBackgroundColor` |
| `SIDEBAR_BORDER` | `#334155` | Viền phân tách trong sidebar | `[theme.sidebar].borderColor` |
| `SIDEBAR_TEXT` | `#F8FAFC` | Chữ chính trên sidebar | `[theme.sidebar].textColor` |
| `SIDEBAR_MUTED` | `#94A3B8` | Chú thích phụ trên sidebar | — |
| `PRIMARY` | `#2563EB` | Nhấn chính, đường/nút/active accent | `primaryColor` |
| `PRIMARY_HOVER` | `#1D4ED8` | Trạng thái hover tương tác | — |
| `PRIMARY_SOFT` | `#EFF6FF` | Nền nhạt tag / Medium Risk | — |
| `PRIMARY_BORDER` | `#BFDBFE` | Viền tag / accent nhạt | — |
| `BACKGROUND` | `#F1F5F9` | Nền canvas workspace | `backgroundColor` |
| `CARD_SURFACE` | `#FFFFFF` | Nền thẻ KPI, biểu đồ, header, bộ lọc | `secondaryBackgroundColor` |
| `CARD_MUTED_SURFACE` | `#F8FAFC` | Header bảng dữ liệu, khối metadata | `dataframeHeaderBackgroundColor` |
| `BORDER` | `#E2E8F0` | Viền chuẩn cho card, bảng, container | `borderColor` |
| `TEXT_PRIMARY` | `#0F172A` | Tiêu đề trang, giá trị KPI, nội dung chính | `textColor` |
| `TEXT_SECONDARY` | `#64748B` | Nhãn phụ, chú thích công thức, benchmark | `grayColor` |

### 2.2. Semantic Status Colors (`STATUS_STYLES`)

| Trạng thái | Màu chữ (`fg`) | Nền nhạt (`bg`) | Viền (`border`) | Ứng dụng chuẩn |
|---|---|---|---|---|
| `success` | `#059669` | `#ECFDF5` | `#A7F3D0` | `V1 Frozen`, `Stable`, giảm chi phí, đạt kiểm định |
| `warning` | `#D97706` | `#FFFBEB` | `#FDE68A` | `High Risk`, đánh đổi Chi phí – Fill rate, lưu ý censoring |
| `danger` | `#DC2626` | `#FEF2F2` | `#FECACA` | `Critical`, vượt chi phí Benchmark, sai số tăng cao |
| `info` | `#0284C7` | `#F0F9FF` | `#BAE6FD` | `Medium Risk`, trạng thái dữ liệu mô phỏng lịch sử, ghi chú phương pháp |
| `neutral` | `#64748B` | `#F8FAFC` | `#E2E8F0` | `V2 Pending`, `Excess Stock`, thông số tham chiếu |

### 2.3. Biểu đồ & Định hướng thị giác Plotly ([`dashboard/styles/charts.py`](../dashboard/styles/charts.py))

- `ACTUAL_NAVY`: `#0F172A` — Đường doanh số/nhu cầu thực tế.
- `FORECAST_BLUE`: `#2563EB` — Đường dự báo H1–H3 & xu hướng mô hình.
- `QUANTILE_FILL`: `rgba(37, 99, 235, 0.14)` và `QUANTILE_LINE`: `#93C5FD` — Dải khoảng phân vị (`Q10–Q90` / `Q20–Q80`).
- `BENCHMARK_NEUTRAL`: `#64748B` — Mốc đối chiếu Official Benchmark (`EXP01`).
- `PALETTE`: `["#2563EB", "#0F172A", "#059669", "#D97706", "#0284C7", "#64748B", "#DC2626"]`.
- `apply_enterprise_theme()`: Chuẩn hóa `plotly_white`, hover box nền `#0F172A` chữ `#F8FAFC`, legend ngang phía trên (`orientation="h"`), trục X tự định dạng `%d/%m/%Y` khi dữ liệu là ngày, trục Y lưới mảnh `#E2E8F0`.

---

## 3. Hệ thống Kiểu chữ (Typography & Phân cấp)

- **Phông chữ chính**: `'Inter', 'Be Vietnam Pro', 'Segoe UI', -apple-system, BlinkMacSystemFont, Arial, sans-serif` (hỗ trợ đầy đủ dấu tiếng Việt).
- **Phông chữ đơn khoảng (code/công thức)**: `'JetBrains Mono', 'Cascadia Code', Consolas, monospace`.
- **Thang kích thước (`.streamlit/config.toml`)**:
  - `H1` (Tiêu đề trang): `30px` (`font-weight: 700`) — mỗi trang có duy nhất một `st.title()`.
  - `H2` (Tiêu đề phân khu lớn): `22px` (`font-weight: 600`).
  - `H3` (Section header phụ): `18px` (`font-weight: 600`).
  - `metricValueFontSize`: `1.75rem` (~`28px`, `font-weight: 700`).
  - Body text (`baseFontSize`): `14px` (`font-weight: 400`).
  - Secondary / Caption / Badge: `11px–13px`.
- **Quy ước định dạng số Việt Nam ([`dashboard/components/metrics.py`](../dashboard/components/metrics.py))**:
  - `format_number()`: Dấu chấm `.` ngăn cách hàng nghìn, dấu phẩy `,` ngăn cách thập phân (`4.334,0 EUR`, `89,75 %`).
  - Mọi giá trị không xác định hoặc không hữu hạn hiển thị `"Không xác định"` — tuyệt đối không thay bằng `0` giả.

---

## 4. Nhận diện Thương hiệu (Brand Identity)

- Logo đầy đủ ([`dashboard/assets/vn2_logo.svg`](../dashboard/assets/vn2_logo.svg)): Khối biểu trưng xanh `#2563EB` với biểu đồ cột tăng trưởng + mũi tên xanh `#34D399` kết hợp chữ **VN2 INTELLIGENCE** / *Retail Planning System* (SVG vector `220×44`).
- Biểu tượng thu gọn ([`dashboard/assets/vn2_icon.svg`](../dashboard/assets/vn2_icon.svg)): SVG vuông `40×40` hiển thị khi sidebar thu gọn hoặc trên màn hình di động.
- Tích hợp qua API chính thức `st.logo(..., icon_image=..., size="large")`.

---

## 5. Thư viện Thành phần Tái sử dụng (`dashboard/components/`)

| Component | Module | Chức năng chính |
|---|---|---|
| `page_header`, `breadcrumb` | `components/layout.py` | Header thống nhất: breadcrumb, badge trạng thái `V1 Frozen`, phạm vi, cấu hình run, mốc score |
| `section_header` | `components/layout.py` | Tiêu đề phân khu kèm caption giải thích câu hỏi nghiệp vụ |
| `methodology_info` | `components/layout.py` | Khối `st.expander` công bố phương pháp luận, công thức và giới hạn khoa học |
| `export_panel` | `components/layout.py` | Thẻ tải xuống dữ liệu kèm metadata định dạng, phạm vi lọc và nút tải thật |
| `render_global_filter_bar` | `components/filters.py` | Thanh lọc toàn cục cố định trên đầu workspace + Popover Phân khúc + Reset Filters |
| `metric_card` | `components/metrics.py` | Thẻ KPI chuẩn (`st.metric` border=True) hỗ trợ icon, đơn vị, sparkline, tooltip & `delta_arrow` tường minh |
| `comparison_card` | `components/metrics.py` | So sánh song song Baseline vs Kịch bản/Mô hình được chọn |
| `status_badge` | `components/metrics.py` | Pill / Badge ngữ nghĩa (`success`, `warning`, `danger`, `info`, `primary`, `neutral`) |
| `alert_panel` | `components/alerts.py` | Bảng cảnh báo có viền trái nhấn ngữ nghĩa và dòng **Quy tắc** minh bạch |
| `insight_card`, `insights_grid` | `components/insights.py` | Thẻ Executive Insight đồng đều chiều cao (`min-height: 168px`) kèm Nguồn & Quy tắc tính |
| `render_chart`, `line_chart`, `bar_chart` | `components/charts.py` | Khung `ChartCard` bọc Plotly figure với theme & locale `"vi"`, tắt logo Plotly thừa |
| `data_table` | `components/tables.py` | Bảng chuẩn `st.dataframe` dùng `st.column_config`, pinned cột khóa, progress bar, tìm kiếm và xuất CSV |
| `model_card` | `components/decisions_ui.py` | Thẻ hồ sơ mô hình (`min-height: 178px`) hiển thị họ mô hình, cutoff, MAE/RMSE/WAPE, Cost, Fill rate |
| `decision_flow_panel` | `components/decisions_ui.py` | Sơ đồ 4 bước Inventory Decision Flow khớp công thức chính sách thực tế đang chọn |
| `recommendation_card`, `decision_trace_panel` | `components/decisions_ui.py` | Thẻ đề xuất SKU kèm badge Priority/Risk (Heuristic) và bảng thay số vào công thức gốc |
| `empty_state`, `loading_state`, `error_state` | `components/states.py` | Các trạng thái rỗng, skeleton chờ tải và báo lỗi rõ ràng không bịa dữ liệu thay thế |

---

## 6. Nguyên tắc Khoảng trắng & Responsive

- `paddingTop = "0.65rem"`, `paddingBottom = "2rem"` loại bỏ khoảng trắng thừa đặc trưng của Streamlit mặc định ở đỉnh trang.
- `initial_sidebar_state = "auto"` giúp thanh điều hướng mở rộng sẵn trên màn hình Desktop (`1366×768`, `1440×900`, `1920×1080`) và tự động thu gọn thành nút ngăn kéo trên Mobile (`390×844`) để không che khuất nội dung chính.
- Hệ thống lưới KPI ưu tiên bố cục tối đa 3 cột/hàng cho thẻ chứa đơn vị/delta dài nhằm tránh cắt chữ (`...`) ở chiều rộng `1366px–1440px`, đồng thời giữ `scrollWidth <= viewport` trên mọi điểm gãy.
