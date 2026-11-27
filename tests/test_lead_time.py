"""Independent arrival-week and review-period expectations."""
import pandas as pd
import pytest

from src.inventory_engine import InventoryConfig, InventoryEngine
from src.inventory_state import InventoryState


def one(value):
    return pd.Series([value], index=pd.MultiIndex.from_tuples([(2, 3)], names=["Store", "Product"]))


@pytest.mark.parametrize("lead_time,receipts", [(0, [5, 0, 0, 0]), (1, [0, 5, 0, 0]),
                                               (2, [0, 0, 5, 0]), (3, [0, 0, 0, 5])])
def test_order_arrives_start_of_placement_plus_leadtime(lead_time, receipts):
    config = InventoryConfig(lead_time=lead_time, horizon=4, last_order_week=1, score_start=1)
    result = InventoryEngine(config).run(InventoryState(0, one(0)),
                                         pd.DataFrame({w: one(1) for w in range(1, 5)}), {1: one(5)})
    assert result.records.Receipts.tolist() == receipts
    assert result.records.Sales.tolist() == ([1] * (4 - lead_time) if lead_time == 0 else [0] * lead_time + [1] * (4 - lead_time))
    assert sum(receipts) == 5  # a single order is never received twice


def test_review_every_two_weeks_and_tail_no_orders():
    engine = InventoryEngine(InventoryConfig(review_period=2, horizon=7, last_order_week=5, score_start=1))
    initial = InventoryState(0, one(0))
    demand = pd.DataFrame({w: one(0) for w in range(1, 8)})
    result = engine.run(initial, demand, {1: one(2), 3: one(3), 5: one(4)})
    assert result.records.Receipts.tolist() == [0, 0, 2, 0, 3, 0, 4]
    assert result.records["End Inventory"].tolist() == [0, 0, 2, 2, 5, 5, 9]
    with pytest.raises(ValueError, match="not allowed"):
        engine.run(initial, demand, {2: one(1)})
    with pytest.raises(ValueError, match="not allowed"):
        engine.run(initial, demand, {7: one(1)})


def test_pipeline_merges_existing_receipt_and_new_order():
    engine = InventoryEngine(InventoryConfig(horizon=3, last_order_week=1, score_start=1))
    initial = InventoryState(0, one(0), {3: one(7)})
    result = engine.run(initial, pd.DataFrame({w: one(0) for w in [1, 2, 3]}), {1: one(5)})
    assert result.records.Receipts.tolist() == [0, 0, 12]
    assert result.states[-1].pipeline == {}
    assert result.states[-1].on_hand.iloc[0] == 12


def test_week1_week2_independent_of_new_orders():
    initial = InventoryState(0, one(1), {2: one(3)})
    demand = pd.DataFrame({w: one(5) for w in range(1, 9)})
    engine = InventoryEngine()
    a = engine.run(initial, demand, {})
    b = engine.run(initial, demand, {1: one(100), 2: one(200)})
    assert a.setup_cost == b.setup_cost == 6  # week1 lost4, week2 lost2
    assert a.records.Sales.iloc[:2].tolist() == b.records.Sales.iloc[:2].tolist() == [1, 3]
    assert b.records.Receipts.iloc[2:4].tolist() == [100, 200]
