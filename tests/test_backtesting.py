import pandas as pd
import numpy as np
from src.backtesting import rolling_predictions,inventory_validation


def example():
    return pd.DataFrame({'Store':1,'Product':2,'date':pd.date_range('2021-04-12',periods=60,freq='W-MON'),
                         'sales':np.arange(60),'split':'historical'})


def test_same_alignment_and_future_perturbation():
    config={'initial_training':55,'validation_weeks':5,'horizons':[1,2,3],'moving_average_windows':[4,13,26],'alpha':.1}
    data=example(); a=rolling_predictions(data,config)
    assert a.forecast_origin.nunique()==3
    assert a.groupby('model').size().eq(9).all()
    assert (a.target_week-a.forecast_origin).dt.days.eq(a.horizon*7).all()
    changed=data.copy(); cutoff=data.date.iloc[54]; changed.loc[changed.date.gt(cutoff),'sales']=999
    b=rolling_predictions(changed,config)
    cols=['model','forecast_origin','horizon','prediction','mase_scale','demand_pattern']
    pd.testing.assert_frame_equal(a.loc[a.forecast_origin.eq(cutoff),cols],b.loc[b.forecast_origin.eq(cutoff),cols])
    assert a.loc[a.forecast_origin.eq(cutoff),'mase_scale'].eq(1).all()


def test_inventory_common_warmup():
    config={'initial_training':55,'validation_weeks':5,'warmup_weeks':3,'alpha':.1}
    summary,paths=inventory_validation(example(),config,['naive','ma_13'])
    warm=paths.loc[paths.phase.eq('warmup')].drop(columns='model')
    pd.testing.assert_frame_equal(warm.iloc[:3].reset_index(drop=True),warm.iloc[3:].reset_index(drop=True))
    assert summary.total_cost.ge(0).all()
    assert paths.loc[paths.phase.eq('validation')].groupby('model').size().eq(5).all()
