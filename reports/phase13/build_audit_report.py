"""Generate Phase13 report from actual audit evidence, not proposed V2 results."""
from pathlib import Path
import json
import re
import sys
import xml.etree.ElementTree as ET
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
import pandas as pd
from src.config import ROOT

OUT=ROOT/'reports/phase13'


def main() -> None:
    def load(relative: str):return json.loads((ROOT/relative).read_text(encoding='utf-8'))
    checks=load('reports/phase13/checks/summary.json');audit=load('reports/phase13/audit_findings.json')
    baseline=load('reports/phase13/baseline_snapshot.json');probes=load('reports/phase13/contract_probes.json')
    data=load('reports/phase13/data_audit/summary.json');research=load('reports/phase13/checks/research.json')
    db=load('reports/phase13/checks/database.json');smoke=load('reports/phase13/checks/agent_smoke.json')
    suite=ET.parse(OUT/'checks/tests.xml').getroot().find('testsuite')
    tests={key:int(suite.attrib[key]) for key in ['tests','failures','errors','skipped']}
    log=(OUT/'checks/pytest.log').read_text(encoding='utf-8');warnings=re.search(r'(\d+) warnings in',log)
    tests['warnings']=int(warnings.group(1)) if warnings else None
    scores=pd.read_csv(ROOT/'results/official_test/20261127T195727_7863611b/comparison.csv')
    selected=scores.loc[scores.experiment.isin(['EXP01','EXP03','EXP06S']),['experiment','forecast_model','score','fill_rate','holding_cost','shortage_cost']]
    selected.to_csv(OUT/'v1_verified_scores.csv',index=False)
    coverage=[
        ('Data Integrity','PASS','Fresh13CSV audit,11checks,94043history/599pairs,hashes',''),
        ('Data Leakage','PASS trong checks','Future perturbation/as-of tests,OOF support/cutoff','P13-007'),
        ('Temporal Validation','PASS canonical/PARTIAL V2','Historical expanding origins,targetcutoff vàknownprior exposure','P13-007,P13-013'),
        ('Target Alignment','PASS','Origin+7h,599keys/origin/H,rawlabel join',''),
        ('Missing Values','PARTIAL contract','Source khôngmissing,syntheticADI discrepancy tái hiện','P13-003'),
        ('Stockout Censoring','PARTIAL research','Raw≠latent,4methods code/2methods model comparisons','P13-010'),
        ('Feature Engineering','PARTIAL extensibility','Causal core/segments tests,staticMaster/dimensions limits','P13-003,P13-011'),
        ('Model Training','PARTIAL generic inputs','165bundles eligibility,constantCatBoost reject,canonical guard','P13-001,P13-002'),
        ('Hyperparameter Optimization','PARTIAL pilot','2COMPLETE/family,seed roles vàbudget limited','P13-001,P13-008,P13-009'),
        ('Forecast Evaluation','PASS scoped','192metricrecomputations,MASEprefix,WAPE0 tests','P13-012,P13-013'),
        ('Inventory Simulator','PASS canonical','16same-order paritysets,conservation/cost/formula',''),
        ('Lead Time','PASS testedcases','L0/1/2/3,review2,pipeline merge/oracles',''),
        ('Inventory Policies','PARTIAL V2 objective','Finitecostgrid correct,no serviceconstraint yet','P13-006,P13-012'),
        ('Official Benchmark','PASS saved-order score','Freshparity benchmark4334;originalCLIreproduction evidencePhase2',''),
        ('Official Test','LIMITED independence','96orders/journal complete,V1past exposure retained','P13-007'),
        ('Experiment Tracking','PARTIAL boundaries','Manifestvalid,legacywrites/overwrite risks','P13-004,P13-005,P13-019'),
        ('Reproducibility','PARTIAL release','Freshchecks+V1backup;cleanretrain isPhase11 evidence,notrerunPhase13','P13-014'),
        ('Database Integrity','PASS currentDB','372artifacthashes,raw/factvalues/FK0/integrityok/818metrics','P13-004'),
        ('Dashboard','PASS runtime scope','12pages,AppTest/28interactions/6downloads,no browservisual rerun','P13-017'),
        ('Security','PARTIAL scope','Privateconfirmed,patternscan/pipcheckpass,noCVE/pentest certification','P13-015,P13-016'),
        ('Software Architecture','PARTIAL debt','Layers present,UI-to-CLI coupling andlegacyAPI','P13-004,P13-017'),
        ('Code Maintainability','PARTIAL','Typedscope28sources,compactresearchcode/config/dimensions debt','P13-001,P13-011,P13-017'),
        ('Unit and Integration Testing','PASS current suite','FreshpytestXML218,0failure/error/skip;3warnings',''),
        ('Research Methodology','PARTIAL generalization','Samekeys/demand,retrospective/pilot/no statisticalsuperiority claim','P13-006,P13-007,P13-008,P13-009,P13-013'),
        ('Thesis and Defense','PARTIAL submission','7chapters/60questions/12tables/135bindings verified,school/deck/rehearsalpending','P13-018')]
    coverage=[{'group':i+1,'name':x[0],'status':x[1],'evidence':x[2],'findings':x[3].split(',') if x[3] else []} for i,x in enumerate(coverage)]
    (OUT/'coverage_matrix.json').write_text(json.dumps(coverage,ensure_ascii=False,indent=2),encoding='utf-8')
    summary={'v1_commit':baseline['v1_commit'],'checks_status':checks['status'],'pytest':tests,'checks_runtime_seconds':checks['seconds'],
        'data':data['history'],'data_checks_passed':sum(value is True for value in data['checks'].values()),'research':research,
        'finding_counts':audit['severity_counts'],'coverage_groups':len(coverage),'dashboard_interactions':smoke['checks_count'],
        'v1_verified_scores':selected.to_dict(orient='records'),'snapshot_file_count':baseline['file_count'],
        'snapshot_archive_bytes':baseline['backup']['bytes'],'snapshot_seconds':baseline['seconds'],
        'database_sha256':db['physical_and_provenance']['database_sha256'],'no_v2_experiment_results':True}
    (OUT/'verification_summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    text=['# Phase13 — Independent Project Audit','',
        'Ngày01/12/2026. Đây là audit V1 và thiết kế V2, không thực hiện Phase14–20. Tên đề tài chính xác theo master prompt mới được ghi trong V2_RESEARCH_PLAN; V1 thesis giữ nguyên như bằng chứng lịch sử.','',
        '## 1. Kết luận điều hành','',
        f"Audit có **{len(audit['findings'])}findings:0Critical được xác minh,6High,10Medium,3Low**. Các con số được phân loại theo mức rủi ro/scope, không coi researchgap là sai số tính toán V1. Fullsuite hiện có **{tests['tests']}tests, {tests['failures']}failures, {tests['errors']}errors, {tests['skipped']}skips**, {tests['warnings']}warnings; freshQA tổng {checks['seconds']:.2f}giây.",'',
        'Không phát hiện bằng chứng làm sai canonical V1 cost/keys/cutoffs trong các kiểm tra đã chạy. Không dùng testpass để chứng minh không có mọi defect, không xem snapshot/hash là chứng thực upstream và không gọi OfficialTest đã quan sát là unseen. Các High được containment và giao gate V2, chưa được sửa thuật toán trongPhase13.','',
        '## 2. Phiên bản, snapshot và tài nguyên','',
        f"V1: `{baseline['v1_commit']}` từ main; tag `v1-freeze-20261201`; nhánh phát triển `v2/phase13-independent-audit`. Commit4083 bổ sung reference/notebooks/reports và.gitignore; core src/scripts/config/tests/dashboard/database/docs không đổi so68bdf2fb.",'',
        f"Snapshotworkingbytes **{baseline['file_count']}files**, archive **{baseline['backup']['bytes']/2**20:.2f}MiB**, capture **{baseline['seconds']:.2f}s**, CRCpass; SHA `{baseline['backup']['sha256']}`. File/sha/size/trackedness trong baseline_snapshot.json. `.streamlit/config.toml` bổ sung checksum và bản copy riêng tại baseline_config_addendum.json/v1_streamlit_config.toml, đồng thời recoverable từGit tag.",'',
        'Backup có raw/processed/models/results/DB/source/config/docs/evidence, loại venv/caches/oldQA sandbox. Chưa chạy fullrestore/cleanretrain từZIP trongPhase13. Không giải nén đè workspace; backup chỉcục bộ/ignored, khôngpush. RepoPrivate được connectorGitHub xácnhận trong github_readonly.json; khôngkhẳngđịnh remote đãđủ mọiasset hayđã cóquyềnphânphối.",'
    ]
    # Keep report prose generated from immutable evidence while detailed methods remain in dedicated docs.
    text[-1]='Backup có raw/processed/models/results/DB/source/config/docs/evidence, loại venv/caches/oldQA sandbox. Chưa chạy full restore/clean retrain từ ZIP trong Phase13. Backup chỉ cục bộ/ignored, không push. Repo Private được GitHub connector xác nhận; không khẳng định remote đã đủ mọi asset hoặc đã có quyền phân phối.'
    text += ['', 'Máy: Intel i7-8550U,4cores/8threads,16GiB RAM danh nghĩa; capture OS~15,85GiB visible/~7GiB free,disk~51,6GiB free. Không đo tốc độ pilot V2. Đề xuất workers1/threads2 và training-only profile trước chốtbudget, không8parallelfits vì8logicalCPU.','',
             '## 3. Kết quả kiểm tra thực tế','', '| Phép kiểm | Kết quả |','|---|---|']
    for c in checks['checks']:text.append(f"| {c['name']} | {c['status']} |")
    text += ['',f"DataAudit13CSV: {data['history']['observations']}observations, {data['history']['pairs']}pairs, {data['history']['stores']}stores, {data['history']['products']}products, {data['history']['weeks']}weeks;11checks pass. Missing source0,zero40614,False10517,zero+True30097. Outputmới trongreports/phase13/data_audit vàprocessed, không ghi đèdata/processed.",'',
             'OOF546.288baseline+751.146ML/quantile,165bundle eligibility,192metricchecks,maxdiff0;all599keys/origin/H. Same-orderparity16sets×47.920cells,0mismatch. DBintegrityok/FK0,372artifacthashes/818metricprovenance,forecasts/raw/pipeline/costs khớp nguồn. Dashboard28interactions/6downloads và12pagesAppTest đạt; khôngkiểm lại browservisual/responsive độc lập trongPhase13.','',
             'Thesisread-onlycheck:12tables/135bindings,7chapters/60questions. Phase11cleanvenvretrain làevidence cũ cóhash, khôngphải rerunPhase13. Notebook3files/20codecells được schema/syntaxparse, khôngexecute kernel lại. Secretpatternscan/pipcheck khácCVEaudit/pentest; chưacóchứngnhậnproduction.','',
             '### Xác minh số V1 — không là mục tiêu V2','', '| EXP | Phương pháp | Cost EUR | Fill rate % |','|---|---|---:|---:|']
    for row in selected.itertuples(index=False):text.append(f'| {row.experiment} | {row.forecast_model} | {row.score:.1f} | {100*row.fill_rate:.4f} |')
    text += ['', 'Nguồn: frozen comparison.csv và fresh same-order parity/reconciliation. Croston giảmcost nhưngfillthấp hơn benchmark; ML không bịbuộc thắng, khôngtuneV2 đểmatch bất kỳsốV1nào.','',
             '## 4. Coverage25nhóm','', '| # | Nhóm | Đánh giá trong scope | Findings |','|---:|---|---|---|']
    for c in coverage:text.append(f"| {c['group']} | {c['name']} | {c['status']} | {', '.join(c['findings']) or '—'} |")
    text += ['', 'Evidencechi tiết trongcoverage_matrix.json; PASS scoped không làgiấyphép triểnkhaiV2/production.','', '## 5. Finding register','']
    for f in audit['findings']:
        text += [f"### {f['id']} — {f['severity']} — {f['title']}",'',
            f"- Loại: `{f['classification']}`; trạng thái: `{f['status']}`; ownerPhase{f['owner_phase']}.",
            f"- Vị trí: `{f['file']}:{f['source_location']['line']}`; SHA `{f['source_location']['sha256']}`.",
            f"- Source anchor: `{f['source_location']['snippet']}`.",
            f"- Bằng chứng: {f['evidence']}",f"- Tái hiện: {f['reproduction']}",f"- Ảnh hưởng: {f['impact']}",
            f"- Phương án sửa: {f['proposed_fix']}",f"- Nghiệm thu: {f['acceptance_criteria']}",f"- Containment hiện tại: {f['containment']}",'']
    text += ['## 6. Acceptance Gate và điểm dừng','',
             'Phase13 audit gate: chốt trong PHASE13_COMPLETION_REPORT sau final byte/deliverable checks. V2 experiments/method fixes: **NOT STARTED**, không gọi PASS vì mới có protocol. Không có Critical được xác minh trongscope;6High vẫn open/contained và phải giải quyết đúng downstreamgate.','',
             'Không thay thuật toán/source/data/model/config/DB/resultsV1, không new Official decisions, khôngpush. RootPROJECT_STATUS/CHANGELOG cập nhật là ngoại lệ tài liệu có snapshot trước và finaldiff. Dừng trướcPhase14 để người dùng review; các tài nguyên/đánh giá độc lập cònthiếu được ghi, không tựlấp bằng dữliệu/kếtquả giả.','',
             '## 7. Đường dẫn evidence','',
             '`reports/phase13/checks/summary.json`, `checks/tests.xml`, `checks/*.log`, `contract_probes.json`, `data_audit/summary.json`, `audit_findings.json`, `baseline_snapshot.json`, `baseline_config_addendum.json`, `source_inventory.json`, `github_readonly.json`, `verification_summary.json`.','',
             'Lệnh đã chạy: capture_baseline.py; run_checks.py(workers/pytest/mypy/realserver); inspect_v1.py; run_data_audit.py với2outputdirs phase13. Runtime cóinstrument: snapshot25,58s,contract/staticprobe4,84s,QA368,92s; các job cóoverlap nênkhôngcộngthànhtotalwallclock. DataauditCLI exit0 nhưngkhônginstrumentelapsedriêng.']
    (ROOT/'docs/PHASE13_AUDIT.md').write_text('\n'.join(text)+'\n',encoding='utf-8')
    print(json.dumps({'coverage_groups':len(coverage),'findings':len(audit['findings']),'pytest':tests,'status':checks['status']},ensure_ascii=False))


if __name__=='__main__':main()
