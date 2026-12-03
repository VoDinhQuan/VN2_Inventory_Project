"""Descriptive business rules and summaries only; no policy/model selection or fitting."""
from __future__ import annotations
import numpy as np
import pandas as pd
from . import data


def _vi(value: float, digits: int=1) -> str:
    if not np.isfinite(value):return 'chưa xác định'
    return f'{value:,.{digits}f}'.translate(str.maketrans(',.', '.,'))


def comparison_insights(frame: pd.DataFrame) -> list[str]:
    if frame.empty:return []
    cheap=frame.loc[frame.total_cost.idxmin()];served=frame.loc[frame.fill_rate.idxmax()] if frame.fill_rate.notna().any() else None
    fill=_vi(cheap.fill_rate*100)+'%' if np.isfinite(cheap.fill_rate) else 'chưa xác định (tổng nhu cầu bằng 0)'
    lines=[f'{cheap.experiment_id} có chi phí thấp nhất trong bảng: {_vi(cheap.total_cost)} EUR; mức phục vụ {fill}.']
    if served is not None:lines.append(f'{served.experiment_id} có mức phục vụ cao nhất: {_vi(served.fill_rate*100)}%; chi phí {_vi(served.total_cost)} EUR.')
    if served is not None and cheap.experiment_id!=served.experiment_id:lines.append('Chi phí thấp nhất và mức phục vụ cao nhất thuộc hai cấu hình khác nhau; đây là đánh đổi, không có một mô hình tốt nhất cho mọi mục tiêu.')
    return lines


def inventory_status(frame: pd.DataFrame) -> pd.Series:
    """Observed simulation-week status; never an invented future-risk probability."""
    return pd.Series(np.select([frame.lost_sales.gt(0),frame.demand.eq(0)],
        ['Có nhu cầu chưa đáp ứng','Không phát sinh nhu cầu'],default='Đáp ứng đủ trong tuần'),index=frame.index)


def order_status(frame: pd.DataFrame) -> pd.Series:
    risk=frame.projected_lead_lost.gt(0)|frame.shortage_risk_units.gt(0)
    return pd.Series(np.select([risk,frame.Orders.gt(0)],['Nguy cơ thiếu theo dự báo','Cần bổ sung'],
                              default='Chưa cần đặt thêm'),index=frame.index)


def forecast_at_snapshot(stamp: data.Revision, run_id: str, week: str) -> pd.DataFrame:
    """No forecast available at a terminal origin means NA, not zero demand."""
    return data.query('SELECT store_id,product_id,prediction AS forecast_next FROM Forecasts WHERE run_id=? AND forecast_origin=? AND horizon=1 AND quantile=-1',
                      (run_id,week),stamp)


def choose_row(frame: pd.DataFrame, positions: list[int]) -> pd.Series:
    """Dataframe events refer to input positions, including after client-side sorting."""
    if frame.empty:raise ValueError('Không có dòng để giải thích.')
    position=positions[0] if positions else 0
    if position<0 or position>=len(frame):raise ValueError('Dòng lựa chọn không còn trong bộ lọc.')
    return frame.iloc[position]


def benchmark_comparison(frame: pd.DataFrame, run_id: str) -> tuple[pd.DataFrame, float]:
    """Describe stored results on one scoring scope; never select a research winner."""
    selected = frame.loc[frame.run_id.eq(run_id)]
    reference = frame.loc[frame.experiment_id.eq('EXP01')]
    if selected.empty or reference.empty:
        return pd.DataFrame(), float('nan')
    board = pd.concat([reference, selected]).drop_duplicates('run_id').copy()
    board['method_label'] = board.experiment_id + ' · ' + board.model_name
    base = float(reference.iloc[0].total_cost)
    reduction = 1 - float(selected.iloc[0].total_cost) / base if base > 0 else float('nan')
    return board, reduction


def historical_rankings(history: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Aggregate only the supplied, already scoped historical observations."""
    rankings = []
    for key in ['product_id', 'store_id']:
        ranked = history.groupby(key, as_index=False).units.sum()
        ranked = ranked.sort_values(['units', key], ascending=[False, True]).head(10)
        ranked[key] = ranked[key].astype(str)
        rankings.append(ranked)
    return rankings[0], rankings[1]


def filter_order_candidates(frame: pd.DataFrame, only_positive: bool) -> pd.DataFrame:
    """Filter the workbench view; the full VN2 submission is built separately."""
    return frame.loc[frame.Orders.gt(0)].copy() if only_positive else frame.copy()


def replay_runtime() -> pd.DataFrame:
    """Recorded global replay seconds, not isolated per-model inference latency."""
    folder = data.official_run_dir()
    raw = data.csv(f'results/official_test/{folder}/decision_runtime.csv') if folder else pd.DataFrame()
    if raw.empty:
        return pd.DataFrame()
    return (raw.loc[~raw.experiment.eq('__shared_quantile__')]
            .groupby('experiment', as_index=False)
            .agg(decision_runtime_s=('seconds', 'sum'), decision_count=('week', 'nunique'))
            .rename(columns={'experiment': 'experiment_id'}))
