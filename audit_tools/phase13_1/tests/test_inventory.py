from pathlib import Path
import pytest
from audit_tools.phase13_1.inventory import verify_inventory
from audit_tools.phase13_1.tests.conftest import git


def test_unchanged_inventory(sandbox):
    root,baseline=sandbox
    assert verify_inventory(root,baseline)['status']=='passed'


@pytest.mark.parametrize('case',['tracked','untracked','ignored','changed','deleted','renamed','cache_source','output_source'])
def test_detects_source_changes_even_when_ignored(sandbox,case):
    root,baseline=sandbox
    original=root/'src/base.py'
    if case=='changed': original.write_text('value = 2\n')
    elif case=='deleted': original.unlink()
    elif case=='renamed': original.rename(root/'src/renamed.py')
    else:
        name={'ignored':'ignored/new.py','cache_source':'src/__pycache__/hidden.py',
              'output_source':'reports/phase13_remediation/run/hidden.py'}.get(case,'src/new.py')
        path=root/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text('new = True\n')
        if case=='tracked':git(root,'add',name)
    report=verify_inventory(root,baseline)
    assert report['status']=='failed'
    if case=='ignored':assert 'ignored/new.py' in report['git']['ignored']
    if case=='untracked':assert 'src/new.py' in report['git']['untracked']
    if case=='tracked':assert 'src/new.py' in report['git']['tracked']
    if case=='renamed':assert report['possible_renames']==[{'from':'src/base.py','to':'src/renamed.py'}]


def test_declared_namespace_and_bytecode_cache_are_allowed(sandbox):
    root,baseline=sandbox
    for name in ['audit_tools/phase13_1/new.py','reports/phase13_remediation/run/log.json','src/__pycache__/cache.pyc']:
        path=root/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text('fixture')
    assert verify_inventory(root,baseline)['status']=='passed'
