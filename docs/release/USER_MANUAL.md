# Hướng dẫn sử dụng — Graduation Release 04/12/2026

Bản sáu trang kế thừa commit `b3712b1c`, nhánh `ui/antigravity-final-redesign`. Phần mềm là hệ thống hỗ trợ quyết định nghiên cứu VN2. Tồn kho, đơn và mức phục vụ là kết quả mô phỏng đã lưu; không phải tồn kho doanh nghiệp theo thời gian thực.

## Khởi động và bộ lọc chung

Tại thư mục dự án, mở `run_dashboard.bat`, hoặc:

```powershell
.venv/Scripts/python.exe -m streamlit run dashboard/graduation_app.py --server.address=127.0.0.1
```

Mở URL gốc do terminal in ra rồi dùng sidebar. Giữ terminal trong lúc demo; `Ctrl+C` để dừng. Không dùng entry Enterprise `dashboard/app.py` cho kịch bản sáu trang này. Launcher tự chuyển về thư mục dự án, kiểm tra `.venv` và dùng đúng interpreter; cần chuẩn bị môi trường trước, không tự tải dữ liệu hoặc train.

Thanh chung có Cửa hàng, Sản phẩm, Phạm vi thời gian, mô hình/chính sách tại các trang áp dụng và Đặt lại. “Tất cả” là không hạn chế danh mục; chỉ có 599 cặp thực, không có mọi tích Descartes giữa 67 cửa hàng và 297 sản phẩm. Chọn cửa hàng làm danh sách sản phẩm phụ thuộc cập nhật. Bộ lọc chung giữ khi đổi trang; origin, snapshot và mô hình từng trang có trạng thái riêng.

Ngày nhập theo các đoạn ngày/tháng/năm; rời ô để áp dụng. Chọn đủ hai đầu khoảng. Đặt lại đưa cửa hàng/sản phẩm về Tất cả và ngày về đầy đủ; không cần tải lại website. Dải nguồn dưới bộ lọc ghi khoảng tuần thực sự có bản ghi và loại dữ liệu. Ngày không có quan sát xuất empty state, không tự sinh hoặc điền dữ liệu.

## 1. Tổng quan hệ thống

Xem danh mục đang lọc, tổng chi phí và fill rate (tỷ lệ lượng được phục vụ/tổng demand đầu vào mô phỏng). Biểu đồ chi phí tuần tách holding/shortage, đơn vị EUR; donut biểu diễn cùng phạm vi. Click legend để ẩn/hiện trace, không làm đổi KPI.

Mặc định là Moving Average + Order-up-to. Chọn các cấu hình đã lưu ở thanh trên để xem đối chiếu Benchmark. Đọc cả tiết kiệm chi phí và thay đổi mức phục vụ. Actual–Forecast mặc định H3 để phủ đủ sáu tuần chấm điểm; H1/H2 có phạm vi dự báo đã lưu khác, không nối thêm số giả. Mở đối chiếu Benchmark để tải bảng. Tuần chấm điểm là 3–8, không cộng setup tuần 1–2 vào score.

## 2. Phân tích dữ liệu

Trang này chỉ dùng lịch sử 12/04/2021–08/04/2024. Xem tổng lượng bán (đơn vị), xu hướng tuần, top sản phẩm/cửa hàng và bảng tìm kiếm/xuất CSV. Các mục nâng cao giữ phân phối, demand segmentation, ABC/XYZ và đối chiếu SHA của artifacts.

Zero sales là lượng bán quan sát bằng 0. In Stock=False cho biết hết tồn cuối tuần theo nguồn, không đo trực tiếp cầu mất; không quy mọi zero thành stockout. Phân nhóm toàn lịch sử ở đây chỉ phục vụ mô tả, không phải phân nhóm fit trước từng training fold.

## 3. Dự báo nhu cầu

Chọn mô hình ở thanh trên; chọn cặp Store–Product, Forecast Origin (tuần cuối đã biết) và lookback 13/26/52 tuần để xem lịch sử. H1/H2/H3 lần lượt có target cách origin 7/14/21 ngày. Dự báo và metric lấy từ kết quả đã lưu; thay lookback chỉ đổi phần lịch sử hiển thị, không train hay tạo dự báo mới.

Đối chiếu Actual–Forecast và ba KPI horizon, tải bảng chi tiết CSV. Actual chưa có phải hiện chưa xác định, khác 0; tổng actual ba tuần chỉ có nghĩa khi đủ cả ba. Prediction quantiles và SHAP nâng cao thuộc artifacts có sẵn; không nói đó là giải thích của mọi final model hoặc khoảng dự báo đã được hiệu chỉnh hoàn hảo.

## 4. So sánh mô hình

Tab đại diện có năm cấu hình EXP01/02/03/06S/05S. Tab đầy đủ giữ cả 16 cấu hình, gồm kết quả bất lợi. Sắp xếp theo các tiêu chí chi phí, sai số và phục vụ; tải bảng đang xem. Cost–service scatter, biểu đồ sai số/chi phí/fill giúp phân biệt mục tiêu. Không dùng lựa chọn hiển thị như hành động chọn lại mô hình từ Official Test.

Metric dự báo trên dashboard so sánh dùng target thuộc tuần chấm điểm, có 8.985 bản ghi/cấu hình khi không lọc. Bảng `comparison.csv` canonical báo pooled sáu origins × ba horizon, 10.782 bản ghi; MAE hai scope có thể khác. Xem `reports/thesis_release/20261204/EXPERIMENT_SUMMARY.md`. Runtime là thời gian thực nghiệm đã lưu, không phải độ trễ UI. SHAP là mẫu OOF H1 có provenance, không suy thành tác động nhân quả.

## 5. Quản lý tồn kho

Chọn cấu hình và snapshot tuần. KPI phản ánh snapshot, còn các đường tồn kho/lost sales/chi phí/forecast dùng khoảng dữ liệu đang xem. Đọc nhãn để phân biệt tuần khởi tạo 1–2 với score 3–8. Hàng đang vận chuyển được tách khỏi on-hand. Xem bảng, tìm kiếm và xuất CSV; không tạo hoặc cập nhật stock doanh nghiệp.

Các cấu hình so sánh có thể khác cả forecast và policy, nên chênh lệch không tự chứng minh tác động riêng của chính sách. Giá trị forecast chưa có khác 0.

## 6. Đề xuất đặt hàng

Chọn tuần quyết định 1–6. Tìm Store/Product hoặc bật “chỉ cặp cần đặt”; click một dòng để xem on-hand, pipeline, inventory position, H1–H3, tồn dự kiến trước nhận hàng, mục tiêu và lượng đặt. Trace được đối chiếu với đơn đã lưu; lỗi đối chiếu phải dừng giải thích thay vì tạo số thay thế.

Order-up-to dùng `Q = ceil(max(Target − (On-hand + Pipeline), 0))` theo coverage cấu hình. Official Benchmark có quy tắc mục tiêu bốn tuần và rounding riêng. Đơn đặt đầu tuần k tới đầu tuần k+2; forecast origin cuối tuần k−1 nên H3 gắn tuần nhận hàng. Lost sales trong lead time không trở thành backorder. Cảnh báo thiếu hàng dựa vào forecast là ước lượng, không phải nhu cầu tương lai đã biết.

CSV VN2 luôn gồm đủ **599 cặp**, đúng thứ tự template và lượng nguyên không âm, kể cả khi bảng đang lọc rỗng. Xuất CSV chỉ tải file xuống máy, không gửi nhà cung cấp. Mục nâng cao giữ policy khác và What-if lịch sử; What-if chỉ mô phỏng session khi submit, tách Official Test. Không dùng What-if để sửa policy nghiên cứu đã khóa.

## Lỗi và giới hạn

Thiếu database/artifact: kiểm inventory theo `OFFLINE_HANDOVER.md`; không chạy train/import/replay để chữa demo. Checksum sai: dừng, đối chiếu bản bàn giao tin cậy; không cập nhật hash theo file sai. Không thấy dữ liệu: kiểm trang, ngày, cửa hàng, sản phẩm rồi Đặt lại. Bản đã thử là Windows/Python3.11.9/Streamlit1.67.0/Chrome headless; chưa chứng nhận cài sạch offline, mobile, đa người dùng, accessibility hoặc public deployment đầy đủ.
