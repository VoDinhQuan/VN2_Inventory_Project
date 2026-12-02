"""TRANG 12 — REPORTING & PROJECT INFORMATION PORTAL."""
import json
import streamlit as st
from dashboard.components.alerts import alert_panel
from dashboard.components.common import LABELS, context
from dashboard.components.layout import export_panel, methodology_info, section_header
from dashboard.components.tables import data_table
from dashboard.services import data
from dashboard.utils.exports import report_zip
from src.config import ROOT

stamp, scope = context()
meta = data.run(stamp, scope["run_id"])
comparison = data.comparison(stamp, scope)
inventory = data.run_results(stamp, scope["run_id"], scope)
forecasts = data.select(data.forecasts(stamp, scope["run_id"]), scope, "target_week")
observations = data.observations_scoped(stamp, scope, include_test=False)

manifest = {
    "application": "VN2 Intelligence — Retail Demand Forecasting & Inventory Optimization",
    "data_kind": "observed sales + generated forecasts + simulated inventory",
    "run_id": meta["run_id"],
    "model_id": meta["primary_model_id"],
    "policy_id": meta["policy_id"],
    "filter": scope,
    "score_start": meta["score_start"],
    "score_end": meta["score_end"],
    "source_manifest_sha256": meta["manifest_sha256"],
    "forecast_origins": sorted(forecasts.forecast_origin.dt.strftime("%Y-%m-%d").unique().tolist())
    if not forecasts.empty
    else [],
    "flags_mode": meta["flags_mode"],
    "git_commit_experiment": meta["git_commit"],
    "disclosure": "Official Test already observed; no retraining or selection from dashboard. Phase8 technical rerun retained and documented.",
}

package = report_zip(
    {
        "comparison_filtered": comparison,
        "inventory_simulated_filtered": inventory,
        "forecasts_filtered": forecasts,
    },
    manifest,
)

alert_panel(
    "Trung tâm xuất báo cáo & Tài liệu nghiên cứu VN2",
    "Mọi gói dữ liệu xuất ra tuân thủ đúng bộ lọc hiện hành và đính kèm provenance JSON truy vết nguồn gốc. Đây là báo cáo mô phỏng nghiên cứu, không phải dữ liệu ERP sản xuất.",
    tone="info",
    rule="Chỉ cung cấp các tệp xuất thực tế từ dữ liệu đã xác minh",
)

tab_exp, tab_doc, tab_about = st.tabs(
    ["Trung tâm xuất báo cáo (Export Center)", "Phương pháp luận & Kiến trúc", "Thông tin Đề tài & Giới hạn"],
    on_change="rerun",
)

with tab_exp:
    section_header("Gói báo cáo tổng hợp & Provenance", icon=":material/folder_zip:")
    r1 = st.columns(3)
    with r1[0]:
        export_panel(
            "Gói báo cáo tổng hợp (ZIP)",
            "Chứa 3 CSV theo bộ lọc (Comparison, Simulated Inventory, Forecasts) cùng provenance.json.",
            f"{meta['experiment_id']} · Đã lọc",
            "ZIP (CSV + JSON)",
            payload=package,
            file_name="VN2_decision_report.zip",
            mime="application/zip",
            key="export_report",
            button_label="Tải gói báo cáo và provenance",
        )
    with r1[1]:
        export_panel(
            "Hồ sơ Provenance thực nghiệm",
            "Mã run, model ID, policy ID, danh sách forecast origins, hash manifest và công khai kỹ thuật.",
            meta["experiment_id"],
            "JSON",
            payload=json.dumps(manifest, ensure_ascii=False, indent=2).encode("utf-8"),
            file_name="VN2_provenance.json",
            mime="application/json",
            key="export_manifest",
            button_label="Tải provenance JSON",
        )
    with r1[2]:
        manual_v2 = ROOT / "docs/USER_MANUAL_UI_V2.md"
        manual_v1 = ROOT / "docs/USER_MANUAL.md"
        manual_path = manual_v2 if manual_v2.is_file() else manual_v1
        if manual_path.is_file():
            export_panel(
                "Hướng dẫn sử dụng Tiếng Việt",
                "Tài liệu hướng dẫn chi tiết 12 trang chức năng, công thức KPI và giới hạn mô hình.",
                "Tài liệu dự án",
                "Markdown",
                payload=manual_path.read_bytes(),
                file_name="VN2_USER_MANUAL.md",
                mime="text/markdown",
                key="manual_download",
                button_label="Tải hướng dẫn sử dụng tiếng Việt",
            )

    section_header("Báo cáo chuyên đề theo bộ lọc (CSV)", icon=":material/table_view:")
    r2 = st.columns(4)
    with r2[0]:
        export_panel(
            "Data Report (Lịch sử)",
            "Doanh số quan sát và cờ tồn kho theo bộ lọc hiện tại.",
            f"{len(observations):,} dòng",
            "CSV",
            payload=observations.to_csv(index=False).encode("utf-8-sig"),
            file_name="VN2_data_report_filtered.csv",
            mime="text/csv",
            key="export_data_csv",
        )
    with r2[1]:
        export_panel(
            "Policy Comparison Report",
            "Bảng đối chiếu chi phí và Fill rate của 16 cấu hình trên cùng phạm vi.",
            f"{len(comparison)} runs",
            "CSV",
            payload=comparison.to_csv(index=False).encode("utf-8-sig"),
            file_name="VN2_policy_comparison.csv",
            mime="text/csv",
            key="export_policy_csv",
        )
    with r2[2]:
        export_panel(
            "Forecast Report",
            "Dự báo điểm & phân vị (nếu có) H1–H3 kèm Actual hậu kiểm.",
            f"{len(forecasts):,} dòng",
            "CSV",
            payload=forecasts.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"VN2_forecasts_{meta['experiment_id']}.csv",
            mime="text/csv",
            key="export_forecast_csv",
        )
    with r2[3]:
        export_panel(
            "Inventory Simulation Report",
            "Trạng thái tồn cuối, nhận hàng, phục vụ, lost sales và chi phí theo tuần.",
            f"{len(inventory):,} dòng",
            "CSV",
            payload=inventory.to_csv(index=False).encode("utf-8-sig"),
            file_name=f"VN2_inventory_{meta['experiment_id']}.csv",
            mime="text/csv",
            key="export_inventory_csv",
        )

if tab_doc.open:
    with tab_doc:
        section_header("Tóm tắt phương pháp luận & Mô hình", icon=":material/architecture:")
        st.markdown(
            """
            1. **Kiểm toán dữ liệu (Phase 1 & 3):** 67 cửa hàng, 297 sản phẩm, 599 cặp Store–Product thực tế, 157 tuần lịch sử (12/04/2021–08/04/2024). Không tự suy diễn cầu mất từ `In Stock=False` và không quy mọi số 0 thành hết hàng.
            2. **Mô hình dự báo (Phase 4–6):**
               - **Baselines:** Naive, MA4/13/26, Seasonal Naive 52, Croston (α=0,1), SBA (α=0,1), ETS(A,N,N), Official Benchmark (Seasonal MA13 deseasonalized).
               - **Machine Learning:** Direct Global LightGBM & CatBoost cho H1–H3; đối chứng 2×2 giữa `raw` vs `mask` (loại nhãn nghi ngờ stockout khỏi train loss) và `scale0` vs `scale1` (chuẩn hóa theo trailing mean 53 tuần), cùng nhánh Quantile q0.1/q0.5/q0.9.
            3. **Mô phỏng & Chính sách tồn kho (Phase 2, 7 & 8):**
               - Mô phỏng lost-sales (không backorder), chu kỳ rà soát 1 tuần, lead time mặc định 2 tuần, holding 0,2 EUR/đv-tuần, shortage 1,0 EUR/đv lost.
               - Các họ chính sách: Official Benchmark (round, coverage 4), Fixed WOS, Order-up-to, Safety Stock, Projected Inventory, Quantile Policy.
            """
        )

if tab_about.open:
    with tab_about:
        section_header("Thông tin đề tài & Provenance", icon=":material/school:")
        st.markdown(
            """
            **Tên đề tài:** ỨNG DỤNG HỌC MÁY TRONG DỰ BÁO NHU CẦU VÀ TỐI ƯU HÓA CHÍNH SÁCH HÀNG TỒN KHO NGÀNH BÁN LẺ: NGHIÊN CỨU THỰC NGHIỆM TRÊN BỘ DỮ LIỆU VN2.

            **Trạng thái nghiên cứu:**
            - **V1 (Phase 0–13.1):** Đóng băng toàn bộ kết quả, manifest SHA-256, dữ liệu gốc, mô hình và báo cáo kiểm thử.
            - **V2 (Phase 14–20):** Chưa huấn luyện/chưa triển khai kết quả V2. Không hiển thị số liệu V2 giả.
            - **Công khai khoa học:** Official Test đã có lần tiếp xúc benchmark/parity trước đó và technical rerun Phase 8 (EXP08N) được lưu giữ minh bạch.
            """
        )
        with st.expander("Xem chi tiết JSON Provenance đang hiệu lực"):
            st.json(manifest)
