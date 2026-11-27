"""Separate cost sensitivity and properly warmed historical lead-time scenarios."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from src.config import ROOT,KEYS
from src.experiment_tracking import verify_frozen
from src.eda import load_verified_history
from src.baselines import forecast
from src.inventory_engine import InventoryEngine,InventoryConfig
from src.inventory_state import InventoryState


def run_sensitivity(run: Path) -> None:
    """No policy or model retuning in response to scenario scores."""
    verify_frozen(run); output=ROOT/'results/sensitivity'/run.name; output.mkdir(parents=True,exist_ok=True)
    states=pd.read_parquet(run/'inventory_paths.parquet'); scored=states.loc[states.Week.ge(3)]
    rows=[]
    for exp,g in scored.groupby('experiment'):
        for holding in [.1,.2,.4]:
            for shortage in [.5,1.,2.]:
                rows.append({'experiment':exp,'holding_cost':holding,'shortage_cost':shortage,
                    'score':holding*g['End Inventory'].sum()+shortage*g['Missed Sales'].sum(),
                    'scope':'fixed_decisions_cost_recalculation_not_reoptimized'})
    table=pd.DataFrame(rows); table.to_csv(output/'cost_sensitivity.csv',index=False)
    for exp in table.experiment.unique():
        p=table.loc[table.experiment.eq(exp)].pivot(index='holding_cost',columns='shortage_cost',values='score')
        fig,ax=plt.subplots(figsize=(7,5)); im=ax.imshow(p.to_numpy(),aspect='auto',cmap='YlOrRd')
        for i in range(3):
            for j in range(3): ax.text(j,i,f'{p.iloc[i,j]:,.1f}',ha='center',va='center')
        ax.set(xticks=range(3),xticklabels=p.columns,yticks=range(3),yticklabels=p.index,
               xlabel='Shortage EUR/đơn vị',ylabel='Holding EUR/đơn vị-tuần',title=f'{exp}: giữ nguyên đơn đã khóa')
        fig.colorbar(im,ax=ax,label='Chi phí Week3–8 (EUR)'); fig.tight_layout(); fig.savefig(output/f'heatmap_{exp}.png'); plt.close(fig)
    data,_=load_verified_history(); wide=data.pivot(index=KEYS,columns='date',values='sales').sort_index(axis=1)
    values=wide.to_numpy(dtype=float); dates=list(wide.columns); results=[]
    for lead in [1,2,3]:
        start=123; warm=26
        engine=InventoryEngine(InventoryConfig(lead_time=lead,horizon=34,last_order_week=34,score_start=27,week_zero=str(dates[start-1].date())))
        state=InventoryState(0,pd.Series(0,index=wide.index)); frames=[]
        for t in range(start,157):
            model='ma_13' if t<149 else 'ma_26'
            f=forecast(values[:,:t],model,horizon=lead+1)
            order=pd.Series(np.ceil(np.maximum(f.sum(axis=1)-state.inventory_position().to_numpy(),0)),index=wide.index)
            state,frame=engine.step(state,pd.Series(values[:,t],index=wide.index),order)
            frame['phase']='warmup' if t<149 else 'evaluation'; frame['lead_time']=lead; frames.append(frame.reset_index())
        path=pd.concat(frames,ignore_index=True); path.to_parquet(output/f'lead{lead}_paths.parquet',index=False)
        g=path.loc[path.phase.eq('evaluation')]
        results.append({'lead_time':lead,'protection_period':lead+1,'holding_cost':g['Holding Cost'].sum(),
                        'shortage_cost':g['Shortage Cost'].sum(),'total_cost':g['Holding Cost'].sum()+g['Shortage Cost'].sum(),
                        'terminal_pipeline':(state.inventory_position()-state.on_hand).sum(),
                        'scope':'historical_MA26_what_if_26week_warmup_not_official'})
    pd.DataFrame(results).to_csv(output/'lead_time_sensitivity.csv',index=False)


if __name__=='__main__': run_sensitivity(Path(sys.argv[1]))
