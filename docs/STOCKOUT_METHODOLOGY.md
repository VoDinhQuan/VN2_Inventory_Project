# Stockout handling và feature engineering — Phase 4

## Ý nghĩa dữ liệu

Nhu cầu thật là lượng khách muốn mua, không quan sát trực tiếp đầy đủ khi thiếu hàng. Doanh số quan sát là sales ghi trong CSV, có thể thấp hơn nhu cầu thật. Nhu cầu ước lượng là proxy do một quy tắc lịch sử tạo ra; không khẳng định đã phục hồi chính xác cầu mất. Trong simulator VN2, sales CSV là nhu cầu đầu vào, khác lượng sales được policy phục vụ.

Sales=0 chỉ chứng minh quan sát bán0đơn vị; kể cả khi In Stock=True cũng không chứng minh nhu cầu tiềm ẩn chính xác bằng0. `zero_with_stock` là zero không bị cờ cảnh báo, không đặt tên là true_zero_demand. False biểu thị hết hàng cuối tuần, đánh dấu suspected censoring, không xác định bao nhiêu cầu mất. NA sales khác số0; NA flag khác False. Không suy cờ từ inventory mô phỏng.

## Bốn phương án ablation đã triển khai

| method | Lịch sử effective_sales / nhãn proxy | Weight |
|---|---|---|
| raw | Giữ raw sales, kể cả0với False |1với nhãn có giá trị |
| mask | Đặt effective tại suspected censoring thành NA |0ở nhãn NA |
| weight | Giữ raw; giảm tác động suspected censoring |0,25ở False,1ở còn lại,0nếu sales thiếu |
| historical | Tại sales có giá trị và False: max(raw, mean các raw sales có True trong13tuần **trước** quan sát) |1nếu proxy có giá trị |

Historical không dùng quan sát cùng tuần làm donor; không dùng proxy trước làm donor để tránh lan truyền ước lượng. Chỉ raw có True mới là donor. Nếu không có donor, proxy để NA và is_imputed=False; missing sales gốc luôn giữ NA, không tự điền. Đây là lựa chọn bảo thủ, chưa được so forecast/inventory performance. Cấu hình weights/window là giá trị cố định để thực nghiệm, không tối ưu từ Official Test.

## Ranh giới thời gian

preprocess lọc ngày≤origin **trước** chuẩn hóa giá trị. Mọi feature, rolling, normalization chỉ dùng dữ liệu đã lọc; không bfill, không mean toàn157tuần cho một origin cũ. Input thiếu tuần lịch bị từ chối để tránh hiểu lag theo số dòng sai; phải biểu diễn tuần thiếu bằng row có sales NA, không tự biến thành0.

FeaturePipeline.inference là builder dùng chung cho training và prediction. training gọi cùng builder cho mỗi origin, rồi join target riêng bằng Store/Product/target_week. Origin>training_cutoff bị từ chối; H1/H2/H3 vượt cutoff bị loại. Target proxy ở tuần u có thể dùng lịch sử trước u, nhưng không đi vào input ở origin<u. Nhãn thực hiện/cờ nhãn chỉ dùng để tạo label/weight trong dữ liệu training đã biết tại cutoff, không dùng làm predictor tương lai.

Dynamic scaling là mean trailing effective sales 53 tuần, tối thiểu1, không annualize; tính riêng tại mỗi origin, không fit mean trên toàn training fold rồi dùng ngược cho origin cũ. Khi inference, nhân prediction_scaled với scale đúng bản ghi để trở về đơn vị. Scale là một ablation có thể tắt, chưa có bằng chứng giúp model.

## Khi không có cờ stockout mới

Truyền `flags_available_through` là tuần cuối thật sự được cấp cờ. Cờ sau ngày này bị đổi thành unknown trong bản sao; giá trị cờ thực tế dù có trong input cũng bị che. Sales mới vẫn được sử dụng sau khi đã quan sát. Unknown không bị mask, không giảm trọng số như False và không làm donor imputation; có missing ratio để model nhận biết. Nếu upstream không có cột in_stock thì toàn bộ cờ là unknown. Kịch bản nhận cờ cập nhật đúng runner và kịch bản không nhận cờ phải được báo cáo riêng khi backtest. Phase4 chỉ kiểm chứng cơ chế bằng fixture lịch sử, không chạy hay tối ưu Official Test.

## API và nghiệm thu

```python
p = FeaturePipeline()  # configs/features.yaml
x = p.inference(history, origin='2024-04-08')
train = p.training(history, origins=['2024-03-11'], training_cutoff='2024-04-08')
x_no_new_flags = p.inference(history, '2024-04-08', flags_available_through='2024-03-11')
```

Có thể bật/tắt method, stockout_features, scaling, hierarchy, lags và rolling_windows cho ablation. Không dùng nhãn segmentation descriptive toàn kỳ từ EDA. Không fit model hoặc lựa chọn phương án tốt nhất ở Phase4.

Kiểm thử future perturbation: thay sales và cờ sau cutoff, xác nhận preprocessing, effective estimates, scale và toàn bộ prediction inputs trước cutoff không đổi cho cả4methods; training request cùng cutoff cũng không đổi. Có test che cờ sau availability cutoff, test lag/scale bằng expected tính tay và training/inference equality, alignment H1–H3, missing/no donors và dữ liệu lỗi. Kết quả chạy thật: reports/features/summary.json, pytest_results.xml. Lệnh:

```powershell
.\.venv\Scripts\python.exe scripts/build_feature_samples.py
.\.venv\Scripts\python.exe -m pytest -q --junitxml=reports/features/pytest_results.xml
```

Giới hạn: chưa xử lý stockout reporting delay theo từng row ngoài availability cutoff chung; hierarchy coi tĩnh theo dữ liệu cung cấp; không khôi phục true demand; chưa kiểm chứng cải thiện accuracy/cost. Cần kiểm tra phase model với rolling folds và cùng raw targets. Dừng trước Phase5.
