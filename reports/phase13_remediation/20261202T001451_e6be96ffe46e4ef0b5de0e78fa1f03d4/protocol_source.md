# Giao thức thực nghiệm V2 — thiết kế trước triển khai

Version thiết kế2026-12-01. Tất cả cấu hình và kết quả V2 hiện **PENDING**. Phase 13 không train V2 hoặc chọn policy mới. Lịch/budget dưới đây là đề xuất để review tại gate, cần serialize thành YAML/manifest và khóa trước outer evaluation; mọi amendment lưu version/lý do/thời điểm.

## 1. Dữ liệu, nguồn sự thật và thời gian

Input nghiên cứu: Week0 sales157 tuần và flags chỉ tới08/04/2024, Master thật, keys599cặp. Không đọc Sales Week1–8 hoặc test flags để tuning, feature selection, calibration, group policy hay seed selection. V1 audit có thể đọc saved orders/results cho verification riêng; đó không là dữ liệu chọn V2.

Observed sales là target đánh giá và demand của historical simulator. Latent demand không có ground truth; proxy chỉ dùng theo phương pháp huấn luyện. Missing≠zero, unknown flag≠False. Không drop SKU khó hoặc tự điền thiếu bằng0. Invalid/gapped calendars phải fail hoặc theo contract đã khai báo, không silently kéo các tuần lại gần nhau.

Origin t là completed week. Target Hh tại t+h; đặt đầu tuần t+1, L2 nhận đầu t+3. `lag1`=tuần t theo convention V1; target/metadata không vào features. Final forecast không âm, orders nguyên không âm; lost sales không backorder, pipeline có arrival week.

## 2. Outer chronology

Initial history117 tuần,40 tuần đích sau đó. Đánh số historical0..156. Forecast support chung là origins116..153, H1–H3, đủ mọi599keys. Tách origin blocks để freeze weights/policy config trong block:

| Outer block | Origin indices dùng forecast | Model/selection cutoff c | Demand block cho báo cáo policy |
|---|---|---|---|
| O1 |116..123|116|117..124|
| O2 |124..131|124|125..132|
| O3 |132..139|132|133..140|
| O4 |140..147|140|141..148|
| O5 |148..153|148|149..156|

Nguồn: thiết kế dựa lịch audited157 tuần; implementation V2 phải derive theo config/data chứ không gắn các con số này vào mọi dataset. H2/H3 có thể sang demand block tiếp theo; forecast rows/blocks **không độc lập**. Một target sau cutoff block tiếp theo không được dùng trong selection khi nó chưa xảy ra.

Tại đầu block, mọi lựa chọn và weights phải chỉ dùng ≤c, đóng băng trước forecast mới. Trong block chỉ cập nhật features/sales/flags đã biết theo scenario, không retune hoặc refit weights. Khi tới cutoff tiếp, actual tuần đã xảy ra thuộc lịch sử hợp lệ; không dùng nhãn tương lai của các dự báo H2/H3 trước đó chỉ vì nó đã có trong file offline.

## 3. Nested selection không backcast bằng final weights

Để policy inner forecasts cũng có causal model-selection provenance, đặt **b=c−20**:

1. HPO/model-choice stage dùng thông tin≤b. Inner tuning origins dự kiến b−24, b−16, b−8, H1–H3; tất cả target≤b. Mỗi fit lại có temporal early-stop split hoàn toàn bên trong cutoff của nó. Không dùng outer target hay policy-inner future label.
2. Chọn params family tại b; model/feature candidate choice nếu có cũng phải chốt tại đây. Không chọn model bằng outer performance.
3. Policy-inner demand window b+1..c có20 tuần. Forecast origins b..c−3, dự báo H1–H3, params đã biết tại b; weights refit theo cadence8 tuần hoặc cadence khác được khóa trước, luôn fit_cutoff≤origin. Không dùng bundle fit tới c để dự báo lại tại b.
4. Các candidate dùng cùng demand/initial state/warm-up trong inner window. Dừng đặt trong hai tuần cuối inner window cho L2; ghi rõ finite horizon. Chọn minimumcost/feasible service configs tại c, ties theo candidate_id.
5. Fit outer weights tới c với params đã chọn ởb, đóng băng trong block. Chọn iterations bằng inner train only; không early-stop trên outer. Record `config_selection_cutoff`, `fit_cutoff`, `policy_selection_cutoff`, `forecast_origin`, `target_week` và `flags_available_through` riêng.

Ví dụ O1: c116, b96, HPO origins72/80/88; policy inner demand97..116. Đây là thiết kế dự kiến, không evidence đã chạy. Nếu dữ liệu không đủ cho lịch này, phải sửa protocol trước outer hoặc báo insufficient history, không tự nhìn xa hơn cutoff.

## 4. Preprocessing và availability scenarios

Fit mọi donor/scaler/encoder/segment theo origin/cutoff. Imputation không điền missing gốc hoặc đo latent truth. HPO không dùng precomputed features fit toàn157 tuần; feature caches phải khóa theo dataset hash/cutoff/availability/method/scaling/version.

Primary scenario: historical stock flags được biết tới origin, theo giả định thông tin của runner chính thức. Secondary scenario: tại đầu outerblock, flags chỉ biết≤c, các flags mới sau đó bịunknown; sales được cập nhật tuần tự. Không suy flag từ future sales hoặc tồn mô phỏng. Secondary dùng selections đã khóa, không chọn lại vì outer flags scenario cho score đẹp hơn. Hai scenario báo riêng; lịch thực sự doanh nghiệp nhận flag chưa được xác minh.

Allzero/constant pool/early-subset constant/short history và category chưa thấy phải có contract/fallback metadata. Không loại SKU để tránh lỗi. V1 thiếu missing ADI được sửa trong V2 core, không thay frozen V1. Raw target đánh giá luôn giữ ngay cả khi training mask/weight/proxy khác.

## 5. Ma trận chính và ablation có kiểm soát

| Nhóm | Đối chứng khóa trước | Giới hạn diễn giải |
|---|---|---|
| Baseline | Naive, MA4/13/26, Seasonal52, Croston, SBA, level smoothing | Cùng38origins/H/keys, không tự thêm TSB mà chưa verify/pilot |
| Stockout | Raw/mask/weight/historical × LGBM/CatBoost, Full features/scaling | Family params dùng chung từ reference inner; không optimal cho mọi variant |
| Scaling | Thêm no-scale LGBMraw vàmask, giữ features/policy còn lại | Một component đổi, không gộp thành masking effect |
| Feature ablation | A0Basic; A1Basic+Stockout; A2Basic+Hierarchy; A3Basic+Scaling; A4Full | Reference LGBMraw/seed 2026; không full Cartesian |
| Quantile | Q10/Q50/Q90 mỗiH, reference raw/full/scaled | Sorting không là calibration; auxiliary branch phải có model_id |
| Policy | Cùng reference forecast/uncertainty, đổi policy | Không coi so benchmark vsML là pure policy effect |
| Forecast-to-inventory | Order-up-to coverage 3 cố định, đổi forecast | Không tune policy riêng trên outer cho mỗi model |
| Service | Cost-only vs constraints80/85/90/95% | Targets là giả định nghiên cứu, không yêu cầu đã xác nhận của retailer |

Basic gồm lag/rolling/calendar/trend. Stockout gồm availability/unknown/adjusted history; hierarchy dùng metadata thật và prefix aggregates; Full thêm intermittent-demand features. Model IDs ghi feature flags/method/scale để không gọi raw là không có stockout information. Các biến thể mới chỉ được gọi là đã triển khai khi có code/tests/artifacts; hiện tất cả V2 rows pending.

Primary policy reference đề xuất LGBM raw/full/scaled và quantile auxiliary cùng scope; giữ cố định khi so policy. Model nào thắng outer không được quay lại thay reference. Nếu thay reference qua inner-only rule, rule đó phải được đóng băng trước và báo như adaptive strategy khác, không gộp kết quả cũ.

## 6. Ngân sách và random seeds

### Candidate policy grid đề xuất cần khóa trước outer

Basic set C gồm33 candidates: officialbenchmark1; WOS coverage[2,3,4,5,6]→5; order-up-to coverage[2,2.5,3]→3; safety coverage 3 với k[0,.5,1,2,3]→5; projected coverage[1,1.5,2,3]×k[0,.5,1,2]→16; quantile q[.1,.5,.9]→3. Các cấu hình trùng quyết định có thể giữ làm negative control với ID riêng. WOS6 là6×mứcH1, không dự báo H6; order-up-to không vượt tổngH1–H3. Half-width quantile là heuristic, không được gọi Gaussianσ.

Officialbenchmark giữ own seasonalMA13/rule nguồn, nên so nó với referenceML bao gồm cả forecast/rule; các pure policy comparisons chỉ dùng5family còn lại trên cùng reference forecasts/uncertainty. Không gọi khác biệt benchmark–ML là tác động policy thuần túy.

ABC–XYZ extension đề xuất subset {order-up-to3, safetyk1, projectedcoverage1.5/k 0}. Dùng inner pergroup metrics để tạo mapping heuristics cho cost-only và4service targets, tối đa5composite candidates thêm vào basic set. Nhãn nhóm tại từng origin chỉ fit prefix; Unknown/Undefined dùng global inner winner, không dropSKU. Phải **re-simulate full composite strategy** với ownstate/pipeline/causal group assignments rồi kiểm global inner feasibility, không cộng các inventory paths của những policy khác nhau. Đây là generated finite subset/separable heuristic, không enumeration3^9 hay global optimum. Candidate construction/thresholds vàfallback phải serialize trước outer; nếu Phase 16 chưa triển khai đầy đủ thì báoPARTIAL, không tự nhận đã cóABCpolicyresults.

Grid/strategy rule phải freeze trước outermetrics Phase 15, dù implementationpolicy thuộcPhase16. Chỉ training-onlypilot được đề nghị amendment ngân sách/candidate trước thời điểm đó; sau khi quan sát outer, mọi redesign là nghiên cứu post-hoc/version mới. Các số candidate ở đây là thiết kế, không số policy đã chạy V2.

Theo `V2_RESEARCH_PLAN.md`: training-only pilot5 trials/family, workers 1/threads 2, seed 2026, trees≤200, timeout600 s. Main đề xuất10 trials/family, tăng30 chỉ nếu profile cho phép; sampler_seed2026, model seeds2026/2027/2028 nếu ngân sách khả thi. Trees candidate100/300/600, earlystop20, study cap1200 s, process RAM cap4 GiB, compute budget đề xuất4giờ. Đây chưa là thực thi hoặc đo tốc độ.

Phải chốt actualbudget/seed matrix một lần trước bất kỳ outer metric nào. Nếu giảm, dùng pilot runtime/peakRAM trên training only, ghi amendment; không tùy chọn thêm/bớt seeds sau khi thấy thắng/thua. Main HPO ở mỗi outerstage chỉ dùng inner chronology đã nêu; seeds phụ tái dùng selected params nếu không có thiết kế khác. Registry lưu effective knobs; unknown/unused config bị từ chối. Failed/pruned/timeouts vẫn giữ, không đổi chúng thành COMPLETE.

## 7. Inventory objective, state và feasibility

Giữ engine/official adapter V1 làm oracle. Historical V2 primary simulation chạy **liên tục40 tuần** indices117..156, cùng MA13/common26week warm-up trước117, zero initial trước warm-up. Cùng initial state ở116 và demand path cho mọi strategy; sau đó mỗi strategy có state/pipeline do chính nó tạo, không reset theo kết quả. Không reset tại block boundaries để xóa thiệt hại. Policy selections có thể cập nhật ở đầu block bằng inner rule đã khóa, weights cố định trong block.

L2/R1, holding0,2, shortage1 là canonical cost setting để so historical. Đặt117..154, hai tuần cuối155..156 không đơn mới. Chi phí primary là toàn40 tuần historical, **không gọi Official score6 tuần**. Common first2week cost không được giấu; warm-up cost báo riêng, không cộng vào evaluation. Initial state mô phỏng, không lấy official Initial State làm lịch sử thật. Inner warm-up/state cũng chung giữa candidates, không dùng outer demand.

\[
J(\theta)=\sum_{i, t\in W}[0.2 I_{i, t}(\theta)+1.0 U_{i, t}(\theta)],\quad
FR(\theta)=\frac{\sum V_{i, t}}{\sum D_{i, t}},\quad
\theta^*_{\alpha}=\arg\min_{\theta\in C: FR_{inner}(\theta)\ge\alpha}J_{inner}(\theta).
\]

I là ending inventory, V served, U lost, D raw simulator demand; units là hàng/costEUR. Candidate set C hữu hạn khai báo trước. Khi không có feasible candidate, xuất `no_feasible_candidate`; không tự hạα hoặc chọn worstviolation rồi gọi feasible. Trên outer xuấtα, inner feasible, actualFR,`max(α−FR,0)`, cost/lost/holding/averageinventory. Inner feasibility không bảo đảm outer service.

Nếu cả window demand 0: fillrate undefined, không cho100%; service applicability/feasibility làN/A và báo rõ, không so như đã đạt target. Candidate selection không dùng outer fill. Empirical Pareto chỉ trên candidates đã đánh giá cùng scope, không global frontier. ABC–XYZ differentiated candidates cần nhãn fit inner/past, so với single-policy cùng scope, không gán buffer theo nhóm rồi nhận là optimal.

Khi cần tiếp tục mô phỏng40 tuần dù inner không khả thi, rule fallback phải được khóa: dùng cost-only inner winner như **operational fallback**, giữ nguyênα và `selection_status=no_feasible_candidate`. Báo fallback count, actual fill và violation; không gọi block/strategy đó là đã giải bài toán ràng buộc thành công. Không loại các block/SKU bất lợi khỏi bảng. Feasibility với các target phần trăm nguyên so bằng served×100≥target_percent×demand để tránh quyết định bằng số đã làm tròn trên UI; demand 0 vẫnN/A.

## 8. Metric, thống kê và sensitivity

MAE/RMSE/WAPE/MASE/Bias theo horizon/store/product/demandpattern/ABCXYZ/time block; group labels và MASEscale lấy prefix thích hợp, WAPE0denominator/invalidMASE→NA có count. Không lấy average unweighted pergroup thay pooled metric mà không ghi rõ. Pinball/coverage/intervalwidth/crossingraw+corrected theoH/q; calibration nếu fit thêm chỉ trên inner.

Paired comparison phải matched Store–Product/origin/h/actual và policy comparison cùng demand/initial/cost/L/R. Primary báo mean/median difference, dispersion và fold/seed values. Chỉ năm origin blocks, nhiều target chồng lấn; không xem các rows hoặc seeds là độc lập về demand path. DM/CI không là output bắt buộc nếu assumptions không đủ.

Nếu triển khai bootstrap, resample time blocks đồng bộ toàn panel/horizons trên paired differences, ghi block length/seed/repetitions và effective blocks; diagnostics/choice trên inner data. CI chỉ exploratory/conditional nếu thời gian quá ít, không gán significance cho retrospective history. Không resample độc lập mỗi row hoặc từng SKU rồi bỏ qua common shocks.

Sensitivity tách fixed-order rescoring, historical re-simulation với decisions mới và Official Test. L/review thay đổi cần initialization/protection/warm-up phù hợp; model chỉH1–H3 không tự sinhH4. Monte Carlo optional chỉ sau scenario calibration/dependence/convergence/runtime tests, không giả demand thay official observations.

## 9. Tracking, isolation và publication gate

Mọi output V2 riêng `configs/v2`, `src/v2`, `results/v2`, `models/v2`, `reports/v2`, DBV2/migration riêng. Manifest ghi codecommit/dirty state/config/data/model/checksums, seeds, actual trials, cutoffs, versions, runtime và failure history. Không ghi V1 paths; write-once defaults, kiểm hash V1 trước/sau.

Không chạy V2 Official Test trong Phase 13–16 để chọn phương pháp. Mọi nhu cầu post-hoc Official replay ởPhase17 phải được người dùng duyệt phạm vi trước, labelretrospective; không gọi unseen. Không có dữ liệu mới thì ghi externalvalidation còn thiếu, không phát sinh dữ liệu giả.

Trước outer: tất cả choices/rules/support/budget/metrics freeze; chỉ sửa lỗi kỹ thuật với version/cause/impact/rerunlog. Nếu nhìn outer rồi đổi method, các kết quả tiếp theo phải tách post-hoc, không tráo tên thành independenttest. Điều kiện thực hiện tiếp nằm ở `V2_ACCEPTANCE_CRITERIA.md`.
