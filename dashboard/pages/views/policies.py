"""TRANG 08 — INVENTORY POLICY OPTIMIZATION & TRADE-OFF CENTER."""
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from dashboard.components.alerts import alert_panel
from dashboard.components.charts import render_chart
from dashboard.components.common import LABELS, POLICIES, context, metric
from dashboard.components.insights import insights_grid
from dashboard.components.layout import methodology_info, section_header
from dashboard.components.states import empty_state
from dashboard.components.tables import data_table
from dashboard.services import data, insights
from dashboard.services.whatif import grid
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
    "Phạm vi phân tích chính sách (V1 Frozen · V2 Chưa triển khai)",
    "Chức năng tối ưu hóa có ràng buộc Service-Level V2 chưa được triển khai. Trang này chỉ lọc, đối chiếu và phân tích các cấu hình thực nghiệm V1 đã khóa cùng grid lịch sử MA26 — không phải thuật toán tối ưu mới trên Official Test.",
    tone="info",
    rule="Chỉ hiển thị cấu hình thực sự tồn tại trong SimulationRuns & Phase 7 policy_validation",
)

comparison = data.comparison(stamp, scope)
if comparison.empty:
    empty_state("Không có kết quả Official Test", "Mở rộng khoảng ngày để giao với Score Window (2024-04-29 → 2024-06-03).")
    st.stop()

comparison = comparison.copy()
comparison["is_pareto"] = insights.pareto_frontier(comparison)
comparison["policy_label"] = comparison["policy_name"].map(lambda x: POLICIES.get(x, x))

# Objective analytical view selector
obj = (
    st.segmented_control(
        "Mục tiêu phân tích xếp hạng cấu hình đã thực nghiệm",
        ["Chi phí tối thiểu (Min Cost)", "Dịch vụ cao nhất (Max Fill Rate)", "Cân bằng Cost–Service"],
        default="Chi phí tối thiểu (Min Cost)",
        required=True,
        key="policies_objective",
    )
    or "Chi phí tối thiểu (Min Cost)"
)

work = comparison.copy()
if obj == "Chi phí tối thiểu (Min Cost)":
    work = work.sort_values("total_cost", ascending=True)
elif obj == "Dịch vụ cao nhất (Max Fill Rate)":
    work = work.sort_values("fill_rate", ascending=False)
else:
    # Normalized equal-weight balance score (strictly descriptive ranking, not optimization)
    c_min, c_max = work["total_cost"].min(), work["total_cost"].max()
    f_min, f_max = work["fill_rate"].min(), work["fill_rate"].max()
    c_norm = (work["total_cost"] - c_min) / max(c_max - c_min, 1e-9)
    f_norm = (f_max - work["fill_rate"]) / max(f_max - f_min, 1e-9)
    work["balance_score"] = 0.5 * c_norm + 0.5 * f_norm
    work = work.sort_values("balance_score", ascending=True)

top = work.iloc[0]
k1, k2, k3 = st.columns(3)
with k1:
    metric(
        "Tổng chi phí (#1)",
        top["total_cost"],
        "EUR",
        decimals=1,
        delta=top["experiment_id"],
        delta_color="off",
        delta_arrow="off",
    )
with k2:
    metric("Holding Cost", top["holding_cost"], "EUR", decimals=1)
with k3:
    metric("Shortage Cost", top["shortage_cost"], "EUR", decimals=1)

k4, k5, k6 = st.columns(3)
with k4:
    metric("Giảm cost vs EXP01", top["cost_reduction"] * 100.0, "%", decimals=2)
with k5:
    metric("Fill rate", top["fill_rate"] * 100.0, "%", decimals=2)
with k6:
    metric("Lost sales", top["lost_sales"], "đv", decimals=0)

pol_insights = insights.policy_insights(comparison, f"{len(comparison)} experiments")
if pol_insights:
    insights_grid(pol_insights, columns=2)

# Cost vs Fill Rate Scatter + Empirical Pareto Frontier
left_p, right_p = st.columns(2)
with left_p:
    cmp_labeled = comparison.copy()
    cmp_labeled["fill_pct"] = cmp_labeled["fill_rate"] * 100.0
    placed = prepare_scatter_labels(cmp_labeled, "fill_pct", "total_cost", "experiment_id", x_tol=0.04, y_tol=0.05)
    pareto_pts = placed.loc[placed["is_pareto"]].sort_values("fill_pct")
    dominated_pts = placed.loc[~placed["is_pareto"]]
    fig_pareto = go.Figure()
    if not dominated_pts.empty:
        fig_pareto.add_scatter(
            x=dominated_pts["fill_pct"],
            y=dominated_pts["total_cost"],
            mode="markers+text",
            text=dominated_pts["_label"],
            textposition=dominated_pts["_textpos"].tolist(),
            name="Cấu hình bị trội (Dominated)",
            marker={"size": 10, "color": BENCHMARK_NEUTRAL},
            hovertemplate="%{text}<br>Fill rate: %{x:.2f}%<br>Tổng chi phí: %{y:,.1f} EUR<extra></extra>",
        )
    if not pareto_pts.empty:
        fig_pareto.add_scatter(
            x=pareto_pts["fill_pct"],
            y=pareto_pts["total_cost"],
            mode="lines+markers+text",
            text=pareto_pts["_label"],
            textposition="bottom center",
            name="Biên Pareto thực nghiệm",
            line={"color": FORECAST_BLUE, "width": 2.4, "dash": "dash"},
            marker={"size": 12, "color": IMPROVEMENT_GREEN, "line": {"color": ACTUAL_NAVY, "width": 1.5}},
            hovertemplate="%{text} (Pareto)<br>Fill rate: %{x:.2f}%<br>Tổng chi phí: %{y:,.1f} EUR<extra></extra>",
        )
    render_chart(
        fig_pareto,
        "Đánh đổi Cost vs Fill Rate & Biên Pareto thực nghiệm",
        "policies_tradeoff",
        subtitle="Góc dưới bên phải (Chi phí thấp + Fill rate cao) là vùng mong muốn. Các cấu hình trùng tọa độ được gộp nhãn.",
        x_title="Fill rate (%)",
        y_title="Tổng chi phí (EUR)",
        height=390,
        hovermode="closest",
    )

with right_p:
    ranked_bar = work.copy()
    fig_stack = go.Figure()
    fig_stack.add_bar(
        x=ranked_bar["experiment_id"],
        y=ranked_bar["holding_cost"],
        name="Holding Cost (EUR)",
        marker_color=FORECAST_BLUE,
    )
    fig_stack.add_bar(
        x=ranked_bar["experiment_id"],
        y=ranked_bar["shortage_cost"],
        name="Shortage Cost (EUR)",
        marker_color=RISK_RED,
    )
    fig_stack.update_layout(barmode="stack")
    render_chart(
        fig_stack,
        "Cấu trúc Holding vs Shortage theo bảng xếp hạng",
        "policies_holding_shortage",
        subtitle="Các cấu hình tiết kiệm holding thường làm tăng shortage nếu không kèm bộ đệm phù hợp.",
        x_title="Thực nghiệm",
        y_title="Chi phí (EUR)",
        height=390,
        hovermode="x unified",
    )

# Policy table
data_table(
    work[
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
        ]
    ],
    "Bảng xếp hạng chính sách và thực nghiệm đã khóa",
    LABELS,
    key="policies_official_table",
    searchable=True,
    highlight_reduction=True,
    export_filename="VN2_policy_comparison_official.csv",
)

# Phase 7 Historical Validation & Interactive 5-Candidate Historical Grid
tab_p7, tab_grid = st.tabs(
    ["Kết quả Validation Chính sách (Phase 7 · Lịch sử)", "Thử 5 Candidate Hữu hạn trên Lịch sử (MA26)"],
    on_change="rerun",
)
if tab_p7.open:
    with tab_p7:
        p7_eval = data.csv("results/policy_validation/evaluation_comparison.csv")
        p7_tune = data.csv("results/policy_validation/tuning_grid.csv")
        if p7_eval.empty:
            empty_state("Chưa có dữ liệu Phase 7", "Thiếu tệp results/policy_validation/evaluation_comparison.csv.")
        else:
            st.caption(
                "Đánh giá 20 tuần holdout lịch sử (27/11/2023–08/04/2024) trên cùng LightGBM raw/no-scale OOF, tách biệt hoàn toàn khỏi Official Test."
            )
            data_table(
                p7_eval[["family", "coverage", "safety_factor", "quantile", "total_cost", "holding_cost", "shortage_cost", "fill_rate", "lost_sales"]],
                "Phase 7 — Evaluation 6 cấu hình đã khóa trước đánh giá",
                {**LABELS, "family": "Họ chính sách"},
                key="policies_p7_eval",
            )
            if not p7_tune.empty:
                with st.expander("Xem toàn bộ 22 candidates trong lưới Tuning Phase 7"):
                    data_table(
                        p7_tune[["candidate_id", "family", "coverage", "safety_factor", "quantile", "total_cost", "fill_rate", "lost_sales"]],
                        "Tuning grid 22 candidates",
                        {**LABELS, "family": "Họ chính sách", "candidate_id": "Mã candidate"},
                        key="policies_p7_tune",
                    )

with tab_grid:
    st.caption(
        "MA26 cố định, 8 tuần lịch sử cuối trong phạm vi đã chọn, warm-up 26 tuần tương thích lead time 2. "
        "Cùng demand/state/rule warm-up; không train ML, không dùng test. Tối thiểu 60 tuần liên tục."
    )
    if st.button("So sánh 5 candidate trên lịch sử", key="policy_grid", icon=":material/play_arrow:"):
        with st.spinner("Đang mô phỏng các candidate lịch sử…"):
            st.session_state["grid_result"] = (dict(scope), grid(stamp, scope))
    if "grid_result" in st.session_state:
        saved_scope, result = st.session_state.grid_result
        if saved_scope != scope:
            st.info("Bộ lọc đã đổi. Nhấn chạy lại tập candidate để xem kết quả tương ứng.")
        else:
            data_table(
                result,
                "Kết quả finite candidate grid — historical only",
                LABELS,
                key="policies_hist_grid_table",
            )
            st.caption(
                "Dòng chi phí thấp nhất chỉ tốt nhất trong 5 candidate này, không phải global optimum. Kết quả không thay policy hoặc official artifacts."
            )
            st.download_button(
                "Tải bảng candidate lịch sử",
                result.to_csv(index=False).encode("utf-8-sig"),
                "VN2_historical_candidate_grid.csv",
                "text/csv",
                key="grid_download",
                icon=":material/download:",
            )

methodology_info(
    "Họ chính sách và giới hạn phân tích",
    [
        "6 họ chính sách được triển khai và kiểm chứng parity: Official Benchmark (round), Fixed WOS, Order-up-to, Safety Stock, Projected Inventory, Quantile.",
        "Điểm nằm trên Empirical Pareto Frontier là các cấu hình không bị bất kỳ cấu hình nào khác vượt đồng thời cả Total Cost thấp hơn và Fill Rate cao hơn.",
    ],
)
