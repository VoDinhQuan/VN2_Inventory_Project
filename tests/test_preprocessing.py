import numpy as np
import pandas as pd
import pytest
from src.preprocessing import preprocess
from src.stockout_handler import handle_stockouts


def example():
    return pd.DataFrame({'Store':1,'Product':2,'date':pd.date_range('2023-01-02',periods=5,freq='W-MON'),
                         'sales':[2,4,0,np.nan,0],'in_stock':[True,True,False,True,True]})


@pytest.mark.parametrize('method',['raw','mask','weight','historical'])
def test_raw_preserved_and_missing_not_zero(method):
    data=example()
    p=handle_stockouts(preprocess(data,'2023-01-30'),method)
    np.testing.assert_allclose(p.raw_sales.astype(float),[2,4,0,np.nan,0],equal_nan=True)
    assert pd.isna(p.effective_sales.iloc[3])
    assert p.zero_with_stock.iloc[4]
    assert p.suspected_censored.iloc[2]
    if method=='historical':
        assert p.effective_sales.iloc[2]==3
        assert p.is_imputed.iloc[2]
    if method=='mask':
        assert pd.isna(p.effective_sales.iloc[2])
    if method=='weight':
        assert p.observation_weight.tolist()==[1,1,.25,0,1]


def test_unavailable_flags_are_unknown_not_false():
    p=preprocess(example(),'2023-01-30','2023-01-09')
    assert p.in_stock.iloc[2:].isna().all()
    assert p.suspected_censored.iloc[2:].isna().all()
    assert handle_stockouts(p,'historical').effective_sales.iloc[2]==0


def test_no_donor_no_fabricated_estimate():
    d=example().iloc[:1].assign(in_stock=False,sales=0)
    p=handle_stockouts(preprocess(d,'2023-01-02'),'historical')
    assert pd.isna(p.effective_sales.iloc[0]) and not p.is_imputed.iloc[0]


def test_bad_flags_and_gaps_rejected():
    with pytest.raises(ValueError):
        preprocess(example().assign(in_stock='bad'),'2023-01-30')
    with pytest.raises(ValueError):
        preprocess(example().drop(index=2),'2023-01-30')
