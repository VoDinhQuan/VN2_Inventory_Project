"""Chronological finite-grid policy selection and common-state historical evaluation."""
from dataclasses import asdict
import numpy as np
import pandas as pd
from .policies import PolicySpec,decide,project_inventory
from .policies.official_benchmark import OfficialBenchmark
from .order_explanation import explain_orders
from .baselines import forecast
from .inventory_engine import InventoryEngine,InventoryConfig
from .inventory_state import InventoryState
from .config import KEYS


def candidate_grid(config: dict) -> list[PolicySpec]:
    """Declared22candidates, no search expansion after seeing evaluation costs."""
    return [PolicySpec('official',4.)]+[PolicySpec('fixed_wos',c) for c in config['coverage_wos']]+[
        PolicySpec('order_up_to',c) for c in config['coverage_order_up_to']]+[
        PolicySpec('safety_stock',3,k) for k in config['safety_factors']]+[
        PolicySpec('projected',c,k) for c in config['projected_coverage'] for k in config['safety_factors']]+[
        PolicySpec('quantile',quantile=q) for q in config['quantiles']]


def select_candidates(table: pd.DataFrame) -> pd.DataFrame:
    """Min-cost candidate per family, deterministic tie order. Only tuning rows accepted."""
    if not table.scope.eq('tuning').all(): raise ValueError('Selection requires tuning results only')
    return table.sort_values(['total_cost','candidate_id'],kind='stable').groupby('family',sort=True).head(1).sort_values('family')


class HistoricalPolicyEvaluator:
    """Evaluation wrapper holds demand privately; policy input is forecast/state only."""
    def __init__(self,data: pd.DataFrame,oof: pd.DataFrame,config: dict):
        if data.date.max()>pd.Timestamp('2024-04-08'): raise ValueError('Official Test forbidden')
        self.config=config
        self.wide=data.pivot(index=KEYS,columns='date',values='sales').sort_index(axis=1)
        self.flags=data.pivot(index=KEYS,columns='date',values='in_stock').reindex(self.wide.index)
        self.master=data.drop_duplicates(KEYS).set_index(KEYS)[['ProductGroup','Division','Department','DepartmentGroup','StoreFormat','Format']].reindex(self.wide.index)
        self.values=self.wide.to_numpy(dtype=float); self.dates=list(self.wide.columns)
        self.start=config['warmup_start_index']; self.offset=self.start-1
        self.forecasts={}
        for (model,origin),g in oof.groupby(['model','forecast_origin'],sort=False):
            p=g.pivot(index=KEYS,columns='horizon',values='prediction').reindex(self.wide.index)
            if list(p.columns)!=[1,2,3] or p.isna().any().any(): raise ValueError('Incomplete OOF forecasts')
            self.forecasts[model,pd.Timestamp(origin)]=p.to_numpy(dtype=float)
        self.official=OfficialBenchmark()
        self.common={}; self._warmup()

    def engine(self,last_decision: int) -> InventoryEngine:
        """Absolute global week numbers match common warmup pipeline schedule."""
        return InventoryEngine(InventoryConfig(horizon=66,last_order_week=last_decision-self.offset,
             score_start=1,week_zero=str(self.dates[self.offset].date())))

    def _warmup(self) -> None:
        engine=self.engine(156); state=InventoryState(0,pd.Series(0,index=self.wide.index))
        for t in range(self.start,137):
            f=forecast(self.values[:,:t],'ma_13')
            order=pd.Series(np.ceil(np.maximum(f.sum(axis=1)-state.inventory_position().to_numpy(),0)),index=state.index)
            state,_=engine.step(state,pd.Series(self.values[:,t],index=state.index),order)
            if t in [116,136]: self.common[t]=state.copy()

    def run(self,spec: PolicySpec,start: int,end: int,scope: str) -> tuple[dict,pd.DataFrame,pd.DataFrame]:
        """Common snapshot before each segment; last2weeks have no new decisions."""
        state=self.common[start-1].copy(); engine=self.engine(end-2)
        records=[]; explanations=[]
        for t in range(start,end+1):
            origin=self.dates[t-1]
            if t<=end-2:
                f=self.forecasts[self.config['point_model'],origin]
                q={a:self.forecasts[f'lightgbm_quantile_{a}',origin] for a in [.1,.5,.9]}
                if spec.family=='official':
                    sales=self.wide.iloc[:,:t].copy(); sales.columns=sales.columns.strftime('%Y-%m-%d')
                    flags=self.flags.iloc[:,:t].copy(); flags.columns=sales.columns
                    order=self.official(sales,flags,self.master,state)
                    explanation=pd.DataFrame({'Orders':order,'on_hand':state.on_hand,
                        'pipeline':state.inventory_position()-state.on_hand},index=state.index)
                    own_forecast=self.official.last_forecast[:,:3]
                    projected,lost=project_inventory(state,own_forecast)
                    for h in range(3): explanation[f'forecast_h{h+1}']=own_forecast[:,h]
                    explanation['inventory_position']=state.inventory_position()
                    explanation['projected_before_receipt']=projected
                    explanation['projected_lead_lost']=lost
                    explanation['target_inventory']=self.official.last_target
                    explanation['inventory_base']=state.inventory_position()
                    explanation['shortage_risk_units']=np.maximum(own_forecast[:,2]-projected-order.to_numpy(),0)
                    explanation['reason_vi']='Hàm benchmark VN2 nguyên bản: seasonal MA13, coverage4, trừ inventory position, round.'
                    explanation['forecast_origin']=origin; explanation['receipt_week']=origin+pd.Timedelta(weeks=3)
                else:
                    explanation=explain_orders(decide(spec,state,f,q),spec,origin); order=explanation.Orders
                explanation['decision_index']=t
                explanations.append(explanation.reset_index())
            else: order=state.zeros()
            state,frame=engine.step(state,pd.Series(self.values[:,t],index=state.index),order)
            frame['history_index']=t; records.append(frame.reset_index())
        path=pd.concat(records,ignore_index=True); demand=path.Sales.sum()+path['Missed Sales'].sum()
        holding=float(path['Holding Cost'].sum()); shortage=float(path['Shortage Cost'].sum())
        summary={**asdict(spec),'scope':scope,'total_cost':holding+shortage,'holding_cost':holding,'shortage_cost':shortage,
            'fill_rate':float(path.Sales.sum()/demand) if demand else np.nan,'lost_sales':int(path['Missed Sales'].sum()),
            'average_inventory':float(path['End Inventory'].mean()),'total_orders':int(path.Orders.sum()),
            'terminal_pipeline':int((state.inventory_position()-state.on_hand).sum()),'demand_units':int(demand)}
        return summary,path,pd.concat(explanations,ignore_index=True)
