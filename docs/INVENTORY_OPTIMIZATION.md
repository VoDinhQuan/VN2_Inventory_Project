# Inventory Policy Optimization — Phase 7

Đã triển khai và chạy sáu family policy trên lịch sử VN2. Không chạy các policy vừa tối ưu trên Official Test. Protocol và grid được ghi trước chạy tại PHASE7_PROTOCOL.md, configs/policies/search.yaml; hash và selections được lưu trong results/policy_validation/.

## Dữ liệu và thiết kế đánh giá

Forecast point cố định là LightGBM raw/no-scale từ OOF Phase 6, đủ 599 SKU và H1–H3. Quantiles lấy LightGBM q0,1/0,5/0,9 đã xử lý crossing. Không refit forecast hoặc chọn forecast family bằng chi phí ở Phase 7. Official Benchmark dùng seasonal MA13 riêng theo source gốc, nên so với benchmark là so **forecast + policy**, không quy toàn bộ chênh lệch cho policy. Quantile và point cùng raw/no-scale nhưng khác loss.

40 tuần lịch sử được chia: chọn tham số 10/07/2023–20/11/2023 (20 tuần), đánh giá 27/11/2023–08/04/2024 (20 tuần). Mỗi đoạn đặt 18 lần, hai tuần cuối không đặt để nhận hết đơn trong horizon. Không lấp OOF thiếu bằng realized future demand. Mỗi candidate giữ đủ 599 cặp thực tế.

Common initial state được mô phỏng từ zero trước 09/01/2023 bằng MA13/order-up-to 3 tuần. Snapshot sau 03/07/2023 cho tuning, sau 20/11/2023 cho evaluation. Đây là 26/46 tuần warm-up chung; evaluation reset về snapshot chung, không kế thừa state của policy thắng tuning. Các snapshots CSV và kiểm tra hai tuần đầu không bị đơn mới tác động được lưu. Không có tồn kho doanh nghiệp lịch sử thực để xác nhận trạng thái này.

Các tuần evaluation đã được xem trong EDA/Phase 6, nên đây là policy holdout có điều kiện, **không phải final test chưa từng quan sát**. Không chọn lại tham số theo evaluation; selected_before_evaluation.json được hash trước và kiểm tra bất biến sau chạy.

## Công thức và trình tự quyết định

Trước tuần k, on-hand là tồn cuối k−1; pipeline giữ các tuần nhận tuyệt đối. Inventory position:

`IP = on_hand + Σ pending_receipts`.

Với lead time 2, f1/f2 là forecast trong hai tuần trước nhận đơn mới, f3 là forecast tuần nhận. Đặt trước k, nhận đầu k+2; origin là k−1 nên receipt_week=origin+3 tuần.

Projection không backorder:

`e1=max(on_hand + receipt[k] − f1, 0)`

`e2=max(e1 + receipt[k+1] − f2, 0)`

`projected_before_receipt=e2 + existing_receipt[k+2]`.

Lost trong projection được ghi riêng là phần f1/f2 không phục vụ, không trừ tiếp vào e2. Đây là dự tính dựa point forecast, không phải realized lost sales hoặc kỳ vọng xác suất đã được hiệu chỉnh. Engine sau đó chỉ dùng demand thật của tuần đang mô phỏng để ghi served/lost/end; policy không nhận tham số realized demand hiện tại/tương lai.

Định nghĩa uncertainty `u_h=(q90_h−q10_h)/2`. Đây là half-width heuristic, không gọi là standard deviation hoặc giả định độc lập/Gaussian. Safety buffer trên protection period dùng `k×Σu_h`, không khẳng định optimal multi-period buffer.

| Family | Target | Inventory base trừ khỏi target |
|---|---|---|
| Official Benchmark | Tổng 4 tuần forecast seasonal MA13 | IP, rounding nguyên bản |
| Fixed WOS | coverage×f1 | IP |
| Order-up-to | Tổng f1..f3 với coverage phân số | IP |
| Safety Stock | Tổng f1..f3 + k×Σu_h | IP |
| Projected | coverage×f3 + k×u3 | projected_before_receipt |
| Quantile | q_h3 tại q đã chọn | projected_before_receipt |

Với coverage 2,5, order-up-to target=f1+f2+0,5f3; không tự extrapolate H4. Fixed WOS coverage4 giả định mức f1 lặp cho coverage, không giả có forecast H4. Mọi policy riêng dùng `Q=ceil(max(target−base,0))`; Official Benchmark giữ round(0) và toàn bộ quy tắc nguồn. Các tham số không dùng ở một family (ví dụ coverage trong quantile) chỉ là default của schema, không tác động quyết định.

Official policy được load từ bản source đã đọc vào namespace riêng, main guard không chạy; không gọi official load()/replay để nạp test. Input nullable Int64/boolean từ Data Audit được chuyển sang numpy-backed float/bool tương đương loader nguyên bản. Không sửa source. Trace target được tính lại và assert đơn đúng nguyên hàm policy; horizon forecast không xác định vẫn giữ NaN trong trace, còn tổng target giữ đúng skip-NaN của source. Không biến missing demand thành 0.

## Tối ưu trong grid hữu hạn

22 candidates: benchmark1, WOS3 (2/3/4), order-up-to3 (2/2,5/3), safety3 (k0/0,5/1), projected9 (coverage1/1,5/2 × k0/0,5/1), quantile3 (q0,1/0,5/0,9). Chọn candidate min Total Cost trên tuning trong mỗi family, ties theo candidate ID. Không tối ưu riêng từng SKU hoặc pattern theo evaluation.

Mục tiêu deterministic historical simulation:

`J(candidate)=Σ_t Σ_SKU [0,2×ending_inventory + 1×lost_sales]`.

Đây là best trong grid đang xét, **không phải global optimum** trên mọi order hoặc policy. Critical ratio 1/(1+0,2)=0,8333 chỉ là tham chiếu bài toán một kỳ với giả định thích hợp, không được gán là quantile tối ưu nhiều kỳ. Không mở rộng grid sau thấy evaluation để ép kết quả tốt hơn.

Các cấu hình khóa sau tuning: WOS4; order-up-to3; safety k0; projected coverage1,5/k0; quantile q0,9; benchmark coverage4 nguyên bản. Safety k0 trùng order-up-to3 là kết quả search thật, không sửa để làm mỗi family khác nhau.

## Kết quả thực tế: 20 tuần evaluation

Demand path chung có 39.742 đơn vị. Average Inventory dưới đây là mean ending units **mỗi SKU-tuần**, không phải tổng inventory hệ thống.

| Policy | Total Cost EUR | Holding EUR | Shortage EUR | Fill rate | Lost units | Avg Inventory |
|---|---:|---:|---:|---:|---:|---:|
| Official Benchmark |18.623,0|12.628,0|5.995,0|84,92%|5.995|5,2705|
| Fixed WOS4 |21.201,6|12.711,6|8.490,0|78,64%|8.490|5,3053|
| Order-up-to3 |18.571,2|8.188,2|10.383,0|73,87%|10.383|3,4174|
| Safety Stock k0 |18.571,2|8.188,2|10.383,0|73,87%|10.383|3,4174|
| Projected1,5/k0 |**18.501,2**|10.087,2|8.414,0|78,83%|8.414|4,2100|
| Quantile0,9 |20.025,0|12.608,0|7.417,0|81,34%|7.417|5,2621|

Projected giảm 121,8 EUR (0,6540%) so benchmark, nhưng fill rate giảm **6,0868 điểm phần trăm**, lost sales tăng 2.419 đơn vị. Holding giảm 2.540,8 EUR bù shortage tăng 2.419 EUR theo chi phí cố định VN2. Không gọi đây là cải thiện mọi mặt hoặc khuyến nghị triển khai ngay. Nếu doanh nghiệp yêu cầu service constraint, cần một bài toán chọn khác được chốt trước, không đổi mục tiêu sau xem kết quả.

Quantile0,9 không đạt fill rate90%; marginal demand quantile không đồng nghĩa service level đa kỳ có lead time. Quantile calibration Phase6 chưa bảo đảm, và projection dùng point demand trong lead time. Fixed WOS4 vừa tốn hơn vừa phục vụ kém hơn benchmark trong đoạn này; forecast source và cấu trúc policy đều khác nên chưa xác định nguyên nhân duy nhất.

![Trade-off evaluation](../results/policy_validation/cost_service_evaluation.png)

Mỗi chấm ghi candidate ID; chart tuning chứa đủ 22 candidates để thấy trade-off, chart evaluation chỉ sáu cấu hình đã khóa. Các điểm safety/order-up-to trùng nhau có chủ ý vì k được chọn bằng0. Không chọn lại winner từ evaluation chart.

## Theo SKU và demand pattern

evaluation_metrics_sku.csv có 599 dòng cho mỗi family; pattern được fit tại origin trước đầu segment, không dùng EDA labels toàn kỳ. Tổng cost từng SKU/nhóm khớp bảng evaluation.

Ví dụ Projected so benchmark: Erratic cost4.683,6 so4.223,6 EUR, fill68,81% so82,13%; Intermittent cost5.127,0 so5.226,8 EUR, fill81,47% so79,97%; Lumpy cost4.153,4 so4.524,2 EUR, fill76,36% so78,13%; Smooth cost4.537,2 so4.648,4 EUR, fill85,27% so93,55%. Cost giảm tổng thể che khuất mất service ở nhóm lớn; không khẳng định một policy đồng đều tốt cho mọi pattern, không tune nhóm bằng evaluation này.

## Giải thích đề xuất đặt hàng

order_explanations.parquet có on_hand, pipeline, inventory_position, f1/f2/f3, projected_before_receipt, projected_lead_lost, target_inventory, inventory_base, Orders, shortage_risk_units, origin, receipt_week và reason tiếng Việt. shortage_risk_units là khoảng thiếu theo point forecast sau đơn, **không phải xác suất stockout**.

Ví dụ thật Projected, Store0/Product126, origin20/11/2023: on_hand0, pipeline7; H1=2,590653, H2=2,854525, H3=3,423895. Projection trước nhận=4,145475, dự tính lost trong lead time=2,590653; target1,5×H3=5,135843, Q=ceil(5,135843−4,145475)=1, nhận11/12/2023. Phần lost dự tính không cộng thành backlog vào đơn mới. Đây là trace quyết định, không xác nhận nhu cầu thật hay realized lost tương lai.

## Kiểm thử, lỗi đã xử lý và artifacts

10 tests mới có expected tính tay projection/lost sales/pipeline/coverage/safety/zero/crossing, selection chỉ nhận tuning scope và tương thích official với schema nullable. Full suite139pass/0fail/0skip,3 warnings deprecation cũ của Phase6. Sau điều chỉnh trace giữ forecast NaN, targeted10/10 chạy lại đạt. Legacy regression benchmark/parity giữ bộ đơn cũ; không chấm policy vừa tối ưu trên test.

Lần chạy đầu benchmark gặp nullable array.repeat(axis) không tương thích source; đã sửa **adapter dtype**, giữ nguyên source, chạy lại. Lần chạy tiếp sửa trace missing horizon để không hiển thị unknown thành0; đơn/cost/selections không đổi. Lịch sử debug log được giữ. Không sửa dữ liệu hoặc search grid để ép thắng.

335.440 state rows và301.896decision explanations đã kiểm tra: đủ599SKU/mỗi tuần/candidate, demand path chung, conservation, Orders giữa trace/engine khớp, receipt_date=origin+3tuần, hai tuần đầu cùng ảnh hưởng initial state. Selection hash không đổi sau evaluation, source/forecast/protocol hashes được xác nhận.

Outputs: tuning_grid.csv, selected_before_evaluation.json, evaluation_comparison.csv, SKU/pattern metrics, inventory_paths.parquet, order_explanations.parquet, common initial snapshots, PNG/SVG trade-off, summary.json và validation.json. Input là OOF đã hash của Phase6, không dùng final model fit toàn157tuần để predict ngược validation.

```powershell
.\.venv\Scripts\python.exe scripts/optimize_policies.py
.\.venv\Scripts\python.exe scripts/verify_policy_results.py
.\.venv\Scripts\python.exe -m pytest -q tests/test_inventory_policies.py tests/test_optimization.py
```

Monte Carlo chưa triển khai ở phase này. Ba marginal quantiles không xác định joint distribution giữa horizons; chưa có protocol residual scenarios theo as-of, dependence calibration/convergence/compute budget để chứng minh. Không giả independent scenarios rồi tuyên bố đã bảo toàn phụ thuộc. Nếu mở rộng sau, phải chốt sampling seed/scenario counts/candidate orders và kiểm tra convergence, dùng residual vectors đã hoàn toàn realized trước origin. Đây là giới hạn công khai, không kết quả Monte Carlo.

Raw sales lịch sử có thể đã censored; simulation không đo business cost trên true demand không quan sát được. Không có terminal pipeline do ngừng đặt hai tuần cuối, nên kết quả chịu horizon policy; không so với official score6tuần. Chưa có kiểm định significance hoặc tính tối ưu toàn cục. Dừng trước Official Test; không tự triển khai policy được chọn lên test.
