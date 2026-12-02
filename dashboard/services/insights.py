"""Rule-based Business Insights Engine. All insights are strictly derived from filtered real data."""
from dataclasses import dataclass
from typing import Literal
import numpy as np
import pandas as pd


Tone = Literal["success", "warning", "danger", "info", "neutral"]


@dataclass(frozen=True)
class Insight:
    """Grounded analytical insight with explicit formula/rule and source provenance."""
    title: str
    summary: str
    tone: Tone
    metric_highlight: str
    rule_or_formula: str
    source: str
    scope_label: str


def overview_insights(
    comparison_df: pd.DataFrame,
    selected_run_id: str,
    summary: dict[str, float],
    score_df: pd.DataFrame,
    scope_label: str,
) -> list[Insight]:
    """Generate executive insights on cost, service level, trade-offs, and SKU risk."""
    insights: list[Insight] = []
    if comparison_df.empty or not summary:
        return insights

    best_cost = comparison_df.sort_values("total_cost").iloc[0]
    best_fill = comparison_df.sort_values("fill_rate", ascending=False).iloc[0]
    sel_rows = comparison_df.loc[comparison_df.run_id.eq(selected_run_id)]
    sel = sel_rows.iloc[0] if not sel_rows.empty else best_cost

    # 1. Lowest cost vs Benchmark & trade-off disclosure
    red_pct = (best_cost["cost_reduction"] * 100.0) if pd.notna(best_cost["cost_reduction"]) else np.nan
    best_fill_pct = best_cost["fill_rate"] * 100.0 if pd.notna(best_cost["fill_rate"]) else np.nan
    top_fill_pct = best_fill["fill_rate"] * 100.0 if pd.notna(best_fill["fill_rate"]) else np.nan
    if best_cost["experiment_id"] != best_fill["experiment_id"]:
        fill_gap = top_fill_pct - best_fill_pct
        insights.append(
            Insight(
                title="Đánh đổi Chi phí – Mức độ phục vụ",
                summary=(
                    f"{best_cost['experiment_id']} ({best_cost['model_name']}) có tổng chi phí thấp nhất "
                    f"({best_cost['total_cost']:,.1f} EUR, giảm {red_pct:.2f}% so với EXP01), nhưng Fill rate "
                    f"đạt {best_fill_pct:.2f}%, thấp hơn {fill_gap:.2f} điểm % so với {best_fill['experiment_id']} "
                    f"({top_fill_pct:.2f}%). Không có cấu hình thắng đồng thời mọi chỉ tiêu."
                ),
                tone="info",
                metric_highlight=f"{best_cost['total_cost']:,.1f} EUR vs {best_fill['total_cost']:,.1f} EUR",
                rule_or_formula="argmin(total_cost) đối chiếu argmax(fill_rate) trên cùng SKU & tuần",
                source="SimulationResults · Score window",
                scope_label=scope_label,
            )
        )
    else:
        insights.append(
            Insight(
                title="Cấu hình dẫn đầu phạm vi hiện tại",
                summary=(
                    f"Trong phạm vi lọc đang chọn, {best_cost['experiment_id']} ({best_cost['model_name']}) "
                    f"vừa đạt chi phí thấp nhất ({best_cost['total_cost']:,.1f} EUR) vừa có Fill rate cao nhất "
                    f"({best_fill_pct:.2f}%)."
                ),
                tone="success",
                metric_highlight=f"{best_cost['total_cost']:,.1f} EUR · {best_fill_pct:.2f}%",
                rule_or_formula="argmin(total_cost) == argmax(fill_rate) trong phạm vi con",
                source="SimulationResults · Score window",
                scope_label=scope_label,
            )
        )

    # 2. Cost structure of selected run (Holding vs Shortage share)
    total = summary["total_cost"]
    if total > 0:
        hold_share = summary["holding_cost"] / total * 100.0
        short_share = summary["shortage_cost"] / total * 100.0
        dominant = "chi phí lưu kho (Holding)" if hold_share >= short_share else "chi phí thiếu hàng (Shortage)"
        tone: Tone = "warning" if short_share >= 50.0 else "neutral"
        insights.append(
            Insight(
                title=f"Cấu trúc chi phí thiên về {dominant}",
                summary=(
                    f"Ở cấu hình {sel['experiment_id']} đang chọn, Holding chiếm {hold_share:.1f}% "
                    f"({summary['holding_cost']:,.1f} EUR) và Shortage chiếm {short_share:.1f}% "
                    f"({summary['shortage_cost']:,.1f} EUR, tương ứng {int(summary['lost_sales']):,} đv lost sales)."
                ),
                tone=tone,
                metric_highlight=f"Holding {hold_share:.1f}% / Shortage {short_share:.1f}%",
                rule_or_formula="holding_cost / total_cost và shortage_cost / total_cost",
                source="SimulationResults · Selected run",
                scope_label=scope_label,
            )
        )

    # 3. Concentration of lost sales across SKUs
    if not score_df.empty and score_df["lost_sales"].sum() > 0:
        sku_loss = (
            score_df.groupby(["store_id", "product_id"], as_index=False)["lost_sales"]
            .sum()
            .sort_values("lost_sales", ascending=False)
        )
        total_loss = float(sku_loss["lost_sales"].sum())
        top_n = min(10, len(sku_loss))
        top_share = float(sku_loss.head(top_n)["lost_sales"].sum()) / total_loss * 100.0
        worst = sku_loss.iloc[0]
        insights.append(
            Insight(
                title=f"Tập trung rủi ro thiếu hàng ở nhóm đầu",
                summary=(
                    f"Top {top_n} cặp Store–Product chiếm {top_share:.1f}% tổng lost sales trong phạm vi. "
                    f"Cao nhất là Cửa hàng {int(worst['store_id'])} · Sản phẩm {int(worst['product_id'])} "
                    f"({int(worst['lost_sales']):,} đv)."
                ),
                tone="danger" if top_share >= 40.0 else "warning",
                metric_highlight=f"Top {top_n}: {top_share:.1f}% lost sales",
                rule_or_formula="SUM(lost_sales) theo (store_id, product_id) xếp hạng giảm dần",
                source="SimulationResults · SKU breakdown",
                scope_label=scope_label,
            )
        )

    return insights


def replenishment_insights(
    enriched_df: pd.DataFrame,
    meta: dict,
    origin: str,
) -> list[Insight]:
    """Generate rule-based decision support insights for Smart Replenishment Workbench."""
    if enriched_df.empty:
        return []
    total_skus = len(enriched_df)
    order_skus = int((enriched_df["Orders"] > 0).sum())
    total_order_units = int(enriched_df["Orders"].sum())
    crit_count = int((enriched_df["risk_level"] == "Critical").sum())
    high_count = int((enriched_df["risk_level"] == "High Risk").sum())
    excess_count = int((enriched_df["risk_level"] == "Excess Stock").sum())
    scope_label = f"{meta['experiment_id']} · Origin {origin} · {total_skus} SKUs"

    items = [
        Insight(
            title="Quy mô đợt bổ sung hàng tại Decision Week",
            summary=(
                f"Có {order_skus}/{total_skus} cặp ({order_skus / total_skus * 100:.1f}%) được đề xuất đặt hàng "
                f"với tổng lượng {total_order_units:,} đơn vị (nguyên). Hàng dự kiến cập kho đầu tuần "
                f"{enriched_df['arrival_week'].iloc[0]} (lead time 2 tuần)."
            ),
            tone="primary" if total_order_units > 0 else "neutral",  # type: ignore[arg-type]
            metric_highlight=f"{total_order_units:,} đv · {order_skus} SKUs",
            rule_or_formula="COUNT(Orders > 0) và SUM(Orders) tại origin",
            source="Decision Trace · As-of origin",
            scope_label=scope_label,
        )
    ]

    if crit_count + high_count > 0:
        items.append(
            Insight(
                title="Cảnh báo phân loại rủi ro heuristic trước khi hàng mới về",
                summary=(
                    f"Phát hiện {crit_count} cặp mức Critical (thiếu trong lead time và vẫn thiếu sau đơn tại H3) "
                    f"và {high_count} cặp mức High Risk. Đây là phân loại heuristic từ point forecast, không phải xác suất stockout."
                ),
                tone="danger" if crit_count > 0 else "warning",
                metric_highlight=f"{crit_count} Critical · {high_count} High Risk",
                rule_or_formula="Critical: projected_lead_lost > 0 & shortage_risk_units > 0",
                source="Projection H1–H3 · Heuristic rule",
                scope_label=scope_label,
            )
        )
    else:
        items.append(
            Insight(
                title="Không có cặp thiếu hụt nghiêm trọng theo point projection",
                summary=(
                    f"Không có cặp nào có lost/shortage risk > 0 theo point forecast trong phạm vi lọc; "
                    f"ghi nhận {excess_count} cặp ở ngưỡng Excess Stock (tồn dự kiến cao so với nhu cầu 3 tuần)."
                ),
                tone="success",
                metric_highlight=f"0 Critical/High · {excess_count} Excess",
                rule_or_formula="projected_lead_lost == 0 & shortage_risk_units == 0",
                source="Projection H1–H3 · Heuristic rule",
                scope_label=scope_label,
            )
        )

    if total_order_units > 0:
        top5 = enriched_df.sort_values("Orders", ascending=False).head(5)
        share = float(top5["Orders"].sum()) / total_order_units * 100.0
        lead_sku = top5.iloc[0]
        items.append(
            Insight(
                title="Tập trung đơn hàng đặt mua lớn nhất",
                summary=(
                    f"5 cặp đặt lớn nhất chiếm {share:.1f}% tổng số lượng đặt; đứng đầu là Cửa hàng "
                    f"{int(lead_sku['store_id'])} · Sản phẩm {int(lead_sku['product_id'])} ({int(lead_sku['Orders']):,} đv)."
                ),
                tone="info",
                metric_highlight=f"Top 5: {share:.1f}% tổng đặt",
                rule_or_formula="SUM(top 5 Orders) / SUM(Orders)",
                source="Decision Trace · Ranked by Orders",
                scope_label=scope_label,
            )
        )
    return items


def pareto_frontier(df: pd.DataFrame) -> pd.Series:
    """Identify empirical non-dominated runs minimizing total_cost and maximizing fill_rate."""
    if df.empty:
        return pd.Series(dtype=bool)
    costs = df["total_cost"].to_numpy(dtype=float)
    fills = df["fill_rate"].to_numpy(dtype=float)
    is_pareto = np.ones(len(df), dtype=bool)
    for i in range(len(df)):
        if not np.isfinite(costs[i]) or not np.isfinite(fills[i]):
            is_pareto[i] = False
            continue
        dominated = (
            (costs <= costs[i])
            & (fills >= fills[i])
            & ((costs < costs[i]) | (fills > fills[i]))
        )
        if dominated.any():
            is_pareto[i] = False
    return pd.Series(is_pareto, index=df.index)


def policy_insights(comparison_df: pd.DataFrame, scope_label: str) -> list[Insight]:
    """Generate policy trade-off and empirical Pareto frontier insights."""
    if comparison_df.empty:
        return []
    df = comparison_df.copy()
    df["is_pareto"] = pareto_frontier(df)
    pareto_exps = df.loc[df["is_pareto"]].sort_values("total_cost")
    names = ", ".join(pareto_exps["experiment_id"].tolist())
    low_cost = df.sort_values("total_cost").iloc[0]
    high_fill = df.sort_values("fill_rate", ascending=False).iloc[0]
    return [
        Insight(
            title="Đường biên Pareto thực nghiệm (Empirical Pareto Frontier)",
            summary=(
                f"Trong {len(df)} cấu hình đã thực nghiệm, {len(pareto_exps)} cấu hình nằm trên biên Pareto "
                f"(không bị trội đồng thời về cả chi phí và Fill rate): {names}."
            ),
            tone="info",
            metric_highlight=f"{len(pareto_exps)}/{len(df)} cấu hình không bị trội",
            rule_or_formula="Không tồn tại j mà cost_j <= cost_i & fill_j >= fill_i (ít nhất 1 dấu ngặt)",
            source="Official Test Results · Empirical Pareto",
            scope_label=scope_label,
        ),
        Insight(
            title="Khoảng đánh đổi cực trị giữa các chính sách",
            summary=(
                f"Mục tiêu Chi phí tối thiểu chọn {low_cost['experiment_id']} ({low_cost['total_cost']:,.1f} EUR, "
                f"Fill {low_cost['fill_rate']*100:.2f}%); mục tiêu Dịch vụ tối đa chọn {high_fill['experiment_id']} "
                f"({high_fill['total_cost']:,.1f} EUR, Fill {high_fill['fill_rate']*100:.2f}%)."
            ),
            tone="warning",
            metric_highlight=f"ΔCost {high_fill['total_cost']-low_cost['total_cost']:+,.1f} EUR · ΔFill {(high_fill['fill_rate']-low_cost['fill_rate'])*100:+.2f}%",
            rule_or_formula="So sánh cực trị min(total_cost) với max(fill_rate)",
            source="Official Test Results · Policy comparison",
            scope_label=scope_label,
        ),
    ]


def forecast_insights(
    horizon_df: pd.DataFrame,
    model_name: str,
    scope_label: str,
) -> list[Insight]:
    """Generate insights from horizon-level accuracy and bias for the active scope."""
    if horizon_df.empty:
        return []
    worst_h = horizon_df.sort_values("MAE", ascending=False).iloc[0]
    best_h = horizon_df.sort_values("MAE", ascending=True).iloc[0]
    mean_bias = float(horizon_df["Bias"].mean())
    bias_dir = "dự báo cao hơn thực tế (overforecast)" if mean_bias > 0 else "dự báo thấp hơn thực tế (underforecast)"
    return [
        Insight(
            title="Sai số theo tầm dự báo (Horizon H1–H3)",
            summary=(
                f"Mô hình {model_name} có MAE thấp nhất ở H{int(best_h['horizon'])} ({best_h['MAE']:.3f} đv) "
                f"và cao nhất ở H{int(worst_h['horizon'])} ({worst_h['MAE']:.3f} đv)."
            ),
            tone="info",
            metric_highlight=f"H{int(best_h['horizon'])} {best_h['MAE']:.3f} → H{int(worst_h['horizon'])} {worst_h['MAE']:.3f}",
            rule_or_formula="argmax/argmin MAE theo horizon trong phạm vi lọc",
            source="Forecasts · Actual hậu kiểm",
            scope_label=scope_label,
        ),
        Insight(
            title="Xu hướng lệch dự báo (Bias)",
            summary=(
                f"Bias trung bình = {mean_bias:+.3f} đv/SKU-tuần, phản ánh xu hướng {bias_dir}. "
                f"Lưu ý: doanh số quan sát có thể chịu censoring khi In Stock=False."
            ),
            tone="warning" if abs(mean_bias) > 0.25 else "neutral",
            metric_highlight=f"Bias {mean_bias:+.3f} đv",
            rule_or_formula="Bias = mean(prediction − actual)",
            source="Forecasts · Actual hậu kiểm",
            scope_label=scope_label,
        ),
    ]


def demand_insights(segments_df: pd.DataFrame, scope_label: str) -> list[Insight]:
    """Summarize demand intermittency and Pareto ABC concentration."""
    if segments_df.empty:
        return []
    n = len(segments_df)
    inter_lumpy = int(segments_df["demand_segment"].isin(["Intermittent", "Lumpy"]).sum())
    a_rows = segments_df.loc[segments_df["abc_segment"].eq("A")]
    a_share = float(a_rows["volume_share"].sum() * 100.0) if "volume_share" in a_rows and a_rows["volume_share"].notna().any() else np.nan
    zero_mean = float(segments_df["zero_ratio"].mean() * 100.0)
    return [
        Insight(
            title="Đặc trưng nhu cầu gián đoạn (SBC ADI / CV²)",
            summary=(
                f"{inter_lumpy}/{n} cặp ({inter_lumpy / n * 100:.1f}%) thuộc nhóm Intermittent hoặc Lumpy; "
                f"tỷ lệ tuần sales = 0 trung bình đạt {zero_mean:.1f}%. Không quy mọi tuần 0 thành hết hàng."
            ),
            tone="warning" if (inter_lumpy / n) > 0.5 else "info",
            metric_highlight=f"{inter_lumpy / n * 100:.1f}% Intermittent/Lumpy",
            rule_or_formula="ADI >= 1,32 (Intermittent/Lumpy) theo phân đoạn SBC",
            source="Historical Observations · Descriptive SBC",
            scope_label=scope_label,
        ),
        Insight(
            title="Mức độ tập trung sản lượng ABC",
            summary=(
                f"Nhóm A gồm {len(a_rows)}/{n} chuỗi"
                + (f", đóng góp {a_share:.1f}% sản lượng toàn danh mục tham chiếu." if np.isfinite(a_share) else ".")
                + " Phân hạng ABC dựa trên sản lượng vì VN2 không có giá bán."
            ),
            tone="info",
            metric_highlight=f"Nhóm A: {len(a_rows)} SKUs",
            rule_or_formula="Tích lũy sản lượng <= 80% trên danh mục tham chiếu khoảng ngày",
            source="Historical Observations · Volume ABC",
            scope_label=scope_label,
        ),
    ]
