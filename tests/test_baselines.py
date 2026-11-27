import numpy as np
import pytest
from src.baselines import forecast


@pytest.mark.parametrize('model',['naive','ma_4','ma_13','ma_26','seasonal_naive','croston','sba','ets_ann'])
def test_zero_and_nonnegative(model):
    out=forecast(np.zeros((2,60)),model)
    assert out.shape==(2,3) and (out==0).all()
    assert (forecast(np.arange(60)[None,:],model)>=0).all()


def test_hand_values():
    x=np.array([[0,2,0,4]])
    assert forecast(x,'naive')[0].tolist()==[4,4,4]
    assert forecast(x,'ma_4')[0].tolist()==[1.5]*3
    # first positive index1: size2,interval2. Next event gap2; size2.2/interval2.
    np.testing.assert_allclose(forecast(x,'croston'),[[1.1]*3])
    np.testing.assert_allclose(forecast(x,'sba'),[[1.045]*3])
    np.testing.assert_allclose(forecast([[2,4]],'ets_ann'),[[2.2]*3])
    assert forecast(np.arange(60)[None,:],'seasonal_naive')[0].tolist()==[8,9,10]


def test_missing_rejected():
    with pytest.raises(ValueError): forecast([[0,np.nan]],'naive')
