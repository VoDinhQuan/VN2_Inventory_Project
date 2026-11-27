"""Historical expanding-window OOF and common-state inventory validation."""
import numpy as np
import pandas as pd
from .baselines import forecast
from .config import KEYS
from .segmentation import DemandSegmenter
from .inventory_engine import InventoryEngine, InventoryConfig
from .inventory_state import InventoryState


def rolling_predictions(data: pd.DataFrame, config: dict) -> pd.DataFrame:
    """Build balanced H1–H3 predictions, fitting pattern/MASE only inside each origin."""
    wide=data.pivot(index=KEYS,columns='date',values='sales').sort_index(axis=1)
    if len(wide.columns)!=config['initial_training']+config['validation_weeks']:
        raise ValueError('Split does not match history')
    models=['naive',*[f'ma_{w}' for w in config['moving_average_windows']], 'seasonal_naive','croston','sba','ets_ann']
    chunks=[]; values=wide.to_numpy(dtype=float); dates=wide.columns
    for origin in range(config['initial_training']-1,len(dates)-max(config['horizons'])):
        train=values[:,:origin+1]
        labels=DemandSegmenter().fit(data,training_end=dates[origin]).labels_.set_index(KEYS).reindex(wide.index)
        scale=np.abs(np.diff(train,axis=1)).mean(axis=1)
        for model in models:
            p=forecast(train,model,3,config['alpha'])
            for h in config['horizons']:
                row=wide.index.to_frame(index=False)
                row['model']=model; row['forecast_origin']=dates[origin]; row['training_cutoff']=dates[origin]
                row['horizon']=h; row['target_week']=dates[origin+h]
                row['prediction']=p[:,h-1]; row['actual']=values[:,origin+h]; row['mase_scale']=scale
                row['demand_pattern']=labels.demand_segment.to_numpy()
                row['all_zero_train']=(train==0).all(axis=1)
                chunks.append(row)
    return pd.concat(chunks,ignore_index=True)


def inventory_validation(data: pd.DataFrame, config: dict, models: list[str]) -> tuple[pd.DataFrame,pd.DataFrame]:
    """Shared26week MA13 warmup; model-specific fixed policy on40validation weeks."""
    wide=data.pivot(index=KEYS,columns='date',values='sales').sort_index(axis=1)
    values=wide.to_numpy(dtype=float); initial=config['initial_training']; warm=config['warmup_weeks']; start=initial-warm
    engine=InventoryEngine(InventoryConfig(horizon=warm+config['validation_weeks'],last_order_week=warm+config['validation_weeks'],score_start=warm+1,week_zero=str(wide.columns[start-1].date())))
    summaries=[]; records=[]
    for model in models:
        state=InventoryState(0,pd.Series(0,index=wide.index)); frames=[]
        for week,t in enumerate(range(start,len(wide.columns)),1):
            pred=forecast(values[:,:t],'ma_13' if t<initial else model,3,config['alpha'])
            target=pred.sum(axis=1)
            order=pd.Series(np.ceil(np.maximum(target-state.inventory_position().to_numpy(),0)),index=wide.index)
            state,frame=engine.step(state,pd.Series(values[:,t],index=wide.index),order)
            frame['model']=model; frame['phase']='warmup' if t<initial else 'validation'
            frames.append(frame.reset_index())
        path=pd.concat(frames,ignore_index=True); scored=path.loc[path.phase.eq('validation')]
        summaries.append({'model':model,'holding_cost':scored['Holding Cost'].sum(),'shortage_cost':scored['Shortage Cost'].sum(),
                          'total_cost':scored['Holding Cost'].sum()+scored['Shortage Cost'].sum(),
                          'lost_sales':scored['Missed Sales'].sum(),'fill_rate':scored.Sales.sum()/(scored.Sales.sum()+scored['Missed Sales'].sum()),
                          'average_inventory':scored['End Inventory'].mean(),'order_quantity':scored.Orders.sum(),
                          'terminal_pipeline':(state.inventory_position()-state.on_hand).sum(), 'scope':'historical_simulation_not_official'})
        records.append(path)
    return pd.DataFrame(summaries),pd.concat(records,ignore_index=True)
