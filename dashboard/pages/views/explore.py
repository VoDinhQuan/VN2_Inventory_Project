"""TRANG 02 — DATA EXPLORER: Retail demand dataset discovery without Cartesian fabrication."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from dashboard.components.charts import render_chart
from dashboard.components.common import LABELS, context, metric
from dashboard.components.layout import methodology_info, section_header
from dashboard.components.states import empty_state
from dashboard.components.tables import data_table
from dashboard.services import data
from dashboard.styles.tokens import ACTUAL_NAVY, FORECAST_BLUE, IMPROVEMENT_GREEN, RISK_AMBER

stamp, scope = context()

ctrl1, ctrl2 = st.columns([0.55, 0.45], vertical_alignment="center")
with ctrl1:
    include = st.checkbox(
        "Hiển thị thêm Official Test đã công bố (Week 1–8) — chỉ để hậu kiểm",
        key="explore_test",
    )
with ctrl2:
    st.caption("Doanh số quan sát từ CSV, khác lượng simulator phục vụ và khác nhu cầu tiềm ẩn. Zero tách riêng với missing.")

frame = data.observations_scoped(stamp, scope, include_test=include)
if frame.empty:
    empty_state("Không có quan sát trong phạm vi đang chọn", "Mở rộng phạm vi tuần hoặc đặt lại bộ lọc.")
    st.stop()

pairs_scoped = data.scoped_pairs(stamp, scope)
missing_cnt = int(frame["units"].isna().sum())
coverage_pct = (1.0 - missing_cnt / len(frame)) * 100.0 if len(frame) else 0.0

k1, k2, k3 = st.columns(3)
with k1:
    metric("Cửa hàng", pairs_scoped["store_id"].nunique(), decimals=0, icon=":material/store:")
with k2:
    metric("Sản phẩm", pairs_scoped["product_id"].nunique(), decimals=0, icon=":material/category:")
with k3:
    metric("Cặp Store–Product", len(pairs_scoped), decimals=0, help="Chỉ các cặp thực tế trong danh mục VN2 (tối đa 599).", icon=":material/hub:")

k4, k5, k6 = st.columns(3)
with k4:
    metric("Số tuần dữ liệu", frame["week_start"].nunique(), "tuần", decimals=0, icon=":material/calendar_month:")
with k5:
    metric("Tổng quan sát", len(frame), "dòng", decimals=0, icon=":material/dataset:")
with k6:
    metric("Độ phủ dữ liệu", coverage_pct, "%", decimals=2, delta=f"{missing_cnt} missing", delta_color="off", delta_arrow="off", icon=":material/verified:")

# Weekly sales trend & Sales distribution
weekly = frame.groupby(["week_start", "split"], as_index=False)["units"].sum(min_count=1).sort_values("week_start")
c_trend, c_dist = st.columns([0.62, 0.38])
with c_trend:
    fig_w = go.Figure()
    for split_name, grp in weekly.groupby("split"):
        color = ACTUAL_NAVY if split_name == "historical" else FORECAST_BLUE
        label = "Lịch sử (Week 0)" if split_name == "historical" else "Official Test (hậu kiểm)"
        fig_w.add_scatter(x=grp["week_start"], y=grp["units"], name=label, mode="lines", line={"color": color, "width": 2.3})
    render_chart(
        fig_w,
        "Xu hướng tổng doanh số quan sát theo tuần",
        "explore_week",
        subtitle="Tổng đơn vị bán quan sát trên toàn bộ cặp Store–Product thuộc bộ lọc.",
        x_title="Tuần",
        y_title="Tổng doanh số (đv)",
        height=360,
    )

with c_dist:
    nonzero = frame.loc[frame["units"].gt(0), "units"].astype(float)
    zero_pct = float(frame["units"].eq(0).mean() * 100.0)
    if not nonzero.empty:
        p99 = float(np.percentile(nonzero, 99))
        clipped = nonzero.loc[nonzero.le(p99)]
        fig_d = go.Figure()
        fig_d.add_histogram(x=clipped, nbinsx=30, marker_color=FORECAST_BLUE, name="Sales > 0 (≤ P99)")
        render_chart(
            fig_d,
            "Phân bố doanh số dương (≤ P99)",
            "explore_dist",
            subtitle=f"Tỷ lệ tuần bằng 0: {zero_pct:.1f}% · P99 = {p99:.0f} đv · Max = {nonzero.max():.0f} đv.",
            x_title="Doanh số tuần (đv)",
            y_title="Số quan sát",
            height=360,
            hovermode="closest",
            show_legend=False,
        )
    else:
        empty_state("Không có doanh số dương", f"Tất cả quan sát trong phạm vi đang lọc đều bằng 0 ({zero_pct:.1f}%).")

# Hierarchy breakdown + Pareto Chart
enriched = frame.merge(pairs_scoped, on=["store_id", "product_id"], how="inner", validate="many_to_one")
level = st.selectbox(
    "Cấp tổng hợp phân cấp",
    ["Cửa hàng", "Sản phẩm", "Nhóm sản phẩm", "Division", "Department", "Định dạng cửa hàng"],
    key="explore_level",
)
col_map = {
    "Cửa hàng": "store_id",
    "Sản phẩm": "product_id",
    "Nhóm sản phẩm": "product_group",
    "Division": "division",
    "Department": "department",
    "Định dạng cửa hàng": "store_format",
}
column = col_map[level]

col_h, col_p = st.columns(2)
with col_h:
    top_h = (
        enriched.groupby(column, as_index=False)["units"]
        .sum()
        .nlargest(15, "units")
        .sort_values("units", ascending=True)
    )
    top_h[column] = top_h[column].astype(str)
    fig_top = go.Figure()
    fig_top.add_bar(
        y=top_h[column],
        x=top_h["units"],
        orientation="h",
        marker_color=FORECAST_BLUE,
        text=top_h["units"].astype(int),
        textposition="auto",
    )
    render_chart(
        fig_top,
        f"Top 15 {level.lower()} theo sản lượng",
        "explore_top",
        subtitle="Tổng hợp trực tiếp từ các cặp Store–Product thực tế.",
        x_title="Tổng doanh số (đv)",
        y_title=level,
        height=380,
        hovermode="closest",
        show_legend=False,
    )

with col_p:
    sku_vol = (
        enriched.groupby(["store_id", "product_id"], as_index=False)["units"]
        .sum()
        .sort_values("units", ascending=False)
        .reset_index(drop=True)
    )
    total_u = float(sku_vol["units"].sum())
    if total_u > 0 and len(sku_vol) > 1:
        sku_vol["sku_pct"] = (np.arange(1, len(sku_vol) + 1) / len(sku_vol)) * 100.0
        sku_vol["cum_pct"] = sku_vol["units"].cumsum() / total_u * 100.0
        fig_par = go.Figure()
        fig_par.add_scatter(
            x=sku_vol["sku_pct"],
            y=sku_vol["cum_pct"],
            mode="lines",
            fill="tozeroy",
            fillcolor="rgba(37, 99, 235, 0.10)",
            line={"color": FORECAST_BLUE, "width": 2.5},
            name="Tích lũy sản lượng (%)",
        )
        fig_par.add_hline(y=80, line_dash="dash", line_color=RISK_AMBER, annotation_text="Ngưỡng 80% (Nhóm A)")
        render_chart(
            fig_par,
            "Đường cong Pareto tập trung sản lượng theo cặp Store–Product",
            "explore_pareto",
            subtitle="Tỷ lệ đóng góp tích lũy từ các cặp bán chạy nhất đến toàn bộ danh mục lọc.",
            x_title="% Số cặp Store–Product (xếp giảm dần)",
            y_title="% Sản lượng tích lũy",
            height=380,
            show_legend=False,
        )

# Store x Product Group Heatmap for observed pairs (no artificial Cartesian fill)
if enriched["store_id"].nunique() > 1 and enriched["product_group"].nunique() > 1:
    top_stores = enriched.groupby("store_id")["units"].sum().nlargest(15).index
    top_groups = enriched.groupby("product_group")["units"].sum().nlargest(15).index
    heat_sub = enriched.loc[enriched["store_id"].isin(top_stores) & enriched["product_group"].isin(top_groups)]
    piv = heat_sub.pivot_table(index="store_id", columns="product_group", values="units", aggfunc="sum")
    if not piv.empty:
        fig_hm = go.Figure(
            data=go.Heatmap(
                z=piv.to_numpy(dtype=float),
                x=["Nhóm " + str(int(c)) for c in piv.columns],
                y=["CH " + str(int(r)) for r in piv.index],
                colorscale="Blues",
                hoverongaps=False,
                hovertemplate="Cửa hàng: %{y}<br>Nhóm SP: %{x}<br>Doanh số: %{z:,.0f} đv<extra></extra>",
            )
        )
        render_chart(
            fig_hm,
            "Ma trận doanh số Top 15 Cửa hàng × Top 15 Nhóm sản phẩm",
            "explore_heatmap",
            subtitle="Ô trống nghĩa là không có cặp Store–Product tồn tại trong Master (không tự sinh tích Descartes).",
            x_title="Nhóm sản phẩm",
            y_title="Cửa hàng",
            height=400,
            hovermode="closest",
            show_legend=False,
        )

section_header(
    "Bảng dữ liệu quan sát chi tiết",
    "Tìm kiếm, sắp xếp và xuất toàn bộ tập dữ liệu đã lọc (bảng hiển thị xem trước tối đa 500 dòng).",
    icon=":material/table_view:",
)
data_table(frame, "Quan sát đã lọc", LABELS, limit=500, key="explore_table", searchable=True)
st.download_button(
    "Tải toàn bộ dữ liệu đang lọc",
    frame.to_csv(index=False).encode("utf-8-sig"),
    "VN2_observations_filtered.csv",
    "text/csv",
    key="explore_download",
    icon=":material/download:",
)

methodology_info(
    "Giải thích cấu trúc dữ liệu VN2",
    [
        "Bộ dữ liệu gồm 599 cặp Store–Product thực tế (từ 67 cửa hàng và 297 sản phẩm), không phải tích Descartes 67 × 297.",
        "Master không có tên danh mục giải mã hoặc giá bán; tất cả phân tích giá trị được giữ ở mức sản lượng (đơn vị).",
    ],
)
