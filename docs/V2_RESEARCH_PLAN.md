# Kế hoạch nghiên cứu V2

Phiên bản thiết kế 01/12/2026, đầu ra Phase 13. **Chưa triển khai hoặc có kết quả V2.** Thực hiện từng Phase 14–20 sau Acceptance Gate; kế hoạch không là sự cho phép tự chạy toàn bộ.

Tên đề tài đã được người dùng cung cấp: **ỨNG DỤNG HỌC MÁY TRONG DỰ BÁO NHU CẦU VÀ TỐI ƯU HÓA CHÍNH SÁCH HÀNG TỒN KHO NGÀNH BÁN LẺ: NGHIÊN CỨU THỰC NGHIỆM TRÊN BỘ DỮ LIỆU VN2**. Trường/MSSV/GVHD/template chưa cung cấp; không tự điền. Quy định trường nếu có sẽ thay các lựa chọn trình bày tạm thời.

## 1. Mục tiêu và phạm vi bằng chứng

V2 nâng chất lượng hợp đồng cấu hình/dữ liệu, mở rộng đối chứng xử lý stockout và đánh giá quyết định có ràng buộc mức phục vụ. Không đặt mục tiêu phải thắng Croston hoặc đạt một tỷ lệ giảm chi phí. Cost thấp đi kèm service thấp phải được trình bày đúng, không coi là lợi ích mọi mặt.

V1 có dữ liệu157 tuần/599cặp,16Official experiments và kết quả đã quan sát. V2 dùng **historical retrospective walk-forward**; không có external test chưa thấy được xác nhận. Nested validation chống việc thuật toán dùng tương lai tại origin, nhưng không xóa việc người nghiên cứu đã xem lịch sử trong V1. Hai loại giới hạn này phải được ghi riêng.

V1 được giữ ở commit `4083d592`, tag `v1-freeze-20261201`, ZIP/checksums trong `reports/phase13/`. Official observations, flags tương lai và official initial state không được dùng để chọn V2. Các kết quả V1 chỉ là đối chiếu lịch sử, không tiêu chí tuning V2.

## 2. Câu hỏi nghiên cứu V2

| Mã V2 | Câu hỏi | Đối chứng và kết quả cần thu | Trạng thái |
|---|---|---|---|
| V2-RQ1 | Raw/mask/weight/historical imputation ảnh hưởng accuracy thế nào? | Cùng features/family/params/cadence/support; đánh giá raw observed targets | Chưa chạy |
| V2-RQ2 | Global ML cải thiện so baselines theo metric/horizon/nhóm không? | Baseline và ML cùng origin/target/SKU; seed/fold logs | Chưa chạy |
| V2-RQ3 | Forecast tốt hơn có đi cùng cost và service tốt hơn? | Giữ policy cố định khi thay forecast; tương quan chỉ mô tả, không causal | Chưa chạy |
| V2-RQ4 | Thay policy có cải thiện chi phí trong điều kiện chung không? | Forecast/uncertainty/demand/initial state chung; finite candidates | Chưa chạy |
| V2-RQ5 | Thêm FillRate constraint làm thay đổi cost/service/feasibility ra sao? | Cost-only vs targets80/85/90/95%, actual outer violation và empirical Pareto | Chưa chạy |

Nguồn thiết kế: master prompt người dùng và audit `PHASE13_AUDIT.md`; đây là câu hỏi/giả thuyết nghiên cứu, không kết luận. Prefix V2 tránh thay nghĩa RQ1–5 trong bản thảo V1.

## 3. Các hướng triển khai có ưu tiên

**Dữ liệu/feature:** tái sử dụng loader và audit, bổ sung central causal feature core V2, sửa missing ADI, lag/rolling/calendar/intermittency/availability/hierarchy theo prefix. Không tạo giá/promotion/holiday/listing giả. ABC theo sản lượng nếu không có giá; không dùng nhãn descriptive toàn kỳ làm modeling features.

**Preprocessing:** giữ raw sales, donor/weight/proxy provenance và unknown flags. Raw/mask/weight/historical được đánh giá trên observed sales chung; không dùng proxy làm ground truth. Synthetic censoring chỉ là experiment phụ được khai báo riêng, không thay VN2 missing hoặc trở thành official demand.

**Forecast:** giữ baselines; tập trung LightGBM/CatBoost/quantile. TSB chỉ thêm sau kiểm chứng nguồn và pilot. Không thêm XGBoost/ensemble/deep learning để tăng số model; mọi mở rộng cần giá trị và ngân sách được xác định trước outer evaluation.

**Policy:** reuse validated engine/V1 adapter làm oracle; V2 thêm feasibility và Pareto hữu hạn, không sửa official constants. ABC–XYZ differentiated policy cần candidate/evidence, không gán mức buffer theo nhãn tùy ý. Monte Carlo giữ optional sau core; cần valid joint scenarios/residual dependence, seed/convergence/runtime.

**Hệ thống:** giữ12 pages hiện có, không thiết kế lại toàn bộ. Thêm version/run/model/policy context V2 qua service/database V2; chưa có results thì empty state, không hardcoded KPI. Có thể dùng database V2 riêng để giữ V1 bytes.

## 4. Thiết kế kiểm soát và diễn giải

Tách hai trục: forecast comparison với policy cố định, và policy comparison với forecast cố định. V2 primary policy reference dự kiến LightGBM raw/full/scaled, không chọn bằng outer cost. Stockout comparison dùng params chung theo family để cô lập xử lý, đồng thời công khai rằng chưa tối ưu riêng mỗi variant. Không lấy best outer model rồi coi cùng outer là validation cho policy.

Mỗi outer cutoff có giai đoạn chọn model parameters trước policy-inner window, rồi policy tuning trên forecasts causal. Điều này ngăn fit final model tới outer cutoff rồi backcast vào các tuần inner trước đó. Chi tiết lịch nằm trong `V2_EXPERIMENT_PROTOCOL.md`.

Primary inference là descriptive paired results; không mặc định row/SKU/horizon độc lập. Với chỉ năm origin blocks và các target chồng lấn, CI/DM không tự đáng tin chỉ vì số rows lớn. Statistical extension nếu thực hiện phải nêu đơn vị resampling, độ dài block và giới hạn; không bịa p-value.

## 5. Nguồn lực và quy tắc giảm phạm vi

Máy audit: i7-8550U,4 cores/8 threads, RAM khoảng15,85 GiB, free tại capture khoảng7 GiB, disk free khoảng51,6 GiB. Đây là snapshot tài nguyên, không throughput của V2. Không chạy HPO pilot trong Phase 13.

Đề xuất Phase 15: pilot5 trials/family, một seed, workers 1/threads 2, trees≤200, timeout600 giây/family. Sau profile chỉ dùng training/inner data, khóa ngân sách main: ưu tiên10 trials/family, có thể tăng30 nếu dự báo tài nguyên cho phép;3model seeds dự kiến2026/2027/2028. Không nhân toàn bộ family×features×method×seed×search grid. Sampler seed và estimator seed được lưu riêng; seeds phụ dùng params đã chọn, không lặp toàn HPO nếu không có protocol riêng.

Main đề xuất trees trong[100,300,600], early-stop20, tối đa1200 giây/HPOstudy, process RAM budget4 GiB và tổng compute budget dự kiến4giờ. Các giá trị này **là hạn mức đề xuất, chưa đo hoặc phê duyệt chạy**. Nếu pilot dự báo vượt ngân sách, giảm trials/seed/candidate theo amendment trước khi nhìn outer metrics; không bỏ SKU, không nới service target hoặc đổi metric để tạo thắng lợi. Ghi actual trials/failed/pruned/timeouts, không báo như đã đủ ngân sách nếu chưa chạy.

## 6. Đầu ra và điều kiện kết luận

Mỗi kết luận V2 cần run/config/seed/cutoffs/hash, forecast keys/rawactual/prediction, policy trace, cost/service và limitations. Registry phải ghi effective config và fallback reason. Bảng báo cáo sinh từ artifacts thật trong `results/v2/`, không trộn với V1 paths.

V2 có thể không thắng baseline hoặc không có feasible candidate ở target95%; đó vẫn là kết quả hợp lệ khi protocol đúng. Chỉ gọi “best trong tập đã thử”, “empirical Pareto” và “historical retrospective”. Xem acceptance/roadmap để quyết định từng phase; không tự chuyển trạng thái nghiên cứu thành PASS khi mới có kế hoạch.
