# Lộ trình triển khai V2 sau Phase 13

Ngày 01/12/2026. Các hàng dưới là **kế hoạch chưa thực hiện**. Không tự chuyển phase khi người dùng chưa review gate. Giữ kiến trúc và code tốt củaV1; thay đổi có namespace/manifest riêng, không khởi tạo project mới.

## 1. Phần tái sử dụng và phần cần version hóa

| Lớp | Tái sử dụng V1 | Thay đổi V2 dự kiến |
|---|---|---|
| Data | Loader, audit, rawkey/calendar/domain contracts | Prefix availability, N theo dữ liệu/time/config, metadata/raw/proxy provenance |
| Features | Lag/rolling/scaling/preprocessing reference và tests | Central missing-aware core, store/product aggregates, CV²/occurrence/stockout sequences, feature flags |
| Forecast | Baselines, LGBM/CatBoost libraries, input schema principles | Factories nhận config, trainer theo nested validation, constant fallback, seed-aware write-once registry |
| Inventory | State/engine/oracle, official adapter, submission | Finite feasibility/service/Pareto/group candidates và bộ điều khiển mô phỏng |
| Evaluation | Metrics conventions, experiment tracking concepts | V2 folds/selection cutoffs/support/seed/statistical scope, retrospective labels |
| Database/UI | Schema concepts, repositories,12 pages/services/theme | DB V2 riêng/version/context, service feasibility/Pareto/uncertainty controls, kết quả thực only |
| Academic | V1 thesis/figures/bibliography/60 questions | V2 results/RQ/so sánh có phiên bản, deck vàkịch bản có thời lượng dự kiến pending |

Nguồn kế thừa: source V1 ở tag `v1-freeze-20261201`; thay đổi “dự kiến” chưa được gọi là code đã triển khai.

## 2. Sequencing và gate

| Phase | Công việc ưu tiên | Đầu ra dự kiến | Gate phụ thuộc |
|---|---|---|---|
| 14 | Schema/prefix/missingADI centralcore, raw/mask/weight/impute, segments/feature flags | src/v2/data+features, configs/v2/features, FeatureDictionary, tests/diagnostics | A13review; data contract + future perturbation |
| 15 | YAML effective knobs, constant fallback, training-onlypilot, nestedHPO/OOF/quantile/registry | src/v2/forecasting, configs/v2/models.yaml, scripts/v2/train/evaluate, models/v2, forecastreports | A14; budget freeze trước outer |
| 16 | Sameforecastpolicies, cost/service feasibility, empirical Pareto, ABCXYZcounterfactual | src/v2/optimization, configs/v2/policies.yaml, policyvalidation/Pareto/sensitivity | A15forecastcontracts; engineparity vàinnercausal forecasts |
| 17 | Matchedexperiments, ablation, seed/time blockrobustness, RQanswers | results/v2/experiments, reports/v2/statistical/model/ablation, scientificreport | A16; noouterretuning; Officialposthoc cầnphêduyệt riêng |
| 18 | V2DB/context/data services vàUIcầnthiết, giữ12 pages, What-if/Pareto/service views | dashboardupgrade, DBV2/migrations, manual, actualscreenshots/tests | A17actualartifacts; khôngfakeKPIs |
| 19 | Boundarysecurity/import/registry, path/dependencychecks, assetpackaging, cleanenvironment | QA/security/reproreports, launchers/manifests/quickstart/lock | A18; allCriticalresolved, High containment, runinstall thật |
| 20 | Đồngbộtitle/thesis/V2 results/diagrams/deck/questions/scripts10&15/demo | reports/thesisV2hoặcmụcV2riêng, slides, academicchecklist | A19; quyđịnhtrường/thông tinhànhchính nếu đãcungcấp |

Không gắn ngày hoàn thành hoặc runtime tưởng tượng cho Phase 14–20. Runtime/dung lượng đo ở pilot/actualrun mới là bằng chứng; có thể chia task theo resource budget.

## 3. Ưu tiên xử lý findings

- Trước feature release: P13-003/P13-011 và phần provenance củaP13-010; không đưa ADIv1missing vào V2 vì filename có“v2” làđủ.
- Trước model experiments: P13-001/002/005/008; saupilot quyết định seeds củaP13-009, lưu effective config vàselected params trước outer.
- Trước policy comparison: P13-006/012/010 vàpairedsupport. Service vàPareto không được thêm sauouter rồi giữclaimindependent.
- Trước scientific claims: P13-007/013; táchconfigselection/fit/policyselection cutoffs vàdisclose retrospective.
- Trước software handover: P13-004/014/015/016/017/019. Supported boundary phải áp dụng cảCLI lẫnPython, không giữ một publicbypass V2.
- Trước submission: P13-018, cập nhật V2 title vàbằng chứng thật; không sửa luận vănV1 để trông như có V2trước khi chạy.

## 4. Chiến lược tiết kiệm tài nguyên

Chạy workers 1, threads 2 theo defaultđềxuất, cache causal panels/OOF theohash/config/cutoff vàreuse giữacandidates. HPO shared per family từ reference inner; seeds phụ khônglặp toànsearch nếu protocol chưa yêu cầu. Policyinnerforecasts chỉ cho referencebundle vàuncertainty cầnthiết; forecast-to-inventory dùngfixedpolicy để tránh mọi model×mọi policy×mọi seed×mọi feature.

Pilot trước outer được phép thaybudget cóamendment; không chọnbudget bằngouterperformance. Nếu tài nguyên không đủ, giảm trials/seeds/optionalextensions hoặc báoPARTIAL với phầnđãchạy, khôngcắt SKUhoặcđiềnresults. Không dùng CPUlogical8 để mặc định8 parallelfits trên máy mobile4 cores.

## 5. Handover và rollback

V1 backup `reports/phase13/v1_working_assets_snapshot.zip`, manifest SHA ở baseline_snapshot.json, UIconfig ở baseline_config_addendum/v1_streamlit_config.toml, Git tag giữ code tracked. ZIP là local assetbackup, không đượcpush tự động; venv/caches/oldsandbox không làtài sản nghiên cứubắtbuộc trongbackup.

Muốn kiểmkhôiphục, extract vào thưmục mới tách biệt, soSHA vàdùngcodeởtag; khônggiải nén đè workspaceđanglàm. Phase 13 chưathựchiện full restore/clean retrain từZIP, chỉ CRC/hash vàbyteintegrity. Phase 19 mới chứngminh cleanhandover workflows trongphạm vi côngbố.

Mỗiphase lưu commands, failures, manifest, scope/output vàgateresult. Không mất run cũ khi có lỗi kỹ thuật; sourcefixV2 mới không được sửa checksum/model/resultV1 hoặc coi test đãnhìn làunseen.
