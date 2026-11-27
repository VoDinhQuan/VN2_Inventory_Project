# Phase 8 — Kết quả thực nghiệm và đánh giá khoa học

Ngày hoàn tất: 27/11/2026 (Asia/Saigon). Run chính: `20261127T195727_7863611b`. Đây là kết quả chạy thật trên toàn bộ 599 cặp Store–Product, giữ cả các chuỗi khó dự báo. Không huấn luyện lại hay điều chỉnh tham số sau khi xem score. Dừng tại Phase 8.

## 1. Đóng băng và tính truy vết

Protocol trước chạy: [PHASE8_PROTOCOL.md](PHASE8_PROTOCOL.md); cấu hình: [final.yaml](../configs/experiments/final.yaml). Git snapshot `92b01fb2dc8498a37f4081a0a861b8d889f4abb6`, seed 2026; manifest SHA-256 `4cc0ccb72f540795f6dd13794a21f0126c00a9ee7b53b264c7cc312fe2c03f9b`. Manifest ghi môi trường, Git dirty state, checksum toàn bộ reference, source/config, 33 final model artifacts và bằng chứng lựa chọn tham số. Code/model/raw hash được kiểm tra lại sau chạy, không đổi. Các file đầu ra ngoài Git được nhận diện bằng manifest và nhật ký, không ngụ ý mọi file nhị phân đã được commit.

Model params được chọn bằng inner rolling trong 117 tuần đầu (Phase 6); policy coverage/safety/quantile bằng historical tuning (Phase 7). MA26 và Croston/SBA alpha 0,1 có bằng chứng validation Phase 5. Final ML weights fit toàn bộ 157 tuần lịch sử trước test, giữ cố định; chỉ cập nhật feature từ tuần đã reveal. Scale trailing mean là phép tính causal đã khóa. Không chọn lại cấu hình bằng Official Test.

Danh sách điều chỉnh trước quan sát kết quả: thêm SBA, scaling variants, CatBoost mask+scale, projected/WOS và đối chứng thiếu cờ để đối chiếu công bằng. EXP07 giữ safety factor 0 do validation chọn, nên trùng EXP06. EXP08 là **hybrid**: masked point forecast cho projection và raw LightGBM quantiles; không phải mô hình quantile stockout-aware đã huấn luyện mới. Không chạy EXP09 vì Monte Carlo chưa được triển khai/kiểm thử; không tạo kết quả thay thế.

**Công khai lần sửa kỹ thuật:** run `20261127T195213_368dcc4b` bị dừng sau khi reveal Week 1–3, có một phần đơn Week 4. Nhánh quantile EXP08N chưa che cờ mới dù point branch đã che. Chưa tạo/xem bảng score khi phát hiện. Sửa route/cache, thêm regression test, chạy preflight rồi tạo commit/manifest mới; không đổi model hoặc hyperparameters. Giữ nguyên run cũ. Đối chiếu 54 file đơn primary đã ghi (ngoại trừ EXP08N): tất cả giống run mới; checksum model và config giống nhau. Xem [technical_correction_audit.json](../results/official_test/20261127T195727_7863611b/technical_correction_audit.json). Do lần chạy dở này và audit/benchmark/parity các phase trước đã tiếp xúc dữ liệu test, **không gọi lần chạy cuối là một kiểm thử chưa từng phơi lộ hoàn toàn**. Không có lựa chọn mô hình dựa trên test.

## 2. Kiểm chứng trước và sau chạy

Preflight: **142 tests pass**, 3 deprecation warnings đã biết, không failure/skip. Bao gồm future perturbation, cutoff/target alignment, train–inference consistency, stock flags unavailable, schema/integrity và simulator. XML được hash trước freeze và kiểm tra lại. [VALIDATION.json](../reports/final_experiments/20261127T195727_7863611b/VALIDATION.json) ghi kiểm tra sau chạy.

Nhật ký 8 cặp decisions-committed → reveal được xác minh hash-chain, 96 file đơn (16 × 6) khớp hash; Week 7–8 đơn bằng 0. Tất cả 16 bộ đơn khớp official simulator theo SKU/tuần: **0 ô lệch**, max quantity difference 0; sai số tổng hợp tuần tối đa 2.27e-13 EUR < tolerance 1e-9. Đã kiểm tra hàng đến sau 2 tuần, cân bằng kho, demand chung, số nguyên không âm, đủ 599 cặp, không backorder.

Xuất 76.672 inventory rows; 172.512 point forecast rows; 4.792 actual rows; 32.346 quantile rows. Tất cả forecast hữu hạn, không âm; mỗi experiment 10.782 dự báo, mỗi horizon 3.594. Support chung bằng support đầy đủ; không loại SKU để cải thiện metric. Raw sales là doanh số quan sát, được VN2 dùng làm demand của simulator; không đồng nhất với nhu cầu tiềm ẩn thực tế.

## 3. Quy trình tuần và thước đo

Tuần 1–6: dùng sales/flags đã biết đến tuần trước → dự báo H1/H2/H3 → tính đơn từ on-hand/pipeline → ghi file/hash tất cả experiment → mới đọc sales/flags tuần hiện tại → nhận hàng đến hạn, bán, ghi lost sales và tồn cuối. Tuần 7–8 chỉ nhận/bán, không đặt. Lead time 2, review period 1. Dùng official initial state chung, không warm-up giả cho Official Test.

Primary score = Σ(0,2 × tồn cuối + 1 × lost sales), **Week 3–8**. Week 1–2 setup = **913,8 EUR** cho mọi experiment, báo riêng; benchmark cả 8 tuần = 5.247,8 EUR. Fill rate = tổng served / tổng demand trong Week 3–8, average inventory tính theo SKU-week. Demand score là 10.516 đơn vị; cả 8 tuần 13.970. Không cộng `actual_sum` của các horizon thành nhu cầu độc lập vì target lặp qua origin/horizon.

MAE = mean|y−ŷ|; RMSE = sqrt(mean(y−ŷ)²); WAPE = Σ|y−ŷ|/Σy; Bias = mean(ŷ−y). MASE dùng mean absolute first-difference của lịch sử trước test làm mẫu số, chỉ tính khi hợp lệ. Forecast metric lấy 6 origins × H1–H3: H1 target Week 1–6, H2 Week 2–7, H3 Week 3–8; do đó forecast pooled và score không cùng phạm vi tuần hoàn toàn. Quantile loss ρq(u)=max(qu,(q−1)u), coverage=P(y≤q̂). Các thước đo đã ghi trước test; không recalibrate sau quan sát.

## 4. Bảng so sánh toàn bộ experiment

Các cột cost/holding/shortage đều thuộc Week 3–8; giảm cost dương là tốt hơn EXP01. Fill thể hiện phần trăm nhu cầu được phục vụ.

| EXP | Forecast | Policy | Cost EUR | Holding EUR | Shortage EUR | Fill % | Giảm cost % | MAE đơn vị |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EXP01 | official | official | 4334.0000 | 3256.0000 | 1078.0000 | 89.7490 | 0.0000 | 1.6540 |
| EXP02 | ma_26 | order_up_to | 4085.4000 | 2448.4000 | 1637.0000 | 84.4332 | 5.7360 | 1.8202 |
| EXP03 | croston | order_up_to | 4012.4000 | 1939.4000 | 2073.0000 | 80.2872 | 7.4204 | 1.7324 |
| EXP03B | sba | order_up_to | 4045.2000 | 1737.2000 | 2308.0000 | 78.0525 | 6.6636 | 1.7155 |
| EXP04 | lightgbm_raw_scale0 | order_up_to | 4824.6000 | 2307.6000 | 2517.0000 | 76.0650 | -11.3198 | 1.9294 |
| EXP04S | lightgbm_raw_scale1 | order_up_to | 4110.2000 | 1747.2000 | 2363.0000 | 77.5295 | 5.1638 | 1.7203 |
| EXP05 | catboost_raw_scale0 | order_up_to | 4715.8000 | 2065.8000 | 2650.0000 | 74.8003 | -8.8094 | 1.8708 |
| EXP05MS | catboost_mask_scale1 | order_up_to | 4296.2000 | 1564.2000 | 2732.0000 | 74.0205 | 0.8722 | 1.7126 |
| EXP05S | catboost_raw_scale1 | order_up_to | 4290.0000 | 1519.0000 | 2771.0000 | 73.6497 | 1.0152 | 1.6968 |
| EXP06 | lightgbm_mask_scale0 | order_up_to | 4853.6000 | 2338.6000 | 2515.0000 | 76.0841 | -11.9889 | 1.9708 |
| EXP06S | lightgbm_mask_scale1 | order_up_to | 4065.0000 | 1780.0000 | 2285.0000 | 78.2712 | 6.2067 | 1.7418 |
| EXP07 | lightgbm_mask_scale0 | safety_stock | 4853.6000 | 2338.6000 | 2515.0000 | 76.0841 | -11.9889 | 1.9708 |
| EXP08 | lightgbm_mask_scale0 | quantile | 4750.6000 | 3050.6000 | 1700.0000 | 83.8342 | -9.6124 | 1.9708 |
| EXP08N | lightgbm_mask_scale0 | quantile | 4749.4000 | 3050.4000 | 1699.0000 | 83.8437 | -9.5847 | 1.9708 |
| EXP10 | lightgbm_raw_scale0 | projected | 4393.4000 | 2601.4000 | 1792.0000 | 82.9593 | -1.3706 | 1.9294 |
| EXP11 | lightgbm_raw_scale0 | fixed_wos | 4940.8000 | 3365.8000 | 1575.0000 | 85.0228 | -14.0009 | 1.9294 |

**Croston + Order-up-to có cost thấp nhất trong tập đã khóa:** 4.012,4 EUR, giảm 321,6 EUR (7,4204%) so benchmark 4.334,0 EUR. Holding giảm 1.316,6 EUR nhưng shortage tăng 995 EUR; fill giảm từ 89,7490% xuống 80,2872% (−9,4618 điểm phần trăm). Đây là đánh đổi chi phí–dịch vụ, không thắng trên mọi chỉ tiêu và không phải global optimum.

**Tốt nhất trong ML là LightGBM mask+scaling (EXP06S):** 4.065,0 EUR (−6,2067% so benchmark), fill 78,2712%; vẫn cao hơn Croston 52,6 EUR. Unscaled masked LightGBM và quantile hybrid **không vượt benchmark**. CatBoost raw+scale 4.290,0 EUR nhỉnh hơn CatBoost mask+scale 4.296,2 EUR về cost dù Phase 6 mask+scale có MAE tốt; service của cả hai thấp. Không có cơ sở nói masking luôn tốt hơn raw.

Official benchmark có pooled MAE thấp nhất trong tập này (1,6540), nhưng không có cost thấp nhất. Cost còn phụ thuộc hướng sai số, độ bao phủ, lead time, initial pipeline và tồn cuối, không chỉ độ lớn sai số điểm.

Bảng cost từng tuần (Week 1–2 là setup, chỉ Week 3–8 cộng vào score):

| EXP | Week 1 EUR | Week 2 EUR | Week 3 EUR | Week 4 EUR | Week 5 EUR | Week 6 EUR | Week 7 EUR | Week 8 EUR |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EXP01 | 380.6000 | 533.2000 | 784.8000 | 915.4000 | 733.2000 | 603.2000 | 604.0000 | 693.4000 |
| EXP02 | 380.6000 | 533.2000 | 623.2000 | 1013.4000 | 620.8000 | 613.6000 | 601.6000 | 612.8000 |
| EXP03 | 380.6000 | 533.2000 | 789.4000 | 1030.6000 | 566.0000 | 572.6000 | 513.0000 | 540.8000 |
| EXP03B | 380.6000 | 533.2000 | 853.6000 | 1035.0000 | 570.8000 | 581.8000 | 481.8000 | 522.2000 |
| EXP04 | 380.6000 | 533.2000 | 1121.6000 | 1080.2000 | 628.2000 | 824.6000 | 567.6000 | 602.4000 |
| EXP04S | 380.6000 | 533.2000 | 882.6000 | 1029.8000 | 587.6000 | 597.4000 | 483.0000 | 529.8000 |
| EXP05 | 380.6000 | 533.2000 | 1169.2000 | 1023.0000 | 615.0000 | 789.4000 | 529.4000 | 589.8000 |
| EXP05MS | 380.6000 | 533.2000 | 1131.6000 | 1018.0000 | 596.8000 | 598.4000 | 438.4000 | 513.0000 |
| EXP05S | 380.6000 | 533.2000 | 1115.6000 | 1035.8000 | 575.2000 | 618.6000 | 437.2000 | 507.6000 |
| EXP06 | 380.6000 | 533.2000 | 1170.0000 | 1058.0000 | 633.8000 | 826.8000 | 558.0000 | 607.0000 |
| EXP06S | 380.6000 | 533.2000 | 878.0000 | 1025.2000 | 576.0000 | 595.4000 | 467.2000 | 523.2000 |
| EXP07 | 380.6000 | 533.2000 | 1170.0000 | 1058.0000 | 633.8000 | 826.8000 | 558.0000 | 607.0000 |
| EXP08 | 380.6000 | 533.2000 | 866.2000 | 1033.2000 | 757.8000 | 748.6000 | 634.8000 | 710.0000 |
| EXP08N | 380.6000 | 533.2000 | 866.2000 | 1033.2000 | 756.8000 | 748.4000 | 634.8000 | 710.0000 |
| EXP10 | 380.6000 | 533.2000 | 770.2000 | 1021.8000 | 636.0000 | 676.0000 | 618.6000 | 670.8000 |
| EXP11 | 380.6000 | 533.2000 | 903.2000 | 1053.6000 | 708.8000 | 789.8000 | 734.4000 | 751.0000 |

![So sánh chi phí](../reports/final_experiments/20261127T195727_7863611b/cost_comparison.png)

Nhận xét: Croston và các bản scaling tiết kiệm holding, trong khi phần lớn bản ML không scaling có shortage cao hơn. Không chọn lại tham số bằng thứ hạng này.

![Giảm cost](../reports/final_experiments/20261127T195727_7863611b/cost_reduction.png)

Nhận xét: cột âm cho thấy cấu hình không vượt benchmark; giữ nguyên các kết quả bất lợi trong báo cáo.

![Holding và shortage](../reports/final_experiments/20261127T195727_7863611b/cost_breakdown.png)

Nhận xét: chi phí thấp có thể đi cùng lost sales cao; cần báo cả hai thành phần để tránh diễn giải tiết kiệm như tăng chất lượng phục vụ.

![Fill rate](../reports/final_experiments/20261127T195727_7863611b/fill_rate.png)

Nhận xét: benchmark phục vụ tốt hơn các chính sách tiết kiệm cost trong bảng; mục tiêu cost hiện tại không có ràng buộc service level tối thiểu.

## 5. Forecast theo horizon và diễn biến tồn kho

| model | horizon | n | MAE | RMSE | WAPE | Bias | MASE |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EXP01 | 1 | 3594 | 1.6509 | 3.9198 | 0.5421 | -0.0051 | 0.8982 |
| EXP01 | 2 | 3594 | 1.6789 | 3.9794 | 0.5582 | 0.1352 | 0.9074 |
| EXP01 | 3 | 3594 | 1.6323 | 3.9500 | 0.5578 | 0.0438 | 0.8823 |
| EXP03 | 1 | 3594 | 1.7019 | 3.7866 | 0.5589 | 0.0544 | 0.9243 |
| EXP03 | 2 | 3594 | 1.7452 | 4.0500 | 0.5802 | 0.0920 | 0.9297 |
| EXP03 | 3 | 3594 | 1.7500 | 4.1318 | 0.5981 | 0.1738 | 0.9199 |
| EXP05MS | 1 | 3594 | 1.7479 | 4.0725 | 0.5740 | -0.3765 | 0.9226 |
| EXP05MS | 2 | 3594 | 1.7327 | 4.1743 | 0.5761 | -0.3066 | 0.9136 |
| EXP05MS | 3 | 3594 | 1.6571 | 3.8324 | 0.5663 | -0.1472 | 0.8884 |
| EXP06S | 1 | 3594 | 1.7624 | 4.1092 | 0.5787 | -0.2108 | 0.9373 |
| EXP06S | 2 | 3594 | 1.7527 | 4.0197 | 0.5827 | -0.1346 | 0.9283 |
| EXP06S | 3 | 3594 | 1.7104 | 3.9913 | 0.5846 | 0.1718 | 0.8972 |

WAPE trong bảng là tỷ lệ (nhân 100 để ra %); Bias âm là dự báo thấp. Bảng đầy đủ mọi experiment/horizon ở `forecast_metrics_horizon.csv`, MASE hợp lệ/support counts được lưu riêng. Forecast số thực, order được làm tròn nguyên không âm theo policy đã khóa.

![Actual và Forecast](../reports/final_experiments/20261127T195727_7863611b/actual_forecast.png)

Nhận xét: tổng hợp theo tuần có thể che sai số ngược chiều giữa SKU; xem đồng thời metric trên từng observation và bảng SKU. Không dùng biểu đồ để retune.

![Diễn biến tồn kho](../reports/final_experiments/20261127T195727_7863611b/inventory_trajectory.png)

Nhận xét: tồn thấp giúp giảm holding nhưng tăng khả năng mất bán hàng; tail Week 7–8 không có đơn mới làm kết quả phụ thuộc finite horizon. Hàng đang vận chuyển cuối kỳ không có salvage/terminal charge bổ sung ngoài rule chính thức.

Quantile coverage q0,9 H1/H2/H3 lần lượt 84,8080%/86,8392%/88,2860%, thấp hơn mức 90%; pinball tương ứng 0,5729/0,5326/0,5015. q0,1 coverage khoảng 42–43% chịu ảnh hưởng demand rời rạc/zero và ties; coverage không bằng inventory fill rate. Crossing vectors trước rearrangement của nhánh cập nhật past flags được ghi trong nhật ký: 7; xử lý sắp thứ tự tăng dần đã khóa, không điều chỉnh bằng test. Bảng `quantile_metrics.csv` là nhánh quantile có cập nhật past flags; không bịa bảng calibration/crossing riêng cho EXP08N.

## 6. Ablation và phân tích thất bại

| reference | variant | contrast | cost_difference | fill_rate_difference | MAE_difference |
| --- | --- | --- | --- | --- | --- |
| EXP04 | EXP06 | masking, LightGBM/no-scale | 29.0000 | 0.0002 | 0.0414 |
| EXP04 | EXP04S | scaling, LightGBM/raw | -714.4000 | 0.0146 | -0.2090 |
| EXP06 | EXP06S | scaling, LightGBM/mask | -788.6000 | 0.0219 | -0.2289 |
| EXP05 | EXP05S | scaling, CatBoost/raw | -425.8000 | -0.0115 | -0.1741 |
| EXP05S | EXP05MS | masking, CatBoost/scale | 6.2000 | 0.0037 | 0.0158 |
| EXP06 | EXP07 | safety k0 negative control | 0.0000 | 0.0000 | 0.0000 |
| EXP06 | EXP08 | quantile hybrid policy | -103.0000 | 0.0775 | 0.0000 |
| EXP08 | EXP08N | no updated stock flags | -1.2000 | 0.0001 | 0.0000 |
| EXP04 | EXP05 | model family/raw/no-scale | -108.8000 | -0.0126 | -0.0585 |

Chênh lệch là variant − reference. Scaling raw LightGBM giảm 714,4 EUR, scaling mask giảm 788,6 EUR trong test này. Masking không scaling tăng 29 EUR; CatBoost masking khi đã scale tăng 6,2 EUR. EXP07 không thay đổi do k=0. Quantile hybrid so EXP06 giảm 103 EUR và tăng fill 7,7501 điểm phần trăm, nhưng vẫn thua benchmark 416,6 EUR. EXP08N chênh −1,2 EUR so EXP08; đây là quan sát cụ thể, không kết luận cờ stockout không quan trọng. So model family chỉ sạch khi preprocessing/scaling/policy giữ chung; so benchmark với ML gồm cả khác biệt forecast và rule.

Các khả năng có căn cứ: pilot ML chỉ 2 trials/family và tối đa 80 cây; nhu cầu gián đoạn/zero làm sai số lớn ở đỉnh, masking làm giảm số nhãn học được; scaling giảm khác biệt độ lớn giữa chuỗi. Đây là giải thích phù hợp với bằng chứng, không chứng minh nguyên nhân duy nhất. Imputation/masking không khôi phục chắc chắn nhu cầu thật bị mất. Không đổi tham số để ép ML thắng.

Phân phối hiệu quả đủ 599 cặp (so cost benchmark, tolerance 1e-9):

| experiment | n | improved | tied | worse |
| --- | --- | --- | --- | --- |
| EXP01 | 599 | 0 | 599 | 0 |
| EXP02 | 599 | 281 | 73 | 245 |
| EXP03 | 599 | 290 | 76 | 233 |
| EXP03B | 599 | 295 | 68 | 236 |
| EXP04 | 599 | 239 | 26 | 334 |
| EXP04S | 599 | 294 | 54 | 251 |
| EXP05 | 599 | 246 | 34 | 319 |
| EXP05MS | 599 | 268 | 60 | 271 |
| EXP05S | 599 | 260 | 65 | 274 |
| EXP06 | 599 | 238 | 26 | 335 |
| EXP06S | 599 | 300 | 45 | 254 |
| EXP07 | 599 | 238 | 26 | 335 |
| EXP08 | 599 | 219 | 21 | 359 |
| EXP08N | 599 | 219 | 21 | 359 |
| EXP10 | 599 | 261 | 21 | 317 |
| EXP11 | 599 | 195 | 22 | 382 |

Ví dụ các SKU làm tăng cost nhiều nhất của những nhóm trọng tâm (không loại khỏi metric):

| experiment | Store | Product | total_cost | benchmark_cost | cost_difference | lost_sales |
| --- | --- | --- | --- | --- | --- | --- |
| EXP06 | 61 | 124 | 228.0000 | 71.2000 | 156.8000 | 213 |
| EXP06 | 63 | 124 | 205.4000 | 69.6000 | 135.8000 | 187 |
| EXP08 | 61 | 124 | 195.0000 | 71.2000 | 123.8000 | 184 |
| EXP08 | 63 | 124 | 183.6000 | 69.6000 | 114.0000 | 166 |
| EXP03 | 61 | 124 | 151.6000 | 71.2000 | 80.4000 | 127 |
| EXP06S | 61 | 124 | 148.2000 | 71.2000 | 77.0000 | 114 |
| EXP06S | 63 | 124 | 142.6000 | 69.6000 | 73.0000 | 111 |
| EXP03 | 63 | 124 | 136.4000 | 69.6000 | 66.8000 | 116 |
| EXP06 | 61 | 48 | 80.6000 | 30.4000 | 50.2000 | 67 |
| EXP06 | 61 | 47 | 71.2000 | 24.6000 | 46.6000 | 61 |
| EXP06S | 60 | 125 | 115.2000 | 79.0000 | 36.2000 | 99 |
| EXP03 | 61 | 48 | 64.6000 | 30.4000 | 34.2000 | 50 |
| EXP08 | 61 | 48 | 63.8000 | 30.4000 | 33.4000 | 49 |
| EXP03 | 61 | 47 | 57.0000 | 24.6000 | 32.4000 | 42 |
| EXP06S | 61 | 48 | 62.6000 | 30.4000 | 32.2000 | 55 |
| EXP06 | 60 | 125 | 111.0000 | 79.0000 | 32.0000 | 86 |
| EXP06S | 61 | 47 | 56.4000 | 24.6000 | 31.8000 | 44 |
| EXP08 | 61 | 47 | 54.2000 | 24.6000 | 29.6000 | 35 |
| EXP03 | 2 | 124 | 29.0000 | 12.8000 | 16.2000 | 29 |
| EXP08 | 2 | 124 | 25.0000 | 12.8000 | 12.2000 | 25 |

Median chênh cost của Croston bằng 0 dù tổng tốt hơn: lợi ích không đồng đều, có SKU xấu đi rõ rệt. CSV đầy đủ `sku_metrics.csv`, `sku_effect_distribution.csv`, `sku_effect_counts.csv`, `failure_cases.csv` giữ cả lợi và hại. Các trường hợp đỉnh demand và policy thiếu buffer cần được nghiên cứu ở dữ liệu phát triển tương lai, không sửa trên test này.

Ví dụ Store 61–Product 124 có 576 đơn vị demand trong Week 3–8: Croston mất 127 đơn vị, cost 151,6 EUR so benchmark 71,2 EUR; EXP06 mất 213 đơn vị và cost 228,0 EUR. Những chuỗi sản lượng lớn có thể làm mất nhiều doanh số dù tiết kiệm holding ở các chuỗi khác. Croston tốt hơn benchmark ở 290 SKU, hòa 76, xấu hơn 233; EXP06S tốt hơn ở 300 nhưng xấu hơn ở 254. Tổng cost tốt hơn không bảo đảm mọi SKU có lợi.

![Phân phối theo SKU](../reports/final_experiments/20261127T195727_7863611b/sku_cost_distribution.png)

Nhận xét: bên trái 0 là các SKU tiết kiệm chi phí; đuôi bên phải vẫn có thiệt hại lớn. Không coi các SKU dùng chung store/product và thời gian là mẫu độc lập cho kiểm định.

Tương quan mô tả qua 16 experiment: {"n_experiments": 16, "pearson_MAE_cost": 0.8289590172170782, "spearman_MAE_cost": 0.710813872210204, "interpretation": "Descriptive only; repeated forecasts/shared data; no independence assumption, p-value or causal claim."}. Có nhiều forecast giống nhau, cost khác policy và các experiment dùng chung demand, nên không coi đây là 16 mẫu độc lập hoặc bằng chứng nhân quả. Không báo p-value/CI giả định các dòng độc lập.

![Sai số và cost](../reports/final_experiments/20261127T195727_7863611b/error_cost.png)

Nhận xét: tương quan dương trong tập này không bảo đảm giảm MAE luôn giảm cost; benchmark và Croston là ví dụ thứ hạng không đồng nhất.

## 7. Độ ổn định lịch sử

Năm block không chồng lấn, mỗi block 8 tuần trên 40 tuần historical validation; 6 quyết định/score 6 tuần cuối, common MA13 warm-up và cùng demand/state trong từng block. Dùng OOF đúng thời điểm, không lấy final model fit 157 tuần để dự báo quá khứ. Không chạy EXP08N vì không có OOF đúng kịch bản thiếu cờ. Không tune lại.

| experiment | mean | std | min | max |
| --- | --- | --- | --- | --- |
| EXP01 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| EXP02 | 0.0307 | 0.1824 | -0.2763 | 0.1853 |
| EXP03 | 0.0334 | 0.1641 | -0.2400 | 0.1612 |
| EXP03B | 0.0336 | 0.1770 | -0.2713 | 0.1536 |
| EXP04 | 0.0025 | 0.1346 | -0.2354 | 0.0843 |
| EXP04S | 0.0941 | 0.0988 | -0.0631 | 0.1965 |
| EXP05 | -0.0236 | 0.1055 | -0.1823 | 0.0647 |
| EXP05MS | 0.0937 | 0.1006 | -0.0705 | 0.1817 |
| EXP05S | 0.0842 | 0.0974 | -0.0706 | 0.1794 |
| EXP06 | -0.0133 | 0.1289 | -0.2341 | 0.0740 |
| EXP06S | 0.0756 | 0.1116 | -0.1046 | 0.1740 |
| EXP07 | -0.0133 | 0.1289 | -0.2341 | 0.0740 |
| EXP08 | -0.0774 | 0.0950 | -0.1590 | 0.0332 |
| EXP10 | 0.0078 | 0.0968 | -0.1319 | 0.1023 |
| EXP11 | -0.1275 | 0.1397 | -0.2745 | 0.0647 |

Mean cost reduction của Croston 3,3383% (std 16,4110 điểm %); LightGBM raw+scale 9,4061% (std 9,8828 điểm %), mask+scale 7,5648% (std 11,1628 điểm %). Các policy có block kém benchmark; không khẳng định ổn định thắng mọi giai đoạn. Các block có thể trùng dữ liệu từng dùng chọn params/policy, nên chỉ là stability diagnostic, không phải tập kiểm thử độc lập thứ hai. Không bootstrap vì chỉ có 8 tuần test và phụ thuộc thời gian/cấp chuỗi; không suy luận từ resampling từng dòng độc lập.

## 8. Sensitivity riêng, không tối ưu lại

Cost grid: holding 0,1/0,2/0,4 × shortage 0,5/1/2, 16 experiments; dùng đơn/path đã khóa và chỉ tái tính cost. Ví dụ holding=0,1, shortage=2: benchmark 3.784,0 EUR, Croston 5.115,7 EUR; ưu thế cost đảo chiều khi phạt mất bán hàng cao. Các heatmap là what-if, không phải official score mới hoặc policy được tối ưu theo cost mới.

![Sensitivity Croston](../results/sensitivity/20261127T195727_7863611b/heatmap_EXP03.png)

Nhận xét: tăng penalty shortage làm chính sách tồn thấp mất lợi thế; kết luận phụ thuộc đơn vị và tỷ lệ chi phí.

Lead time 1/2/3: thí nghiệm **riêng trên historical MA26**, protection L+1, 26 tuần MA13 warm-up từ zero, state/pipeline khởi tạo phù hợp từng L; đánh giá 8 tuần lịch sử cuối. Không tái dùng initial pipeline L2 cho L khác, không giả model H4 từ H1–H3.

| lead_time | protection_period | holding_cost | shortage_cost | total_cost | terminal_pipeline | scope |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | 2 | 3017.8000 | 1149.0000 | 4166.8000 | 1357 | historical_MA26_what_if_26week_warmup_not_official |
| 2 | 3 | 4420.4000 | 1037.0000 | 5457.4000 | 2557 | historical_MA26_what_if_26week_warmup_not_official |
| 3 | 4 | 5941.4000 | 867.0000 | 6808.4000 | 3728 | historical_MA26_what_if_26week_warmup_not_official |

Tăng L đi cùng tăng protection buffer theo rule này, nên đây là sensitivity của cả hệ thống rule tương thích, không cô lập tác động nhân quả của riêng lead time. Terminal pipeline báo riêng; không tính salvage, không gọi các cost này là Official Test hoặc kết quả ML.

## 9. Runtime và tệp bàn giao

Wallclock stage giây: `{"official_replay": 244.3784042999996, "summary": 2.4453639000003022, "ablation_and_stability": 10.30007680000017, "sensitivity": 3.9471823000003496}`. Tổng khoảng 261,07 giây cho run hoàn chỉnh, không gồm preflight, lần chạy dở hoặc huấn luyện Phase 6. `decision_runtime.csv` ghi thời gian theo quyết định; feature/forecast cache chia sẻ làm timing phụ thuộc thứ tự experiment, không dùng để tuyên bố latency độc lập của từng model.

![Runtime](../reports/final_experiments/20261127T195727_7863611b/runtime.png)

Nhận xét: sequential replay chiếm phần lớn runtime; thời gian ở đây đo thực thi trên máy hiện tại, không ngoại suy thành production SLA.

- [Manifest](../results/official_test/20261127T195727_7863611b/manifest.json), SHA và event journal trong cùng thư mục; preflight XML/text lưu kèm.
- [Comparison CSV](../results/official_test/20261127T195727_7863611b/comparison.csv), `cost_by_policy.csv`, `weekly_costs.csv`, horizon/overall/common-support CSVs; forecasts/actuals/quantiles/inventory paths dạng Parquet; 96 submissions đúng schema.
- [Ablation và stability](../results/ablation/20261127T195727_7863611b/official_ablation.csv); cost/lead sensitivity và 16 heatmaps ở `results/sensitivity/20261127T195727_7863611b/`.
- 9 biểu đồ tại `reports/final_experiments/20261127T195727_7863611b/`; bảng/failure cases và kiểm tra sau chạy giữ nguyên dữ liệu thực.
- Chạy lại mới sẽ tạo manifest/run mới bằng `scripts/run_experiments.py`; Official Test đã được quan sát, mọi lần tiếp theo phải công khai là replay, không làm mất lịch sử.

## 10. Giới hạn khoa học và điểm dừng

8 tuần test ngắn, chỉ 6 tuần score, một seed, finite candidate grid, ML budget nhỏ, quan sát sales có censoring, không biết true lost demand ngoài giả định simulator. Chưa có Monte Carlo, không xác lập global optimum, không có chứng minh significance hoặc thắng mọi SKU. Có prior test exposure/technical rerun đã công khai. Chi phí tốt nhất đi kèm service thấp hơn benchmark; không đề xuất triển khai thực tế chỉ từ score. Đã hoàn tất Phase 8 và dừng, không tạo dashboard hay chuyển Phase 9.
