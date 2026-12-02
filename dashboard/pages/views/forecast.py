"""TRANG 05 — DEMAND FORECASTING CENTER."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from dashboard.components.charts import render_chart
from dashboard.components.common import LABELS, context, metric, origin_picker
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
    QUANTILE_FILL,
    QUANTILE_LINE,
    RISK_RED,
)

stamp, scope = context()
meta = data.run(stamp, scope["run_id"])
model_meta = data.model_info(stamp, scope["run_id"])

# Header metadata strip
st.caption(
    f"Mô hình: **{meta['model_name']}** ({model_meta['version_scope']}) · "
    f"Training cutoff: **{model_meta['training_cutoff'] or 'Rolling weekly'}** · "
    f"Horizon: **H1–H3** · Phạm vi: **{meta['scope']}** ({meta['flags_mode']}). "
    "Actual sau origin chỉ dùng để đánh giá hậu nghiệm."
)

# Compact 1-row controls
c1, c2, c3 = st.columns([0.32, 0.44, 0.24], vertical_alignment="bottom")
with c1:
    origin = origin_picker(stamp, scope, "forecast_origin")
pairs = data.scoped_pairs(stamp, scope)
options = list(pairs[["store_id", "product_id"]].itertuples(index=False, name=None))
if not options:
    empty_state("Không có cặp thực tế", "Không có cặp Store–Product phù hợp với bộ lọc.")
    st.stop()
with c2:
    pair = st.selectbox(
        "Chuỗi Store–Product chi tiết",
        options,
        format_func=lambda x: f"Cửa hàng {x[0]} · Sản phẩm {x[1]}",
        key="forecast_pair",
    )
with c3:
    lookback = st.selectbox("Tuần lịch sử hiển thị", [13, 26, 52, 157], index=2, key="forecast_lookback")

# Portfolio-level scoped forecast accuracy
all_run_forecasts = data.select(data.forecasts(stamp, scope["run_id"]), scope, "target_week")
horizon_scoped = data.forecast_metrics(all_run_forecasts)
point_scoped = all_run_forecasts.loc[
    all_run_forecasts["quantile"].eq(-1) & all_run_forecasts["prediction"].notna() & all_run_forecasts["actual"].notna()
]

# Official overall MASE from ExperimentMetrics when unfiltered, else NaN with honest note
is_unfiltered_sku = scope.get("store") is None and scope.get("product") is None and scope.get("pair_keys") is None
mase_val = np.nan
if is_unfiltered_sku:
    em = data.experiment_metrics_table(stamp, "forecast")
    em_run = em.loc[em["run_id"].eq(scope["run_id"]) & em["metric_name"].eq("MASE") & em["horizon"].eq(0)]
    if not em_run.empty:
        mase_val = float(em_run.iloc[0]["value"])

if not point_scoped.empty:
    err = point_scoped["prediction"] - point_scoped["actual"]
    denom = float(point_scoped["actual"].sum())
    mae = float(err.abs().mean())
    rmse = float(np.sqrt((err**2).mean()))
    wape = float(err.abs().sum() / denom) * 100.0 if denom > 0 else np.nan
    bias = float(err.mean())
else:
    mae = rmse = wape = bias = np.nan

m1, m2, m3, m4, m5 = st.columns(5)
with m1:
    metric("MAE (phạm vi lọc)", mae, "đv", help="mean(|prediction − actual|).", decimals=3, icon=":material/straighten:")
with m2:
    metric("RMSE (phạm vi lọc)", rmse, "đv", help="sqrt(mean((prediction − actual)²)).", decimals=3, icon=":material/square_foot:")
with m3:
    metric("WAPE", wape, "%", help="Σ|error| / Σ actual × 100.", decimals=2, icon=":material/percent:")
with m4:
    metric("MASE (Official H0)", mase_val, "", help="Chỉ khả dụng từ ExperimentMetrics trên toàn danh mục 599 SKU.", decimals=3, icon=":material/balance:")
with m5:
    metric("Bias", bias, "đv", help="mean(prediction − actual). Dương = dự báo cao hơn thực tế.", decimals=3, icon=":material/compare_arrows:")

# Selected SKU Actual vs Forecast + Quantile Interval
local_scope = {**scope, "store": pair[0], "product": pair[1], "pair_keys": None}
sku_forecasts = data.select(data.forecasts_for_sku(stamp, scope["run_id"], pair[0], pair[1]), local_scope, "target_week")
selected_origin_fc = sku_forecasts.loc[sku_forecasts.forecast_origin.eq(pd.Timestamp(origin))]
if selected_origin_fc.empty:
    st.info("Bộ lọc ngày không chứa target tuần dự báo cho origin này. Mở rộng phạm vi tuần.")
    st.stop()

point_sku = selected_origin_fc.loc[selected_origin_fc["quantile"].eq(-1)].sort_values("horizon")
past = data.observations_scoped(
    stamp, {**local_scope, "start": "2021-04-12", "end": origin}, include_test=True
).tail(lookback)

fig_main = go.Figure()
q_rows = selected_origin_fc.loc[selected_origin_fc["quantile"].gt(0)]
if not q_rows.empty:
    q10 = q_rows.loc[q_rows["quantile"].eq(0.1)].sort_values("target_week")
    q90 = q_rows.loc[q_rows["quantile"].eq(0.9)].sort_values("target_week")
    q50 = q_rows.loc[q_rows["quantile"].eq(0.5)].sort_values("target_week")
    if not q10.empty and not q90.empty:
        fig_main.add_scatter(
            x=list(q10["target_week"]) + list(q90["target_week"][::-1]),
            y=list(q10["prediction"]) + list(q90["prediction"][::-1]),
            fill="toself",
            fillcolor=QUANTILE_FILL,
            line={"color": "rgba(255,255,255,0)"},
            name="Khoảng phân vị q0.1–q0.9 (chưa hiệu chỉnh)",
            hoverinfo="skip",
        )
    if not q50.empty:
        fig_main.add_scatter(
            x=q50["target_week"],
            y=q50["prediction"],
            name="Trung vị phân vị q0.5",
            mode="lines",
            line={"color": QUANTILE_LINE, "dash": "dot", "width": 1.8},
        )

fig_main.add_scatter(
    x=past["week_start"],
    y=past["units"],
    name="Doanh số đã biết (≤ origin)",
    mode="lines+markers",
    line={"color": ACTUAL_NAVY, "width": 2.3},
)
fig_main.add_scatter(
    x=point_sku["target_week"],
    y=point_sku["prediction"],
    name="Dự báo điểm H1–H3",
    mode="lines+markers",
    line={"color": FORECAST_BLUE, "width": 2.8},
    marker={"size": 8},
)
fig_main.add_scatter(
    x=point_sku["target_week"],
    y=point_sku["actual"],
    name="Actual hậu kiểm",
    mode="lines+markers",
    line={"color": IMPROVEMENT_GREEN, "width": 2.2, "dash": "dash"},
    marker={"size": 7},
)
render_chart(
    fig_main,
    f"Lịch sử, Dự báo H1–H3 và Actual hậu kiểm — CH {pair[0]} · SP {pair[1]} (Origin {origin})",
    "forecast_actual",
    subtitle="Khoảng phân vị (nếu có) là quantile artifact thô, không gọi là confidence interval đã hiệu chỉnh.",
    x_title="Tuần",
    y_title="Đơn vị / tuần",
    height=390,
)
if q_rows.empty:
    st.caption("Lưu ý: Run này không lưu quantile artifacts riêng. Chọn EXP08 để xem nhánh phân vị q0.1/q0.5/q0.9 đã lưu.")

# Insights
fc_insights = insights.forecast_insights(horizon_scoped, meta["model_name"], f"{len(pairs)} SKUs")
if fc_insights:
    insights_grid(fc_insights, columns=2)

# Error by Horizon & Residual Distribution
col_h, col_res = st.columns(2)
with col_h:
    if not horizon_scoped.empty:
        fig_h = go.Figure()
        fig_h.add_bar(
            x=["H" + str(int(h)) for h in horizon_scoped["horizon"]],
            y=horizon_scoped["MAE"],
            name="MAE (đv)",
            marker_color=FORECAST_BLUE,
        )
        fig_h.add_bar(
            x=["H" + str(int(h)) for h in horizon_scoped["horizon"]],
            y=horizon_scoped["RMSE"],
            name="RMSE (đv)",
            marker_color=ACTUAL_NAVY,
        )
        fig_h.update_layout(barmode="group")
        render_chart(
            fig_h,
            "Sai số dự báo theo tầm H1, H2, H3",
            "forecast_by_horizon",
            subtitle="So sánh MAE và RMSE qua các tầm dự báo H1–H3 trong phạm vi bộ lọc.",
            y_title="Sai số (đv)",
            height=350,
            hovermode="closest",
        )

with col_res:
    if not point_scoped.empty:
        residuals = (point_scoped["prediction"] - point_scoped["actual"]).to_numpy(dtype=float)
        # Clip histogram display bounds to P1-P99 while noting true min/max
        lo, hi = np.percentile(residuals, [1, 99])
        clipped = residuals[(residuals >= lo) & (residuals <= hi)]
        fig_r = go.Figure()
        fig_r.add_histogram(x=clipped, nbinsx=35, marker_color=FORECAST_BLUE, name="Residual (P1–P99)")
        fig_r.add_vline(x=0, line_dash="dash", line_color=RISK_RED)
        render_chart(
            fig_r,
            "Phân bố phần dư (Prediction − Actual)",
            "forecast_residuals",
            subtitle=f"Hiển thị vùng P1–P99 [{lo:.1f}, {hi:.1f}]; toàn mẫu min {residuals.min():.1f}, max {residuals.max():.1f} đv.",
            x_title="Phần dư (đv)",
            y_title="Số quan sát",
            height=350,
            hovermode="closest",
            show_legend=False,
        )

# Model Performance by Demand Pattern (Phase 5/6 OOF)
pat_ml = data.csv("results/forecasting/metrics_pattern.csv")
pat_base = data.csv("results/baselines/metrics_pattern.csv")
pat_all = pd.concat([pat_ml, pat_base], ignore_index=True) if not pat_ml.empty or not pat_base.empty else pd.DataFrame()
if not pat_all.empty:
    pat_model = pat_all.loc[pat_all["model"].eq(meta["model_name"])]
    if not pat_model.empty:
        fig_pat = go.Figure()
        for h, g in pat_model.groupby("horizon"):
            fig_pat.add_bar(
                x=g["demand_pattern"],
                y=g["MAE"],
                name=f"H{int(h)}",
            )
        fig_pat.update_layout(barmode="group")
        render_chart(
            fig_pat,
            f"Hiệu năng Validation OOF (Phase 5/6) theo Demand Pattern — {meta['model_name']}",
            "forecast_by_pattern",
            subtitle="Đánh giá trên 38 rolling OOF origins lịch sử (không phải Official Test).",
            x_title="Nhóm nhu cầu (SBC)",
            y_title="MAE (đv)",
            height=340,
            hovermode="closest",
        )

# Detail tables & Model Insights
tab_fc, tab_h, tab_lim = st.tabs(
    ["Bảng dự báo SKU đã lưu", "Metric theo Horizon", "Điểm mạnh, điểm yếu & Giới hạn"],
    on_change="rerun",
)
if tab_fc.open:
    with tab_fc:
        data_table(
            point_sku[["forecast_origin", "target_week", "horizon", "prediction", "actual"]],
            f"Dự báo H1–H3 cho CH {pair[0]} · SP {pair[1]} (Origin {origin})",
            LABELS,
            key="forecast_sku_table",
            export_filename=f"VN2_forecast_CH{pair[0]}_SP{pair[1]}_{origin}.csv",
        )
        data_table(
            all_run_forecasts.loc[all_run_forecasts["quantile"].eq(-1)][
                ["forecast_origin", "store_id", "product_id", "target_week", "horizon", "prediction", "actual"]
            ],
            "Toàn bộ dự báo điểm trong phạm vi bộ lọc",
            LABELS,
            key="forecast_scope_table",
            searchable=True,
            limit=500,
            export_filename=f"VN2_forecasts_{meta['experiment_id']}.csv",
        )
if tab_h.open:
    with tab_h:
        data_table(
            horizon_scoped,
            "Metric độ chính xác theo Horizon trên phạm vi lọc",
            LABELS,
            key="forecast_horizon_table",
        )
if tab_lim.open:
    with tab_lim:
        col_s, col_w = st.columns(2)
        with col_s:
            with st.container(border=True):
                st.markdown("**Điểm mạnh & Đặc trưng mô hình**")
                st.markdown(
                    "- Hỗ trợ dự báo trực tiếp (Direct) cho cả 3 tầm H1–H3 tại mỗi origin.\n"
                    "- Tách biệt thông tin quá khứ (as-of) và kiểm tra chống rò rỉ dữ liệu tương lai.\n"
                    "- Bảo toàn toàn bộ 599 cặp Store–Product, không loại bỏ SKU gián đoạn hoặc có đỉnh bất thường."
                )
        with col_w:
            with st.container(border=True):
                st.markdown("**Điểm yếu & Giới hạn dự báo**")
                st.markdown(
                    "- Các đỉnh nhu cầu lớn (như CH 61 · SP 124) gây đuôi phần dư âm lớn do hiệu ứng làm trơn.\n"
                    "- Hạng mục ML chỉ dùng ngân sách thử nghiệm nhỏ (tối đa 80 cây, 2 Optuna trials/family).\n"
                    "- Khoảng phân vị (nếu có) chỉ phản ánh phân vị thực nghiệm/pinball, chưa hiệu chỉnh bảo đảm phủ xác suất."
                )

methodology_info(
    "Diễn giải Metric dự báo & Độ chồng lấn Horizon",
    [
        "MAE = mean|y − ŷ|; RMSE = sqrt(mean(y − ŷ)²); WAPE = Σ|y − ŷ| / Σ y; Bias = mean(ŷ − y).",
        "Không cộng actual_sum giữa H1, H2, H3 như các nhu cầu độc lập vì các tuần đích bị chồng lấn giữa các origin liên tiếp.",
    ],
)
