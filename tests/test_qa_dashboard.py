"""Missing artifacts/results and empty filtered pages must fail visibly, never fabricate."""
from pathlib import Path
from datetime import date
import pandas as pd
from streamlit.testing.v1 import AppTest
from src.config import ROOT
from src.database import initialize


def test_demand_no_historical_data_with_store_filter():
    app=AppTest.from_file(str(ROOT/'dashboard/app.py'),default_timeout=90).run()
    app.selectbox(key='scope_store').select(0).run()
    app.date_input(key='scope_dates').set_value((date(2024,4,15),date(2024,6,3))).run()
    app.switch_page('pages/views/demand.py').run()
    assert not app.exception and not app.error and any('Không đủ lịch sử' in n.value for n in app.info)


def test_experiments_not_created_yet(tmp_path,monkeypatch):
    db=initialize(tmp_path/'empty.sqlite3');monkeypatch.setenv('VN2_DB_PATH',str(db))
    app=AppTest.from_file(str(ROOT/'dashboard/app.py'),default_timeout=90).run()
    assert not app.exception and any('chưa có thực nghiệm' in n.value for n in app.error)


def test_missing_model_artifact_is_actionable(monkeypatch):
    from dashboard.services import decisions
    def missing(*args,**kwargs):raise FileNotFoundError('Thiếu model artifact kiểm thử; không tạo dữ liệu thay thế.')
    monkeypatch.setattr(decisions,'_predictor',missing)
    decisions.trace.clear()
    app=AppTest.from_file(str(ROOT/'dashboard/app.py'),default_timeout=90).run()
    run=app.session_state['scope']['run_id'].rsplit('/',1)[0]+'/EXP08N'
    app.selectbox(key='scope_run').select(run).run();app.switch_page('pages/views/orders.py').run()
    assert not app.exception and any('Thiếu model artifact' in n.value for n in app.error)


def test_shap_provenance_is_rolling_not_final():
    from dashboard.services.data import explanation_provenance
    info=explanation_provenance('lightgbm_raw_scale0')
    assert info=={'fit_cutoff':'2024-03-11','sample_origin':'2024-03-18','version_scope':'rolling_oof','horizon':'H1'}
