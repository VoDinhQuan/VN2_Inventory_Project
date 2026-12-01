"""Record source-anchored audit findings; proposals are not implementations or V2 results."""
from pathlib import Path
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from src.config import ROOT
from src.data_audit import sha256

OUT=ROOT/'reports/phase13'


def main() -> None:
    findings=[]
    def add(code: str,severity: str,kind: str,title: str,path: str,needle: str,evidence: str,reproduce: str,impact: str,fix: str,acceptance: str,phase: int,containment: str) -> None:
        lines=(ROOT/path).read_text(encoding='utf-8-sig').splitlines()
        matches=[i+1 for i,line in enumerate(lines) if needle in line]
        if not matches:raise ValueError(f'Unresolved source anchor: {code}/{path}/{needle}')
        findings.append({'id':code,'severity':severity,'classification':kind,'title':title,'file':path,
            'source_location':{'line':matches[0],'snippet':lines[matches[0]-1].strip(),'sha256':sha256(ROOT/path)},
            'evidence':evidence,'reproduction':reproduce,'impact':impact,'proposed_fix':fix,'acceptance_criteria':acceptance,
            'owner_phase':phase,'status':'open_contained' if containment else 'open','containment':containment,
            'v1_results_invalidated':False,'algorithm_changed_in_phase13':False})
    add('P13-001','High','configuration_contract','YAML không điều khiển đầy đủ estimator/training',
        'src/models/catboost_model.py','random_seed=2026',
        'Estimator seed/thread/trees và early-stop/loop origins có giá trị cố định. scripts/train_models.py có sampler seed=config[seed], nên seed YAML tác động sampler nhưng không đồng nhất seed estimator. contract_probes.json xác nhận guard từ chối seed123.',
        'Đọc model factories, model_training.py và train_models.py; chạy inspect_v1.py để kiểm guard. Không chạy trainer V1 với YAML thay đổi vào output gốc.',
        'Metadata config có thể khác hành vi nếu gọi direct legacy runner với knobs khác canonical; không ảnh hưởng V1 canonical đã khớp.',
        'Trainer/model factories V2 nhận cấu hình validated; tách sampler_seed/model_seed; fail unknown/unused knobs và lưu effective config.',
        'Đổi seed/trees/threads/earlystop/origins trong fixture V2 làm thay effective model/fit log; registry lưu giá trị thực, canonical V1 hashes giữ nguyên.',15,
        'Phase11 guard canonical và sandbox; Phase13 chỉ audit, không dùng direct trainer cho V2.')
    add('P13-002','Medium','input_contract','CatBoost constant target chưa có fallback',
        'src/model_training.py',"model.fit(x,early.target_scaled",
        'contract_probes.json: CatBoostError All train targets are equal từ frozen fit_model trên synthetic all-zero pool; full current dataset không constant.',
        '.venv/Scripts/python.exe -X utf8 reports/phase13/inspect_v1.py',
        'Nguồn toàn hằng hoặc inner early split toàn hằng có thể dừng training; khác với một SKUzero trong portfolio nhiều mức.',
        'Constant-model fallback V2 có metadata/reason; xử lý riêng full-train constant, early-subset constant và train quá ngắn.',
        'Test zero và constantpositive pool; early train constant/full train variable; forecast hữu hạn không âm, không bỏ SKU, fallback không đọc future.',15,
        'Giới hạn dữ liệu hỗ trợ đã công khai; fixtures/probe không thay dữ liệu VN2.')
    add('P13-003','Medium','feature_contract','ADI V1 không nhất quán khi raw history thiếu',
        'src/forecasting.py',"out['adi_asof']",
        'Probe hiện tại v1 ADI=1.8 trong khi Phase4 reference=NaN; feature_panel_v2.py sửa riêng nhưng runner V1 vẫn import v1. Data Audit thực không có missing.',
        'inspect_v1.py missing_adi; tests/test_qa_regressions.py missing_adi cases.',
        'Không dùng frozen v1 cho nguồn có missing mà không xử lý contract; chưa có ảnh hưởng score V1 complete-data.',
        'Dùng chung missing-aware causal feature core trong namespace V2, bảo toàn raw missing; chọn rõ T/Npositive và undefined semantics.',
        'V2 train/inference khớp với reference trên missing/short/allzero; future perturbation/scaling unchanged trước cutoff; complete-data regression.',14,
        'Versioned patch/test đã có; chưa thay model hoặc source frozen.')
    add('P13-004','High','provenance_boundary','Public legacy importer có thể bỏ qua guard mới',
        'src/repositories/importer.py','def _journal',
        'Fresh probe: valid hash-chain với 8 empty order maps được legacy _journal chấp nhận; strict_journal từ chối. Idempotence legacy không phải full value reconciliation; safe CLI gọi validated_import.',
        'inspect_v1.py empty_order_journal; test_count_preserving_database_edit_is_rejected trong test_qa_regressions.py.',
        'Gọi trực tiếp helper/importer cũ có thể chấp nhận thiếu evidence hoặc count-preserving tamper. Canonical 96đơn thật vẫn đủ và được kiểm lại.',
        'Một import boundary V2 bắt buộc validate ở cả CLI/Python; deprecate/bọc public legacy API trong V2, unique experiment/run IDs.',
        'Reject missing/extra orders, dates sai, chain sai và same-count value edits qua mọi API V2; transaction rollback và strict completion tests.',19,
        'Supported scripts/import_results.py dùng validated_import; V1 helper giữ nguyên vì provenance.')
    add('P13-005','High','artifact_safety','Một số runner/registry ghi output cố định, có thể đè evidence',
        'src/model_registry.py','joblib.dump',
        'save_bundle dùng joblib.dump không refuse existing. train_models.py ghi models/phase6 và results/forecasting; optimize_policies.py ghi results/policy_validation cố định.',
        'Đọc save_bundle và các output=ROOT/... trong legacy scripts; không chạy lệnh ghi đè để chứng minh.',
        'Chạy lại direct legacy pipeline có thể phá artifacts đã khóa trước khi hash checker phát hiện.',
        'V2 dùng run_id/path riêng, write-once manifest và atomic save; explicit overwrite chỉ cho sandbox mới, guard chặn domainV1.',
        'Ghi cùng run_id lần2 bị từ chối; crash không để bundle nửa file; tests chứng minh V1/source/result hashes không đổi.',15,
        'Local tag + ZIP snapshot V1; Phase13 không gọi legacy train/optimization writers, mọi output audit riêng.')
    add('P13-006','High','v2_research_gap','V1 tối thiểu cost, chưa có ràng buộc mức phục vụ',
        'src/optimization.py',"sort_values(['total_cost','candidate_id']",
        'select_candidates chỉ xếp total_cost; comparison.csv V1 xác nhận Croston cost4012.4/fill80.2872% so benchmark4334/fill89.7490%. Đây là V1 trade-off đúng mục tiêu, không lỗi công thức.',
        'Đọc select_candidates và cost/fill rows EXP01/EXP03 trong frozen comparison.csv.',
        'Chưa trả lời được bài toán V2 cost với FillRate>=target; không được gọi giảm cost là cải thiện dịch vụ.',
        'Finite candidate feasibility theo inner observed demand, service targets80/85/90/95%, empirical Pareto và violation ở outer.',
        'Không feasible phải báo đúng, không hạ target; outer actualfill/violation/cost và innerfeasibility tách riêng, cùng initial/demand/pipeline.',16,
        'V1 report đã công khai service giảm; không dùng test cũ để chọn target hoặc V2 policy.')
    add('P13-007','High','external_validity','Official Test đã được quan sát; V2 không có unseen external test',
        'docs/EXPERIMENT_RESULTS.md','technical_correction_audit.json',
        'Benchmark/parity trước Phase8 và abortedrun195213 đã tiếp xúc test; completedrun195727 công khai technicalcorrection. Historical157tuần cũng đã được EDA/validation.',
        'Đọc disclosure và correctionaudit; verify_completed kiểm manifest/journal, không chứng minh lịch sử chưa thấy dữ liệu.',
        'Không thể tune V2 rồi gọi cùng OfficialTest là kiểm thử độc lập; historicalwalk-forward là retrospective.',
        'Lock V2 temporal protocol, blacklist official demand/flags khỏi selection; chỉ external data mới hợp lệ mới cho independent validation.',
        'Selection logs chỉ historical inner; mọi replay V2 OfficialTest cần phạm vi được phê duyệt riêng/post-hoc label; không claim unseen.',17,
        'Giữ nguyên V1 results/abortedrun; Phase13 parity chỉ cùng đơn cũ, không tạo decisions hoặc V2 selection.')
    add('P13-008','Medium','hpo_budget','HPO V1 chỉ hai COMPLETE trials mỗi family',
        'configs/models/experiment.yaml','trials_per_family: 2',
        'Fresh checks/research.json và OptunaCSV xác nhận2COMPLETE/family; selectedparams tái lập được nhưng search rất nhỏ.',
        'Đọc OptunaCSV/study config; không suy convergence từ hai hàng.',
        'Không biết ML đã được tuning đủ hay không; so hiệu quả bị giới hạn budget và sharedparams variants.',
        'Training-only pilot5trials, profile trước main budget; actualtrials/timeouts/pruning phải được ghi, không fullCartesian.',
        'Budget amendment khóa trước outer, actualcomplete/pruned/failed vàwallclock được xuất; cùng temporal support.',15,
        'V1 cards gọi pilot, không nhận tối ưu hay buộc ML phải thắng.')
    add('P13-009','Medium','robustness_gap','Thực nghiệm chính chỉ một seed',
        'configs/experiments/final.yaml','seed: 2026',
        'Frozen config dùng2026; không có3–5seed main outcomes. Reproducibility seed cố định khác với robustness nhiều seed.',
        'Đối chiếu config/manifest/model metadata và results tree.',
        'Chưa định lượng độ nhạy randomness; không xem lặp cùngseed là bằng chứng phân phối hiệu quả.',
        'V2 đề xuất3modelseeds cố định nếu training-only profile cho phép; HPO base seed và estimator seeds tách biệt.',
        'Seed budget được lock trước outer, bảng paired metrics theo seed/fold; nếu giảm budget báo đúng và không bịa replicate.',17,
        'Mộtseed được khai báo; không giả multi-seed evidence.')
    add('P13-010','Medium','ablation_gap','Weighting/imputation và feature groups chưa so đầy đủ',
        'configs/models/experiment.yaml','methods: [raw, mask]',
        'stockout_handler hỗ trợ4methods nhưng trainer config chỉ raw/mask; Basic/Stockout/Hierarchy/Scaling/Full chưa có controlled V2 experiment matrix.',
        'Đọc config, stockout_handler.py, results/forecasting model IDs và official_ablation.csv.',
        'Không đủ bằng chứng kết luận các phương pháp đã có code đều cải thiện; raw vẫn có stockout features.',
        'Bổ sung V2 controlled comparisons cùng raw targets/support, feature-set IDs vàparams/cadence thống nhất.',
        'Cả4methods cóOOF provenance, proxy không làm groundtruth; ablation mộtthànhphần có matchedkeys và pendingifnotrun.',14,
        'V1 thesis phân biệt implementation/tests với thí nghiệm đã chạy.')
    add('P13-011','Medium','portability_contract','Training/evaluator gắn cứng lịch và kích thước VN2',
        'scripts/train_models.py','range(52,157,4)',
        'Có range116..154, counts599×38×3 và evaluator boundaries116/136. Loader/dashboard phần lớn dùng keys thực; canonical constants/tests không đồng nghĩa hardcoded KPI.',
        'rg trên train_models.py, optimization.py và qa.py; đọc config lịch.',
        'Subset/shorter portfolio hoặc timeline mới có thể fail/lệch manifest; V1 canonical đúng.',
        'V2 derive N/date grid/folds từ audited dataset + config; giữ officialrules constants trong adapter riêng.',
        'Test3pairs/shortcalendar/gaps với outcomes rõ, không phụ thuộc599/157; canonicalV1 parity vẫn giữ.',14,
        'Chỉ công bố scope599pairs/157weeks cho V1; không gọi pipeline general-purpose.')
    add('P13-012','Medium','probabilistic_gap','Quantile ordering không bảo đảm calibration hoặc joint scenarios',
        'src/models/quantile_model.py','def rearrange',
        'V1 lưu raw/rearranged và calibrationCSV; crossing được sửa bằng sorting, chưa có joint predictive distribution cho MonteCarlo.',
        'Đối chiếu quantile_calibration.csv và rearrange; không giả Q90 là FillRate90%.',
        'Safety/quantile buffer là heuristic; chưa đủ để bảo đảm service hoặc phát sinh scenarios phụ thuộc hợp lệ.',
        'V2 báo pinball/coverage/intervalwidth theoH; calibration nếu có phải fit inner; MC giữ optional nếu chưa jointscenario/convergenceproof.',
        'Crossing0 sau hậu xử lý nhưng vẫn xuất raw stats; calibration không dùng outer; service đo trongsimulator thực.',15,
        'V1 disclosure hybrid/halfwidth/MCchưa làm được giữ.')
    add('P13-013','Medium','statistical_gap','Chưa có inference xử lý phụ thuộc đủ để claim significance',
        'docs/EXPERIMENT_RESULTS.md','không có chứng minh significance',
        'Horizon/origin/SKU lặp/phụ thuộc; V1 có descriptive rollingstability, không CI/p-value độc lập. Historicalpanels đã quan sát.',
        'Đọc OOF keys, stability_summary.csv và limitations của final report.',
        'Không được coi1.297.434rows là iid sample size hoặc sốfold nhỏ là nhiều replicate độc lập.',
        'Paired differences theo timeblock/seed; nếu có bootstrap phải đồng bộpanel/time/horizons, kiểm đủblock và điều kiện; descriptive primary.',
        'Nblocks/norigins/overlap vàCI scope rõ; không giả p-value khi dữ liệu/giả định không đủ.',17,
        'V1 không claim superiority thống kê; Phase13 không tạo significance mới.')
    add('P13-014','High','release_reproducibility','Bare clone còn thiếu models/results/database',
        '.gitignore','/models/',
        'Baseline snapshot:165model files/304result files không tracked; DBbinary không tracked. User commit4083 đã track reference18files và3notebooks, nên không lặp mô tả cũ rằng toàn reference ngoàiGit.',
        'So git ls-files với baseline_snapshot.files.git_tracked; README yêu cầu supplied assetbundle.',
        'Clone code không tự đủ để app/inference/frozen audit chạy; chưa có handover asset package có cài đặt+verify thống nhất.',
        'Phase19 private assetmanifest/bundle/download instructions và rebuilt DB riêng; không commit largeDB/binaries hoặc publicraw khi quyền chưa rõ.',
        'Clean setup từcode+declaredassetbundle được test; missingassets failactionable; manifests/checksums đủ, không bắt rerunOfficialTest.',19,
        'README đã cảnh báo; Phase13 local ZIP giữ tài sản V1 vàrepoPrivate đã xác nhận.')
    add('P13-015','Medium','security_boundary','Generic joblib load cần trust/checksum boundary thống nhất',
        'src/model_registry.py','return joblib.load(path)',
        'load_bundle generic không kiểm hash/allowedroot trước deserialization; dashboard _predictor có kiểm finalmodelhash, không có uploadmodel endpoint. Không phát hiện model độc hại.',
        'Đọc model_registry.py và dashboard/services/decisions.py::_predictor; không tạo hay load maliciouspickle để demo.',
        'Gọi helper với artifact không tin cậy là rủi ro thực thi mã; không đánh đồng localtrustcontract với an toàn cho publicupload.',
        'RegistryV2 verify allowlistedroot/version/checksum trước joblib.load, trustedassetmanifest và lỗi incompatibility.',
        'Checksum/root mismatch bị chặn trước deserialize; tests không cần payload thực thi; không loadunknownjoblib.',19,
        'Chỉ trusted local bundles; dashboard guard,private repo vàdocs security warnings hiện hữu.')
    add('P13-016','Medium','security_dependency_scope','Compatibility scan chưa phải vulnerability/lock-hash audit',
        'requirements-runtime.txt','-c requirements-phase10-lock.txt',
        'pipcheck hiện pass, secretpatternscan khônghits; chưa có CVE/pentest evidence mới, wheel hashes không được pin. Không kết luận package cóCVE chỉ vì chưa audit.',
        'Đọc requirements, fresh checks/dependencies.log/security.json và knownlimitations.',
        'Chưa đủ bằng chứng securityreleasereadiness hay offline/install supplychain guarantees.',
        'Phase19 phân biệt pattern/dependencyaudit/pentest; lock effectiveenv/hashes khi phù hợp và kết luận cóscope.',
        'Xuất tool/version/dbtimestamp/coverage/findings/deferredrisk; không dùng pipcheck làm no-CVE certification.',19,
        'No publicdeployment; không cài thêm dependency ởPhase13 chỉ để tạo thành tích.')
    add('P13-017','Low','architecture_debt','UI service phụ thuộc runner và research code còn gọn/thiếu typing',
        'dashboard/services/decisions.py','from scripts.run_official_test import FrozenForecaster',
        'Service reuse CLI forecaster; mypy scope28files không phải toànsrc strict typing. Phầnlớn logic tách lớp và12pages đã hoạtđộng.',
        'Đọc import graph/source_inventory definitions/annotations và fresh types.log.',
        'Refactor/inference reuse/version hóa cócoupling; không là lýdo tự thiết kế lạiUI trongPhase13.',
        'V2 inference service API riêng, registry contract, typehints/logging ởmodule đổi; adapters tớiV1readonly.',
        'UI khôngimport train/replayrunnerV2; filters khôngfit; smoke/regression và errorstates giữ.',18,
        'Giữ12pages/services hiện có; không refactor V1 frozen.')
    add('P13-018','Low','academic_submission','Bản thảo và tài liệu bảo vệ còn pending trường/template/rehearsal',
        'reports/thesis/00_FRONT_MATTER.md','CHƯA CUNG CẤP',
        'Thesis freshverify12tables/135bindings/7chapters/60questions khớp; titleV1 là đềxuất, user nay đã cung cấp titlechính xác. Mẫu trường/MSSV/GVHD chưa có; chưa deck/PDF/actual15minute timing.',
        'Đọc frontmatter/FINAL_CHECKLIST và contract_probes.thesis; không gọi timestampsplanned là rehearsal.',
        'Chưa là bảnnộpđãduyệt; V2RQ1..5 cầnversion namespace vì khác wordingV1.',
        'Phase20 updateV2thesis/deck/10&15minute scripts theoartifacts; APA7tạmthời; khôngtựđiền thôngtincánhân/chữký/tỷlệđạovăn.',
        'Mọiclaim trỏartifact; titleđúngyêucầumới; pendingadminexplicit; reviewGVHD/rehearsal bằngchứngriêng.',20,
        'V1 draft được giữ, checklist ghi chưa hoànthành; không sửa luận văn trongPhase13.')
    add('P13-019','Low','audit_tool_scope','Một số lệnh verify có write side effects vào evidence cũ',
        'scripts/run_all_checks.py',"ROOT/'reports/qa/latest_checks.json'",
        'Main QA runner cập nhật latestpointer; verify_thesis.main ghi reports/thesis/VALIDATION. Legacy verify_forecasting/verify_simulator cũng ghi output cố định.',
        'Đọc write_text/tocsv paths; không chạy lệnh ghi đèV1 để táihiện.',
        'Audit không đúngscope có thể làm mất bằngchứngsnapshot hoặc lẫn thờiđiểm kiểm chứng.',
        'V2 toolssupport outputdir/runid/readonly mode; separatelatest pointers theo version, preserve failedruns.',
        'Audit tool invocation vàoemptyout không đổiV1 bytes/pointers; alloutputmanifest versioned.',19,
        'Phase13 dùng workers + thesis read-only helpers; fullfresh audit outputsreports/phase13, oldQA/thesisreports giữ nguyên.')
    result={'as_of':'2026-12-01','v1_commit':'4083d592b0efb1a8741c2831eaef6be66b7e1a00','scope':'Phase13 audit only; no V2 algorithms/results',
            'findings':findings,'severity_counts':{s:sum(f['severity']==s for f in findings) for s in ['Critical','High','Medium','Low']},
            'critical_issues_observed':0,'note':'Absence of Critical findings is scoped evidence, not a proof that every possible defect is absent.'}
    (OUT/'audit_findings.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'findings':len(findings),'severity_counts':result['severity_counts']},ensure_ascii=False))


if __name__=='__main__':main()
