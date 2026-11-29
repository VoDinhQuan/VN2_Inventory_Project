# Chương 1. Tổng quan đề tài

## 1.1. Lý do chọn đề tài và bối cảnh

Quyết định đặt hàng bán lẻ phải được đưa ra trước khi biết nhu cầu trong thời gian hàng về. Đặt ít có thể làm mất bán hàng; đặt nhiều làm tăng tồn và chi phí giữ hàng. Bài toán càng khó khi cùng một sản phẩm có quy mô và tần suất bán khác nhau giữa cửa hàng. Vì vậy, chất lượng dự báo cần được xem xét cùng tác động của chính sách đặt hàng, thay vì chỉ trình bày một chỉ số sai số tổng hợp.

Đồ án chọn VN2 vì bộ dữ liệu và simulator công khai cung cấp quy tắc thực nghiệm có thể đối chiếu. [SupChains (n.d.)](BIBLIOGRAPHY.md#supchainsnd) mô tả cuộc thi đặt hàng theo tuần trên dữ liệu nhà bán lẻ ẩn danh. Đồ án không sử dụng thống kê thị trường chưa xác minh để suy rộng về quy mô ngành, cũng không xác định danh tính doanh nghiệp. Bối cảnh bán lẻ ở đây là vấn đề quản trị nhu cầu–tồn kho được phản ánh trong bài toán VN2, không phải khảo sát doanh nghiệp Việt Nam.

## 1.2. Vấn đề nghiên cứu

Có ba khó khăn nối tiếp nhau. Thứ nhất, sales quan sát có thể thấp hơn nhu cầu tiềm ẩn khi hết hàng; số0 cũng có thể là một tuần không phát sinh bán hàng hoặc không có nhu cầu. Thứ hai, độ trễ giao hàng làm cho quyết định hiện tại phải dùng dự báo nhiều tuần, đồng thời xét hàng đang vận chuyển. Thứ ba, lựa chọn mô hình có sai số nhỏ không tự xác định chính sách có chi phí thấp và mức phục vụ phù hợp. Một hệ thống thiếu kiểm soát thời gian, nguồn dữ liệu hoặc trạng thái kho có thể tạo kết quả nhìn hợp lý nhưng không hợp lệ.

Từ đó, vấn đề trung tâm được đặt ra: làm thế nào xây dựng một quy trình có thể kiểm chứng từ dữ liệu bán hàng tới đề xuất đặt hàng, đồng thời trình bày trung thực đánh đổi giữa độ chính xác, chi phí và mức phục vụ?

## 1.3. Mục tiêu và câu hỏi nghiên cứu

Mục tiêu tổng quát là xây dựng, kiểm chứng và hiện thực hóa hệ thống hỗ trợ quyết định tồn kho theo điều kiện VN2. Các mục tiêu cụ thể gồm audit và chuẩn hóa dữ liệu; tạo đặc trưng an toàn theo thời gian; so sánh dự báo; xác minh simulator; lựa chọn tham số trên lịch sử; lưu nguồn và kết quả; cung cấp giao diện tra cứu, giải thích và What-if.

**Bảng 1.1. Câu hỏi nghiên cứu và phép kiểm tra dự kiến**

| Mã | Câu hỏi nghiên cứu | Bằng chứng dùng trả lời |
|---|---|---|
| RQ1 | Lịch sử VN2 có đặc điểm gián đoạn, chênh lệch quy mô và giới hạn quan sát nào cần xét? | Data Audit, EDA và cross-tab zero–flags |
| RQ2 | Global ML đa chân trời có cải thiện accuracy so với baseline trên validation cùng thời điểm không? | OOF cùng keys, MAE/RMSE/WAPE/Bias theo H và nhóm |
| RQ3 | Masking và dynamic scaling có mang lại cải thiện nhất quán không? | Các cặp ablation cùng family/policy, không thay SKU |
| RQ4 | Accuracy tốt hơn có dẫn tới cost và fill rate tốt hơn đồng thời không? | Forecast metrics, simulator parity và bảng policy/official cost–service |
| RQ5 | Hệ thống có truy vết, tái lập và hoạt động đúng trong phạm vi đồ án không? | Manifest, SQLite reconciliation, tests, sandbox tái lập và dashboard smoke |

Nguồn: thiết kế nghiên cứu của đồ án, ánh xạ với `docs/EXPERIMENT_PROTOCOL.md`, các protocol Phase 6–8 và QA Phase 11. Đây là câu hỏi tổng hợp cho báo cáo từ các thí nghiệm đã thực hiện; không mô tả bảng này như một đăng ký nghiên cứu có trước mọi quan sát EDA.

## 1.4. Đối tượng, phạm vi và đơn vị phân tích

Đối tượng là {{hist.pairs}} chuỗi Store–Product thực tế, không phải tích mọi cửa hàng với mọi sản phẩm. Lịch sử {{hist.weeks}} tuần gồm {{hist.observations}} quan sát từ12/04/2021 đến08/04/2024. Official Test gồm tám tuần sau lịch sử, sáu lần đặt và sáu tuần tính điểm. Forecast nhắm doanh số quan sát H1–H3; simulator coi sales CSV là nhu cầu đầu vào theo quy tắc VN2. Hai tầng này không chứng minh dự báo được nhu cầu tiềm ẩn ngoài đời.

Các phương pháp chính đã triển khai là baseline, LightGBM/CatBoost, quantile LightGBM, chính sách hữu hạn và mô phỏng lost sales. Không thuộc phạm vi: ERP, thanh toán, quản lý khách hàng, đơn hàng thương mại thật, tối ưu giá, chứng nhận triển khai production và Monte Carlo chưa triển khai. Chi phí tiền tệ trong kết quả là chi phí mô phỏng theo EUR được VN2 quy định, không phải tổng chi phí kế toán doanh nghiệp.

## 1.5. Phương pháp và đóng góp

Nghiên cứu kết hợp phân tích dữ liệu, thực nghiệm có kiểm soát thời gian và xây dựng phần mềm. Dữ liệu được audit trước khi đặc trưng hóa. Historical expanding-window validation phục vụ chọn phương pháp; simulator được so cùng đơn với source chính thức. Configuration/model hashes được đóng băng trước replay hoàn chỉnh. Software QA dùng giá trị tính độc lập, thay đổi dữ liệu tương lai và tái lập trong môi trường mới.

Đóng góp là sự tích hợp có truy vết và đánh giá theo quyết định, không phải sáng tạo LightGBM, CatBoost, Croston hoặc định lý tồn kho mới. Việc ML có thể không thắng baseline, và việc giảm cost có thể làm giảm fill rate, được coi là kết quả cần giải thích. Hạn chế prior exposure của test được công khai thay vì gọi test hoàn toàn chưa thấy. Phân biệt tham khảo, tái lập và hiện thực riêng được làm rõ ở Chương 2 và Chương 4.

## 1.6. Bố cục báo cáo

Chương 2 thiết lập khái niệm và giới hạn lý thuyết. Chương 3 xác định dữ liệu thực sự cho phép kết luận gì. Chương 4 chuyển các điều kiện đó thành pipeline và công thức quyết định. Chương 5 mô tả phần mềm hiện thực phương pháp. Chương 6 đánh giá kết quả và độ tin cậy. Chương 7 trả lời từng RQ, tổng hợp đóng góp và hướng phát triển. Cấu trúc này nối bằng chứng dữ liệu với quyết định vận hành và giới hạn suy rộng.
