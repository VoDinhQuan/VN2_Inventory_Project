# Giải thích thuật toán để trình bày khi bảo vệ

Đây là cách giải thích implementation của đồ án, không thay phần công thức và nguồn ở Chương 2–4. Mỗi giải thích nên nối “đầu vào → thao tác → đầu ra → giới hạn”. Ví dụ minh họa là số tính tay, không phải kết quả VN2 mới.

## 1. Naive và moving average

Naive tin rằng tuần sắp tới giống tuần vừa biết. Nếu tuần cuối bán0, nó dự báo0; nếu có spike, nó lặp spike. MA lấy trung bình một số tuần gần nhất, giúp giảm nhiễu nhưng phản ứng chậm khi mức bán đổi. Code có MA4/13/26. Ví dụ tính tay: ba lượng[0,2,4] có mean2; không có nghĩa model đã dự báo2 cho SKU cụ thể nào. Nguồn: `src/baselines.py`.

## 2. Seasonal naive và level smoothing

Seasonal naive dùng cùng vị trí52 tuần trước, nên cần đủ chu kỳ và dễ sai khi mùa vụ thay đổi. `ets_ann` cập nhật mức bằng alpha 0,1: lấy10% quan sát mới và90% mức cũ. Đây là smoothing đơn đã chạy, không mô hình tự chọn toàn họ ETS. Nguồn: baseline code/tests.

## 3. Croston và SBA

Tưởng tượng một chuỗi nhiều tuần không bán, lâu lâu bán một lô. Croston ghi hai thông tin: một lần dương thường bán bao nhiêu và thường cách bao nhiêu tuần. Chia hai mức đã san bằng để có lượng trung bình/tuần; chỉ update khi có event dương. SBA nhân thêm(1−alpha/2) để hiệu chỉnh; alpha 0,1 tạo hệ số 0,95. All-zero trả0; chuỗi không bán lâu sau một event vẫn có forecast dương. Nguồn phương pháp: bibliography Croston/SBA; implementation: baseline code.

## 4. Global model và direct horizons

Thay vì599 model hoàn toàn riêng, một estimator cho mỗi H học nhiều chuỗi bằng lag, rolling và categorical. H1/H2/H3 là ba bài toán với target khác nhau; không dùng futureactual để nối chúng. “Global” nói về việc học chung chuỗi, không nói đã fit toàn bộ thời gian trước khi backtest.

## 5. Gradient boosting, LightGBM và CatBoost

Boosting bắt đầu từ một dự báo, thêm cây mới để giảm phần lỗi còn lại. Learning rate điều chỉnh bước cộng, leaves/depth giới hạn độ chi tiết, số cây điều chỉnh độ dài quá trình. LightGBM và CatBoost là thư viện đã có; đồ án chọn cách biểu diễn dữ liệu, fit và kiểm chứng, không tự sáng tạo thuật toán lõi. Categorical IDs là nhãn chứ không khoảng cách số học. Không nói CatBoost tự sửa mọi leakage thời gian hoặc mọi tính năng trongpaper đều đã bật.

## 6. Scaling

Mức bán của một chuỗi lớn có thể lấn át chuỗi nhỏ khi học loss theo đơn vị. Chia các mức theo mean trailing53 tuần, có cận1, rồi nhân lại đầu ra giúp model học hình dạng tương đối. Scale chỉ tính từ prefix đến origin. Không dùng toàn157 tuần để scale một origin cũ. Hiệu quả được đo bằng ablation, không coi scaling luôn có lợi.

## 7. Stockout handling

Raw giữ doanh số gốc; mask không dùng một phần nhãn nghi censoring để học; weighting giảm trọng số; historical imputation tạo proxy từ donor in-stock quá khứ. Chỉ raw/mask được train so sánh hoàn chỉnh ở các bảng chính. Các phương pháp này không biết true lost demand. Unknown flag được giữ riêng, không đổi zero thành False. Nguồn: `stockout_handler.py`, phương pháp luận.

## 8. Quantile và pinball loss

Point forecast cho một mức; quantile cho các ngưỡng q khác nhau. Với q cao, dự báo thấp hơn actual chịu phạt tương đối lớn hơn. Model độc lập có thể dự báo q thấp lớn hơn q cao; code lưu raw và sắp lại thứ tự. Coverage là tỷ lệ actual không vượt ngưỡng, không phải fill rate. q 0,9 không đảm bảo phục vụ90% trong mô phỏng nhiều tuần.

## 9. Optuna và early stopping

Optuna thử các cấu hình và đo objective trên inner historical origins; ngân sách hai trials/family nên chỉ là tìm kiếm pilot. Early stopping chọn số cây từ phần cuối **bên trong train**, rồi refit đúng cutoff. Outer validation để đánh giá, không dùng làm early stopping. Frozen runner hardcode vài knobs, guard QA chỉ cho cấu hình canonical; không hứa đổi YAML sẽ thay mọi setting.

## 10. Inventory engine

Đầu tuần ghi đơn và xếp ngày đến, nhận hàng đến hạn, phục vụ=min(stock, demand), phần không phục vụ là lost sales, phần còn là endingstock. Lostsales không biến thành nợ. Chi phí bằng 0,2 ×ending+1 ×lost theo rulecanonical; không tính holding transit. Đơn tuần 1, L2 đến tuần 3. Nguồn: `inventory_engine.py` và manual oracle.

## 11. Inventory position và projected inventory

Position cộng on-hand với mọi pipeline, nhưng projection phải xét tuần nhận cụ thể. Hàng có thể hết trước khi đơn mới tới; không trừ forecast lead time để giữ một giá trị âm như backlog. Projection dùng max(stock−forecast,0) từng tuần, thêm receipts đúng hạn; trước H3 đã cộng pipeline cũH3 nhưng chưa cộng đơn mới. Đây là ý nghĩa `projected_before_receipt` trong trace.

## 12. Policies và finite search

WOS dùng coverage×H1; order-up-to dùng tổng forecasts của protectionperiod; safety thêm half-widthquantile heuristic. Projected/quantile trừ projectedbase thay vì toàn position. Policy riêng ceil(max(target−base,0)); official giữ rounding nguồn. Grid chọn tốt nhất trong những candidate đã liệt kê, không nghiệm tối ưu toàn cục. Monte Carlo chưa chạy nên không trình bày như model thứ chín.

## 13. Metrics và cách nói kết quả

MAE là sai số tuyệt đối trung bình, RMSE nhạy spike hơn, WAPE chuẩn hóa theo tổng actual, Bias biểu thị hướng lệch. WAPE0 denominator là undefined, không được cho0 để làm đẹp. Cost và fill rate phụ thuộc quyết định/state/cost ratio. Trongrun đã khóa, Croston cost {{EXP03.score}} EUR nhưng fill {{EXP03.fill_rate}}%, phải nêu kèm benchmark fill {{EXP01.fill_rate}}%. Nguồn: metrics.py và comparison CSV.

## 14. SHAP và order explanation

SHAP phân bổ đầu ra model theo các feature trong điều kiện thuật toán, không causal. Artifacts hiện thuộc rolling OOF H1 sample, không final model mọi SKU. Order explanation khác SHAP: đó là trace số học tồn/pipeline/forecast/target/base/ceil. Người dùng phải thấy hai loại giải thích phục vụ hai câu hỏi khác nhau.

## 15. Reproducibility và kiểm chứng

Hash giúp phát hiện byte thay đổi so snapshot, không chứng thực nhà cung cấp độc lập. Parity cùng đơn giúp đối chiếu simulator, không chứng minh policy tối ưu. Futureperturbation giúp bắt dùng tương lai trong các tình huống test, không formal proof mọi trường hợp. Có {{qa.tests}} testspass ở Phase 11 và clean retrain khớp; vẫn phải trình bày những giới hạn. Dùng các câu “trong phạm vi/tập cấu hình đã thử” khi kết luận.
