"""TRANG 01 — EXECUTIVE OVERVIEW: Supply chain cost, service level, trade-offs, and insights."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from dashboard.components.charts import render_chart
from dashboard.components.common import LABELS, context, metric, score_caption
from dashboard.components.insights import insights_grid
from dashboard.components.layout import methodology_info, section_header
from dashboard.components.metrics import format_number
from dashboard.components.states import empty_state
from dashboard.components.tables import data_table
from dashboard.services import data, insights
from dashboard.styles.tokens import (
    ACTUAL_NAVY,
    BENCHMARK_NEUTRAL,
    FORECAST_BLUE,
    IMPROVEMENT_GREEN,
    RISK_AMBER,
    RISK_RED,
)

stamp, scope = context()
score_caption(stamp, scope)

pairs = data.scoped_pairs(stamp, scope)
cols_scope = st.columns(3)
for col, label, val, icon in zip(
    cols_scope,
    ["Cửa hàng", "Sản phẩm", "Cặp Store–Product"],
    [pairs.store_id.nunique(), pairs.product_id.nunique(), len(pairs)],
    [":material/store:", ":material/category:", ":material/hub:"],
):
    with col:
        metric(
            label,
            val,
            help="Số mã/cặp thực tế trong danh mục theo bộ lọc hiện tại. Không tạo tích Descartes.",
            decimals=0,
            icon=icon,
        )

frame = data.score_rows(stamp, scope["run_id"], scope)
if frame.empty:
    st.info("Không có kết quả trong score window và bộ lọc hiện tại. Mở rộng phạm vi tuần hoặc đặt lại bộ lọc.")
    st.stop()

summary = data.summarize(frame)
comparison = data.comparison(stamp, scope)
selected_row = comparison.loc[comparison.run_id.eq(scope["run_id"])].iloc[0]
bench_rows = comparison.loc[comparison.experiment_id.eq("EXP01")]
bench_row = bench_rows.iloc[0] if not bench_rows.empty else None

# Weekly series for KPI sparklines and cost trend chart
weekly = (
    frame.groupby("week_start", as_index=False)
    .agg(
        holding_cost=("holding_cost", "sum"),
        shortage_cost=("shortage_cost", "sum"),
        lost_sales=("lost_sales", "sum"),
        served=("served", "sum"),
        demand=("demand", "sum"),
        average_inventory=("end_inventory", "mean"),
    )
    .sort_values("week_start")
)
weekly["total_cost"] = weekly["holding_cost"] + weekly["shortage_cost"]
weekly["fill_rate_pct"] = np.where(
    weekly["demand"] > 0, weekly["served"] / weekly["demand"] * 100.0, np.nan
)

# Forecast accuracy on active official scope
fc_metrics = data.official_forecast_metrics_by_run(stamp, scope)
sel_fc = fc_metrics.loc[fc_metrics.run_id.eq(scope["run_id"])] if not fc_metrics.empty else pd.DataFrame()
wape_pct = float(sel_fc.iloc[0]["WAPE"] * 100.0) if not sel_fc.empty and pd.notna(sel_fc.iloc[0]["WAPE"]) else np.nan
mae_val = float(sel_fc.iloc[0]["MAE"]) if not sel_fc.empty and pd.notna(sel_fc.iloc[0]["MAE"]) else np.nan

# Deltas vs EXP01 benchmark on identical scope
is_bench = bench_row is None or selected_row["experiment_id"] == "EXP01"
if not is_bench and bench_row is not None:
    dcost = summary["total_cost"] - float(bench_row["total_cost"])
    dfill = (summary["fill_rate"] - float(bench_row["fill_rate"])) * 100.0
    dlost = summary["lost_sales"] - float(bench_row["lost_sales"])
    dinv = summary["average_inventory"] - float(bench_row["average_inventory"])
    cost_delta: str | float = f"{format_number(dcost, 1)} EUR"
    cost_arrow = "down" if dcost < 0 else "up" if dcost > 0 else "off"
    cost_color = "inverse"
    fill_delta: str | float = f"{format_number(dfill, 2)} đ.pt"
    fill_arrow = "up" if dfill > 0 else "down" if dfill < 0 else "off"
    fill_color = "normal"
    lost_delta: str | float = f"{format_number(dlost, 0)} đv"
    lost_arrow = "down" if dlost < 0 else "up" if dlost > 0 else "off"
    lost_color = "inverse"
    inv_delta: str | float = f"{format_number(dinv, 2)} đv"
    inv_arrow = "down" if dinv < 0 else "up" if dinv > 0 else "off"
    bench_desc = "so với EXP01"
else:
    cost_delta = 0
    cost_arrow = "off"
    cost_color = "off"
    fill_delta = 0
    fill_arrow = "off"
    fill_color = "off"
    lost_delta = 0
    lost_arrow = "off"
    lost_color = "off"
    inv_delta = 0
    inv_arrow = "off"
    bench_desc = "Mốc Benchmark (EXP01)"

section_header(
    "Chỉ số hiệu quả điều hành (Score Window)",
    "Đánh giá chi phí tồn kho, mức độ phục vụ và độ chính xác dự báo so với Benchmark EXP01 trên cùng phạm vi SKU/tuần.",
    icon=":material/monitoring:",
)

row1 = st.columns(3)
with row1[0]:
    metric(
        "Tổng chi phí",
        summary["total_cost"],
        "EUR",
        help="Holding + Shortage trong score window (Week 3–8 giao bộ lọc ngày). Công thức: Σ(0,2 × End Inv + 1,0 × Lost).",
        decimals=1,
        delta=cost_delta,
        delta_color=cost_color,
        delta_arrow=cost_arrow,
        delta_description=bench_desc,
        icon=":material/payments:",
        chart_data=weekly["total_cost"].round(2).tolist(),
        chart_type="area",
    )
with row1[1]:
    metric(
        "Giảm chi phí",
        selected_row["cost_reduction"] * 100.0,
        "%",
        help="(1 − Total Cost / Benchmark EXP01 Cost) × 100 trên cùng SKU và tuần. Dương là tiết kiệm hơn EXP01.",
        decimals=2,
        delta=f"Holding {format_number(summary['holding_cost'], 1)} EUR",
        delta_color="off",
        delta_arrow="off",
        delta_description=f"Shortage {format_number(summary['shortage_cost'], 1)} EUR",
        icon=":material/trending_down:",
    )
with row1[2]:
    metric(
        "Fill rate",
        summary["fill_rate"] * 100.0,
        "%",
        help="Demand-weighted fill rate = Σ Served / Σ Demand × 100. Không trung bình cộng tỷ lệ từng SKU.",
        decimals=2,
        delta=fill_delta,
        delta_color=fill_color,
        delta_arrow=fill_arrow,
        delta_description=bench_desc,
        icon=":material/verified:",
        chart_data=weekly["fill_rate_pct"].ffill().fillna(0).round(2).tolist(),
        chart_type="line",
    )

row2 = st.columns(3)
with row2[0]:
    metric(
        "Lost sales",
        summary["lost_sales"],
        "đv",
        help="Tổng đơn vị nhu cầu không được phục vụ trong simulator (mất doanh số, không backorder).",
        decimals=0,
        delta=lost_delta,
        delta_color=lost_color,
        delta_arrow=lost_arrow,
        delta_description=bench_desc,
        icon=":material/production_quantity_limits:",
        chart_data=weekly["lost_sales"].astype(float).tolist(),
        chart_type="bar",
    )
with row2[1]:
    metric(
        "Tồn bình quân",
        summary["average_inventory"],
        "đv/SKU-tuần",
        help="Trung bình tồn kho cuối tuần trên mỗi cặp SKU–tuần trong score window.",
        decimals=2,
        delta=inv_delta,
        delta_color="off",
        delta_arrow=inv_arrow,
        delta_description=bench_desc,
        icon=":material/inventory:",
        chart_data=weekly["average_inventory"].round(2).tolist(),
        chart_type="line",
    )
with row2[2]:
    metric(
        "WAPE dự báo (H1–H3)",
        wape_pct,
        "%",
        help="WAPE = Σ|Prediction − Actual| / Σ Actual × 100 trên các tuần đích thuộc bộ lọc (H1–H3 gộp).",
        decimals=2,
        delta=f"MAE {format_number(mae_val, 3)} đv" if np.isfinite(mae_val) else None,
        delta_color="off",
        delta_arrow="off",
        delta_description="Sai số tuyệt đối TB",
        icon=":material/query_stats:",
    )

# Executive Insights (rule-based from real filtered data)
scope_desc = f"{len(pairs)} cặp · {selected_row['experiment_id']}"
exec_insights = insights.overview_insights(comparison, scope["run_id"], summary, frame, scope_desc)
if exec_insights:
    section_header(
        "Nhận định điều hành tự động (Rule-based)",
        "Tổng hợp từ số liệu thực theo bộ lọc hiện tại; công khai đánh đổi chi phí – phục vụ, không phải dự đoán AI.",
        icon=":material/lightbulb:",
    )
    insights_grid(exec_insights, columns=3)

# Charts Row 1: Cost Trend + Actual vs Forecast
col_left, col_right = st.columns(2)
with col_left:
    fig_cost = go.Figure()
    fig_cost.add_bar(
        x=weekly["week_start"],
        y=weekly["holding_cost"],
        name="Holding Cost (EUR)",
        marker_color=FORECAST_BLUE,
    )
    fig_cost.add_bar(
        x=weekly["week_start"],
        y=weekly["shortage_cost"],
        name="Shortage Cost (EUR)",
        marker_color=RISK_RED,
    )
    fig_cost.add_scatter(
        x=weekly["week_start"],
        y=weekly["total_cost"],
        name="Tổng chi phí (EUR)",
        mode="lines+markers",
        line={"color": ACTUAL_NAVY, "width": 2.6},
        marker={"size": 7},
    )
    fig_cost.update_layout(barmode="stack")
    render_chart(
        fig_cost,
        "Diễn biến chi phí Holding vs Shortage theo tuần",
        "overview_cost",
        subtitle="Chi phí tồn kho và thiếu hàng cấu thành tổng chi phí qua các tuần tính điểm.",
        x_title="Tuần tính điểm",
        y_title="Chi phí (EUR)",
        height=370,
    )

with col_right:
    fc_run = data.select(data.forecasts(stamp, scope["run_id"]), scope, "target_week")
    fc_point = fc_run.loc[fc_run["quantile"].eq(-1) & fc_run["prediction"].notna() & fc_run["actual"].notna()]
    if not fc_point.empty:
        # Mean across overlapping horizons per target_week to avoid double counting actual_sum
        fc_weekly = (
            fc_point.groupby(["target_week", "store_id", "product_id"], as_index=False)
            .agg(actual=("actual", "first"), prediction=("prediction", "mean"))
            .groupby("target_week", as_index=False)
            .agg(actual=("actual", "sum"), prediction=("prediction", "sum"))
            .sort_values("target_week")
        )
        fig_fc = go.Figure()
        fig_fc.add_scatter(
            x=fc_weekly["target_week"],
            y=fc_weekly["actual"],
            name="Doanh số thực tế (Actual)",
            mode="lines+markers",
            line={"color": ACTUAL_NAVY, "width": 2.6},
        )
        fig_fc.add_scatter(
            x=fc_weekly["target_week"],
            y=fc_weekly["prediction"],
            name=f"Dự báo TB ({selected_row['model_name']})",
            mode="lines+markers",
            line={"color": FORECAST_BLUE, "width": 2.4, "dash": "dot"},
        )
        render_chart(
            fig_fc,
            "Tổng doanh số thực tế vs Dự báo theo tuần đích",
            "overview_actual_vs_forecast",
            subtitle="So sánh tổng cầu thực tế với mức dự báo trung bình (qua các horizon cùng tuần đích).",
            x_title="Tuần đích",
            y_title="Tổng đơn vị (đv)",
            height=370,
        )
    else:
        empty_state("Actual vs Dự báo", "Không có điểm dự báo khớp khoảng tuần trong bộ lọc.")

# Charts Row 2: Policy Performance + Top Risk Products
col_pol, col_risk = st.columns(2)
with col_pol:
    ranked_comp = comparison.sort_values("total_cost", ascending=False).copy()
    colors = [
        FORECAST_BLUE
        if rid == scope["run_id"]
        else ACTUAL_NAVY
        if eid == "EXP01"
        else IMPROVEMENT_GREEN
        if red > 0
        else BENCHMARK_NEUTRAL
        for rid, eid, red in zip(ranked_comp["run_id"], ranked_comp["experiment_id"], ranked_comp["cost_reduction"])
    ]
    fig_pol = go.Figure()
    fig_pol.add_bar(
        y=ranked_comp["experiment_id"] + " · " + ranked_comp["model_name"],
        x=ranked_comp["total_cost"],
        orientation="h",
        marker_color=colors,
        text=[f"{c:,.1f} € ({f*100:.1f}% fill)" for c, f in zip(ranked_comp["total_cost"], ranked_comp["fill_rate"])],
        textposition="auto",
        customdata=np.stack([ranked_comp["fill_rate"] * 100.0, ranked_comp["cost_reduction"] * 100.0], axis=-1),
        hovertemplate="%{y}<br>Chi phí: %{x:,.1f} EUR<br>Fill rate: %{customdata[0]:.2f}%<br>Giảm cost vs EXP01: %{customdata[1]:+.2f}%<extra></extra>",
    )
    render_chart(
        fig_pol,
        "Xếp hạng 16 thực nghiệm theo Tổng chi phí",
        "overview_policy_rank",
        subtitle="Xanh dương = đang chọn · Navy = Benchmark EXP01 · Xanh lá = chi phí thấp hơn EXP01.",
        x_title="Tổng chi phí (EUR)",
        y_title="Thực nghiệm",
        height=430,
        hovermode="closest",
        show_legend=False,
    )

with col_risk:
    top_risk = (
        frame.groupby(["store_id", "product_id"], as_index=False)
        .agg(lost_sales=("lost_sales", "sum"), shortage_cost=("shortage_cost", "sum"), holding_cost=("holding_cost", "sum"))
        .sort_values(["lost_sales", "holding_cost"], ascending=[False, False])
        .head(10)
    )
    if not top_risk.empty and top_risk["lost_sales"].sum() > 0:
        top_risk["sku_label"] = "CH " + top_risk["store_id"].astype(str) + " · SP " + top_risk["product_id"].astype(str)
        top_risk = top_risk.sort_values("lost_sales", ascending=True)
        fig_risk = go.Figure()
        fig_risk.add_bar(
            y=top_risk["sku_label"],
            x=top_risk["lost_sales"],
            orientation="h",
            marker_color=RISK_RED,
            text=top_risk["lost_sales"].astype(int),
            textposition="auto",
            name="Lost sales (đv)",
        )
        render_chart(
            fig_risk,
            "Top 10 SKU phát sinh Lost sales lớn nhất",
            "overview_top_risk",
            subtitle="Các cặp Store–Product cần ưu tiên rà soát trong score window đang chọn.",
            x_title="Tổng Lost sales (đv)",
            y_title="Cặp Store–Product",
            height=430,
            hovermode="closest",
            show_legend=False,
        )
    else:
        status_counts = pd.DataFrame(
            {
                "Trạng thái": ["Tuần không thiếu hàng", "Tuần có Lost sales", "Tuần tồn cuối = 0"],
                "Số SKU–tuần": [
                    int(frame["lost_sales"].eq(0).sum()),
                    int(frame["lost_sales"].gt(0).sum()),
                    int(frame["end_inventory"].eq(0).sum()),
                ],
            }
        )
        fig_stat = go.Figure()
        fig_stat.add_bar(
            x=status_counts["Trạng thái"],
            y=status_counts["Số SKU–tuần"],
            marker_color=[IMPROVEMENT_GREEN, RISK_RED, RISK_AMBER],
        )
        render_chart(
            fig_stat,
            "Phân bố trạng thái phục vụ theo SKU–tuần",
            "overview_status_dist",
            subtitle="Số lượng quan sát SKU–tuần đạt đủ nhu cầu so với thiếu hàng/tồn bằng 0.",
            y_title="Số SKU–tuần",
            height=430,
            hovermode="closest",
            show_legend=False,
        )

section_header(
    "Bảng đối chiếu toàn bộ thực nghiệm trên cùng bộ lọc",
    "Tất cả chỉ số được tính trực tiếp từ SimulationResults trong phạm vi ngày và SKU đang lọc.",
    icon=":material/table_view:",
)
comp_display = comparison[
    [
        "experiment_id",
        "model_name",
        "policy_name",
        "total_cost",
        "holding_cost",
        "shortage_cost",
        "fill_rate",
        "lost_sales",
        "cost_reduction",
        "average_inventory",
    ]
].sort_values("total_cost")
data_table(
    comp_display,
    "So sánh chi phí và dịch vụ theo cùng bộ lọc",
    LABELS,
    key="overview_comp_table",
    searchable=True,
    export_filename="VN2_overview_comparison.csv",
    highlight_reduction=True,
)

methodology_info(
    "Phương pháp tính KPI và phạm vi diễn giải",
    [
        "Total Cost = Holding Cost (0,2 EUR/đv tồn cuối tuần) + Shortage Cost (1,0 EUR/đv lost sales) trong score window (Week 3–8).",
        "Setup Week 1–2 (913,8 EUR chung cho mọi policy) được báo riêng, không cộng vào điểm Official Score.",
        "Fill rate được tính theo trọng số nhu cầu (Σ Served / Σ Demand), không lấy trung bình cộng giữa các SKU.",
        "Tất cả số liệu là kết quả mô phỏng trên tập dữ liệu nghiên cứu VN2, không phải dữ liệu vận hành thời gian thực.",
    ],
)
