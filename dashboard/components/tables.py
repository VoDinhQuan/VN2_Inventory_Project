"""Enterprise DataTable component using Streamlit column_config and optional Styler."""
from typing import Any
import pandas as pd
import streamlit as st
from dashboard.components.states import empty_state
from dashboard.styles.tokens import DANGER_SOFT, SUCCESS_SOFT, WARNING_SOFT


def _default_column_config(
    frame: pd.DataFrame,
    labels: dict[str, str],
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    config: dict[str, Any] = {}
    pinned_keys = {"experiment_id", "store_id", "product_id", "model_name", "priority", "feature"}
    for col in frame.columns:
        label = labels.get(col, col)
        pinned = col in pinned_keys
        if col in {"total_cost", "holding_cost", "shortage_cost", "Holding Cost", "Shortage Cost", "score", "setup", "benchmark_cost", "cost_difference"}:
            config[col] = st.column_config.NumberColumn(label, format="%.1f €", pinned=pinned)
        elif col in {"fill_rate"}:
            config[col] = st.column_config.ProgressColumn(
                label,
                min_value=0.0,
                max_value=1.0,
                format="percent",
                color="green",
                help="Tổng served / tổng demand mô phỏng (demand-weighted).",
            )
        elif col in {"zero_ratio", "volume_share", "stockout_rate"}:
            config[col] = st.column_config.ProgressColumn(
                label,
                min_value=0.0,
                max_value=1.0,
                format="percent",
                color="blue",
            )
        elif col in {"cost_reduction"}:
            config[col] = st.column_config.NumberColumn(
                label,
                format="percent",
                help="1 − cost / benchmark cost trên cùng phạm vi. Dương là tiết kiệm hơn EXP01.",
            )
        elif col in {"WAPE"}:
            config[col] = st.column_config.NumberColumn(label, format="percent")
        elif col in {"Orders", "orders", "on_hand", "pipeline", "inventory_position", "lost_sales", "served", "demand", "end_inventory", "receipts", "start_inventory", "total_sales", "units", "priority", "horizon", "store_id", "product_id", "Store", "Product", "total_orders_weeks1_6", "terminal_pipeline", "n", "n_forecast", "decision_count", "n_pairs", "expected_pairs"}:
            config[col] = st.column_config.NumberColumn(label, format="%d", pinned=pinned)
        elif col in {"MAE", "RMSE", "Bias", "MASE", "average_inventory", "forecast_h1", "forecast_h2", "forecast_h3", "projected_before_receipt", "projected_lead_lost", "target_inventory", "inventory_base", "shortage_risk_units", "prediction", "adi", "cv2_positive", "importance", "mean_abs_shap", "forecast_next", "forecast_error", "decision_runtime_s"}:
            config[col] = st.column_config.NumberColumn(label, format="%.2f")
        elif col in {"week_start", "target_week", "forecast_origin", "arrival_week", "decision_week", "Date", "fit_cutoff"}:
            config[col] = st.column_config.TextColumn(label)
        elif col in {"risk_level", "demand_segment", "abc_segment", "xyz_segment", "experiment_id", "model_name", "policy_name"}:
            config[col] = st.column_config.TextColumn(label, pinned=pinned)
        else:
            config[col] = st.column_config.TextColumn(label, pinned=pinned)
    if extra:
        config.update(extra)
    return config


def _risk_cell_style(val: Any) -> str:
    if val == "Critical":
        return f"background-color: {DANGER_SOFT}; color: #991B1B; font-weight: 700;"
    if val == "High Risk":
        return f"background-color: {WARNING_SOFT}; color: #92400E; font-weight: 700;"
    if val == "Stable":
        return f"background-color: {SUCCESS_SOFT}; color: #065F46; font-weight: 600;"
    if val == "Excess Stock":
        return "background-color: #F1F5F9; color: #334155; font-weight: 600;"
    if val == "Medium Risk":
        return "background-color: #EFF6FF; color: #1E40AF; font-weight: 600;"
    return ""


def _delta_cell_style(val: Any) -> str:
    try:
        num = float(val)
    except (TypeError, ValueError):
        return ""
    if pd.isna(num) or num == 0:
        return ""
    if num > 0:
        return f"background-color: {SUCCESS_SOFT}; color: #065F46; font-weight: 600;"
    return f"background-color: {DANGER_SOFT}; color: #991B1B; font-weight: 600;"


def data_table(
    frame: pd.DataFrame,
    title: str,
    labels: dict[str, str],
    *,
    limit: int = 600,
    key: str | None = None,
    searchable: bool = False,
    export_filename: str | None = None,
    column_config: dict[str, Any] | None = None,
    highlight_risk: bool = False,
    highlight_reduction: bool = False,
    height: int | str = "auto",
    on_select: str = "ignore",
    selection_mode: str = "single-row",
    caption: str | None = None,
    status_styles: dict[str, str] | None = None,
    best_directions: dict[str, str] | None = None,
) -> Any:
    """Render an enterprise DataFrame with column formatting, optional search, and CSV export."""
    if frame.empty:
        empty_state(title, "Không có dữ liệu phù hợp với bộ lọc hiện tại.", action_hint="Mở rộng khoảng ngày hoặc đặt lại bộ lọc.")
        return None

    work = frame.copy()
    if searchable and key:
        q = st.text_input(
            f"Tìm kiếm trong {title}",
            key=f"{key}_search",
            placeholder="Nhập mã cửa hàng, sản phẩm, thực nghiệm hoặc từ khóa…",
            label_visibility="collapsed",
        )
        if q.strip():
            token = q.strip().lower()
            mask = work.astype(str).apply(lambda s: s.str.lower().str.contains(token, regex=False)).any(axis=1)
            work = work.loc[mask]
            if work.empty:
                empty_state(title, f"Không tìm thấy dòng khớp '{q}'.")
                return None

    display = work.head(limit).copy()
    for col in display.columns:
        if pd.api.types.is_datetime64_any_dtype(display[col]):
            display[col] = display[col].dt.strftime("%d/%m/%Y")

    col_cfg = _default_column_config(display, labels, column_config)

    data_input: Any = display
    if highlight_risk or highlight_reduction or best_directions or (status_styles is not None and 'status' in display.columns):
        styler = display.style
        if highlight_risk and "risk_level" in display.columns:
            styler = styler.map(_risk_cell_style, subset=["risk_level"])
        if highlight_reduction and "cost_reduction" in display.columns:
            styler = styler.map(_delta_cell_style, subset=["cost_reduction"])
        if status_styles is not None and 'status' in display.columns:
            styler = styler.map(lambda value:status_styles.get(str(value),''),subset=['status'])
        for column, direction in (best_directions or {}).items():
            if column not in display or direction not in {'min', 'max'}:
                raise ValueError('Tiêu chí highlight bảng không hợp lệ.')
            props = 'background-color:#ECFDF5;color:#065F46;font-weight:600'
            if direction == 'min':
                styler = styler.highlight_min(subset=[column], props=props)
            else:
                styler = styler.highlight_max(subset=[column], props=props)
        data_input = styler

    kwargs: dict[str, Any] = {
        "column_config": col_cfg,
        "hide_index": True,
        "width": "stretch",
        "height": height,
        "alt": title,
    }
    if key is not None:
        kwargs["key"] = key
    if on_select != "ignore":
        kwargs["on_select"] = on_select
        kwargs["selection_mode"] = selection_mode

    event = st.dataframe(data_input, **kwargs)

    footer_left, footer_right = st.columns([0.75, 0.25], vertical_alignment="center")
    with footer_left:
        if len(work) > limit:
            st.caption(f"Hiển thị {limit:,} / {len(work):,} dòng khớp bộ lọc. Dùng nút tải CSV để lấy toàn bộ.")
        elif caption:
            st.caption(caption)
    with footer_right:
        if export_filename and key:
            st.download_button(
                "Xuất CSV",
                data=work.to_csv(index=False).encode("utf-8-sig"),
                file_name=export_filename,
                mime="text/csv",
                key=f"{key}_csv",
                icon=":material/download:",
                width="stretch",
            )
    return event
