"""Shared compatibility layer & enterprise helpers for all 12 views."""
import pandas as pd
import streamlit as st
from dashboard.components.charts import bar_chart, line_chart, render_chart
from dashboard.components.filters import POLICIES, render_global_filter_bar
from dashboard.components.metrics import format_number, metric_card
from dashboard.components.tables import data_table
from dashboard.services import data
from dashboard.styles.tokens import NAVY, PALETTE

LABELS: dict[str, str] = {
    "store_id": "Cửa hàng",
    "product_id": "Sản phẩm",
    "week_start": "Tuần",
    "units": "Doanh số quan sát (đv)",
    "MAE": "MAE (đv)",
    "RMSE": "RMSE (đv)",
    "Bias": "Bias (đv)",
    "WAPE": "WAPE (tỷ lệ)",
    "MASE": "MASE",
    "n": "Số dự báo hợp lệ",
    "n_forecast": "Số dự báo hợp lệ",
    "Date": "Tuần",
    "Holding Cost": "Lưu kho (EUR)",
    "Shortage Cost": "Thiếu hàng (EUR)",
    "policy": "Chính sách",
    "lead_time": "Lead time (tuần)",
    "holding_cost_rate": "Mức lưu kho",
    "shortage_cost_rate": "Mức thiếu hàng",
    "holding_rate": "Holding (EUR/đv-tuần)",
    "shortage_rate": "Shortage (EUR/đv lost)",
    "stock_state": "Trạng thái cờ kho",
    "sales_state": "Trạng thái doanh số",
    "store_format": "Định dạng cửa hàng",
    "product_group": "Nhóm sản phẩm",
    "division": "Division (mã)",
    "department": "Department (mã)",
    "department_group": "Nhóm department",
    "in_stock": "Cờ còn hàng",
    "split": "Phân vùng",
    "experiment_id": "Thực nghiệm",
    "model_name": "Mô hình",
    "policy_name": "Chính sách",
    "total_cost": "Tổng chi phí (EUR)",
    "holding_cost": "Lưu kho (EUR)",
    "shortage_cost": "Thiếu hàng (EUR)",
    "fill_rate": "Fill rate (tỷ lệ)",
    "lost_sales": "Mất bán hàng (đv)",
    "cost_reduction": "Giảm chi phí (tỷ lệ)",
    "average_inventory": "Tồn bình quân (đv/SKU-tuần)",
    "forecast_origin": "Tuần biết gần nhất",
    "decision_week": "Tuần ra quyết định",
    "target_week": "Tuần đích",
    "prediction": "Dự báo (đv)",
    "actual": "Doanh số thực tế (đv)",
    "horizon": "Horizon",
    "quantile": "Phân vị",
    "end_inventory": "Tồn cuối (đv)",
    "orders": "Đơn đặt (đv)",
    "receipts": "Nhận hàng (đv)",
    "served": "Đã phục vụ (đv)",
    "demand": "Nhu cầu mô phỏng (đv)",
    "on_hand": "Tồn tại origin (đv)",
    "pipeline": "Đang vận chuyển (đv)",
    "inventory_position": "Inventory position (đv)",
    "forecast_h1": "Dự báo H1",
    "forecast_h2": "Dự báo H2",
    "forecast_h3": "Dự báo H3",
    "projected_before_receipt": "Tồn dự kiến trước hàng mới (đv)",
    "projected_lead_lost": "Mất bán dự kiến qua lead time (đv)",
    "target_inventory": "Tồn mục tiêu (đv)",
    "inventory_base": "Tồn cơ sở (đv)",
    "Orders": "Đề xuất đặt (đv)",
    "reason_vi": "Giải thích",
    "shortage_risk_units": "Thiếu hụt dự kiến H3 (đv)",
    "arrival_week": "Tuần nhận hàng",
    "demand_segment": "Nhóm nhu cầu",
    "total_sales": "Sản lượng (đv)",
    "zero_ratio": "Tỷ lệ zero",
    "abc_segment": "ABC sản lượng",
    "xyz_segment": "XYZ",
    "adi": "ADI (tuần/lần)",
    "cv2_positive": "CV² dương",
    "feature": "Đặc trưng",
    "importance": "Độ quan trọng",
    "mean_abs_shap": "SHAP tuyệt đối trung bình",
    "coverage": "Coverage (tuần)",
    "safety_factor": "Hệ số an toàn",
    "terminal_pipeline": "Pipeline cuối kỳ (đv)",
    "priority": "Ưu tiên",
    "risk_level": "Mức rủi ro",
    "volume_share": "Tỷ trọng sản lượng",
    "mean_sales": "TB doanh số (đv/tuần)",
    "std_sales": "Độ lệch chuẩn",
    "max_zero_run": "Chuỗi 0 dài nhất (tuần)",
    "Store": "Cửa hàng",
    "Product": "Sản phẩm",
    "experiment": "Thực nghiệm",
    "benchmark_cost": "Chi phí EXP01 (EUR)",
    "cost_difference": "Chênh lệch vs EXP01 (EUR)",
    "scope": "Phạm vi",
}


def number(value: float, decimals: int = 1) -> str:
    return format_number(value, decimals)


def metric(label: str, value: float, unit: str = "", help: str = "", decimals: int = 1, **kwargs) -> None:
    metric_card(label, value, unit, help=help, decimals=decimals, **kwargs)


def table(frame: pd.DataFrame, title: str, limit: int = 600, **kwargs) -> None:
    data_table(frame, title, LABELS, limit=limit, **kwargs)


def chart(fig, title: str, key: str, **kwargs) -> None:
    render_chart(fig, title, key, **kwargs)


def line(frame: pd.DataFrame, x: str, y: str | list[str], title: str, key: str, **kwargs) -> None:
    line_chart(frame, x, y, title, key, LABELS, **kwargs)


def bar(frame: pd.DataFrame, x: str, y: str, title: str, key: str, **kwargs) -> None:
    bar_chart(frame, x, y, title, key, LABELS, **kwargs)


def filters(stamp: data.Revision) -> dict:
    return render_global_filter_bar(stamp)


def context() -> tuple[data.Revision, dict]:
    return st.session_state["db_revision"], st.session_state["scope"]


def scope_summary_text(stamp: data.Revision, scope: dict) -> str:
    matched = data.scoped_pairs(stamp, scope)
    return (
        f"{matched.store_id.nunique()} cửa hàng · {matched.product_id.nunique()} sản phẩm · "
        f"{len(matched)} cặp Store–Product · {scope['start']} → {scope['end']}"
    )


def score_caption(stamp: data.Revision, scope: dict) -> None:
    meta = data.run(stamp, scope["run_id"])
    st.caption(
        f"Nguồn: {meta['experiment_id']} · Kết quả mô phỏng đã lưu · Score {meta['score_start']} → {meta['score_end']} "
        f"(giao với bộ lọc ngày). Setup Week 1–2 (913,8 EUR) tính riêng; không phải dữ liệu thời gian thực."
    )


def origin_picker(stamp: data.Revision, scope: dict, key: str, *, decision: bool = False) -> str:
    frame = data.forecasts(stamp, scope["run_id"])
    if decision:
        weeks = frame.forecast_origin + pd.Timedelta(weeks=1)
        frame = frame.loc[weeks.between(pd.Timestamp(scope["start"]), pd.Timestamp(scope["end"]))]
    else:
        frame = data.select(frame, scope, "target_week")
    origins = sorted(frame.forecast_origin.dt.strftime("%Y-%m-%d").unique().tolist())
    if not origins:
        st.info("Không có forecast origin được lưu.")
        st.stop()
    return st.selectbox("Forecast origin — tuần gần nhất đã biết", origins, key=key)


__all__ = [
    "LABELS",
    "NAVY",
    "PALETTE",
    "POLICIES",
    "bar",
    "chart",
    "context",
    "filters",
    "line",
    "metric",
    "number",
    "origin_picker",
    "scope_summary_text",
    "score_caption",
    "table",
]
