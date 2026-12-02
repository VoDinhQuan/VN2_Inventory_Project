"""Domain UI cards: ModelCard, RecommendationCard, DecisionFlow, and DecisionTrace."""
import html
import json
import pandas as pd
import streamlit as st
from dashboard.components.metrics import format_int, format_number
from dashboard.services.decisions import RISK_LEVEL_RULES
from dashboard.styles.theme import pill_html
from dashboard.styles.tokens import BORDER, CARD_SURFACE, PRIMARY, TEXT_PRIMARY, TEXT_SECONDARY


def model_card(
    name: str,
    family: str,
    version_scope: str,
    cutoff: str | None,
    *,
    mae: float | None = None,
    rmse: float | None = None,
    wape: float | None = None,
    cost: float | None = None,
    fill_rate: float | None = None,
    note: str = "",
) -> None:
    """Display concise ML/Baseline ModelCard with provenance and metrics."""
    metrics_bits = []
    if mae is not None:
        metrics_bits.append(f"<span><strong>MAE:</strong> {format_number(mae, 3)}</span>")
    if rmse is not None:
        metrics_bits.append(f"<span><strong>RMSE:</strong> {format_number(rmse, 3)}</span>")
    if wape is not None:
        metrics_bits.append(f"<span><strong>WAPE:</strong> {format_number(wape * 100, 2)}%</span>")
    if cost is not None:
        metrics_bits.append(f"<span><strong>Cost:</strong> {format_number(cost, 1)} EUR</span>")
    if fill_rate is not None:
        metrics_bits.append(f"<span><strong>Fill:</strong> {format_number(fill_rate * 100, 2)}%</span>")

    card_flex = (
        "min-height:178px;display:flex;flex-direction:column;justify-content:space-between;"
        if metrics_bits
        else ""
    )
    metrics_html = (
        f'<div style="display:flex;flex-wrap:wrap;gap:12px;font-size:12px;color:{TEXT_PRIMARY};margin-top:8px;">'
        f"{''.join(metrics_bits)}</div>"
        if metrics_bits
        else ""
    )
    footer_html = (
        f'<div style="font-size:12px;color:{TEXT_SECONDARY};margin-top:8px;">{html.escape(note)}</div>'
        if note
        else ('<div style="font-size:12px;margin-top:6px;">&nbsp;</div>' if metrics_bits else "")
    )

    st.html(
        f"""
        <div class="vn2-card" style="background:{CARD_SURFACE};border:1px solid {BORDER};border-left:4px solid {PRIMARY};
                    {card_flex}">
            <div>
                <div class="vn2-title-row">
                    <span style="font-size:14px;font-weight:700;color:{TEXT_PRIMARY};">{html.escape(name)}</span>
                    <div>{pill_html(family, "primary")} {pill_html(version_scope, "neutral")}</div>
                </div>
                <div style="font-size:12px;color:{TEXT_SECONDARY};margin-top:4px;">
                    Cutoff: {html.escape(str(cutoff or 'Thuật toán tuần tự'))}
                </div>
            </div>
            {metrics_html}
            {footer_html}
        </div>
        """
    )


def decision_flow_panel(summary_df: pd.DataFrame, meta: dict, origin: str) -> None:
    """Visual Inventory Decision Flow tailored to the exact selected policy formula."""
    on_hand = int(summary_df["on_hand"].sum())
    pipeline = int(summary_df["pipeline"].sum())
    inv_pos = int(summary_df["inventory_position"].sum())
    f1 = float(summary_df["forecast_h1"].sum())
    f2 = float(summary_df["forecast_h2"].sum())
    f3 = float(summary_df["forecast_h3"].sum())
    projected = float(summary_df["projected_before_receipt"].sum())
    target = float(summary_df["target_inventory"].sum())
    orders = int(summary_df["Orders"].sum())
    policy_name = meta["policy_name"]
    formula_txt = str(summary_df["policy_formula_vi"].iloc[0])
    uses_projected = policy_name in {"projected", "quantile"}
    base_label = "Tồn dự kiến (H3)" if uses_projected else "Inventory Position"
    base_val = format_number(projected, 1) if uses_projected else format_int(inv_pos)

    st.html(
        f"""
        <div class="vn2-card" style="background:{CARD_SURFACE};border:1px solid {BORDER};">
            <div class="vn2-title-row" style="margin-bottom:10px;">
                <span style="font-size:14px;font-weight:700;color:{TEXT_PRIMARY};">
                    Luồng ra quyết định bổ sung tồn kho (Inventory Decision Flow)
                </span>
                {pill_html(f"{meta['experiment_id']} · Policy: {policy_name}", "primary")}
            </div>
            <div class="vn2-flow-grid">
                <div class="vn2-flow-step">
                    <div class="step-kicker">1. Tồn kho & Pipeline</div>
                    <div class="step-val">{format_int(on_hand)} + {format_int(pipeline)} = {format_int(inv_pos)} đv</div>
                    <div class="step-sub">On-hand + Đang vận chuyển → Inventory Position tại {html.escape(origin)}</div>
                </div>
                <div class="vn2-flow-step">
                    <div class="step-kicker">2. Dự báo H1–H3 & Chiếu tồn</div>
                    <div class="step-val">{format_number(f1,1)} / {format_number(f2,1)} / {format_number(f3,1)}</div>
                    <div class="step-sub">Tồn dự kiến trước nhận mới (H3): <strong>{format_number(projected, 1)}&nbsp;đv</strong></div>
                </div>
                <div class="vn2-flow-step">
                    <div class="step-kicker">3. Công thức Policy ({html.escape(policy_name)})</div>
                    <div class="step-val">Mục tiêu {format_number(target, 1)} · Cơ sở {base_val}</div>
                    <div class="step-sub">{html.escape(formula_txt)}</div>
                </div>
                <div class="vn2-flow-step" style="border-left-color:#059669;">
                    <div class="step-kicker">4. Đề xuất đặt hàng (Nguyên)</div>
                    <div class="step-val" style="color:#059669;">{format_int(orders)} đv</div>
                    <div class="step-sub">Tính từng cặp Store–Product trước khi tổng hợp · Nhận sau 2 tuần</div>
                </div>
            </div>
        </div>
        """
    )


def recommendation_card(row: pd.Series) -> None:
    """Highlight card for a selected SKU decision."""
    risk = str(row.get("risk_level", "Stable"))
    rule_meta = RISK_LEVEL_RULES.get(risk, RISK_LEVEL_RULES["Stable"])
    tone = rule_meta["tone"]
    st.html(
        f"""
        <div class="vn2-card" style="background:{CARD_SURFACE};border:1px solid {BORDER};">
            <div class="vn2-title-row">
                <span style="font-size:15px;font-weight:700;color:{TEXT_PRIMARY};">
                    Cửa hàng {int(row['store_id'])} · Sản phẩm {int(row['product_id'])}
                </span>
                <div>
                    {pill_html(f"Ưu tiên #{int(row['priority'])}", "primary")}
                    {pill_html(risk, tone)}
                </div>
            </div>
            <div style="font-size:13px;color:{TEXT_PRIMARY};margin-top:8px;">
                <strong>Đề xuất đặt:</strong>
                <span style="font-size:18px;font-weight:700;color:#2563EB;">{int(row['Orders']):,} đv</span>
                · Dự kiến nhận đầu tuần <strong>{html.escape(str(row['arrival_week']))}</strong>
            </div>
            <div style="font-size:12px;color:{TEXT_SECONDARY};margin-top:6px;">
                <strong>Giải thích quyết định:</strong> {html.escape(str(row['reason_vi']))}
            </div>
        </div>
        """
    )


def decision_trace_panel(row: pd.Series, meta: dict) -> None:
    """Detailed formula substitution and risk disclosure for one SKU."""
    params = json.loads(meta["parameters_json"])
    policy = meta["policy_name"]
    if policy == "official":
        subst = (
            f"Target seasonal MA13 (4 tuần) = {row['target_inventory']:.2f} đv; "
            f"Inventory Position = {int(row['on_hand'])} + {int(row['pipeline'])} = {int(row['inventory_position'])} đv; "
            f"Order = round(max({row['target_inventory']:.2f} − {int(row['inventory_position'])}, 0)) = {int(row['Orders'])} đv."
        )
    elif policy == "fixed_wos":
        cov = float(params.get("coverage", 4.0))
        subst = (
            f"Target = {cov:g} × {row['forecast_h1']:.2f} = {row['target_inventory']:.2f} đv; "
            f"Base (IP) = {int(row['inventory_position'])} đv; "
            f"Order = ceil(max({row['target_inventory']:.2f} − {int(row['inventory_position'])}, 0)) = {int(row['Orders'])} đv."
        )
    elif policy in {"order_up_to", "safety_stock"}:
        subst = (
            f"H1..H3 = {row['forecast_h1']:.2f}, {row['forecast_h2']:.2f}, {row['forecast_h3']:.2f}; "
            f"Target = {row['target_inventory']:.2f} đv; Base (IP) = {int(row['inventory_position'])} đv; "
            f"Order = ceil(max({row['target_inventory']:.2f} − {int(row['inventory_position'])}, 0)) = {int(row['Orders'])} đv."
        )
    else:
        subst = (
            f"Target ({policy}) = {row['target_inventory']:.2f} đv; "
            f"Base (Tồn dự kiến trước hàng mới H3) = {row['projected_before_receipt']:.2f} đv; "
            f"Order = ceil(max({row['target_inventory']:.2f} − {row['projected_before_receipt']:.2f}, 0)) = {int(row['Orders'])} đv."
        )

    risk = str(row.get("risk_level", "Stable"))
    rule_meta = RISK_LEVEL_RULES.get(risk, RISK_LEVEL_RULES["Stable"])
    with st.container(border=True):
        st.markdown("**Chi tiết phép tính & Thay số vào công thức**")
        st.code(str(row["policy_formula_vi"]), language="text")
        st.write(subst)
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Tồn tại origin", f"{int(row['on_hand'])} đv", border=True)
        c2.metric("Đang vận chuyển", f"{int(row['pipeline'])} đv", border=True)
        c3.metric("Lost dự kiến (H1–H2)", f"{row['projected_lead_lost']:.2f} đv", border=True)
        c4.metric("Thiếu hụt H3 sau đơn", f"{row['shortage_risk_units']:.2f} đv", border=True)
        st.caption(
            f"Phân loại rủi ro heuristic ({risk}): {rule_meta['description']} "
            "(Tính hoàn toàn từ trạng thái và dự báo tại origin; không dùng doanh số tương lai đã xảy ra)."
        )
