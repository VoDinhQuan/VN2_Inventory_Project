# Báo cáo kiểm thử và khả năng tái lập — Phase 11

Ngày 28/11/2026 (Asia/Saigon). Môi trường Windows, Python3.11.9. Phạm vi là nghiên cứu VN2 local; không chứng nhận production/SLA hoặc tự đánh giá điểm đồ án.

## Kết quả thực chạy

| Kiểm tra | Kết quả | Bằng chứng |
|---|---|---|
| Full unit/integration/regression/AppTest, venv dự án | **218 passed, 0 failed, 0 skipped**,3warnings | `runs/20261127T201826_f517e27d/tests.xml`, `pytest.log` |
| Full suite, venv mới không system site packages | **218 passed, 0 failed, 0 skipped**,3warnings;207,90s | `clean_environment_tests.xml`, `clean_environment.json` |
| Regression mới | **15 passed**; cộng vào203tests cũ, không cộng hai lần chạy thành436tests khác nhau | `regression_tests.xml`, hai file `tests/test_qa_*.py` |
| Mypy | 28sourcefiles QA/dashboard,0errors | finalrun `types.log` |
| Dependency compatibility | pipcheck0 ở cả hai venv; cài clean env exit0 | `clean_environment.json`, finalrun `dependencies.log` |
| Real Streamlit smoke | 28interactions,6HTTPdownloads; bộ lọc/navigation/what-if/export hoạt động | finalrun `agent_smoke.json` và logs |
| Manifest/journal | hash/source/model/selection/preflight đúng,18events,8decision/revealpairs,96đơn đầy đủ | finalrun `provenance.json` |
| Inventory parity | 16bộ đơn cũ,47.920cells/bộ,0cellmismatch;costtolerance1e−9,rtol0 | finalrun `parity.json` |
| OOF/metrics/training | 1.297.434OOFrows,192metricchecks maxdiff0,165trainingbundles checked,599pairs mỗiorigin/horizon | finalrun `research.json` |
| Quantile | 36pinball/coverage checks maxdiff0;68.286orderedvectors sau rearrangement | `supplemental.json` |
| Database | integrityok/FK0,372artifacthashes,raw/factvalues/1.502.292forecasts khớp;818metricrows khớp nguồn | finalrun `database.json` |
| Notebook validation | 3notebooks,20codecells schema+Pythonsyntax đạt;**không execute kernel lại** | `supplemental.json` |
| Featurev2 | 4raw/mask×scale configs×282.129rows v1/v2 bằng nhau trên completehistory | `supplemental.json` |
| Clean historical retraining | data→baseline→train→evaluate exit0,1.297.434predictions khớp,diff0,params khớp,2trials/family | `isolated_reproduction.json`, `supplemental.json` |
| Source/security | local secretpattern scan không thấy hit; chưa CVEaudit/pentest | finalrun `security.json` |
| Immutable inputs | raw/model/DB/canonicalresults SHA trước/sau không đổi | `baseline_inputs.json`, finalrun `input_snapshot.json`/`summary.json` |

“Finalrun” là `reports/qa/runs/20261127T201826_f517e27d/`; `latest_checks.json` trỏ summary. Các nhóm unit/integration/regression chưa gắn pytest markers độc lập nên báo **218test tổng**, không bịa phân loại số lượng riêng. Integration gồm officialadapter, database reconciliation, modelroundtrip và AppTest; runner bổ sung cross-artifact reconciliation và server thật.

Final runner **exit0 / tất cả checks passed**, tổng407,53giây; bước pytest216,63giây tính cả process overhead. Supported import CLI đã chạy reuse thật, pass136,85giây (`safe_import_reuse.json`), không thay hash DB. Đây là kiểm tra reuse của snapshot hiện có, không gọi là fresh database rebuild mới.

## Edge cases được yêu cầu

| Tình huống | Kiểm thử / kết quả và giới hạn |
|---|---|
| Demand0 | `test_zero_demand_zero_inventory_and_transit_cost`: khôngsales/lost, chỉholding đúngstock. |
| Toàn lịch sử0 | Baselineforecast0 trong regression và baseline tests; WAPE/MASE undefined đúng. **Global CatBoostalltargetsconstant bị từchối**, probe thật, chưafallback. Không claimhỗtrợmọimodel. |
| Missing | Rawpreserved≠zero,flagunknown,donorpast;4ADIregressionsv2 và perturbfuture đạt. Frozenv1ADI vẫnknownlimitation. |
| Chuỗi ngắn | Baselinengắn1tuần cho cácmethodhỗtrợ; seasonalnaive thiếuchu kỳ bịtừchối rõ; ML cần temporalearlysplit đủdata. |
| Inventory0 | Manualengine/zero tests, quantitiesnonnegative. |
| Hết hàng trước arrival | IndependentL2sentinel,3unitsdemand/week,5orderW1: receipts[0,0,5,0],lost[3,3,0,1]. |
| Hàng đang vận chuyển | Existingpipeline+newordermerge,inventoryposition/cost/conservation tests. |
| Order0 | Zero/fixedorderofficialparity vànondecisiontailtests;khôngsinhfakeorders. |
| Leadtime lệch1 | Lead0/1/2/3expectedreceipts tính độc lập; sentinelL−1khôngkhớporacleL2. |
| Quantilecrossing | Synthetic[4,2,3]→[2,3,4],crosscount1;68.286vectorsOOFordered saucorrection. |
| WAPEdenominator0 | TrảNaN,không0/fakeexcellentmetric;MASEvalidcount0. |
| Dashboardemptyselection | AppTestdemandStore0+testonlydates:info“Khôngđủlịchsử”,khôngexception. |
| Missingmodelartifact | InjectFileNotFoundError tại predictorboundary, orderspageerrorcóhướngdẫn,khôngtạoforecastthaythế. Khôngxóaartifactgốc. |
| Experimentchưatạo | SQLiteempty schema trongtmp,apphiểnthị“chưacóthựcnghiệm”,khônghardcodeKPI. |

Synthetic fixtures ở tests là oracle kiểm thử isolated, **không dùng để thay dữ liệu gốc thiếu hoặc tạo kết quả thực nghiệm**.

## Lỗi đã gặp khi kiểm thử và chạy lại

Lần đầu `runs/20261127T201035_6ebb16fe/` có218pytestpass và28smokepass nhưng **overallfailed** vì mypy phát hiện biến `expected` trong verifier QA mới bị dùng cho hai kiểu set khác nhau. Đổi tên biến đường dẫn thành `expected_paths`, mypy và toànrunner chạy lại; không xóa evidence thất bại. Các lỗi sản phẩm tái hiện trước sửa nằm trong `initial_defect_probes.json`; CatBoostconstanttarget probe giữ là hạn chế chưa sửa.

Ba warnings legacy:1Pandas4 categorical unknownvocab deprecation và2LightGBM eval_set deprecation. Không fail test dưới versions pin; chưa sửa frozen source chỉ để xóa warning.

## Sẵn sàng theo module

| Module | Đánh giá có điều kiện |
|---|---|
| Data loader/audit | Đủ bằng chứng với supplied599pairs/157historyweeks; dữ liệu mới cần re-audit/schema contract. |
| Feature/stockout | Canonical completehistory kiểm chứng; missingv2 riêng, v1 không dùng nguồnmissingchưađánhgiá. Censoring không được xác thực bằng latenttruth. |
| Forecast/backtest | Tái lập được canonicalWindowsprotocol; configknobsv1vàconstantCatBoost hạn chế, không generalpurposeproductiontrainer. |
| Policy/engine | Manualoracle, conservation, leadtime vàofficialparity đạt; MonteCarlo chưa triểnkhai, khôngglobaloptimumclaim. |
| Official experiment | Artifacts/journal khớp; prior exposure/technicalrerun vẫn hạn chế scientificindependence. KhôngdecisionrerunPhase11. |
| Database | Projectionkhớp nguồn, supportCLIguard mới; chưaincremental/HA/directSQLprotection. |
| Dashboard | Localsmoke/AppTest đạt, errorstates córegression; chưaauth/RBAC/publicdeployment/loadtest, khôngvisualrerunPhase11. |
| Reproducibility/docs | Cleanvenvfullhistoricalretrain đạt,README/protocol/checksums có;bareGitclone thiếuassetbundle,crossplatform/offlinechưađượcchứngminh. |

Chi tiết severity/remaining debt xem CODE_REVIEW và KNOWN_LIMITATIONS. Không có bằng chứng yêu cầu thay mô hình/score đã đóng băng; không có bước retune theo Official Test. Dừng sau Phase11.
