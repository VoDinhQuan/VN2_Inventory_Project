"""Read-only, revision-aware, SQL-optimized queries. No model fitting or result writes."""
from pathlib import Path
import json
from typing import Any

import numpy as np
import pandas as pd
import streamlit as st

from src.config import ROOT
from src.data_audit import sha256
from src.database import SCHEMA_PATH, connect, database_path
from src.segmentation import series_statistics

Revision = tuple[str, int, int]


def revision() -> Revision:
    """Invalidate caches when the immutable DB snapshot is replaced."""
    path = database_path()
    if not path.is_file():
        raise FileNotFoundError(
            "Chưa có database. Chạy scripts/init_database.py và scripts/import_results.py --include-validation."
        )
    stat = path.stat()
    return str(path), stat.st_mtime_ns, stat.st_size


@st.cache_data(ttl=900, max_entries=96, show_spinner=False)
def query(sql: str, params: tuple, stamp: Revision) -> pd.DataFrame:
    """Per-call read-only connection: no shared SQLite connection across threads."""
    with connect(stamp[0], readonly=True) as connection:
        return pd.read_sql_query(sql, connection, params=params)


def ready() -> Revision:
    stamp = revision()
    info = query("SELECT * FROM SchemaInfo", (), stamp)
    if len(info) != 1 or int(info.iloc[0].version) != 1 or info.iloc[0].schema_sha256 != sha256(SCHEMA_PATH):
        raise ValueError("Schema không tương thích. Kiểm tra database và database/schema.sql.")
    if catalog(stamp).empty:
        raise ValueError("Database chưa có thực nghiệm hoàn chỉnh. Chạy import_results.py trước.")
    return stamp


def catalog(stamp: Revision) -> pd.DataFrame:
    return query(
        """SELECT r.*, m.name AS model_name, m.family AS model_family,
                  p.name AS policy_name, p.parameters_json, a.sha256 AS manifest_sha256
           FROM SimulationRuns r
           JOIN Models m ON m.model_id = r.primary_model_id
           JOIN InventoryPolicies p USING(policy_id)
           JOIN Artifacts a ON a.artifact_id = r.source_artifact_id
           WHERE r.scope = 'official_test'
           ORDER BY r.experiment_id""",
        (),
        stamp,
    )


def historical_catalog(stamp: Revision) -> pd.DataFrame:
    return query(
        """SELECT r.*, m.name AS model_name, m.family AS model_family,
                  m.version_scope, p.name AS policy_name
           FROM SimulationRuns r
           JOIN Models m ON m.model_id = r.primary_model_id
           JOIN InventoryPolicies p USING(policy_id)
           WHERE r.scope = 'historical_oof'
           ORDER BY r.experiment_id""",
        (),
        stamp,
    )


def pairs(stamp: Revision) -> pd.DataFrame:
    return query(
        """SELECT p.store_id, p.product_id, p.template_ordinal, s.store_format, s.format_code,
                  x.product_group, x.division, x.department, x.department_group
           FROM StoreProducts p
           JOIN Stores s USING(store_id)
           JOIN Products x USING(product_id)
           ORDER BY p.template_ordinal""",
        (),
        stamp,
    )


@st.cache_data(ttl=900, max_entries=8, show_spinner=False)
def date_bounds(stamp: Revision) -> tuple[str, str]:
    row = query("SELECT MIN(week_start) AS first, MAX(week_start) AS last FROM WeeklySales", (), stamp).iloc[0]
    return str(row["first"]), str(row["last"])


@st.cache_data(ttl=900, max_entries=8, show_spinner=False)
def full_history_segments(stamp: Revision) -> pd.DataFrame:
    """Descriptive full-history segmentation (157 weeks <= HISTORY_END) for UI filtering only."""
    row = query(
        "SELECT MIN(week_start) AS first, MAX(week_start) AS last FROM WeeklySales WHERE split='historical'",
        (),
        stamp,
    ).iloc[0]
    return segments(stamp, str(row["first"]), str(row["last"]))


def pair_catalog_enriched(stamp: Revision) -> pd.DataFrame:
    """Pairs joined with full-history descriptive ABC/XYZ and demand pattern labels."""
    base = pairs(stamp)
    seg = full_history_segments(stamp)
    if seg.empty:
        return base
    cols = ["store_id", "product_id", "demand_segment", "abc_segment", "xyz_segment", "total_sales", "zero_ratio"]
    return base.merge(seg[cols], on=["store_id", "product_id"], how="left", validate="one_to_one")


def scoped_pairs(stamp: Revision, scope: dict) -> pd.DataFrame:
    """Filter Store–Product pairs across store, product, product_group, abc_xyz, and demand_pattern."""
    base = pair_catalog_enriched(stamp) if any(
        scope.get(k) is not None for k in ("product_group", "abc_xyz", "demand_pattern")
    ) else pairs(stamp)
    return select(base, scope, None)


def _allowed_pair_set(scope: dict) -> set[tuple[int, int]] | None:
    keys = scope.get("pair_keys")
    if keys is None:
        return None
    return set(keys)


def observations(stamp: Revision, *, include_test: bool = False) -> pd.DataFrame:
    frame = query(
        """SELECT s.store_id, s.product_id, s.week_start, s.units, a.in_stock, s.split
           FROM WeeklySales s
           LEFT JOIN StockAvailability a USING(store_id, product_id, week_start)
           WHERE s.split = 'historical' OR ? = 1
           ORDER BY s.store_id, s.product_id, s.week_start""",
        (int(include_test),),
        stamp,
    )
    frame["week_start"] = pd.to_datetime(frame.week_start)
    return frame


def observations_scoped(
    stamp: Revision,
    scope: dict,
    *,
    include_test: bool = False,
) -> pd.DataFrame:
    """SQL-pushed observations query using split/week/store/product index."""
    clauses = ["(s.split = 'historical' OR ? = 1)", "s.week_start BETWEEN ? AND ?"]
    params: list[Any] = [int(include_test), scope["start"], scope["end"]]
    if scope.get("store") is not None:
        clauses.append("s.store_id = ?")
        params.append(int(scope["store"]))
    if scope.get("product") is not None:
        clauses.append("s.product_id = ?")
        params.append(int(scope["product"]))
    sql = (
        "SELECT s.store_id, s.product_id, s.week_start, s.units, a.in_stock, s.split "
        "FROM WeeklySales s "
        "LEFT JOIN StockAvailability a USING(store_id, product_id, week_start) "
        f"WHERE {' AND '.join(clauses)} "
        "ORDER BY s.store_id, s.product_id, s.week_start"
    )
    frame = query(sql, tuple(params), stamp)
    frame["week_start"] = pd.to_datetime(frame.week_start)
    allowed = _allowed_pair_set(scope)
    if allowed is not None and not frame.empty:
        mask = pd.MultiIndex.from_frame(frame[["store_id", "product_id"]]).isin(allowed)
        frame = frame.loc[mask].copy()
    return frame


def results(stamp: Revision) -> pd.DataFrame:
    """Full SimulationResults table (kept for backward API compatibility)."""
    frame = query(
        """SELECT v.*, s.end_inventory, s.cumulative_holding, s.cumulative_shortage,
                  COALESCE(o.quantity, 0) AS orders
           FROM SimulationResults v
           JOIN InventoryStates s
             ON s.run_id = v.run_id AND s.store_id = v.store_id
            AND s.product_id = v.product_id AND s.as_of_week = v.week_start
           LEFT JOIN PurchaseOrders o
             ON o.run_id = v.run_id AND o.store_id = v.store_id
            AND o.product_id = v.product_id AND o.decision_week = v.week_start""",
        (),
        stamp,
    )
    frame["week_start"] = pd.to_datetime(frame.week_start)
    return frame


def run_results(stamp: Revision, run_id: str, scope: dict | None = None) -> pd.DataFrame:
    """Indexed single-run simulation results query (avoids loading all 16 runs)."""
    clauses = ["v.run_id = ?"]
    params: list[Any] = [run_id]
    if scope is not None:
        clauses.append("v.week_start BETWEEN ? AND ?")
        params.extend([scope["start"], scope["end"]])
        if scope.get("store") is not None:
            clauses.append("v.store_id = ?")
            params.append(int(scope["store"]))
        if scope.get("product") is not None:
            clauses.append("v.product_id = ?")
            params.append(int(scope["product"]))
    sql = (
        "SELECT v.*, s.end_inventory, s.cumulative_holding, s.cumulative_shortage, "
        "COALESCE(o.quantity, 0) AS orders "
        "FROM SimulationResults v "
        "JOIN InventoryStates s "
        "  ON s.run_id = v.run_id AND s.store_id = v.store_id "
        " AND s.product_id = v.product_id AND s.as_of_week = v.week_start "
        "LEFT JOIN PurchaseOrders o "
        "  ON o.run_id = v.run_id AND o.store_id = v.store_id "
        " AND o.product_id = v.product_id AND o.decision_week = v.week_start "
        f"WHERE {' AND '.join(clauses)} "
        "ORDER BY v.week_start, v.store_id, v.product_id"
    )
    frame = query(sql, tuple(params), stamp)
    frame["week_start"] = pd.to_datetime(frame.week_start)
    if scope is not None:
        allowed = _allowed_pair_set(scope)
        if allowed is not None and not frame.empty:
            mask = pd.MultiIndex.from_frame(frame[["store_id", "product_id"]]).isin(allowed)
            frame = frame.loc[mask].copy()
    return frame


def forecasts(stamp: Revision, run_id: str) -> pd.DataFrame:
    frame = query(
        """SELECT f.*, s.units AS actual
           FROM Forecasts f
           LEFT JOIN WeeklySales s
             ON s.store_id = f.store_id AND s.product_id = f.product_id AND s.week_start = f.target_week
           WHERE f.run_id = ?
           ORDER BY f.forecast_origin, f.store_id, f.product_id, f.horizon, f.quantile""",
        (run_id,),
        stamp,
    )
    for col in ["forecast_origin", "target_week", "fit_cutoff"]:
        frame[col] = pd.to_datetime(frame[col])
    return frame


def forecasts_for_sku(
    stamp: Revision,
    run_id: str,
    store_id: int,
    product_id: int,
    start: str | None = None,
    end: str | None = None,
) -> pd.DataFrame:
    """Fast indexed lookup for a single SKU's forecast trajectories."""
    clauses = ["f.run_id = ?", "f.store_id = ?", "f.product_id = ?"]
    params: list[Any] = [run_id, int(store_id), int(product_id)]
    if start is not None and end is not None:
        clauses.append("f.target_week BETWEEN ? AND ?")
        params.extend([start, end])
    sql = (
        "SELECT f.*, s.units AS actual "
        "FROM Forecasts f "
        "LEFT JOIN WeeklySales s "
        "  ON s.store_id = f.store_id AND s.product_id = f.product_id AND s.week_start = f.target_week "
        f"WHERE {' AND '.join(clauses)} "
        "ORDER BY f.forecast_origin, f.horizon, f.quantile"
    )
    frame = query(sql, tuple(params), stamp)
    for col in ["forecast_origin", "target_week", "fit_cutoff"]:
        frame[col] = pd.to_datetime(frame[col])
    return frame


def select(frame: pd.DataFrame, scope: dict, date_col: str | None = "week_start") -> pd.DataFrame:
    if frame.empty:
        return frame.copy()
    selected = frame
    if scope.get("store") is not None and "store_id" in selected:
        selected = selected.loc[selected.store_id.eq(scope["store"])]
    if scope.get("product") is not None and "product_id" in selected:
        selected = selected.loc[selected.product_id.eq(scope["product"])]
    if scope.get("product_group") is not None and "product_group" in selected:
        selected = selected.loc[selected.product_group.eq(scope["product_group"])]
    if scope.get("abc_xyz") is not None and {"abc_segment", "xyz_segment"} <= set(selected.columns):
        combo = selected["abc_segment"].astype(str) + selected["xyz_segment"].astype(str)
        selected = selected.loc[combo.eq(scope["abc_xyz"])]
    if scope.get("demand_pattern") is not None and "demand_segment" in selected:
        selected = selected.loc[selected.demand_segment.eq(scope["demand_pattern"])]
    allowed = _allowed_pair_set(scope)
    if allowed is not None and {"store_id", "product_id"} <= set(selected.columns) and not selected.empty:
        mask = pd.MultiIndex.from_frame(selected[["store_id", "product_id"]]).isin(allowed)
        selected = selected.loc[mask]
    if date_col and date_col in selected:
        selected = selected.loc[
            pd.to_datetime(selected[date_col]).between(pd.Timestamp(scope["start"]), pd.Timestamp(scope["end"]))
        ]
    return selected.copy()


def run(stamp: Revision, run_id: str) -> dict:
    rows = catalog(stamp)
    selected = rows.loc[rows.run_id.eq(run_id)]
    if len(selected) != 1:
        raise ValueError("Không tìm thấy thực nghiệm.")
    return selected.iloc[0].to_dict()


def score_rows(stamp: Revision, run_id: str, scope: dict) -> pd.DataFrame:
    meta = run(stamp, run_id)
    eff_start = max(str(meta["score_start"]), str(scope["start"]))
    eff_end = min(str(meta["score_end"]), str(scope["end"]))
    if eff_start > eff_end:
        return pd.DataFrame(
            columns=[
                "run_id", "model_id", "policy_id", "store_id", "product_id", "week_start",
                "simulation_week", "receipts", "start_inventory", "demand", "served",
                "lost_sales", "holding_cost", "shortage_cost", "source_artifact_id",
                "end_inventory", "cumulative_holding", "cumulative_shortage", "orders",
            ]
        )
    sub_scope = {**scope, "start": eff_start, "end": eff_end}
    return run_results(stamp, run_id, sub_scope)


def summarize(frame: pd.DataFrame) -> dict[str, float]:
    """Fill rate is demand weighted; never average per-SKU service percentages."""
    if frame.empty:
        return {}
    demand = float(frame.demand.sum())
    holding = float(frame.holding_cost.sum())
    shortage = float(frame.shortage_cost.sum())
    return {
        "total_cost": holding + shortage,
        "holding_cost": holding,
        "shortage_cost": shortage,
        "fill_rate": float(frame.served.sum()) / demand if demand else np.nan,
        "lost_sales": float(frame.lost_sales.sum()),
        "average_inventory": float(frame.end_inventory.mean()),
    }


def comparison(stamp: Revision, scope: dict) -> pd.DataFrame:
    """Compare all official experiments on identical SKU & week-window scope via pushed-down SQL."""
    allowed = _allowed_pair_set(scope)
    if allowed is not None and not allowed:
        return pd.DataFrame()
    clauses = [
        "r.scope = 'official_test'",
        "v.week_start BETWEEN MAX(r.score_start, ?) AND MIN(r.score_end, ?)",
    ]
    params: list[Any] = [scope["start"], scope["end"]]
    if scope.get("store") is not None:
        clauses.append("v.store_id = ?")
        params.append(int(scope["store"]))
    if scope.get("product") is not None:
        clauses.append("v.product_id = ?")
        params.append(int(scope["product"]))

    if allowed is not None:
        # Filter in SQL via store/product intersection or fallback cleanly
        sql = (
            "SELECT r.run_id, r.experiment_id, m.name AS model_name, p.name AS policy_name, "
            "       r.flags_mode, v.store_id, v.product_id, v.demand, v.served, v.lost_sales, "
            "       v.holding_cost, v.shortage_cost, s.end_inventory "
            "FROM SimulationRuns r "
            "JOIN Models m ON m.model_id = r.primary_model_id "
            "JOIN InventoryPolicies p USING(policy_id) "
            "JOIN SimulationResults v ON v.run_id = r.run_id "
            "JOIN InventoryStates s ON s.run_id = v.run_id AND s.store_id = v.store_id "
            " AND s.product_id = v.product_id AND s.as_of_week = v.week_start "
            f"WHERE {' AND '.join(clauses)}"
        )
        raw = query(sql, tuple(params), stamp)
        if raw.empty:
            return pd.DataFrame()
        mask = pd.MultiIndex.from_frame(raw[["store_id", "product_id"]]).isin(allowed)
        raw = raw.loc[mask]
        if raw.empty:
            return pd.DataFrame()
        rows = []
        for (rid, eid, mname, pname), g in raw.groupby(
            ["run_id", "experiment_id", "model_name", "policy_name"], sort=False
        ):
            stats = summarize(g)
            if stats:
                rows.append({"run_id": rid, "experiment_id": eid, "model_name": mname, "policy_name": pname, **stats})
        frame = pd.DataFrame(rows).sort_values("experiment_id").reset_index(drop=True) if rows else pd.DataFrame()
    else:
        sql = (
            "SELECT r.run_id, r.experiment_id, m.name AS model_name, p.name AS policy_name, "
            "       SUM(v.holding_cost) + SUM(v.shortage_cost) AS total_cost, "
            "       SUM(v.holding_cost) AS holding_cost, "
            "       SUM(v.shortage_cost) AS shortage_cost, "
            "       1.0 * SUM(v.served) / NULLIF(SUM(v.demand), 0) AS fill_rate, "
            "       1.0 * SUM(v.lost_sales) AS lost_sales, "
            "       AVG(s.end_inventory) AS average_inventory "
            "FROM SimulationRuns r "
            "JOIN Models m ON m.model_id = r.primary_model_id "
            "JOIN InventoryPolicies p USING(policy_id) "
            "JOIN SimulationResults v ON v.run_id = r.run_id "
            "JOIN InventoryStates s ON s.run_id = v.run_id AND s.store_id = v.store_id "
            " AND s.product_id = v.product_id AND s.as_of_week = v.week_start "
            f"WHERE {' AND '.join(clauses)} "
            "GROUP BY r.run_id, r.experiment_id, m.name, p.name "
            "ORDER BY r.experiment_id"
        )
        frame = query(sql, tuple(params), stamp)

    if frame.empty:
        return frame
    benchmark = frame.loc[frame.experiment_id.eq("EXP01"), "total_cost"]
    denominator = float(benchmark.iloc[0]) if len(benchmark) else np.nan
    frame["cost_reduction"] = 1.0 - frame.total_cost / denominator if denominator > 0 else np.nan
    return frame


def official_forecast_metrics_by_run(stamp: Revision, scope: dict) -> pd.DataFrame:
    """Compute official-window forecast accuracy across all runs via single SQL query."""
    allowed = _allowed_pair_set(scope)
    if allowed is not None and not allowed:
        return pd.DataFrame()
    clauses = [
        "r.scope = 'official_test'",
        "f.quantile = -1",
        "f.prediction IS NOT NULL",
        "s.units IS NOT NULL",
        "f.target_week BETWEEN ? AND ?",
    ]
    params: list[Any] = [scope["start"], scope["end"]]
    if scope.get("store") is not None:
        clauses.append("f.store_id = ?")
        params.append(int(scope["store"]))
    if scope.get("product") is not None:
        clauses.append("f.product_id = ?")
        params.append(int(scope["product"]))

    if allowed is not None:
        # Keep store/product columns for pair filtering
        sql = (
            "SELECT f.run_id, f.store_id, f.product_id, f.prediction, s.units AS actual "
            "FROM Forecasts f "
            "JOIN SimulationRuns r ON r.run_id = f.run_id "
            "JOIN WeeklySales s ON s.store_id = f.store_id AND s.product_id = f.product_id AND s.week_start = f.target_week "
            f"WHERE {' AND '.join(clauses)}"
        )
        raw = query(sql, tuple(params), stamp)
        if raw.empty:
            return pd.DataFrame()
        mask = pd.MultiIndex.from_frame(raw[["store_id", "product_id"]]).isin(allowed)
        raw = raw.loc[mask]
        if raw.empty:
            return pd.DataFrame()
        rows = []
        for rid, g in raw.groupby("run_id"):
            e = g.prediction - g.actual
            denom = g.actual.sum()
            rows.append(
                {
                    "run_id": rid,
                    "n_forecast": int(len(g)),
                    "MAE": float(e.abs().mean()),
                    "RMSE": float(np.sqrt((e**2).mean())),
                    "WAPE": float(e.abs().sum() / denom) if denom else np.nan,
                    "Bias": float(e.mean()),
                }
            )
        return pd.DataFrame(rows)

    sql = (
        "SELECT f.run_id, COUNT(*) AS n_forecast, "
        "       AVG(ABS(f.prediction - s.units)) AS MAE, "
        "       SQRT(AVG((f.prediction - s.units) * (f.prediction - s.units))) AS RMSE, "
        "       SUM(ABS(f.prediction - s.units)) / NULLIF(SUM(s.units), 0) AS WAPE, "
        "       AVG(f.prediction - s.units) AS Bias "
        "FROM Forecasts f "
        "JOIN SimulationRuns r ON r.run_id = f.run_id "
        "JOIN WeeklySales s ON s.store_id = f.store_id AND s.product_id = f.product_id AND s.week_start = f.target_week "
        f"WHERE {' AND '.join(clauses)} "
        "GROUP BY f.run_id"
    )
    return query(sql, tuple(params), stamp)


def experiment_metrics_table(stamp: Revision, scope_name: str | None = None) -> pd.DataFrame:
    if scope_name is None:
        return query(
            """SELECT e.*, r.experiment_id, m.name AS model_name, p.name AS policy_name
               FROM ExperimentMetrics e
               JOIN SimulationRuns r ON r.run_id = e.run_id
               JOIN Models m ON m.model_id = e.model_id
               JOIN InventoryPolicies p ON p.policy_id = e.policy_id""",
            (),
            stamp,
        )
    return query(
        """SELECT e.*, r.experiment_id, m.name AS model_name, p.name AS policy_name
           FROM ExperimentMetrics e
           JOIN SimulationRuns r ON r.run_id = e.run_id
           JOIN Models m ON m.model_id = e.model_id
           JOIN InventoryPolicies p ON p.policy_id = e.policy_id
           WHERE e.scope = ?""",
        (scope_name,),
        stamp,
    )


def forecast_metrics(frame: pd.DataFrame) -> pd.DataFrame:
    rows = []
    point = frame.loc[frame["quantile"].eq(-1) & frame.prediction.notna() & frame.actual.notna()]
    for horizon, g in point.groupby("horizon"):
        error = g.prediction - g.actual
        denom = g.actual.sum()
        rows.append(
            {
                "horizon": int(horizon),
                "n": len(g),
                "MAE": error.abs().mean(),
                "RMSE": np.sqrt((error**2).mean()),
                "WAPE": error.abs().sum() / denom if denom else np.nan,
                "Bias": error.mean(),
            }
        )
    return pd.DataFrame(rows)


@st.cache_data(ttl=900, max_entries=16, show_spinner=False)
def segments(stamp: Revision, start: str, end: str) -> pd.DataFrame:
    frame = observations(stamp)
    frame = frame.loc[frame.week_start.between(pd.Timestamp(start), pd.Timestamp(end))]
    if frame.empty:
        return pd.DataFrame()
    frame = frame.rename(columns={"store_id": "Store", "product_id": "Product", "week_start": "date", "units": "sales"})
    return series_statistics(frame).rename(columns={"Store": "store_id", "Product": "product_id"})


@st.cache_data(ttl=900, max_entries=48, show_spinner=False)
def artifact_csv(relative: str, modified_ns: int) -> pd.DataFrame:
    """Explicit internal relative paths only; mtime participates in cache identity."""
    path = (ROOT / relative).resolve()
    path.relative_to(ROOT)
    return pd.read_csv(path)


def csv(relative: str) -> pd.DataFrame:
    path = ROOT / relative
    if not path.is_file():
        return pd.DataFrame()
    return artifact_csv(relative, path.stat().st_mtime_ns)


@st.cache_data(ttl=900, max_entries=16, show_spinner=False)
def artifact_json(relative: str, modified_ns: int) -> Any:
    path = (ROOT / relative).resolve()
    path.relative_to(ROOT)
    return json.loads(path.read_text(encoding="utf-8"))


def read_json_artifact(relative: str) -> Any:
    path = ROOT / relative
    if not path.is_file():
        return None
    return artifact_json(relative, path.stat().st_mtime_ns)


def source_checks(stamp: Revision) -> pd.DataFrame:
    assets = query("SELECT relative_path, sha256 FROM Artifacts", (), stamp)
    rows = []
    for row in assets.itertuples(index=False):
        path = (ROOT / row.relative_path).resolve()
        path.relative_to(ROOT)
        actual = sha256(path) if path.is_file() else None
        rows.append({"Tệp": row.relative_path, "SHA-256 đúng": actual == row.sha256})
    return pd.DataFrame(rows)


def model_info(stamp: Revision, run_id: str) -> dict[str, Any]:
    meta = run(stamp, run_id)
    frame = query("SELECT * FROM Models WHERE model_id=?", (meta["primary_model_id"],), stamp)
    result = frame.iloc[0].to_dict()
    result["config"] = json.loads(result.pop("config_json"))
    return result


def explanation_provenance(model_name: str) -> dict[str, str]:
    """Phase6 SHAP/importance came from the last rolling block, not final weights."""
    fits = csv("results/forecasting/fit_log.csv")
    if fits.empty:
        return {}
    rows = fits.loc[fits.model.eq(model_name) & fits.horizon.eq(1)]
    if rows.empty:
        return {}
    cutoff = pd.to_datetime(rows.cutoff).max()
    samples = csv(f"results/forecasting/shap_rows_{model_name}_h1.csv")
    if samples.empty:
        return {}
    return {
        "fit_cutoff": cutoff.strftime("%Y-%m-%d"),
        "sample_origin": str(samples.forecast_origin.iloc[0])[:10],
        "version_scope": "rolling_oof",
        "horizon": "H1",
    }


def official_run_dir() -> str | None:
    pointer = read_json_artifact("results/official_test/latest.json")
    if not isinstance(pointer, dict):
        return None
    return str(pointer.get("run_dir", "")) or None


def shap_sample_data(model_name: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return (shap_values_df, row_keys_df) for Phase 6 rolling OOF H1 sample."""
    values = csv(f"results/forecasting/shap_{model_name}_h1.csv")
    keys = csv(f"results/forecasting/shap_rows_{model_name}_h1.csv")
    return values, keys
