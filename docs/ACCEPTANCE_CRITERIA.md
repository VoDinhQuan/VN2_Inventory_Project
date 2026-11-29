# Tiêu chí nghiệm thu

## Phase 0

- [x] Kiểm kê toàn bộ cây workspace nghiệp vụ và metadata .venv/.git; không đọc secrets hay toàn bộ mã thư viện phụ thuộc.
- [x] Đọc README và ba script tham chiếu; không thực thi benchmark/simulator.
- [x] Có 13 CSV, 3 script, README, 1 PDF; ghi size/SHA-256/schema/khóa/thứ tự trong reports/phase0_audit.json.
- [x] Xác nhận 599 khóa duy nhất, 67 cửa hàng, 297 sản phẩm; history 157 tuần, test thêm 8 tuần bằng header.
- [x] Python/venv/Git, pip check, import 8 thư viện và lock được kiểm tra thực tế.
- [x] Có AGENTS, trạng thái, kế hoạch, thiết kế nghiên cứu, nguồn, gitignore và changelog.
- [x] Chỉ kiểm tra cấu trúc; không tính metric demand test, huấn luyện hay xây dashboard.
- [x] Báo cáo thiếu tài liệu, giả định và hướng dẫn kiểm tra.

## Phase 1 — Đã kiểm chứng

- [x] Đọc lại nguồn VN2 và checksum khớp Phase 0.
- [x] Audit đủ 13 CSV về schema, dtype, encoding, missing, khóa, duplicate, numeric domain, cờ và calendar.
- [x] Đối chiếu snapshot, template, hierarchy; tách zero với missing; không impute hoặc xóa outlier.
- [x] Loader portable, historical/test API riêng; không phân tích nhu cầu test để chọn mô hình.
- [x] Long 94.043 hàng, đủ 599 cặp, join theo khóa/thời gian, xuất CSV/Parquet.
- [x] Dictionary, quality report, notebook và bảng thống kê có provenance.
- [x] 31 pytest pass, 11 audit checks đạt, 5 notebook code cells chạy thành công.

## Phase 2 — Đã kiểm chứng

- [x] Đọc/phân tích tất cả hàm official simulator, benchmark, replay và quy tắc thời gian.
- [x] Original benchmark chạy trong bản copy tạm: score4.334,0 EUR/setup913,8 EUR; official CLI scorer cũng xác nhận đơn exporter.
- [x] Engine độc lập, config cost/lead time/review, pipeline theo tuần nhận tuyệt đối, no backlog.
- [x] Policy interface chỉ cung cấp dữ liệu as-of và state copy; explicit opt-in official adapter.
- [x] Full parity47920ô,0mismatch; quantityexact/costabs1e−9, so tổng chưa round; có chi tiết SKU/tuần.
- [x] Test tính tay nhiều tuần, conservation/leadtime/review/zero/invalid orders/submission roundtrip; toàn bộ70testspass.
- [x] Source/data gốc bất biến theo hash, không tối ưu policy/model từ test; tài liệu và báo cáo đã cập nhật.

## Phase 3 — Đã kiểm chứng

- [x] Input historical được kiểm tra hash với Data Audit; cutoff≤08/04/2024, không dùng test/benchmark để tính EDA.
- [x] Đủ descriptive, distribution, weekly/store/product/hierarchy, top/bottom, zero/stockout/missing, trend/seasonality/ACF, intermittency/ADI/CV²/XYZ/volumeABC/outlier.
- [x]32bảng và16hìnhPNG/SVG có tiêu đề, đơn vị, chú thích, nhận xét và hàm ý tiếng Việt; số liệu tính trực tiếp từ dataset.
- [x]599cặp được bảo toàn, tổng từng dimension/nhóm nhất quán; không impute hoặc loại outlier.
- [x] Segmentation modeling fit theo training cutoff; labels full-history descriptive-only, có tests future perturbation/ties/boundaries/missing/zero.
- [x] Hai notebook chạy15code cells; toàn bộ92tests pass/0fail/0skip; artifacts/provenance/status đã cập nhật.

## Phase 4 — Đã kiểm chứng

- [x] Raw sales bảo toàn, cờ nullable, zero/missing/suspected censoring tách biệt.
- [x] Bốn handling methods và cấu hình ablation; historical donor chỉ từ tuần trước đã biết, không phục hồi cầu thật được xác minh.
- [x] Features/scaling theo origin; targetH1–H3 không vượt cutoff; training/inference input cùng builder.
- [x] Future perturbation đủ4methods và thiếu cờ mới; smoke599cặp; full107testspass.
- [x] Feature Dictionary, methodology, provenance và status; chưa train/chọn model, dừng trước Phase5.

## Phase 5 — Đã kiểm chứng

- [x] Protocol117/40chốt trước chạy;38balanced rolling origins/H1–H3, không sử dụng official test selection.
- [x] Naive/MA4/13/26/Seasonal52/Croston/SBA/fixed ETS(A,N,N), forecasts thật không âm.
- [x]546.288OOF và metrics theohorizon/store/product/pattern/origin, MASE scale/pattern chỉ train.
- [x] Common simulated warm-up26tuần, fixed policy đánh giá40tuần validation và paths/cost riêng.
- [x]121tests pass; expected tính tay/all-zero/denominator/leakage và provenance checks; báo cáo/status cập nhật.

## Phase 6 — Đã kiểm chứng

- [x] DirectglobalLightGBM/CatBoost/quantile,H1–H3;categoricalschemafittrainvàearlystoppingchronological.
- [x] Optuna2trials/family trêninnerrolling117tuần,seed/config/budgetkhóa;raw/mask vàscalingablation.
- [x]751.146OOFrowsđủ599SKU,metrics/crossing/calibration/residual/importance/nativeSHAP/27figures và165bundles.
- [x]129tests pass,temporal alignment/source/artifacthashesđạt;modelcards/kếtquảthật/statuscậpnhật.
- [x] BáocáoLightGBMchưavượtSBA,CatBoostMAEthắngnhẹnhưngH3thua;khôngtuneOfficialTest.

## Phase 7 — Đã kiểm chứng (chính sách cơ bản)

- [x]6families/22candidates; protocol chốt trước chạy, tuning/evaluation lịch sử tách riêng, selection hash khóa trước evaluation.
- [x] Pipeline-aware position/projection, no backlog, uncertainty target và integer nonnegative orders; benchmark native chỉ past history.
- [x] Common warm-up/initial/demand cho599SKU, đủcost/service/SKU/patternmetrics và decision explanations/trade-offplots.
- [x]139fulltests pass,10targeted latest pass;335.440states/301.896explanations và integrity hashes/conservation/alignment verified.
- [x] Báo trade-off cost−0,654%/fill−6,0868điểm%, không claimglobaloptimum; dừng trước OfficialTest cho policy mới.
- MonteCarlooptional chưa triển khai, jointscenario/convergence là công việc riêng được ghi rõ trong methodology.

## Phase 8 — Đã kiểm chứng

- [x] Preflight 142 tests pass, leakage/feature checks và artifact/selection integrity; snapshot commit/config/seed/checksums/metric protocol đóng băng trước replay.
- [x] 16 experiments chạy thật, đủ 599 cặp, 96 orders ghi trước reveal, chỉ đặt Week 1–6 và score Week 3–8; 16 simulator parity pass.
- [x] Bảng comparison/policy/week/horizon, forecast/quantile/inventory artifacts, SKU distribution/failure cases, 9 figures và manifest/journal xuất đầy đủ.
- [x] Ablation chung điều kiện, 5 historical stability blocks; cost sensitivity cố định orders và lead-time historical scenarios có warm-up phù hợp; không bootstrap sai độc lập.
- [x] Báo trade-off Croston cost giảm 7,4204%/fill giảm 9,4618 điểm %, ML tốt nhất vẫn thua Croston; không retune test/global optimum claim hoặc bịa Monte Carlo.
- [x] Technical rerun được giữ/công khai, 54 primary order files không đổi; final hash/integrity checks đạt, báo cáo/status/changelog cập nhật. Dừng trước Phase 9.

## Phase 9 — Đã kiểm chứng

- [x] SRS có bài toán/stakeholders/actors/BR/FR/NFR/business rules/traceability; 7 use cases đủ main/alternative/error/postconditions.
- [x] 9 Mermaid sources/preview: use case/activity/sequence/DFD/architecture/ERD; logical/physical schema bám 22 STRICT tables/3 views và PRAGMA inventory thật.
- [x] SQLite init/version/hash/FK/unique/index/checks, atomic/idempotent import, as-of/test opt-in và read-only repositories triển khai thật; không auth/ERP/dashboard giả.
- [x] Import verified observations và 35 experiment runs, 1.502.292 forecasts; source initial/raw/generated/OOF/final tách rõ; đầy đủ run/model/policy và forecast/fit/flags dates.
- [x] 160 full tests pass/3 legacy warnings; independent integrity/FK/checksums/96 orders/pipeline đạt, 512 metrics recomputed khớp, dữ liệu nguồn không đổi.
- [x] Báo cáo/status/changelog cập nhật; không replay/tune OfficialTest; dừng trước Phase 10. Mermaid renderer riêng chưa chạy, không giả đã xuất PNG/SVG.

## Phase 10 — Đã kiểm chứng

- [x]12trang tiếng Việt, native navy/white/gray/green theme, Plotly, sidebar/shared filters/persisted scopes, KPI unit/help, loading/empty/error states.
- [x] Data/models/results thật; cache/read-only query services và frozen inference riêng UI, không fit trên filter, không fake/random metrics hoặc giả stock realtime.
- [x] Forecast H1–H3/actual/q khi có/metric/importance; as-of inventory/order trace khớp saved orders, full599templateCSV dưới subsetfilter; 8experiments×2origins paritytests.
- [x] What-if controls và finitecandidategrid chạy lịch sử thật, warm-up/leadtime phù hợp; exports scope riêng, không retuneofficial/globaloptimum claim.
- [x]203fulltests pass/3legacywarnings, mypy25files; real-server28checks/6downloads, Chrome12desktop+mobileoverview/13screenshots, no app errors; raw/model/DB hashes unchanged.
- [x] USER_MANUAL/PHASE10_REPORT/status/changelog cập nhật, testserverAgentAPI dừng và không bật mặc định; dừng trước Phase11. Chưa exhaustive mobile/browser/a11y/load/HA testing.

## Phase 11 — Đã thực hiện trong phạm vi kiểm chứng

- [x] Kế hoạch, Git/raw/model/DB/artifact baseline và review25lĩnh vực; severity/impact/fix/remaining limits có evidence, không mặc định code cũ đúng.
- [x] Full218tests/0fail/0skip ở venv dự án và cleanvenv,15regressions mới; mypy28sources, realStreamlit28interactions/6downloads, error/empty states thật.
- [x] 165bundle training eligibility,1.297.434OOF/192metricchecks,36pinball/calibrationchecks,599pairs và cutoff/horizon/futureperturbation được kiểm lại.
- [x] Official parity cùng16bộ đơn cũ,khôngnewdecisions; DBintegrity/FK/value/artifact/818metricchecks và supportedCLIreuse đạt; immutable hashes khớp.
- [x] CleanWindowsvenv chạy data/baseline/train/evaluate thật,diff0/params khớp,giới hạn suppliedassetbundle được công khai. Không tuyên bố fullOfficialTest/crossplatform/notebookkernel/browservisual rerun.
- [x] README/reproducibility/knownlimitations và3báocáoQA, runner non-destructive/status/changelog hoàn tất. Legacy knobs/missingADIv1/constantCatBoost/prior test exposure vẫn ghi rõ.

## Phase 12 — Bản thảo đã hoàn thành, nộp trường chưa nghiệm thu

- [x] 7 chương riêng/bản gộp/front matter/glossary, liên kết RQ–evidence–conclusions; phân biệt reference/reproduction/contributions và chưa có kết quả.
- [x] APA7/BibTeX tạm thời,13nguồn xác minh;4DOI metadata từCrossref,không bịa tácgiả/citation/score. Mẫu trường và thông tin cá nhân ghi CHƯA CUNG CẤP.
- [x] 22bảng/20hình-sơ đồ được đánh số/nguồn;12bảng định lượng đốisoát value/support,10PNG byte-identical và10Mermaid source chỉnh sửa được.
- [x] 72facts/135bindings,independent ledger/percent/rounding/caption/link/citation/protocol checks;12/12nhóm verification đạt,hash raw/model/DB/results/frozenrun không đổi.
- [x] 60câu hỏi–trả lời,algorithmguide,demo,12slideoutline,scriptplanned15phút/contributions/checklist;chưa đo thời gian nói thật.
- [x] Báo cáo mức hoàn thành/việc thiếu và status/changelog;không chạy lại model/Official decisions hoặc giả218testsPhase11 thànhtestsPhase12.
- [ ] Có mẫu trường/rubric/thôngtin hành chính/tên đề tài chốt,GVHDduyệt,quyđịnh tríchdẫn/côngcụ hỗtrợ vàquyềnphânphốibộ tài sản.
- [ ] DàntrangDOCX/LaTeX/PDF,theosốtrang/template trường;dựngdeckthật,rehearsal,kiểm máy demo vàxácnhậnđủđiềukiệnnộp/bảovệ.
