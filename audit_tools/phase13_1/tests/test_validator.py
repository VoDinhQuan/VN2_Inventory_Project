"""Negative controls invoke the real validator with real files and a sandbox Git repo."""
import json
import subprocess
import sys
import pytest
from audit_tools.phase13_1.contracts import EvidenceError
from audit_tools.phase13_1.publication import manifest
from audit_tools.phase13_1.validator import validate_bundle


def edit(path, mutate):
    value=json.loads(path.read_text(encoding='utf-8'))
    mutate(value)
    path.write_text(json.dumps(value),encoding='utf-8')


def reseal(out):
    (out/'artifact_manifest.json').unlink()
    manifest(out)


def test_real_validator_accepts_complete_evidence_without_218_constant(bundle):
    out,root,anchor=bundle
    result=validate_bundle(out,root,anchor)
    assert result['status']=='PASS' and result['test_runs']['full']['executed']==2


@pytest.mark.parametrize('case',[
    'empty_json','empty_subchecks','empty_findings','invalid_xml','zero_tests',
    'duplicate_collection_ids','duplicate_xml_ids','invalid_coverage','duplicate_coverage',
    'missing_artifact','modified_artifact','incorrect_hash','severity_mismatch',
    'failed_subprocess','missing_required_check','collection_mismatch','skipped_test',
    'failed_test','xml_counter_mismatch','duplicate_findings','invalid_severity',
    'invalid_exit_code_type','unsealed_artifact','untrusted_checkpoint','duplicate_json_keys',
    'invalid_coverage_status','finding_anchor_mismatch','missing_finding_fields','extra_ignored_source',
    'execution_record_mismatch','missing_execution_record','stored_gate_mismatch','invalid_check_kind',
])
def test_rejects_negative_controls(bundle,case):
    out,root,anchor=bundle
    seal=True
    if case=='empty_json': (out/'checks.json').write_text('{}',encoding='utf-8')
    elif case=='empty_subchecks':edit(out/'checks.json',lambda v:v.update(checks=[]))
    elif case=='empty_findings':edit(out/'findings.json',lambda v:v.update(findings=[]))
    elif case=='invalid_xml':(out/'full.xml').write_text('not XML',encoding='utf-8')
    elif case=='zero_tests':(out/'full.xml').write_text('<testsuites><testsuite tests="0" failures="0" errors="0" skipped="0"/></testsuites>',encoding='utf-8')
    elif case=='duplicate_collection_ids':edit(out/'full_collection.json',lambda v:v['nodeids'].append(v['nodeids'][0]))
    elif case=='duplicate_xml_ids':
        text=(out/'full.xml').read_text();(out/'full.xml').write_text(text.replace('name="test_two"','name="test_one"'))
    elif case=='invalid_coverage':edit(out/'coverage.json',lambda v:v[0].update(name='invented group'))
    elif case=='duplicate_coverage':edit(out/'coverage.json',lambda v:v.append(v[0]))
    elif case=='missing_artifact':(out/'dependencies.log').unlink();seal=False
    elif case=='modified_artifact':(out/'dependencies.log').write_text('changed');seal=False
    elif case=='incorrect_hash':edit(out/'artifact_manifest.json',lambda v:v['files']['dependencies.log'].update(sha256='0'*64));seal=False
    elif case=='severity_mismatch':edit(out/'findings.json',lambda v:v['severity_counts'].update(High=0))
    elif case=='failed_subprocess':edit(out/'checks.json',lambda v:next(r for r in v['checks'] if r['id']=='dependencies').update(exit_code=1))
    elif case=='missing_required_check':edit(out/'checks.json',lambda v:v['checks'].pop())
    elif case=='collection_mismatch':edit(out/'full_execution_collection.json',lambda v:v['nodeids'].pop())
    elif case in ['skipped_test','failed_test']:
        text=(out/'full.xml').read_text();tag='skipped' if case=='skipped_test' else 'failure'
        (out/'full.xml').write_text(text.replace('name="test_two"/>',f'name="test_two"><{tag}/></testcase>'))
    elif case=='xml_counter_mismatch':
        text=(out/'full.xml').read_text();(out/'full.xml').write_text(text.replace('tests="2"','tests="3"'))
    elif case=='duplicate_findings':edit(out/'findings.json',lambda v:v['findings'].append(v['findings'][0]))
    elif case=='invalid_severity':edit(out/'findings.json',lambda v:v['findings'][0].update(severity='Severe'))
    elif case=='invalid_exit_code_type':edit(out/'checks.json',lambda v:v['checks'][0].update(exit_code=False))
    elif case=='unsealed_artifact':(out/'unsealed.json').write_text('{}');seal=False
    elif case=='untrusted_checkpoint':anchor='0'*64
    elif case=='duplicate_json_keys':(out/'findings.json').write_text('{"findings": [], "findings": []}')
    elif case=='invalid_coverage_status':edit(out/'coverage.json',lambda v:v[0].update(status='invented'))
    elif case=='finding_anchor_mismatch':edit(out/'findings.json',lambda v:v['findings'][0]['source_location'].update(snippet='wrong source'))
    elif case=='missing_finding_fields':edit(out/'findings.json',lambda v:v['findings'][0].pop('containment'))
    elif case=='extra_ignored_source':
        (root/'ignored').mkdir();(root/'ignored/hidden.py').write_text('hidden = True')
    elif case=='execution_record_mismatch':edit(out/'dependencies.json',lambda v:v.update(exit_code=1,status='failed'))
    elif case=='missing_execution_record':(out/'dependencies.json').unlink()
    elif case=='stored_gate_mismatch':(out/'acceptance_gate.json').write_text('{"status":"FAIL"}')
    elif case=='invalid_check_kind':edit(out/'checks.json',lambda v:v['checks'][0].update(kind='invented'))
    if seal:reseal(out)
    with pytest.raises(EvidenceError):validate_bundle(out,root,anchor)


@pytest.mark.parametrize('valid',[True,False])
def test_cli_exit_code_matches_actual_validation(bundle,valid):
    out,root,anchor=bundle
    if not valid:(out/'full.xml').unlink()
    run=subprocess.run([sys.executable,'-m','audit_tools.phase13_1.validator','--run-dir',str(out),
                        '--workspace',str(root),'--expected-baseline-sha256',anchor],capture_output=True,text=True)
    assert run.returncode==(0 if valid else 1)
    assert json.loads(run.stdout)['status']==('PASS' if valid else 'FAIL')


def test_stored_gate_matches_recomputed_evidence(bundle):
    out,root,anchor=bundle
    result=validate_bundle(out,root,anchor)
    (out/'acceptance_gate.json').write_text(json.dumps(result),encoding='utf-8')
    reseal(out)
    assert validate_bundle(out,root,anchor)==result
