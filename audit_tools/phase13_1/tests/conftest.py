"""Tiny evidence contracts, not replacement VN2 data."""
from copy import deepcopy
from pathlib import Path
import subprocess
import pytest
from audit_tools.phase13_1.contracts import COVERAGE, REQUIRED_CHECKS, SCHEMA_VERSION, SUBPROCESS_CHECKS, sha256
from audit_tools.phase13_1.publication import manifest, write_json
from audit_tools.phase13_1.reporting import render_report


def git(root: Path, *args: str) -> str:
    return subprocess.check_output(['git','-c','gc.auto=0',*args],cwd=root,text=True,stderr=subprocess.STDOUT).strip()


@pytest.fixture
def sandbox(tmp_path):
    root=tmp_path/'workspace';root.mkdir()
    git(root,'init','-q')
    (root/'src').mkdir()
    (root/'src/base.py').write_text('value = 1\n',encoding='utf-8')
    (root/'.gitignore').write_text('ignored/\noutputs/\n',encoding='utf-8')
    git(root,'add','.')
    git(root,'-c','user.name=Audit Test','-c','user.email=audit@vn2.local','commit','-qm','fixture')
    git(root,'tag','v1-freeze-20261201')
    baseline={p.relative_to(root).as_posix():sha256(p) for p in [root/'src/base.py',root/'.gitignore']}
    return root,baseline


@pytest.fixture
def bundle(tmp_path,sandbox):
    root,baseline=sandbox
    out=tmp_path/'bundle';out.mkdir()
    write_json(out/'integrity_before.json',{'files':baseline,'freeze':git(root,'rev-parse','v1-freeze-20261201')})
    anchor=sha256(out/'integrity_before.json')
    write_json(out/'tool_source.json',{'files':{'src/base.py':baseline['src/base.py']}})
    item={'id':'F1','severity':'High','file':'src/base.py',
          'source_location':{'line':1,'snippet':'value = 1','sha256':baseline['src/base.py']},
          'evidence':'fixture evidence','reproduction':'fixture command','impact':'test impact',
          'proposed_fix':'test fix','acceptance_criteria':'test acceptance','owner_phase':15,
          'containment':'fixture scope','status':'open_contained'}
    register={'findings':[item],'severity_counts':{'Critical':0,'High':1,'Medium':0,'Low':0}}
    write_json(out/'findings.json',register)
    write_json(out/'coverage.json',[{'group':i,'name':n,'status':'PARTIAL','evidence':'fixture','findings':['F1']} for i,n in enumerate(COVERAGE,1)])
    ids=['tests/test_example.py::test_one','tests/test_example.py::test_two']
    spec={}
    for name in ['regression','full']:
        for suffix in ['collection','execution_collection']:
            write_json(out/f'{name}_{suffix}.json',{'schema_version':SCHEMA_VERSION,'nodeids':ids})
        (out/f'{name}.xml').write_text('<testsuites><testsuite tests="2" failures="0" errors="0" skipped="0"><testcase classname="tests.test_example" name="test_one"/><testcase classname="tests.test_example" name="test_two"/></testsuite></testsuites>',encoding='utf-8')
        spec[name]={'collection':f'{name}_collection.json','execution_collection':f'{name}_execution_collection.json','xml':f'{name}.xml'}
    checks=[]
    for key in sorted(REQUIRED_CHECKS):
        (out/f'{key}.log').write_text('fixture output\n',encoding='utf-8')
        row={'id':key,'kind':'subprocess' if key in SUBPROCESS_CHECKS else 'in_process','status':'passed',
             'exit_code':0 if key in SUBPROCESS_CHECKS else None,'seconds':0.1,'command':['fixture',key],
             'log':f'{key}.log','record':f'{key}.json'}
        checks.append(row);write_json(out/f'{key}.json',row)
    write_json(out/'checks.json',{'schema_version':SCHEMA_VERSION,'checks':checks,'test_runs':spec})
    write_json(out/'integrity_verification.json',{'status':'passed',**{key:{'status':'passed'} for key in ['before_after','baseline','legacy_manifests','freeze_tag']}})
    write_json(out/'protocol_verification.json',{'status':'passed','checks':{'arithmetic':True}})
    render_report(out,register)
    manifest(out)
    return out,root,anchor
