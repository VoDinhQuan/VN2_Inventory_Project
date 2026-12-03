# VN2 Intelligence — Hướng dẫn Professional Graduation

Tài liệu này mô tả bản 1.0 và được giữ để đối chiếu. Bản 1.1 hiện hành dùng [hướng dẫn Retail Analytics](RETAIL_ANALYTICS_GUIDE.md), bổ sung đối chiếu Benchmark theo cấu hình, phân tích sản phẩm và lọc đơn cần đặt.

## Khởi động

Mở `run_dashboard.bat` hoặc chạy từ thư mục dự án:

```powershell
.venv/Scripts/python.exe -m streamlit run dashboard/graduation_app.py --server.address=127.0.0.1
```

Cần môi trường Python 3.11.9 và bộ database/artifacts theo README. Nếu thiếu tài sản, kiểm tra bộ bàn giao; không tạo số liệu hoặc huấn luyện mô hình thay thế. Bản Enterprise 12 trang vẫn ở `dashboard/app.py` để đối chiếu.

## Bộ lọc chung

Chọn cửa hàng, sản phẩm và thời gian; nút **Đặt lại** khôi phục toàn danh mục và toàn khoảng thời gian. Bộ lọc mô hình chỉ xuất hiện ở trang liên quan. Phạm vi từng KPI được ghi dưới tiêu đề hoặc trong tooltip: số lịch sử, snapshot và tuần chấm điểm có ý nghĩa khác nhau.

## Sáu trang nghiệp vụ

| Trang | Cách sử dụng và ý nghĩa |
|---|---|
| Tổng quan | Xem bốn KPI, cơ cấu chi phí, xu hướng tuần và chi phí–phục vụ. Cost/service chỉ tính giao với tuần chấm điểm 3–8. Nhận xét mô tả 16 kết quả đã lưu; chi phí thấp có thể đi cùng mức phục vụ thấp. |
| Phân tích dữ liệu | Chỉ dùng lịch sử đến 08/04/2024. Xem xu hướng bán, tỷ lệ zero và sản lượng cửa hàng; mở bảng để tìm kiếm/tải CSV. Phân nhóm/checksum nằm ở phần nâng cao. Zero không tự là stockout; cờ False không xác định lượng cầu mất. |
| Dự báo nhu cầu | Chọn phương pháp, cặp cửa hàng–sản phẩm và thời điểm dự báo (forecast origin) có đủ H1–H3. Chọn 13/26/52 tuần lịch sử để hiển thị. Ba thẻ là dự báo đã lưu tại origin; nền xanh phân biệt giai đoạn dự báo. Actual hậu kiểm không tham gia quyết định trong quá khứ. |
| So sánh mô hình | Xem riêng sai số, chi phí và mức phục vụ; không có một “mô hình tốt nhất” chung. Có tab năm đại diện, tab toàn bộ 16 cấu hình và tải CSV. Chọn tiêu chí sắp xếp chỉ đổi thứ tự trình bày. |
| Quản lý tồn kho | Chọn tuần snapshot. On-hand và pipeline tại thời điểm đó; lost sales và chi phí thuộc tuần đó. Biểu đồ có thể gồm tuần khởi tạo 1–2. Đây là mô phỏng, không phải tồn kho doanh nghiệp thời gian thực. |
| Đề xuất đặt hàng | Mặc định Moving Average + Order-up-to. Chọn tuần, tìm mã và chọn dòng để xem đầu vào, tồn mục tiêu, cơ sở tính và lượng đặt đã lưu. Tải CSV đúng template VN2; không gửi đơn thương mại. |

MAE/RMSE/WAPE trên trang Dự báo được tính riêng SKU với mọi origin có target trong khoảng lọc, không chỉ ba điểm của thẻ. WAPE không có mẫu số hiển thị chưa xác định. Dữ liệu chưa có không được thay bằng 0.

Năm cấu hình đại diện là EXP01, EXP02, EXP03, EXP06S và EXP05S; tên hiển thị ánh xạ rõ từng cấu hình. Các biến thể ML được dùng minh họa chi phí của kết quả có sẵn theo yêu cầu, không phải một quy trình lựa chọn mô hình mới trên test. Tab đầy đủ giữ cả 16 cấu hình. Cost và accuracy cùng giao với tuần chấm điểm 3–8; nhiều forecast cells có thể dùng chung một actual.

Importance/SHAP ở phần nâng cao là rolling OOF H1, không giải thích trực tiếp final weights hoặc đơn hàng đang xem. Phân nhóm trên toàn lịch sử chỉ dùng mô tả.

## Trạng thái và giải thích đơn hàng

Trong bảng tồn kho, lost sales > 0 nghĩa là có nhu cầu chưa đáp ứng; demand = 0 là không phát sinh nhu cầu; còn lại là đáp ứng đủ trong tuần mô phỏng. Trạng thái này không phải xác suất rủi ro tương lai. Forecast tuần tiếp có thể trống ở snapshot cuối vì chưa có kết quả lưu.

Trong bảng đặt hàng, cảnh báo dựa trên thiếu dự tính trong lead time/H3. Đó là heuristic, không xác nhận nhu cầu tiềm ẩn. Order-up-to dùng inventory position = tồn hiện tại + toàn bộ hàng đang vận chuyển làm cơ sở. Một số policy khác dùng tồn dự kiến; hộp chi tiết giữ đúng công thức và quy tắc làm tròn của policy.

Khi chưa chọn, dòng đầu được hiển thị và ghi rõ. Khi chọn một dòng, phần giải thích thay đổi theo đúng cửa hàng/sản phẩm. CSV luôn đủ **599 cặp** theo template gốc dù bảng đang lọc; đối chiếu toàn bộ đơn đã lưu trước khi xuất.

What-if trong phần mở rộng sử dụng mô phỏng lịch sử MA26, thông tin as-of và warm-up hiện có. Chạy bằng nút submit; không sửa Official Test hoặc model. Có thể sử dụng khi bộ lọc lịch sử không chứa tuần đặt hàng Official. Kịch bản giả định không phải kết quả kiểm thử độc lập mới.

## Demo khoảng bốn phút

1. 0–40 giây: Tổng quan, giải thích phạm vi mô phỏng và chi phí–phục vụ.
2. 40–80 giây: Dữ liệu lịch sử và sự khác biệt zero/stockout.
3. 80–140 giây: Phương pháp, origin, ba dự báo H1–H3 và actual hậu kiểm.
4. 140–190 giây: So sánh các mục tiêu và tab 16 cấu hình.
5. 190–240 giây: Snapshot tồn kho, chọn dòng đặt hàng, giải thích và tải CSV.

Chỉ mở What-if/SHAP khi còn thời gian. Không cần huấn luyện hoặc chạy lại Official Test để demo.

## Lỗi và giới hạn

Empty state hướng dẫn đổi bộ lọc; lỗi tài sản hiển thị rõ và có chi tiết, không điền số giả. Mobile cần cuộn dọc, bảng chi tiết có cuộn ngang nội bộ. Ứng dụng chạy local; chưa chứng nhận bảo mật production hoặc quản trị nhiều người dùng.

Máy khác cần bộ assets đã kiểm chứng; không chạy Official Test để tự tạo lại tài sản. Các giới hạn nghiên cứu V1 và prior test exposure vẫn giữ nguyên. Nguồn, manifest và checksum nằm trong tài liệu nghiên cứu/phần nâng cao. Khả năng giải thích của sinh viên cần được kiểm tra qua diễn tập thực tế.
