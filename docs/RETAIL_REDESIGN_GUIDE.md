# Hướng dẫn VN2 Intelligence — Retail Analytics

Phiên bản giao diện 04/12/2026, sáu trang. Đây là công cụ hỗ trợ quyết định dùng dữ liệu nghiên cứu và tồn kho mô phỏng lịch sử. Không theo dõi kho doanh nghiệp trực tuyến hoặc gửi đơn cho nhà cung cấp.

## Khởi động

Từ thư mục dự án, mở `run_dashboard.bat`, hoặc chạy:

```powershell
.venv/Scripts/python.exe -m streamlit run dashboard/graduation_app.py --server.address=127.0.0.1
```

Mở URL Streamlit in trong terminal, thường là `http://127.0.0.1:8501`. Chọn trang bằng sidebar. Đóng terminal bằng Ctrl+C khi xong. Dùng môi trường đã bàn giao và SQLite/artifacts hợp lệ; không chạy train/import/replay chỉ để mở dashboard. Các hướng dẫn cài môi trường nghiên cứu được giữ trong README. Chưa chứng nhận lần cài sạch mới trong đợt redesign này.

`dashboard/app.py` là entry Enterprise 12 trang được lưu cho đối chiếu. Giao diện chính và launcher dùng `dashboard/graduation_app.py`; không mở nhầm hai entry. Với server/profile trình duyệt mới, ưu tiên URL gốc rồi sidebar; giới hạn deep link lạnh của phiên bản trước chưa được tuyên bố đã khắc phục.

## Bộ lọc dùng chung

- Chọn cửa hàng → danh sách sản phẩm chỉ gồm các cặp có thật ở cửa hàng đó. Đổi cửa hàng sẽ bỏ sản phẩm không còn hợp lệ.
- Khoảng ngày giới hạn dữ liệu đang xem; chọn đủ ngày bắt đầu/kết thúc. Lọc này dùng chung khi chuyển trang, còn mô hình/origin/snapshot là điều khiển riêng từng trang.
- Bấm **Đặt lại** để trở về toàn danh mục và khoảng thời gian đầy đủ. Dòng dưới bộ lọc hiển thị số cặp thực tế, không nhân số cửa hàng với số sản phẩm.
- Lịch sử chỉ đến tuần 08/04/2024. Official Test là các tuần 15/04–03/06/2024; chi phí so sánh chính thức chỉ tuần 3–8, tức 29/04–03/06/2024. Mỗi trang ghi rõ phạm vi mình dùng.

## Sáu trang

| Trang | Cách sử dụng | Cách đọc |
|---|---|---|
| Tổng quan | Chọn mô hình/chính sách đã lưu, xem bốn KPI, chi phí tuần và cơ cấu, chọn H1/H2/H3 cho đồ thị thực tế/dự báo. | Cost và fill rate là hai mục tiêu khác nhau. Dải đối chứng báo cả tiết kiệm và chênh lệch fill rate. Nhận định chỉ mô tả phạm vi đang lọc. |
| Phân tích dữ liệu | Xem quy mô, lượng bán, tỷ lệ 0 và cờ hết hàng; đồ thị tuần/top sản phẩm/top cửa hàng; tìm kiếm trong bảng lịch sử và tải CSV. | Chỉ lịch sử, giữ các quan sát 0 và giá trị lớn. In Stock=False không cho biết lượng cầu mất. Mục mở rộng có phân phối, phân nhóm và checksum. |
| Dự báo nhu cầu | Chọn mô hình, một cặp thực tế, origin đã lưu và 13/26/52 tuần nhìn lại. | Ba thẻ H1–H3 có tuần đích. Navy là quan sát, xanh là dự báo, chấm đoạn là actual hậu kiểm; đường ranh origin tách thông tin đã biết. MAE/RMSE/WAPE bên cạnh tính trên chuỗi và tất cả origins trong phạm vi tuần đích, không chỉ ba điểm. |
| So sánh mô hình | Đọc bốn mục tiêu, đồ thị sai số/chi phí/fill rate/đánh đổi; sắp xếp và chuyển tab năm đại diện hoặc đủ 16 cấu hình. | Ô xanh chỉ tốt nhất theo cột, không phải đề xuất chọn mô hình trên test. Chi phí thuộc cả mô hình và chính sách. Mục nâng cao giữ runtime và SHAP/feature importance đã lưu. |
| Quản lý tồn kho | Chọn cấu hình và snapshot cuối tuần. Xem tồn, pipeline, lost sales, chi phí; tra cứu trạng thái từng sản phẩm. | KPI là snapshot, còn đồ thị theo toàn khoảng lọc, có thể gồm khởi tạo tuần 1–2. Đỏ là thiếu đã xảy ra. Không có forecast cuối kỳ hiển thị trống, không phải 0. |
| Đề xuất đặt hàng | Chọn mô hình và tuần đặt. Lọc cửa hàng/sản phẩm hoặc tìm kiếm, bật chỉ cặp cần đặt. Chọn dòng trong bảng để cập nhật giải thích phía trên. | Tồn hiện tại, pipeline, H1–H3, tồn mục tiêu, tồn dự kiến và lượng đặt đều từ quyết định đã lưu/trace đối soát. Cảnh báo là quy tắc từ forecast, không phải xác suất thiếu đã hiệu chuẩn. |

## Actual/forecast ở tổng quan

Mỗi đường đối chiếu chỉ dùng **một horizon**; không cộng gộp H1/H2/H3 vì có chung actual. H3 mặc định có dự báo cho đủ sáu tuần chấm điểm. H1 và H2 chỉ có những tuần mà artifacts đã lưu hỗ trợ; các tuần đích cuối có thể trống do chỉ có sáu kỳ ra quyết định. Không tạo forecast mới để nối đồ thị. Tooltip có ngày đầy đủ; nhãn trục ngắn là ngày/tháng của tuần đích.

Actual ở đây là doanh số quan sát được VN2 dùng làm nhu cầu đầu vào mô phỏng, không phải nhu cầu tiềm ẩn đã phục hồi. Nếu thiếu actual hoặc prediction, không điền 0; ứng dụng cảnh báo coverage và bảng mở rộng có số cặp khớp/tổng cặp. Đây là cách trình bày dữ liệu đã có, không thay đổi phương pháp đánh giá nghiên cứu.

## Xuất CSV và giải thích đơn

Nút **Tải đơn hàng CSV chuẩn VN2** luôn xuất toàn bộ 599 cặp theo đúng template gốc với cột `Store,Product,Orders`, đơn nguyên không âm. Bộ lọc, tìm kiếm hoặc chỉ xem cặp cần đặt không thu gọn file này; file vẫn tải được khi tìm kiếm không ra dòng. Các nút CSV thông thường trên bảng khác xuất dữ liệu khớp bộ lọc, không phải submission VN2.

Order-up-to dùng cơ sở tồn hiện tại + toàn bộ pipeline; làm tròn lên phần thiếu so với mức mục tiêu. Không dùng tồn dự kiến thay cơ sở một cách ngầm định. Lead time hai tuần từ đầu tuần đặt: đơn tuần k đến k+2. Lost sales không chuyển thành backorder. Phần công thức và trace có thể mở để giải thích từng cặp. Các policy khác và What-if lịch sử được giữ trong mục nâng cao, tách riêng kết quả Official đã lưu.

## Khi không có dữ liệu

Chọn khoảng lịch sử trên trang Official sẽ có thông báo chưa có score, và ngược lại. Chọn lại ngày hoặc bấm Đặt lại. Không có forecast đầy đủ H1–H3 thì chọn origin/phạm vi khác. Database/schema/artifact không hợp lệ có thông báo và chi tiết lỗi; kiểm tra bộ tài sản bàn giao, không tạo dữ liệu giả hoặc huấn luyện lại để che lỗi.

## Demo gợi ý

1. Tổng quan: nêu nguồn mô phỏng, chọn Moving Average, đọc chi phí và mức phục vụ; cuộn tới actual/forecast H3.
2. Dữ liệu: lọc một cửa hàng, xem sản phẩm hợp lệ và tra bảng lịch sử; đặt lại.
3. Dự báo: chọn LightGBM hoặc CatBoost, chỉ origin/H1–H3 và actual hậu kiểm; không kết luận ML luôn tốt hơn.
4. So sánh: chỉ đánh đổi cost–service và mở đủ 16 kết quả.
5. Tồn kho: chọn snapshot, phân biệt on-hand/pipeline/lost sales.
6. Đặt hàng: click một dòng, giải thích cơ sở/mục tiêu/làm tròn và tải CSV đủ danh mục.
