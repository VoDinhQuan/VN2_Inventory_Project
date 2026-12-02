"""TRANG 07 — SMART REPLENISHMENT & ORDER RECOMMENDATION WORKBENCH."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from dashboard.components.alerts import alert_panel
from dashboard.components.charts import render_chart
from dashboard.components.common import LABELS, context, metric, origin_picker
from dashboard.components.decisions_ui import (
    decision_flow_panel,
    decision_trace_panel,
    recommendation_card,
)
from dashboard.components.insights import insights_grid
from dashboard.components.layout import export_panel, methodology_info, section_header
from dashboard.components.states import empty_state
from dashboard.components.tables import data_table
from dashboard.services import data, decisions, insights
from dashboard.styles.tokens import (
    ACTUAL_NAVY,
    FORECAST_BLUE,
    IMPROVEMENT_GREEN,
    RISK_AMBER,
    RISK_RED,
    TEXT_SECONDARY,
)
from dashboard.utils.exports import vn2_csv

stamp, scope = context()
meta = data.run(stamp, scope["run_id"])

# Top workbench controls
ctrl1, ctrl2, ctrl3 = st.columns([0.34, 0.33, 0.33], vertical_alignment="bottom")
with ctrl1:
    origin = origin_picker(stamp, scope, "orders_origin", decision=True)
with ctrl2:
    risk_filter = st.multiselect(
        "Lọc mức rủi ro (Heuristic)",
        ["Critical", "High Risk", "Medium Risk", "Stable", "Excess Stock"],
        default=[],
        key="orders_risk_filter",
        placeholder="Tất cả mức rủi ro",
    )
with ctrl3:
    order_filter = (
        st.segmented_control(
            "Lọc đơn đặt",
            ["Tất cả", "Cần đặt (>0)", "Không đặt (=0)"],
            default="Tất cả",
            required=True,
            key="orders_qty_filter",
        )
        or "Tất cả"
    )

with st.spinner("Đang dựng decision trace và đối chiếu parity với submission đã lưu…"):
    full = decisions.trace(stamp, scope["run_id"], origin)

pairs_enriched = data.pair_catalog_enriched(stamp)
full_enriched = decisions.enrich_replenishment_trace(full, pairs_enriched, meta)
selected_scope = data.select(full_enriched, scope, None)

if selected_scope.empty:
    empty_state("Không có cặp trong bộ lọc", "Không có cặp Store–Product phù hợp với bộ lọc hiện tại.")
    st.stop()

# Khu vực A — Replenishment Summary (6 KPIs from exact same filter context & origin)
section_header(
    "A. Tóm tắt đợt bổ sung tồn kho (Replenishment Summary)",
    f"Origin {origin} · Decision Week {selected_scope['decision_week'].iloc[0]} · Chính sách {meta['policy_name']} ({meta['experiment_id']}).",
    icon=":material/summarize:",
)

num_order_skus = int(selected_scope["Orders"].gt(0).sum())
num_risk_skus = int(selected_scope["risk_level"].isin(["Critical", "High Risk"]).sum())
crit_cnt = int((selected_scope["risk_level"] == "Critical").sum())
arrival_str = str(selected_scope["arrival_week"].iloc[0])

k1, k2, k3 = st.columns(3)
with k1:
    metric(
        "Tồn kho tại origin",
        int(selected_scope["on_hand"].sum()),
        "đv",
        help="Tổng tồn kho cuối tuần tại forecast origin trên phạm vi đang lọc.",
        decimals=0,
        icon=":material/inventory_2:",
    )
with k2:
    metric(
        "Hàng đang vận chuyển",
        int(selected_scope["pipeline"].sum()),
        "đv",
        help="Tổng hàng đang trên đường giao từ các quyết định trước đó.",
        decimals=0,
        icon=":material/local_shipping:",
    )
with k3:
    metric(
        "Tổng đề xuất đặt hàng",
        int(selected_scope["Orders"].sum()),
        "đv",
        help="Tổng số lượng đặt hàng nguyên không âm được tính ở từng cặp Store–Product.",
        decimals=0,
        delta=f"{num_order_skus}/{len(selected_scope)} SKU cần đặt",
        delta_color="off",
        delta_arrow="off",
        icon=":material/shopping_cart_checkout:",
    )

k4, k5, k6 = st.columns(3)
with k4:
    metric(
        "Số SKU cần đặt hàng",
        num_order_skus,
        "cặp",
        help="Số cặp Store–Product có Orders > 0 tại Decision Week.",
        decimals=0,
        delta=f"{num_order_skus / len(selected_scope) * 100:.1f}% danh mục lọc",
        delta_color="off",
        delta_arrow="off",
        icon=":material/playlist_add_check:",
    )
with k5:
    metric(
        "SKU có rủi ro (Heuristic)",
        num_risk_skus,
        "cặp",
        help="Phân loại heuristic (Critical + High Risk) theo point forecast. Không phải xác suất stockout.",
        decimals=0,
        delta=f"{crit_cnt} Critical" if crit_cnt > 0 else "0 Critical",
        delta_color="inverse" if crit_cnt > 0 else "off",
        delta_arrow="up" if crit_cnt > 0 else "off",
        icon=":material/warning:",
    )
with k6:
    st.metric(
        "Tuần dự kiến nhận hàng",
        arrival_str,
        delta="Lead time mặc định 2 tuần",
        delta_color="off",
        delta_arrow="off",
        help="Đặt đầu Decision Week (origin + 1w), nhận đầu tuần thứ 3 sau origin (H3 = origin + 3w).",
        icon=":material/event_available:",
        border=True,
        height="stretch",
    )

# Insights strip
rep_insights = insights.replenishment_insights(selected_scope, meta, origin)
if rep_insights:
    insights_grid(rep_insights, columns=3)

# Khu vực B — Inventory Decision Flow
section_header(
    "B. Luồng quyết định đặt hàng (Inventory Decision Flow)",
    "Minh họa đúng công thức policy đang chọn; tính từng cặp Store–Product trước khi tổng hợp.",
    icon=":material/account_tree:",
)
decision_flow_panel(selected_scope, meta, origin)

# Khu vực C & D — Replenishment Timeline & Inventory Risk Matrix
col_tl, col_rm = st.columns(2)
with col_tl:
    origin_ts = pd.Timestamp(origin)
    h1_ts = (origin_ts + pd.Timedelta(weeks=1)).strftime("%Y-%m-%d")
    h2_ts = (origin_ts + pd.Timedelta(weeks=2)).strftime("%Y-%m-%d")
    h3_ts = (origin_ts + pd.Timedelta(weeks=3)).strftime("%Y-%m-%d")
    pipe_all = decisions.pipeline_breakdown_at(stamp, scope["run_id"], origin)
    pipe_scoped = data.select(pipe_all, scope, None)
    pipe_by_week = pipe_scoped.groupby("arrival_week")["quantity"].sum().to_dict() if not pipe_scoped.empty else {}
    timeline_df = pd.DataFrame(
        {
            "Tuần": [f"H1 ({h1_ts})<br>Decision", f"H2 ({h2_ts})<br>Lead Time", f"H3 ({h3_ts})<br>Arrival"],
            "Dự báo nhu cầu": [
                float(selected_scope["forecast_h1"].sum()),
                float(selected_scope["forecast_h2"].sum()),
                float(selected_scope["forecast_h3"].sum()),
            ],
            "Hàng đang về sẵn": [
                float(pipe_by_week.get(h1_ts, 0)),
                float(pipe_by_week.get(h2_ts, 0)),
                float(pipe_by_week.get(h3_ts, 0)),
            ],
            "Đơn mới đề xuất": [0.0, 0.0, float(selected_scope["Orders"].sum())],
        }
    )
    fig_tl = go.Figure()
    fig_tl.add_bar(x=timeline_df["Tuần"], y=timeline_df["Hàng đang về sẵn"], name="Pipeline sẵn có", marker_color=ACTUAL_NAVY)
    fig_tl.add_bar(x=timeline_df["Tuần"], y=timeline_df["Đơn mới đề xuất"], name="Đơn mới (nhận tại H3)", marker_color=IMPROVEMENT_GREEN)
    fig_tl.add_scatter(
        x=timeline_df["Tuần"],
        y=timeline_df["Dự báo nhu cầu"],
        name="Nhu cầu dự báo",
        mode="lines+markers",
        line={"color": FORECAST_BLUE, "width": 2.6},
        marker={"size": 8},
    )
    fig_tl.update_layout(barmode="stack")
    render_chart(
        fig_tl,
        "C. Chuỗi thời gian bổ sung hàng (Lead time 2 tuần)",
        "orders_timeline",
        subtitle="Đơn đặt đầu Decision Week (H1) chỉ cập kho ở đầu H3; H1–H2 phụ thuộc tồn hiện có & pipeline.",
        y_title="Đơn vị (đv)",
        height=360,
    )

with col_rm:
    tier_order = ["Critical", "High Risk", "Medium Risk", "Stable", "Excess Stock"]
    tier_colors = {
        "Critical": RISK_RED,
        "High Risk": RISK_AMBER,
        "Medium Risk": FORECAST_BLUE,
        "Stable": IMPROVEMENT_GREEN,
        "Excess Stock": TEXT_SECONDARY,
    }
    risk_counts = (
        selected_scope.groupby("risk_level", as_index=False)
        .agg(skus=("product_id", "count"), order_units=("Orders", "sum"))
    )
    risk_counts["tier_idx"] = risk_counts["risk_level"].map({k: i for i, k in enumerate(tier_order)})
    risk_counts = risk_counts.sort_values("tier_idx")
    fig_rm = go.Figure()
    fig_rm.add_bar(
        x=risk_counts["risk_level"],
        y=risk_counts["skus"],
        marker_color=[tier_colors.get(r, TEXT_SECONDARY) for r in risk_counts["risk_level"]],
        text=[f"{int(n)} SKU ({int(q):,} đv đặt)" for n, q in zip(risk_counts["skus"], risk_counts["order_units"])],
        textposition="auto",
        hovertemplate="%{x}<br>Số SKU: %{y}<br>Tổng đơn: %{text}<extra></extra>",
    )
    render_chart(
        fig_rm,
        "D. Ma trận phân loại rủi ro tồn kho (Heuristic)",
        "orders_risk_matrix",
        subtitle="Phân loại dựa trên point forecast & projected inventory (không phải xác suất stockout).",
        y_title="Số cặp Store–Product",
        height=360,
        hovermode="closest",
        show_legend=False,
    )

# Khu vực E — Replenishment Workbench
section_header(
    "E. Bảng điều phối đặt hàng (Replenishment Workbench)",
    "Sắp xếp mặc định theo mức độ ưu tiên; số lượng đề xuất là số nguyên không âm.",
    icon=":material/table_rows:",
)

workbench = selected_scope.copy()
if risk_filter:
    workbench = workbench.loc[workbench["risk_level"].isin(risk_filter)]
if order_filter == "Cần đặt (>0)":
    workbench = workbench.loc[workbench["Orders"].gt(0)]
elif order_filter == "Không đặt (=0)":
    workbench = workbench.loc[workbench["Orders"].eq(0)]

wb_cols = [
    "priority",
    "store_id",
    "product_id",
    "demand_segment",
    "inventory_position",
    "forecast_h1",
    "forecast_h2",
    "forecast_h3",
    "projected_before_receipt",
    "target_inventory",
    "Orders",
    "arrival_week",
    "risk_level",
    "policy_name",
]
wb_display = workbench[wb_cols].reset_index(drop=True)
wb_event = data_table(
    wb_display,
    "Danh sách đề xuất đặt hàng chi tiết",
    LABELS,
    key="orders_workbench",
    searchable=True,
    export_filename=f"VN2_workbench_{meta['experiment_id']}_{origin}.csv",
    highlight_risk=True,
    on_select="rerun",
    selection_mode="single-row",
    caption="Mẹo: Nhấp vào một dòng trong bảng để đồng bộ trực tiếp sang Hồ sơ giải thích SKU bên dưới.",
    height=380,
)

# Khu vực F — SKU Decision Details
section_header(
    "F. Hồ sơ giải thích quyết định theo SKU",
    "Chọn một cặp Store–Product (hoặc nhấp chọn trực tiếp từ bảng trên) để xem công thức thay số và đường lịch sử → dự báo.",
    icon=":material/manage_search:",
)

sku_source = wb_display if not wb_display.empty else selected_scope
sku_options = list(sku_source[["store_id", "product_id"]].itertuples(index=False, name=None))
if (
    wb_event is not None
    and getattr(wb_event, "selection", None)
    and wb_event.selection.rows
    and not st.session_state.get("orders_workbench_search", "").strip()
):
    sel_idx = int(wb_event.selection.rows[0])
    if 0 <= sel_idx < len(wb_display):
        row_pair = (int(wb_display.iloc[sel_idx]["store_id"]), int(wb_display.iloc[sel_idx]["product_id"]))
        if row_pair in sku_options and st.session_state.get("_orders_wb_last_row") != (origin, sel_idx, row_pair):
            st.session_state["_orders_wb_last_row"] = (origin, sel_idx, row_pair)
            st.session_state["orders_detail_sku"] = row_pair

chosen_sku = st.selectbox(
    "Chọn cặp Store–Product phân tích chi tiết",
    sku_options,
    format_func=lambda x: f"Cửa hàng {x[0]} · Sản phẩm {x[1]}",
    key="orders_detail_sku",
)
sku_row = selected_scope.loc[
    selected_scope["store_id"].eq(chosen_sku[0]) & selected_scope["product_id"].eq(chosen_sku[1])
].iloc[0]

det_left, det_right = st.columns([0.52, 0.48], vertical_alignment="top")
with det_left:
    recommendation_card(sku_row)
    decision_trace_panel(sku_row, meta)
with det_right:
    sku_hist = data.observations_scoped(
        stamp,
        {**scope, "store": chosen_sku[0], "product": chosen_sku[1], "start": "2021-04-12", "end": origin, "pair_keys": None},
        include_test=True,
    ).tail(26)
    f_dates = [
        pd.Timestamp(origin) + pd.Timedelta(weeks=1),
        pd.Timestamp(origin) + pd.Timedelta(weeks=2),
        pd.Timestamp(origin) + pd.Timedelta(weeks=3),
    ]
    f_vals = [float(sku_row["forecast_h1"]), float(sku_row["forecast_h2"]), float(sku_row["forecast_h3"])]
    fig_sku = go.Figure()
    if not sku_hist.empty:
        fig_sku.add_scatter(
            x=sku_hist["week_start"],
            y=sku_hist["units"],
            name="Doanh số đã biết (≤ origin)",
            mode="lines+markers",
            line={"color": ACTUAL_NAVY, "width": 2.2},
        )
    fig_sku.add_scatter(
        x=f_dates,
        y=f_vals,
        name="Dự báo H1–H3",
        mode="lines+markers",
        line={"color": FORECAST_BLUE, "width": 2.5, "dash": "dot"},
        marker={"size": 8},
    )
    fig_sku.add_vline(x=pd.Timestamp(origin), line_dash="dash", line_color=TEXT_SECONDARY)
    render_chart(
        fig_sku,
        f"Lịch sử & Dự báo as-of cho CH {chosen_sku[0]} · SP {chosen_sku[1]}",
        "orders_sku_history",
        subtitle="Chỉ hiển thị dữ liệu đã biết tới forecast origin; không dùng doanh số tương lai.",
        x_title="Tuần",
        y_title="Đơn vị / tuần",
        height=390,
    )

# Khu vực G — Action Center (Honest exports, no fake ERP approval)
section_header(
    "G. Trung tâm xuất đơn hàng (Action Center)",
    "Các tệp xuất hợp lệ để đối soát và lưu trữ nghiên cứu. Hệ thống không gửi đơn ERP/mua hàng thật.",
    icon=":material/outbox:",
)

all_pairs = data.pairs(stamp)
submission_bytes = vn2_csv(full[["store_id", "product_id", "Orders"]].rename(columns={"Orders": "quantity"}), all_pairs)
decision_str = (pd.Timestamp(origin) + pd.Timedelta(weeks=1)).strftime("%Y-%m-%d")

store_summary = (
    selected_scope.groupby("store_id", as_index=False)
    .agg(
        skus=("product_id", "count"),
        skus_ordered=("Orders", lambda s: int((s > 0).sum())),
        total_orders=("Orders", "sum"),
        total_on_hand=("on_hand", "sum"),
        total_pipeline=("pipeline", "sum"),
    )
    .sort_values("total_orders", ascending=False)
)
priority_skus = selected_scope.loc[selected_scope["risk_level"].isin(["Critical", "High Risk"])][wb_cols]

exp1, exp2, exp3 = st.columns(3)
with exp1:
    with st.container(border=True, height="stretch"):
        st.markdown("**VN2 Submission Template (599 cặp)**")
        st.caption("Chuẩn nộp bài VN2 đầy đủ 599 cặp theo đúng thứ tự template, kể cả khi UI đang lọc subset.")
        st.space("stretch")
        st.download_button(
            f"Tải submission VN2 đầy đủ {len(full)} cặp",
            data=submission_bytes,
            file_name=f"VN2_{decision_str}_Order.csv",
            mime="text/csv",
            key="orders_download",
            icon=":material/download:",
            width="stretch",
        )
with exp2:
    export_panel(
        "Tổng hợp đặt hàng theo cửa hàng",
        "Tổng số lượng đặt, số SKU cần đặt, on-hand và pipeline gom theo từng cửa hàng.",
        f"{len(store_summary)} cửa hàng",
        "CSV",
        payload=store_summary.to_csv(index=False).encode("utf-8-sig"),
        file_name=f"VN2_orders_by_store_{decision_str}.csv",
        mime="text/csv",
        key="orders_export_store",
        button_label="Xuất theo cửa hàng",
    )
with exp3:
    export_panel(
        "Danh sách SKU ưu tiên rủi ro cao",
        "Các cặp Critical và High Risk kèm lý do quyết định để kiểm tra thủ công.",
        f"{len(priority_skus)} SKUs",
        "CSV",
        payload=priority_skus.to_csv(index=False).encode("utf-8-sig"),
        file_name=f"VN2_priority_skus_{decision_str}.csv",
        mime="text/csv",
        key="orders_export_priority",
        button_label="Xuất SKU ưu tiên",
    )

methodology_info(
    "Quy tắc đối soát và phân loại rủi ro",
    [
        "Mọi giá trị trong trace được đối chiếu từng SKU với bảng PurchaseOrders đã đóng băng; nếu lệch hệ thống báo lỗi thay vì hiển thị.",
        "Official benchmark dùng phép làm tròn round gốc và coverage 4 tuần; các policy riêng dùng phép ceil và horizon H1–H3 theo Phase 7/8.",
        "Phân loại Critical / High Risk / Medium Risk / Stable / Excess Stock là quy tắc heuristic từ point projection, không phải mô hình xác suất stockout.",
    ],
)
