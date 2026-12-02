"""Top Global Filter Bar preserving session keys across all 12 pages."""
from datetime import date
import streamlit as st
from dashboard.services import data
from dashboard.styles.theme import pill_html

POLICIES: dict[str, str] = {
    "official": "Benchmark chính thức",
    "fixed_wos": "Weeks of supply cố định",
    "order_up_to": "Order-up-to",
    "safety_stock": "Tồn kho an toàn",
    "projected": "Tồn kho dự kiến",
    "quantile": "Theo phân vị",
}


def _reset_filters(default_run: str, first_date: date, last_date: date) -> None:
    st.session_state["scope_run"] = default_run
    st.session_state["scope_store"] = None
    st.session_state["scope_product"] = None
    st.session_state["scope_dates"] = (first_date, last_date)
    st.session_state["scope_product_group"] = None
    st.session_state["scope_abc_xyz"] = None
    st.session_state["scope_demand_pattern"] = None


def render_global_filter_bar(stamp: data.Revision) -> dict:
    """Render prominent Global Filter Bar at the top of the workspace while keeping session keys."""
    cat = data.catalog(stamp)
    pairs_enriched = data.pair_catalog_enriched(stamp)
    first_str, last_str = data.date_bounds(stamp)
    first_date = date.fromisoformat(first_str)
    last_date = date.fromisoformat(last_str)
    default_run = str(cat.run_id.iloc[0])

    labels = {
        r.run_id: f"{r.experiment_id} · {r.model_name} · {POLICIES.get(r.policy_name, r.policy_name)}"
        for r in cat.itertuples()
    }

    with st.container(key="vn2_filter_bar"):
        c_run, c_store, c_prod, c_dates, c_adv, c_reset = st.columns(
            [0.25, 0.13, 0.13, 0.23, 0.15, 0.11],
            vertical_alignment="bottom",
        )
        with c_run:
            selected = st.selectbox(
                "Mô hình / chính sách",
                cat.run_id.tolist(),
                format_func=lambda x: labels[x],
                key="scope_run",
                persist_state="session",
                help="Chọn thực nghiệm đã đóng băng để phân tích. Không fit lại model khi đổi bộ lọc.",
            )
        with c_store:
            store = st.selectbox(
                "Cửa hàng",
                [None] + sorted(pairs_enriched.store_id.unique().tolist()),
                format_func=lambda x: "Tất cả" if x is None else f"Cửa hàng {x}",
                key="scope_store",
                persist_state="session",
            )
        products = pairs_enriched if store is None else pairs_enriched.loc[pairs_enriched.store_id.eq(store)]
        prod_options = [None] + sorted(products.product_id.unique().tolist())
        if st.session_state.get("scope_product") not in prod_options:
            st.session_state["scope_product"] = None
        with c_prod:
            product = st.selectbox(
                "Sản phẩm",
                prod_options,
                format_func=lambda x: "Tất cả" if x is None else f"Sản phẩm {x}",
                key="scope_product",
                persist_state="session",
            )
        with c_dates:
            period = st.date_input(
                "Phạm vi tuần",
                value=(first_date, last_date),
                min_value=first_date,
                max_value=last_date,
                key="scope_dates",
                help="Lọc các tuần (thứ Hai). Chi phí giao với score window; phân tích nhu cầu chỉ dùng lịch sử.",
                persist_state="session",
            )
        with c_adv:
            with st.popover("Phân khúc", icon=":material/tune:", width="stretch"):
                st.caption("Lọc bổ sung theo Master & phân đoạn lịch sử (157 tuần)")
                pg_opts = [None] + sorted(pairs_enriched.product_group.dropna().unique().tolist())
                product_group = st.selectbox(
                    "Nhóm sản phẩm",
                    pg_opts,
                    format_func=lambda x: "Tất cả nhóm" if x is None else f"Nhóm {int(x)}",
                    key="scope_product_group",
                    persist_state="session",
                )
                abc_opts = [None] + sorted(
                    (
                        pairs_enriched["abc_segment"].astype(str) + pairs_enriched["xyz_segment"].astype(str)
                    ).unique().tolist()
                )
                abc_xyz = st.selectbox(
                    "Phân khúc ABC–XYZ",
                    abc_opts,
                    format_func=lambda x: "Tất cả ABC–XYZ" if x is None else str(x),
                    key="scope_abc_xyz",
                    persist_state="session",
                )
                pat_opts = [None] + sorted(pairs_enriched["demand_segment"].dropna().unique().tolist())
                demand_pattern = st.selectbox(
                    "Mẫu nhu cầu (SBC)",
                    pat_opts,
                    format_func=lambda x: "Tất cả pattern" if x is None else str(x),
                    key="scope_demand_pattern",
                    persist_state="session",
                )
        with c_reset:
            st.button(
                "Đặt lại",
                key="reset_global_filters",
                on_click=_reset_filters,
                args=(default_run, first_date, last_date),
                help="Khôi phục toàn bộ bộ lọc về mặc định (599 cặp, toàn bộ lịch sử + test).",
                width="stretch",
            )

        if len(period) != 2:
            st.info("Chọn đủ ngày bắt đầu và ngày kết thúc trong Phạm vi tuần.")
            st.stop()

        # Compute effective pair keys only when segment filters are active
        adv_active = any(x is not None for x in (product_group, abc_xyz, demand_pattern))
        pair_keys = None
        if adv_active:
            sub = pairs_enriched
            if store is not None:
                sub = sub.loc[sub.store_id.eq(store)]
            if product is not None:
                sub = sub.loc[sub.product_id.eq(product)]
            if product_group is not None:
                sub = sub.loc[sub.product_group.eq(product_group)]
            if abc_xyz is not None:
                combo = sub["abc_segment"].astype(str) + sub["xyz_segment"].astype(str)
                sub = sub.loc[combo.eq(abc_xyz)]
            if demand_pattern is not None:
                sub = sub.loc[sub.demand_segment.eq(demand_pattern)]
            pair_keys = tuple(zip(sub.store_id.astype(int), sub.product_id.astype(int)))

        active_pills = []
        if store is not None:
            active_pills.append(pill_html(f"Cửa hàng {store}", "primary"))
        if product is not None:
            active_pills.append(pill_html(f"Sản phẩm {product}", "primary"))
        if product_group is not None:
            active_pills.append(pill_html(f"Nhóm SP {int(product_group)}", "info"))
        if abc_xyz is not None:
            active_pills.append(pill_html(f"ABC–XYZ: {abc_xyz}", "info"))
        if demand_pattern is not None:
            active_pills.append(pill_html(f"Pattern: {demand_pattern}", "info"))

        if active_pills:
            matched = (
                len(pair_keys)
                if pair_keys is not None
                else len(
                    pairs_enriched.loc[
                        (pairs_enriched.store_id.eq(store) if store is not None else True)
                        & (pairs_enriched.product_id.eq(product) if product is not None else True)
                    ]
                )
            )
            st.html(
                '<div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-top:6px;">'
                '<span style="font-size:12px;color:#64748B;font-weight:600;">Bộ lọc đang áp dụng:</span>'
                + " ".join(active_pills)
                + pill_html(f"{matched} cặp khớp", "neutral")
                + "</div>"
            )

    return {
        "run_id": selected,
        "store": store,
        "product": product,
        "start": str(period[0]),
        "end": str(period[1]),
        "product_group": product_group,
        "abc_xyz": abc_xyz,
        "demand_pattern": demand_pattern,
        "pair_keys": pair_keys,
    }
