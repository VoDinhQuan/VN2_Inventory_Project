# Model cards — Phase 6

## Phạm vi và giao thức

Global models học chung các cặp Store–Product; mỗi horizon có estimator riêng: f_h(X_t) dự báo sales[t+h]. Origin t là tuần hoàn tất; target training phải≤cutoff. Không đưa target_observed/proxy/scaled, sample_weight hoặc date alignment vào X. Giữ599SKU khi đánh giá, không lựa chọn SKU dễ. Đích đánh giá vẫn là doanh số quan sát, không phải nhu cầu thật đã xác minh.

Protocol trước chạy: PHASE6_PROTOCOL.md; cấu hình configs/models/experiment.yaml. Tuning dùng origins100/108trong117tuần đầu,2trials/family với seed2026; OOF38origins ngoài117tuần đầu; model refit12tuần/lần, feature cập nhật mỗi tuần. Baseline Phase5refit mỗi tuần, vì vậy cadence khác nhau. Training origins lấy cách4tuần từindex52để giảm compute; vẫn lấy tất cảSKU. Ngân sách nhỏ không chứng minh hyperparameter optimum; search không tối ưu riêng mỗi preprocessing variant.

## LightGBM point

Boosting cộng dần cây để giảm lỗi của ensemble. Point objective L2: mean(y−f(X))². LightGBM dùng histogram và native categorical split; Store/Product/hierarchy được chuyển pandas categorical với vocabulary chỉ từ train. Category chưa thấy được map missing, không encode như đại lượng liên tục. Search num_leaves∈{7,15}, learning_rate∈[0,04;0,1], tối đa80trees,2CPUthreads, deterministic mode. Learning_rate điều chỉnh bước cộng cây; num_leaves giới hạn độ phức tạp. [Nguồn tham số chính thức](https://lightgbm.readthedocs.io/en/stable/Parameters.html).

## CatBoost point

Cây boosting với categorical handling native; mã danh mục được truyền chuỗi và cat_features, không coi khoảng cách mã có ý nghĩa. Categorical/statistics được học trong train; mapping category chưa biết là __unknown__. Numeric missing để native. RMSE loss, depth∈{3,5}, learning_rate∈[0,04;0,1], tối đa80iterations, seed2026,2threads. Không giả định CatBoost tự giải quyết leakage thời gian: train cutoff và inner chronological holdout do pipeline đảm bảo.

## Early stopping và refit

Trong mỗi outer cutoff,8target-weeks cuối của train là inner earlystop. Fit tạm trên phần trước, chọn bestiteration từ inner loss, rồi fit estimator mới trên toàn train≤cutoff với số iteration đó. Không dùng outer labels để earlystop. Numeric features/scaling causal theo origin; schema categorical tạm và schema cuối được fit đúng subset tương ứng. Native feature missing không fit global imputer. Metadata bundle giữ model/schema/family/cutoff/params/iterations/curve/training_rows; tên file giữ variant/horizon/origin. Chỉ tải joblib do dự án tự tạo và tin cậy.

## Raw/mask và scaling

Mỗi family chạy raw/no-scale,raw/scale,mask/no-scale,mask/scale. Raw vẫn có stockout-aware historical features để cô lập tác động masking, không đồng nghĩa bỏ mọi thông tin stockout. Mask chỉ loại training targets thiếu/censored khỏi loss và tạo NaN effective lags; OOF đánh giá mọi599SKU bằng raw observed target, không loại khó. Với scaling, y_scaled=y_proxy/scale_t; prediction original=max(0,f_h(X_t)×scale_t). Scale_t=trailing mean53tuần/min1, không fit từ tương lai. Mask có thể bỏ nhiều training labels ở chuỗi availability thấp; cần đọc metadata training_rows, không gọi đây là cầu thật.

## LightGBM quantile

Ba q0,1/0,5/0,9 cho mỗi h; raw/no-scale cố định. Pinball ρ_q(e)=max(qe,(q−1)e), e=y−qhat. Coverage=mean(y≤qhat), báo theohorizon/q; không phải fill rate hoặc bảo đảm calibration. Dữ liệu discrete có ties đặc biệtqthấp tại0. Lưu prediction_raw trước rearrangement và prediction sau sắp tăng ba phân vị tại từng SKU/origin/horizon. Mọi forecast clip≥0; ghi số vector crossing trước sửa, và pinball/coverage trước/sau. Không dùng coverage của Official Test để chọn q.

## SHAP, learning curve và residual

Native TreeSHAP bằng LightGBM pred_contrib và CatBoost ShapValues, không cài thư viện shap ngoài. Kiểm tra sum(feature contributions)+base=model output trước clipping/rescale với atol1e−6. Mean absolute SHAP trên256rowH1của block cuối; cùng các vị tríSKUcho8variants. SHAP của variant scaled ở đơn vị model scaled, không so trực tiếp trị tuyệt đối giữa scaled/unscaled hoặc diễn giải nhân quả. Không dùng SHAP để tự chọn feature rồi báo OOF cũ như một kiểm thử độc lập.

Nguồn API: [CatBoost ShapValues](https://catboost.ai/docs/en/concepts/shap-values?lang=en), [LightGBM Booster pred_contrib](https://lightgbm.readthedocs.io/en/latest/pythonapi/lightgbm.Booster.html). Đây là nguồn phương pháp, không phải nguồn số liệu kết quả VN2.

Learning curve là inner loss qua boosting rounds, không learning-curve theo kích thước dataset. Residual định nghĩa prediction−actual, positive là overforecast; worst cases lưu top100absolute errors, không xóa khỏi metric. Demand pattern lấy từ training-origin labels trong baseline OOF, không EDA descriptive toàn kỳ.

## Cài đặt và tái lập

Optuna chưa có ở venv ban đầu, đã cài5.1.0cùng dependencies và lưu requirements-phase6-lock.txt; requirements-lock.txt gốc giữ nguyên. Optuna TPE với startup1/2trials là search tối thiểu có kiểm soát, không khẳng định tối ưu hoặc convergence. [Tài liệu Optuna](https://optuna.readthedocs.io/en/stable/reference/samplers/generated/optuna.samplers.TPESampler.html).

```powershell
.\.venv\Scripts\python.exe scripts/train_models.py
.\.venv\Scripts\python.exe scripts/evaluate_forecasts.py
.\.venv\Scripts\python.exe -m pytest -q --junitxml=reports/forecasting_pytest.xml
```

Results và kết luận định lượng sau chạy được ghi riêng tại docs/ML_RESULTS.md, results/forecasting/summary.json và metrics CSV. Official Test không dùng cho selection; final models fit lịch sử với params đã khóa, chưa predict hoặc chấm Official Test. Chưa tối ưu inventory policy ở Phase6.
