"""Deterministic historical MA26 what-if engine, isolated from Official Test artifacts."""
from dataclasses import dataclass,asdict
import math
import numpy as np
import pandas as pd
from src.config import HISTORY_END,KEYS
from src.inventory_engine import InventoryConfig,InventoryEngine
from src.inventory_state import InventoryState


@dataclass(frozen=True)
class Scenario:
    holding_cost: float=.2
    shortage_cost: float=1.
    lead_time: int=2
    safety_factor: float=0.
    coverage: float=3.
    quantile: float=.9
    policy: str='order_up_to'

    def validate(self) -> None:
        numbers=[self.holding_cost,self.shortage_cost,self.safety_factor,self.coverage,self.quantile]
        if not np.isfinite(numbers).all() or min(numbers[:4])<0 or not 0<self.quantile<1:
            raise ValueError('Chi phí/coverage/safety phải hữu hạn không âm; quantile nằm giữa 0 và 1.')
        if type(self.lead_time) is not int or not 1<=self.lead_time<=3:raise ValueError('Lead time hỗ trợ 1–3 tuần.')
        if self.policy not in {'fixed_wos','order_up_to','safety_stock','projected','quantile'}:raise ValueError('Policy không hỗ trợ.')


def _order(state: InventoryState, past: np.ndarray, spec: Scenario) -> pd.Series:
    """Use only columns already observed; no realized evaluation demand argument."""
    level=past[:,-26:].mean(axis=1)
    sigma=past[:,-26:].std(axis=1,ddof=1)
    position=state.inventory_position().to_numpy(dtype=float)
    projected=state.on_hand.to_numpy(dtype=float).copy()
    for offset in range(spec.lead_time):
        projected=np.maximum(projected+state.pipeline.get(state.week+1+offset,state.zeros()).to_numpy()-level,0)
    projected+=state.pipeline.get(state.week+1+spec.lead_time,state.zeros()).to_numpy()
    base=position;target=spec.coverage*level
    if spec.policy=='safety_stock':target+=spec.safety_factor*sigma*math.sqrt(spec.coverage)
    elif spec.policy=='projected':base=projected;target=spec.coverage*level+spec.safety_factor*sigma
    elif spec.policy=='quantile':base=projected;target=np.quantile(past[:,-26:],spec.quantile,axis=1)
    return pd.Series(np.ceil(np.maximum(target-base,0)).astype('int64'),index=state.index)


def simulate(history: pd.DataFrame, spec: Scenario, *, evaluation_weeks: int=8, warmup_weeks: int=26) -> dict:
    """26-week common warm-up rule with L-compatible pipeline; evaluate last N historical weeks.

    Coverage/safety/q are used only by applicable policies. MA26 has unlimited constant
    horizons; empirical weekly quantiles are not calibrated ML predictive intervals.
    """
    spec.validate()
    if history.empty or pd.to_datetime(history.week_start).max()>pd.Timestamp(HISTORY_END):
        raise ValueError('What-if chỉ chấp nhận historical observations, không Official Test.')
    if history.duplicated(['store_id','product_id','week_start']).any():raise ValueError('Trùng khóa lịch sử.')
    wide=history.pivot(index=['store_id','product_id'],columns='week_start',values='units').sort_index(axis=1)
    if wide.isna().any().any() or not np.isfinite(wide.to_numpy()).all() or (wide.to_numpy()<0).any() or (wide.to_numpy()%1!=0).any():
        raise ValueError('Chuỗi thiếu/âm/không hữu hạn: không tự điền giá trị để mô phỏng.')
    dates=pd.DatetimeIndex(wide.columns)
    if len(dates)<evaluation_weeks+warmup_weeks+26 or not np.all(np.diff(dates.values)==np.timedelta64(7,'D')):
        raise ValueError('Cần ít nhất 26 tuần donor + 26 warm-up + số tuần đánh giá, liên tục.')
    if type(evaluation_weeks) is not int or not 1<=evaluation_weeks<=26:raise ValueError('Số tuần đánh giá không hợp lệ.')
    values=wide.to_numpy(dtype=float);index=wide.index.set_names(KEYS)
    start=len(dates)-evaluation_weeks-warmup_weeks
    total=warmup_weeks+evaluation_weeks
    config=InventoryConfig(holding_cost=spec.holding_cost,shortage_cost=spec.shortage_cost,lead_time=spec.lead_time,
        horizon=total,last_order_week=total,score_start=warmup_weeks+1,week_zero=dates[start-1].strftime('%Y-%m-%d'))
    engine=InventoryEngine(config);state=InventoryState(0,pd.Series(0,index=index,dtype='int64'))
    warm=Scenario(lead_time=spec.lead_time,coverage=float(spec.lead_time+1))
    frames=[]
    for offset,position in enumerate(range(start,len(dates))):
        choice=warm if offset<warmup_weeks else spec
        order=_order(state,values[:,:position],choice)
        demand=pd.Series(values[:,position].astype('int64'),index=index)
        state,record=engine.step(state,demand,order)
        if offset>=warmup_weeks:frames.append(record.reset_index())
    records=pd.concat(frames,ignore_index=True)
    served=records.Sales.sum();lost=records['Missed Sales'].sum();holding=records['Holding Cost'].sum();shortage=records['Shortage Cost'].sum()
    return {'config':asdict(spec),'scope':'historical_what_if_not_official','records':records,
        'summary':{'total_cost':float(holding+shortage),'holding_cost':float(holding),'shortage_cost':float(shortage),
            'fill_rate':float(served/(served+lost)) if served+lost else np.nan,'lost_sales':int(lost),
            'average_inventory':float(records['End Inventory'].mean()),'terminal_pipeline':int(sum(x.sum() for x in state.pipeline.values()))},
        'evaluation_start':str(dates[-evaluation_weeks].date()),'evaluation_end':str(dates[-1].date()),'warmup_weeks':warmup_weeks}
