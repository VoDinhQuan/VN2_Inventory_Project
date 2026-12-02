"""TRANG 04 — DEMAND INTELLIGENCE: SBC Segmentation, ABC–XYZ, Seasonality & SKU Profile."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from dashboard.components.alerts import alert_panel
from dashboard.components.charts import render_chart
from dashboard.components.common import LABELS, context, metric
from dashboard.components.insights import insights_grid
from dashboard.components.layout import methodology_info, section_header
from dashboard.components.metrics import format_number
from dashboard.components.tables import data_table
from dashboard.services import data, insights
from dashboard.styles.tokens import (
    ACTUAL_NAVY,
    FORECAST_BLUE,
    IMPROVEMENT_GREEN,
    PALETTE,
    RISK_AMBER,
    RISK_RED,
)

stamp, scope = context()

alert_panel(
    "Phân biệt Doanh số quan sát với Nhu cầu tiềm ẩn (Latent Demand)",
    "Chỉ sử dụng dữ liệu lịch sử (≤ 2024-04-08). Các nhãn SBC/ABC/XYZ dưới đây chỉ phục vụ phân tích mô tả theo khoảng ngày đang lọc — tuyệt đối không đưa làm feature tĩnh cho các training folds.",
    tone="info",
    rule="DemandSegmenter fit mô tả trên danh mục đầy đủ của khoảng ngày rồi mới lọc SKU",
)

with st.spinner("Đang tính phân nhóm nhu cầu lịch sử…"):
    segments_all = data.segments(stamp, scope["start"], scope["end"])
    segments = data.select(segments_all, scope, None)

if segments.empty:
    st.info("Không đủ lịch sử trong bộ lọc để phân tích.")
    st.stop()

history = data.observations_scoped(stamp, scope, include_test=False)
avg_demand = float(history["units"].mean()) if not history.empty else np.nan
zero_ratio = float(history["units"].eq(0).mean() * 100.0) if not history.empty else np.nan
stockout_ratio = float(history["in_stock"].eq(0).mean() * 100.0) if not history.empty else np.nan
inter_lumpy_pct = float(segments["demand_segment"].isin(["Intermittent", "Lumpy"]).mean() * 100.0)

k1, k2, k3 = st.columns(3)
with k1:
    metric("Tổng sản lượng lịch sử", history["units"].sum(), "đv", decimals=0, icon=":material/shopping_bag:")
with k2:
    metric("Nhu cầu TB / SKU–tuần", avg_demand, "đv", decimals=2, icon=":material/avg_pace:")
with k3:
    metric("Tỷ lệ tuần bằng 0", zero_ratio, "%", decimals=2, icon=":material/exposure_zero:")

k4, k5, _k6 = st.columns(3)
with k4:
    metric("Tỷ lệ cờ hết hàng", stockout_ratio, "%", decimals=2, help="Tỷ lệ quan sát có In Stock=False.", icon=":material/inventory:")
with k5:
    metric("Tỷ trọng gián đoạn / thưa", inter_lumpy_pct, "%", decimals=1, help="Tỷ lệ cặp Store–Product thuộc nhóm Intermittent hoặc Lumpy (ADI > 1,32).", icon=":material/scatter_plot:")

dem_insights = insights.demand_insights(segments, f"{len(segments)} SKUs · {scope['start']} → {scope['end']}")
if dem_insights:
    insights_grid(dem_insights, columns=2)

# SBC Scatter Plot (ADI vs CV²) + ABC Pareto
left_s, right_s = st.columns(2)
with left_s:
    finite = segments.loc[np.isfinite(segments["adi"]) & np.isfinite(segments["cv2_positive"])]
    fig_sbc = go.Figure()
    seg_colors = {
        "Smooth": IMPROVEMENT_GREEN,
        "Erratic": FORECAST_BLUE,
        "Intermittent": RISK_AMBER,
        "Lumpy": RISK_RED,
    }
    for seg_name, grp in finite.groupby("demand_segment"):
        fig_sbc.add_scatter(
            x=grp["adi"],
            y=grp["cv2_positive"],
            mode="markers",
            name=f"{seg_name} ({len(grp)})",
            marker={"size": 7, "color": seg_colors.get(seg_name, ACTUAL_NAVY), "opacity": 0.8},
            customdata=np.stack([grp["store_id"], grp["product_id"], grp["total_sales"]], axis=-1),
            hovertemplate="CH %{customdata[0]} · SP %{customdata[1]}<br>ADI: %{x:.2f}<br>CV²: %{y:.2f}<br>Tổng bán: %{customdata[2]:,.0f}<extra></extra>",
        )
    fig_sbc.add_vline(x=1.32, line_dash="dash", line_color=ACTUAL_NAVY, annotation_text="ADI = 1,32")
    fig_sbc.add_hline(y=0.49, line_dash="dash", line_color=ACTUAL_NAVY, annotation_text="CV² = 0,49")
    render_chart(
        fig_sbc,
        "Ma trận phân đoạn nhu cầu SBC (ADI vs CV²)",
        "demand_adi",
        subtitle="Ngưỡng Syntetos-Boylan-Croston: ADI = 1,32 và CV² = 0,49.",
        x_title="ADI (tuần / lần bán dương)",
        y_title="CV² của doanh số dương",
        height=380,
        hovermode="closest",
    )

with right_s:
    # ABC-XYZ Matrix Heatmap + XYZ Distribution
    abc_order = ["A", "B", "C"]
    xyz_order = ["X", "Y", "Z"]
    mat = (
        segments.groupby(["abc_segment", "xyz_segment"])
        .size()
        .unstack(fill_value=0)
        .reindex(index=abc_order, columns=xyz_order, fill_value=0)
    )
    fig_mat = go.Figure(
        data=go.Heatmap(
            z=mat.to_numpy(dtype=int),
            x=["X (CV≤0,5)", "Y (0,5<CV≤1)", "Z (CV>1)"],
            y=["A (Top 80% SL)", "B (15% SL)", "C (5% SL)"],
            text=mat.to_numpy(dtype=int),
            texttemplate="%{text} SKUs",
            colorscale="Blues",
            showscale=False,
        )
    )
    render_chart(
        fig_mat,
        "Ma trận ABC (Sản lượng) × XYZ (Biến động)",
        "demand_abc_xyz",
        subtitle="Phân bố số lượng cặp Store–Product theo tầm quan trọng sản lượng và độ bất ổn.",
        x_title="Phân nhóm biến động XYZ",
        y_title="Phân nhóm sản lượng ABC",
        height=380,
        hovermode="closest",
        show_legend=False,
    )

# Weekly Seasonality & Historical Stockout Trend
if not history.empty:
    history = history.copy()
    history["iso_week"] = history["week_start"].dt.isocalendar().week.astype(int)
    iso = (
        history.groupby("iso_week", as_index=False)
        .agg(mean_units=("units", "mean"), total_units=("units", "sum"))
        .sort_values("iso_week")
    )
    wk_stock = (
        history.groupby("week_start", as_index=False)
        .agg(
            total_sales=("units", "sum"),
            stockout_rate=("in_stock", lambda s: float(s.eq(0).mean() * 100.0)),
        )
        .sort_values("week_start")
    )
    col_sea, col_st = st.columns(2)
    with col_sea:
        fig_sea = go.Figure()
        fig_sea.add_bar(x=iso["iso_week"], y=iso["mean_units"], marker_color=FORECAST_BLUE, name="TB đơn vị/SKU")
        render_chart(
            fig_sea,
            "Mùa vụ theo tuần ISO trong năm (Tuần 1–52)",
            "demand_seasonality",
            subtitle="Trung bình doanh số mỗi SKU–tuần theo tuần ISO; phản ánh biến động mùa vụ lịch sử.",
            x_title="Tuần ISO (1–52)",
            y_title="TB doanh số (đv/SKU-tuần)",
            height=340,
            hovermode="closest",
            show_legend=False,
        )
    with col_st:
        fig_st = go.Figure()
        fig_st.add_scatter(x=wk_stock["week_start"], y=wk_stock["stockout_rate"], mode="lines", name="% In Stock = False", line={"color": RISK_RED, "width": 2.2})
        render_chart(
            fig_st,
            "Diễn biến tỷ lệ hết hàng lịch sử (In Stock = False)",
            "demand_stockout_trend",
            subtitle="Tỷ lệ cặp Store–Product ghi nhận cờ False mỗi tuần.",
            x_title="Tuần lịch sử",
            y_title="Tỷ lệ cờ False (%)",
            height=340,
        )

# SKU Demand Profile Inspector
section_header(
    "Hồ sơ nhu cầu chi tiết theo SKU",
    "Chọn một cặp Store–Product để kiểm tra thống kê lịch sử và đường xu hướng riêng.",
    icon=":material/query_stats:",
)
sku_opts = list(segments.sort_values("total_sales", ascending=False)[["store_id", "product_id"]].itertuples(index=False, name=None))
chosen = st.selectbox(
    "Chọn cặp Store–Product xem hồ sơ nhu cầu",
    sku_opts,
    format_func=lambda x: f"Cửa hàng {x[0]} · Sản phẩm {x[1]}",
    key="demand_sku_picker",
)
sku_seg = segments.loc[segments["store_id"].eq(chosen[0]) & segments["product_id"].eq(chosen[1])].iloc[0]
sku_hist = history.loc[history["store_id"].eq(chosen[0]) & history["product_id"].eq(chosen[1])].sort_values("week_start")
sku_false_pct = float(sku_hist["in_stock"].eq(0).mean() * 100.0) if not sku_hist.empty else 0.0

p1, p2, p3 = st.columns(3)
p1.metric("TB tuần", f"{format_number(sku_seg['mean_sales'], 2)} đv", border=True)
p2.metric("Độ lệch chuẩn (CV)", f"{format_number(sku_seg['std_sales'], 2)} ({format_number(sku_seg['cv_all_sales'], 2)})", border=True)
p3.metric("Tỷ lệ tuần = 0", f"{format_number(sku_seg['zero_ratio'] * 100.0, 1)} %", border=True)
p4, p5, _p6 = st.columns(3)
p4.metric("Tỷ lệ In Stock=False", f"{format_number(sku_false_pct, 1)} %", border=True)
p5.metric("Phân đoạn SBC · ABC–XYZ", f"{sku_seg['demand_segment']} · {sku_seg['abc_segment']}{sku_seg['xyz_segment']}", border=True)

if not sku_hist.empty:
    fig_sk = go.Figure()
    fig_sk.add_scatter(x=sku_hist["week_start"], y=sku_hist["units"], name="Doanh số quan sát", mode="lines+markers", line={"color": ACTUAL_NAVY, "width": 2.0})
    false_pts = sku_hist.loc[sku_hist["in_stock"].eq(0)]
    if not false_pts.empty:
        fig_sk.add_scatter(
            x=false_pts["week_start"],
            y=false_pts["units"],
            mode="markers",
            name="Tuần In Stock = False",
            marker={"color": RISK_RED, "size": 9, "symbol": "x"},
        )
    render_chart(
        fig_sk,
        f"Chuỗi lịch sử CH {chosen[0]} · SP {chosen[1]} ({sku_seg['demand_segment']})",
        "demand_sku_series",
        subtitle="Điểm đánh dấu X đỏ là tuần có cờ In Stock=False (nghi ngờ doanh số bị giới hạn bởi hết hàng).",
        x_title="Tuần",
        y_title="Đơn vị / tuần",
        height=320,
    )

data_table(
    segments[
        [
            "store_id",
            "product_id",
            "total_sales",
            "mean_sales",
            "zero_ratio",
            "adi",
            "cv2_positive",
            "demand_segment",
            "abc_segment",
            "xyz_segment",
        ]
    ].sort_values("total_sales", ascending=False),
    "Bảng thống kê và phân nhóm nhu cầu lịch sử",
    LABELS,
    key="demand_segments_table",
    searchable=True,
    export_filename="VN2_demand_segmentation.csv",
)

methodology_info(
    "Phương pháp phân đoạn nhu cầu",
    [
        "ADI = T / N_positive; CV² = (std_positive / mean_positive)² với ddof=1.",
        "ABC tính theo tỷ trọng sản lượng tích lũy (80% / 95%) vì không có giá bán.",
        "XYZ dựa trên CV toàn chuỗi sales: X ≤ 0,5; 0,5 < Y ≤ 1,0; Z > 1,0.",
    ],
)
