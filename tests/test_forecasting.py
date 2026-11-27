import numpy as np
import pandas as pd
import pytest
from src.forecasting import feature_panel,InputSchema
from src.feature_pipeline import FeaturePipeline
from src.models.quantile_model import rearrange


def fixture():
    return pd.DataFrame({'Store':1,'Product':2,'date':pd.date_range('2022-01-03',periods=70,freq='W-MON'),
        'sales':np.arange(70)%7,'in_stock':[True,True,False,True,True]*14,
        **{k:1 for k in ['ProductGroup','Division','Department','DepartmentGroup','StoreFormat','Format']}})


@pytest.mark.parametrize('method',['raw','mask'])
@pytest.mark.parametrize('scaling',[False,True])
def test_vectorized_matches_phase4_and_future_perturbation(method,scaling):
    data=fixture(); origin=data.date.iloc[60]
    p=FeaturePipeline(); p.config.update(method=method,scaling=scaling)
    expected=p.inference(data,origin)
    panel=feature_panel(data,method,scaling)
    actual=panel.loc[panel.forecast_origin.eq(origin),expected.columns].reset_index(drop=True)
    pd.testing.assert_frame_equal(actual,expected.reset_index(drop=True),check_dtype=False,check_exact=False,atol=1e-12)
    changed=data.copy(); changed.loc[changed.date.gt(origin),'sales']=999
    changed.loc[changed.date.gt(origin),'in_stock']=False
    other=feature_panel(changed,method,scaling)
    pd.testing.assert_frame_equal(actual,other.loc[other.forecast_origin.eq(origin),expected.columns].reset_index(drop=True),check_dtype=False)


def test_schema_training_vocab_and_excludes_labels():
    data=feature_panel(fixture(),'raw',False)
    schema=InputSchema().fit(data.loc[data.Store.eq(1)])
    changed=data.head(3).copy(); changed['Store']=999
    assert schema.transform(changed,'lightgbm').Store.isna().all()
    assert schema.transform(changed,'catboost').Store.eq('__unknown__').all()
    assert not {'target_observed','target_scaled','target_proxy','target_week','forecast_origin'}&set(schema.columns)


def test_quantile_crossing():
    corrected,n=rearrange(np.array([[3.,1.,2.],[0.,2.,4.]]))
    assert n==1
    np.testing.assert_array_equal(corrected,[[1,2,3],[0,2,4]])
