# Chương 6. Thực nghiệm và đánh giá

## 6.1. Thiết lập, nguồn kết quả và thước đo

Chương này chỉ dùng artifacts đã chạy. Historical validation, policy evaluation và Official Test là ba phạm vi khác nhau; không so trực tiếp tổng cost của40 tuần,20 tuần và 6 tuần để xếp hạng. Các số được dựng lại từ CSV/JSON/XML bởi `scripts/build_thesis_evidence.py`; `evidence_ledger.json`, `table_manifest.json` và `artifact_hashes.json` ghi nguồn/chọn dòng/format/hash. Phase 12 biên soạn và kiểm chứng tài liệu, **không chạy mô hình hay Official Test mới**.

Môi trường thực nghiệm được ghi trong manifest/locks: Windows, Python3.11.9, seed2026, LightGBM/CatBoost/Optuna với versions đã pin. Tham số mô hình từ inner rolling initial117 tuần, policy từ historical tuning; final weights fit157 tuần rồi giữ cố định trongtest. Final run `20261127T195727_7863611b` có manifest SHA-256 `4cc0ccb72f540795f6dd13794a21f0126c00a9ee7b53b264c7cc312fe2c03f9b`.

Với N cặp dự báo–actual hợp lệ và \(e_j=\widehat y_j-y_j\):

\[
MAE=N^{-1}\sum|e_j|,\quad RMSE=\sqrt{N^{-1}\sum e_j^2},\quad
WAPE=\frac{\sum|e_j|}{\sum|y_j|},\quad Bias=N^{-1}\sum e_j. \tag{6.1}
\]

MAE/RMSE/Bias có đơn vị hàng; WAPE là tỷ lệ, chỉ xác định khi mẫu số dương. Bias dương là overforecast. MASE dùng lỗi naive lag1 của train-prefix riêng chuỗi làm scale; chỉ lấy hàng có scale>0 và báo valid count. Không gọi MASE>1 là bằng chứng thua naive forecast thực tế trên validation, vì mẫu số là lỗi naive **train**. Các chỉ số accuracy có thể tham khảo [Hyndman và Athanasopoulos (2021)](BIBLIOGRAPHY.md#hyndman2021); quy ước denominator/Bias cụ thể do code/protocol đồ án xác định.

Fill rate = tổng lượng phục vụ/tổng demand simulator khi demand>0. Average inventory là mean ending units/SKU-tuần. `stockout_rate` frozen là tỷ lệ SKU-tuần MissedSales>0, không cờ In Stock=False và không đơn thuần endingzero. Forecast pooled chứa các target lặp theo origin/horizon; không dùng số dòng đó như các quan sát độc lập hoặc cộng actual_sum thành tổng nhu cầu duy nhất.

## 6.2. Forecasting results trên lịch sử

{{table.forecast}}

{{table.historical_horizon}}

CatBoost mask+scale có MAE {{catboost_mask_scale1.MAE}}, nhỏ hơn SBA {{sba.MAE}} trong scope này. Seasonal naive có thể tốt về RMSE nhưng không đồng thời tốt nhất MAE; metric nhạy khác nhau với spike và nhiều giá trị nhỏ. Baseline SBA/Croston vẫn cạnh tranh với pilot ML. Vì vậy RQ2 có câu trả lời **có điều kiện theo metric/model**, không phải “ML thắng mọi baseline”.

Các kết quả raw/mask/scaling cho thấy scaling hữu ích ở một số biến thể nhưng masking không nhất quán. Raw vẫn có historical stockout features; đối chứng raw–mask không phải ablation loại toàn bộ thông tin stockout. HPO hai trials/family, cùng selectedparams cho nhiều preprocessing variants, không chứng minh tuning đủ mạnh. Model cards và worst_cases.csv lưu các giới hạn và lỗi lớn, không loại các SKU đó khỏi bảng.

{{table.calibration}}

Coverage không mặc nhiên bằng q, đặc biệt dữ liệu rời rạc có nhiều ties0. Rearrangement xử lý thứ tự phân vị nhưng không làm calibration tự đúng. Không dùng coverage test để recalibrate q. Pinball/crossing trước và sau được giữ ở artifacts, không chỉ báo số sau xử lý.

**Hình 6.1. Mean absolute SHAP của CatBoost mask+scale, rolling OOF H1 — đơn vị model scaled**

![SHAP rolling](figures/6_6_shap.png)

Nguồn: `results/forecasting/figures/shap_catboost_mask_scale1.png`, `feature_importance.csv`. Chú thích: 256 sample rows H1, fit cutoff 11/03/2024, sample origin 18/03/2024. Nhận xét: đây là mức đóng góp toàn sample của rolling model, không phải final weights/local explanation và không phải causal effect. Không so trị tuyệt đối scaled/unscaled như cùng đơn vị.

## 6.3. Policy validation và simulated initial state

{{table.policies}}

Các policy dùng chung historical demand path, initial state và warm-up; evaluation không kế thừa lợi thế từ một policy tune tốt hơn. State xuất phát từ zero rồi warm-up bằng common MA13 theo protocol, không phải kho doanh nghiệp. Projected có cost nhỏ nhất trong sáu family-winners của đoạn evaluation, nhưng mức giảm không đi kèm fill rate tốt hơn benchmark. Safety k0 trùng order-up-to; không sửa k chỉ để tạo khác biệt hiển thị.

**Hình 6.2. Cost–service trade-off trên historical policy evaluation — EUR và fill rate%**

![Trade-off policy](figures/6_5_tradeoff.png)

Nguồn: `results/policy_validation/cost_service_evaluation.png`, `evaluation_comparison.csv`. Chú thích: các điểm là cấu hình đã khóa sau tuning; điểm safety/order-up-to có thể trùng. Nhận xét: cost thấp nhất không tối ưu đồng thời service; nếu thêm minimum fill constraint phải lập protocol chọn mới, không đổi mục tiêu sau xem kết quả.

## 6.4. Benchmark reproduction và Official Test

Original benchmark chạy nguyên theo README ở Phase 2 cho score {{EXP01.score}} EUR; Week 1–2 setup {{EXP01.setup}} EUR tách riêng. Canonical Official Test dùng initial state nguồn chung, lead time2, review1, orders1–6, score3–8. Trước reveal mỗi tuần, tất cả quyết định được ghi file/hash. QA Phase 11 replay cùng đơn lưu để kiểm parity, không tạo policy mới. Từng bộ có 47.920 cells đối chiếu, quantity exact, tolerance cost1e−9.

{{table.official}}

{{table.weekly}}

{{table.official_horizon}}

Croston+order-up-to đạt {{EXP03.score}} EUR, giảm {{delta.cost}} EUR, tương ứng {{EXP03.cost_reduction}}% so benchmark. Nhưng fill từ {{EXP01.fill_rate}}% giảm còn {{EXP03.fill_rate}}%, tức {{delta.fill}} điểm phần trăm. Holding giảm còn {{EXP03.holding_cost}} EUR trong khi shortage tăng thành {{EXP03.shortage_cost}} EUR. Đây là đánh đổi theo đúng đơn giá VN2, không tuyên bố lợi ích kinh doanh mọi mặt.

ML tốt nhất trong tập đã khóa là EXP06S với {{EXP06S.score}} EUR; vẫn không vượt Croston. Một số ML và quantile hybrid thua benchmark. Benchmark có MAE pooled thấp nhưng không cost thấp nhất, trả lời RQ4 rằng hai mục tiêu không tương đương. H1 forecast nhắm Week 1–6, H2 Week 2–7, H3 Week 3–8; pooledforecast support không hoàn toàn trùng score Week 3–8, nên không quy kết chênh lệch cost chỉ từ một MAE chung.

**Hình 6.3. Actual và forecast tổng theo tuần — đơn vị hàng/tuần**

![Actual vs Forecast](figures/6_1_actual.png)

Nguồn: `reports/final_experiments/20261127T195727_7863611b/actual_forecast.png`, saved forecasts/actuals. Chú thích: đường theo experiment trong legend, actual là quan sát đã reveal để hậu kiểm. Nhận xét: tổng có thể che triệt tiêu sai số giữa SKU; không dùng biểu đồ hậu kiểm để retune.

**Hình 6.4. Cơ cấu holding và shortage cost — EUR, Week 3–8**

![Cơ cấu cost](figures/6_2_cost.png)

Nguồn: `reports/final_experiments/20261127T195727_7863611b/cost_breakdown.png`, comparison.csv. Nhận xét: giảm giữ tồn có thể bị bù bởi tăng lost sales; phải đọc cả hai phần thay vì chỉ thứ hạng tổng.

**Hình 6.5. Diễn biến tồn kho mô phỏng — đơn vị theo tuần**

![Tồn kho](figures/6_3_inventory.png)

Nguồn: `reports/final_experiments/20261127T195727_7863611b/inventory_trajectory.png`, inventory_paths.parquet. Nhận xét: tuần cuối không có đơn mới, finite horizon và pipeline ảnh hưởng kết quả; không coi đây là tồn kho realtime doanh nghiệp.

## 6.5. Ablation, sensitivity và ổn định

{{table.ablation}}

Δ là variant−reference, fill difference được đổi sang điểm phần trăm. Safetyk0 là negative control hợp lệ. EXP08 là hybrid masked point/raw quantile, không một quantile model stockout-aware mới. EXP08 N khóa cờ tại Week 0; chênh lệch nhỏ trong scope này không chứng minh stockout flag luôn không quan trọng. RQ3 có câu trả lời: không có cải thiện nhất quán cho mọi cách xử lý; scaling và masking phải được đánh giá riêng theo cấu hình.

**Hình 6.6. What-if đơn giá chi phí của Croston — EUR, giữ nguyên quyết định**

![Sensitivity cost](figures/6_4_heatmap.png)

Nguồn: `results/sensitivity/20261127T195727_7863611b/heatmap_EXP03.png`, `cost_sensitivity.csv`. Chú thích: mỗi ô tái tính cost trên cùng path, không tối ưu lại. Nhận xét: đổi tỷ lệ phạt thiếu/giữ có thể đảo ưu thế; không trình bày là official score mới hay policy đã thích nghi với đơn giá mới.

{{table.lead}}

Leadtime sensitivity chạy riêng trên tám tuần historical cuối, MA26/protectionL+1,26 tuần warm-up thích hợp từng L. Đây là thay đổi cảL và rule protection tương ứng, không tác động nhân quả riêng L. Không dùng pipelineL2 choL1/L3 hoặc tạo H4 từ mô hình chỉ H1–H3.

{{table.stability}}

`mean/std/min/max` trong bảng là thống kê tỷ lệ giảm cost qua historical blocks của script ablation, không confidence interval và không phải kiểm định độc lập. Có các block kém hơn benchmark, nên không dùng mean làm bảo đảm tương lai. Nghiên cứu không có bootstrap confidence interval hoặc significance test đã chạy; không tự thêm p-value.

## 6.6. Error analysis, phần mềm và tái lập

Các lỗi lớn được lưu theo absoluteerror trong `results/forecasting/worst_cases.csv`; residual=prediction−actual. Nhu cầu spike, thay đổi mức và zero kéo dài là các tình huống khó, nhưng chưa có nhãn nguyên nhân khuyến mãi/cầu thật để khẳng định causal explanation. Aggregate theo store/product/pattern cần đọc cùng support và sample size; không bỏ chuỗi xấu nhằm cải thiện metric.

QA Phase 11 có {{qa.tests}} tests, {{qa.failures}} failures, {{qa.errors}} errors, {{qa.skipped}} skips; ba warnings dependency còn ghi rõ. Mypy28 source và realStreamlit {{qa.smoke}} interactions/6 downloads đạt. DB đối soát {{db.Forecasts}} forecast rows và {{db.ExperimentMetrics}} metrics với nguồn, không chỉ counts. Các trường hợp zero/missing/short/pipeline/lead time/crossing/WAPE0/empty UI/missingartifact được kiểm tra hoặc công khai unsupported. CatBoost globalpool toàn constant chưa có fallback; missing ADI v1 cóv2 riêng, không thay frozenmodel.

Cleanvenv Phase 11 thực chạy data→baseline→train→evaluate trong {{repro.seconds}} giây; {{repro.baselines.rows}} baseline và {{repro.forecasting.rows}} ML/quantilepredictions khớp, maxpredictiondiff bằng 0. Đây là supplied asset bundle trên Windows, không bareGitclone/offline/crossplatform. Browservisualchecks thuộc Phase 10; Phase 11 chỉ runtime/AppTest/API. Phase 12 không tự nhận đã chạy lại toàn bộ pytest hay retrain: dùng XML/report đã lưu và kiểm chứng tài liệu mới, chi tiết kết quả documentvalidation ở phụ lục.

## 6.7. Độ tin cậy và hạn chế suy luận

Run kỹ thuật `20261127T195213_368dcc4b` bị dừng sau reveal Week 1–3 vì nhánh quantile thiếu cờ chưa được che đúng; run hoàn chỉnh được tạo với source/manifest mới sau correction và regression. Model/hyperparameters giữ nguyên, lỗi và run cũ được lưu. Benchmark/parity các phase trước cũng đã tiếp xúc test. Vì vậy không gọi finalrun là kiểm thử chưa từng phơi lộ hoàn toàn, dù chưa thấy lựa chọn tham số bằng test trong artifacts kiểm tra.

Test ngắn, một seed nghiên cứu, tuning nhỏ, censoring và Master không effective dates giới hạn tổng quát hóa. Reproducibility và simulatorparity chứng minh nhất quán kỹ thuật trong phạm vi, không chứng minh nhu cầu thật, superiority thống kê hoặc readiness production. Mỗi kết luận RQ phải giữ các điều kiện này; Chương 7 tổng hợp câu trả lời và hướng khắc phục.
