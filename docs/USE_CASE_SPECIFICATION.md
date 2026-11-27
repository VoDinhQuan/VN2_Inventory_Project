# Đặc tả Use Cases

Boundary: bộ công cụ Python/CLI và SQLite local; actor dùng OS hiện tại, không có account/login. Sơ đồ: [use_cases.mmd](diagrams/use_cases.mmd). Vai trò nghiệp vụ không hàm ý phân quyền phần mềm.

## UC01 — Kiểm tra và nạp dữ liệu quan sát

**Actor:** Analyst. **Mục tiêu:** có lịch sử long đúng khóa/split mà không làm mất SKU. **Tiền điều kiện:** reference gốc tồn tại, Python/requirements đúng. **Trigger:** chạy `scripts/run_data_audit.py` (đã thực hiện Phase 1).

Luồng chính: (1) chụp checksum; (2) đọc lexical/schema/calendar; (3) kiểm tra unique/nonnegative/missing/overlap; (4) wide→long bằng các cặp thực; (5) join Store–Product–week với flags và Master; (6) xuất audit/dictionary/historical artifacts; (7) đối chiếu checksum. Hậu điều kiện: dữ liệu gốc không đổi, missing giữ nguyên, báo cáo có nguồn.

Ngoại lệ: thiếu file/khóa sai/duplicate hoặc mismatch làm loader dừng, không tự sinh dữ liệu. Zero không bị coi là missing. Kiểm tra official schema không cấp quyền dùng test chọn model. FR01, BR01/BR02; tests DataLoader/Integrity.

## UC02 — Khởi tạo và import database kết quả

**Actor:** Operator. **Mục tiêu:** chuyển artifacts đã kiểm chứng thành projection SQL có provenance. **Tiền điều kiện:** run hoàn chỉnh/manifest/journal hợp lệ; local model artifacts đáng tin cậy. **Trigger:** `init_database.py`, `import_results.py [--include-validation]`.

Luồng chính: (1) xác minh version/schema hash, khởi tạo rỗng nếu cần; (2) verify frozen raw/source/model và journal/order hashes; (3) kiểm tra raw observations khớp history/reveal; (4) tính fingerprint tất cả input/options; (5) BEGIN IMMEDIATE; (6) nhập batch/artifact/calendar/dimensions/observations/initial; (7) nhập registry/run contexts, forecasts, simulated states/pipeline/orders/results/metrics, OOF nếu yêu cầu; (8) đối soát từng khóa/giá trị và metric, FK/integrity/input hash; (9) commit; (10) xuất report JSON.

Nhánh thay thế: cùng fingerprint → kiểm tra counts/integrity rồi trả idempotent, không ghi thêm; input/options khác trên DB có batch → từ chối và yêu cầu DB mới. Version/hash không khớp → dừng, không migration ngầm. Aborted run → dừng trước import. Lỗi sau bước 5 → rollback toàn bộ dữ liệu mới; schema rỗng đã khởi tạo có thể còn. Model bundle được đọc metadata, không fit/predict. Hậu điều kiện: một batch hoàn chỉnh, checksum nguồn không đổi. FR09/FR10/FR13; tests schema/idempotence/rollback/real reconciliation.

## UC03 — Tra cứu lịch sử tại forecast origin

**Actor:** Analyst. **Tiền điều kiện:** DB có observations; connection mặc định read-only cho tra cứu. **Trigger:** `ObservationRepository.history(as_of, ...)`.

Luồng: (1) xác thực ISO cutoff; (2) nếu sau Week0 mà chưa explicit test opt-in thì từ chối; (3) yêu cầu flags cutoff≤origin; (4) query sales/flags bằng tham số và giới hạn thời gian; (5) che flags sau availability cutoff thành NULL; (6) trả các giá trị raw, giữ zero/False/NULL khác nhau. `initial_state(as_of)` chỉ trả snapshot nguồn nếu date đủ mới. Hậu điều kiện: không trả tuần tương lai hoặc state Week0 ở origin sớm hơn.

Nhánh: `include_official_test=True` chỉ cho evaluation, không là cho phép chọn lại model. Thiếu cờ mới → unknown, không suy cờ từ simulated inventory. Database repository chưa được gắn vào feature/training pipeline; dùng trong tra cứu/kiểm chứng. FR02; temporal/missing tests.

## UC04 — Tạo forecast và OOF có kiểm soát thời gian

**Actor:** Analyst. **Tiền điều kiện:** historical data audited; config/rolling protocol khóa. **Trigger:** scripts baseline/training/inference hiện hữu (Phase 5–6).

Luồng: xây train labels có target≤fit cutoff → fit encoder/scaling/stockout handling theo fold → train baseline/global direct H1–H3 → inference bằng cùng feature builder → clip/nonnegative theo model implementation, resolve quantile crossing đã định nghĩa → lưu OOF/models/metadata → đánh giá đúng origins/horizons. Hậu điều kiện: artifact có model version, fit cutoff và không bỏ SKU khó. Nếu không có dữ liệu/feature hợp lệ, báo lỗi hoặc missing theo schema, không bịa forecast.

Phase 9 chỉ import các artifacts này, không huấn luyện lại. DB Models `rolling_oof` khác `final`; Forecasts giữ fit_cutoff thực từ OOF. FR03/FR04/FR13; leakage/forecast/inference tests.

## UC05 — Mô phỏng quyết định tồn kho và xuất bộ đơn

**Actor:** Analyst/Operator. **Tiền điều kiện:** model/policy được chọn từ historical validation; state/pipeline, cost và lead time rõ; manifest đóng băng. **Trigger:** runner Phase 7/8 hiện hữu, không chạy lại trong Phase 9.

Luồng: lấy past-only history và state copy → tính H1–H3/quantiles → tính inventory position và projected remaining qua lead time theo lost sales → tính target, ceil(max(target−base,0)) → xuất đúng template, ghi hash/timestamp → mới reveal demand tuần tiếp → nhận hàng/bán/lost sales/end inventory → lặp → score đúng window và official parity. Tuần 7–8 không đặt mới trong official scenario. Hậu điều kiện: đơn simulated, không gửi nhà cung cấp; event journal và outcomes được giữ.

Ngoại lệ: quantities không nguyên/âm/NaN hoặc template keys sai bị từ chối; parity fail thì không tuyên bố score đã kiểm chứng. Technical rerun giữ run cũ và ghi exposure như Phase 8 đã làm. FR05–FR08; policy/lead-time/submission/parity tests.

## UC06 — So sánh và truy vết thực nghiệm

**Actor:** Analyst/Reviewer. **Tiền điều kiện:** DB import đối soát đạt. **Trigger:** `ExperimentRepository.costs(source_run_id)`, query metrics/RunArtifacts.

Luồng: chọn source_run_id và scope → đọc primary model/policy/flags/cost/score window → aggregate cost chỉ trong window → xem forecast metrics theo horizon, unit, sample_count, period → drill down Store–Product/tuần → theo source_artifact_id tới path/hash/manifest → đọc report, failures/trade-off. Không gộp OOF, setup, official score và sensitivity thành một số. Hậu điều kiện: kết quả có đủ lineage; không có thao tác tune/write model.

Ngoại lệ: run không tồn tại trả tập rỗng; so khác scenario phải giải thích, không coi là ablation sạch. Reviewer có thể mở connection read-only; không có role enforcement. FR11/FR12/FR13; SQL metric/cost reconciliation và readonly test.

## UC07 — Tra cứu đề xuất đặt hàng và inventory position

**Actor:** Planner (Analyst). **Trigger:** repository orders/forecasts/inventory_position theo run/date.

Luồng: đọc forecast_origin và model/policy → xem on-hand, pipeline theo arrival_week → position=on-hand+sum(pipeline), không trừ backlog → xem đơn đã commit, arrival date, timestamp và artifact → trả thứ tự template để đối chiếu submission; giải thích công thức trong `INVENTORY_OPTIMIZATION.md`/order explanation artifacts Phase 7. Hậu điều kiện: truy được lý do/cấu hình và số lượng, không thay đơn đã chấm.

Không có workflow duyệt, hủy hoặc mua hàng thực tế; nếu cần đổi policy, phải tạo experiment mới có protocol phù hợp, không sửa kết quả cũ. Repository chưa cung cấp mọi field explanation qua UI; source trace artifact vẫn có thể đọc trực tiếp. FR05/FR07/FR11; position tính tay và submission-order test.
