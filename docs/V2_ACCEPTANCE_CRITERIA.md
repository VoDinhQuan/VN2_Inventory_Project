# Tiêu chí nghiệm thu V2 theo gate

Ngày 01/12/2026, thiết kế Phase 13. **Không có gate thực nghiệm V2 nào được đánh dấu đã đạt.** Việc Phase 13 audit hoàn tất chỉ xác nhận đã kiểm toán và lập thiết kế; không cấp quyền tự chạy Phase 14–20.

## A. Quy tắc chung

- Mỗi gate phải có code/config/version, commands/runtime, tests/XML, input/output manifest và limitations thực tế.
- PASS chỉ khi đạt bằng chứng trong scope; PARTIAL nếu còn đầu ra bắt buộc chưa chạy; FAIL nếu sai invariant hoặc evidence không hợp lệ. Không đặt số test mục tiêu để làm đẹp.
- Critical chưa được đánh giá/kiểm soát: dừng phần phụ thuộc, không tự chuyển phase. High còn mở cần containment và owner/gate; không được gọi V2 hoàn thiện khi các High thuộc gate đó chưa giải quyết.
- Source/data/config/model/results/DB V1 giữ nguyên; kết quả unfavorable/failed trials không xóa. Ngoại lệ root status/changelog có snapshot trước và diff rõ.
- Không buộc ML thắng Croston, không buộc cost giảm hoặc service đạt target nếu dữ liệu không chứng minh. “Không feasible” là kết quả hợp lệ của nghiên cứu, không cho phép sửa target/hideviolation.

## B. Phase 13 — Audit gate

| ID | Điều kiện | Evidence yêu cầu |
|---|---|---|
| A13-01 | Git status/history và V1 baseline rõ, nhánhV2/tag riêng | baseline_snapshot, localrefs, checksum/CRCbackup và UIconfig addendum |
| A13-02 | Coverage25 nhóm; findings có severity/location/reproduce/impact/fix/acceptance | PHASE13_AUDIT vàaudit_findings.json |
| A13-03 | Chạy kiểm tra thật, không dùng số test báo cáo như mới chạy | pytestXML/summary, dataschemaaudit, DB/parity/AppTest/smoke |
| A13-04 | Đủresearchplan/protocol/acceptance/roadmap; chưa đổi thuật toán | docsV2, source/code/config invariance |
| A13-05 | High còn mở được containment; không có Critical chưa xử lý | Finding register, gate report, known issues |

Kết luận gate ở `PHASE13_COMPLETION_REPORT.md`. Sau đó chờ người dùng review trước Phase 14.

## C. Phase 14 — Data/feature gate

- Data schema/key/domain/calendar/provenance đạt; zero/NA/flagunknown/latentdemand/simulateddemand tách rõ. Không fill zero hoặc loại outlier tự động.
- V2 feature core chung train/inference, missingADI semantics đúng; rollback không đụngV1. Deriveddimensions/dates không gắn599/157 cho mọi fixture.
- Raw/mask/weight/historical preserve raw, donor/weights/imputation provenance; target/labels/cutoffs không vượt training boundary. Imputedtarget không là evaluationtruth.
- Future perturbation kiểm toàn prediction inputs/scaling/encoder/segments vàunknownflags; negative controls phải bắt deliberate future dependency ởfixture riêng.
- Tests missing/allzero/constant/short/gaps/duplicates/unknowncategory, folds vàalignment có expected values độc lập.
- Feature dictionary/ablation matrix rõ. Phase 14 có thể xuất feature/preprocessing diagnostics nhưng **không nhận bảng forecast/inventory improvement trước khi Phase 15/17 chạy**; pending parts ghiPARTIAL đúng phạm vi.

## D. Phase 15 — Forecast gate

- Factories/runner nhận effective YAML thực, phân biệt sampler seed/model seed, unknown/unusedknobs fail; có test config làm thay model/metadata.
- Constantfulltrain/earlysubset/shorttrain fallback hoặc explicitreject theo contract đã chấp nhận, không drop SKU; nonnegative/finite outputs và artifact roundtrip/schema compatibility đạt.
- HPO chỉinner, earlystop trongtrain, model-selection cutoff/fitcutoff/targetweek đúng; outer weights freeze theo protocol. Không final-fit rồi backcastinner.
- Pilot/time/RAM và main budget freeze trước outer, actual COMPLETE/failed/pruned/timeouts rõ; không giả đủ30 trials/3 seeds nếu chưa chạy.
- Freeze cả policy candidate grid/strategy rule trước outerforecast metrics, không đợi Phase 16 rồi chọn grid theo những outer errors đã xem. Generated group candidates cần full inner re-simulation trước nhận feasibility.
- Baselines vàML cùngkey/H/actual support; forecasts/proxy/raw targets độc lập. OOF stored, grouped metrics/valid denominators/quantile raw+sorted/coverage/width đầy đủ.
- Model registry write-once/atomic/run IDs, hash/effectiveparams/featureversion/cutoff/seed/runtime/fallbackreason; V1 file hashes không đổi.
- SHAP cófit/model/sample/horizon/unit scope; local/global/final/rolling không nhầm; không causalclaim. Không phải điều kiện bắt buộc cóSHAP nếu môi trường không hỗ trợ, nhưng phải ghi limitation.

## E. Phase 16 — Inventory/service gate

- Conservation/receipts/L/review/IP/projectedstock/lostsales/cost/unit/manualoracles và same-order canonicalparity đạt. V1 simulator giữ nguyên; changedrules gắnwhat-if.
- Cùng initialstate/warm-up/demandpath cho primarycomparison; strategies giữ pipeline liên tục qua block, không reset để xóa cost; terminal policy rõ.
- Feasibility chỉinner; no feasible giữtarget và ghi status/fallbacktáchriêng; demand 0serviceN/A. Không làm tròn UI để quyết định feasible.
- Outer actualservice/violation/cost/fallback/inner feasibility đủ; không bảo đảm tương lai chỉ vìinner đạt. Integer/nonnegativeorders/decisiontiming enforced.
- Cost-only, service constraint, empirical Pareto, dominated/non-dominated vàABCXYZcandidates có thể tái lập; finitegrid không global optimum.
- MonteCarlo optional; chỉ PASS riêng khi scenario/residual provenance/jointdependence/seed/convergence/computecost đủ, không trộn synthetic vớiofficial.

## F. Phase 17 — Scientific evaluation gate

- Tám nhóm so sánh theo masterprompt, matched support và các lựa chọn freeze; phần chưa chạy ghi pending, không fillbảnggiả.
- Forecast-to-inventory giữpolicy, policy comparison giữforecast; hybridauxiliary branches vàrefitcadence báo rõ. Không chọn reference bằngouterwinner.
- RQ có kết quả/bằng chứng/diễngiải/giới hạn. V2-RQ IDs không overwriteRQV1.
- Paired/fold/seed dispersion đúngđơnvị; khôngrowiid. CI/DM chỉkhi điều kiệnđủ, nếu không descriptive/limitations thayp-value.
- Official TestV1 không tuneV2. MọiV2posthocOfficialreplay phải cóphêduyệtphạm vi riêng, giữkết quảcũ vàlabelretrospective.

## G. Phase 18–20 — Hệ thống, QA và bàn giao

- Giữ trang hiện hữu nếu đạt; UI version/run/seed/fold/model/policy/scenario filters hoạt động thật, khôngtraintrongfilter hoặchardcodeKPI.
- DB V2 riêng/migration cóversion/rollback; không overwriteDB V1. Reconcile values/provenance, PK/FK/unique/index/transaction vàschema compatibility.
- Missingartifacts/incompatibility/emptyDB/invalidorigin/emptyfilter/loading/error/CSVfulltemplate cótest vàbrowser/runtime evidence với giới hạn rõ.
- Dependency/security/secretpattern/deserialization/path/SQL checks phân scope; no-CVE/pentest/productionclaim khi chưa cóbằng chứng.
- Code+declaredasset bundle clean install/inference/data/simulation/DBrebuild/dashboard/export được kiểm; không yêu cầu Official Testreplay đểcàiđặt. Lock/manifests/launchers chỉ gọi làhoạt động khithựcrun.
- RepoPrivate, khôngvenv/secrets/largeDB/modelbinariesvượtquyền; khôngpush khi chưa được phép. Quyềnredistributionraw/PDF cầnxácminh riêng.
- Luậnvăn/deck/scripts10&15 phút/demo/questions cậpnhật từV2artifacts thật, APA7tạmthời nếuchưamẫu trường; administrative/rehearsal/GVHDapproval vẫn phải xáclập bằng chứng.
