# VN2 Intelligence — Professional Graduation Design System

Bổ sung bản 1.1: giữ palette và component, nền theme #F8FAFC, sidebar bỏ nhãn edition trang trí. Thiếu đã xảy ra trong mô phỏng dùng đỏ #DC2626/nền #FEE2E2, cảnh báo theo dự báo dùng cam; không gán tồn cao khi chưa có ngưỡng. Bảng so sánh highlight riêng min MAE/RMSE/WAPE/cost và max fill rate. Các quy tắc phạm vi hiện hành nằm trong [hướng dẫn Retail Analytics](RETAIL_ANALYTICS_GUIDE.md); báo cáo bản 1.0 được giữ nguyên.

Ngày 03/12/2026. Phạm vi sáu trang Graduation; entry Enterprise 12 trang được giữ để đối chiếu. Nguyên tắc: **Professional Appearance — Simple Workflow — Reliable Data — Meaningful Insights.**

## Màu sắc và typography

| Vai trò | Giá trị |
|---|---|
| Primary / dark | #2563EB / #1D4ED8 |
| Sidebar / active | #0F172A / #1E3A5F |
| Canvas / card | #F8FAFC / #FFFFFF |
| Border | #E2E8F0 |
| Main / secondary text | #0F172A / #64748B |
| Success / warning / danger | #059669 / #D97706 / #DC2626 |

Primary nhận diện series; success chỉ trạng thái đã đáp ứng. Warning biểu thị nhu cầu chưa phục vụ hoặc rủi ro theo quy tắc. Không phát sinh nhu cầu/không cần đặt dùng màu trung tính; không gán service 100% khi mẫu số bằng 0. Không dùng một nhãn “Best Model” cho mọi mục tiêu.

Font stack: Inter, Be Vietnam Pro, Segoe UI, sans-serif. Không tải font ngoài; Windows có thể dùng Segoe UI fallback. Tiêu đề trang 30 px, section 19 px, card 14–16 px, metric theo native theme khoảng 28 px; body 13–14 px và caption 11–12 px. Ngày dd/mm/yyyy; số có dấu chấm phân cách hàng nghìn và dấu phẩy thập phân. Thiếu dữ liệu hiển thị — hoặc “chưa xác định”.

## Bố cục và thành phần dùng lại

Card có radius 12 px, border 1 px, padding 16–18 px; không gradient hoặc hiệu ứng nặng. Sidebar native khoảng 256 px với logo, sáu mục Material icon và hướng dẫn. Desktop dùng bốn KPI mỗi hàng khi phù hợp; mobile xếp dọc và bảng cuộn nội bộ.

| Thành phần | Trách nhiệm |
|---|---|
| `dashboard/graduation/professional.py` | Palette, CSS tập trung, MetricCard/help, ChartCard, định dạng số và InsightCard tối đa ba nhận xét. |
| `dashboard/graduation_app.py` | Logo SVG, điều hướng, header/mô tả, loading/error và hướng dẫn. |
| `shared_filters` | Store/product/time/reset đồng bộ; mô hình không nằm trong global filter. |
| `dashboard/components/tables.py` | Tìm kiếm, sắp xếp, export và tô màu trạng thái tùy chọn; mặc định Enterprise giữ nguyên. |
| `dashboard/services/professional.py` | Truy vấn forecast đúng origin và quy tắc nghiệp vụ mô tả; không training hoặc chọn mô hình. |
| Native helpers hiện có | Empty/Error/Download; phần nâng cao dùng `.open` để chỉ tải khi cần. |

Selection của dataframe ánh xạ về vị trí trong input table đang lọc. Không dùng chỉ số dòng của một dataframe khác để giải thích đơn.

## Quy tắc biểu đồ

Nền trắng, grid #E2E8F0, font/legend/hover nhất quán và có đơn vị. Biểu đồ chi phí bắt đầu tại 0; trục fill rate từ 0 đến 1 với nhãn phần trăm. Scatter không suy quan hệ nhân quả; hover nêu cấu hình thực. Biểu đồ forecast chia vùng tại origin; actual hậu kiểm khác dự báo. Không tạo trục rỗng khi không có dữ liệu.

Mỗi biểu đồ trả lời một câu hỏi: chi phí tuần thay đổi thế nào; holding/shortage đóng góp bao nhiêu; các phương pháp đánh đổi cost/service ra sao; bao nhiêu quan sát bằng 0; cửa hàng nào có sản lượng cao; H1–H3 dự báo gì; hàng đặt và hàng nhận ở thời điểm nào. Bảng giải thích từng đơn bằng đầu vào, cơ sở tồn và target.

## Phạm vi và ý nghĩa

Overview/cost comparison dùng tuần chấm điểm 3–8 giao bộ lọc. Snapshot tồn kho có thể gồm tuần khởi tạo 1–2. Analysis chỉ dùng lịch sử. Forecast metric dùng riêng SKU và mọi origin trong target filter; thẻ dùng một origin. Importance/SHAP là rolling OOF H1, không phải giải thích final weights.

Năm đại diện cố định theo yêu cầu chỉ minh họa kết quả chi phí đã lưu, không lựa chọn mới trên test. Tab toàn bộ 16 cấu hình giữ cả trường hợp bất lợi. Trạng thái và insight là mô tả/heuristic, không khẳng định nguyên nhân hoặc xác suất rủi ro đã hiệu chỉnh.

Ảnh thật và kiểm chứng năm viewport ở `reports/graduation_ui/`. Chưa chứng nhận accessibility/bảo mật toàn diện hoặc hiệu năng mọi thiết bị. CSS dùng namespace của ứng dụng và API native; không thêm framework UI hoặc JavaScript tùy biến cho sản phẩm.
