"""Exporter rejects invalid orders and roundtrips through the real official validator."""
import pandas as pd
import pytest

from src.official_adapter import OfficialAdapter
from src.submission import export_order, export_six_orders, normalize_order, template_index


def template():
    return pd.DataFrame({"Store": [2, 1], "Product": [20, 10], "0": [0, 0]})


def test_export_reindexes_keys_without_losing_quantities(tmp_path):
    index = pd.MultiIndex.from_tuples([(1, 10), (2, 20)], names=["Store", "Product"])
    path = export_order(pd.Series([7, 4], index=index), template(), tmp_path / "order.csv")
    exported = pd.read_csv(path)
    assert exported.to_dict("list") == {"Store": [2, 1], "Product": [20, 10], "Orders": [4, 7]}
    with pytest.raises(FileExistsError):
        export_order([0, 0], template(), path)


@pytest.mark.parametrize("values", [[-1, 0], [1.2, 0], [float("nan"), 1], [float("inf"), 0], [1], [[1], [2]]])
def test_invalid_submission_values(values):
    with pytest.raises((ValueError, TypeError)):
        normalize_order(values, template_index(template()))


def test_missing_duplicate_extra_and_wrong_order_keys():
    index = template_index(template())
    with pytest.raises(ValueError):
        normalize_order(pd.Series([1, 2], index=index[::-1]), index)
    with pytest.raises(ValueError):
        normalize_order(pd.Series([1, 2], index=pd.MultiIndex.from_tuples([(2, 20), (2, 20)], names=index.names)), index)
    with pytest.raises(ValueError):
        normalize_order(pd.Series([1, 2], index=pd.MultiIndex.from_tuples([(2, 20), (9, 9)], names=index.names)), index, align_by_key=True)
    with pytest.raises(ValueError):
        normalize_order(pd.DataFrame({"Store": [2, 1], "Product": [20, 10], "a": [0, 0], "b": [0, 0]}), index)


def test_six_order_roundtrip_official_schema(tmp_path):
    with OfficialAdapter(allow_official_test=True) as adapter:
        actual_template = adapter.data["template"].reset_index()
        index = adapter.data["template"].index
        orders = [pd.Series(w, index=index) for w in range(1, 7)]
        paths = export_six_orders(orders, actual_template, tmp_path)
        assert paths[0].name == "Week 1 - 2024-04-15 - Order.csv"
        assert paths[-1].name == "Week 6 - 2024-05-20 - Order.csv"
        for week, frame in enumerate(adapter.simulator.read_orders(tmp_path), 1):
            checked = adapter.simulator.check_order(frame, index)
            assert len(checked) == 599
            assert checked.eq(week).all()
        with pytest.raises(FileExistsError):
            export_six_orders(orders, actual_template, tmp_path)


def test_six_orders_required(tmp_path):
    with pytest.raises(ValueError):
        export_six_orders([], template(), tmp_path)
