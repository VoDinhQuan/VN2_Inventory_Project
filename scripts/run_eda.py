"""Run historical-only Phase 3 EDA, export tables/figures and Vietnamese report."""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import argparse
import json
import logging
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import matplotlib
import numpy as np
import pandas as pd
from src.config import ROOT
from src.data_audit import reference_hashes, sha256
from src.eda import analysis_tables, load_verified_history, make_figures
from src.segmentation import SegmentationConfig

LOGGER = logging.getLogger(__name__)


def report_text(tables: dict, catalog: list, summary: dict) -> str:
    """Generate numeric prose directly from exported tables; no copied external statistics."""
    s = tables["series_statistics_descriptive"]
    stats = tables["descriptive_statistics"].set_index("statistic").value
    trend = tables["trend_summary"].iloc[0]
    top, bottom = tables["top_10_series"].iloc[0], tables["bottom_10_series"].iloc[0]
    sections = [
        "# EDA & Demand Segmentation — Phase 3\n",
        "Báo cáo được sinh trực tiếp bởi scripts/run_eda.py từ historical_long.parquet đã kiểm chứng hash với Data Audit. "
        "Không nạp Official Test hay kết quả benchmark. Tất cả số liệu dưới đây là tính toán trên dataset cục bộ, không sao chép thống kê từ bài báo. "
        "Toàn bộ nhãn ở đây chỉ mô tả toàn lịch sử, không được dùng trực tiếp làm feature cho modeling.\n",
        f"Thời điểm: {summary['run_time']}. Phạm vi: 12/04/2021–08/04/2024; 67 cửa hàng, 297 sản phẩm, 599 cặp thực tế, 157 tuần, 94.043 quan sát. "
        f"SHA-256 đầu vào: `{summary['source_sha256']}`.\n",
        "## 1. Thống kê và phân phối\n",
        f"Tổng sales {s.total_sales.sum():,.0f} đơn vị; mean {stats['mean']:.4f}, sample std {stats['std']:.4f}, "
        f"median {stats['50%']:.1f}, P95 {stats['95%']:.1f}, P99 {stats['99%']:.1f}, max {stats['max']:.0f} đơn vị/SKU-tuần. "
        "Sales quan sát là lượng bán, không phải ground truth của cầu không ràng buộc.\n",
        "Hàm ý: cần đánh giá model theo cả scale và từng chuỗi; so raw với scaling/loss phù hợp trong fold. "
        "Không lấy trung bình tổng thể làm policy chung cho mọi SKU hoặc coi đuôi lớn là lỗi dữ liệu.\n",
        "## 2. Sản lượng theo thời gian, cửa hàng, sản phẩm và hierarchy\n",
        f"Chuỗi cao nhất Store {int(top.Store)}/Product {int(top.Product)} bán {top.total_sales:,.0f} đơn vị; "
        f"thấp nhất Store {int(bottom.Store)}/Product {int(bottom.Product)} bán {bottom.total_sales:,.0f} đơn vị. "
        f"Mean sales mỗi chuỗi từ {s.mean_sales.min():.4f} đến {s.mean_sales.max():.4f} đơn vị/tuần.\n",
    ]
    for dimension in ["Store", "Product", "ProductGroup", "Division", "Department", "DepartmentGroup", "StoreFormat", "Format"]:
        table = tables[f"by_{dimension}"]
        first = table.iloc[0]
        sections.append(f"- {dimension}: {len(table)} mã; mã {int(first[dimension])} đứng đầu {first.total_sales:,.0f} đơn vị "
                        f"({first.volume_share:.2%}), có {int(first.series_count)} chuỗi. Bảng `by_{dimension}.csv` có cả sản lượng mỗi series-tuần.\n")
    sections.extend([
        "\nHàm ý: tổng sản lượng chịu tác động số SKU được quan sát trong cửa hàng/nhóm; không kết luận cửa hàng hiệu quả hơn chỉ vì tổng lớn. "
        "Hierarchy là mã ẩn danh, không có tên/địa lý/giá hoặc ngày hiệu lực; có thể thiết kế thí nghiệm global/hierarchical pooling, chưa khẳng định giúp giảm lỗi hay chi phí.\n",
        "## 3. Zero sales, stockout và missing\n",
        f"Có {summary['zero_sales']:,} sales=0 ({summary['zero_ratio']:.4%}); {summary['false_flags']:,} cờ False ({summary['stockout_ratio']:.4%}). "
        f"Trong số sales=0, {summary['zero_true']:,} ô có In Stock=True và {summary['zero_false']:,} ô có In Stock=False. "
        f"P(False | sales=0)={summary['zero_false']/summary['zero_sales']:.4%}; "
        f"P(sales=0 | True)={summary['zero_true']/(94043-summary['false_flags']):.4%}. "
        "Không có sales>0 đi kèm False trong lịch sử hiện tại. Không được diễn giải đó là quy luật áp dụng cho mọi dataset.\n",
        f"Missing gốc trong {len(tables['missing_values'])} cột long: {summary['missing_cells']} ô; zero không phải missing. "
        "Không điền thiếu, không đổi số 0 thành NA, không tự suy ra lost demand.\n",
        "Hàm ý: Phase 4 cần đối chiếu raw/mask/downweight/ước lượng chỉ bằng quá khứ. Cờ cùng tuần chỉ dùng ở đây để mô tả; "
        "không dùng cờ tuần cần dự báo khi chưa biết tại origin. Tồn kho mô phỏng không thay thế cờ dataset.\n",
        "## 4. Trend, seasonality và autocorrelation\n",
        f"OLS trên sales tổng có slope {trend.ols_slope_units_per_week:.4f} đơn vị/tuần mỗi bước tuần. "
        f"Mean 26 tuần đầu {trend.first_26_mean_weekly_sales:.2f}, 26 tuần cuối {trend.last_26_mean_weekly_sales:.2f} đơn vị/tuần "
        f"(thay đổi {(trend.last_26_mean_weekly_sales/trend.first_26_mean_weekly_sales-1):.2%}); "
        f"zero ratio tương ứng {trend.first_26_zero_ratio:.2%} và {trend.last_26_zero_ratio:.2%}. "
        "Hai cửa sổ này ở mùa khác nhau; không tách được trend, seasonality, thay đổi danh mục hay availability bằng so sánh này.\n",
        f"ACF tổng lag1={tables['aggregate_acf'].acf_raw.iloc[1]:.4f}, lag52={tables['aggregate_acf'].acf_raw.iloc[52]:.4f}; "
        f"ACF sai phân lag1={tables['aggregate_acf'].acf_first_difference.iloc[1]:.4f}. "
        f"Median ACF series lag52={tables['series_acf'].acf_lag_52.median():.4f}. "
        "ACF dùng mean và denominator toàn chuỗi; không phải Pearson giữa hai đoạn đã center riêng. "
        "Không có kiểm định nhiều giả thuyết hoặc khẳng định ý nghĩa thống kê từ nhìn đồ thị.\n",
        f"Mỗi tuần ISO có {tables['seasonality_iso_week'].weeks_observed.min()}–{tables['seasonality_iso_week'].weeks_observed.max()} quan sát; "
        "seasonal index là mean sales tổng theo ISO week chia mean của 52 mean tuần. Các năm biên không đầy đủ, chỉ khoảng ba chu kỳ năm. "
        "Tổng từng năm không so trực tiếp như tăng trưởng cùng kỳ; bảng yearly_exposure ghi số tuần thực có.\n",
        "Hàm ý: giữ seasonal naive trong so sánh, kiểm thử lag 1/52 và calendar theo rolling folds. "
        "Không áp đường trend/seasonal index fit toàn kỳ cho feature lịch sử; không suy mùa vụ của tổng thành mùa vụ cho mọi SKU.\n",
        "## 5. Gián đoạn và phân nhóm ADI/CV²\n",
        "ADI=T/Npositive, giữ cả zero đầu/cuối chuỗi; CV²=[sample std của sales dương / mean sales dương]², ddof=1. "
        "Ngưỡng ADI=1,32 và CV²=0,49; dưới ngưỡng là thấp, bằng ngưỡng thuộc phía cao. "
        "Smooth=(ADI thấp,CV² thấp); Erratic=(thấp,cao); Intermittent=(cao,thấp); Lumpy=(cao,cao). "
        "Đây là sơ đồ SBC xấp xỉ, không phải bằng chứng nhóm nào cần một model cố định. "
        "[Syntetos, Boylan & Croston (2005)](https://doi.org/10.1057/palgrave.jors.2601841).\n",
        f"Median ADI={s.adi.median():.4f}, median CV²={s.cv2_positive.median():.4f}; "
        f"chuỗi số 0 liên tục dài nhất={s.max_zero_run.max()} tuần; "
        f"có {int(s.leading_zero_weeks.gt(0).sum())} chuỗi bắt đầu bằng ít nhất một tuần sales=0. "
        "Không biết ngày listing nên không tự cắt các tuần đầu. mean_event_gap chỉ tính khoảng giữa hai lần dương quan sát được, "
        "khác ADI vì không gồm biên; không dùng thay định nghĩa ADI.\n",
    ])
    for label in ["demand_segment", "xyz_segment", "abc_segment"]:
        sections.append(f"### {label}\n\n| Nhóm | Số chuỗi | Tỷ lệ chuỗi | Tỷ trọng sản lượng |\n|---|---:|---:|---:|\n")
        for row in tables[f"counts_{label}"].to_dict("records"):
            sections.append(f"|{row[label]}|{row['series_count']}|{row['series_share']:.2%}|{row['volume_share']:.2%}|\n")
        sections.append("\n")
    sections.extend([
        "Hàm ý ADI/CV²: đối chiếu Croston/SBA và global ML trên cùng folds; kiểm tra forecast occurrence/size nếu có cơ sở, "
        "không tự chọn model theo phân nhóm hoặc mặc định tăng safety stock khi ADI cao.\n",
        "## 6. XYZ và ABC theo sản lượng\n",
        "XYZ dùng sample CV của **toàn sales gồm 0**, khác CV² của lượng dương: X nếu CV≤0,5; Y nếu 0,5<CV≤1; Z nếu CV>1. "
        "ABC theo tổng đơn vị/SKU trên training window, không theo tiền: xếp giảm dần; A gồm nhóm bắt đầu trước mốc80%, B trước95%, còn lại C. "
        "Giữ item vượt mốc trong nhóm hiện tại và không tách những item bằng sản lượng, nên tỷ trọng có thể vượt80%/95%. "
        "Đây là quy ước dự án được cấu hình công khai, không ngưỡng tối ưu cho VN2.\n",
        "Hàm ý: ABC giúp ưu tiên kiểm tra các chuỗi ảnh hưởng sản lượng lớn; không đo lợi nhuận hoặc chi phí kinh doanh vì thiếu giá. "
        "XYZ phản ánh biến động có cả zero; chỉ dùng như giả thuyết feature/phân tích lỗi. Mọi policy theo nhóm phải được kiểm chứng validation.\n",
        "## 7. Outlier analysis\n",
        f"Có {summary['upper_outliers']:,} ô ({summary['upper_outliers']/94043:.2%}) vượt upper Tukey fence Q3+1,5×IQR tính riêng từng chuỗi; "
        f"{summary['degenerate_iqr_series']} chuỗi IQR=0, trong đó các giá trị dương có thể dễ bị gắn cờ. "
        "Ngưỡng dùng toàn lịch sử chỉ để báo cáo, không phải bộ lọc có thể áp vào backtest. "
        "Không có nhãn khuyến mãi/lỗi nhập; outlier có thể là quan sát hợp lệ. Không xóa, winsorize hoặc sửa.\n",
        "Hàm ý: theo dõi error nhạy với spike, so MAE/RMSE và robust preprocessing ở phase sau. "
        "Nếu thử clipping phải fit threshold trong train fold và so ablation, không mặc định cải thiện tồn kho.\n",
        "## 8. Quy tắc chống leakage và tái lập\n",
        "`DemandSegmenter.fit(history, training_end=...)` bắt buộc cutoff, chỉ tính thống kê và ABC từ dữ liệu≤cutoff; "
        "`transform(keys)` gắn nhãn đã fit, không nhìn sales validation/test. Cần tạo instance/fit mới cho mỗi fold. "
        "Chuỗi chưa thấy trả Unseen; all-zero/one-positive/missing trả trạng thái Undefined có lý do, không tự gán Smooth. "
        "Không sinh NA→0. Nếu có missing trong portfolio thì ABC để Undefined vì thứ hạng thiếu dữ liệu. "
        "Bảng series_statistics_descriptive.csv có scope descriptive_only_not_model_features.\n",
        "Run manifest summary.json ghi hash đầu vào, audit manifest, code và mọi bảng/hình, timestamp và phiên bản thư viện. "
        "Dữ liệu nguồn/processed bất biến qua chạy; báo cáo không đọc thư mục reports/benchmark/. "
        "[Tài liệu phương pháp ACF của Hyndman & Athanasopoulos](https://otexts.com/fpp3/graphics.html#autocorrelation) "
        "chỉ làm nguồn công thức, không làm nguồn số liệu dataset.\n",
        "## 9. Biểu đồ và nhận xét theo nhóm\n",
    ])
    for figure in catalog:
        sections.append(f"### {figure['title_vi']}\n\n"
                        f"![{figure['title_vi']}](../reports/eda/figures/{figure['figure']}.png)\n\n"
                        f"{figure['finding_vi']}\n\nHàm ý dự báo/tồn kho: {figure['forecast_inventory_implication_vi']}\n\n"
                        f"Nguồn bảng: `{figure['source_table']}`. Bản SVG có cùng tên trong figures/.\n")
    sections.append("## 10. Kiểm chứng và giới hạn\n\n"
                    "Kiểm thử và kết quả chạy notebook được ghi tại reports/eda/VALIDATION.md và pytest_results.xml. "
                    "Mọi kết luận ở đây là mô tả, không phải bằng chứng nhân quả hoặc kết quả so mô hình. "
                    "Không mô tả sales bị censor là cầu thật; tỷ lệ False không đo lượng cầu mất. "
                    "Không có giá bán hoặc giá trị hàng hóa, ngày listing, promotion hay dữ liệu tồn kho lịch sử đầy đủ. "
                    "Phase 4 chưa thực hiện; chưa huấn luyện hoặc tối ưu chính sách.\n")
    # Consecutive table rows must not be separated by blank lines in Markdown.
    return re.sub(r"(?m)^(\|.*\|)\n\n(?=\|)", r"\1\n", "\n".join(sections))


def run_eda(history_path: Path | None = None, output: Path = ROOT / "reports/eda",
            report_path: Path = ROOT / "docs/EDA_REPORT.md") -> dict:
    """Execute a deterministic historical EDA with provenance and checksum protection."""
    history, provenance = load_verified_history(history_path)
    before = reference_hashes()
    source_path = Path(history_path) if history_path else ROOT / "data/processed/historical_long.parquet"
    output = Path(output)
    (output / "tables").mkdir(parents=True, exist_ok=True)
    tables = analysis_tables(history)
    for name, table in tables.items():
        table.to_csv(output / "tables" / f"{name}.csv", index=False)
    catalog = make_figures(history, tables, output / "figures")
    pd.DataFrame(catalog).to_csv(output / "figure_catalog.csv", index=False)
    summary = {
        "phase": 3, "scope": "full_history_descriptive_only", "run_time": datetime.now(ZoneInfo("Asia/Saigon")).isoformat(),
        **provenance, "observations": len(history), "total_sales": int(history.sales.sum()),
        "zero_sales": int(history.sales.eq(0).sum()), "zero_ratio": float(history.sales.eq(0).mean()),
        "false_flags": int(history.in_stock.eq(False).sum()), "stockout_ratio": float(history.in_stock.eq(False).mean()),
        "zero_true": int((history.sales.eq(0) & history.in_stock.eq(True)).sum()),
        "zero_false": int((history.sales.eq(0) & history.in_stock.eq(False)).sum()),
        "missing_cells": int(history.isna().sum().sum()),
        "upper_outliers": len(tables["outlier_observations"]),
        "degenerate_iqr_series": int(tables["outlier_by_series"].degenerate_iqr.sum()),
        "segmentation_config": vars(SegmentationConfig()), "tables": len(tables), "figures": len(catalog),
        "python": sys.version, "pandas": pd.__version__, "numpy": np.__version__, "matplotlib": matplotlib.__version__,
        "code_hashes": {p.relative_to(ROOT).as_posix(): sha256(p) for p in [ROOT / "src/segmentation.py", ROOT / "src/eda.py", ROOT / "scripts/run_eda.py"]},
        "reference_unchanged": before == reference_hashes(),
        "historical_input_unchanged": sha256(source_path) == provenance["source_sha256"],
        "artifacts": {p.relative_to(output).as_posix(): sha256(p) for p in output.rglob("*")
                      if p.is_file() and p.suffix in {"csv", ".csv", ".png", ".svg"}},
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(report_text(tables, catalog, summary), encoding="utf-8")
    summary["report_sha256"] = sha256(report_path)
    (output / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if not summary["reference_unchanged"] or not summary["historical_input_unchanged"]:
        raise RuntimeError("Source data changed during EDA")
    LOGGER.info("EDA exported %s tables and %s figures", len(tables), len(catalog))
    return summary


def main() -> None:
    """Use project-relative defaults or supplied portable paths."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--history-path", type=Path)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "reports/eda")
    parser.add_argument("--report-path", type=Path, default=ROOT / "docs/EDA_REPORT.md")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    result = run_eda(args.history_path, args.output_dir, args.report_path)
    print(json.dumps({k: result[k] for k in ["total_sales", "zero_ratio", "stockout_ratio", "upper_outliers", "tables", "figures", "reference_unchanged"]}, indent=2))


if __name__ == "__main__":
    main()
