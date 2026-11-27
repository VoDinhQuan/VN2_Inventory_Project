# Kết quả Phase 5 — Baseline và rolling validation

Protocol được ghi trước thực nghiệm tại EXPERIMENT_PROTOCOL.md; hash được lưu trong results/baselines/summary.json. Chỉ dùng historical Parquet đã audit; không chọn tham số bằng Official Test.117tuần train đầu kết thúc03/07/2023;40tuần validation10/07/2023–08/04/2024.38origins chung03/07/2023–18/03/2024, H1–H3 đầy đủ trong lịch sử. Tổng546.288OOF,68.286/model,22.762/model/horizon. Mỗi origin có expanding train, pattern và MASE scale fit riêng, không dùng nhãn EDA toàn kỳ.

## Bảng so sánh thực tế (pooled H1–H3)

| Model | MAE (đơn vị) | RMSE (đơn vị) | WAPE | Bias (đơn vị) | MASE | Chi phí validation EUR |
|---|---:|---:|---:|---:|---:|---:|
| Naive |2,4398|8,7262|73,70%|0,0237|1,2663|61.720,4|
| MA4 |2,1978|7,9856|66,39%|0,0414|1,1227|39.905,4|
| MA13 |2,1394|7,6627|64,62%|0,1064|1,0866|35.449,6|
| MA26 |2,0741|7,5532|62,65%|−0,0268|1,0579|34.185,0|
| Seasonal Naive52 |2,3993|6,7989|72,47%|−0,1089|1,2697|39.022,8|
| Croston0,1 |2,0694|7,3984|62,51%|0,0022|1,0596|34.119,8|
| SBA0,1 |2,0355|7,4063|61,49%|−0,1634|1,0487|34.238,8|
| ETS(A,N,N)0,1 |2,0593|7,3904|62,21%|0,0355|1,0564|34.380,2|

Nguồn: metrics_overall.csv và inventory_comparison.csv. Không đồng nhất68.286forecast-target pairs với số quan sát nhu cầu độc lập: các horizons/origins có target chồng lấn. Dự báo tốt nhất theo MAE khác theo RMSE và khác theo cost; chưa có kiểm định ý nghĩa thống kê hay chọn policy tối ưu.

## Giải thích kết quả và nhu cầu gián đoạn

- Naive sao chép tuần gần nhất: tuần0dễ kéo forecast về0, spike dễ bị lặp cho cả H1–H3. Thực tế chi phí holding48.586,4EUR cao, dù shortage13.134EUR thấp; fill rate83,30% không đồng nghĩa chi phí tốt nhất.
- MA giảm nhiễu; MA26 tốt hơn MA4/13 về MAE trong validation này nhưng có thể chậm khi mức cầu đổi. Không khẳng định window dài luôn tốt; chỉ ba window được khai báo trước, chưa tìm trên test.
- Seasonal Naive có RMSE thấp nhất nhưng MAE cao hơn SBA: có thể khớp một số spike mùa vụ lớn và sai ở nhiều tuần thấp/zero. Khoảng3năm lịch sử và availability thay đổi hạn chế lặp chính xác năm trước. Đây là cách giải thích phù hợp kết quả, không chứng minh nguyên nhân bằng metric tổng.
- Croston tách size và interval nên không biến forecast về0ngay sau zero, nhưng không tự giảm forecast khi một chuỗi ngừng bán lâu. SBA giảm bias lý thuyết bằng hệ số0,95; tại đây Bias âm−0,1634và shortage20.919EUR, cao hơn Croston19.442EUR. Vì chi phí bất đối xứng, MAE thấp hơn không bảo đảm cost thấp hơn.
- ETS(A,N,N) là level smoothing có alpha cố định, thích nghi dần với mọi tuần kể cả zero. Đây không phải ETS seasonal/trend hoặc fit likelihood chọn cấu trúc; statsmodels không có trong venv, không thêm dependency hoặc gọi một phương pháp khác như đã fit đầy đủ ETS. MAE2,0593cho thấy baseline level smoothing đáng giữ trong so sánh, chưa chứng minh vượt SBA về accuracy.

Theo pattern tại origin, H1 Intermittent: MAE ETS1,2074/SBA1,2135/Croston1,2298/Naive1,3873; H1 Lumpy: SBA1,4745/Croston1,4977/Naive1,7750. H1 Erratic: Naive7,8593thấp hơn SBA7,9326, dù tổng thể Naive kém hơn. Không chọn estimator theo pattern từ một bảng này; cần kiểm chứng lựa chọn trong giao thức nested validation về sau. Xem đủ H1/H2/H3 tại metrics_pattern.csv; store/product tại metrics_store.csv/metrics_product.csv.

MASE dùng denominator lag1 train. Tất cả68.286bản ghi/model có scale hợp lệ. MASE>1không nói model thua forecast Naive thực tế trên validation: denominator là lỗi naive **train**, còn MAE naive trên validation là đại lượng khác. WAPE/Bias dùng đúng đơn vị trong protocol; nhóm denominator0trảNAcó valid count, không thay bằng0.

## Simulated initial state và cost

26tuần warm-up09/01/2023–03/07/2023dùng MA13chung, bắt đầu0inventory/pipeline. Các model có state giống nhau trước validation; sau đó chạy liên tục40tuần với order-up-to forecast3tuần trừ inventory position, ceil≥0. Raw historical sales là demand đầu vào mô phỏng; có thể đã censored nên đây không phải hiệu quả kinh doanh trên cầu thật.

Không dùng official Initial State để giả làm lịch sử. Chi phí chỉ40tuần validation, không tính warm-up; average_inventory trong CSV là trung bình đơn vị **mỗi SKU-tuần**, không phải tổng tồn chuỗi cửa hàng. Có pipeline terminal được ghi lại, không tính holding pipeline/terminal salvage. Không so các cost này với4.334EURofficial score6tuần. Policy/alpha/windows không được tối ưu theo cost validation ở phase này.

## Kiểm chứng và tái lập

14testmới có expected thủ công choNaive/MA/Seasonal/Croston/SBA/ETS, all-zero, missing, metrics denominators, future perturbation, alignment và common warm-up. Toàn bộ121pass/0fail/0skip; XML reports/baselines_pytest.xml. Trên dữ liệu thật không có series-origin train toàn0trong38folds; zero-case vẫn kiểm tra bằng fixture, không giả tạo series VN2. Mọi forecast không âm. Raw/reference hash không đổi.

OOF và paths dạng Parquet; CSV grouped metrics chứa đủ horizon/store/product/pattern/origin. Manifest ghi input/config/protocol/code hashes; validation.json ghi kiểm tra outputs, counts/alignment và test report. Folder results/ được Git ignore nhưng file thật tồn tại trong workspace, tái tạo được bằng:

```powershell
.\.venv\Scripts\python.exe scripts/run_baselines.py
.\.venv\Scripts\python.exe -m pytest -q --junitxml=reports/baselines_pytest.xml
```

Chưa xử lý stockout/scaling trong baseline run này để giữ raw đối chứng; chưa huấn luyện ML, chưa mở Official Test để selection. Dừng trước Phase6.
