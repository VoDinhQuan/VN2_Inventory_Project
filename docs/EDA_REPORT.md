# EDA & Demand Segmentation — Phase 3

Báo cáo được sinh trực tiếp bởi scripts/run_eda.py từ historical_long.parquet đã kiểm chứng hash với Data Audit. Không nạp Official Test hay kết quả benchmark. Tất cả số liệu dưới đây là tính toán trên dataset cục bộ, không sao chép thống kê từ bài báo. Toàn bộ nhãn ở đây chỉ mô tả toàn lịch sử, không được dùng trực tiếp làm feature cho modeling.

Thời điểm: 2026-11-27T18:31:47.636150+07:00. Phạm vi: 12/04/2021–08/04/2024; 67 cửa hàng, 297 sản phẩm, 599 cặp thực tế, 157 tuần, 94.043 quan sát. SHA-256 đầu vào: `db5a2348abd3adf58b7aaf02e684615c37342a921b264eb1ceefeaf3443a1333`.

## 1. Thống kê và phân phối

Tổng sales 276,648 đơn vị; mean 2.9417, sample std 10.4271, median 1.0, P95 11.0, P99 43.0, max 494 đơn vị/SKU-tuần. Sales quan sát là lượng bán, không phải ground truth của cầu không ràng buộc.

Hàm ý: cần đánh giá model theo cả scale và từng chuỗi; so raw với scaling/loss phù hợp trong fold. Không lấy trung bình tổng thể làm policy chung cho mọi SKU hoặc coi đuôi lớn là lỗi dữ liệu.

## 2. Sản lượng theo thời gian, cửa hàng, sản phẩm và hierarchy

Chuỗi cao nhất Store 61/Product 124 bán 15,518 đơn vị; thấp nhất Store 61/Product 230 bán 50 đơn vị. Mean sales mỗi chuỗi từ 0.3185 đến 98.8408 đơn vị/tuần.

- Store: 67 mã; mã 61 đứng đầu 88,313 đơn vị (31.92%), có 224 chuỗi. Bảng `by_Store.csv` có cả sản lượng mỗi series-tuần.

- Product: 297 mã; mã 124 đứng đầu 44,771 đơn vị (16.18%), có 20 chuỗi. Bảng `by_Product.csv` có cả sản lượng mỗi series-tuần.

- ProductGroup: 111 mã; mã 240201 đứng đầu 88,547 đơn vị (32.01%), có 40 chuỗi. Bảng `by_ProductGroup.csv` có cả sản lượng mỗi series-tuần.

- Division: 47 mã; mã 2402 đứng đầu 88,547 đơn vị (32.01%), có 40 chuỗi. Bảng `by_Division.csv` có cả sản lượng mỗi series-tuần.

- Department: 26 mã; mã 24 đứng đầu 88,547 đơn vị (32.01%), có 40 chuỗi. Bảng `by_Department.csv` có cả sản lượng mỗi series-tuần.

- DepartmentGroup: 6 mã; mã 11 đứng đầu 131,371 đơn vị (47.49%), có 145 chuỗi. Bảng `by_DepartmentGroup.csv` có cả sản lượng mỗi series-tuần.

- StoreFormat: 3 mã; mã 2 đứng đầu 213,440 đơn vị (77.15%), có 513 chuỗi. Bảng `by_StoreFormat.csv` có cả sản lượng mỗi series-tuần.

- Format: 3 mã; mã 216 đứng đầu 213,440 đơn vị (77.15%), có 513 chuỗi. Bảng `by_Format.csv` có cả sản lượng mỗi series-tuần.


Hàm ý: tổng sản lượng chịu tác động số SKU được quan sát trong cửa hàng/nhóm; không kết luận cửa hàng hiệu quả hơn chỉ vì tổng lớn. Hierarchy là mã ẩn danh, không có tên/địa lý/giá hoặc ngày hiệu lực; có thể thiết kế thí nghiệm global/hierarchical pooling, chưa khẳng định giúp giảm lỗi hay chi phí.

## 3. Zero sales, stockout và missing

Có 40,614 sales=0 (43.1866%); 10,517 cờ False (11.1832%). Trong số sales=0, 30,097 ô có In Stock=True và 10,517 ô có In Stock=False. P(False | sales=0)=25.8950%; P(sales=0 | True)=36.0331%. Không có sales>0 đi kèm False trong lịch sử hiện tại. Không được diễn giải đó là quy luật áp dụng cho mọi dataset.

Missing gốc trong 15 cột long: 0 ô; zero không phải missing. Không điền thiếu, không đổi số 0 thành NA, không tự suy ra lost demand.

Hàm ý: Phase 4 cần đối chiếu raw/mask/downweight/ước lượng chỉ bằng quá khứ. Cờ cùng tuần chỉ dùng ở đây để mô tả; không dùng cờ tuần cần dự báo khi chưa biết tại origin. Tồn kho mô phỏng không thay thế cờ dataset.

## 4. Trend, seasonality và autocorrelation

OLS trên sales tổng có slope 4.7044 đơn vị/tuần mỗi bước tuần. Mean 26 tuần đầu 1201.00, 26 tuần cuối 2044.77 đơn vị/tuần (thay đổi 70.26%); zero ratio tương ứng 58.26% và 37.95%. Hai cửa sổ này ở mùa khác nhau; không tách được trend, seasonality, thay đổi danh mục hay availability bằng so sánh này.

ACF tổng lag1=0.5173, lag52=0.4628; ACF sai phân lag1=-0.2969. Median ACF series lag52=0.0693. ACF dùng mean và denominator toàn chuỗi; không phải Pearson giữa hai đoạn đã center riêng. Không có kiểm định nhiều giả thuyết hoặc khẳng định ý nghĩa thống kê từ nhìn đồ thị.

Mỗi tuần ISO có 3–4 quan sát; seasonal index là mean sales tổng theo ISO week chia mean của 52 mean tuần. Các năm biên không đầy đủ, chỉ khoảng ba chu kỳ năm. Tổng từng năm không so trực tiếp như tăng trưởng cùng kỳ; bảng yearly_exposure ghi số tuần thực có.

Hàm ý: giữ seasonal naive trong so sánh, kiểm thử lag 1/52 và calendar theo rolling folds. Không áp đường trend/seasonal index fit toàn kỳ cho feature lịch sử; không suy mùa vụ của tổng thành mùa vụ cho mọi SKU.

## 5. Gián đoạn và phân nhóm ADI/CV²

ADI=T/Npositive, giữ cả zero đầu/cuối chuỗi; CV²=[sample std của sales dương / mean sales dương]², ddof=1. Ngưỡng ADI=1,32 và CV²=0,49; dưới ngưỡng là thấp, bằng ngưỡng thuộc phía cao. Smooth=(ADI thấp,CV² thấp); Erratic=(thấp,cao); Intermittent=(cao,thấp); Lumpy=(cao,cao). Đây là sơ đồ SBC xấp xỉ, không phải bằng chứng nhóm nào cần một model cố định. [Syntetos, Boylan & Croston (2005)](https://doi.org/10.1057/palgrave.jors.2601841).

Median ADI=1.8690, median CV²=0.4281; chuỗi số 0 liên tục dài nhất=93 tuần; có 371 chuỗi bắt đầu bằng ít nhất một tuần sales=0. Không biết ngày listing nên không tự cắt các tuần đầu. mean_event_gap chỉ tính khoảng giữa hai lần dương quan sát được, khác ADI vì không gồm biên; không dùng thay định nghĩa ADI.

### demand_segment

| Nhóm | Số chuỗi | Tỷ lệ chuỗi | Tỷ trọng sản lượng |
|---|---:|---:|---:|
|Erratic|36|6.01%|24.58%|
|Intermittent|318|53.09%|23.10%|
|Lumpy|193|32.22%|15.76%|
|Smooth|52|8.68%|36.57%|



### xyz_segment

| Nhóm | Số chuỗi | Tỷ lệ chuỗi | Tỷ trọng sản lượng |
|---|---:|---:|---:|
|X|15|2.50%|18.23%|
|Y|85|14.19%|44.80%|
|Z|499|83.31%|36.97%|



### abc_segment

| Nhóm | Số chuỗi | Tỷ lệ chuỗi | Tỷ trọng sản lượng |
|---|---:|---:|---:|
|A|203|33.89%|80.05%|
|B|255|42.57%|15.03%|
|C|141|23.54%|4.92%|



Hàm ý ADI/CV²: đối chiếu Croston/SBA và global ML trên cùng folds; kiểm tra forecast occurrence/size nếu có cơ sở, không tự chọn model theo phân nhóm hoặc mặc định tăng safety stock khi ADI cao.

## 6. XYZ và ABC theo sản lượng

XYZ dùng sample CV của **toàn sales gồm 0**, khác CV² của lượng dương: X nếu CV≤0,5; Y nếu 0,5<CV≤1; Z nếu CV>1. ABC theo tổng đơn vị/SKU trên training window, không theo tiền: xếp giảm dần; A gồm nhóm bắt đầu trước mốc80%, B trước95%, còn lại C. Giữ item vượt mốc trong nhóm hiện tại và không tách những item bằng sản lượng, nên tỷ trọng có thể vượt80%/95%. Đây là quy ước dự án được cấu hình công khai, không ngưỡng tối ưu cho VN2.

Hàm ý: ABC giúp ưu tiên kiểm tra các chuỗi ảnh hưởng sản lượng lớn; không đo lợi nhuận hoặc chi phí kinh doanh vì thiếu giá. XYZ phản ánh biến động có cả zero; chỉ dùng như giả thuyết feature/phân tích lỗi. Mọi policy theo nhóm phải được kiểm chứng validation.

## 7. Outlier analysis

Có 4,649 ô (4.94%) vượt upper Tukey fence Q3+1,5×IQR tính riêng từng chuỗi; 4 chuỗi IQR=0, trong đó các giá trị dương có thể dễ bị gắn cờ. Ngưỡng dùng toàn lịch sử chỉ để báo cáo, không phải bộ lọc có thể áp vào backtest. Không có nhãn khuyến mãi/lỗi nhập; outlier có thể là quan sát hợp lệ. Không xóa, winsorize hoặc sửa.

Hàm ý: theo dõi error nhạy với spike, so MAE/RMSE và robust preprocessing ở phase sau. Nếu thử clipping phải fit threshold trong train fold và so ablation, không mặc định cải thiện tồn kho.

## 8. Quy tắc chống leakage và tái lập

`DemandSegmenter.fit(history, training_end=...)` bắt buộc cutoff, chỉ tính thống kê và ABC từ dữ liệu≤cutoff; `transform(keys)` gắn nhãn đã fit, không nhìn sales validation/test. Cần tạo instance/fit mới cho mỗi fold. Chuỗi chưa thấy trả Unseen; all-zero/one-positive/missing trả trạng thái Undefined có lý do, không tự gán Smooth. Không sinh NA→0. Nếu có missing trong portfolio thì ABC để Undefined vì thứ hạng thiếu dữ liệu. Bảng series_statistics_descriptive.csv có scope descriptive_only_not_model_features.

Run manifest summary.json ghi hash đầu vào, audit manifest, code và mọi bảng/hình, timestamp và phiên bản thư viện. Dữ liệu nguồn/processed bất biến qua chạy; báo cáo không đọc thư mục reports/benchmark/. [Tài liệu phương pháp ACF của Hyndman & Athanasopoulos](https://otexts.com/fpp3/graphics.html#autocorrelation) chỉ làm nguồn công thức, không làm nguồn số liệu dataset.

## 9. Biểu đồ và nhận xét theo nhóm

### Phân phối doanh số quan sát lịch sử

![Phân phối doanh số quan sát lịch sử](../reports/eda/figures/01_distribution.png)

Median 1.0, mean 2.94, P99 43.0, max 494 đơn vị/SKU-tuần.

Hàm ý dự báo/tồn kho: So sánh loss/scale phù hợp với phân phối lệch; không đồng nhất doanh số với cầu tiềm ẩn.

Nguồn bảng: `descriptive_statistics.csv`. Bản SVG có cùng tên trong figures/.

### Tổng doanh số tuần và xu hướng lịch sử

![Tổng doanh số tuần và xu hướng lịch sử](../reports/eda/figures/02_weekly_trend.png)

Tổng 276,648 đơn vị; hệ số OLS 4.70 đơn vị/tuần mỗi bước tuần.

Hàm ý dự báo/tồn kho: Kiểm tra độ thích nghi bằng rolling validation; không dùng đường OLS toàn kỳ như feature quá khứ.

Nguồn bảng: `weekly_sales.csv; trend_summary.csv`. Bản SVG có cùng tên trong figures/.

### Sản lượng theo cửa hàng: 15 mã đứng đầu

![Sản lượng theo cửa hàng: 15 mã đứng đầu](../reports/eda/figures/03_by_Store.png)

Mã 61 chiếm 31.92%; top 15 chiếm 86.67%.

Hàm ý dự báo/tồn kho: Chuẩn hóa theo số series để tránh nhầm quy mô danh mục với năng suất; đánh giá sai số theo nhóm.

Nguồn bảng: `by_Store.csv`. Bản SVG có cùng tên trong figures/.

### Sản lượng theo sản phẩm: 15 mã đứng đầu

![Sản lượng theo sản phẩm: 15 mã đứng đầu](../reports/eda/figures/04_by_Product.png)

Mã 124 chiếm 16.18%; top 15 chiếm 70.25%.

Hàm ý dự báo/tồn kho: Chuẩn hóa theo số series để tránh nhầm quy mô danh mục với năng suất; đánh giá sai số theo nhóm.

Nguồn bảng: `by_Product.csv`. Bản SVG có cùng tên trong figures/.

### Sản lượng theo phân cấp sản phẩm và loại cửa hàng

![Sản lượng theo phân cấp sản phẩm và loại cửa hàng](../reports/eda/figures/05_hierarchy.png)

Có 111 ProductGroup và 3 StoreFormat; mã không có nhãn giải mã.

Hàm ý dự báo/tồn kho: Có thể kiểm thử học chéo hierarchy; chưa có bằng chứng hierarchy giúp giảm forecast error hoặc chi phí.

Nguồn bảng: `by_DepartmentGroup.csv; by_StoreFormat.csv`. Bản SVG có cùng tên trong figures/.

### Chuỗi có sản lượng cao nhất và thấp nhất

![Chuỗi có sản lượng cao nhất và thấp nhất](../reports/eda/figures/06_top_bottom_series.png)

Tổng mỗi series từ 50 đến 15518 đơn vị trong 157 tuần.

Hàm ý dự báo/tồn kho: So mô hình global với baseline, báo cáo theo scale; series thấp vẫn cần theo dõi lost sales, không tự loại.

Nguồn bảng: `top_10_series.csv; bottom_10_series.csv`. Bản SVG có cùng tên trong figures/.

### Tỷ lệ doanh số bằng 0 và cờ hết hàng theo tuần

![Tỷ lệ doanh số bằng 0 và cờ hết hàng theo tuần](../reports/eda/figures/07_zero_stockout_time.png)

Sales=0: 43.19%; cờ False: 11.18% toàn lịch sử.

Hàm ý dự báo/tồn kho: Tách intermittency khỏi censoring; không thay mọi sales=0 bằng missing hoặc nhu cầu ước lượng.

Nguồn bảng: `weekly_sales.csv`. Bản SVG có cùng tên trong figures/.

### Doanh số bằng 0 khác cờ hết hàng

![Doanh số bằng 0 khác cờ hết hàng](../reports/eda/figures/08_zero_stockout_cross.png)

Có 30,097 ô sales=0 dù In Stock=True; 0 ô sales>0 với cờ False.

Hàm ý dự báo/tồn kho: Cờ không đo lượng cầu mất; cần thí nghiệm stockout-aware riêng và tránh feature cờ chưa biết.

Nguồn bảng: `zero_stockout_cross.csv`. Bản SVG có cùng tên trong figures/.

### Mẫu doanh số theo tuần ISO và năm

![Mẫu doanh số theo tuần ISO và năm](../reports/eda/figures/09_seasonality.png)

Mỗi tuần ISO có 3–4 quan sát; seasonal index mô tả từ 0.72 đến 2.40.

Hàm ý dự báo/tồn kho: Chỉ khoảng ba chu kỳ năm và năm biên không đầy đủ; kiểm thử seasonal baseline, không khẳng định mẫu mùa vụ ổn định.

Nguồn bảng: `seasonality_year_week.csv; seasonality_iso_week.csv`. Bản SVG có cùng tên trong figures/.

### Tự tương quan sales tổng: raw và sai phân

![Tự tương quan sales tổng: raw và sai phân](../reports/eda/figures/10_autocorrelation.png)

Raw ACF lag 1=0.517, lag 52=0.463; sau sai phân lag 1=-0.297.

Hàm ý dự báo/tồn kho: Trend có thể làm ACF cao; lag/seasonal feature phải được kiểm chứng trên validation, không suy từ tổng sang mọi SKU.

Nguồn bảng: `aggregate_acf.csv; series_acf.csv`. Bản SVG có cùng tên trong figures/.

### Phân nhóm ADI và CV²: toàn lịch sử, chỉ mô tả

![Phân nhóm ADI và CV²: toàn lịch sử, chỉ mô tả](../reports/eda/figures/11_demand_segments.png)

Erratic: 36 chuỗi; Intermittent: 318 chuỗi; Lumpy: 193 chuỗi; Smooth: 52 chuỗi.

Hàm ý dự báo/tồn kho: Đối chiếu Croston/SBA và global ML theo nhóm; nhãn cho modeling phải fit lại trong từng training fold.

Nguồn bảng: `series_statistics_descriptive.csv; counts_demand_segment.csv`. Bản SVG có cùng tên trong figures/.

### Biến động XYZ và mức tập trung ABC theo sản lượng

![Biến động XYZ và mức tập trung ABC theo sản lượng](../reports/eda/figures/12_xyz_abc.png)

A: 203 chuỗi / 80.05% sản lượng; B: 255 chuỗi / 15.03% sản lượng; C: 141 chuỗi / 4.92% sản lượng.

Hàm ý dự báo/tồn kho: ABC không phải giá trị doanh thu/lợi nhuận; không tự tăng safety stock theo nhãn khi chưa mô phỏng validation.

Nguồn bảng: `counts_xyz_segment.csv; counts_abc_segment.csv`. Bản SVG có cùng tên trong figures/.

### Mức tập trung sản lượng trong các chuỗi

![Mức tập trung sản lượng trong các chuỗi](../reports/eda/figures/13_volume_concentration.png)

203/599 chuỗi đầu tiên đạt ít nhất 80% tổng sản lượng quan sát.

Hàm ý dự báo/tồn kho: Báo cáo cả weighted và per-series errors; tránh để nhóm quy mô lớn che khuất chuỗi nhỏ.

Nguồn bảng: `volume_pareto.csv`. Bản SVG có cùng tên trong figures/.

### Gián đoạn doanh số: ADI và chuỗi số 0 liên tục

![Gián đoạn doanh số: ADI và chuỗi số 0 liên tục](../reports/eda/figures/14_intermittency.png)

Median ADI=1.87; max zero-run=93 tuần; median leading-zero=1 tuần.

Hàm ý dự báo/tồn kho: Không loại zero đầu chuỗi để làm đẹp ADI; chưa biết ngày listing nên không gán chắc chắn là chưa kinh doanh.

Nguồn bảng: `series_statistics_descriptive.csv; observed_positive_event_gaps.csv`. Bản SVG có cùng tên trong figures/.

### Điểm bất thường theo ngưỡng IQR từng chuỗi

![Điểm bất thường theo ngưỡng IQR từng chuỗi](../reports/eda/figures/15_outliers.png)

4,649 ô vượt Q3+1,5×IQR; 4 chuỗi IQR=0.

Hàm ý dự báo/tồn kho: Đây là cờ thống kê, có thể là sales hợp lệ; giữ nguyên, không tự cắt đỉnh hoặc kết luận khuyến mãi.

Nguồn bảng: `outlier_by_series.csv; outlier_observations.csv`. Bản SVG có cùng tên trong figures/.

### Dữ liệu thiếu trong lịch sử

![Dữ liệu thiếu trong lịch sử](../reports/eda/figures/16_missing_values.png)

Tổng 0 ô thiếu trong 15 cột; không điền thiếu và không đổi zero thành missing.

Hàm ý dự báo/tồn kho: Không cần imputation dữ liệu gốc hiện tại; NaN do lag/mask sau này là vấn đề riêng cần fit trong fold.

Nguồn bảng: `missing_values.csv`. Bản SVG có cùng tên trong figures/.

## 10. Kiểm chứng và giới hạn

Kiểm thử và kết quả chạy notebook được ghi tại reports/eda/VALIDATION.md và pytest_results.xml. Mọi kết luận ở đây là mô tả, không phải bằng chứng nhân quả hoặc kết quả so mô hình. Không mô tả sales bị censor là cầu thật; tỷ lệ False không đo lượng cầu mất. Không có giá bán hoặc giá trị hàng hóa, ngày listing, promotion hay dữ liệu tồn kho lịch sử đầy đủ. Phase 4 chưa thực hiện; chưa huấn luyện hoặc tối ưu chính sách.
