# VN2 Intelligence — Hướng dẫn bản Retail Analytics 1.1

Ngày 03/12/2026. Đây là hệ thống hỗ trợ quyết định cho đồ án, dùng dữ liệu lịch sử và kết quả mô phỏng đã lưu. Không phải tồn kho doanh nghiệp theo thời gian thực.

## Khởi động và bộ lọc

Mở `run_dashboard.bat` hoặc chạy từ thư mục dự án:

```powershell
.venv/Scripts/python.exe -m streamlit run dashboard/graduation_app.py --server.address=127.0.0.1
```

Cần `.venv` và bộ database/artifacts hợp lệ theo README; Git clone đơn thuần chưa đủ tài sản. Không tự tạo forecast, KPI hoặc database thay thế. Bản Enterprise 12 trang còn ở `dashboard/app.py`.

Ba bộ lọc cửa hàng, sản phẩm, thời gian được giữ giữa các trang. **Đặt lại** khôi phục toàn danh mục và toàn khoảng. Thời gian ở Dự báo áp dụng cho tuần đích; ở Đặt hàng áp dụng cho tuần ra quyết định; ở Tồn kho áp dụng cho tuần mô phỏng. Chi phí và fill rate dùng để so sánh chỉ lấy tuần chấm điểm 3–8 giao bộ lọc.

## Sáu trang

1. **Tổng quan:** chọn cấu hình đã lưu để xem chi phí, mức phục vụ, xu hướng tuần và đối chiếu EXP01 Benchmark. Tiết kiệm = `1 − cost / benchmark cost`; âm nghĩa là tốn hơn, mẫu số 0 là chưa xác định. Đây là so sánh mô tả, không lựa chọn mô hình mới từ test. Không gắn nhãn phương pháp đề xuất nếu chưa có căn cứ protocol.
2. **Phân tích dữ liệu:** chỉ lịch sử. Xem tổng lượng bán, cặp thực tế, zero/cờ hết hàng, xu hướng, top sản phẩm và cửa hàng. Mở phân bố khi cần. Bảng hỗ trợ tìm kiếm, sắp xếp và tải CSV toàn bộ dòng khớp; màn hình giới hạn 600 dòng. Lượng bán quan sát khác nhu cầu tiềm ẩn; zero không tự là stockout.
3. **Dự báo nhu cầu:** chọn phương pháp, cặp SKU và forecast origin (tuần cuối đã biết). Ba thẻ H1–H3 là kết quả lưu sẵn. Xanh navy là doanh số đã biết/thực tế hậu kiểm, xanh dương là dự báo; nền nhạt tách giai đoạn dự báo. MAE là sai số tuyệt đối trung bình, RMSE nhạy hơn với lỗi lớn, WAPE là tổng lỗi tuyệt đối chia tổng actual. Metric trên mọi origin trong khoảng target đang lọc, không chỉ ba thẻ. Chưa có forecast/interval thì không tự tạo thêm.
4. **So sánh mô hình:** năm đại diện hoặc tab đủ 16 cấu hình. Ô xanh đánh dấu tốt nhất theo từng cột của bảng đang mở; không có một cấu hình tốt nhất cho mọi mục tiêu. Chi phí/fill rate thuộc tổ hợp mô hình và policy. Runtime ở phần mở rộng là tổng replay toàn danh mục, không theo bộ lọc, chịu ảnh hưởng cache/thứ tự; không phải tốc độ inference độc lập. Importance/SHAP là rolling OOF H1 đã lưu.
5. **Quản lý tồn kho:** chọn snapshot cuối tuần; KPI on-hand/pipeline, lost sales, holding/shortage cost và fill rate thuộc tuần đó. Đồ thị và top chi phí thuộc cả khoảng lọc, có thể gồm tuần khởi tạo 1–2. Đỏ là thiếu đã xảy ra trong mô phỏng, xanh là đã đáp ứng trong tuần, xám là không phát sinh nhu cầu. Không gán tồn kho cao nếu chưa có ngưỡng. So sánh các tổ hợp ở mục mở rộng không chứng minh riêng tác động policy khi mô hình cũng khác nhau.
6. **Đề xuất đặt hàng:** chọn tuần quyết định, tìm cửa hàng/sản phẩm; bật **Chỉ hiển thị cặp cần đặt hàng** để chỉ xem `Orders > 0`. Chọn một dòng để xem đầu vào, tồn mục tiêu, công thức và lượng đặt đã lưu. Cảnh báo theo dự báo là heuristic, không phải thiếu đã được xác nhận. **CSV chuẩn VN2 luôn đủ 599 cặp theo template**, kể cả khi bảng rỗng do tìm kiếm hoặc bộ lọc chỉ cần đặt.

Order-up-to dùng tồn hiện tại + toàn bộ pipeline làm cơ sở; một số policy khác dùng tồn dự kiến và có công thức riêng trong phần chi tiết. Lost sales không chuyển thành backorder. What-if chỉ mô phỏng lịch sử, không chỉnh kết quả Official Test và không gửi đơn thực tế.

## Demo và xử lý lỗi

Demo 4–5 phút: giới thiệu đầu vào lịch sử → dự báo H1–H3 → so sánh cost/service → snapshot → chọn dòng và xuất CSV. Có thể đổi cấu hình để minh họa kết quả bất lợi, không chỉ trình bày cấu hình rẻ nhất.

Empty state: kiểm tra khoảng thời gian và bộ lọc. Thiếu database/artifact: xem lỗi và bộ tài sản bàn giao, không cần huấn luyện lại khi mở trang. Tablet/mobile cần cuộn dọc, bảng cuộn ngang nội bộ. Sidebar thu gọn theo cơ chế native của Streamlit; ưu tiên demo laptop.

Khi mở thẳng một URL con như `/compare` trên server/profile mới, probe đã gặp dialog native “Page not found”. Luồng đã kiểm chứng là mở URL gốc từ launcher rồi dùng sidebar; nếu gặp dialog này, quay về URL gốc. Chưa chứng nhận deep link lạnh trên phiên bản framework hiện tại.

Kiểm chứng trên môi trường hiện tại không thay thế kiểm tra cài sạch, bảo mật triển khai công khai hoặc diễn tập bảo vệ. Giới hạn nghiên cứu gốc và prior test exposure giữ nguyên; số đo runtime không chứng nhận SLA.
