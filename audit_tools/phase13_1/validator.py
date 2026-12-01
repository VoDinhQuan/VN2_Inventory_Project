"""Acceptance validator 13.1; consumes verifiable evidence, never legacy PASS flags."""
from __future__ import annotations

from pathlib import Path
import re
import xml.etree.ElementTree as ET
from .contracts import (COVERAGE, REQUIRED_CHECKS, SCHEMA_VERSION, SUBPROCESS_CHECKS, EvidenceError, finite_nonnegative, integer,
                        nonempty, obj, read_json, relative_path, require, severity_counts, sha256, string)
from .reporting import verify_report
from .inventory import verify_inventory
import subprocess


def validate_manifest(folder: Path, name: str) -> set[str]:
    data = obj(read_json(folder/name), {'schema_version','files'}, 'artifact manifest')
    require(data['schema_version'] == SCHEMA_VERSION, 'Unsupported manifest version')
    files = obj(data['files'], set(), 'manifest files')
    require(name not in files, 'Manifest cannot hash itself')
    for relative, item in files.items():
        path = relative_path(folder, relative)
        obj(item, {'sha256','bytes'}, 'manifest record')
        require(bool(re.fullmatch('[a-f0-9]{64}', string(item['sha256'],'SHA256'))), 'Invalid SHA256')
        integer(item['bytes'],'artifact bytes')
        require(path.is_file(), f'Missing artifact: {relative}')
        require(path.stat().st_size == item['bytes'] and sha256(path) == item['sha256'],
                f'Modified artifact or incorrect hash: {relative}')
    actual = {p.relative_to(folder).as_posix() for p in folder.rglob('*') if p.is_file()}
    require(actual == set(files)|{name}, 'Unsealed or missing evidence files')
    return set(files)


def _xml_identity(nodeid: str) -> tuple[str, str]:
    parts = nodeid.split('::')
    require(len(parts) >= 2 and parts[0].endswith('.py'), 'Unsupported collection ID')
    classname = parts[0][:-3].replace('/', '.').replace('\\','.')
    if len(parts)>2:
        classname += '.'+'.'.join(parts[1:-1])
    return classname, parts[-1]


def validate_tests(folder: Path, spec: dict, sealed: set[str]) -> dict:
    obj(spec, {'collection','execution_collection','xml'}, 'test run')
    def collection(key: str) -> list[str]:
        require(spec[key] in sealed, 'Unsealed test collection')
        value = obj(read_json(relative_path(folder,spec[key])), {'schema_version','nodeids'}, 'collection')
        require(value['schema_version']==SCHEMA_VERSION,'Unsupported collection version')
        ids = nonempty(value['nodeids'], 'test collection')
        for item in ids: string(item,'nodeid')
        require(len(set(ids)) == len(ids), 'Duplicate test IDs in collection')
        return ids
    ids = collection('collection')
    executed = collection('execution_collection')
    require(set(ids) == set(executed), 'Collection changed between collection and execution')
    require(spec['xml'] in sealed, 'Unsealed pytest XML')
    try:
        tree = ET.parse(relative_path(folder,spec['xml'])).getroot()
    except (OSError, ET.ParseError) as error:
        raise EvidenceError('Invalid XML pytest report') from error
    require(tree.tag in {'testsuites','testsuite'}, 'Invalid pytest XML root')
    cases = list(tree.iter('testcase'))
    require(bool(cases), 'Zero executed tests')
    actual = [(c.get('classname'),c.get('name')) for c in cases]
    require(len(actual) == len(set(actual)), 'Duplicate test IDs in XML')
    expected = [_xml_identity(x) for x in ids]
    require(len(set(expected)) == len(expected), 'Ambiguous collected identities')
    require(set(actual) == set(expected), 'XML differs from test collection')
    for tag in ['failure','error','skipped']:
        require(not list(tree.iter(tag)), f'Pytest {tag} detected')
    suites = list(tree.iter('testsuite'))
    require(bool(suites), 'No pytest suites')
    total=0
    for suite in suites:
        for key in ['tests','failures','errors','skipped']:
            raw=suite.get(key)
            require(raw is not None and raw.isdigit(), 'Missing/invalid XML counters')
            require(int(raw)==(len(suite.findall('testcase')) if key=='tests' else 0), 'XML counters inconsistent')
        total += int(suite.get('tests'))
    require(total==len(cases), 'XML suite totals inconsistent')
    return {'collected':len(ids),'executed':len(cases),'passed':len(cases),'failed':0,'errors':0,'skipped':0}


def validate_bundle(folder: Path, workspace: Path, expected_baseline_sha256: str,
                    manifest_name: str = 'artifact_manifest.json') -> dict:
    """Raise EvidenceError on any missing evidence or mismatch; no partial TRUE defaults."""
    sealed = validate_manifest(folder,manifest_name)
    def data(name: str):
        require(name in sealed, f'Unsealed required artifact: {name}')
        return read_json(folder/name)
    require('integrity_before.json' in sealed, 'Missing protected checkpoint')
    require(sha256(folder/'integrity_before.json')==expected_baseline_sha256, 'Protected checkpoint trust anchor mismatch')
    checkpoint=obj(data('integrity_before.json'),{'files','freeze'},'protected checkpoint')
    inventory=verify_inventory(workspace,checkpoint['files'],{'PROJECT_STATUS.md','CHANGELOG.md'})
    require(inventory['status']=='passed','Actual filesystem integrity failed')
    freeze=subprocess.run(['git','rev-parse','v1-freeze-20261201'],cwd=workspace,capture_output=True,text=True)
    require(freeze.returncode==0 and freeze.stdout.strip()==checkpoint['freeze'], 'Freeze tag mismatch')
    tool_source=obj(data('tool_source.json'),{'files'},'tool source')
    for path,digest in obj(tool_source['files'],set(),'tool source files').items():
        source=relative_path(workspace,path)
        require(source.is_file() and sha256(source)==digest,'Audit tool changed after tests')
    register = obj(data('findings.json'), {'findings','severity_counts'}, 'findings')
    counts = severity_counts(register['findings'])
    obj(register['severity_counts'], set(counts), 'severity counts')
    for value in register['severity_counts'].values(): integer(value,'severity count')
    require(counts == register['severity_counts'], 'Severity counts mismatch')
    for finding in register['findings']:
        required = {'id','severity','file','source_location','evidence','reproduction','impact','proposed_fix',
                    'acceptance_criteria','owner_phase','containment','status'}
        obj(finding,required,'finding record')
        for key in required-{'source_location','owner_phase'}: string(finding[key],key)
        location = obj(finding['source_location'], {'line','snippet','sha256'},'source location')
        integer(location['line'],'source line',1)
        string(location['snippet'],'source snippet')
        require(bool(re.fullmatch('[a-f0-9]{64}',string(location['sha256'],'source hash'))),'Invalid source hash')
        source=relative_path(workspace,finding['file'])
        require(source.is_file() and sha256(source)==location['sha256'],'Finding source hash mismatch')
        lines=source.read_text(encoding='utf-8-sig').splitlines()
        require(location['line']<=len(lines) and lines[location['line']-1].strip()==location['snippet'], 'Finding anchor mismatch')
        integer(finding['owner_phase'],'owner phase',1)
        if finding['severity']=='Critical':
            require(finding['status']=='resolved_verified','Unresolved Critical finding')
    coverage = nonempty(data('coverage.json'), 'coverage')
    ids=set(); names=set(); finding_ids={f['id'] for f in register['findings']}
    for row in coverage:
        obj(row,{'group','name','status','evidence','findings'}, 'coverage record')
        integer(row['group'],'coverage group',1)
        require(row['group'] not in ids and row['name'] not in names,'Duplicate coverage ID/name')
        ids.add(row['group']); names.add(row['name'])
        require(row['group']<=len(COVERAGE) and COVERAGE[row['group']-1]==row['name'],'Unknown coverage mapping')
        status=string(row['status'],'coverage status')
        require(status.split()[0] in {'PASS','PARTIAL','LIMITED'},'Invalid coverage status')
        string(row['evidence'],'coverage evidence')
        require(isinstance(row['findings'],list) and all(f in finding_ids for f in row['findings']), 'Unknown coverage finding')
    require(names==set(COVERAGE) and ids==set(range(1,len(COVERAGE)+1)), 'Missing required coverage groups')
    checks = obj(data('checks.json'), {'schema_version','checks','test_runs'}, 'checks')
    require(checks['schema_version']==SCHEMA_VERSION,'Unsupported checks version')
    seen={}
    for row in nonempty(checks['checks'],'subchecks'):
        obj(row,{'id','kind','status','exit_code','seconds','command','log','record'},'subcheck')
        key=string(row['id'],'check ID')
        require(key not in seen,'Duplicate check ID')
        seen[key]=row
        require(row['status']=='passed','Failed check')
        expected_kind='subprocess' if key in SUBPROCESS_CHECKS else 'in_process'
        require(row['kind']==expected_kind,'Check kind inconsistent')
        if row['kind']=='subprocess':
            require(type(row['exit_code']) is int and row['exit_code']==0,'Failed subprocess/check')
        else:
            require(row['exit_code'] is None,'In-process function must not fabricate subprocess exit code')
        finite_nonnegative(row['seconds'],'runtime')
        for part in nonempty(row['command'],'command'): string(part,'command argument')
        require(row['log'] in sealed,'Missing/unsealed execution log')
        require(row['record'] in sealed,'Missing/unsealed execution record')
        recorded=data(row['record'])
        import json
        require(json.dumps(recorded,sort_keys=True)==json.dumps(row,sort_keys=True),'Execution record differs from checks metadata')
    require(REQUIRED_CHECKS <= seen.keys(), 'Missing required checks')
    obj(checks['test_runs'],{'regression','full'},'test runs')
    results={k:validate_tests(folder,checks['test_runs'][k],sealed) for k in ['regression','full']}
    integrity = obj(data('integrity_verification.json'), {'status','before_after','baseline','legacy_manifests','freeze_tag'},'integrity')
    require(integrity['status']=='passed' and integrity['freeze_tag']['status']=='passed','Source or freeze integrity failed')
    for key in ['before_after','baseline','legacy_manifests']:
        require(integrity[key]['status']=='passed',f'Integrity failed: {key}')
    protocol=obj(data('protocol_verification.json'), {'status','checks'},'protocol')
    require(protocol['status']=='passed' and bool(protocol['checks']) and all(v is True for v in protocol['checks'].values()),'Protocol verification failed')
    summary=data('finding_summary.json')
    require('finding_report.md' in sealed,'Missing report Markdown')
    verify_report(folder,register,summary)
    result={'schema_version':SCHEMA_VERSION,'status':'PASS','severity_counts':counts,'finding_total':sum(counts.values()),
            'coverage_groups':len(coverage),'checks':sorted(seen),'test_runs':results,
            'v2_trained':False,'new_official_decisions':False}
    if 'acceptance_gate.json' in sealed:
        stored=obj(data('acceptance_gate.json'),set(result),'stored gate')
        require(all(stored[key]==value for key,value in result.items()),'Stored gate inconsistent with computed verdict')
        if 'run.json' in sealed:
            require(stored.get('run_id')==data('run.json')['run_id'],'Stored gate run ID mismatch')
    return result


def main() -> None:
    """Read-only CLI validation of an already published run; nonzero on any error."""
    import argparse
    import json
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-dir',type=Path,required=True)
    parser.add_argument('--workspace',type=Path,default=Path(__file__).resolve().parents[2])
    parser.add_argument('--expected-baseline-sha256',required=True)
    args=parser.parse_args()
    try:
        result=validate_bundle(args.run_dir,args.workspace,args.expected_baseline_sha256)
    except (EvidenceError,OSError,KeyError,TypeError,ValueError) as error:
        print(json.dumps({'status':'FAIL','error':str(error)},ensure_ascii=False))
        raise SystemExit(1) from error
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=='__main__':main()
