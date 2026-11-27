"""Create Phase 3 notebooks from the shared historical EDA outputs, without duplicate logic."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import nbformat as nbf
from src.config import ROOT

SETUP = """from pathlib import Path
import sys, json
import pandas as pd
from IPython.display import display, Image, Markdown
root = next(p for p in [Path.cwd(), *Path.cwd().parents] if (p / 'src/eda.py').is_file())
sys.path.insert(0, str(root))
from src.eda import load_verified_history
from src.data_audit import sha256
history, provenance = load_verified_history()
output = root / 'reports/eda'
summary = json.loads((output / 'summary.json').read_text(encoding='utf-8'))
assert provenance['source_sha256'] == summary['source_sha256']
for relative, digest in summary['artifacts'].items():
    assert sha256(output / relative) == digest, relative
catalog = pd.read_csv(output / 'figure_catalog.csv').set_index('figure')
def table(name):
    return pd.read_csv(output / 'tables' / (name + '.csv'))
def show_figures(*names):
    for name in names:
        row = catalog.loc[name]
        display(Image(filename=str(output / 'figures' / (name + '.png'))))
        display(Markdown('**Nhận xét:** ' + row.finding_vi + '\\n\\n**Hàm ý dự báo/tồn kho:** ' + row.forecast_inventory_implication_vi))
assert history.date.max() == pd.Timestamp('2024-04-08')
assert len(history) == 94043
"""


def create(name: str, title: str, groups: list[tuple[str, str]]) -> None:
    """Write a new notebook; preserve any existing user-edited notebook."""
    path = ROOT / "notebooks" / name
    if path.exists():
        raise FileExistsError(f"Notebook already exists, preserving it: {path}")
    book = nbf.v4.new_notebook()
    book.metadata = {"kernelspec": {"display_name": "Python 3 (VN2 .venv)", "language": "python", "name": "python3"}}
    book.cells = [nbf.v4.new_markdown_cell(
        f"# {title}\n\nChỉ dùng historical đã kiểm chứng bằng hash Data Audit. Không đọc Official Test hoặc reports/benchmark/. "
        "Nguồn số liệu là các CSV trong reports/eda/tables/. Nhãn toàn kỳ chỉ dùng báo cáo, không dùng làm feature modeling. "
        "Không điền thiếu hoặc loại outlier; mỗi biểu đồ có đơn vị, chú thích, nhận xét và hàm ý tiếng Việt."),
        nbf.v4.new_code_cell(SETUP)]
    for heading, code in groups:
        book.cells.extend([nbf.v4.new_markdown_cell("## " + heading), nbf.v4.new_code_cell(code)])
    book.cells.append(nbf.v4.new_markdown_cell(
        "## Giới hạn\n\nSales là quan sát bị ảnh hưởng availability, không phải cầu tiềm ẩn. "
        "Ngưỡng phân nhóm là quy ước công khai; chưa có thử nghiệm chứng minh nhãn giúp forecast hoặc inventory policy. "
        "Các đặc trưng/nhãn cho mô hình phải fit lại theo từng fold. Phase 4 chưa thực hiện. "
        "Xem docs/EDA_REPORT.md và reports/eda/VALIDATION.md."))
    nbf.validate(book)
    nbf.write(book, path)
    print(f"Created {path.name}")


def main() -> None:
    """Build two descriptive notebooks, ready for actual execution."""
    create("02_eda.ipynb", "EDA doanh số lịch sử và demand segmentation", [
        ("Thống kê mô tả và phân phối", "display(table('descriptive_statistics'))\nshow_figures('01_distribution')"),
        ("Tổng sales tuần và trend", "display(table('trend_summary'))\ndisplay(table('yearly_exposure'))\nshow_figures('02_weekly_trend')"),
        ("Cửa hàng, sản phẩm và hierarchy", "display(table('by_Store').head(10))\ndisplay(table('by_Product').head(10))\ndisplay(table('by_DepartmentGroup'))\ndisplay(table('by_StoreFormat'))\nshow_figures('03_by_Store', '04_by_Product', '05_hierarchy')"),
        ("Chuỗi cao và thấp theo sản lượng", "display(table('top_10_series'))\ndisplay(table('bottom_10_series'))\nshow_figures('06_top_bottom_series')"),
        ("Seasonality và autocorrelation", "display(table('seasonality_iso_week').head())\ndisplay(table('series_acf').describe())\nshow_figures('09_seasonality', '10_autocorrelation')"),
        ("Gián đoạn và ADI/CV² — nhãn chỉ mô tả", "display(table('counts_demand_segment'))\ndisplay(table('series_statistics_descriptive').head())\nshow_figures('11_demand_segments', '14_intermittency')"),
        ("XYZ và ABC theo sản lượng", "display(table('counts_xyz_segment'))\ndisplay(table('counts_abc_segment'))\ndisplay(table('abc_xyz_cross'))\nshow_figures('12_xyz_abc', '13_volume_concentration')"),
        ("Outlier và missing — giữ nguyên dữ liệu", "display(table('outlier_by_series').sort_values('upper_outlier_count', ascending=False).head(10))\ndisplay(table('missing_values'))\nshow_figures('15_outliers', '16_missing_values')"),
        ("Ví dụ fit riêng từng training fold, không tái dùng nhãn toàn kỳ", "from src.segmentation import DemandSegmenter\nfold_counts = []\nfor cutoff in ['2023-01-02', '2023-07-03']:\n    fitted = DemandSegmenter().fit(history, training_end=cutoff)\n    assert fitted.fitted_until_ <= pd.Timestamp(cutoff)\n    counts = fitted.labels_.demand_segment.value_counts().rename_axis('segment').reset_index(name='series_count')\n    counts['training_end'] = cutoff\n    fold_counts.append(counts)\ndisplay(pd.concat(fold_counts, ignore_index=True))\ndisplay(Markdown('Hai cutoff chỉ minh họa API, chưa chọn lịch backtest hoặc model. Mỗi fold có nhãn fit riêng; transform chỉ gắn nhãn theo khóa.'))"),
    ])
    create("03_stockout_analysis.ipynb", "Zero sales, cờ hết hàng và giới hạn cầu quan sát", [
        ("Đếm quan sát và phân biệt zero/missing", "display(table('zero_stockout_cross'))\ndisplay(table('sales_by_in_stock'))\ndisplay(table('missing_values'))\nassert history.sales.isna().sum() == 0\nassert history.sales.eq(0).sum() == 40614\nshow_figures('08_zero_stockout_cross')"),
        ("Biến động availability theo tuần", "display(table('weekly_sales')[['date','zero_ratio','stockout_ratio']].head(12))\nshow_figures('07_zero_stockout_time')"),
        ("Khác biệt theo chuỗi và hierarchy", "display(table('stockout_by_series').sort_values('stockout_ratio', ascending=False).head(20))\ndisplay(table('by_StoreFormat')[['StoreFormat','series_count','zero_ratio','stockout_ratio']])\ndisplay(table('by_DepartmentGroup')[['DepartmentGroup','series_count','zero_ratio','stockout_ratio']])\ndisplay(Markdown('Tỷ lệ False không xác định lost demand. Chênh lệch nhóm có thể do danh mục hoặc chất lượng cờ; chưa có bằng chứng nhân quả. Kiểm thử raw/mask/downweight riêng trong Phase 4; không dùng cờ tương lai.'))"),
        ("Giữ dữ liệu gốc và tránh rò rỉ", "show_figures('16_missing_values')\nassert summary['historical_input_unchanged']\nassert summary['reference_unchanged']\ndisplay(Markdown('Không biến sales=0 thành missing. Không dùng stockout flag của tuần cần dự báo khi chưa biết. NaN do mask hoặc lag là giá trị tạo sau, khác missing gốc. Không dùng nhãn mô tả toàn kỳ để fit mô hình.'))"),
    ])


if __name__ == "__main__":
    main()
