import pandas as pd
import pytest
from src.feature_pipeline import FeaturePipeline


def test_direct_horizons_and_training_cutoff():
    data=pd.DataFrame({'Store':1,'Product':2,'date':pd.date_range('2023-01-02',periods=5,freq='W-MON'),
                       'sales':[10,20,30,40,50],'in_stock':True})
    p=FeaturePipeline({'method':'raw','scaling':False})
    t=p.training(data,['2023-01-02','2023-01-16'],'2023-01-23')
    assert t.target_observed.tolist()==[20,30,40,40]
    assert t.horizon.tolist()==[1,2,3,1]
    assert t.target_week.le(pd.Timestamp('2023-01-23')).all()
    assert (t.target_week-t.forecast_origin).dt.days.tolist()==[7,14,21,7]
    assert 'target_observed' not in p.inference(data,'2023-01-23')
    with pytest.raises(ValueError):
        p.training(data,['2023-01-30'],'2023-01-23')
