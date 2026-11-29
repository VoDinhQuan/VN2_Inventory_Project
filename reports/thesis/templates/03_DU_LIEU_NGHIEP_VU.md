# Chương 3. Phân tích dữ liệu và bài toán nghiệp vụ

## 3.1. Nguồn gốc, cấu trúc và provenance

Bộ VN2 cục bộ đi kèm README, source benchmark/replay/simulator, CSV và winner report. Nguồn công khai được đối chiếu với [SupChains (n.d.)](BIBLIOGRAPHY.md#supchainsnd). Reference được giữ nguyên, SHA-256 trước/sau các phase; checksum chứng minh bất biến cục bộ, chưa chứng minh archive upstream byte-identical. Dữ liệu thuộc nhà bán lẻ ẩn danh; không có thông tin khách hàng, giá bán, doanh thu hoặc địa chỉ cửa hàng để suy đoán.

{{table.files}}

Wide format đặt mỗi tuần ở một cột. Chuyển sang long format dùng khóa `(Store, Product, date)`; không nối dọc các file Week 1–8 vì chúng là snapshot tích lũy, sẽ đếm lặp lịch sử. Toàn bộ {{hist.pairs}} cặp được giữ, không sinh tích Descartes. Encoding byte hiện có là ASCII đọc được bằng UTF-8, không cần chuyển mã tùy tiện.

## 3.2. Data Dictionary và quan hệ bảng

**Bảng 3.2. Từ điển dữ liệu nghiệp vụ rút gọn**

| Bảng/biến | Kiểu chuẩn và ý nghĩa | Khóa/đơn vị và điểm cần tránh |
|---|---|---|
| Sales: Store, Product | Nullable integers, mã ẩn danh | Khóa cặp thực tế, không là mức đo liên tục |
| Sales: cột ngày/date, sales | Monday date và số nguyên không âm | Tuần và đơn vị bán quan sát; missing không đổi thành0 |
| In Stock: in_stock | Nullable boolean | True còn hàng cuối tuần, False hết cuối tuần, unknown giữ NA |
| Master | ProductGroup, Division, Department, DepartmentGroup, StoreFormat, Format | Phân cấp mã, không có tên giải mã/ngày hiệu lực |
| Initial State | Tồn cuối Week 0, pipeline và trường trạng thái nguồn | Snapshot khởi tạo chung, không phải lịch sử kho thật |
| Submission Template | Store, Product, một cột lượng đặt | Đúng thứ tự mẫu, nguyên không âm |
| historical_long | Store, Product, date, sales, in_stock và hierarchy | Một cặp–tuần; tách historical với official_test |

Nguồn: `docs/DATA_DICTIONARY.md`, `reports/data_audit/column_schema.csv` và source loader chính thức. Từ điển đầy đủ trong phụ lục, không suy ý nghĩa sản phẩm từ mã số. Một số trường giao dịch Initial State là placeholder0; không tự “sửa” bằng công thức của tuần mô phỏng đã vận hành.

File In Stock dù tên Week 0 chứa cả cờ test tới03/06/2024. Data layer phải cắt theo as-of-date trước khi tạo đặc trưng. Files Sales Week 1–8 chỉ kiểm tra schema/tính toàn vẹn trong Data Audit; không phân tích nhu cầu test để lựa chọn mô hình. Dữ liệu lịch sử, dữ liệu chính thức đã reveal, giá trị ước lượng và mô phỏng được gắn scope riêng.

## 3.3. Chất lượng dữ liệu

Data Audit xác nhận các snapshot có cùng khóa/thứ tự, phần chồng lấn nhất quán, không bản ghi trùng hoặc giá trị âm/nonfinite/noninteger trong miền số lượng. Historical long có {{hist.missing}} ô thiếu ở nguồn đã kiểm tra. Kết luận này chỉ áp dụng bộ hiện tại; loader vẫn hỗ trợ hoặc từ chối thiếu theo contract, không thay việc audit dữ liệu mới.

Có {{hist.zeros}} quan sát sales=0, tương ứng {{hist.zero_pct}}%; cờ False là {{hist.false_flags}} ô, tương ứng {{hist.false_pct}}%. Trong các tuần zero có {{hist.zero_true}} ô vẫn True. Do đó không thể đổi mọi zero thành stockout hoặc impute tất cả. False cũng không xác định lượng cầu bị mất; code giữ raw sales để đối chiếu phương pháp.

## 3.4. Thống kê mô tả, phân phối và thời gian

Tổng lượng bán historical là {{hist.sales}} đơn vị. Phân phối lệch, nhiều zero và một số đỉnh lớn khiến metric theo đơn vị gộp dễ bị ảnh hưởng bởi chuỗi quy mô cao. Điều này tạo cơ sở thử scaling và đánh giá theo nhóm, không phải lý do loại chuỗi khó.

**Hình 3.1. Phân phối doanh số quan sát lịch sử — đơn vị/SKU-tuần**

![Phân phối doanh số](figures/3_1_distribution.png)

Nguồn: `reports/eda/figures/01_distribution.png`, bảng `descriptive_statistics.csv`. Chú thích: biểu đồ gốc có nhãn phân phối/đơn vị. Nhận xét: phần lớn quan sát nhỏ trong khi đuôi phải dài; xem đồng thời MAE và RMSE, không kết luận mọi đỉnh là lỗi.

**Hình 3.2. Tổng lượng bán theo tuần và đường mô tả xu hướng — đơn vị/tuần**

![Tổng sales tuần](figures/3_2_weekly.png)

Nguồn: `reports/eda/figures/02_weekly_trend.png`, `weekly_sales.csv`, `trend_summary.csv`. Nhận xét: mức tổng thay đổi theo thời gian, nhưng xu hướng fit toàn kỳ chỉ dùng báo cáo. Mùa khác nhau và availability thay đổi có thể cùng tác động; không chuyển đường này thành feature cho origin trước đó.

EDA có bảng theo cửa hàng, sản phẩm và phân cấp; tổng lớn cần đọc cùng số cặp được quan sát. Hierarchy là snapshot tĩnh, nên không xác thực được phân loại lịch sử có thay đổi hay không. Mô tả seasonality và ACF cho thấy cần đối chứng seasonal naive; khoảng lịch sử chỉ có vài chu kỳ năm nên không chứng minh mùa vụ ổn định cho mọi SKU. Các bảng/hình gốc, công thức ACF và nhận xét chi tiết được giữ trong `docs/EDA_REPORT.md`, liên kết ở phụ lục.

## 3.5. Nhu cầu gián đoạn và phân nhóm

Với T tuần đầy đủ và \(N_+\) tuần sales dương, \(ADI=T/N_+\). Với ít nhất hai lượng dương, \(CV^2=(s_+/\bar y_+)^2\), trong đó \(s_+\) là độ lệch chuẩn mẫu với ddof=1, \(\bar y_+\) là trung bình các lượng dương. All-zero, thiếu hoặc quá ít lần dương có trạng thái không xác định, không ép vào Smooth. Ngưỡng xấp xỉ ADI1,32/CV²0,49 tham khảo [Syntetos và cộng sự (2005)](BIBLIOGRAPHY.md#sbc2005); dự án khai báo trường hợp bằng ngưỡng thuộc phía cao.

{{table.segments}}

**Hình 3.3. Phân nhóm ADI–CV² trên toàn historical — trục không có đơn vị**

![Phân nhóm nhu cầu](figures/3_4_segments.png)

Nguồn: `reports/eda/figures/11_demand_segments.png`; từng điểm là một cặp, đường tham chiếu là ngưỡng phân nhóm. Nhận xét: các nhóm gián đoạn chiếm phần lớn số chuỗi nhưng không thay thế đánh giá forecast/policy. Nhãn mô tả toàn lịch sử chỉ dành cho chương này; nhãn cho modeling phải fit trong từng prefix train.

XYZ dùng CV của toàn sales kể cả zero, khác CV² lượng dương; ABC theo tổng **sản lượng**, không theo doanh thu vì không có giá. Quy ước XYZ0,5/1,0 và ABC80%/95% là lựa chọn phân tích công khai của đồ án, không ngưỡng tối ưu từ VN2. Ties và item vượt ranh giới được xử lý nhất quán theo segmentation code.

## 3.6. Stockout, outlier và ý nghĩa nghiệp vụ

**Hình 3.4. Bảng chéo zero sales và availability — số quan sát SKU-tuần**

![Zero so với stockout flags](figures/3_3_zero_flags.png)

Nguồn: `reports/eda/figures/08_zero_stockout_cross.png`, `zero_stockout_cross.csv`. Chú thích: cờ phản ánh tồn cuối tuần từ nguồn, không là tồn simulator. Nhận xét: zero khi True chứng minh không thể đồng nhất zero với stockout; nếu masking quá rộng sẽ bỏ nhiều thông tin hợp lệ.

Có {{hist.outliers}} ô vượt upper Tukey fence theo chuỗi. Đồ án không xóa hoặc winsorize vì thiếu nhãn lỗi/khuyến mãi; các điểm này có thể là quan sát hợp lệ. Fence fit toàn historical chỉ là mô tả, không bộ lọc hợp lệ cho backtest. Missing ở dữ liệu hiện tại bằng 0 không có nghĩa code được phép giả định mọi dữ liệu tương lai đầy đủ; QA đã phát hiện điểm ADI v1 và lưu bản sửa v2 riêng.

## 3.7. Phát biểu bài toán nghiệp vụ và giới hạn

Người lập kế hoạch cần biết dữ liệu nào đã sẵn có, forecast nào được dùng, đơn sẽ tới khi nào và tác động cost–service trong cùng điều kiện. Hệ thống cần trả lời được vì sao đề xuất đặt một lượng, thay vì chỉ hiển thị con số. Không có phỏng vấn doanh nghiệp thực; requirements được suy từ rule VN2 và các use case nghiên cứu đã triển khai.

RQ1 được trả lời trong phạm vi bộ dữ liệu: doanh số có nhiều zero, khác biệt quy mô và dấu hiệu giới hạn quan sát; dữ liệu sạch theo các kiểm tra miền/khóa nhưng không đồng nghĩa quan sát được true demand. Kết luận này dẫn tới đối chứng raw/mask/scaling và quy trình an toàn thời gian ở Chương 4.
