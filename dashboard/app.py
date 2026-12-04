"""Legacy Enterprise workspace retained for research traceability and regression.

The redesigned six-page Retail Analytics application is graduation_app.py,
also used by run_dashboard.bat. This twelve-page entry is an optional archive.

Run from workspace root:
    .venv\\Scripts\\python.exe -m streamlit run dashboard/app.py --server.address=127.0.0.1
"""
from pathlib import Path
import logging
import sqlite3
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import streamlit as st
from dashboard.components.common import POLICIES, filters
from dashboard.components.layout import page_header
from dashboard.components.states import error_state
from dashboard.services import data
from dashboard.styles.theme import inject_base_styles, pill_html
from dashboard.styles.tokens import SIDEBAR_BORDER, SIDEBAR_MUTED, SIDEBAR_SURFACE, SIDEBAR_TEXT

st.set_page_config(
    page_title="VN2 Intelligence | Retail Planning System",
    page_icon=":material/inventory_2:",
    layout="wide",
    initial_sidebar_state="auto",
)

NAV_GROUPS: list[tuple[str, list[tuple[str, str, str, str]]]] = [
    (
        "WORKSPACE",
        [
            (
                "overview",
                "Tổng quan hệ thống",
                "dashboard",
                "Tổng quan chi phí tồn kho, mức độ phục vụ, xu hướng tuần và nhận định điều hành.",
            ),
        ],
    ),
    (
        "DATA INTELLIGENCE",
        [
            (
                "explore",
                "Khám phá dữ liệu",
                "table_chart",
                "Phân tích dữ liệu bán lẻ lịch sử theo cửa hàng, sản phẩm, phân cấp và Pareto.",
            ),
            (
                "quality",
                "Chất lượng dữ liệu",
                "fact_check",
                "Kiểm tra tính toàn vẹn, giá trị thiếu, zero vs stockout và đối chiếu checksum nguồn.",
            ),
            (
                "demand",
                "Phân tích nhu cầu",
                "analytics",
                "Phân đoạn SBC (ADI/CV²), phân hạng ABC–XYZ, mùa vụ tuần và hồ sơ từng SKU.",
            ),
        ],
    ),
    (
        "FORECASTING",
        [
            (
                "forecast",
                "Dự báo nhu cầu",
                "timeline",
                "Trung tâm dự báo H1–H3, khoảng phân vị, sai số theo horizon và phân tích phần dư.",
            ),
            (
                "compare",
                "So sánh mô hình",
                "compare_arrows",
                "Bảng xếp hạng toàn bộ mô hình Baseline và ML theo độ chính xác và chi phí tồn kho.",
            ),
            (
                "explain",
                "Giải thích mô hình",
                "psychology",
                "Feature importance, Native SHAP (rolling OOF), siêu tham số và giới hạn mô hình.",
            ),
        ],
    ),
    (
        "INVENTORY PLANNING",
        [
            (
                "inventory",
                "Quản lý tồn kho",
                "inventory_2",
                "Trung tâm điều hành tồn kho mô phỏng: on-hand, pipeline đang về, lost sales và rủi ro SKU.",
            ),
            (
                "orders",
                "Đề xuất đặt hàng",
                "shopping_cart",
                "Workbench đề xuất đặt hàng thông minh: luồng quyết định, ma trận rủi ro và xuất VN2 CSV.",
            ),
            (
                "policies",
                "Mô phỏng và tối ưu chính sách",
                "tune",
                "Phân tích đánh đổi Cost–Service, đường biên Pareto thực nghiệm và grid lịch sử.",
            ),
            (
                "whatif",
                "Phân tích What-if",
                "science",
                "Mô phỏng kịch bản độ nhạy chi phí, lead time, coverage và chính sách trên lịch sử.",
            ),
        ],
    ),
    (
        "REPORTING",
        [
            (
                "export",
                "Xuất báo cáo và giới thiệu",
                "description",
                "Trung tâm xuất báo cáo, provenance JSON, phương pháp luận và tài liệu hướng dẫn.",
            ),
        ],
    ),
]

st.logo(
    str(ROOT / "dashboard" / "assets" / "vn2_logo.svg"),
    icon_image=str(ROOT / "dashboard" / "assets" / "vn2_icon.svg"),
    size="large",
)

nav_dict: dict[str, list] = {}
section_lookup: dict[str, str] = {}
icon_lookup: dict[str, str] = {}
for group_name, items in NAV_GROUPS:
    group_pages = []
    for key, title, icon, help_text in items:
        page_path = f"pages/views/{key}.py"
        nav_dict_key = group_name
        section_lookup[key] = group_name
        icon_lookup[key] = f":material/{icon}:"
        group_pages.append(
            st.Page(
                page_path,
                title=title,
                icon=f":material/{icon}:",
                url_path=key,
                default=(key == "overview"),
                help=help_text,
            )
        )
    nav_dict[group_name] = group_pages

page = st.navigation(nav_dict, position="sidebar", expanded=True)

with st.sidebar:
    st.html(
        f"""
        <div style="background:{SIDEBAR_SURFACE};border:1px solid {SIDEBAR_BORDER};
                    border-radius:8px;padding:10px 12px;margin-top:8px;">
            <div style="font-size:12px;font-weight:700;color:{SIDEBAR_TEXT};">VN2 Intelligence · DSS</div>
            <div style="font-size:11px;color:{SIDEBAR_MUTED};margin-top:2px;">
                Retail Demand Forecasting &amp; Inventory Optimization
            </div>
            <div style="display:flex;gap:6px;flex-wrap:wrap;margin-top:8px;">
                {pill_html("V1 Frozen", "success")}
                {pill_html("V2 Pending", "neutral")}
            </div>
        </div>
        """
    )

inject_base_styles()

page_key = page.url_path or "overview"
page_section = section_lookup.get(page_key, "WORKSPACE")
page_icon = icon_lookup.get(page_key, ":material/dashboard:")

try:
    with st.spinner("Đang kết nối dữ liệu đã kiểm chứng…"):
        stamp = data.ready()
    cat = data.catalog(stamp)
    selected_run = st.session_state.get("scope_run")
    if selected_run not in set(cat["run_id"]):
        selected_run = str(cat["run_id"].iloc[0])
    run_meta = cat.loc[cat["run_id"].eq(selected_run)].iloc[0]
    run_label = f"{run_meta['experiment_id']} · {run_meta['model_name']} · {POLICIES.get(run_meta['policy_name'], run_meta['policy_name'])}"

    # Render page header first (contains single st.title), followed by visible Global Filter Bar.
    preview_store = st.session_state.get("scope_store")
    preview_prod = st.session_state.get("scope_product")
    preview_dates = st.session_state.get("scope_dates")
    date_label = (
        f"{preview_dates[0]} → {preview_dates[1]}"
        if isinstance(preview_dates, (tuple, list)) and len(preview_dates) == 2
        else "Toàn bộ 165 tuần"
    )
    loc_label = (
        f"Cửa hàng {preview_store} · SP {preview_prod}"
        if preview_store is not None and preview_prod is not None
        else f"Cửa hàng {preview_store}"
        if preview_store is not None
        else "Toàn hệ thống (67 CH · 297 SP · 599 cặp)"
    )

    page_header(
        page_section,
        page.title,
        subtitle="Hệ thống hỗ trợ ra quyết định tồn kho bán lẻ trên bộ dữ liệu VN2 (mô phỏng nghiên cứu, không phải ERP thời gian thực).",
        scope_text=f"{loc_label} · {date_label}",
        run_label=run_label,
        data_status="Dữ liệu mô phỏng lịch sử",
        horizon_or_origin=f"Score {run_meta['score_start']} → {run_meta['score_end']}",
        page_icon=page_icon,
    )

    scope = filters(stamp)
    st.session_state["db_revision"] = stamp
    st.session_state["scope"] = scope

    with st.spinner("Đang tổng hợp dữ liệu theo bộ lọc…"):
        page.run()

    with st.container(key="page_complete"):
        st.caption(
            "VN2 Intelligence · Dữ liệu nguồn kiểm chứng SHA-256 · Dự báo và tồn kho mô phỏng phục vụ nghiên cứu."
        )
except (OSError, sqlite3.Error, ValueError, KeyError, RuntimeError) as error:
    logging.getLogger(__name__).exception("Dashboard operation failed")
    st.title(page.title)
    error_state(
        "Không thể hoàn tất thao tác",
        str(error),
        recovery_hint="Kiểm tra database/vn2.sqlite3, artifacts hoặc đặt lại bộ lọc. Ứng dụng không tạo dữ liệu thay thế.",
    )
