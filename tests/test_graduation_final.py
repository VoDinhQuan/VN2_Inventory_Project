"""Independent edge cases for the new read-only evidence tools; no fake research results."""
import numpy as np
import pandas as pd
import pytest

from scripts import verify_graduation_final as verifier
from scripts import build_graduation_report as builder


def test_metric_reference_expected_values_and_zero_denominator():
    result = verifier.calculate_metrics(np.array([3., 1.]), np.array([1., 2.]))
    assert result['MAE'] == 1.5
    assert result['RMSE'] == pytest.approx(np.sqrt(2.5))
    assert result['Bias'] == .5
    assert result['WAPE'] == 1.
    assert np.isnan(verifier.calculate_metrics(np.array([0., 1.]), np.array([0., 0.]))['WAPE'])
    with pytest.raises(ValueError):
        verifier.calculate_metrics(np.array([]), np.array([]))
    with pytest.raises(ValueError):
        verifier.calculate_metrics(np.array([1., np.nan]), np.array([1., 2.]))


def test_initial_pipeline_is_preserved_separately_from_generated_state():
    initial = pd.DataFrame({'store_id': [0], 'product_id': [7], 'forecast_origin': ['2024-04-08'],
                            'on_hand': [3], 'pipeline': [5]})
    states = pd.DataFrame({'store_id': [0], 'product_id': [7], 'forecast_origin': ['2024-04-15'], 'on_hand': [1]})
    pending = pd.DataFrame({'store_id': [0], 'product_id': [7], 'forecast_origin': ['2024-04-15'], 'pipeline': [2]})
    combined, pipeline = verifier.with_initial_snapshot(states, pending, initial)
    assert combined.on_hand.tolist() == [3, 1]
    assert pipeline.pipeline.tolist() == [5, 2]
    assert states.on_hand.tolist() == [1] and pending.pipeline.tolist() == [2]
    with pytest.raises(ValueError):
        verifier.with_initial_snapshot(combined, pipeline, initial)


def test_changed_or_deleted_protected_source_fails(tmp_path, monkeypatch):
    monkeypatch.setattr(verifier, 'ROOT', tmp_path)
    p = tmp_path/'protected.py'
    p.write_text('original', encoding='utf-8')
    baseline = {'protected.py': verifier.sha256(p)}
    report = verifier.preserve_baseline(baseline)
    assert report['changed_protected'] == [] and report['protected_files'] == 1
    p.write_text('modified', encoding='utf-8')
    with pytest.raises(ValueError, match='Protected files changed'):
        verifier.preserve_baseline(baseline)
    p.unlink()
    with pytest.raises(ValueError, match='Protected files changed'):
        verifier.preserve_baseline(baseline)


def test_report_renderer_rejects_missing_or_malformed_bindings():
    text, bindings = builder.render_template('MAE {{F:m.MAE}}; {{T:results}}',
                                            {'F:m.MAE':'1,2500','T:results':'| A |\n| --- |\n| 1 |'})
    assert text.startswith('MAE 1,2500;') and len(bindings) == 2
    with pytest.raises(ValueError):builder.render_template('{{F:absent}}', {})
    with pytest.raises(ValueError):builder.render_template('{{not a token}}', {})
    with pytest.raises(ValueError):builder.render_template('{{F:empty}}', {'F:empty':''})


def test_report_locale_and_ambiguous_source_fail_closed(tmp_path, monkeypatch):
    assert builder.vi(1234.567,2)=='1.234,57'
    assert builder.vi(.125,1,100)=='12,5'
    assert builder.vi(float('nan'))=='—'
    monkeypatch.setattr(builder,'ROOT',tmp_path)
    p=tmp_path/'values.csv';p.write_text('model,score\na,3\na,4\n',encoding='utf-8')
    with pytest.raises(ValueError,match='exactly one'):
        builder.read_reference({'file':'values.csv','where':{'model':'a'},'column':'score'})


def test_original_sales_week_selector_does_not_use_first_inventory_row(tmp_path, monkeypatch):
    monkeypatch.setattr(builder, 'ROOT', tmp_path)
    p = tmp_path/'inventory.csv'
    p.write_text('file,weeks\nIn Stock.csv,0\nWeek 0 - 2024-04-08 - Sales.csv,157\n',encoding='utf-8')
    item = {'source':'inventory.csv','selector':'Week0Sales.weeks'}
    assert builder.read_reference(builder.legacy_reference(item)) == 157
    with pytest.raises(ValueError):builder.legacy_reference({'source':'inventory.csv','selector':'unknown'})
