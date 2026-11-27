import numpy as np
import pandas as pd
import pytest
from src.forecasting import feature_panel
from src.model_training import fit_model,predict
from src.model_registry import save_bundle,load_bundle
from src.explainability import explain


@pytest.mark.parametrize('family',['lightgbm','catboost'])
def test_fit_cutoff_roundtrip_shap_and_prediction_invariance(tmp_path,family):
    dates=pd.date_range('2022-01-03',periods=30,freq='W-MON')
    rows=[]
    for product in range(3):
        rows.append(pd.DataFrame({'Store':1,'Product':product,'date':dates,'sales':(np.arange(30)+product)%6,'in_stock':True,
          **{k:1 for k in ['ProductGroup','Division','Department','DepartmentGroup','StoreFormat','Format']}}))
    data=pd.concat(rows); panel=feature_panel(data,'raw',True); panel=panel.loc[panel.horizon.eq(1)]
    params={'num_leaves':7,'learning_rate':.1} if family=='lightgbm' else {'depth':3,'learning_rate':.1}
    cutoff=dates[24]; bundle=fit_model(panel,cutoff,family,params)
    evaluation=panel.loc[panel.forecast_origin.eq(cutoff)]
    predictions=predict(bundle,evaluation)
    changed=panel.copy(); changed.loc[changed.target_week.gt(cutoff),'target_scaled']=99999
    other=fit_model(changed,cutoff,family,params)
    np.testing.assert_allclose(predictions,predict(other,evaluation),atol=1e-12)
    save_bundle(tmp_path/'model.joblib',bundle)
    np.testing.assert_allclose(predictions,predict(load_bundle(tmp_path/'model.joblib'),evaluation))
    importance,shap=explain(bundle,evaluation)
    assert len(importance)==len(bundle['schema'].columns) and len(shap)==3
    assert np.isfinite(predictions).all() and (predictions>=0).all()
