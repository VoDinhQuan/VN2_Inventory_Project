"""TRANG 03 — DATA QUALITY CENTER: Governance checks, zero vs stockout, and provenance."""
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
from dashboard.styles.tokens import ACTUAL_NAVY, FORECAST_BLUE, IMPROVEMENT_GREEN, RISK_AMBER

stamp, scope = context()
frame = data.observations_scoped(stamp, scope, include_test=False)
if frame.empty:
    empty_state("Không có lịch sử trong bộ lọc", "Chọn khoảng tuần trước hoặc bằng Week 0 (2024-04-08).")
    st.stop()

audit_summary = data.read_json_artifact("reports/data_audit/summary.json") or {}
checks_dict = audit_summary.get("checks", {})
all_audit_pass = bool(checks_dict) and all(checks_dict.values())

missing_sales = int(frame["units"].isna().sum())
missing_flags = int(frame["in_stock"].isna().sum())
dup_keys = int(frame.duplicated(["store_id", "product_id", "week_start"]).sum())
invalid_neg = int(frame["units"].lt(0).sum())
zero_sales = int(frame["units"].eq(0).sum())
stockout_flags = int(frame["in_stock"].eq(0).sum())

k1, k2, k3 = st.columns(3)
with k1:
    metric("Tổng quan sát lịch sử", len(frame), "dòng", decimals=0, icon=":material/dataset:")
with k2:
    metric("Thiếu sales / stock flag", missing_sales + missing_flags, "ô", decimals=0, delta=f"Sales: {missing_sales} · Flag: {missing_flags}", delta_color="off", delta_arrow="off", icon=":material/rule:")
with k3:
    metric("Trùng khóa / Giá trị âm", dup_keys + invalid_neg, "lỗi", decimals=0, delta=f"Trùng: {dup_keys} · Âm: {invalid_neg}", delta_color="off", delta_arrow="off", icon=":material/gpp_good:")

k4, k5, k6 = st.columns(3)
with k4:
    metric("Quan sát doanh số = 0", zero_sales, "dòng", decimals=0, delta=f"{zero_sales / len(frame) * 100:.2f}% tổng quan sát", delta_color="off", delta_arrow="off", icon=":material/exposure_zero:")
with k5:
    metric("Cờ In Stock = False", stockout_flags, "dòng", decimals=0, delta=f"{stockout_flags / len(frame) * 100:.2f}% (nghi ngờ censoring)", delta_color="off", delta_arrow="off", icon=":material/inventory:")
with k6:
    st.metric(
        "Trạng thái kiểm định Phase 1",
        "Đạt 11/11 checks" if all_audit_pass else "Cần kiểm tra",
        delta="Không tự gán điểm chất lượng",
        delta_color="off",
        delta_arrow="off",
        help="Không bịa Data Quality Score khi chưa có công thức trọng số chuẩn hóa.",
        icon=":material/fact_check:",
        border=True,
        height="stretch",
    )

# Charts: Stockout vs Zero Sales & Zero Distribution across SKUs
contingency = frame.assign(
    sales_state=frame["units"].map(lambda x: "Thiếu" if pd.isna(x) else "Bằng 0" if x == 0 else "Dương"),
    stock_state=frame["in_stock"].map({0: "False — hết hàng", 1: "True — còn hàng"}).fillna("Unknown"),
)
cross = contingency.groupby(["stock_state", "sales_state"], as_index=False).size().rename(columns={"size": "count"})

col_c, col_z = st.columns(2)
with col_c:
    fig_cross = go.Figure()
    for state, color in [("Bằng 0", ACTUAL_NAVY), ("Dương", IMPROVEMENT_GREEN), ("Thiếu", RISK_AMBER)]:
        sub = cross.loc[cross["sales_state"].eq(state)]
        if not sub.empty:
            fig_cross.add_bar(x=sub["stock_state"], y=sub["count"], name=f"Sales: {state}", marker_color=color)
    fig_cross.update_layout(barmode="stack")
    zero_in_stock_true = int((frame["units"].eq(0) & frame["in_stock"].eq(1)).sum())
    render_chart(
        fig_cross,
        "Đối chiếu Zero sales và Stockout flag (Không đồng nghĩa)",
        "quality_cross",
        subtitle=f"{zero_in_stock_true:,} ô sales=0 vẫn có cờ còn hàng (True) trong phạm vi đang lọc; không được gán hết thành stockout.",
        x_title="Trạng thái cờ In Stock",
        y_title="Số quan sát",
        height=360,
    )

with col_z:
    sku_q = (
        frame.groupby(["store_id", "product_id"], as_index=False)
        .agg(zero_pct=("units", lambda s: float(s.eq(0).mean() * 100.0)), false_pct=("in_stock", lambda s: float(s.eq(0).mean() * 100.0)))
    )
    fig_zd = go.Figure()
    fig_zd.add_histogram(x=sku_q["zero_pct"], nbinsx=25, name="% Tuần Sales=0", marker_color=FORECAST_BLUE, opacity=0.8)
    fig_zd.add_histogram(x=sku_q["false_pct"], nbinsx=25, name="% Tuần In Stock=False", marker_color=RISK_AMBER, opacity=0.65)
    fig_zd.update_layout(barmode="overlay")
    render_chart(
        fig_zd,
        "Phân bố tỷ lệ Zero sales và tỷ lệ Stockout flag theo SKU",
        "quality_zero_dist",
        subtitle="So sánh phân phối tỷ lệ tuần bán bằng 0 và tuần hết hàng qua các cặp Store–Product.",
        x_title="Tỷ lệ (%) trong khoảng tuần lọc",
        y_title="Số cặp Store–Product",
        height=360,
    )

# Governance Tabs: Validation Rules, Checksum & Provenance, Data Dictionary
tab_val, tab_prov, tab_dict = st.tabs(
    ["Quy tắc Validation & Tính toàn vẹn", "Nguồn dữ liệu & Kiểm tra Checksum", "Từ điển dữ liệu (Data Dictionary)"],
    on_change="rerun",
)

if tab_val.open:
    with tab_val:
        val_rows = [
            {"Quy tắc": "Kiểm tra khóa duy nhất & thứ tự template", "Phạm vi": "13 CSV gốc (599 cặp)", "Vi phạm": 0 if checks_dict.get("all_key_orders_match") else 1, "Trạng thái": "PASS" if checks_dict.get("all_key_orders_match") else "FAIL", "Ảnh hưởng": "Chặn lệch cặp Store–Product khi nộp đơn", "Nguồn bằng chứng": "reports/data_audit/key_consistency.csv"},
            {"Quy tắc": "Tính nhất quán phần chồng lấn snapshot Week 1–8", "Phạm vi": "8 cặp snapshot liên tiếp", "Vi phạm": 0 if checks_dict.get("snapshot_history_consistent") else 1, "Trạng thái": "PASS" if checks_dict.get("snapshot_history_consistent") else "FAIL", "Ảnh hưởng": "Bảo đảm lịch sử bất biến qua các tuần", "Nguồn bằng chứng": "reports/data_audit/snapshot_consistency.csv"},
            {"Quy tắc": "Tính nhất quán phân cấp Master (10 quan hệ)", "Phạm vi": "Product → Dept → Store", "Vi phạm": 0 if checks_dict.get("hierarchies_consistent") else 1, "Trạng thái": "PASS" if checks_dict.get("hierarchies_consistent") else "FAIL", "Ảnh hưởng": "Tránh xung đột mã nhóm hàng", "Nguồn bằng chứng": "reports/data_audit/hierarchy_consistency.csv"},
            {"Quy tắc": "Domain doanh số không âm, nguyên & không missing", "Phạm vi": "Bộ lọc hiện tại", "Vi phạm": missing_sales + invalid_neg, "Trạng thái": "PASS" if (missing_sales + invalid_neg) == 0 else "WARNING", "Ảnh hưởng": "Bảo toàn độ chính xác đơn vị mô phỏng", "Nguồn bằng chứng": "SQLite WeeklySales STRICT checks"},
            {"Quy tắc": "Cắt In Stock theo as-of-date", "Phạm vi": "Lịch sử ≤ 2024-04-08", "Vi phạm": 0 if checks_dict.get("historical_cutoff_valid") else 1, "Trạng thái": "PASS" if checks_dict.get("historical_cutoff_valid") else "FAIL", "Ảnh hưởng": "Chống rò rỉ cờ tương lai vào mô hình", "Nguồn bằng chứng": "reports/data_audit/summary.json"},
        ]
        data_table(
            pd.DataFrame(val_rows),
            "Bảng kiểm tra quy tắc Data Governance",
            LABELS,
            key="quality_rules_table",
        )
        inv = data.csv("reports/data_audit/file_inventory.csv")
        if not inv.empty:
            inv_disp = inv[["file", "kind", "rows", "columns", "weeks", "missing_cells", "duplicate_keys", "negative_cells", "scope"]].copy()
            inv_disp["negative_cells"] = inv_disp["negative_cells"].map(
                lambda v: "N/A (flag bool)" if pd.isna(v) else str(int(v))
            )
            data_table(
                inv_disp,
                "Ma trận kiểm tra 13 tệp CSV gốc (Missing / Duplicate / Invalid = 0)",
                {**LABELS, "file": "Tệp nguồn", "kind": "Loại", "rows": "Số dòng", "columns": "Số cột", "weeks": "Số tuần", "missing_cells": "Ô thiếu", "duplicate_keys": "Trùng khóa", "negative_cells": "Giá trị âm"},
                key="quality_file_matrix",
            )

with tab_prov:
    st.caption("Kiểm tra SHA-256 của toàn bộ tệp nguồn/model/artifact đã đăng ký trong database so với ổ đĩa thực tế.")
    if st.button("Kiểm tra checksum nguồn và artifacts", key="validate_sources", icon=":material/verified_user:"):
        with st.spinner("Đang kiểm tra các checksum đã lưu…"):
            st.session_state["source_validation"] = (stamp, data.source_checks(stamp))
    if "source_validation" in st.session_state and st.session_state.source_validation[0] == stamp:
        checks = st.session_state.source_validation[1]
        if checks["SHA-256 đúng"].all():
            st.success(f"Tất cả {len(checks)} checksum khớp registry.")
        else:
            st.error("Có tệp nguồn/artifact không khớp. Không dùng chúng để ra quyết định mới.")
        data_table(checks, "Kết quả kiểm tra checksum toàn snapshot", LABELS, key="quality_checksum_table", searchable=True)

if tab_dict.open:
    with tab_dict:
        dict_rows = pd.DataFrame(
            [
                {"Cột": "Store, Product", "Kiểu chuẩn hóa": "Int64", "Ý nghĩa nghiệp vụ": "Khóa cặp cửa hàng – sản phẩm ẩn danh (599 cặp thực tế)"},
                {"Cột": "week_start", "Kiểu chuẩn hóa": "TEXT (YYYY-MM-DD, Thứ Hai)", "Ý nghĩa nghiệp vụ": "Ngày bắt đầu tuần kinh doanh; phân biệt rõ historical và official_test"},
                {"Cột": "units", "Kiểu chuẩn hóa": "INTEGER >= 0 (Nullable)", "Ý nghĩa nghiệp vụ": "Doanh số quan sát (đầu vào mô phỏng VN2); 0 khác missing"},
                {"Cột": "in_stock", "Kiểu chuẩn hóa": "INTEGER IN (0,1) (Nullable)", "Ý nghĩa nghiệp vụ": "Cờ còn hàng cuối tuần; False chỉ nghi ngờ censoring, không đo lượng cầu mất"},
                {"Cột": "ProductGroup..Format", "Kiểu chuẩn hóa": "INTEGER", "Ý nghĩa nghiệp vụ": "Phân cấp sản phẩm & định dạng cửa hàng tĩnh từ Week 0 - Master.csv"},
            ]
        )
        data_table(dict_rows, "Từ điển dữ liệu cốt lõi VN2", LABELS, key="quality_dict_core")

methodology_info(
    "Nguyên tắc quản trị dữ liệu VN2",
    [
        "Không tự ý điền khuyết (impute), xóa outlier hay quy mọi tuần sales=0 thành stockout.",
        "In Stock=False không cho phép xác định trực tiếp độ lớn nhu cầu tiềm ẩn bị mất.",
    ],
)
