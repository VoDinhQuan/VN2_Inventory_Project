"""Rebuild explanations from as-of data and verify against immutable submitted orders."""
import json
import threading
import numpy as np
import pandas as pd
import streamlit as st
from src.config import HISTORY_END, KEYS, ROOT
from src.data_audit import sha256
from src.inventory_state import InventoryState
from src.policies import PolicySpec, decide, project_inventory
from src.policies.official_benchmark import OfficialBenchmark
from scripts.run_official_test import FrozenForecaster
from . import data

RISK_LEVEL_RULES: dict[str, dict[str, str]] = {
    "Critical": {
        "label": "Critical",
        "tone": "danger",
        "rule": "projected_lead_lost > 0 AND shortage_risk_units > 0",
        "description": "Dự báo thiếu hàng ngay trong lead time H1–H2 VÀ vẫn có nguy cơ thiếu tại tuần nhận hàng H3 sau khi cộng đơn đặt.",
    },
    "High Risk": {
        "label": "High Risk",
        "tone": "warning",
        "rule": "(projected_lead_lost > 0 OR shortage_risk_units > 0) (chưa đồng thời cả hai)",
        "description": "Có nguy cơ mất doanh số dự tính trong lead time H1–H2 hoặc tại tuần H3 theo point forecast.",
    },
    "Medium Risk": {
        "label": "Medium Risk",
        "tone": "info",
        "rule": "Orders > 0 AND projected_before_receipt < forecast_h3",
        "description": "Tồn dự kiến trước khi nhận hàng mới thấp hơn nhu cầu dự báo H3; cần đơn bổ sung để đạt tồn mục tiêu.",
    },
    "Excess Stock": {
        "label": "Excess Stock",
        "tone": "neutral",
        "rule": "Orders == 0 AND projected_before_receipt > max(2 × (H1+H2+H3), 6)",
        "description": "Tồn dự kiến vượt xa tổng dự báo 3 tuần tới (gấp >2 lần và >6 đv) theo quy tắc heuristic; không cần đặt thêm.",
    },
    "Stable": {
        "label": "Stable",
        "tone": "success",
        "rule": "Các cặp còn lại không rơi vào Critical/High/Medium/Excess",
        "description": "Vị thế tồn kho và hàng đang về đáp ứng được nhu cầu dự báo trong kỳ bảo vệ hiện tại.",
    },
}


def _index(stamp: data.Revision) -> pd.MultiIndex:
    return pd.MultiIndex.from_frame(
        data.pairs(stamp)[["store_id", "product_id"]].rename(columns={"store_id": "Store", "product_id": "Product"})
    )


def asof_history(stamp: data.Revision, origin: str) -> pd.DataFrame:
    """Cut raw observations before handing them to any explanatory inference."""
    frame = data.observations(stamp, include_test=True)
    frame = frame.loc[frame.week_start.le(pd.Timestamp(origin))].copy()
    frame = frame.merge(data.pairs(stamp), on=["store_id", "product_id"], validate="many_to_one")
    frame = frame.rename(
        columns={
            "store_id": "Store",
            "product_id": "Product",
            "week_start": "date",
            "units": "sales",
            "product_group": "ProductGroup",
            "division": "Division",
            "department": "Department",
            "department_group": "DepartmentGroup",
            "store_format": "StoreFormat",
            "format_code": "Format",
        }
    )
    frame["sales"] = frame.sales.astype("Int64")
    frame["in_stock"] = frame.in_stock.astype("boolean")
    frame["split"] = np.where(frame.date.le(pd.Timestamp(HISTORY_END)), "historical", "official_revealed")
    return frame


@st.cache_resource(max_entries=2, show_spinner=False)
def _predictor(stamp: data.Revision):
    """One immutable-snapshot forecaster with a lock around mutable inference caches."""
    assets = data.query(
        "SELECT relative_path, sha256 FROM Artifacts WHERE kind='model' AND relative_path LIKE '%_final.joblib'",
        (),
        stamp,
    )
    if assets.empty or any(sha256(ROOT / r.relative_path) != r.sha256 for r in assets.itertuples(index=False)):
        raise ValueError("Checksum final model không khớp registry; không thực hiện inference.")
    return FrozenForecaster(_index(stamp)), threading.Lock()


def state_at(stamp: data.Revision, run_id: str, origin: str) -> InventoryState:
    index = _index(stamp)
    week = int((pd.Timestamp(origin) - pd.Timestamp(HISTORY_END)).days // 7)
    if week == 0:
        rows = (
            data.query("SELECT * FROM RawInitialStates WHERE as_of_week=?", (origin,), stamp)
            .rename(columns={"store_id": "Store", "product_id": "Product"})
            .set_index(KEYS)
            .reindex(index)
        )
        return InventoryState(0, rows.end_inventory, {1: rows.transit_w1, 2: rows.transit_w2})
    rows = (
        data.query("SELECT * FROM InventoryStates WHERE run_id=? AND as_of_week=?", (run_id, origin), stamp)
        .rename(columns={"store_id": "Store", "product_id": "Product"})
        .set_index(KEYS)
        .reindex(index)
    )
    pipeline = data.query("SELECT * FROM InventoryPipeline WHERE run_id=? AND as_of_week=?", (run_id, origin), stamp)
    pending = {}
    for arrival, g in pipeline.groupby("arrival_week"):
        key = int((pd.Timestamp(arrival) - pd.Timestamp(HISTORY_END)).days // 7)
        pending[key] = g.rename(columns={"store_id": "Store", "product_id": "Product"}).set_index(KEYS).quantity.reindex(index)
    return InventoryState(week, rows.end_inventory, pending)


def _policy_formula_text(policy_name: str, params: dict) -> str:
    cov = float(params.get("coverage", 3.0))
    k = float(params.get("safety_factor", 0.0))
    q = float(params.get("quantile", 0.9))
    if policy_name == "official":
        return "Target = Σ(H1..H4 seasonal MA13); Base = Inventory Position (On-hand + Pipeline); Order = round(max(Target − Base, 0))"
    if policy_name == "fixed_wos":
        return f"Target = {cov:g} × H1; Base = Inventory Position; Order = ceil(max(Target − Base, 0))"
    if policy_name == "order_up_to":
        return f"Target = Σ w_h·F_h (coverage {cov:g} tuần trên H1–H3); Base = Inventory Position; Order = ceil(max(Target − Base, 0))"
    if policy_name == "safety_stock":
        return f"Target = Σ F_h ({cov:g} tuần) + {k:g} × Σ((q0.9−q0.1)/2); Base = Inventory Position; Order = ceil(max(Target − Base, 0))"
    if policy_name == "projected":
        return f"Target = {cov:g} × H3 + {k:g} × u_H3; Base = Tồn dự kiến trước hàng mới (H3); Order = ceil(max(Target − Base, 0))"
    if policy_name == "quantile":
        return f"Target = Quantile q={q:g} tại H3; Base = Tồn dự kiến trước hàng mới (H3); Order = ceil(max(Target − Base, 0))"
    return "Order = ceil(max(Target − Base, 0))"


@st.cache_data(ttl=900, max_entries=24, show_spinner=False)
def trace(stamp: data.Revision, run_id: str, origin: str) -> pd.DataFrame:
    """Return exact policy arithmetic; fail rather than show a misleading reconstruction."""
    meta = data.run(stamp, run_id)
    state = state_at(stamp, run_id, origin)
    point = data.forecasts(stamp, run_id)
    point = point.loc[point.forecast_origin.eq(pd.Timestamp(origin)) & point["quantile"].eq(-1)]
    f = point.pivot(index=["store_id", "product_id"], columns="horizon", values="prediction")
    f.index.names = KEYS
    forecast = f.reindex(state.index)[[1, 2, 3]].to_numpy()
    if not np.isfinite(forecast).all():
        raise ValueError("Không đủ H1–H3 cho forecast origin này.")
    params = json.loads(meta["parameters_json"])
    if meta["policy_name"] == "official":
        history = asof_history(stamp, origin)
        sales = history.pivot(index=KEYS, columns="date", values="sales").reindex(state.index).astype(float)
        flags = history.pivot(index=KEYS, columns="date", values="in_stock").reindex(state.index)
        master = history.drop_duplicates(KEYS).set_index(KEYS).reindex(state.index)
        benchmark = OfficialBenchmark()
        orders = benchmark(sales, flags, master, state)
        projected, lost = project_inventory(state, forecast)
        decisions = pd.DataFrame(
            {
                "on_hand": state.on_hand,
                "pipeline": state.inventory_position() - state.on_hand,
                "inventory_position": state.inventory_position(),
                "forecast_h1": forecast[:, 0],
                "forecast_h2": forecast[:, 1],
                "forecast_h3": forecast[:, 2],
                "projected_before_receipt": projected,
                "projected_lead_lost": lost,
                "target_inventory": benchmark.last_target,
                "inventory_base": state.inventory_position(),
                "Orders": orders,
                "shortage_risk_units": np.maximum(forecast[:, 2] - projected - orders.to_numpy(), 0),
            },
            index=state.index,
        )
        rounding = "round của benchmark gốc"
    else:
        if meta["flags_mode"] == "frozen_week0":
            predictor, lock = _predictor(stamp)
            with lock:
                quantiles, _ = predictor.quantiles(asof_history(stamp, origin), "frozen_week0")
        else:
            source = meta["source_run_id"] + "/EXP08"
            q = data.forecasts(stamp, source)
            q = q.loc[q.forecast_origin.eq(pd.Timestamp(origin)) & q["quantile"].gt(0)]
            quantiles = {}
            for level, g in q.groupby("quantile"):
                matrix = g.pivot(index=["store_id", "product_id"], columns="horizon", values="prediction")
                matrix.index.names = KEYS
                quantiles[float(level)] = matrix.reindex(state.index)[[1, 2, 3]].to_numpy()
        spec = PolicySpec(
            meta["policy_name"],
            float(params.get("coverage", 3)),
            float(params.get("safety_factor", 0)),
            float(params.get("quantile", 0.9)),
        )
        decisions = decide(spec, state, forecast, quantiles)
        rounding = "ceil"

    decision_week = (pd.Timestamp(origin) + pd.Timedelta(weeks=1)).strftime("%Y-%m-%d")
    saved = data.query(
        "SELECT store_id, product_id, quantity FROM PurchaseOrders WHERE run_id=? AND decision_week=?",
        (run_id, decision_week),
        stamp,
    )
    saved = saved.rename(columns={"store_id": "Store", "product_id": "Product"}).set_index(KEYS).quantity.reindex(state.index)
    if not np.array_equal(decisions.Orders.to_numpy(), saved.to_numpy()):
        raise ValueError("Trace không khớp submission đã lưu; không xuất kết quả tái dựng.")

    decisions["Orders"] = decisions["Orders"].astype("int64")
    decisions["on_hand"] = decisions["on_hand"].astype("int64")
    decisions["pipeline"] = decisions["pipeline"].astype("int64")
    decisions["inventory_position"] = decisions["inventory_position"].astype("int64")
    decisions["reason_vi"] = [
        f"Cơ sở {base:.2f}; mục tiêu {target:.2f}; {rounding}(max(mục tiêu − cơ sở, 0)) → {int(order)} đơn vị."
        for base, target, order in zip(decisions.inventory_base, decisions.target_inventory, decisions.Orders)
    ]
    decisions["forecast_origin"] = origin
    decisions["decision_week"] = decision_week
    decisions["arrival_week"] = (pd.Timestamp(origin) + pd.Timedelta(weeks=3)).strftime("%Y-%m-%d")
    decisions["policy_formula_vi"] = _policy_formula_text(meta["policy_name"], params)
    return decisions.reset_index().rename(columns={"Store": "store_id", "Product": "product_id"})


def classify_replenishment_risk(frame: pd.DataFrame) -> pd.DataFrame:
    """Attach deterministic heuristic risk tier and priority ranking (not stockout probability)."""
    df = frame.copy()
    f3_sum = df["forecast_h1"] + df["forecast_h2"] + df["forecast_h3"]
    crit = df["projected_lead_lost"].gt(0) & df["shortage_risk_units"].gt(0)
    high = (df["projected_lead_lost"].gt(0) | df["shortage_risk_units"].gt(0)) & (~crit)
    medium = (~crit) & (~high) & df["Orders"].gt(0) & df["projected_before_receipt"].lt(df["forecast_h3"])
    excess = (~crit) & (~high) & (~medium) & df["Orders"].eq(0) & df["projected_before_receipt"].gt(
        np.maximum(2.0 * f3_sum, 6.0)
    )
    df["risk_level"] = np.select(
        [crit, high, medium, excess],
        ["Critical", "High Risk", "Medium Risk", "Excess Stock"],
        default="Stable",
    )
    tier_rank = {"Critical": 1, "High Risk": 2, "Medium Risk": 3, "Stable": 4, "Excess Stock": 5}
    df["_tier"] = df["risk_level"].map(tier_rank).fillna(4)
    df = df.sort_values(
        ["_tier", "projected_lead_lost", "shortage_risk_units", "Orders"],
        ascending=[True, False, False, False],
    ).reset_index(drop=True)
    df["priority"] = np.arange(1, len(df) + 1)
    return df.drop(columns=["_tier"])


def enrich_replenishment_trace(
    trace_df: pd.DataFrame,
    pairs_enriched: pd.DataFrame,
    meta: dict,
) -> pd.DataFrame:
    """Join Master/segment metadata and compute priority & heuristic risk tiers."""
    cols = [c for c in ["store_id", "product_id", "demand_segment", "abc_segment", "xyz_segment", "product_group"] if c in pairs_enriched]
    merged = trace_df.merge(pairs_enriched[cols], on=["store_id", "product_id"], how="left", validate="one_to_one")
    if "demand_segment" not in merged:
        merged["demand_segment"] = "Không xác định"
    merged["policy_name"] = meta["policy_name"]
    merged["experiment_id"] = meta["experiment_id"]
    return classify_replenishment_risk(merged)


def pipeline_breakdown_at(stamp: data.Revision, run_id: str, origin: str) -> pd.DataFrame:
    """Return existing pipeline arrivals per (store_id, product_id, arrival_week) at origin."""
    week = int((pd.Timestamp(origin) - pd.Timestamp(HISTORY_END)).days // 7)
    if week == 0:
        raw = data.query(
            "SELECT store_id, product_id, transit_w1, transit_w2 FROM RawInitialStates WHERE as_of_week=?",
            (origin,),
            stamp,
        )
        w1 = (pd.Timestamp(origin) + pd.Timedelta(weeks=1)).strftime("%Y-%m-%d")
        w2 = (pd.Timestamp(origin) + pd.Timedelta(weeks=2)).strftime("%Y-%m-%d")
        f1 = raw.loc[raw.transit_w1.gt(0), ["store_id", "product_id", "transit_w1"]].rename(
            columns={"transit_w1": "quantity"}
        )
        f1["arrival_week"] = w1
        f2 = raw.loc[raw.transit_w2.gt(0), ["store_id", "product_id", "transit_w2"]].rename(
            columns={"transit_w2": "quantity"}
        )
        f2["arrival_week"] = w2
        return pd.concat([f1, f2], ignore_index=True)
    return data.query(
        "SELECT store_id, product_id, arrival_week, quantity FROM InventoryPipeline WHERE run_id=? AND as_of_week=? AND quantity>0 ORDER BY arrival_week",
        (run_id, origin),
        stamp,
    )
