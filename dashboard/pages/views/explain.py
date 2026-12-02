"""TRANG 11 — EXPLAINABLE AI CENTER: Global Importance, Rolling SHAP & Local Sample."""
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
from dashboard.styles.tokens import ACTUAL_NAVY, FORECAST_BLUE, IMPROVEMENT_GREEN, RISK_RED

stamp, scope = context()
meta = data.run(stamp, scope["run_id"])
model = data.model_info(stamp, scope["run_id"])

def _feature_group(name: str) -> str:
    if name.startswith("lag_"):
        return "Lag lịch sử (1–52w)"
    if name.startswith("rolling_") or name.startswith("trend_"):
        return "Thống kê trượt & Xu hướng"
    if name in {"target_iso_week", "target_year", "week_sin", "week_cos"}:
        return "Lịch & Mùa vụ"
    if any(k in name for k in ["zero", "adi", "stockout", "missing", "imputed", "weeks_since", "scale", "history_weeks"]):
        return "Gián đoạn, Stockout & Scale"
    return "Mã định danh & Phân cấp Master"

# Model Overview Card
model_card(
    f"Mô hình đang giải thích: {model['name']}",
    model["family"],
    model["version_scope"],
    model["training_cutoff"],
    note="Global explanation (nếu là mô hình cây) được trích từ Rolling OOF H1; bộ lọc SKU/ngày ở thanh công cụ không biến global importance thành lời giải thích của riêng SKU.",
)

importance = data.csv("results/forecasting/feature_importance.csv")
importance = importance.loc[importance["model"].eq(model["name"])].copy()

if importance.empty:
    explanations = {
        "official": "Benchmark chính thức: bỏ qua tuần có cờ In Stock=False, hiệu chỉnh theo chỉ số mùa vụ tuần ISO, dùng trung bình trượt 13 tuần (deseasonalized MA13) và order-up-to 4 tuần làm tròn round theo code gốc.",
        "ma_26": "Moving Average 26: trung bình doanh số quan sát của 26 tuần hoàn tất gần nhất, lặp dự báo hằng số cho H1–H3.",
        "croston": "Croston (alpha=0,1): làm trơn hàm mũ riêng biệt hai thành phần — kích thước nhu cầu dương và khoảng cách giữa các lần phát sinh bán; dự báo bằng tỷ số hai trạng thái.",
        "sba": "Syntetos–Boylan Approximation (SBA): hiệu chỉnh sai lệch dương của Croston bằng hệ số (1 − alpha/2) với alpha=0,1 theo protocol đã khóa.",
    }
    alert_panel(
        "Mô hình thống kê / heuristic (Không dùng cây quyết định)",
        explanations.get(model["name"], "Mô hình không có feature importance dạng cây."),
        tone="info",
        rule="Công thức giải tích xác định, không sử dụng TreeSHAP giả",
    )
else:
    provenance = data.explanation_provenance(model["name"])
    alert_panel(
        "Phân biệt ranh giới Rolling OOF vs Final Weights",
        (
            f"Importance và Native SHAP dưới đây thuộc mẫu đánh giá **Rolling OOF H1** "
            f"(fit cutoff {provenance.get('fit_cutoff', 'N/A')}, sample origin {provenance.get('sample_origin', 'N/A')}). "
            "Đây KHÔNG phải trọng số Final model (fit 157 tuần đến 2024-04-08) và không được tính lại từ Official Test."
        ),
        tone="warning",
        rule="Tôn trọng provenance tuyệt đối; không dùng SHAP từ mô hình khác",
    )

    tab_global, tab_local, tab_curves = st.tabs(
        ["1. Global Feature Importance & Nhóm đặc trưng", "2. Local SHAP (256 mẫu Rolling OOF H1)", "3. Learning Curves & Lỗi lớn"],
        on_change="rerun",
    )

    if tab_global.open:
        with tab_global:
            c1, c2 = st.columns([0.45, 0.55], vertical_alignment="bottom")
            with c1:
                choice = st.selectbox(
                    "Thước đo xếp hạng đặc trưng",
                    ["mean_abs_shap", "importance"],
                    format_func=lambda x: "Mean |SHAP| (mẫu 256 dòng H1)" if x == "mean_abs_shap" else "Gain Feature Importance",
                    key="explain_metric",
                )
            ranked = importance.sort_values(choice, ascending=False).head(20).sort_values(choice, ascending=True)
            col_bar, col_grp = st.columns([0.6, 0.4])
            with col_bar:
                fig_imp = go.Figure()
                fig_imp.add_bar(
                    y=ranked["feature"],
                    x=ranked[choice],
                    orientation="h",
                    marker_color=FORECAST_BLUE,
                    text=[f"{v:.4f}" if choice == "mean_abs_shap" else f"{v:,.0f}" for v in ranked[choice]],
                    textposition="auto",
                )
                render_chart(
                    fig_imp,
                    "Top 20 đặc trưng quan trọng — Global Rolling OOF H1",
                    "explain_importance",
                    subtitle="Trị số SHAP thuộc không gian output trước inverse scaling (với biến thể scaled).",
                    x_title=LABELS.get(choice, choice),
                    y_title="Đặc trưng",
                    height=450,
                    hovermode="closest",
                    show_legend=False,
                )
            with col_grp:
                grp_df = importance.assign(group=importance["feature"].map(_feature_group))
                grp_agg = grp_df.groupby("group", as_index=False)[choice].sum().sort_values(choice, ascending=True)
                fig_grp = go.Figure()
                fig_grp.add_bar(
                    y=grp_agg["group"],
                    x=grp_agg[choice],
                    orientation="h",
                    marker_color=ACTUAL_NAVY,
                )
                render_chart(
                    fig_grp,
                    "Đóng góp theo Nhóm đặc trưng (Feature Groups)",
                    "explain_groups",
                    subtitle="Tổng hợp toàn bộ biến đầu vào theo 5 nhóm nghiệp vụ.",
                    x_title=LABELS.get(choice, choice),
                    height=450,
                    hovermode="closest",
                    show_legend=False,
                )
            data_table(
                importance[["feature", "horizon", "importance", "mean_abs_shap"]].sort_values(choice, ascending=False),
                "Bảng chi tiết Global Feature Importance và Mean |SHAP|",
                LABELS,
                key="explain_global_table",
                searchable=True,
            )

    if tab_local.open:
        with tab_local:
            shap_vals, shap_keys = data.shap_sample_data(model["name"])
            if shap_vals.empty or shap_keys.empty or len(shap_vals) != len(shap_keys):
                empty_state("Chưa có dữ liệu Local SHAP mẫu", f"Không tìm thấy tệp SHAP cho {model['name']}.")
            else:
                st.caption(
                    f"Chỉ hiển thị 256 cặp mẫu đã lưu tại Rolling OOF H1 (origin {provenance.get('sample_origin', '2024-03-18')}) "
                    f"của đúng mô hình {model['name']}. Không dùng SHAP của mô hình khác để giải thích."
                )
                sample_opts = list(shap_keys[["Store", "Product"]].itertuples(index=False, name=None))
                picked = st.selectbox(
                    "Chọn SKU trong 256 mẫu Rolling OOF H1",
                    sample_opts,
                    format_func=lambda x: f"Cửa hàng {x[0]} · Sản phẩm {x[1]}",
                    key="explain_local_sku",
                )
                idx = shap_keys.index[shap_keys["Store"].eq(picked[0]) & shap_keys["Product"].eq(picked[1])][0]
                row_s = shap_vals.iloc[idx]
                base_val = float(row_s["base_value"])
                feat_s = row_s.drop(labels=["base_value"])
                raw_pred = base_val + float(feat_s.sum())
                top_local = (
                    feat_s.reindex(feat_s.abs().sort_values(ascending=False).head(12).index)
                    .sort_values()
                )
                fig_loc = go.Figure()
                fig_loc.add_bar(
                    y=top_local.index,
                    x=top_local.values,
                    orientation="h",
                    marker_color=[IMPROVEMENT_GREEN if v >= 0 else RISK_RED for v in top_local.values],
                    text=[f"{v:+.4f}" for v in top_local.values],
                    textposition="outside",
                )
                render_chart(
                    fig_loc,
                    f"Đóng góp SHAP cục bộ — CH {picked[0]} · SP {picked[1]} (Rolling OOF H1)",
                    "explain_local_bar",
                    subtitle=f"Base value = {base_val:.4f} · Tổng Base + SHAP = {raw_pred:.4f} (trước clip/unscale). Xanh tăng dự báo, đỏ giảm dự báo.",
                    x_title="Giá trị SHAP (không gian output mô hình)",
                    height=400,
                    hovermode="closest",
                    show_legend=False,
                )

    if tab_curves.open:
        with tab_curves:
            lc = data.read_json_artifact("results/forecasting/learning_curves.json") or []
            lc_model = [x for x in lc if x.get("model") == model["name"]]
            if lc_model:
                # Plot last cutoff block H1–H3 validation curve
                last_cutoff = max(x["cutoff"] for x in lc_model)
                fig_lc = go.Figure()
                for entry in sorted([x for x in lc_model if x["cutoff"] == last_cutoff], key=lambda d: d["horizon"]):
                    hist = entry.get("history", {})
                    val_key = "valid_1" if "valid_1" in hist else next(iter(hist.keys()), None)
                    if val_key:
                        metric_name = next(iter(hist[val_key].keys()))
                        vals = hist[val_key][metric_name]
                        fig_lc.add_scatter(
                            x=list(range(1, len(vals) + 1)),
                            y=vals,
                            mode="lines",
                            name=f"H{entry['horizon']} inner holdout ({metric_name})",
                        )
                render_chart(
                    fig_lc,
                    f"Inner Early-Stopping Learning Curve (Block cutoff {str(last_cutoff)[:10]})",
                    "explain_lc",
                    subtitle="Loss trên 8 tuần holdout nội bộ qua số vòng boosting (không phải đường cong theo kích thước mẫu).",
                    x_title="Boosting Iteration",
                    y_title="Validation Loss",
                    height=340,
                )

            run_dir = data.official_run_dir()
            fc_err = data.csv(f"results/official_test/{run_dir}/failure_cases.csv") if run_dir else pd.DataFrame()
            if not fc_err.empty:
                active_exp = meta["experiment_id"]
                matched_fc = fc_err.loc[fc_err["experiment"].eq(active_exp)]
                display_fc = matched_fc if not matched_fc.empty else fc_err
                data_table(
                    display_fc,
                    f"Top trường hợp chi phí tăng cao (Failure Cases — {active_exp if not matched_fc.empty else 'Toàn bộ'})",
                    LABELS,
                    key="explain_failure_cases",
                )

section_header("Cấu hình kỹ thuật và nguồn mô hình", icon=":material/settings:")
st.json(
    {
        "model_id": model["model_id"],
        "version_scope": model["version_scope"],
        "training_cutoff": model["training_cutoff"],
        "config": model["config"],
    }
)

methodology_info(
    "Diễn giải nghiệp vụ & Giới hạn Explainable AI",
    [
        "SHAP đo mức đóng góp toán học vào dự báo của mô hình đã học; KHÔNG chứng minh quan hệ nhân quả kinh doanh.",
        "Nhu cầu thật không quan sát trực tiếp khi hết hàng; masking chỉ loại nhãn nghi ngờ censoring khỏi hàm mất mát.",
        "Global SHAP/importance và 256 mẫu local đều thuộc Rolling OOF H1 (Phase 6), tách biệt với Final weights.",
    ],
)
