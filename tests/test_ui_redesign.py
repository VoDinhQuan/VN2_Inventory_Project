"""Regression and arithmetic verification tests for the Enterprise UI redesign."""
import numpy as np
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from dashboard.services import data, decisions, insights
from src.config import ROOT


@pytest.fixture(scope="module")
def stamp():
    return data.ready()


@pytest.fixture(scope="module")
def default_scope(stamp):
    first, last = data.date_bounds(stamp)
    return {
        "run_id": data.catalog(stamp).iloc[0].run_id,
        "store": None,
        "product": None,
        "start": first,
        "end": last,
        "product_group": None,
        "abc_xyz": None,
        "demand_pattern": None,
        "pair_keys": None,
    }


def test_sql_comparison_matches_score_rows_exactly(stamp, default_scope):
    comp = data.comparison(stamp, default_scope)
    assert len(comp) == 16
    for row in comp.itertuples():
        s = data.summarize(data.score_rows(stamp, row.run_id, default_scope))
        assert row.total_cost == pytest.approx(s["total_cost"], abs=1e-9)
        assert row.holding_cost == pytest.approx(s["holding_cost"], abs=1e-9)
        assert row.shortage_cost == pytest.approx(s["shortage_cost"], abs=1e-9)
        assert row.fill_rate == pytest.approx(s["fill_rate"], abs=1e-12)
        assert row.lost_sales == pytest.approx(s["lost_sales"], abs=1e-9)


def test_segment_scoped_pairs_and_sql_comparison(stamp, default_scope):
    pairs_all = data.pair_catalog_enriched(stamp)
    lumpy = pairs_all.loc[pairs_all["demand_segment"].eq("Lumpy")]
    assert len(lumpy) == 193
    pair_keys = tuple(zip(lumpy["store_id"].astype(int), lumpy["product_id"].astype(int)))
    lumpy_scope = {**default_scope, "demand_pattern": "Lumpy", "pair_keys": pair_keys}
    comp_lumpy = data.comparison(stamp, lumpy_scope)
    assert len(comp_lumpy) == 16
    exp01 = comp_lumpy.loc[comp_lumpy["experiment_id"].eq("EXP01")].iloc[0]
    exp01_full = data.comparison(stamp, default_scope).loc[lambda d: d["experiment_id"].eq("EXP01")].iloc[0]
    assert exp01["total_cost"] < exp01_full["total_cost"]


def test_pareto_frontier_independent_arithmetic():
    df = pd.DataFrame(
        {
            "experiment_id": ["A", "B", "C", "D"],
            "total_cost": [100.0, 120.0, 110.0, 130.0],
            "fill_rate": [0.80, 0.90, 0.75, 0.85],
        }
    )
    # A (100, 0.80) and B (120, 0.90) are non-dominated; C dominated by A; D dominated by B
    mask = insights.pareto_frontier(df)
    assert mask.tolist() == [True, True, False, False]


def test_overview_and_policy_insights_grounded(stamp, default_scope):
    comp = data.comparison(stamp, default_scope)
    score_df = data.score_rows(stamp, default_scope["run_id"], default_scope)
    summary = data.summarize(score_df)
    ov_ins = insights.overview_insights(comp, default_scope["run_id"], summary, score_df, "599 SKUs")
    assert len(ov_ins) == 3
    assert "EXP03" in ov_ins[0].summary and "EXP01" in ov_ins[0].summary
    pol_ins = insights.policy_insights(comp, "599 SKUs")
    assert len(pol_ins) == 2
    assert "EXP03" in pol_ins[0].summary and "EXP01" in pol_ins[0].summary


def test_replenishment_risk_classification_rules():
    sample = pd.DataFrame(
        {
            "store_id": [1, 2, 3, 4, 5],
            "product_id": [10, 20, 30, 40, 50],
            "projected_lead_lost": [2.0, 1.0, 0.0, 0.0, 0.0],
            "shortage_risk_units": [1.0, 0.0, 0.0, 0.0, 0.0],
            "Orders": [5, 3, 2, 0, 0],
            "projected_before_receipt": [1.0, 1.0, 2.0, 3.0, 25.0],
            "forecast_h1": [2.0, 2.0, 3.0, 2.0, 1.0],
            "forecast_h2": [2.0, 2.0, 3.0, 2.0, 1.0],
            "forecast_h3": [2.0, 2.0, 4.0, 2.0, 1.0],
        }
    )
    classified = decisions.classify_replenishment_risk(sample)
    levels = dict(zip(classified["store_id"], classified["risk_level"]))
    assert levels == {
        1: "Critical",
        2: "High Risk",
        3: "Medium Risk",
        4: "Stable",
        5: "Excess Stock",
    }
    assert classified["priority"].tolist() == [1, 2, 3, 4, 5]


def test_global_filter_reset_and_segment_filter():
    app = AppTest.from_file(str(ROOT / "dashboard/app.py"), default_timeout=90).run()
    app.selectbox(key="scope_demand_pattern").select("Lumpy").run()
    assert app.metric[2].value == "193"
    app.button(key="reset_global_filters").click().run()
    assert app.metric[2].value == "599"
    assert not app.exception and not app.error


def test_orders_workbench_filters_and_ml_explain():
    app = AppTest.from_file(str(ROOT / "dashboard/app.py"), default_timeout=90).run()
    run_exp06 = app.session_state["scope"]["run_id"].rsplit("/", 1)[0] + "/EXP06"
    app.selectbox(key="scope_run").select(run_exp06).run()
    app.switch_page("pages/views/orders.py").run()
    assert not app.exception and not app.error
    app.segmented_control(key="orders_qty_filter").set_value("Cần đặt (>0)").run()
    assert not app.exception and not app.error
    app.switch_page("pages/views/explain.py").run()
    assert not app.exception and not app.error


def test_prepare_scatter_labels_merges_exact_duplicates():
    from dashboard.styles.charts import prepare_scatter_labels

    df = pd.DataFrame(
        {
            "experiment_id": ["EXP06", "EXP07", "EXP01", "EXP03"],
            "MAE": [1.971, 1.971, 1.654, 1.732],
            "total_cost": [4853.6, 4853.6, 4334.0, 4012.4],
        }
    )
    placed = prepare_scatter_labels(df, "MAE", "total_cost", "experiment_id")
    assert len(placed) == 3
    merged_label = placed.loc[placed["MAE"].eq(1.971), "_label"].iloc[0]
    assert merged_label == "EXP06 / EXP07"


def test_filter_persistence_across_inventory_and_quality():
    app = AppTest.from_file(str(ROOT / "dashboard/app.py"), default_timeout=90).run()
    app.selectbox(key="scope_store").select(1).run()
    app.switch_page("pages/views/quality.py").run()
    assert not app.exception and not app.error
    assert app.session_state["scope"]["store"] == 1
    app.switch_page("pages/views/inventory.py").run()
    assert not app.exception and not app.error
    assert app.session_state["scope"]["store"] == 1
