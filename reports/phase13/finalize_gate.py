"""Validate Phase13 delivery and byte invariants; distinguish audit PASS from unimplemented V2."""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import json
import subprocess
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from src.config import ROOT
from capture_baseline import digest

OUT=ROOT/'reports/phase13'
DOCS=['PHASE13_AUDIT.md','V2_RESEARCH_PLAN.md','V2_EXPERIMENT_PROTOCOL.md','V2_ACCEPTANCE_CRITERIA.md','V2_IMPLEMENTATION_ROADMAP.md']


def main() -> None:
    baseline=json.loads((OUT/'baseline_snapshot.json').read_text(encoding='utf-8'))
    checks=json.loads((OUT/'checks/summary.json').read_text(encoding='utf-8'))
    findings=json.loads((OUT/'audit_findings.json').read_text(encoding='utf-8'))
    summary=json.loads((OUT/'verification_summary.json').read_text(encoding='utf-8'))
    conditions={}
    conditions['required_deliverables_exist']=all((ROOT/'docs'/name).is_file() and (ROOT/'docs'/name).stat().st_size>100 for name in DOCS)
    required={'id','severity','file','source_location','evidence','reproduction','impact','proposed_fix','acceptance_criteria','owner_phase','containment'}
    conditions['finding_schema_and_source_anchors']=all(required<=set(f) and
        (ROOT/f['file']).read_text(encoding='utf-8-sig').splitlines()[f['source_location']['line']-1].strip()==f['source_location']['snippet'] and
        digest(ROOT/f['file'])==f['source_location']['sha256'] for f in findings['findings'])
    conditions['coverage_25_groups']=len(json.loads((OUT/'coverage_matrix.json').read_text(encoding='utf-8')))==25
    conditions['fresh_tests_and_checks_pass']=checks['status']=='passed' and summary['pytest']['failures']==summary['pytest']['errors']==summary['pytest']['skipped']==0
    conditions['no_uncontained_critical']=not any(f['severity']=='Critical' for f in findings['findings'])
    conditions['high_have_owner_containment_acceptance']=all(f['containment'] and f['acceptance_criteria'] and f['owner_phase']>=14 for f in findings['findings'] if f['severity']=='High')
    changed=[p for p,item in baseline['files'].items() if not (ROOT/p).is_file() or digest(ROOT/p)!=item['sha256']]
    allowed={'PROJECT_STATUS.md','CHANGELOG.md'}
    unexpected=[p for p in changed if p not in allowed]
    conditions['v1_no_unexpected_byte_changes']=not unexpected
    addon=json.loads((OUT/'baseline_config_addendum.json').read_text(encoding='utf-8'))
    conditions['v1_ui_config_unchanged']=digest(ROOT/addon['path'])==addon['sha256']==digest(OUT/'v1_streamlit_config.toml')
    conditions['backup_sha256_matches']=digest(ROOT/baseline['backup']['path'])==baseline['backup']['sha256'] and baseline['backup']['zip_crc_verified']
    conditions['v1_tag_preserved']=subprocess.check_output(['git','rev-parse','v1-freeze-20261201'],cwd=ROOT,text=True).strip()==baseline['v1_commit']
    conditions['v2_branch_separate']=subprocess.check_output(['git','branch','--show-current'],cwd=ROOT,text=True).strip()==baseline['v2_branch']
    forbidden_changes=subprocess.check_output(['git','diff','v1-freeze-20261201','--name-only','--','src','scripts','configs','tests','dashboard','database','reference','data','models','results'],cwd=ROOT,text=True).splitlines()
    conditions['v1_research_algorithms_unmodified']=not forbidden_changes
    status='PASS' if all(conditions.values()) else 'PARTIAL'
    result={'checked_at':datetime.now(ZoneInfo('Asia/Saigon')).isoformat(),'phase13_audit_gate':status,'conditions':conditions,
            'changed_v1_documentation':changed,'unexpected_changes':unexpected,'v1_core_diff':forbidden_changes,
            'v2_implementation_gate':'NOT_STARTED; user review required before Phase14','severity_counts':findings['severity_counts'],
            'phase14_started':False,'v2_models_trained':False,'new_official_decisions':False,'remote_writes_performed':False}
    (OUT/'acceptance_gate.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'phase13_audit_gate':status,'conditions_passed':sum(conditions.values()),'conditions_total':len(conditions),'changed_v1_documentation':changed},ensure_ascii=False))
    if status!='PASS':raise SystemExit(1)


if __name__=='__main__':main()
