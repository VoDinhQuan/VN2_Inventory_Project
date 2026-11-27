import pandas as pd
import numpy as np
import pytest
from src.metrics import metrics


def test_hand_metrics():
    m=metrics(pd.DataFrame({'actual':[0,4],'prediction':[2,2],'mase_scale':[2,2]}))
    assert m['MAE']==2 and m['RMSE']==2 and m['WAPE']==1 and m['Bias']==0 and m['MASE']==1


def test_undefined_denominators():
    m=metrics(pd.DataFrame({'actual':[0,0],'prediction':[0,1],'mase_scale':[0,np.nan]}))
    assert np.isnan(m['WAPE']) and np.isnan(m['MASE']) and m['valid_mase_count']==0
