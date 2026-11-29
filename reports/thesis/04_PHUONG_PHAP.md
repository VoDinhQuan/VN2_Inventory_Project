# Chương 4. Phương pháp và mô hình

## 4.1. Khung nghiên cứu và phân biệt vai trò phương pháp

Khung nghiên cứu nối bốn bước: dữ liệu được kiểm định → dự báo theo thông tin sẵn có → quyết định có xét pipeline → mô phỏng và đánh giá. Mỗi bước giữ metadata/cutoff để phép so sánh không bị thay đổi bởi số cặp hoặc lịch tuần. Thiết kế tham khảo predict-then-optimize, nhưng các lựa chọn được xác minh bằng source/artifacts của đồ án, không suy rằng đã tái lập toàn bộ giải pháp đội thắng.

**Bảng 4.1. Trạng thái phương pháp trong đồ án**

| Thành phần | Trạng thái và vai trò |
|---|---|
| Official benchmark/simulator | Source tham chiếu giữ nguyên, benchmark tái lập và simulator riêng kiểm parity |
| Baseline, global ML, quantile | Đã hiện thực, huấn luyện và đánh giá bằng artifacts thực |
| Raw/mask, có/không scaling | Đã so trong thí nghiệm ML và ablation |
| Weighting/historical imputation | Pipeline có implementation/tests; chưa có so sánh ML/official hoàn chỉnh như raw/mask |
| Safety/projected/quantile/WOS/order-up-to | Đã finite-grid validation; không global optimum |
| Monte Carlo cost-aware | Chưa triển khai/kiểm thử; không có kết quả để báo cáo |

Nguồn: `src/`, `configs/`, model cards và manifest; đây là trạng thái hiện thực, không gán tất cả lựa chọn trong framework thành đóng góp thuật toán mới.

## 4.2. Tiền xử lý và stockout handling

Pipeline giữ `raw_sales`, chuẩn hóa ngày Monday, khóa và nullable flag. Các trạng thái missing observation, observed zero và suspected censored được phân biệt. Raw method không thay sales. Mask đưa effective value/nhãn nghi bị giới hạn ra khỏi loss hợp lệ, nhưng không xóa SKU khỏi đánh giá. Weighting gán trọng số nhỏ hơn cho suspected observations; missing target có trọng số0. Unknown flag không tự suy từ zero hoặc tồn simulator.

Historical imputation dùng donor trước origin/tuần cần ước lượng và đã xác nhận in-stock. Với cửa sổ w, proxy cho tuần suspected là giá trị lớn hơn giữa sales quan sát và trung bình donor hợp lệ của w tuần trước. Không có donor thì không bịa giá trị. Missing gốc không được tự điền; proxy không được gọi là nhu cầu thật đã phục hồi. Trong các kết quả chính, chỉ raw/mask được train đối chứng; không trình bày imputation là phương pháp đã cải thiện metric.

## 4.3. Đặc trưng, scaling và target

Đặc trưng lấy từ prefix đến t. Quy ước `lag_1` là tuần mới nhất đã biết **t**, không phải t−1; do đó H1 có target t+1 và không bị dùng làm feature. `lag_j=y_{t-j+1}`. Rolling windows kết thúc tại t, calendar lấy từ tuần đích vốn biết trước. Metadata origin/target/nhãn/weight không đưa vào InputSchema của model.

**Bảng 4.2. Nhóm đặc trưng đã dùng**

| Nhóm | Thành phần | Cơ chế an toàn |
|---|---|---|
| Lag | 1,2,3,4,8,13,26,52 | Chỉ effective sales≤t |
| Rolling | Mean/median/std/min/max cửa sổ4,13,26 | Right-aligned; không center qua tương lai |
| Trend/intermittency | Mean4−mean13, zero ratio, weeks-since-positive, ADI | Prefix theo chuỗi; raw zero khác missing |
| Availability | Stockout ratio, flag missing, sales missing, imputed ratio | Chỉ flags đã biết; unknown giữ ý nghĩa |
| Calendar | Tuần ISO, năm, sin/cos mùa vụ tuần đích | Lịch biết trước, không realized sales |
| Hierarchy | Store/Product và mã Master | Categorical vocabulary fit trên train; Master static là giả định |
| Scale/history | Trailing scale, số tuần đã có | Không fit toàn lịch sử cho origin cũ |

Nguồn: `src/features.py`, `src/forecasting.py`, `configs/features.yaml`, `docs/FEATURE_DICTIONARY.md`. Hierarchy hiện dùng mã danh mục tĩnh; không tuyên bố đã có mô hình reconciliation phân cấp hoặc group-sales lags ngoài code.

Với effective series \(x\), scale \(s_{i, t}\) là mean53 tuần gần nhất có giá trị, chặn dưới1; nếu không có giá trị hợp lệ thì1 là đơn vị scale bảo vệ chứ không điền sales. Khi bật scaling:

\[
y^{scaled}_{i, t+h}=x_{i, t+h}/s_{i, t},\qquad
\widehat y_{i, t+h|t}=\max(0, s_{i, t}f_h(X_{i, t})). \tag{4.1}
\]

Scale tính ở origin, không từ target tương lai. Target scaled/proxy chỉ dành cho loss; metric dùng raw observed target. Các giá trị trailing với NaN tuân theo phương pháp xử lý đã khóa. QA phát hiện fast ADI v1 không giữ unknown sau missing raw; v2 sửa riêng, chưa thay frozen models. Trên historical đầy đủ v1/v2 có kiểm tra equivalence.

## 4.4. Baseline và mô hình học máy

Baseline gồm naive, MA4/13/26, seasonal naive52, Croston, SBA và level smoothing `ets_ann`. Croston/SBA dùng alpha 0,1; khởi tạo size bằng lượng dương đầu, interval bằng vị trí lần dương đầu cộng1, giữ cả các zero đầu chuỗi. Nếu cả history bằng 0, trả forecast0. Seasonal naive thiếu chu kỳ hoặc baseline nhận missing không hợp lệ thì báo lỗi, không tạo giá trị thay thế.

LightGBM và CatBoost là global models với estimator riêng H1, H2, H3. Raw/mask×scaling tạo các biến thể kiểm soát. Categorical được truyền native, schema học trên train; category chưa biết được map unknown/missing theo family. Numeric missing được xử lý theo native implementation. Point loss là squared-error/RMSE; quantile LightGBM riêng ở q 0,1/0,5/0,9 dùng raw/no-scale.

Hyperparameters chọn trong initial training bằng Optuna TPE, hai trials mỗi family, seed2026, hai CPU threads, tối đa80 cây. Đây là ngân sách pilot, không convergence proof. Optuna sampler tham khảo [tài liệu chính thức](BIBLIOGRAPHY.md#optunadocs). Tham số selected thực tế:

```json
{
  "lightgbm": {
    "num_leaves": 15,
    "learning_rate": 0.09983034563220446
  },
  "catboost": {
    "depth": 5,
    "learning_rate": 0.09983034563220446
  }
}
```

Nguồn: `results/forecasting/selected_params.json`. Trong mỗi cutoff, tám target-weeks cuối của train dành chọn số vòng early stopping, rồi refit toàn train hợp lệ. Code frozen hardcode một số knobs; guard Phase 11 chỉ cho canonical config. Không sửa YAML rồi cho rằng đã dùng seed/trees/origins khác.

## 4.5. Validation design và kiểm soát leakage

Historical initial117 tuần kết thúc03/07/2023;40 tuần đích validation10/07/2023–08/04/2024. Origins chung03/07/2023–18/03/2024 có đủ H1–H3 nằm trong history, nên có 38 origins chứ không40 origins đầy đủ. Mọi model giữ599 cặp và cùng origin/target. Baselines cập nhật mỗi origin; ML refit block 12 tuần, training origins thưa4 tuần từ index52 để giới hạn compute. Cadence khác nhau là yếu tố cần thừa nhận khi so runtime/accuracy.

HPO dùng origin indices100/108 nằm trong117 tuần đầu. Nhãn hợp lệ thỏa `target_week≤fit_cutoff≤forecast_origin`. Donor/imputer/scaler/vocabulary và nhãn demand pattern đều chỉ dùng prefix. Training frame có thể lưu target tương lai để thuận tiện join, nhưng bộ lọc target-cutoff quyết định tập fit; InputSchema loại toàn bộ target metadata. Future perturbation tests thay sales/flags sau cutoff để kiểm tra preprocessing, scale và prediction inputs trước cutoff không đổi.

Policy tuning dùng20 tuần đầu của40 tuần cuối, evaluation dùng20 tuần sau, với common simulated initial state và warm-up theo protocol. Đoạn này đã có tiếp xúc qua EDA/ML nên không gọi untouched final holdout. Official Test không dùng cho chọn tham số, và limitations prior exposure được trình bày ở Chương 6.

## 4.6. Simulator và mô hình toán

Gọi k là tuần quyết định/mô phỏng, i là cặp. \(I_{i, k-1}\) là tồn cuối tuần trước, \(Q_{i, k}\in\mathbb Z_{\ge0}\) là đơn đầu tuần k, \(A_{i, k}\) là receipts đến hạn. Với lead time L, đơn mới đến đầu k+L; receipts còn gồm pipeline khởi tạo. \(D_{i, k}\) là sales CSV được dùng làm demand simulator. Trình tự:

\[
B_{i, k}=I_{i, k-1}+A_{i, k},\quad
V_{i, k}=\min(B_{i, k}, D_{i, k}),\quad
U_{i, k}=D_{i, k}-V_{i, k},\quad
I_{i, k}=B_{i, k}-V_{i, k}. \tag{4.2}
\]

B là available stock, V lượng phục vụ, U lost units, I ending stock, đều đơn vị hàng. U không chuyển thành nợ tuần sau. Pipeline lưu absolute arrival week, nhận đúng một lần; không tính phí giữ transit. Lead time0 nhận đơn mới trước sales cùng tuần; canonical VN2 là L2, R1.

Mục tiêu score chính thức:

\[
J(\theta)=\sum_{k=3}^{8}\sum_i [h_c I_{i, k}(\theta)+pU_{i, k}(\theta)],\quad h_c=0{,}2,\ p=1. \tag{4.3}
\]

\(\theta\) là tham số policy từ tập candidate; h_c có đơn vị EUR/đơn vị cuối tuần, p là EUR/đơn vị mất bán. Đơn được đặt tuần 1–6, tuần 7–8 bằng 0; quantities/inventory không âm, nguyên, deliveries đầy đủ. \(Q_{i, k}\) chỉ phụ thuộc thông tin đến k−1 và trạng thái đã biết, không phải nghiệm perfect-foresight dùng demand tương lai. Week 1–2 setup báo riêng. Historical tuning thay miền k bằng đoạn lịch sử quy định và dùng common simulated initial state, không dùng official initial làm lịch sử doanh nghiệp.

## 4.7. Chính sách và tối ưu hữu hạn

Inventory position \(IP=I_{k-1}+\sum_{a\ge k}Pipeline_a\) trước đơn mới. Với vector forecasts \((f_1, f_2, f_3)\), order-up-to target ở coverage c≤3 là \(S=\sum_{j=1}^{3}\min(1,\max(c-j+1,0))f_j\). Fixed WOS dùng \(cf_1\). Safety thêm \(b\sum_j(q_{0.9, j}-q_{0.1, j})/2\); half-width này không phải độ lệch chuẩn Gaussian đã ước lượng.

Projected policy mô phỏng H1/H2 bằng max(stock−forecast,0), thêm receipts đúng tuần, rồi thêm pipeline cũ đến H3. Kết quả \(P\) là tồn trước đơn **mới** ở tuần nhận, đã gồm receipts cũ H3. Không để stock âm rồi dùng nó làm backlog. Target projected là \(cf_3+b(q_{0.9,3}-q_{0.1,3})/2\); quantile policy là \(q_{q,3}\). Đơn riêng:

\[
Q=\lceil\max(S-base,0)\rceil,\quad base=IP\text{ hoặc }P\text{ tùy policy}. \tag{4.4}
\]

Official benchmark giữ rounding/rule nguồn riêng. Tuning22 candidates theo minimum historical cost trong mỗi family, ties theo thứ tự, không tối ưu lại từng SKU trên evaluation. Selected coverage 3 cho order-up-to, safety factor 0, projected coverage 1,5/b0 và quantile0,9; safety 0 trùng order-up-to là kết quả thật. Quantile hybrid Official dùng masked point projection và raw quantile, không một model quantile mới stockout-aware.

Simulator riêng so từng SKU/tuần với official cùng đơn, tolerance cost1e−9, quantity exact. Chương 5 mô tả kiến trúc giúp lưu và sử dụng các đối tượng này; Chương 6 kiểm chứng hiệu quả và giới hạn suy luận.
