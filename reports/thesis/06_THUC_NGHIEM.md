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

**Bảng 6.1. Sai số historical rolling validation, gộp H1–H3**

| Mô hình | MAE (đơn vị) | RMSE (đơn vị) | WAPE (%) | Bias (đơn vị) | MASE |
| --- | --- | --- | --- | --- | --- |
| catboost_mask_scale0 | 2,1309 | 7,5411 | 64,3676 | -0,0291 | 1,1718 |
| catboost_mask_scale1 | 2,0189 | 7,0499 | 60,9854 | 0,0256 | 1,0519 |
| catboost_raw_scale0 | 2,1410 | 7,5678 | 64,6737 | -0,0336 | 1,1603 |
| catboost_raw_scale1 | 2,0270 | 7,1000 | 61,2293 | 0,0588 | 1,0487 |
| croston | 2,0694 | 7,3984 | 62,5101 | 0,0022 | 1,0596 |
| ets_ann | 2,0593 | 7,3904 | 62,2061 | 0,0355 | 1,0564 |
| lightgbm_mask_scale0 | 2,1208 | 7,6645 | 64,0634 | -0,0134 | 1,1273 |
| lightgbm_mask_scale1 | 2,0692 | 7,2778 | 62,5030 | 0,0969 | 1,0639 |
| lightgbm_raw_scale0 | 2,0969 | 7,6590 | 63,3408 | -0,0709 | 1,0965 |
| lightgbm_raw_scale1 | 2,0590 | 7,1366 | 62,1947 | 0,1539 | 1,0639 |
| ma_13 | 2,1394 | 7,6627 | 64,6248 | 0,1064 | 1,0866 |
| ma_26 | 2,0741 | 7,5532 | 62,6514 | -0,0268 | 1,0579 |
| ma_4 | 2,1978 | 7,9856 | 66,3888 | 0,0414 | 1,1227 |
| naive | 2,4398 | 8,7262 | 73,6982 | 0,0237 | 1,2663 |
| sba | 2,0355 | 7,4063 | 61,4850 | -0,1634 | 1,0487 |
| seasonal_naive | 2,3993 | 6,7989 | 72,4742 | -0,1089 | 1,2697 |

Nguồn: `results/forecasting/metrics_overall.csv`; bản trích xuất giữ nguyên scope của artifact. Đơn vị và phần trăm được ghi trong tiêu đề cột.


**Bảng 6.2. Sai số theo chân trời trên lịch sử**

| Mô hình | H | MAE | RMSE | WAPE (%) | Bias |
| --- | --- | --- | --- | --- | --- |
| catboost_mask_scale1 | 1 | 1,9563 | 7,3525 | 58,8954 | -0,3311 |
| catboost_mask_scale1 | 2 | 2,0054 | 7,3299 | 60,6070 | -0,0869 |
| catboost_mask_scale1 | 3 | 2,0951 | 6,4277 | 63,4675 | 0,4947 |
| lightgbm_mask_scale1 | 1 | 2,0046 | 7,5466 | 60,3510 | -0,2434 |
| lightgbm_mask_scale1 | 2 | 2,0616 | 7,4709 | 62,3053 | -0,0039 |
| lightgbm_mask_scale1 | 3 | 2,1413 | 6,7922 | 64,8665 | 0,5380 |
| sba | 1 | 2,0092 | 7,1870 | 60,4885 | -0,1745 |
| sba | 2 | 2,0422 | 7,4317 | 61,7193 | -0,1617 |
| sba | 3 | 2,0550 | 7,5944 | 62,2530 | -0,1541 |

Nguồn: `results/forecasting/metrics_horizon.csv`; bản trích xuất giữ nguyên scope của artifact. Đơn vị và phần trăm được ghi trong tiêu đề cột.


CatBoost mask+scale có MAE 2,0189, nhỏ hơn SBA 2,0355 trong scope này. Seasonal naive có thể tốt về RMSE nhưng không đồng thời tốt nhất MAE; metric nhạy khác nhau với spike và nhiều giá trị nhỏ. Baseline SBA/Croston vẫn cạnh tranh với pilot ML. Vì vậy RQ2 có câu trả lời **có điều kiện theo metric/model**, không phải “ML thắng mọi baseline”.

Các kết quả raw/mask/scaling cho thấy scaling hữu ích ở một số biến thể nhưng masking không nhất quán. Raw vẫn có historical stockout features; đối chứng raw–mask không phải ablation loại toàn bộ thông tin stockout. HPO hai trials/family, cùng selectedparams cho nhiều preprocessing variants, không chứng minh tuning đủ mạnh. Model cards và worst_cases.csv lưu các giới hạn và lỗi lớn, không loại các SKU đó khỏi bảng.

**Bảng 6.3. Historical quantile sau rearrangement**

| H | q | Số dự báo | Pinball (đơn vị) | Coverage (%) |
| --- | --- | --- | --- | --- |
| 1 | 0,1000 | 22.762 | 0,3269 | 36,7894 |
| 2 | 0,1000 | 22.762 | 0,3197 | 37,8130 |
| 3 | 0,1000 | 22.762 | 0,3230 | 37,8921 |
| 1 | 0,5000 | 22.762 | 0,9833 | 49,2356 |
| 2 | 0,5000 | 22.762 | 0,9962 | 51,7046 |
| 3 | 0,5000 | 22.762 | 1,0040 | 55,4477 |
| 1 | 0,9000 | 22.762 | 0,7648 | 87,2243 |
| 2 | 0,9000 | 22.762 | 0,7263 | 88,4984 |
| 3 | 0,9000 | 22.762 | 0,6903 | 91,1036 |

Nguồn: `results/forecasting/quantile_calibration.csv`; bản trích xuất giữ nguyên scope của artifact. Đơn vị và phần trăm được ghi trong tiêu đề cột.


Coverage không mặc nhiên bằng q, đặc biệt dữ liệu rời rạc có nhiều ties0. Rearrangement xử lý thứ tự phân vị nhưng không làm calibration tự đúng. Không dùng coverage test để recalibrate q. Pinball/crossing trước và sau được giữ ở artifacts, không chỉ báo số sau xử lý.

**Hình 6.1. Mean absolute SHAP của CatBoost mask+scale, rolling OOF H1 — đơn vị model scaled**

![SHAP rolling](figures/6_6_shap.png)

Nguồn: `results/forecasting/figures/shap_catboost_mask_scale1.png`, `feature_importance.csv`. Chú thích: 256 sample rows H1, fit cutoff 11/03/2024, sample origin 18/03/2024. Nhận xét: đây là mức đóng góp toàn sample của rolling model, không phải final weights/local explanation và không phải causal effect. Không so trị tuyệt đối scaled/unscaled như cùng đơn vị.

## 6.3. Policy validation và simulated initial state

**Bảng 6.4. Policy trên 20 tuần historical evaluation**

| Policy | Cost (EUR) | Holding (EUR) | Shortage (EUR) | Fill (%) | Lost units | Tồn/SKU-tuần |
| --- | --- | --- | --- | --- | --- | --- |
| fixed_wos | 21.201,6000 | 12.711,6000 | 8.490,0000 | 78,6372 | 8.490 | 5,3053 |
| official | 18.623,0000 | 12.628,0000 | 5.995,0000 | 84,9152 | 5.995 | 5,2705 |
| order_up_to | 18.571,2000 | 8.188,2000 | 10.383,0000 | 73,8740 | 10.383 | 3,4174 |
| projected | 18.501,2000 | 10.087,2000 | 8.414,0000 | 78,8284 | 8.414 | 4,2100 |
| quantile | 20.025,0000 | 12.608,0000 | 7.417,0000 | 81,3371 | 7.417 | 5,2621 |
| safety_stock | 18.571,2000 | 8.188,2000 | 10.383,0000 | 73,8740 | 10.383 | 3,4174 |

Nguồn: `results/policy_validation/evaluation_comparison.csv`; bản trích xuất giữ nguyên scope của artifact. Đơn vị và phần trăm được ghi trong tiêu đề cột.


Các policy dùng chung historical demand path, initial state và warm-up; evaluation không kế thừa lợi thế từ một policy tune tốt hơn. State xuất phát từ zero rồi warm-up bằng common MA13 theo protocol, không phải kho doanh nghiệp. Projected có cost nhỏ nhất trong sáu family-winners của đoạn evaluation, nhưng mức giảm không đi kèm fill rate tốt hơn benchmark. Safety k0 trùng order-up-to; không sửa k chỉ để tạo khác biệt hiển thị.

**Hình 6.2. Cost–service trade-off trên historical policy evaluation — EUR và fill rate%**

![Trade-off policy](figures/6_5_tradeoff.png)

Nguồn: `results/policy_validation/cost_service_evaluation.png`, `evaluation_comparison.csv`. Chú thích: các điểm là cấu hình đã khóa sau tuning; điểm safety/order-up-to có thể trùng. Nhận xét: cost thấp nhất không tối ưu đồng thời service; nếu thêm minimum fill constraint phải lập protocol chọn mới, không đổi mục tiêu sau xem kết quả.

## 6.4. Benchmark reproduction và Official Test

Original benchmark chạy nguyên theo README ở Phase 2 cho score 4.334,0 EUR; Week 1–2 setup 913,8 EUR tách riêng. Canonical Official Test dùng initial state nguồn chung, lead time2, review1, orders1–6, score3–8. Trước reveal mỗi tuần, tất cả quyết định được ghi file/hash. QA Phase 11 replay cùng đơn lưu để kiểm parity, không tạo policy mới. Từng bộ có 47.920 cells đối chiếu, quantity exact, tolerance cost1e−9.

**Bảng 6.5. Kết quả Official Test, chi phí Week3–8**

| EXP | Forecast | Policy | Cost (EUR) | Holding (EUR) | Shortage (EUR) | Fill (%) | Giảm cost (%) | MAE (đơn vị) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EXP01 | official | official | 4.334,0000 | 3.256,0000 | 1.078,0000 | 89,7490 | 0,0000 | 1,6540 |
| EXP02 | ma_26 | order_up_to | 4.085,4000 | 2.448,4000 | 1.637,0000 | 84,4332 | 5,7360 | 1,8202 |
| EXP03 | croston | order_up_to | 4.012,4000 | 1.939,4000 | 2.073,0000 | 80,2872 | 7,4204 | 1,7324 |
| EXP03B | sba | order_up_to | 4.045,2000 | 1.737,2000 | 2.308,0000 | 78,0525 | 6,6636 | 1,7155 |
| EXP04 | lightgbm_raw_scale0 | order_up_to | 4.824,6000 | 2.307,6000 | 2.517,0000 | 76,0650 | -11,3198 | 1,9294 |
| EXP04S | lightgbm_raw_scale1 | order_up_to | 4.110,2000 | 1.747,2000 | 2.363,0000 | 77,5295 | 5,1638 | 1,7203 |
| EXP05 | catboost_raw_scale0 | order_up_to | 4.715,8000 | 2.065,8000 | 2.650,0000 | 74,8003 | -8,8094 | 1,8708 |
| EXP05MS | catboost_mask_scale1 | order_up_to | 4.296,2000 | 1.564,2000 | 2.732,0000 | 74,0205 | 0,8722 | 1,7126 |
| EXP05S | catboost_raw_scale1 | order_up_to | 4.290,0000 | 1.519,0000 | 2.771,0000 | 73,6497 | 1,0152 | 1,6968 |
| EXP06 | lightgbm_mask_scale0 | order_up_to | 4.853,6000 | 2.338,6000 | 2.515,0000 | 76,0841 | -11,9889 | 1,9708 |
| EXP06S | lightgbm_mask_scale1 | order_up_to | 4.065,0000 | 1.780,0000 | 2.285,0000 | 78,2712 | 6,2067 | 1,7418 |
| EXP07 | lightgbm_mask_scale0 | safety_stock | 4.853,6000 | 2.338,6000 | 2.515,0000 | 76,0841 | -11,9889 | 1,9708 |
| EXP08 | lightgbm_mask_scale0 | quantile | 4.750,6000 | 3.050,6000 | 1.700,0000 | 83,8342 | -9,6124 | 1,9708 |
| EXP08N | lightgbm_mask_scale0 | quantile | 4.749,4000 | 3.050,4000 | 1.699,0000 | 83,8437 | -9,5847 | 1,9708 |
| EXP10 | lightgbm_raw_scale0 | projected | 4.393,4000 | 2.601,4000 | 1.792,0000 | 82,9593 | -1,3706 | 1,9294 |
| EXP11 | lightgbm_raw_scale0 | fixed_wos | 4.940,8000 | 3.365,8000 | 1.575,0000 | 85,0228 | -14,0009 | 1,9294 |

Nguồn: `results/official_test/20261127T195727_7863611b/comparison.csv`; bản trích xuất giữ nguyên scope của artifact. Đơn vị và phần trăm được ghi trong tiêu đề cột.


**Bảng 6.6. Chi phí từng tuần; Week1–2 chỉ là setup**

| EXP | W1 (EUR) | W2 (EUR) | W3 (EUR) | W4 (EUR) | W5 (EUR) | W6 (EUR) | W7 (EUR) | W8 (EUR) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EXP01 | 380,6 | 533,2 | 784,8 | 915,4 | 733,2 | 603,2 | 604,0 | 693,4 |
| EXP02 | 380,6 | 533,2 | 623,2 | 1.013,4 | 620,8 | 613,6 | 601,6 | 612,8 |
| EXP03 | 380,6 | 533,2 | 789,4 | 1.030,6 | 566,0 | 572,6 | 513,0 | 540,8 |
| EXP03B | 380,6 | 533,2 | 853,6 | 1.035,0 | 570,8 | 581,8 | 481,8 | 522,2 |
| EXP04 | 380,6 | 533,2 | 1.121,6 | 1.080,2 | 628,2 | 824,6 | 567,6 | 602,4 |
| EXP04S | 380,6 | 533,2 | 882,6 | 1.029,8 | 587,6 | 597,4 | 483,0 | 529,8 |
| EXP05 | 380,6 | 533,2 | 1.169,2 | 1.023,0 | 615,0 | 789,4 | 529,4 | 589,8 |
| EXP05MS | 380,6 | 533,2 | 1.131,6 | 1.018,0 | 596,8 | 598,4 | 438,4 | 513,0 |
| EXP05S | 380,6 | 533,2 | 1.115,6 | 1.035,8 | 575,2 | 618,6 | 437,2 | 507,6 |
| EXP06 | 380,6 | 533,2 | 1.170,0 | 1.058,0 | 633,8 | 826,8 | 558,0 | 607,0 |
| EXP06S | 380,6 | 533,2 | 878,0 | 1.025,2 | 576,0 | 595,4 | 467,2 | 523,2 |
| EXP07 | 380,6 | 533,2 | 1.170,0 | 1.058,0 | 633,8 | 826,8 | 558,0 | 607,0 |
| EXP08 | 380,6 | 533,2 | 866,2 | 1.033,2 | 757,8 | 748,6 | 634,8 | 710,0 |
| EXP08N | 380,6 | 533,2 | 866,2 | 1.033,2 | 756,8 | 748,4 | 634,8 | 710,0 |
| EXP10 | 380,6 | 533,2 | 770,2 | 1.021,8 | 636,0 | 676,0 | 618,6 | 670,8 |
| EXP11 | 380,6 | 533,2 | 903,2 | 1.053,6 | 708,8 | 789,8 | 734,4 | 751,0 |

Nguồn: `results/official_test/20261127T195727_7863611b/weekly_costs.csv`; bản trích xuất giữ nguyên scope của artifact. Đơn vị và phần trăm được ghi trong tiêu đề cột.


**Bảng 6.7. Forecast metric Official Test theo H, không cùng support tuần với score**

| EXP | H | Số dự báo | MAE | RMSE | WAPE (%) | Bias |
| --- | --- | --- | --- | --- | --- | --- |
| EXP01 | 1 | 3.594 | 1,6509 | 3,9198 | 54,2109 | -0,0051 |
| EXP01 | 2 | 3.594 | 1,6789 | 3,9794 | 55,8180 | 0,1352 |
| EXP01 | 3 | 3.594 | 1,6323 | 3,9500 | 55,7847 | 0,0438 |
| EXP03 | 1 | 3.594 | 1,7019 | 3,7866 | 55,8859 | 0,0544 |
| EXP03 | 2 | 3.594 | 1,7452 | 4,0500 | 58,0238 | 0,0920 |
| EXP03 | 3 | 3.594 | 1,7500 | 4,1318 | 59,8088 | 0,1738 |
| EXP06S | 1 | 3.594 | 1,7624 | 4,1092 | 57,8723 | -0,2108 |
| EXP06S | 2 | 3.594 | 1,7527 | 4,0197 | 58,2719 | -0,1346 |
| EXP06S | 3 | 3.594 | 1,7104 | 3,9913 | 58,4551 | 0,1718 |

Nguồn: `results/official_test/20261127T195727_7863611b/forecast_metrics_horizon.csv`; bản trích xuất giữ nguyên scope của artifact. Đơn vị và phần trăm được ghi trong tiêu đề cột.


Croston+order-up-to đạt 4.012,4 EUR, giảm 321,6 EUR, tương ứng 7,4204% so benchmark. Nhưng fill từ 89,7490% giảm còn 80,2872%, tức 9,4618 điểm phần trăm. Holding giảm còn 1.939,4 EUR trong khi shortage tăng thành 2.073,0 EUR. Đây là đánh đổi theo đúng đơn giá VN2, không tuyên bố lợi ích kinh doanh mọi mặt.

ML tốt nhất trong tập đã khóa là EXP06S với 4.065,0 EUR; vẫn không vượt Croston. Một số ML và quantile hybrid thua benchmark. Benchmark có MAE pooled thấp nhưng không cost thấp nhất, trả lời RQ4 rằng hai mục tiêu không tương đương. H1 forecast nhắm Week 1–6, H2 Week 2–7, H3 Week 3–8; pooledforecast support không hoàn toàn trùng score Week 3–8, nên không quy kết chênh lệch cost chỉ từ một MAE chung.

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

**Bảng 6.8. Ablation: variant trừ reference**

| Reference | Variant | So sánh | Δcost (EUR) | Δfill (điểm %) | ΔMAE |
| --- | --- | --- | --- | --- | --- |
| EXP04 | EXP06 | masking, LightGBM/no-scale | 29,0000 | 0,0190 | 0,0414 |
| EXP04 | EXP04S | scaling, LightGBM/raw | -714,4000 | 1,4644 | -0,2090 |
| EXP06 | EXP06S | scaling, LightGBM/mask | -788,6000 | 2,1871 | -0,2289 |
| EXP05 | EXP05S | scaling, CatBoost/raw | -425,8000 | -1,1506 | -0,1741 |
| EXP05S | EXP05MS | masking, CatBoost/scale | 6,2000 | 0,3709 | 0,0158 |
| EXP06 | EXP07 | safety k0 negative control | 0,0000 | 0,0000 | 0,0000 |
| EXP06 | EXP08 | quantile hybrid policy | -103,0000 | 7,7501 | 0,0000 |
| EXP08 | EXP08N | no updated stock flags | -1,2000 | 0,0095 | 0,0000 |
| EXP04 | EXP05 | model family/raw/no-scale | -108,8000 | -1,2647 | -0,0585 |

Nguồn: `results/ablation/20261127T195727_7863611b/official_ablation.csv`; bản trích xuất giữ nguyên scope của artifact. Đơn vị và phần trăm được ghi trong tiêu đề cột.


Δ là variant−reference, fill difference được đổi sang điểm phần trăm. Safetyk0 là negative control hợp lệ. EXP08 là hybrid masked point/raw quantile, không một quantile model stockout-aware mới. EXP08 N khóa cờ tại Week 0; chênh lệch nhỏ trong scope này không chứng minh stockout flag luôn không quan trọng. RQ3 có câu trả lời: không có cải thiện nhất quán cho mọi cách xử lý; scaling và masking phải được đánh giá riêng theo cấu hình.

**Hình 6.6. What-if đơn giá chi phí của Croston — EUR, giữ nguyên quyết định**

![Sensitivity cost](figures/6_4_heatmap.png)

Nguồn: `results/sensitivity/20261127T195727_7863611b/heatmap_EXP03.png`, `cost_sensitivity.csv`. Chú thích: mỗi ô tái tính cost trên cùng path, không tối ưu lại. Nhận xét: đổi tỷ lệ phạt thiếu/giữ có thể đảo ưu thế; không trình bày là official score mới hay policy đã thích nghi với đơn giá mới.

**Bảng 6.9. What-if lead time trên lịch sử, không phải Official Test**

| L (tuần) | L+R (tuần) | Cost (EUR) | Pipeline cuối (đơn vị) |
| --- | --- | --- | --- |
| 1 | 2 | 4.166,8 | 1.357 |
| 2 | 3 | 5.457,4 | 2.557 |
| 3 | 4 | 6.808,4 | 3.728 |

Nguồn: `results/sensitivity/20261127T195727_7863611b/lead_time_sensitivity.csv`; bản trích xuất giữ nguyên scope của artifact. Đơn vị và phần trăm được ghi trong tiêu đề cột.


Leadtime sensitivity chạy riêng trên tám tuần historical cuối, MA26/protectionL+1,26 tuần warm-up thích hợp từng L. Đây là thay đổi cảL và rule protection tương ứng, không tác động nhân quả riêng L. Không dùng pipelineL2 choL1/L3 hoặc tạo H4 từ mô hình chỉ H1–H3.

**Bảng 6.10. Độ ổn định mức giảm chi phí qua các block historical**

| experiment | mean | std | min | max |
| --- | --- | --- | --- | --- |
| EXP01 | 0,0000 | 0,0000 | 0,0000 | 0,0000 |
| EXP02 | 0,0307 | 0,1824 | -0,2763 | 0,1853 |
| EXP03 | 0,0334 | 0,1641 | -0,2400 | 0,1612 |
| EXP03B | 0,0336 | 0,1770 | -0,2713 | 0,1536 |
| EXP04 | 0,0025 | 0,1346 | -0,2354 | 0,0843 |
| EXP04S | 0,0941 | 0,0988 | -0,0631 | 0,1965 |
| EXP05 | -0,0236 | 0,1055 | -0,1823 | 0,0647 |
| EXP05MS | 0,0937 | 0,1006 | -0,0705 | 0,1817 |
| EXP05S | 0,0842 | 0,0974 | -0,0706 | 0,1794 |
| EXP06 | -0,0133 | 0,1289 | -0,2341 | 0,0740 |
| EXP06S | 0,0756 | 0,1116 | -0,1046 | 0,1740 |
| EXP07 | -0,0133 | 0,1289 | -0,2341 | 0,0740 |
| EXP08 | -0,0774 | 0,0950 | -0,1590 | 0,0332 |
| EXP10 | 0,0078 | 0,0968 | -0,1319 | 0,1023 |
| EXP11 | -0,1275 | 0,1397 | -0,2745 | 0,0647 |

Nguồn: `results/ablation/20261127T195727_7863611b/stability_summary.csv`; bản trích xuất giữ nguyên scope của artifact. Đơn vị và phần trăm được ghi trong tiêu đề cột.


`mean/std/min/max` trong bảng là thống kê tỷ lệ giảm cost qua historical blocks của script ablation, không confidence interval và không phải kiểm định độc lập. Có các block kém hơn benchmark, nên không dùng mean làm bảo đảm tương lai. Nghiên cứu không có bootstrap confidence interval hoặc significance test đã chạy; không tự thêm p-value.

## 6.6. Error analysis, phần mềm và tái lập

Các lỗi lớn được lưu theo absoluteerror trong `results/forecasting/worst_cases.csv`; residual=prediction−actual. Nhu cầu spike, thay đổi mức và zero kéo dài là các tình huống khó, nhưng chưa có nhãn nguyên nhân khuyến mãi/cầu thật để khẳng định causal explanation. Aggregate theo store/product/pattern cần đọc cùng support và sample size; không bỏ chuỗi xấu nhằm cải thiện metric.

QA Phase 11 có 218 tests, 0 failures, 0 errors, 0 skips; ba warnings dependency còn ghi rõ. Mypy28 source và realStreamlit 28 interactions/6 downloads đạt. DB đối soát 1.502.292 forecast rows và 818 metrics với nguồn, không chỉ counts. Các trường hợp zero/missing/short/pipeline/lead time/crossing/WAPE0/empty UI/missingartifact được kiểm tra hoặc công khai unsupported. CatBoost globalpool toàn constant chưa có fallback; missing ADI v1 cóv2 riêng, không thay frozenmodel.

Cleanvenv Phase 11 thực chạy data→baseline→train→evaluate trong 583,01 giây; 546.288 baseline và 751.146 ML/quantilepredictions khớp, maxpredictiondiff bằng 0. Đây là supplied asset bundle trên Windows, không bareGitclone/offline/crossplatform. Browservisualchecks thuộc Phase 10; Phase 11 chỉ runtime/AppTest/API. Phase 12 không tự nhận đã chạy lại toàn bộ pytest hay retrain: dùng XML/report đã lưu và kiểm chứng tài liệu mới, chi tiết kết quả documentvalidation ở phụ lục.

## 6.7. Độ tin cậy và hạn chế suy luận

Run kỹ thuật `20261127T195213_368dcc4b` bị dừng sau reveal Week 1–3 vì nhánh quantile thiếu cờ chưa được che đúng; run hoàn chỉnh được tạo với source/manifest mới sau correction và regression. Model/hyperparameters giữ nguyên, lỗi và run cũ được lưu. Benchmark/parity các phase trước cũng đã tiếp xúc test. Vì vậy không gọi finalrun là kiểm thử chưa từng phơi lộ hoàn toàn, dù chưa thấy lựa chọn tham số bằng test trong artifacts kiểm tra.

Test ngắn, một seed nghiên cứu, tuning nhỏ, censoring và Master không effective dates giới hạn tổng quát hóa. Reproducibility và simulatorparity chứng minh nhất quán kỹ thuật trong phạm vi, không chứng minh nhu cầu thật, superiority thống kê hoặc readiness production. Mỗi kết luận RQ phải giữ các điều kiện này; Chương 7 tổng hợp câu trả lời và hướng khắc phục.
