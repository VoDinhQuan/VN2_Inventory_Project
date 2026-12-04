"""Compile a separate thesis release from unchanged experimental evidence."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
RUN = Path(__file__).resolve().parent
PAPER = ROOT / 'reports/thesis_release/20261204'
CANONICAL = ROOT / 'results/official_test/20261127T195727_7863611b'
REPRESENTATIVES = ['EXP01', 'EXP02', 'EXP03', 'EXP06S', 'EXP05S']


def sha(path: Path) -> str:
    with path.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def write(path: Path, body: str) -> None:
    with path.open('x', encoding='utf-8') as handle:
        handle.write(body)


def table(frame: pd.DataFrame) -> str:
    def fmt(value: object) -> str:
        return f'{value:.4f}' if isinstance(value, float) else str(value)
    return '\n'.join(['| ' + ' | '.join(frame.columns) + ' |',
                      '|' + '|'.join(['---'] * len(frame.columns)) + '|'] +
                     ['| ' + ' | '.join(fmt(v) for v in row) + ' |'
                      for row in frame.itertuples(index=False, name=None)])


def main() -> None:
    PAPER.mkdir(parents=True, exist_ok=True)
    (PAPER / 'tables').mkdir(exist_ok=True)
    (PAPER / 'figures').mkdir(exist_ok=True)
    comparison = pd.read_csv(CANONICAL / 'comparison.csv')
    reconciliation = []
    windows = []
    with sqlite3.connect((ROOT / 'database/vn2.sqlite3').as_uri() + '?mode=ro', uri=True) as connection:
        for row in comparison.itertuples():
            sql = """SELECT f.prediction,s.units FROM Forecasts f JOIN WeeklySales s
                USING(store_id,product_id) JOIN SimulationRuns r USING(run_id)
                WHERE r.experiment_id=? AND r.scope='official_test' AND f.quantile=-1
                  AND s.week_start=f.target_week"""
            actual = pd.read_sql_query(sql, connection, params=(row.experiment,))
            error = actual.prediction.to_numpy() - actual.units.to_numpy()
            observed = [len(actual), np.abs(error).mean(), np.sqrt(np.mean(error**2)),
                        np.abs(error).sum()/actual.units.sum(), error.mean()]
            recorded = [row.n, row.MAE, row.RMSE, row.WAPE, row.Bias]
            np.testing.assert_allclose(observed, recorded, rtol=0, atol=1e-8)
            cost = pd.read_sql_query("""SELECT SUM(v.holding_cost) holding,SUM(v.shortage_cost) shortage,
                SUM(v.lost_sales) lost,1.0*SUM(v.served)/SUM(v.demand) fill
                FROM SimulationResults v JOIN SimulationRuns r USING(run_id)
                WHERE r.experiment_id=? AND r.scope='official_test'
                  AND v.week_start BETWEEN r.score_start AND r.score_end""",
                connection, params=(row.experiment,)).iloc[0]
            np.testing.assert_allclose([cost.holding, cost.shortage, cost.lost, cost['fill']],
                [row.holding_cost, row.shortage_cost, row.lost_sales, row.fill_rate], rtol=0, atol=1e-8)
            window = pd.read_sql_query(sql + ' AND f.target_week BETWEEN r.score_start AND r.score_end',
                                       connection, params=(row.experiment,))
            window_error = window.prediction - window.units
            windows.append({'experiment': row.experiment, 'n': len(window),
                'MAE': float(window_error.abs().mean()),
                'RMSE': float(np.sqrt((window_error**2).mean())),
                'WAPE': float(window_error.abs().sum()/window.units.sum()),
                'Bias': float(window_error.mean())})
            reconciliation.append({'experiment': row.experiment,
                'max_forecast_difference': float(np.max(np.abs(np.array(observed)-recorded))),
                'max_cost_difference': float(np.max(np.abs(np.array(
                    [cost.holding, cost.shortage, cost.lost, cost['fill']])-
                    [row.holding_cost, row.shortage_cost, row.lost_sales, row.fill_rate])))})
    for name in ['weekly_costs.csv', 'forecast_metrics_horizon.csv']:
        shutil.copy2(CANONICAL / name, PAPER / 'tables' / name)
    comparison.to_csv(PAPER / 'tables/models_16.csv', index=False, mode='x')
    reps = comparison.set_index('experiment').loc[REPRESENTATIVES].reset_index()
    reps.to_csv(PAPER / 'tables/representatives_5.csv', index=False, mode='x')
    window_frame = pd.DataFrame(windows)
    window_frame.to_csv(PAPER / 'tables/forecast_score_window.csv', index=False, mode='x')
    sources = [CANONICAL / n for n in ['comparison.csv', 'weekly_costs.csv',
        'forecast_metrics_horizon.csv', 'manifest.json', 'official_parity.csv']]
    sources += [ROOT / 'database/vn2.sqlite3', ROOT / 'reports/thesis/GRADUATION_REPORT_DRAFT.md',
                ROOT / 'reports/graduation_final/evidence/20261203_final/render_02/bindings.json']
    write(RUN / 'experiment_reconciliation.json', json.dumps(reconciliation, indent=2))
    write(PAPER / 'source_ledger.json', json.dumps({
        'sources': {p.relative_to(ROOT).as_posix(): sha(p) for p in sources},
        'provenance': 'Existing frozen experiment, no retraining, replay, new orders or selection.',
        'legacy_draft_bindings': '55 bindings from preserved render_02; new experiment tables reconciled directly to SQLite.',
        'generated_tables': {p.relative_to(PAPER).as_posix(): sha(p) for p in (PAPER / 'tables').iterdir()},
    }, ensure_ascii=False, indent=2))
    cols = ['experiment', 'forecast_model', 'policy', 'score', 'holding_cost',
            'shortage_cost', 'fill_rate', 'cost_reduction', 'MAE']
    worse = comparison.loc[comparison.score.gt(comparison.loc[comparison.experiment.eq('EXP01'), 'score'].iloc[0])]
    summary = f'''# Tổng hợp kết quả thực nghiệm — phiên bản báo cáo 05/12/2026

Nguồn: run đóng băng `20261127T195727_7863611b`; các bảng gốc trong `results/official_test/`. SHA nguồn và bảng xuất ở `source_ledger.json`. Chi phí/fill được đối chiếu từ SimulationResults, sai số từ Forecasts JOIN WeeklySales bằng đúng cặp và target. Không tạo thí nghiệm mới.

**Bảng R.1. Năm cấu hình đại diện.** Chi phí EUR, MAE đơn vị/tuần/cặp; fill_rate và cost_reduction là tỷ lệ 0–1. Chi phí tuần 3–8; MAE pooled sáu origin × H1–H3.

{table(reps[cols])}

Croston có chi phí thấp nhất trong năm đại diện; cả bốn cấu hình ngoài Benchmark đều giảm fill rate so với Benchmark. Nhóm đại diện do phạm vi trình bày, không phải chọn hoặc tuning lại bằng Official Test. Các cấu hình ML không vượt trội đồng thời về sai số, chi phí và mức phục vụ.

**Bảng R.2. Toàn bộ 16 cấu hình, giữ cả kết quả bất lợi.** Cùng đơn vị/phạm vi Bảng R.1.

{table(comparison[cols])}

Có {len(worse)} cấu hình có chi phí lớn hơn Benchmark trong run này: {', '.join(worse.experiment)}. Không loại chúng khỏi báo cáo. EXP06/EXP07 trùng score; không suy rằng Safety Stock chắc chắn cải thiện chính sách. Kiểm toán khoa học và các findings cũ vẫn giữ trạng thái đã công bố.

**Bảng R.3. Sai số khi chỉ giữ target thuộc tuần chấm điểm 3–8.**

{table(window_frame.loc[window_frame.experiment.isin(REPRESENTATIVES)])}

MAE pooled của R.1 có 10.782 bản ghi/cấu hình (6×3×599); R.3 có 8.985 (15×599). Đây là nhiều dự báo cho cùng target từ các origin/horizon khác nhau, không phải các quan sát độc lập. Dashboard so sánh dùng phạm vi target tuần chấm điểm, vì vậy không đối chiếu số của hai scope như thể phải bằng nhau. Đơn vị Bias là đơn vị/cặp/tuần, dương là dự báo cao hơn thực tế; WAPE là tỷ lệ tổng sai số tuyệt đối/tổng lượng bán.

`tables/forecast_metrics_horizon.csv` giữ n, MAE, RMSE, WAPE, Bias, MASE theo H1–H3 đúng nguồn. `tables/weekly_costs.csv` giữ tuần 1–8, ghi riêng setup tuần 1–2; không cộng setup vào score tuần 3–8. Benchmark score 4.334 EUR và setup 913,8 EUR là số đã tái lập, không phải kết quả mới của release.

Giới hạn: doanh số quan sát là demand đầu vào mô phỏng VN2, không xác định cầu tiềm ẩn. Test đã có tiếp xúc qua tái lập benchmark/parity và có lịch sử correction; không gọi là holdout hoàn toàn chưa thấy. Không có Monte Carlo được triển khai; không khẳng định tối ưu toàn cục, tác động nhân quả hoặc khả năng tổng quát ngoài VN2.
'''
    write(PAPER / 'EXPERIMENT_SUMMARY.md', summary)

    ui = ['overview', 'analysis', 'forecast', 'compare', 'inventory', 'orders']
    captions = ['Tổng quan hệ thống', 'Phân tích dữ liệu', 'Dự báo nhu cầu',
                'So sánh mô hình', 'Quản lý tồn kho', 'Đề xuất đặt hàng']
    for name in ui:
        shutil.copy2(RUN / 'browser_final' / f'{name}_1440_top.png', PAPER / 'figures' / f'{name}.png')
    old_draft = ROOT / 'reports/thesis/GRADUATION_REPORT_DRAFT.md'
    body = old_draft.read_text('utf-8')
    # Rebase existing local Markdown links without changing the historical source.
    def rebase(match: re.Match[str]) -> str:
        target = match.group(1)
        if '://' in target or target.startswith('#'):
            return match.group(0)
        return '](' + Path(os.path.relpath((old_draft.parent / target).resolve(), PAPER)).as_posix() + ')'
    body = re.sub(r'\]\(([^)]+)\)', rebase, body)
    start = body.index('## 6.1. Phương pháp QA')
    end = body.index('## 6.2. Dữ liệu, model và tính đúng số', start)
    ui_execution = json.loads((RUN / 'live_ui_execution.json').read_text('utf-8'))
    assert ui_execution['exit_code'] == 0
    replacement = '''## 6.1. Phương pháp QA — cập nhật Graduation Release

Baseline giao diện `b3712b1c` được giữ nguyên. Bằng chứng full snapshot trước release có 336 pass, 0 fail/error/skip; XML được đối chiếu collection ID và exit0. Source thực thi/config/CSS hiện hành khớp snapshot. Đây là xác minh lại bằng chứng đã chạy, không nói full suite vừa chạy lại trong release. Full root giữ 333 pass, 2 fail và 1 error do 20 references thay vì 18; chưa đạt profile root. Hai UI design files giữ nguyên vì liên quan baseline/evidence và công cụ; không sửa frozen guard hoặc test.

Release chạy mới 44 test giao diện và 7 regression tests cho CLI kiểm inventory; cả hai profile đạt. Playwright chạy ứng dụng thật: sáu trang 1440×900, 45 thao tác và 12 CSV. Lượt browser đầu fail tại assertion legend chờ cố định; probe và bản harness riêng sửa đồng bộ bằng chờ trạng thái thật, giữ tiêu chí. Không sửa ứng dụng hay che log thất bại. QA đầy đủ và provenance tại `reports/final_release/20261204_b3712b1c/`.

'''
    body = body[:start] + replacement + body[end:]
    body = body.replace('Công cụ kiểm đã đối chiếu 165 bundles',
                        'Kiểm chứng trước release (giữ bằng chứng gốc) đã đối chiếu 165 bundles')
    body = body.replace('55 file website/cấu hình/launcher trong baseline giữ nguyên checksum.',
        'Source website/cấu hình/launcher giữ nguyên so với baseline release b3712b1c; không áp dụng tuyên bố 55 file bất biến của baseline giao diện cũ cho lần redesign Antigravity. Release kiểm mới SQLite integrity/FK và 372 registry hashes; SHA database 3d2c374a32bc3bdbdc9f774a4e68f63b20607a8f97d0356e8f8a60d3c3e5d4c7 không đổi.')
    notice = '\n> Phiên bản báo cáo riêng ngày 05/12/2026: kế thừa bản thảo gọn, cập nhật QA/UI và phụ lục release; bản nghiên cứu gốc giữ nguyên. APA7 vẫn tạm thời; chưa có mẫu trường hoặc duyệt GVHD. Bảng kết quả mới và phạm vi metric xem [EXPERIMENT_SUMMARY.md](EXPERIMENT_SUMMARY.md).\n\n'
    body = body.replace('\n', '\n' + notice, 1)
    gallery = '\n# Phụ lục R. Giao diện phần mềm chốt release\n\n'
    for index, (name, caption) in enumerate(zip(ui, captions), 1):
        gallery += f'**Hình R.{index}. {caption}, Chrome 1440×900. Nguồn: Playwright chạy trực tiếp trên baseline b3712b1c, run Graduation Release.**\n\n![{caption}](figures/{name}.png)\n\n'
    gallery += 'Ảnh hiển thị trạng thái mặc định; không thay thế bằng chứng filter, H1–H3, tab16, trace và CSV trong browser_final. Sơ đồ kiến trúc/ERD/luồng dự báo/đặt hàng ở `diagrams/`; manual, checklist và demo ở `docs/release/`.\n'
    write(PAPER / 'GRADUATION_REPORT_RELEASE.md', body + gallery)
    print('Separate thesis release compiled; experiments reconciled:', len(reconciliation))


if __name__ == '__main__':
    main()
