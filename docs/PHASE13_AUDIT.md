# Phase 13 — Independent Project Audit

Ngày 01/12/2026. Đây là audit V1 và thiết kế V2, không thực hiện Phase 14–20. Tên đề tài chính xác theo master prompt mới được ghi trong V2_RESEARCH_PLAN; V1 thesis giữ nguyên như bằng chứng lịch sử.

## 1. Kết luận điều hành

Audit có **19 findings:0 Critical được xác minh,6 High,10 Medium,3 Low**. Các con số được phân loại theo mức rủi ro/scope, không coi research gap là sai số tính toán V1. Full suite hiện có **218 tests, 0 failures, 0 errors, 0 skips**, 3 warnings; fresh QA tổng 368.92 giây.

Không phát hiện bằng chứng làm sai canonical V1 cost/keys/cutoffs trong các kiểm tra đã chạy. Không dùng test pass để chứng minh không có mọi defect, không xem snapshot/hash là chứng thực upstream và không gọi Official Test đã quan sát là unseen. Các High được containment và giao gate V2, chưa được sửa thuật toán trong Phase 13.

## 2. Phiên bản, snapshot và tài nguyên

V1: `4083d592b0efb1a8741c2831eaef6be66b7e1a00` từ main; tag `v1-freeze-20261201`; nhánh phát triển `v2/phase13-independent-audit`. Commit 4083 bổ sung reference/notebooks/reports và.gitignore; core src/scripts/config/tests/dashboard/database/docs không đổi so 68bdf2fb.

Snapshot working bytes **1051 files**, archive **114.18 MiB**, capture **25.58 s**, CRC pass; SHA `eb84a7676197c9f62e6a52067b7c5f2318294e8b64668bcf34e077350ed3b195`. File/sha/size/trackedness trong baseline_snapshot.json. `.streamlit/config.toml` bổ sung checksum và bản copy riêng tại baseline_config_addendum.json/v1_streamlit_config.toml, đồng thời recoverable từ Git tag.

Backup có raw/processed/models/results/DB/source/config/docs/evidence, loại venv/caches/old QA sandbox. Chưa chạy full restore/clean retrain từ ZIP trong Phase 13. Backup chỉ cục bộ/ignored, không push. Repo Private được GitHub connector xác nhận; không khẳng định remote đã đủ mọi asset hoặc đã có quyền phân phối.

Máy: Intel i7-8550U,4 cores/8 threads,16 GiB RAM danh nghĩa; capture OS~15,85 GiB visible/~7 GiB free, disk~51,6 GiB free. Không đo tốc độ pilot V2. Đề xuất workers 1/threads 2 và training-only profile trước chốt budget, không 8 parallelfits vì8 logicalCPU.

## 3. Kết quả kiểm tra thực tế

| Phép kiểm | Kết quả |
|---|---|
| dependencies | passed |
| provenance | passed |
| research | passed |
| parity | passed |
| database | passed |
| security | passed |
| types | passed |
| pytest | passed |
| dashboard | passed |
| v1_byte_integrity | passed |

Data Audit13CSV: 94043 observations, 599 pairs, 67 stores, 297 products, 157 weeks;11 checks pass. Missing source 0, zero 40614, False 10517, zero+True 30097. Output mới trong reports/phase13/data_audit và processed, không ghi đè data/processed.

OOF546.288baseline+751.146ML/quantile,165 bundle eligibility,192 metric checks, max diff 0; all 599keys/origin/H. Same-order parity16 sets×47.920 cells,0 mismatch. DB integrity ok/FK 0,372artifact hashes/818 metric provenance, forecasts/raw/pipeline/costs khớp nguồn. Dashboard28 interactions/6 downloads và12 pages AppTest đạt; không kiểm lại browser visual/responsive độc lập trong Phase 13.

Thesis read-only check:12 tables/135 bindings,7 chapters/60 questions. Phase 11clean venv retrain làevidence cũ cóhash, không phải rerunPhase13. Notebook3 files/20code cells được schema/syntaxparse, khôngexecute kernel lại. Secret pattern scan/pip check khácCVE audit/pentest; chưa cóchứng nhậnproduction.

### Xác minh số V1 — không là mục tiêu V2

| EXP | Phương pháp | Cost EUR | Fill rate % |
|---|---|---:|---:|
| EXP01 | official | 4334.0 | 89.7490 |
| EXP03 | croston | 4012.4 | 80.2872 |
| EXP06S | lightgbm_mask_scale1 | 4065.0 | 78.2712 |

Nguồn: frozen comparison.csv và fresh same-order parity/reconciliation. Croston giảm cost nhưngfill thấp hơn benchmark; ML không bịbuộc thắng, không tuneV2 đểmatch bất kỳsốV1nào.

## 4. Coverage25 nhóm

| # | Nhóm | Đánh giá trong scope | Findings |
|---:|---|---|---|
| 1 | Data Integrity | PASS | — |
| 2 | Data Leakage | PASS trong checks | P13-007 |
| 3 | Temporal Validation | PASS canonical/PARTIAL V2 | P13-007, P13-013 |
| 4 | Target Alignment | PASS | — |
| 5 | Missing Values | PARTIAL contract | P13-003 |
| 6 | Stockout Censoring | PARTIAL research | P13-010 |
| 7 | Feature Engineering | PARTIAL extensibility | P13-003, P13-011 |
| 8 | Model Training | PARTIAL generic inputs | P13-001, P13-002 |
| 9 | Hyperparameter Optimization | PARTIAL pilot | P13-001, P13-008, P13-009 |
| 10 | Forecast Evaluation | PASS scoped | P13-012, P13-013 |
| 11 | Inventory Simulator | PASS canonical | — |
| 12 | Lead Time | PASS testedcases | — |
| 13 | Inventory Policies | PARTIAL V2 objective | P13-006, P13-012 |
| 14 | Official Benchmark | PASS saved-order score | — |
| 15 | Official Test | LIMITED independence | P13-007 |
| 16 | Experiment Tracking | PARTIAL boundaries | P13-004, P13-005, P13-019 |
| 17 | Reproducibility | PARTIAL release | P13-014 |
| 18 | Database Integrity | PASS currentDB | P13-004 |
| 19 | Dashboard | PASS runtime scope | P13-017 |
| 20 | Security | PARTIAL scope | P13-015, P13-016 |
| 21 | Software Architecture | PARTIAL debt | P13-004, P13-017 |
| 22 | Code Maintainability | PARTIAL | P13-001, P13-011, P13-017 |
| 23 | Unit and Integration Testing | PASS current suite | — |
| 24 | Research Methodology | PARTIAL generalization | P13-006, P13-007, P13-008, P13-009, P13-013 |
| 25 | Thesis and Defense | PARTIAL submission | P13-018 |

Evidencechi tiết trongcoverage_matrix.json; PASS scoped không làgiấyphép triển khaiV2/production.

## 5. Finding register

### P13-001 — High — YAML không điều khiển đầy đủ estimator/training

- Loại: `configuration_contract`; trạng thái: `open_contained`; owner Phase 15.
- Vị trí: `src/models/catboost_model.py:7`; SHA `45a1e4da73523b16921fa9e7faed24205b2023697e80b7569dcbfe6d8626a88d`.
- Source anchor: `return CatBoostRegressor(iterations=trees,loss_function='RMSE',random_seed=2026,`.
- Bằng chứng: Estimator seed/thread/trees và early-stop/loop origins có giá trị cố định. scripts/train_models.py có sampler seed=config[seed], nên seed YAML tác động sampler nhưng không đồng nhất seed estimator. contract_probes.json xác nhận guard từ chối seed 123.
- Tái hiện: Đọc model factories, model_training.py và train_models.py; chạy inspect_v1.py để kiểm guard. Không chạy trainer V1 với YAML thay đổi vào output gốc.
- Ảnh hưởng: Metadata config có thể khác hành vi nếu gọi direct legacy runner với knobs khác canonical; không ảnh hưởng V1 canonical đã khớp.
- Phương án sửa: Trainer/model factories V2 nhận cấu hình validated; tách sampler_seed/model_seed; fail unknown/unused knobs và lưu effective config.
- Nghiệm thu: Đổi seed/trees/threads/earlystop/origins trong fixture V2 làm thay effective model/fit log; registry lưu giá trị thực, canonical V1 hashes giữ nguyên.
- Containment hiện tại: Phase 11 guard canonical và sandbox; Phase 13 chỉ audit, không dùng direct trainer cho V2.

### P13-002 — Medium — CatBoost constant target chưa có fallback

- Loại: `input_contract`; trạng thái: `open_contained`; owner Phase 15.
- Vị trí: `src/model_training.py:21`; SHA `9092c29e3b4f4ad237d51731690c7e66f00eb6f5a4784a5e7111d88e1aace6a5`.
- Source anchor: `model.fit(x,early.target_scaled,sample_weight=early.sample_weight,eval_set=[(x,early.target_scaled),(v,valid.target_scaled)],`.
- Bằng chứng: contract_probes.json: CatBoostError All train targets are equal từ frozen fit_model trên synthetic all-zero pool; full current dataset không constant.
- Tái hiện: .venv/Scripts/python.exe -X utf8 reports/phase13/inspect_v1.py
- Ảnh hưởng: Nguồn toàn hằng hoặc inner early split toàn hằng có thể dừng training; khác với một SKUzero trong portfolio nhiều mức.
- Phương án sửa: Constant-model fallback V2 có metadata/reason; xử lý riêng full-train constant, early-subset constant và train quá ngắn.
- Nghiệm thu: Test zero và constantpositive pool; early train constant/full train variable; forecast hữu hạn không âm, không bỏ SKU, fallback không đọc future.
- Containment hiện tại: Giới hạn dữ liệu hỗ trợ đã công khai; fixtures/probe không thay dữ liệu VN2.

### P13-003 — Medium — ADI V1 không nhất quán khi raw history thiếu

- Loại: `feature_contract`; trạng thái: `open_contained`; owner Phase 14.
- Vị trí: `src/forecasting.py:30`; SHA `6f4cb12f440921ad06cf4860fbb798989e997e43762e8b20957c81b71e2bf0b0`.
- Source anchor: `out['adi_asof']=(np.arange(len(raw))+1)/raw.gt(0).cumsum().replace(0,np.nan)`.
- Bằng chứng: Probe hiện tại v1 ADI=1.8 trong khi Phase 4 reference=NaN; feature_panel_v2.py sửa riêng nhưng runner V1 vẫn import v1. Data Audit thực không có missing.
- Tái hiện: inspect_v1.py missing_adi; tests/test_qa_regressions.py missing_adi cases.
- Ảnh hưởng: Không dùng frozen v1 cho nguồn có missing mà không xử lý contract; chưa có ảnh hưởng score V1 complete-data.
- Phương án sửa: Dùng chung missing-aware causal feature core trong namespace V2, bảo toàn raw missing; chọn rõ T/Npositive và undefined semantics.
- Nghiệm thu: V2 train/inference khớp với reference trên missing/short/allzero; future perturbation/scaling unchanged trước cutoff; complete-data regression.
- Containment hiện tại: Versioned patch/test đã có; chưa thay model hoặc source frozen.

### P13-004 — High — Public legacy importer có thể bỏ qua guard mới

- Loại: `provenance_boundary`; trạng thái: `open_contained`; owner Phase 19.
- Vị trí: `src/repositories/importer.py:60`; SHA `350ff01763bc597efd10b1364157ed0659ef08da39f703fd639194e1920b5568`.
- Source anchor: `def _journal(run: Path) -> dict[int,dict]:`.
- Bằng chứng: Fresh probe: valid hash-chain với 8 empty order maps được legacy _journal chấp nhận; strict_journal từ chối. Idempotence legacy không phải full value reconciliation; safe CLI gọi validated_import.
- Tái hiện: inspect_v1.py empty_order_journal; test_count_preserving_database_edit_is_rejected trong test_qa_regressions.py.
- Ảnh hưởng: Gọi trực tiếp helper/importer cũ có thể chấp nhận thiếu evidence hoặc count-preserving tamper. Canonical 96đơn thật vẫn đủ và được kiểm lại.
- Phương án sửa: Một import boundary V2 bắt buộc validate ở cả CLI/Python; deprecate/bọc public legacy API trong V2, unique experiment/run IDs.
- Nghiệm thu: Reject missing/extra orders, dates sai, chain sai và same-count value edits qua mọi API V2; transaction rollback và strict completion tests.
- Containment hiện tại: Supported scripts/import_results.py dùng validated_import; V1 helper giữ nguyên vì provenance.

### P13-005 — High — Một số runner/registry ghi output cố định, có thể đè evidence

- Loại: `artifact_safety`; trạng thái: `open_contained`; owner Phase 15.
- Vị trí: `src/model_registry.py:9`; SHA `060617fe65b3e73042ba24a9f9abeb53786ef1a0118b914b0a8a6834273c4974`.
- Source anchor: `joblib.dump(bundle,path)`.
- Bằng chứng: save_bundle dùng joblib.dump không refuse existing. train_models.py ghi models/phase6 và results/forecasting; optimize_policies.py ghi results/policy_validation cố định.
- Tái hiện: Đọc save_bundle và các output=ROOT/... trong legacy scripts; không chạy lệnh ghi đè để chứng minh.
- Ảnh hưởng: Chạy lại direct legacy pipeline có thể phá artifacts đã khóa trước khi hash checker phát hiện.
- Phương án sửa: V2 dùng run_id/path riêng, write-once manifest và atomic save; explicit overwrite chỉ cho sandbox mới, guard chặn domainV1.
- Nghiệm thu: Ghi cùng run_id lần2 bị từ chối; crash không để bundle nửa file; tests chứng minh V1/source/result hashes không đổi.
- Containment hiện tại: Local tag + ZIP snapshot V1; Phase 13 không gọi legacy train/optimization writers, mọi output audit riêng.

### P13-006 — High — V1 tối thiểu cost, chưa có ràng buộc mức phục vụ

- Loại: `v2_research_gap`; trạng thái: `open_contained`; owner Phase 16.
- Vị trí: `src/optimization.py:26`; SHA `ec7bc927b15945c270831f1d74679e00b5d1f68017a43b4d76bae494b097b920`.
- Source anchor: `return table.sort_values(['total_cost','candidate_id'],kind='stable').groupby('family',sort=True).head(1).sort_values('family')`.
- Bằng chứng: select_candidates chỉ xếp total_cost; comparison.csv V1 xác nhận Croston cost4012.4/fill80.2872% so benchmark4334/fill89.7490%. Đây là V1 trade-off đúng mục tiêu, không lỗi công thức.
- Tái hiện: Đọc select_candidates và cost/fill rows EXP01/EXP03 trong frozen comparison.csv.
- Ảnh hưởng: Chưa trả lời được bài toán V2 cost với FillRate>=target; không được gọi giảm cost là cải thiện dịch vụ.
- Phương án sửa: Finite candidate feasibility theo inner observed demand, service targets80/85/90/95%, empirical Pareto và violation ở outer.
- Nghiệm thu: Không feasible phải báo đúng, không hạ target; outer actualfill/violation/cost và inner feasibility tách riêng, cùng initial/demand/pipeline.
- Containment hiện tại: V1 report đã công khai service giảm; không dùng test cũ để chọn target hoặc V2 policy.

### P13-007 — High — Official Test đã được quan sát; V2 không có unseen external test

- Loại: `external_validity`; trạng thái: `open_contained`; owner Phase 17.
- Vị trí: `docs/EXPERIMENT_RESULTS.md:13`; SHA `03a7c5a194c539be01f04ccbb7c2145811daa4a3397c4c5bf50c8e5cdd893d56`.
- Source anchor: `**Công khai lần sửa kỹ thuật:** run `20261127T195213_368dcc4b` bị dừng sau khi reveal Week 1–3, có một phần đơn Week 4. Nhánh quantile EXP08N chưa che cờ mới dù point branch đã che. Chưa tạo/xem bảng score khi phát hiện. Sửa route/cache, thêm regression test, chạy preflight rồi tạo commit/manifest mới; không đổi model hoặc hyperparameters. Giữ nguyên run cũ. Đối chiếu 54 file đơn primary đã ghi (ngoại trừ EXP08N): tất cả giống run mới; checksum model và config giống nhau. Xem [technical_correction_audit.json](../results/official_test/20261127T195727_7863611b/technical_correction_audit.json). Do lần chạy dở này và audit/benchmark/parity các phase trước đã tiếp xúc dữ liệu test, **không gọi lần chạy cuối là một kiểm thử chưa từng phơi lộ hoàn toàn**. Không có lựa chọn mô hình dựa trên test.`.
- Bằng chứng: Benchmark/parity trước Phase 8 và abortedrun195213 đã tiếp xúc test; completedrun195727 công khai technicalcorrection. Historical157 tuần cũng đã được EDA/validation.
- Tái hiện: Đọc disclosure và correctionaudit; verify_completed kiểm manifest/journal, không chứng minh lịch sử chưa thấy dữ liệu.
- Ảnh hưởng: Không thể tune V2 rồi gọi cùng Official Test là kiểm thử độc lập; historicalwalk-forward là retrospective.
- Phương án sửa: Lock V2 temporal protocol, blacklist official demand/flags khỏi selection; chỉ external data mới hợp lệ mới cho independent validation.
- Nghiệm thu: Selection logs chỉ historical inner; mọi replay V2 Official Test cần phạm vi được phê duyệt riêng/post-hoc label; không claim unseen.
- Containment hiện tại: Giữ nguyên V1 results/abortedrun; Phase 13 parity chỉ cùng đơn cũ, không tạo decisions hoặc V2 selection.

### P13-008 — Medium — HPO V1 chỉ hai COMPLETE trials mỗi family

- Loại: `hpo_budget`; trạng thái: `open_contained`; owner Phase 15.
- Vị trí: `configs/models/experiment.yaml:3`; SHA `9d546baa5ef9e9a18c7d092731a2b91692fb62d578e08b14bad44006646007bb`.
- Source anchor: `trials_per_family: 2`.
- Bằng chứng: Fresh checks/research.json và OptunaCSV xác nhận2COMPLETE/family; selected params tái lập được nhưng search rất nhỏ.
- Tái hiện: Đọc OptunaCSV/study config; không suy convergence từ hai hàng.
- Ảnh hưởng: Không biết ML đã được tuning đủ hay không; so hiệu quả bị giới hạn budget và sharedparams variants.
- Phương án sửa: Training-only pilot5 trials, profile trước main budget; actual trials/timeouts/pruning phải được ghi, không full Cartesian.
- Nghiệm thu: Budget amendment khóa trước outer, actualcomplete/pruned/failed vàwallclock được xuất; cùng temporal support.
- Containment hiện tại: V1 cards gọi pilot, không nhận tối ưu hay buộc ML phải thắng.

### P13-009 — Medium — Thực nghiệm chính chỉ một seed

- Loại: `robustness_gap`; trạng thái: `open_contained`; owner Phase 17.
- Vị trí: `configs/experiments/final.yaml:1`; SHA `714879048e7836bd171cad16efad24e258a56deb8cebb92578dd7bae8a55ba15`.
- Source anchor: `seed: 2026`.
- Bằng chứng: Frozen config dùng2026; không có3–5seed main outcomes. Reproducibility seed cố định khác với robustness nhiều seed.
- Tái hiện: Đối chiếu config/manifest/model metadata và results tree.
- Ảnh hưởng: Chưa định lượng độ nhạy randomness; không xem lặp cùngseed là bằng chứng phân phối hiệu quả.
- Phương án sửa: V2 đề xuất3model seeds cố định nếu training-only profile cho phép; HPO base seed và estimator seeds tách biệt.
- Nghiệm thu: Seed budget được lock trước outer, bảng paired metrics theo seed/fold; nếu giảm budget báo đúng và không bịa replicate.
- Containment hiện tại: Mộtseed được khai báo; không giả multi-seed evidence.

### P13-010 — Medium — Weighting/imputation và feature groups chưa so đầy đủ

- Loại: `ablation_gap`; trạng thái: `open_contained`; owner Phase 14.
- Vị trí: `configs/models/experiment.yaml:12`; SHA `9d546baa5ef9e9a18c7d092731a2b91692fb62d578e08b14bad44006646007bb`.
- Source anchor: `methods: [raw, mask]`.
- Bằng chứng: stockout_handler hỗ trợ4methods nhưng trainer config chỉ raw/mask; Basic/Stockout/Hierarchy/Scaling/Full chưa có controlled V2 experiment matrix.
- Tái hiện: Đọc config, stockout_handler.py, results/forecasting model IDs và official_ablation.csv.
- Ảnh hưởng: Không đủ bằng chứng kết luận các phương pháp đã có code đều cải thiện; raw vẫn có stockout features.
- Phương án sửa: Bổ sung V2 controlled comparisons cùng raw targets/support, feature-set IDs vàparams/cadence thống nhất.
- Nghiệm thu: Cả4methods cóOOF provenance, proxy không làm ground truth; ablation mộtthànhphần có matchedkeys và pendingifnotrun.
- Containment hiện tại: V1 thesis phân biệt implementation/tests với thí nghiệm đã chạy.

### P13-011 — Medium — Training/evaluator gắn cứng lịch và kích thước VN2

- Loại: `portability_contract`; trạng thái: `open_contained`; owner Phase 14.
- Vị trí: `scripts/train_models.py:33`; SHA `ebbdf563a16c8c7783532904435bb7ceef100a4aa00d78f21e2edbff77f8ffc3`.
- Source anchor: `allowed_dates=[dates[i] for i in range(52,157,4)]`.
- Bằng chứng: Có range116..154, counts599×38×3 và evaluator boundaries116/136. Loader/dashboard phần lớn dùng keys thực; canonical constants/tests không đồng nghĩa hardcoded KPI.
- Tái hiện: rg trên train_models.py, optimization.py và qa.py; đọc config lịch.
- Ảnh hưởng: Subset/shorter portfolio hoặc timeline mới có thể fail/lệch manifest; V1 canonical đúng.
- Phương án sửa: V2 derive N/date grid/folds từ audited dataset + config; giữ officialrules constants trong adapter riêng.
- Nghiệm thu: Test3 pairs/shortcalendar/gaps với outcomes rõ, không phụ thuộc599/157; canonical V1 parity vẫn giữ.
- Containment hiện tại: Chỉ công bố scope599 pairs/157 weeks cho V1; không gọi pipeline general-purpose.

### P13-012 — Medium — Quantile ordering không bảo đảm calibration hoặc joint scenarios

- Loại: `probabilistic_gap`; trạng thái: `open_contained`; owner Phase 15.
- Vị trí: `src/models/quantile_model.py:5`; SHA `f60f473a9dcb3b12746827a7c11f277c432d458eac1292d86090f2d6fdb311a7`.
- Source anchor: `def rearrange(predictions: np.ndarray) -> tuple[np.ndarray,int]:`.
- Bằng chứng: V1 lưu raw/rearranged và calibration CSV; crossing được sửa bằng sorting, chưa có joint predictive distribution cho MonteCarlo.
- Tái hiện: Đối chiếu quantile_calibration.csv và rearrange; không giả Q90 là FillRate90%.
- Ảnh hưởng: Safety/quantile buffer là heuristic; chưa đủ để bảo đảm service hoặc phát sinh scenarios phụ thuộc hợp lệ.
- Phương án sửa: V2 báo pinball/coverage/intervalwidth theoH; calibration nếu có phải fit inner; MC giữ optional nếu chưa jointscenario/convergenceproof.
- Nghiệm thu: Crossing0 sau hậu xử lý nhưng vẫn xuất raw stats; calibration không dùng outer; service đo trongsimulator thực.
- Containment hiện tại: V1 disclosure hybrid/halfwidth/MCchưa làm được giữ.

### P13-013 — Medium — Chưa có inference xử lý phụ thuộc đủ để claim significance

- Loại: `statistical_gap`; trạng thái: `open_contained`; owner Phase 17.
- Vị trí: `docs/EXPERIMENT_RESULTS.md:262`; SHA `03a7c5a194c539be01f04ccbb7c2145811daa4a3397c4c5bf50c8e5cdd893d56`.
- Source anchor: `8 tuần test ngắn, chỉ 6 tuần score, một seed, finite candidate grid, ML budget nhỏ, quan sát sales có censoring, không biết true lost demand ngoài giả định simulator. Chưa có Monte Carlo, không xác lập global optimum, không có chứng minh significance hoặc thắng mọi SKU. Có prior test exposure/technical rerun đã công khai. Chi phí tốt nhất đi kèm service thấp hơn benchmark; không đề xuất triển khai thực tế chỉ từ score. Đã hoàn tất Phase 8 và dừng, không tạo dashboard hay chuyển Phase 9.`.
- Bằng chứng: Horizon/origin/SKU lặp/phụ thuộc; V1 có descriptive rollingstability, không CI/p-value độc lập. Historicalpanels đã quan sát.
- Tái hiện: Đọc OOF keys, stability_summary.csv và limitations của final report.
- Ảnh hưởng: Không được coi1.297.434 rows là iid sample size hoặc sốfold nhỏ là nhiều replicate độc lập.
- Phương án sửa: Paired differences theo time block/seed; nếu có bootstrap phải đồng bộpanel/time/horizons, kiểm đủblock và điều kiện; descriptive primary.
- Nghiệm thu: Nblocks/norigins/overlap vàCI scope rõ; không giả p-value khi dữ liệu/giả định không đủ.
- Containment hiện tại: V1 không claim superiority thống kê; Phase 13 không tạo significance mới.

### P13-014 — High — Bare clone còn thiếu models/results/database

- Loại: `release_reproducibility`; trạng thái: `open_contained`; owner Phase 19.
- Vị trí: `.gitignore:31`; SHA `828afaeabb592899afa3fb0b83fbd9222c9d8e233779d7e25f72243a0ef18ae8`.
- Source anchor: `/models/`.
- Bằng chứng: Baseline snapshot:165model files/304result files không tracked; DBbinary không tracked. User commit4083 đã track reference18 files và3notebooks, nên không lặp mô tả cũ rằng toàn reference ngoàiGit.
- Tái hiện: So git ls-files với baseline_snapshot.files.git_tracked; README yêu cầu supplied asset bundle.
- Ảnh hưởng: Clone code không tự đủ để app/inference/frozen audit chạy; chưa có handover asset package có cài đặt+verify thống nhất.
- Phương án sửa: Phase 19 private assetmanifest/bundle/download instructions và rebuilt DB riêng; không commit largeDB/binaries hoặc publicraw khi quyền chưa rõ.
- Nghiệm thu: Clean setup từcode+declaredasset bundle được test; missingassets failactionable; manifests/checksums đủ, không bắt rerunOfficial Test.
- Containment hiện tại: README đã cảnh báo; Phase 13 local ZIP giữ tài sản V1 vàrepoPrivate đã xác nhận.

### P13-015 — Medium — Generic joblib load cần trust/checksum boundary thống nhất

- Loại: `security_boundary`; trạng thái: `open_contained`; owner Phase 19.
- Vị trí: `src/model_registry.py:14`; SHA `060617fe65b3e73042ba24a9f9abeb53786ef1a0118b914b0a8a6834273c4974`.
- Source anchor: `return joblib.load(path)`.
- Bằng chứng: load_bundle generic không kiểm hash/allowedroot trước deserialization; dashboard _predictor có kiểm finalmodelhash, không có uploadmodel endpoint. Không phát hiện model độc hại.
- Tái hiện: Đọc model_registry.py và dashboard/services/decisions.py::_predictor; không tạo hay load maliciouspickle để demo.
- Ảnh hưởng: Gọi helper với artifact không tin cậy là rủi ro thực thi mã; không đánh đồng localtrustcontract với an toàn cho publicupload.
- Phương án sửa: RegistryV2 verify allowlistedroot/version/checksum trước joblib.load, trustedassetmanifest và lỗi incompatibility.
- Nghiệm thu: Checksum/root mismatch bị chặn trước deserialize; tests không cần payload thực thi; không loadunknownjoblib.
- Containment hiện tại: Chỉ trusted local bundles; dashboard guard, private repo vàdocs security warnings hiện hữu.

### P13-016 — Medium — Compatibility scan chưa phải vulnerability/lock-hash audit

- Loại: `security_dependency_scope`; trạng thái: `open_contained`; owner Phase 19.
- Vị trí: `requirements-runtime.txt:2`; SHA `1d28847a019a907ee0c6bf0f409a69ed73b8c9f366dec0c249db782b41d31843`.
- Source anchor: `-c requirements-phase10-lock.txt`.
- Bằng chứng: pip check hiện pass, secretpatternscan khônghits; chưa có CVE/pentest evidence mới, wheel hashes không được pin. Không kết luận package cóCVE chỉ vì chưa audit.
- Tái hiện: Đọc requirements, fresh checks/dependencies.log/security.json và knownlimitations.
- Ảnh hưởng: Chưa đủ bằng chứng securityreleasereadiness hay offline/install supplychain guarantees.
- Phương án sửa: Phase 19 phân biệt pattern/dependencyaudit/pentest; lock effectiveenv/hashes khi phù hợp và kết luận cóscope.
- Nghiệm thu: Xuất tool/version/dbtimestamp/coverage/findings/deferredrisk; không dùng pip check làm no-CVE certification.
- Containment hiện tại: No publicdeployment; không cài thêm dependency ởPhase13 chỉ để tạo thành tích.

### P13-017 — Low — UI service phụ thuộc runner và research code còn gọn/thiếu typing

- Loại: `architecture_debt`; trạng thái: `open_contained`; owner Phase 18.
- Vị trí: `dashboard/services/decisions.py:13`; SHA `d3766ddf96ded0a7835f000fbe6ea577d12d8dcab3a8450115bd1d999fe6fec3`.
- Source anchor: `from scripts.run_official_test import FrozenForecaster`.
- Bằng chứng: Service reuse CLI forecaster; mypy scope28 files không phải toànsrc strict typing. Phầnlớn logic tách lớp và12 pages đã hoạt động.
- Tái hiện: Đọc import graph/source_inventory definitions/annotations và fresh types.log.
- Ảnh hưởng: Refactor/inference reuse/version hóa cócoupling; không là lý do tự thiết kế lạiUI trong Phase 13.
- Phương án sửa: V2 inference service API riêng, registry contract, typehints/logging ởmodule đổi; adapters tớiV1readonly.
- Nghiệm thu: UI khôngimport train/replayrunnerV2; filters khôngfit; smoke/regression và errorstates giữ.
- Containment hiện tại: Giữ12 pages/services hiện có; không refactor V1 frozen.

### P13-018 — Low — Bản thảo và tài liệu bảo vệ còn pending trường/template/rehearsal

- Loại: `academic_submission`; trạng thái: `open_contained`; owner Phase 20.
- Vị trí: `reports/thesis/00_FRONT_MATTER.md:5`; SHA `04ae2b98be7c127bf9925f1df5da9c7aeb3b95d3b3109dad971f8a4cf4b9274f`.
- Source anchor: `Trường, khoa, ngành, mã sinh viên, họ tên sinh viên, giảng viên hướng dẫn, khóa học và mẫu bìa: **CHƯA CUNG CẤP**. Chưa có mẫu trường trong `reference/university/`. APA7 là lựa chọn tạm thời. Chưa thể xác nhận font, lề, số trang, mẫu cam đoan, lời cảm ơn hoặc cấu trúc phụ lục theo trường. Không tự soạn chữ ký, lời cam đoan đã ký hoặc kết quả duyệt của giảng viên.`.
- Bằng chứng: Thesis freshverify12 tables/135 bindings/7 chapters/60 questions khớp; titleV1 là đềxuất, user nay đã cung cấp titlechính xác. Mẫu trường/MSSV/GVHD chưa có; chưa deck/PDF/actual15minute timing.
- Tái hiện: Đọc frontmatter/FINAL_CHECKLIST và contract_probes.thesis; không gọi timestampsplanned là rehearsal.
- Ảnh hưởng: Chưa là bảnnộpđãduyệt; V2 RQ1..5 cầnversion namespace vì khác wordingV1.
- Phương án sửa: Phase 20 updateV2 thesis/deck/10&15minute scripts theo artifacts; APA7tạmthời; không tựđiền thông tincá nhân/chữký/tỷlệđạovăn.
- Nghiệm thu: Mọiclaim trỏartifact; titleđúngyêucầumới; pendingadminexplicit; reviewGVHD/rehearsal bằng chứngriêng.
- Containment hiện tại: V1 draft được giữ, checklist ghi chưa hoàn thành; không sửa luận văn trong Phase 13.

### P13-019 — Low — Một số lệnh verify có write side effects vào evidence cũ

- Loại: `audit_tool_scope`; trạng thái: `open_contained`; owner Phase 19.
- Vị trí: `scripts/run_all_checks.py:141`; SHA `0ef1a3d23e2e2c381dc27b325fc1ec69225d7dff9ba8107614b1b94bd6db35d6`.
- Source anchor: `(ROOT/'reports/qa/latest_checks.json').write_text(json.dumps({'path':str((output/'summary.json').relative_to(ROOT))},indent=2),encoding='utf-8')`.
- Bằng chứng: Main QA runner cập nhật latestpointer; verify_thesis.main ghi reports/thesis/VALIDATION. Legacy verify_forecasting/verify_simulator cũng ghi output cố định.
- Tái hiện: Đọc write_text/tocsv paths; không chạy lệnh ghi đèV1 để tái hiện.
- Ảnh hưởng: Audit không đúngscope có thể làm mất bằng chứngsnapshot hoặc lẫn thờiđiểm kiểm chứng.
- Phương án sửa: V2 toolssupport outputdir/runid/readonly mode; separatelatest pointers theo version, preserve failedruns.
- Nghiệm thu: Audit tool invocation vàoemptyout không đổiV1 bytes/pointers; alloutputmanifest versioned.
- Containment hiện tại: Phase 13 dùng workers + thesis read-only helpers; fullfresh audit outputsreports/phase13, old QA/thesisreports giữ nguyên.

## 6. Acceptance Gate và điểm dừng

Phase 13 audit gate: chốt trong PHASE13_COMPLETION_REPORT sau final byte/deliverable checks. V2 experiments/method fixes: **NOT STARTED**, không gọi PASS vì mới có protocol. Không có Critical được xác minh trongscope;6 High vẫn open/contained và phải giải quyết đúng downstreamgate.

Không thay thuật toán/source/data/model/config/DB/resultsV1, không new Official decisions, khôngpush. RootPROJECT_STATUS/CHANGELOG cập nhật là ngoại lệ tài liệu có snapshot trước và finaldiff. Dừng trước Phase 14 để người dùng review; các tài nguyên/đánh giá độc lập cònthiếu được ghi, không tựlấp bằng dữ liệu/kết quả giả.

## 7. Đường dẫn evidence

`reports/phase13/checks/summary.json`, `checks/tests.xml`, `checks/*.log`, `contract_probes.json`, `data_audit/summary.json`, `audit_findings.json`, `baseline_snapshot.json`, `baseline_config_addendum.json`, `source_inventory.json`, `github_readonly.json`, `verification_summary.json`.

Lệnh đã chạy: capture_baseline.py; run_checks.py(workers/pytest/mypy/realserver); inspect_v1.py; run_data_audit.py với2outputdirs phase13. Runtime cóinstrument: snapshot25,58 s, contract/staticprobe4,84 s, QA368,92 s; các job cóoverlap nênkhôngcộngthànhtotalwallclock. DataauditCLI exit0 nhưngkhônginstrumentelapsedriêng.
