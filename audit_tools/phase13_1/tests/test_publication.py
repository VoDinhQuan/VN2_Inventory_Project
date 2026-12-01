import pytest
from audit_tools.phase13_1.contracts import EvidenceError
from audit_tools.phase13_1.publication import Run, WORKSPACE, manifest, run_id, safe_output, write_json


def test_second_run_cannot_overwrite_sentinel(tmp_path):
    with Run(tmp_path/'runs','same') as run:
        (run.stage/'sentinel.txt').write_text('preserve')
        manifest(run.stage)
        accepted=run.publish()
    with pytest.raises(EvidenceError):
        with Run(tmp_path/'runs','same'):pass
    assert (accepted/'sentinel.txt').read_text()=='preserve'
    with pytest.raises(EvidenceError):write_json(accepted/'extra.json',{'new':True})
    assert not (accepted/'extra.json').exists()


def test_partial_failure_preserved_without_success_manifest(tmp_path):
    with Run(tmp_path/'runs','accepted') as run:
        (run.stage/'sentinel.txt').write_text('preserve');manifest(run.stage);accepted=run.publish()
    with pytest.raises(RuntimeError):
        with Run(tmp_path/'runs','failed') as run:
            (run.stage/'partial.log').write_text('failure evidence')
            manifest(run.stage)
            (run.stage/'acceptance_gate.json').write_text('{"status":"PASS"}')
            raise RuntimeError('injected failure')
    failed=tmp_path/'runs/failures/failed'
    assert (failed/'failure.json').is_file() and (failed/'partial.log').is_file()
    assert not (failed/'artifact_manifest.json').exists() and not (failed/'acceptance_gate.json').exists()
    from audit_tools.phase13_1.validator import validate_manifest
    assert 'failure.log' in validate_manifest(failed,'failure_manifest.json')
    assert not (tmp_path/'runs/failed').exists()
    assert (accepted/'sentinel.txt').read_text()=='preserve'
    with pytest.raises(EvidenceError):
        with Run(tmp_path/'runs','failed'):pass


def test_run_id_unique_and_reservation_exclusive(tmp_path):
    assert len({run_id() for _ in range(1000)})==1000
    with Run(tmp_path/'runs','reserved') as first:
        with pytest.raises(EvidenceError):
            with Run(tmp_path/'runs','reserved'):pass
        manifest(first.stage);first.publish()


def test_refuse_frozen_output_namespace(tmp_path):
    with pytest.raises(EvidenceError):Run(tmp_path/'reports/phase13','bad',workspace=tmp_path)
    with pytest.raises(EvidenceError):Run(tmp_path/'models','bad',workspace=tmp_path)


def test_default_direct_api_cannot_bypass_real_frozen_boundary(tmp_path):
    # Check refusal before any I/O; do not place a fixture in actual research source.
    forbidden=WORKSPACE/'reports/phase13'
    with pytest.raises(EvidenceError):Run(forbidden,'must_not_create')
    with pytest.raises(EvidenceError):Run(forbidden,'must_not_create',workspace=tmp_path)
    with pytest.raises(EvidenceError):write_json(forbidden/'must_not_create.json',{'fixture':True})
    assert not (forbidden/'must_not_create.json').exists()


def test_direct_report_api_refuses_frozen_directory():
    from audit_tools.phase13_1.reporting import render_report
    with pytest.raises(EvidenceError):render_report(WORKSPACE/'reports/phase13',{})


def test_safe_output_custom_workspace_and_failed_preflight(tmp_path):
    with pytest.raises(EvidenceError):safe_output(tmp_path/'src',workspace=tmp_path)
    with pytest.raises(FileNotFoundError):
        with Run(tmp_path/'runs','preflight'):
            (tmp_path/'missing_checkpoint.json').read_text()
    failed=tmp_path/'runs/failures/preflight'
    assert (failed/'failure.log').exists() and not (failed/'artifact_manifest.json').exists()
