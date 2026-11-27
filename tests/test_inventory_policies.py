import numpy as np
import pandas as pd
import pytest
from src.inventory_state import InventoryState
from src.policies import PolicySpec,decide,project_inventory
from src.order_explanation import explain_orders


def state():
    index=pd.MultiIndex.from_tuples([(1,2)],names=['Store','Product'])
    s=lambda x:pd.Series([x],index=index)
    return InventoryState(0,s(2),{1:s(1),2:s(4)})


def test_hand_projection_and_no_backlog():
    f=np.array([[5.,1.,4.]])
    projected,lost=project_inventory(state(),f)
    assert projected.tolist()==[3] and lost.tolist()==[2]
    q={.1:f*.5,.5:f,.9:f*1.5}
    d=decide(PolicySpec('projected',1),state(),f,q)
    assert d.Orders.tolist()==[1] and d.inventory_position.tolist()==[7]
    assert explain_orders(d,PolicySpec('projected',1),'2024-04-08').receipt_week.iloc[0]==pd.Timestamp('2024-04-29')


@pytest.mark.parametrize('family',['fixed_wos','order_up_to','safety_stock','projected','quantile'])
def test_nonnegative_integer_orders_and_zero(family):
    f=np.zeros((1,3)); q={a:f.copy() for a in [.1,.5,.9]}
    d=decide(PolicySpec(family),state(),f,q)
    assert d.Orders.eq(0).all() and pd.api.types.is_integer_dtype(d.Orders)


def test_coverage_and_safety_arithmetic():
    f=np.array([[5.,1.,4.]]); q={.1:f*.5,.5:f,.9:f*1.5}
    assert decide(PolicySpec('order_up_to',2.5),state(),f,q).Orders.iloc[0]==1
    assert decide(PolicySpec('fixed_wos',3),state(),f,q).Orders.iloc[0]==8
    assert decide(PolicySpec('safety_stock',3,1),state(),f,q).Orders.iloc[0]==8
    with pytest.raises(ValueError): decide(PolicySpec('order_up_to',4),state(),f,q)
    with pytest.raises(ValueError): decide(PolicySpec('projected'),state(),f,{.1:f*2,.5:f,.9:f})
