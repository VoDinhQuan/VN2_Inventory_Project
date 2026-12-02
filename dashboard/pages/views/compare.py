"""TRANG 09 — MODEL PERFORMANCE LAB: Leaderboard, Baseline vs ML, Horizon & Heatmap."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from dashboard.components.alerts import alert_panel
from dashboard.components.charts import render_chart
from dashboard.components.common import LABELS, context
from dashboard.components.decisions_ui import model_card
from dashboard.components.layout import methodology_info, section_header
from dashboard.components.states import empty_state
from dashboard.components.tables import data_table
from dashboard.services import data
from dashboard.styles.charts import prepare_scatter_labels
from dashboard.styles.tokens import (
    ACTUAL_NAVY,
    BENCHMARK_NEUTRAL,
    FORECAST_BLUE,
    IMPROVEMENT_GREEN,
    RISK_AMBER,
    RISK_RED,
)

stamp, scope = context()

alert_panel(
    "Trung lập đánh giá Baseline vs Machine Learning",
    "Dữ liệu thực nghiệm cho thấy ML không tự động thắng Baseline trên mọi thước đo: Official Benchmark / SBA / Croston dẫn đầu ở nhiều chỉ tiêu. Mọi cấu hình kém benchmark đều được giữ nguyên minh bạch.",
    tone="info",
    rule="Official Test (Week 1–8) & Historical OOF (38 origins) hiển thị tách biệt",
)

comparison = data.comparison(stamp, scope)
if comparison.empty:
    empty_state("Không có dữ liệu Official Test trong khoảng ngày lọc", "Mở rộng khoảng ngày để xem kết quả 16 thực nghiệm.")
    st.stop()

fc_by_run = data.official_forecast_metrics_by_run(stamp, scope)
board = comparison.merge(fc_by_run, on="run_id", how="left")

# Runtime from Phase 8 artifact
runtime_df = data.csv(f"results/official_test/{data.official_run_dir()}/decision_runtime.csv") if data.official_run_dir() else pd.DataFrame()
if not runtime_df.empty:
    rt = (
        runtime_df.loc[~runtime_df["experiment"].eq("__shared_quantile__")]
        .groupby("experiment", as_index=False)["seconds"]
        .sum()
        .rename(columns={"experiment": "experiment_id", "seconds": "decision_runtime_s"})
    )
    board = board.merge(rt, on="experiment_id", how="left")

# Highlight Model Cards
best_cost = board.sort_values("total_cost").iloc[0]
best_fill = board.sort_values("fill_rate", ascending=False).iloc[0]
best_mae = board.sort_values("MAE").iloc[0] if "MAE" in board and board["MAE"].notna().any() else best_cost
best_ml = board.loc[board["model_name"].str.contains("lightgbm|catboost", case=False, na=False)].sort_values("total_cost")
best_ml_row = best_ml.iloc[0] if not best_ml.empty else best_cost

mc1, mc2, mc3, mc4 = st.columns(4)
with mc1:
    model_card(
        f"Chi phí thấp nhất: {best_cost['experiment_id']}",
        best_cost["model_name"],
        best_cost["policy_name"],
        "Official Score",
        cost=float(best_cost["total_cost"]),
        fill_rate=float(best_cost["fill_rate"]),
        mae=float(best_cost["MAE"]) if pd.notna(best_cost.get("MAE")) else None,
        note="Thấp nhất về tổng chi phí nhưng cần đối chiếu Fill rate.",
    )
with mc2:
    model_card(
        f"Fill rate cao nhất: {best_fill['experiment_id']}",
        best_fill["model_name"],
        best_fill["policy_name"],
        "Official Score",
        cost=float(best_fill["total_cost"]),
        fill_rate=float(best_fill["fill_rate"]),
        mae=float(best_fill["MAE"]) if pd.notna(best_fill.get("MAE")) else None,
        note="Mức độ phục vụ dẫn đầu phạm vi lọc.",
    )
with mc3:
    model_card(
        f"MAE thấp nhất (Test): {best_mae['experiment_id']}",
        best_mae["model_name"],
        best_mae["policy_name"],
        "Target W1–W8",
        mae=float(best_mae["MAE"]) if pd.notna(best_mae.get("MAE")) else None,
        rmse=float(best_mae["RMSE"]) if pd.notna(best_mae.get("RMSE")) else None,
        wape=float(best_mae["WAPE"]) if pd.notna(best_mae.get("WAPE")) else None,
        note="Sai số điểm thấp chưa bảo đảm chi phí tồn kho thấp nhất.",
    )
with mc4:
    model_card(
        f"ML chi phí thấp nhất: {best_ml_row['experiment_id']}",
        best_ml_row["model_name"],
        best_ml_row["policy_name"],
        "Official Score",
        cost=float(best_ml_row["total_cost"]),
        fill_rate=float(best_ml_row["fill_rate"]),
        mae=float(best_ml_row["MAE"]) if pd.notna(best_ml_row.get("MAE")) else None,
        note="Scaling cải thiện đáng kể hiệu năng LightGBM/CatBoost.",
    )

# Interactive sorting & chart metric
ctrl1, ctrl2 = st.columns([0.45, 0.55], vertical_alignment="bottom")
with ctrl1:
    sort_col = st.selectbox(
        "Sắp xếp Leaderboard theo chỉ số",
        ["total_cost", "MAE", "RMSE", "WAPE", "fill_rate", "cost_reduction"],
        format_func=lambda x: LABELS.get(x, x),
        key="compare_sort",
    )
with ctrl2:
    bar_metric = (
        st.segmented_control(
            "Thước đo biểu đồ so sánh",
            ["MAE", "RMSE", "WAPE", "Bias", "total_cost"],
            default="MAE",
            required=True,
            key="compare_bar_metric",
        )
        or "MAE"
    )

asc = sort_col not in {"fill_rate", "cost_reduction"}
board_sorted = board.sort_values(sort_col, ascending=asc).reset_index(drop=True)

data_table(
    board_sorted.drop(columns=["run_id"]),
    "Leaderboard 16 cấu hình (Forecast Metrics + Inventory Performance)",
    {**LABELS, "decision_runtime_s": "Runtime quyết định (s)"},
    key="compare_leaderboard",
    searchable=True,
    highlight_reduction=True,
    export_filename="VN2_model_leaderboard.csv",
)

# Charts: Selected Metric Comparison + Accuracy vs Cost Scatter
c_left, c_right = st.columns(2)
with c_left:
    plot_df = board.sort_values(bar_metric, ascending=(bar_metric != "Bias"))
    colors = [
        FORECAST_BLUE
        if ("lightgbm" in str(m) or "catboost" in str(m))
        else ACTUAL_NAVY
        if eid == "EXP01"
        else IMPROVEMENT_GREEN
        for eid, m in zip(plot_df["experiment_id"], plot_df["model_name"])
    ]
    fig_m = go.Figure()
    fig_m.add_bar(
        x=plot_df["experiment_id"],
        y=plot_df[bar_metric],
        marker_color=colors,
        text=[f"{v:.3f}" if bar_metric in {"MAE", "RMSE", "WAPE", "Bias"} else f"{v:,.1f}" for v in plot_df[bar_metric]],
        textposition="outside",
        hovertemplate="%{x}<br>" + f"{LABELS.get(bar_metric, bar_metric)}: " + "%{y:.4f}<extra></extra>",
    )
    render_chart(
        fig_m,
        f"So sánh {LABELS.get(bar_metric, bar_metric)} (Navy = Official · Xanh lá = Baseline · Xanh dương = ML)",
        "compare_cost",
        subtitle="Giữ đầy đủ các mô hình kể cả cấu hình có sai số hoặc chi phí cao hơn benchmark.",
        x_title="Thực nghiệm",
        y_title=LABELS.get(bar_metric, bar_metric),
        height=380,
        hovermode="closest",
        show_legend=False,
    )

with c_right:
    if "MAE" in board and board["MAE"].notna().any():
        placed_sc = prepare_scatter_labels(
            board.dropna(subset=["MAE", "total_cost"]),
            "MAE",
            "total_cost",
            "experiment_id",
            x_tol=0.09,
            y_tol=0.09,
        )
        fig_sc = go.Figure()
        for pol, grp in placed_sc.groupby("policy_name"):
            fig_sc.add_scatter(
                x=grp["MAE"],
                y=grp["total_cost"],
                mode="markers+text",
                text=grp["_label"],
                textposition=grp["_textpos"].tolist(),
                name=pol,
                marker={"size": 10},
                hovertemplate="%{text}<br>MAE: %{x:.3f}<br>Chi phí: %{y:,.1f} EUR<extra></extra>",
            )
        xmin, xmax = float(placed_sc["MAE"].min()), float(placed_sc["MAE"].max())
        xpad = max((xmax - xmin) * 0.18, 0.04)
        ymin, ymax = float(placed_sc["total_cost"].min()), float(placed_sc["total_cost"].max())
        ypad = max((ymax - ymin) * 0.14, 90.0)
        fig_sc.update_xaxes(range=[xmin - xpad, xmax + xpad])
        fig_sc.update_yaxes(range=[ymin - ypad, ymax + ypad])
        render_chart(
            fig_sc,
            "Sai số dự báo (MAE) vs Tổng chi phí (Tương quan mô tả)",
            "compare_error",
            subtitle="Forecast pooled Week 1–8 và Score Week 3–8 khác phạm vi tuần; điểm trùng MAE/Cost được gộp nhãn.",
            x_title="MAE (đv/SKU-tuần)",
            y_title="Tổng chi phí (EUR)",
            height=380,
            hovermode="closest",
        )

# Error by Horizon + Normalized Performance Heatmap
run_dir = data.official_run_dir()
h_df = data.csv(f"results/official_test/{run_dir}/forecast_metrics_horizon.csv") if run_dir else pd.DataFrame()
col_h, col_hm = st.columns(2)
with col_h:
    if not h_df.empty:
        fig_hz = go.Figure()
        for h, grp in h_df.groupby("horizon"):
            fig_hz.add_scatter(x=grp["model"], y=grp["MAE"], mode="lines+markers", name=f"Horizon H{int(h)}")
        render_chart(
            fig_hz,
            "MAE theo tầm dự báo H1, H2, H3 qua các thực nghiệm",
            "compare_horizon_mae",
            subtitle="Từ tệp forecast_metrics_horizon.csv (Official Test 6 origins × 599 SKUs).",
            x_title="Thực nghiệm",
            y_title="MAE (đv)",
            height=360,
        )

with col_hm:
    hm_cols = [c for c in ["total_cost", "fill_rate", "MAE", "RMSE", "WAPE"] if c in board.columns and board[c].notna().any()]
    if hm_cols:
        mat = board.set_index("experiment_id")[hm_cols].copy()
        # Normalize 0 (worst) -> 1 (best) per column for visual heatmap
        norm = pd.DataFrame(index=mat.index)
        for c in hm_cols:
            mn, mx = mat[c].min(), mat[c].max()
            if mx > mn:
                norm[c] = (mat[c] - mn) / (mx - mn) if c == "fill_rate" else (mx - mat[c]) / (mx - mn)
            else:
                norm[c] = 0.5
        fig_hm = go.Figure(
            data=go.Heatmap(
                z=norm.to_numpy(),
                x=[LABELS.get(c, c) for c in hm_cols],
                y=norm.index.tolist(),
                text=[[f"{mat.loc[r, c]:.3f}" if c in {"MAE", "RMSE", "WAPE"} else f"{mat.loc[r, c]*100:.1f}%" if c == "fill_rate" else f"{mat.loc[r, c]:,.1f}" for c in hm_cols] for r in norm.index],
                texttemplate="%{text}",
                colorscale="RdYlGn",
                showscale=False,
            )
        )
        render_chart(
            fig_hm,
            "Heatmap hiệu năng chuẩn hóa (Xanh = tốt hơn tương đối)",
            "compare_heatmap",
            subtitle="Chuẩn hóa min–max từng cột: Fill rate cao hơn là tốt; Cost/MAE/RMSE/WAPE thấp hơn là tốt.",
            height=410,
            hovermode="closest",
            show_legend=False,
        )

# Historical OOF Validation Comparison (Phase 5 + Phase 6) & Optuna Hyperparameters
tab_oof, tab_hp = st.tabs(
    ["Baseline vs ML trên Historical OOF (38 origins · Phase 5–6)", "Metadata Siêu tham số (Optuna Trials)"],
    on_change="rerun",
)
if tab_oof.open:
    with tab_oof:
        b_oof = data.csv("results/baselines/metrics_overall.csv")
        m_oof = data.csv("results/forecasting/metrics_overall.csv")
        if not b_oof.empty:
            b_oof = b_oof.assign(family_group="Baseline (Phase 5)")
        if not m_oof.empty:
            m_oof = m_oof.assign(family_group=np.where(m_oof["model"].str.contains("lightgbm|catboost"), "ML (Phase 6)", "Baseline"))
        oof_all = pd.concat([b_oof, m_oof], ignore_index=True).drop_duplicates(subset=["model"])
        if not oof_all.empty:
            data_table(
                oof_all[["model", "family_group", "MAE", "RMSE", "WAPE", "Bias", "MASE", "n"]].sort_values("MAE"),
                "Xếp hạng Historical OOF (10/07/2023–08/04/2024)",
                {**LABELS, "model": "Mô hình", "family_group": "Nhóm"},
                key="compare_oof_table",
            )

if tab_hp.open:
    with tab_hp:
        sel_params = data.read_json_artifact("results/forecasting/selected_params.json")
        if sel_params:
            st.json(sel_params)
        opt_lgb = data.csv("results/forecasting/optuna_lightgbm.csv")
        opt_cb = data.csv("results/forecasting/optuna_catboost.csv")
        if not opt_lgb.empty or not opt_cb.empty:
            c1, c2 = st.columns(2)
            with c1:
                if not opt_lgb.empty:
                    data_table(opt_lgb, "Optuna LightGBM Trials (2 trials · seed 2026)", LABELS, key="compare_opt_lgb")
            with c2:
                if not opt_cb.empty:
                    data_table(opt_cb, "Optuna CatBoost Trials (2 trials · seed 2026)", LABELS, key="compare_opt_cb")

methodology_info(
    "Lưu ý so sánh mô hình",
    [
        "Không xem 16 experiments là mẫu độc lập vì một số cấu hình chia sẻ chung bộ dự báo hoặc policy.",
        "Ngân sách Optuna Phase 6 giới hạn ở 2 trials/family và tối đa 80 cây/lần lặp để tránh quá khớp và giữ thời gian tính toán.",
    ],
)
