# Feature Dictionary — Phase 4

Đơn vị bản ghi: Store–Product–forecast_origin–horizon. Origin t là tuần đã hoàn tất và đã biết sales; target_week=t+h tuần, h∈{1,2,3}. Đặt trước tuần k tức origin=k−1; đơn đến đầu k+2 tương ứng H3. Lag1 trong API này là sales của t (mới nhất), lag2 là t−1; không gọi lag1 là t−1 khi origin là cuối t.

| Cột/nhóm | Công thức/ý nghĩa | Đơn vị và giới hạn |
|---|---|---|
| Store, Product | Khóa gốc | Mã danh mục, chưa encode |
| forecast_origin | Tuần cuối thông tin được phép thấy | Ngày thứ Hai |
| horizon, target_week | h và origin+h tuần | 1/2/3, ngày |
| scale | max(1, mean effective_sales của tối đa 53 tuần cuối đã biết); thiếu hết thì1 | Đơn vị/tuần; scaling=false thì1 |
| history_weeks | Số tuần từ quan sát đầu đến origin | Tuần |
| lag_1/2/3/4/8/13/26/52 | effective_sales[t−lag+1]/scale | Không đơn vị; thiếu lịch sử trả NA |
| rolling_mean/median/std/min/max_4/13/26 | Cửa sổ trailing kết thúc tại t, chia scale | std sample ddof1; thiếu hết trả NA, std cần≥2 quan sát |
| trend_4_13 | (mean4−mean13)/scale | Không đơn vị |
| zero_ratio_13 | Số raw_sales=0 / số raw_sales có quan sát trong13tuần | Tỷ lệ; mẫu số0→NA |
| weeks_since_positive | t−tuần raw_sales dương gần nhất | Tuần; chưa có dương→NA |
| adi_asof | Số tuần lịch / số tuần raw_sales dương | Tuần/lần; có missing hoặc không dương→NA |
| stockout_ratio_13 | False / số cờ đã biết trong13tuần | Tỷ lệ, không phải lost-demand ratio |
| flag_missing_ratio_13 | Cờ chưa biết / số tuần cửa sổ | Tỷ lệ |
| sales_missing_ratio_13 | Raw thiếu / số tuần cửa sổ | Tỷ lệ |
| imputed_ratio_13 | Số quan sát đã ước lượng / số tuần cửa sổ | Tỷ lệ |
| ProductGroup/Division/Department/DepartmentGroup/StoreFormat/Format | Thuộc tính gốc đã cung cấp trong history đến origin | Mã; không fit encoder, từ chối hierarchy đổi trong lịch sử cung cấp |
| target_iso_week, target_year | Calendar của target_week đã biết trước | Tuần ISO/năm |
| week_sin, week_cos | sin/cos(2π×ISOweek/52,1775) | Không đơn vị, quy ước năm trung bình |

Các cột kiểm toán preprocessing: raw_sales giữ giá trị sales gốc; in_stock nullable boolean; sales_missing, flag_missing, suspected_censored, observed_zero, zero_with_stock được tính lại từ nguồn thay vì tin cột derived đầu vào. effective_sales là raw hoặc bản mask/proxy, estimated_sales và is_imputed ghi riêng nguồn ước lượng. observation_weight dùng để tạo sample_weight của nhãn.

Training thêm target_observed (sales gốc), target_proxy (effective sales), target_scaled=target_proxy/scale tại **origin**, sample_weight. Những cột này tuyệt đối không nằm trong prediction input. Mọi target_week phải≤training_cutoff; nhãn thiếu có weight0 và vẫn giữ NA, không tự đổi nhãn thành0. Khi train model phải lọc nhãn NA trước fit dù weight0; đánh giá trên target_observed riêng, không tự đánh giá độ chính xác bằng proxy đã tạo.

forecast_origin/target_week là metadata alignment, không đưa datetime thô vào ma trận numeric. Calendar đã có các cột riêng. Chưa triển khai encoder/model; IDs/hierarchy phải được khai báo categorical hoặc encode fit riêng trên train ở phase modeling. Input sample không phải toàn bộ các cột đều là numeric estimator-ready.

Input mẫu thật và toàn bộ tên cột thực tế: reports/features/summary.json cùng các Parquet. Chưa tạo hoặc huấn luyện mô hình. NaN feature do thiếu history/mask được giữ nguyên; chưa fit imputer numeric/encoder toàn fold. Nếu model cần numeric fill, phải bổ sung transformer fit trên train ở giai đoạn model, không điền bằng validation/inference.
