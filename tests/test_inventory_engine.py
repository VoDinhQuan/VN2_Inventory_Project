"""Hand-calculated expected values independent of either simulator implementation."""
import numpy as np
import pandas as pd
import pytest

from src.inventory_engine import InventoryConfig, InventoryEngine
from src.inventory_state import InventoryState


def series(value: int) -> pd.Series:
    """One fictional SKU used exclusively as an independent unit-test fixture."""
    return pd.Series([value], index=pd.MultiIndex.from_tuples([(1, 10)], names=["Store", "Product"]))


def test_six_week_hand_calculation():
    # Initial5; receipts already committed2/3 in weeks1/2.
    # Order4 before week1 arrives week3; order2 before week3 arrives week5.
    # Week2 starts with4, serves4 of8: the lost4 never carries forward.
    initial = InventoryState(0, series(5), {1: series(2), 2: series(3)})
    demand = pd.DataFrame({w: series(d) for w, d in enumerate([6, 8, 3, 2, 5, 1], 1)})
    config = InventoryConfig(horizon=6, last_order_week=4)
    result = InventoryEngine(config).run(initial, demand, {1: series(4), 3: series(2)})
    expected = {
        "Receipts": [2, 3, 4, 0, 2, 0], "Orders": [4, 0, 2, 0, 0, 0],
        "Start Inventory": [7, 4, 4, 1, 2, 0], "Sales": [6, 4, 3, 1, 2, 0],
        "Missed Sales": [0, 4, 0, 1, 3, 1], "End Inventory": [1, 0, 1, 0, 0, 0],
        "In Transit W+1": [3, 4, 0, 2, 0, 0], "In Transit W+2": [4, 0, 2, 0, 0, 0],
        "Holding Cost": [.2, 0, .2, 0, 0, 0], "Shortage Cost": [0, 4, 0, 1, 3, 1],
        "Cumulative Holding Cost": [.2, .2, .4, .4, .4, .4],
        "Cumulative Shortage Cost": [0, 4, 4, 5, 8, 9],
    }
    for column, values in expected.items():
        np.testing.assert_allclose(result.records[column], values, atol=1e-12, rtol=0)
    assert result.setup_cost == pytest.approx(4.2)
    assert result.score == pytest.approx(5.2)
    assert result.weekly.Cost.sum() == pytest.approx(9.4)
    # Independent conservation: initial stock + all receipts = served + final on hand.
    assert 5 + 2 + 3 + 4 + 2 == result.records.Sales.sum() + result.states[-1].on_hand.sum()
    for week in range(1, 7):
        prior, state = result.states[week - 1:week + 1]
        row = result.records.iloc[week - 1]
        assert state.inventory_position().sum() == (prior.inventory_position().sum() + row.Orders - row.Sales)
    assert initial.on_hand.iloc[0] == 5
    assert initial.pipeline[1].iloc[0] == 2  # step never mutates initial state


def test_lost_sales_are_not_backorders():
    engine = InventoryEngine(InventoryConfig(horizon=2, last_order_week=0, score_start=1))
    initial = InventoryState(0, series(0), {2: series(4)})
    result = engine.run(initial, pd.DataFrame({1: series(5), 2: series(1)}), {})
    assert result.records["Missed Sales"].tolist() == [5, 0]
    assert result.records["End Inventory"].tolist() == [0, 3]
    assert result.records.Sales.tolist() == [0, 1]


def test_zero_demand_zero_inventory_and_transit_cost():
    config = InventoryConfig(horizon=3, last_order_week=0, score_start=1)
    result = InventoryEngine(config).run(InventoryState(0, series(0), {5: series(100)}),
                                         pd.DataFrame({w: series(0) for w in [1, 2, 3]}), {})
    assert result.score == 0
    assert result.records["End Inventory"].tolist() == [0, 0, 0]
    assert result.states[-1].pipeline[5].iloc[0] == 100


def test_custom_costs_and_cumulative_initial_values():
    config = InventoryConfig(holding_cost=.7, shortage_cost=2.5, horizon=2, last_order_week=0, score_start=1)
    initial = InventoryState(0, series(3), cumulative_holding=series(2), cumulative_shortage=series(4))
    result = InventoryEngine(config).run(initial, pd.DataFrame({1: series(1), 2: series(5)}), {})
    assert result.records["Holding Cost"].tolist() == pytest.approx([1.4, 0])
    assert result.records["Shortage Cost"].tolist() == pytest.approx([0, 7.5])
    assert result.states[-1].cumulative_holding.iloc[0] == pytest.approx(3.4)
    assert result.states[-1].cumulative_shortage.iloc[0] == pytest.approx(11.5)
    assert result.score == pytest.approx(8.9)  # excludes costs accrued before this run
    assert config.scenario == "what_if"


@pytest.mark.parametrize("value", [-1, 1.5, float("nan"), float("inf"), "bad"])
def test_invalid_demand_and_orders_rejected(value):
    initial = InventoryState(0, series(0))
    bad = pd.Series([value], index=initial.index)
    with pytest.raises(ValueError):
        InventoryEngine().step(initial, series(0), bad)
    with pytest.raises(ValueError):
        InventoryEngine().step(initial, bad, series(0))


@pytest.mark.parametrize("kwargs", [{"holding_cost": -1}, {"shortage_cost": float("nan")},
                                   {"lead_time": -1}, {"review_period": 0}, {"lead_time": 1.5},
                                   {"score_start": 9}, {"week_zero": "2024-04-09"}])
def test_invalid_configuration_rejected(kwargs):
    with pytest.raises(ValueError):
        InventoryConfig(**kwargs)


def test_invalid_state_and_week_alignment():
    with pytest.raises(ValueError):
        InventoryState(1, series(0), {1: series(1)})
    with pytest.raises(ValueError):
        InventoryState(0, series(-1))
    with pytest.raises(ValueError):
        InventoryEngine().run(InventoryState(0, series(0)), pd.DataFrame({0: series(0)}), {})


def test_policy_replay_sees_only_available_history_and_state_copies():
    initial = InventoryState(0, series(2), {1: series(3)})
    config = InventoryConfig(horizon=3, last_order_week=3, score_start=1)
    history = pd.DataFrame({"2024-04-08": series(10)})
    flags = pd.DataFrame({d: series(1).astype(bool) for d in ["2024-04-08", "2024-04-15", "2024-04-22", "2024-04-29"]})
    master = pd.DataFrame({"Group": series(1)})
    observed = []

    def policy(context):
        assert pd.to_datetime(context.sales.columns).max() == context.as_of
        assert pd.to_datetime(context.in_stock.columns).max() == context.as_of
        observed.append((context.week, context.state.on_hand.iloc[0], context.sales.iloc[0, -1]))
        context.state.on_hand.iloc[0] = 9999
        context.sales.iloc[0, 0] = 9999
        return series(0)

    result = InventoryEngine(config).replay(initial, pd.DataFrame({1: series(8), 2: series(1), 3: series(7)}),
                                             policy, history, flags, master)
    assert observed == [(1, 2, 10), (2, 0, 8), (3, 0, 1)]
    assert result.records.Sales.tolist() == [5, 0, 0]
    assert history.iloc[0, 0] == 10
    assert initial.on_hand.iloc[0] == 2
