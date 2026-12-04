# Tổng hợp kết quả thực nghiệm — phiên bản báo cáo 05/12/2026

Nguồn: run đóng băng `20261127T195727_7863611b`; các bảng gốc trong `results/official_test/`. SHA nguồn và bảng xuất ở `source_ledger.json`. Chi phí/fill được đối chiếu từ SimulationResults, sai số từ Forecasts JOIN WeeklySales bằng đúng cặp và target. Không tạo thí nghiệm mới.

**Bảng R.1. Năm cấu hình đại diện.** Chi phí EUR, MAE đơn vị/tuần/cặp; fill_rate và cost_reduction là tỷ lệ 0–1. Chi phí tuần 3–8; MAE pooled sáu origin × H1–H3.

| experiment | forecast_model | policy | score | holding_cost | shortage_cost | fill_rate | cost_reduction | MAE |
|---|---|---|---|---|---|---|---|---|
| EXP01 | official | official | 4334.0000 | 3256.0000 | 1078.0000 | 0.8975 | 0.0000 | 1.6540 |
| EXP02 | ma_26 | order_up_to | 4085.4000 | 2448.4000 | 1637.0000 | 0.8443 | 0.0574 | 1.8202 |
| EXP03 | croston | order_up_to | 4012.4000 | 1939.4000 | 2073.0000 | 0.8029 | 0.0742 | 1.7324 |
| EXP06S | lightgbm_mask_scale1 | order_up_to | 4065.0000 | 1780.0000 | 2285.0000 | 0.7827 | 0.0621 | 1.7418 |
| EXP05S | catboost_raw_scale1 | order_up_to | 4290.0000 | 1519.0000 | 2771.0000 | 0.7365 | 0.0102 | 1.6968 |

Croston có chi phí thấp nhất trong năm đại diện; cả bốn cấu hình ngoài Benchmark đều giảm fill rate so với Benchmark. Nhóm đại diện do phạm vi trình bày, không phải chọn hoặc tuning lại bằng Official Test. Các cấu hình ML không vượt trội đồng thời về sai số, chi phí và mức phục vụ.

**Bảng R.2. Toàn bộ 16 cấu hình, giữ cả kết quả bất lợi.** Cùng đơn vị/phạm vi Bảng R.1.

| experiment | forecast_model | policy | score | holding_cost | shortage_cost | fill_rate | cost_reduction | MAE |
|---|---|---|---|---|---|---|---|---|
| EXP01 | official | official | 4334.0000 | 3256.0000 | 1078.0000 | 0.8975 | 0.0000 | 1.6540 |
| EXP02 | ma_26 | order_up_to | 4085.4000 | 2448.4000 | 1637.0000 | 0.8443 | 0.0574 | 1.8202 |
| EXP03 | croston | order_up_to | 4012.4000 | 1939.4000 | 2073.0000 | 0.8029 | 0.0742 | 1.7324 |
| EXP03B | sba | order_up_to | 4045.2000 | 1737.2000 | 2308.0000 | 0.7805 | 0.0666 | 1.7155 |
| EXP04 | lightgbm_raw_scale0 | order_up_to | 4824.6000 | 2307.6000 | 2517.0000 | 0.7607 | -0.1132 | 1.9294 |
| EXP04S | lightgbm_raw_scale1 | order_up_to | 4110.2000 | 1747.2000 | 2363.0000 | 0.7753 | 0.0516 | 1.7203 |
| EXP05 | catboost_raw_scale0 | order_up_to | 4715.8000 | 2065.8000 | 2650.0000 | 0.7480 | -0.0881 | 1.8708 |
| EXP05MS | catboost_mask_scale1 | order_up_to | 4296.2000 | 1564.2000 | 2732.0000 | 0.7402 | 0.0087 | 1.7126 |
| EXP05S | catboost_raw_scale1 | order_up_to | 4290.0000 | 1519.0000 | 2771.0000 | 0.7365 | 0.0102 | 1.6968 |
| EXP06 | lightgbm_mask_scale0 | order_up_to | 4853.6000 | 2338.6000 | 2515.0000 | 0.7608 | -0.1199 | 1.9708 |
| EXP06S | lightgbm_mask_scale1 | order_up_to | 4065.0000 | 1780.0000 | 2285.0000 | 0.7827 | 0.0621 | 1.7418 |
| EXP07 | lightgbm_mask_scale0 | safety_stock | 4853.6000 | 2338.6000 | 2515.0000 | 0.7608 | -0.1199 | 1.9708 |
| EXP08 | lightgbm_mask_scale0 | quantile | 4750.6000 | 3050.6000 | 1700.0000 | 0.8383 | -0.0961 | 1.9708 |
| EXP08N | lightgbm_mask_scale0 | quantile | 4749.4000 | 3050.4000 | 1699.0000 | 0.8384 | -0.0958 | 1.9708 |
| EXP10 | lightgbm_raw_scale0 | projected | 4393.4000 | 2601.4000 | 1792.0000 | 0.8296 | -0.0137 | 1.9294 |
| EXP11 | lightgbm_raw_scale0 | fixed_wos | 4940.8000 | 3365.8000 | 1575.0000 | 0.8502 | -0.1400 | 1.9294 |

Có 8 cấu hình có chi phí lớn hơn Benchmark trong run này: EXP04, EXP05, EXP06, EXP07, EXP08, EXP08N, EXP10, EXP11. Không loại chúng khỏi báo cáo. EXP06/EXP07 trùng score; không suy rằng Safety Stock chắc chắn cải thiện chính sách. Kiểm toán khoa học và các findings cũ vẫn giữ trạng thái đã công bố.

**Bảng R.3. Sai số khi chỉ giữ target thuộc tuần chấm điểm 3–8.**

| experiment | n | MAE | RMSE | WAPE | Bias |
|---|---|---|---|---|---|
| EXP01 | 8985 | 1.6850 | 4.0849 | 0.5604 | 0.0372 |
| EXP02 | 8985 | 1.8818 | 4.7942 | 0.6258 | 0.4315 |
| EXP03 | 8985 | 1.7876 | 4.1951 | 0.5945 | 0.0987 |
| EXP05S | 8985 | 1.7281 | 4.0596 | 0.5747 | -0.2680 |
| EXP06S | 8985 | 1.7916 | 4.2141 | 0.5958 | -0.0282 |

MAE pooled của R.1 có 10.782 bản ghi/cấu hình (6×3×599); R.3 có 8.985 (15×599). Đây là nhiều dự báo cho cùng target từ các origin/horizon khác nhau, không phải các quan sát độc lập. Dashboard so sánh dùng phạm vi target tuần chấm điểm, vì vậy không đối chiếu số của hai scope như thể phải bằng nhau. Đơn vị Bias là đơn vị/cặp/tuần, dương là dự báo cao hơn thực tế; WAPE là tỷ lệ tổng sai số tuyệt đối/tổng lượng bán.

`tables/forecast_metrics_horizon.csv` giữ n, MAE, RMSE, WAPE, Bias, MASE theo H1–H3 đúng nguồn. `tables/weekly_costs.csv` giữ tuần 1–8, ghi riêng setup tuần 1–2; không cộng setup vào score tuần 3–8. Benchmark score 4.334 EUR và setup 913,8 EUR là số đã tái lập, không phải kết quả mới của release.

Giới hạn: doanh số quan sát là demand đầu vào mô phỏng VN2, không xác định cầu tiềm ẩn. Test đã có tiếp xúc qua tái lập benchmark/parity và có lịch sử correction; không gọi là holdout hoàn toàn chưa thấy. Không có Monte Carlo được triển khai; không khẳng định tối ưu toàn cục, tác động nhân quả hoặc khả năng tổng quát ngoài VN2.
