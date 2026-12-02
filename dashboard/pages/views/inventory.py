"""TRANG 06 — INVENTORY CONTROL TOWER."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from dashboard.components.alerts import alert_panel
from dashboard.components.charts import render_chart
from dashboard.components.common import LABELS, context, metric
from dashboard.components.layout import methodology_info, section_header
from dashboard.components.states import empty_state
from dashboard.components.tables import data_table
from dashboard.services import data
from dashboard.styles.tokens import (
    ACTUAL_NAVY,
    FORECAST_BLUE,
    IMPROVEMENT_GREEN,
    RISK_AMBER,
    RISK_RED,
)

stamp, scope = context()
meta = data.run(stamp, scope["run_id"])

alert_panel(
    "Lưu ý phạm vi mô phỏng",
    "Tồn kho hiển thị là trạng thái mô phỏng đã lưu trong database từ Official Test / simulation engine VN2, không phải tồn kho kho vận doanh nghiệp theo thời gian thực.",
    tone="info",
    rule="InventoryStates & SimulationResults · Read-only",
)

frame = data.run_results(stamp, scope["run_id"], scope)
if frame.empty:
    empty_state("Không có snapshot mô phỏng", "Mở rộng khoảng ngày trong Bộ lọc dùng chung để xem Week 1–8.")
    st.stop()

dates = sorted(frame.week_start.dt.strftime("%Y-%m-%d").unique().tolist())
ctrl1, ctrl2 = st.columns([0.4, 0.6], vertical_alignment="bottom")
with ctrl1:
    week = st.selectbox("Snapshot cuối tuần mô phỏng", dates, index=len(dates) - 1, key="inventory_week")
with ctrl2:
    st.caption(
        f"Thực nghiệm: **{meta['experiment_id']}** ({meta['model_name']} · {meta['policy_name']}) · "
        f"Score window: {meta['score_start']} → {meta['score_end']}."
    )

snapshot = frame.loc[frame.week_start.eq(pd.Timestamp(week))].copy()
pipeline_raw = data.query(
    "SELECT store_id, product_id, arrival_week, quantity FROM InventoryPipeline WHERE run_id=? AND as_of_week=? ORDER BY arrival_week",
    (scope["run_id"], week),
    stamp,
)
pipeline = data.select(pipeline_raw, scope, None)

in_transit_by_sku = (
    pipeline.groupby(["store_id", "product_id"], as_index=False)["quantity"]
    .sum()
    .rename(columns={"quantity": "in_transit"})
    if not pipeline.empty
    else pd.DataFrame(columns=["store_id", "product_id", "in_transit"])
)
snapshot = snapshot.merge(in_transit_by_sku, on=["store_id", "product_id"], how="left")
snapshot["in_transit"] = snapshot["in_transit"].fillna(0).astype("int64")
snapshot["inventory_position"] = snapshot["end_inventory"] + snapshot["in_transit"]

next_week = (pd.Timestamp(week) + pd.Timedelta(weeks=1)).strftime("%Y-%m-%d")
expected_next = int(pipeline.loc[pipeline["arrival_week"].eq(next_week), "quantity"].sum()) if not pipeline.empty else 0

total_demand = float(snapshot["demand"].sum())
fill_snap = float(snapshot["served"].sum()) / total_demand * 100.0 if total_demand > 0 else np.nan
total_on_hand = int(snapshot["end_inventory"].sum())
total_in_transit = int(snapshot["in_transit"].sum())
total_ip = total_on_hand + total_in_transit
total_lost_snap = int(snapshot["lost_sales"].sum())

c1, c2, c3 = st.columns(3)
with c1:
    metric("On-hand Inventory (cuối tuần)", total_on_hand, "đv", help="Tổng tồn kho thực tế cuối tuần tại snapshot.", decimals=0, icon=":material/inventory_2:")
with c2:
    metric("In-transit Inventory", total_in_transit, "đv", help="Tổng hàng đang trên đường vận chuyển sau snapshot.", decimals=0, icon=":material/local_shipping:")
with c3:
    metric("Inventory Position", total_ip, "đv", help="On-hand + In-transit (không có backorder).", decimals=0, icon=":material/account_balance_wallet:")

c4, c5, c6 = st.columns(3)
with c4:
    metric("Dự kiến nhận tuần kế tiếp", expected_next, "đv", help=f"Hàng trong pipeline dự kiến đến đầu tuần {next_week}.", decimals=0, icon=":material/move_to_inbox:")
with c5:
    metric("Lost sales (tuần snapshot)", total_lost_snap, "đv", help="Nhu cầu không được phục vụ trong tuần snapshot.", decimals=0, icon=":material/remove_shopping_cart:")
with c6:
    metric("Fill rate (tuần snapshot)", fill_snap, "%", help="Tổng đã phục vụ / Tổng demand tuần snapshot.", decimals=2, icon=":material/verified:")

# Weekly Movement & Cost Breakdown
weekly = (
    frame.groupby("week_start", as_index=False)
    .agg(
        end_inventory=("end_inventory", "sum"),
        receipts=("receipts", "sum"),
        orders=("orders", "sum"),
        lost_sales=("lost_sales", "sum"),
        holding_cost=("holding_cost", "sum"),
        shortage_cost=("shortage_cost", "sum"),
    )
    .sort_values("week_start")
)

left_c, right_c = st.columns(2)
with left_c:
    fig_move = go.Figure()
    fig_move.add_scatter(x=weekly["week_start"], y=weekly["end_inventory"], name="Tồn cuối (đv)", mode="lines+markers", line={"color": ACTUAL_NAVY, "width": 2.5})
    fig_move.add_scatter(x=weekly["week_start"], y=weekly["receipts"], name="Nhận hàng (đv)", mode="lines+markers", line={"color": IMPROVEMENT_GREEN, "width": 2.2})
    fig_move.add_scatter(x=weekly["week_start"], y=weekly["orders"], name="Đơn đặt mới (đv)", mode="lines+markers", line={"color": FORECAST_BLUE, "width": 2.2, "dash": "dot"})
    fig_move.add_bar(x=weekly["week_start"], y=weekly["lost_sales"], name="Lost sales (đv)", marker_color=RISK_RED, opacity=0.65)
    render_chart(
        fig_move,
        "Vận động tồn kho, nhận hàng, đơn đặt và mất bán hàng",
        "inventory_path",
        subtitle="Theo dõi cân bằng dòng hàng hàng tuần trong mô phỏng.",
        x_title="Tuần mô phỏng",
        y_title="Đơn vị (đv)",
        height=370,
    )

with right_c:
    fig_cost = go.Figure()
    fig_cost.add_bar(x=weekly["week_start"], y=weekly["holding_cost"], name="Holding Cost (EUR)", marker_color=FORECAST_BLUE)
    fig_cost.add_bar(x=weekly["week_start"], y=weekly["shortage_cost"], name="Shortage Cost (EUR)", marker_color=RISK_RED)
    fig_cost.update_layout(barmode="stack")
    render_chart(
        fig_cost,
        "Cơ cấu chi phí tồn kho theo tuần (Holding vs Shortage)",
        "inventory_cost_breakdown",
        subtitle="Tỷ trọng chi phí lưu kho so với chi phí mất bán hàng.",
        x_title="Tuần mô phỏng",
        y_title="Chi phí (EUR)",
        height=370,
    )

# Incoming Orders Timeline & Risk Distribution
col_pipe, col_hot = st.columns(2)
with col_pipe:
    if not pipeline.empty and int(pipeline["quantity"].sum()) > 0:
        pipe_agg = (
            pipeline.loc[pipeline["quantity"].gt(0)]
            .groupby("arrival_week", as_index=False)["quantity"]
            .sum()
            .sort_values("arrival_week")
        )
        fig_pipe = go.Figure()
        fig_pipe.add_bar(
            x=pipe_agg["arrival_week"],
            y=pipe_agg["quantity"],
            marker_color=FORECAST_BLUE,
            text=pipe_agg["quantity"].astype(int),
            textposition="auto",
        )
        render_chart(
            fig_pipe,
            f"Lịch hàng đang về sau snapshot {week}",
            "inventory_incoming_timeline",
            subtitle="Tổng số lượng hàng dự kiến cập kho theo từng tuần giao hàng.",
            x_title="Tuần nhận hàng",
            y_title="Số lượng (đv)",
            height=340,
            hovermode="closest",
            show_legend=False,
        )
    else:
        empty_state("Pipeline trống", f"Không còn đơn hàng đang vận chuyển sau tuần {week} (tuần cuối dừng đặt sau Week 6).")

with col_hot:
    # Cumulative lost sales hotspots by store across filtered weeks
    hot = (
        frame.groupby("store_id", as_index=False)
        .agg(lost_sales=("lost_sales", "sum"), holding_cost=("holding_cost", "sum"))
        .sort_values("lost_sales", ascending=False)
        .head(12)
    )
    if not hot.empty:
        hot["store_label"] = "CH " + hot["store_id"].astype(str)
        hot = hot.sort_values("lost_sales", ascending=True)
        fig_hot = go.Figure()
        fig_hot.add_bar(
            y=hot["store_label"],
            x=hot["lost_sales"],
            orientation="h",
            marker_color=RISK_AMBER,
            text=hot["lost_sales"].astype(int),
            textposition="auto",
        )
        render_chart(
            fig_hot,
            "Top 12 cửa hàng phát sinh Lost sales (Điểm nóng thiếu hàng)",
            "inventory_hotspots",
            subtitle="Tổng hợp trên toàn khoảng tuần đang lọc.",
            x_title="Lost sales (đv)",
            y_title="Cửa hàng",
            height=340,
            hovermode="closest",
            show_legend=False,
        )

# Heuristic SKU risk status at snapshot (clearly defined rule)
snapshot["risk_level"] = np.where(
    snapshot["lost_sales"].gt(0),
    "Critical",
    np.where(
        snapshot["inventory_position"].eq(0),
        "High Risk",
        np.where(
            snapshot["end_inventory"].gt(np.maximum(2.0 * snapshot["demand"], 10.0)),
            "Excess Stock",
            "Stable",
        ),
    ),
)
priority_rank = {"Critical": 1, "High Risk": 2, "Excess Stock": 3, "Stable": 4}
snapshot["_r"] = snapshot["risk_level"].map(priority_rank)
snapshot = snapshot.sort_values(["_r", "lost_sales", "end_inventory"], ascending=[True, False, False]).drop(columns=["_r"])

section_header(
    "Bảng ưu tiên kiểm tra tồn kho theo SKU tại snapshot",
    "Phân loại Overstock (Excess Stock) dùng tiêu chí minh bạch: end_inventory > max(2 × demand tuần, 10 đv) và không có lost sales.",
    icon=":material/fact_check:",
)
data_table(
    snapshot[
        [
            "store_id",
            "product_id",
            "end_inventory",
            "in_transit",
            "inventory_position",
            "demand",
            "served",
            "lost_sales",
            "holding_cost",
            "shortage_cost",
            "risk_level",
        ]
    ],
    f"Trạng thái tồn kho SKU tại tuần {week}",
    {**LABELS, "in_transit": "Đang về (đv)"},
    key="inventory_snapshot_table",
    searchable=True,
    highlight_risk=True,
    export_filename=f"VN2_inventory_{meta['experiment_id']}_{week}.csv",
)

if not pipeline.empty:
    section_header("Chi tiết pipeline đang vận chuyển", icon=":material/local_shipping:")
    data_table(
        pipeline[["store_id", "product_id", "arrival_week", "quantity"]].rename(columns={"quantity": "orders"}),
        "Pipeline theo ngày nhận hàng",
        LABELS,
        key="inventory_pipeline_table",
        searchable=True,
        export_filename=f"VN2_pipeline_{meta['experiment_id']}_{week}.csv",
    )

methodology_info(
    "Quy ước vận hành tồn kho mô phỏng VN2",
    [
        "Thứ tự bước tuần k: Nhận hàng đến hạn (receipts) → Cộng tồn đầu tuần (start_inventory) → Phục vụ cầu (served = min(start, demand)) → Ghi nhận lost_sales → Tính tồn cuối (end_inventory).",
        "Không có backorder: lượng cầu vượt quá tồn đầu tuần bị mất doanh số ngay trong tuần.",
        "Week 7–8 của Official Test không phát sinh đơn đặt mới theo protocol VN2.",
    ],
)
