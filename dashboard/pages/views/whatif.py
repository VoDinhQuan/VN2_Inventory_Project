"""TRANG 10 — WHAT-IF & SCENARIO ANALYTICS (Historical MA26 Isolated from Official Test)."""
from dataclasses import asdict
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from dashboard.components.alerts import alert_panel
from dashboard.components.charts import render_chart
from dashboard.components.common import LABELS, POLICIES, context, metric
from dashboard.components.layout import methodology_info, section_header
from dashboard.components.metrics import comparison_card, format_eur, format_int, format_number, format_pct
from dashboard.components.tables import data_table
from dashboard.services import data
from dashboard.services.scenarios import Scenario
from dashboard.services.whatif import compare
from dashboard.styles.tokens import ACTUAL_NAVY, FORECAST_BLUE, IMPROVEMENT_GREEN, RISK_RED
from dashboard.utils.exports import report_zip

stamp, scope = context()

alert_panel(
    "Phân biệt Historical What-if vs Official Test",
    "Mô phỏng What-if chỉ chạy trên dữ liệu lịch sử (≤ 2024-04-08) dùng bộ dự báo MA26 past-only (26 tuần donor + 26 tuần warm-up + N tuần đánh giá). Tuyệt đối không dùng Official Test hoặc model final fit 157 tuần.",
    tone="info",
    rule="Scope: historical_what_if_not_official",
)

st.caption(
    "Bộ lọc Cửa hàng / Sản phẩm / Phạm vi tuần phía trên quyết định chuỗi lịch sử đầu vào (cần tối thiểu 60 tuần liên tục cho 8 tuần đánh giá). Model ở bộ lọc chung chỉ để tham khảo."
)

with st.form("whatif_form"):
    col1, col2, col3 = st.columns(3)
    with col1:
        holding = st.number_input("Holding cost (EUR/đv-tuần)", min_value=0.0, max_value=100.0, value=0.2, step=0.1, key="whatif_holding")
        shortage = st.number_input("Shortage cost (EUR/đv lost)", min_value=0.0, max_value=100.0, value=1.0, step=0.1, key="whatif_shortage")
    with col2:
        lead = st.selectbox("Lead time (tuần)", [1, 2, 3], index=1, key="whatif_lead")
        coverage = st.number_input("Coverage (tuần)", min_value=0.0, max_value=8.0, value=3.0, step=0.5, key="whatif_coverage")
    with col3:
        safety = st.number_input("Safety factor", min_value=0.0, max_value=5.0, value=0.0, step=0.25, key="whatif_safety")
        quantile = st.number_input("Quantile thực nghiệm", min_value=0.05, max_value=0.95, value=0.9, step=0.05, key="whatif_quantile")
    c_pol, c_wk = st.columns(2)
    with c_pol:
        policy = st.selectbox(
            "Inventory policy",
            ["order_up_to", "fixed_wos", "safety_stock", "projected", "quantile"],
            format_func=lambda x: POLICIES[x],
            key="whatif_policy",
        )
    with c_wk:
        weeks = st.selectbox("Số tuần đánh giá lịch sử", [8, 13, 20], key="whatif_weeks")
    st.caption(
        "Safety factor tác động Safety Stock/Projected; quantile tác động policy phân vị; coverage không dùng ở policy phân vị."
    )
    submitted = st.form_submit_button("Chạy mô phỏng What-if", key="run_whatif", icon=":material/play_arrow:", width="stretch")

if submitted:
    parameters = asdict(Scenario(holding, shortage, lead, safety, coverage, quantile, policy))
    with st.spinner("Đang warm-up 26 tuần và mô phỏng hai kịch bản trên lịch sử…"):
        result = compare(stamp, dict(scope), parameters, weeks)
        st.session_state["whatif_result"] = result

if "whatif_result" in st.session_state:
    result = st.session_state["whatif_result"]
    if result["scope"] != scope:
        st.info("Bộ lọc đã đổi. Nhấn Chạy mô phỏng What-if để cập nhật kịch bản.")
    else:
        base_sum = result["base"]["summary"]
        cand_sum = result["candidate"]["summary"]
        records = result["candidate"]["records"]
        base_records = result["base"]["records"]
        total_orders_cand = int(records["Orders"].sum())
        total_orders_base = int(base_records["Orders"].sum())

        st.success(
            f"Mô phỏng hoàn tất: {result['candidate']['evaluation_start']} → {result['candidate']['evaluation_end']} ({weeks} tuần)."
        )

        # Scenario Output KPIs with Before vs After deltas (neutral "off" when diff == 0)
        cost_diff = float(cand_sum["total_cost"] - base_sum["total_cost"])
        fill_diff_pt = float((cand_sum["fill_rate"] - base_sum["fill_rate"]) * 100.0)
        lost_diff = int(cand_sum["lost_sales"] - base_sum["lost_sales"])
        cost_zero = abs(cost_diff) < 1e-9
        fill_zero = abs(fill_diff_pt) < 1e-9
        lost_zero = lost_diff == 0
        k1, k2, k3 = st.columns(3)
        with k1:
            metric(
                "Chi phí kịch bản",
                cand_sum["total_cost"],
                "EUR",
                decimals=1,
                delta=f"{format_number(cost_diff, 1)} EUR",
                delta_color="off" if cost_zero else "inverse",
                delta_arrow="off" if cost_zero else ("down" if cost_diff < 0 else "up"),
                delta_description="so với Baseline MA26",
            )
        with k2:
            metric(
                "Fill rate kịch bản",
                cand_sum["fill_rate"] * 100.0,
                "%",
                decimals=2,
                delta=f"{format_number(fill_diff_pt, 2)} đ.pt",
                delta_color="off" if fill_zero else "normal",
                delta_arrow="off" if fill_zero else ("up" if fill_diff_pt > 0 else "down"),
                delta_description="so với Baseline MA26",
            )
        with k3:
            metric(
                "Lost sales",
                cand_sum["lost_sales"],
                "đv",
                decimals=0,
                delta=f"{lost_diff:+d} đv",
                delta_color="off" if lost_zero else "inverse",
                delta_arrow="off" if lost_zero else ("down" if lost_diff < 0 else "up"),
                delta_description="so với Baseline MA26",
            )
        k4, k5, _k6 = st.columns(3)
        with k4:
            metric(
                "Tồn bình quân",
                cand_sum["average_inventory"],
                "đv/SKU-tuần",
                decimals=2,
                delta=f"{format_number(cand_sum['average_inventory'] - base_sum['average_inventory'], 2)} đv",
                delta_color="off",
                delta_arrow="off",
                delta_description="so với Baseline MA26",
            )
        with k5:
            metric(
                "Tổng đơn đặt đề xuất",
                total_orders_cand,
                "đv",
                decimals=0,
                delta=f"{total_orders_cand - total_orders_base:+d} đv",
                delta_color="off",
                delta_arrow="off",
                delta_description="so với Baseline MA26",
            )

        comparison_card(
            "So sánh trực diện Trước (Baseline MA26) vs Sau (What-if Scenario)",
            "Cơ sở lịch sử MA26 (L=2, cov=3)",
            f"{format_eur(base_sum['total_cost'])} · Fill {format_pct(base_sum['fill_rate'])}",
            f"What-if ({POLICIES.get(policy, policy)})",
            f"{format_eur(cand_sum['total_cost'])} · Fill {format_pct(cand_sum['fill_rate'])}",
            delta_text=f"Δ Cost: {format_number(cand_sum['total_cost'] - base_sum['total_cost'], 1)} EUR",
            tone="success" if cand_sum["total_cost"] <= base_sum["total_cost"] else "warning",
            caption=f"Pipeline cuối kỳ: Baseline {format_int(base_sum['terminal_pipeline'])} đv · Scenario {format_int(cand_sum['terminal_pipeline'])} đv.",
        )

        # Charts: Before vs After Cost Breakdown & Inventory Trajectory
        c_left, c_right = st.columns(2)
        with c_left:
            fig_ba = go.Figure()
            fig_ba.add_bar(
                x=["Baseline MA26", "Kịch bản What-if"],
                y=[base_sum["holding_cost"], cand_sum["holding_cost"]],
                name="Holding Cost (EUR)",
                marker_color=FORECAST_BLUE,
            )
            fig_ba.add_bar(
                x=["Baseline MA26", "Kịch bản What-if"],
                y=[base_sum["shortage_cost"], cand_sum["shortage_cost"]],
                name="Shortage Cost (EUR)",
                marker_color=RISK_RED,
            )
            fig_ba.update_layout(barmode="stack")
            render_chart(
                fig_ba,
                "So sánh cơ cấu chi phí Before vs After",
                "whatif_before_after",
                subtitle="Tách bạch Holding Cost và Shortage Cost giữa hai kịch bản trên cùng chuỗi cầu lịch sử.",
                y_title="Chi phí (EUR)",
                height=350,
                hovermode="closest",
            )

        with c_right:
            weekly = (
                records.groupby("Date", as_index=False)
                .agg(
                    end_inv=("End Inventory", "sum"),
                    orders=("Orders", "sum"),
                    missed=("Missed Sales", "sum"),
                    holding=("Holding Cost", "sum"),
                    shortage=("Shortage Cost", "sum"),
                )
                .sort_values("Date")
            )
            fig_tr = go.Figure()
            fig_tr.add_scatter(x=weekly["Date"], y=weekly["end_inv"], name="Tồn cuối (đv)", mode="lines+markers", line={"color": ACTUAL_NAVY, "width": 2.4})
            fig_tr.add_scatter(x=weekly["Date"], y=weekly["orders"], name="Đơn đặt (đv)", mode="lines+markers", line={"color": FORECAST_BLUE, "width": 2.1, "dash": "dot"})
            fig_tr.add_bar(x=weekly["Date"], y=weekly["missed"], name="Lost sales (đv)", marker_color=RISK_RED, opacity=0.65)
            render_chart(
                fig_tr,
                "Quỹ đạo tồn kho, đặt hàng và mất bán hàng (What-if)",
                "whatif_cost",
                subtitle="Diễn biến từng tuần trong giai đoạn đánh giá lịch sử.",
                x_title="Tuần đánh giá",
                y_title="Đơn vị (đv)",
                height=350,
            )

        params_df = pd.DataFrame([result["candidate"]["config"]]).rename(
            columns={"holding_cost": "holding_rate", "shortage_cost": "shortage_rate"}
        )
        data_table(params_df, "Các tham số đã áp dụng trong lần chạy này", LABELS, key="whatif_params_table")
        data_table(result["comparison"], "Bảng đối chiếu Baseline lịch sử và What-if", LABELS, key="whatif_comp_table")

        package = report_zip(
            {"whatif_comparison": result["comparison"], "whatif_path": records},
            {
                "scope": "historical_what_if_not_official",
                "filter": scope,
                "scenario": result["candidate"]["config"],
                "baseline": result["base"]["config"],
                "evaluation_start": result["candidate"]["evaluation_start"],
                "evaluation_end": result["candidate"]["evaluation_end"],
                "warmup_weeks": 26,
                "forecast": "MA26, empirical past-only quantiles",
            },
        )
        st.download_button(
            "Tải báo cáo What-if riêng",
            package,
            "VN2_WHATIF_historical.zip",
            "application/zip",
            key="whatif_download",
            icon=":material/download:",
        )

# Precomputed Phase 8 Sensitivity Reference (Cost & Lead Time Sensitivity)
run_dir = data.official_run_dir()
if run_dir:
    cost_sens = data.csv(f"results/sensitivity/{run_dir}/cost_sensitivity.csv")
    lead_sens = data.csv(f"results/sensitivity/{run_dir}/lead_time_sensitivity.csv")
    if not cost_sens.empty or not lead_sens.empty:
        section_header(
            "Tham chiếu phân tích độ nhạy đã kiểm chứng (Phase 8 Artifacts)",
            "Độ nhạy chi phí giữ nguyên đơn đã đặt (không tái tối ưu) và độ nhạy Lead time L=1..3 dùng lịch sử MA26.",
            icon=":material/grid_on:",
        )
        sc1, sc2 = st.columns(2)
        with sc1:
            if not cost_sens.empty:
                meta = data.run(stamp, scope["run_id"])
                cs = cost_sens.loc[cost_sens["experiment"].eq(meta["experiment_id"])]
                if not cs.empty:
                    piv = cs.pivot(index="holding_cost", columns="shortage_cost", values="score")
                    fig_cs = go.Figure(
                        data=go.Heatmap(
                            z=piv.to_numpy(dtype=float),
                            x=[f"Shortage {c:g} €" for c in piv.columns],
                            y=[f"Holding {r:g} €" for r in piv.index],
                            text=[[f"{v:,.1f} €" for v in row] for row in piv.to_numpy(dtype=float)],
                            texttemplate="%{text}",
                            colorscale="YlOrRd",
                            showscale=False,
                        )
                    )
                    render_chart(
                        fig_cs,
                        f"Heatmap độ nhạy chi phí — {meta['experiment_id']} (Toàn danh mục 599 SKU · Đơn cố định)",
                        "whatif_cost_sens_hm",
                        subtitle="Tính lại score trên toàn bộ 599 cặp (Phase 8) khi tỷ lệ holding/shortage thay đổi mà giữ nguyên quyết định đặt hàng.",
                        height=330,
                        hovermode="closest",
                        show_legend=False,
                    )
        with sc2:
            if not lead_sens.empty:
                fig_ls = go.Figure()
                fig_ls.add_bar(x=["L=" + str(int(l)) for l in lead_sens["lead_time"]], y=lead_sens["holding_cost"], name="Holding (EUR)", marker_color=FORECAST_BLUE)
                fig_ls.add_bar(x=["L=" + str(int(l)) for l in lead_sens["lead_time"]], y=lead_sens["shortage_cost"], name="Shortage (EUR)", marker_color=RISK_RED)
                fig_ls.update_layout(barmode="stack")
                render_chart(
                    fig_ls,
                    "Độ nhạy Lead Time L=1, 2, 3 (Toàn danh mục · Historical MA26)",
                    "whatif_lead_sens",
                    subtitle="Warm-up MA26 trên toàn danh mục thích ứng theo L+1 (Phase 8); không so sánh như tác động nhân quả thuần.",
                    y_title="Chi phí (EUR)",
                    height=330,
                    hovermode="closest",
                )

methodology_info(
    "Giới hạn kịch bản What-if",
    [
        "Warm-up 26 tuần từ zero theo rule MA26 với protection L+1; khi L đổi, state warm-up thay đổi tương thích.",
        "Không có giá trị thanh lý tồn/pipeline cuối kỳ; không dùng kết quả này để chọn lại tham số Official Test.",
    ],
)
