"""Frozen ablation contrasts plus diagnostic five-fold historical stability."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from src.config import ROOT,KEYS
from src.eda import load_verified_history
from src.baselines import forecast
from src.inventory_state import InventoryState
from src.inventory_engine import InventoryEngine,InventoryConfig
from src.policies import PolicySpec,decide
from src.policies.official_benchmark import OfficialBenchmark
from src.experiment_tracking import verify_frozen


def run_ablation(run: Path) -> None:
    """No configuration selection from these post-test diagnostics."""
    config=verify_frozen(run)['config']; output=ROOT/'results/ablation'/run.name; output.mkdir(parents=True,exist_ok=True)
    comparison=pd.read_csv(run/'comparison.csv').set_index('experiment')
    pairs=[('EXP04','EXP06','masking, LightGBM/no-scale'),('EXP04','EXP04S','scaling, LightGBM/raw'),
           ('EXP06','EXP06S','scaling, LightGBM/mask'),('EXP05','EXP05S','scaling, CatBoost/raw'),
           ('EXP05S','EXP05MS','masking, CatBoost/scale'),('EXP06','EXP07','safety k0 negative control'),
           ('EXP06','EXP08','quantile hybrid policy'),('EXP08','EXP08N','no updated stock flags'),
           ('EXP04','EXP05','model family/raw/no-scale')]
    contrasts=[]
    for a,b,label in pairs:
        contrasts.append({'reference':a,'variant':b,'contrast':label,'cost_difference':comparison.loc[b,'score']-comparison.loc[a,'score'],
                          'fill_rate_difference':comparison.loc[b,'fill_rate']-comparison.loc[a,'fill_rate'],
                          'MAE_difference':comparison.loc[b,'MAE']-comparison.loc[a,'MAE']})
    pd.DataFrame(contrasts).to_csv(output/'official_ablation.csv',index=False)
    data,_=load_verified_history(); wide=data.pivot(index=KEYS,columns='date',values='sales').sort_index(axis=1)
    index=wide.index; values=wide.to_numpy(dtype=float); dates=list(wide.columns)
    flags=data.pivot(index=KEYS,columns='date',values='in_stock').reindex(index)
    master=data.drop_duplicates(KEYS).set_index(KEYS).reindex(index)
    oof=pd.concat([pd.read_parquet(ROOT/'results/forecasting/oof_predictions.parquet'),pd.read_parquet(ROOT/'results/baselines/oof_predictions.parquet')],ignore_index=True)
    cache={}
    for (model,origin),g in oof.groupby(['model','forecast_origin'],sort=False):
        cache[model,pd.Timestamp(origin)]=g.pivot(index=KEYS,columns='horizon',values='prediction').reindex(index).to_numpy(dtype=float)
    common={}; warm_engine=InventoryEngine(InventoryConfig(horizon=66,last_order_week=66,score_start=1,week_zero=str(dates[90].date())))
    state=InventoryState(0,pd.Series(0,index=index))
    starts=[117,125,133,141,149]
    for t in range(91,149):
        f=forecast(values[:,:t],'ma_13'); q=pd.Series(np.ceil(np.maximum(f.sum(axis=1)-state.inventory_position().to_numpy(),0)),index=index)
        state,_=warm_engine.step(state,pd.Series(values[:,t],index=index),q)
        if t+1 in starts: common[t+1]=state.copy()
    official=OfficialBenchmark(); rows=[]
    for start in starts:
        end=start+7; engine=InventoryEngine(InventoryConfig(horizon=66,last_order_week=end-2-90,score_start=1,week_zero=str(dates[90].date())))
        for e in config['experiments']:
            if e.get('flags')=='frozen_week0': continue
            state=common[start].copy(); cost=0.; setup=0.; lost=0.; served=0.
            for t in range(start,end+1):
                if t>end-2: order=state.zeros()
                elif e['model']=='official':
                    s=wide.iloc[:,:t].copy(); s.columns=s.columns.strftime('%Y-%m-%d'); availability=flags.iloc[:,:t].copy(); availability.columns=s.columns
                    order=official(s,availability,master,state)
                else:
                    f=cache[e['model'],dates[t-1]]
                    q={a:cache[f'lightgbm_quantile_{a}',dates[t-1]] for a in [.1,.5,.9]}
                    spec=PolicySpec(e['policy'],e.get('coverage',3),config['safety_factor'],config['quantile'])
                    order=decide(spec,state,f,q).Orders
                state,frame=engine.step(state,pd.Series(values[:,t],index=index),order)
                c=float((frame['Holding Cost']+frame['Shortage Cost']).sum())
                if t<start+2: setup+=c
                else: cost+=c; lost+=frame['Missed Sales'].sum(); served+=frame.Sales.sum()
            rows.append({'experiment':e['id'],'fold_start':str(dates[start].date()),'score_6weeks':cost,'setup_2weeks':setup,
                         'fill_rate_6weeks':served/(served+lost) if served+lost else np.nan,'scope':'historical_diagnostic_not_independent'})
    stability=pd.DataFrame(rows)
    benchmark=stability.loc[stability.experiment.eq('EXP01'),['fold_start','score_6weeks']].rename(columns={'score_6weeks':'benchmark_score'})
    stability=stability.merge(benchmark,on='fold_start',validate='many_to_one')
    stability['cost_reduction']=1-stability.score_6weeks/stability.benchmark_score
    stability.to_csv(output/'rolling_stability.csv',index=False)
    stability.groupby('experiment').cost_reduction.agg(['mean','std','min','max']).to_csv(output/'stability_summary.csv')


if __name__=='__main__': run_ablation(Path(sys.argv[1]))
