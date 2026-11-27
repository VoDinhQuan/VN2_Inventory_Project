import pandas as pd
import pytest
from src.feature_pipeline import FeaturePipeline


def data():
    return pd.DataFrame({'Store':1,'Product':2,'date':pd.date_range('2023-01-02',periods=12,freq='W-MON'),
                         'sales':[2,4,0,3,0,5,6,1,8,9,2,4],'in_stock':[True,True,False,True]*3})


@pytest.mark.parametrize('method',['raw','mask','weight','historical'])
def test_future_perturbation_all_prediction_inputs(method):
    d=data(); cutoff='2023-02-13'
    changed=d.copy(); future=changed.date.gt(cutoff)
    changed.loc[future,'sales']=9999
    changed.loc[future,'in_stock']=False
    p=FeaturePipeline({'method':method})
    pd.testing.assert_frame_equal(p.processed(d,cutoff),p.processed(changed,cutoff))
    pd.testing.assert_frame_equal(p.inference(d,cutoff),p.inference(changed,cutoff))
    # Also prove labels and earlier inputs in a complete training request are stable.
    pd.testing.assert_frame_equal(p.training(d,['2023-01-23'],cutoff),p.training(changed,['2023-01-23'],cutoff))


def test_no_new_official_flags_scenario_without_reading_test():
    d=data(); p=FeaturePipeline({'method':'historical'})
    a=p.inference(d,'2023-03-20',flags_available_through='2023-02-13')
    changed=d.copy(); changed.loc[changed.date.gt('2023-02-13'),'in_stock']=False
    b=p.inference(changed,'2023-03-20',flags_available_through='2023-02-13')
    pd.testing.assert_frame_equal(a,b)
    assert a.flag_missing_ratio_13.iloc[0]==pytest.approx(5/12)


def test_known_lags_scaling_and_training_inference_agree():
    d=data(); p=FeaturePipeline({'method':'raw','scaling':True,'scale_window':2,'lags':[1,2]})
    x=p.inference(d,'2023-01-09')
    assert x.scale.iloc[0]==3
    assert x.lag_1.iloc[0]==pytest.approx(4/3)
    assert x.lag_2.iloc[0]==pytest.approx(2/3)
    train=p.training(d,['2023-01-09'],'2023-01-30')
    pd.testing.assert_frame_equal(train[x.columns].reset_index(drop=True),x.reset_index(drop=True))


def test_ablation_disables_groups():
    x=FeaturePipeline({'method':'raw','scaling':False,'stockout_features':False,'hierarchy':False}).inference(data(),'2023-01-30')
    assert x.scale.eq(1).all()
    assert 'stockout_ratio_13' not in x
