"""Finite-grid selection on earlier historical validation, followed by frozen evaluation."""
from pathlib import Path
from dataclasses import asdict
from datetime import datetime
from zoneinfo import ZoneInfo
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
import yaml
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from src.config import ROOT,KEYS
from src.eda import load_verified_history
from src.data_audit import sha256,reference_hashes
from src.optimization import HistoricalPolicyEvaluator,candidate_grid,select_candidates
from src.segmentation import DemandSegmenter


def main() -> None:
    """Persist selections before scoring evaluation; no test-data access."""
    config=yaml.safe_load((ROOT/'configs/policies/search.yaml').read_text())
    output=ROOT/'results/policy_validation'; output.mkdir(parents=True,exist_ok=True)
    data,provenance=load_verified_history(); before=reference_hashes()
    forecast_path=ROOT/'results/forecasting/oof_predictions.parquet'
    manifest=json.loads((ROOT/'results/forecasting/validation.json').read_text())
    hashes={k.replace('\\','/'):v for k,v in manifest['artifacts'].items()}
    if sha256(forecast_path)!=hashes['results/forecasting/oof_predictions.parquet']: raise ValueError('Forecast artifacts changed')
    oof=pd.read_parquet(forecast_path)
    oof=oof.loc[oof.model.isin([config['point_model'],*[f'lightgbm_quantile_{q}' for q in [.1,.5,.9]]])]
    evaluator=HistoricalPolicyEvaluator(data,oof,config); grid=candidate_grid(config)
    tuning=[]; paths=[]; explanations=[]
    def run(i,window,scope):
        summary,path,explanation=evaluator.run(grid[i],*window,scope)
        summary['candidate_id']=i
        for frame in [path,explanation]: frame['candidate_id']=i; frame['scope']=scope
        paths.append(path); explanations.append(explanation)
        print(scope,i,grid[i].family,round(summary['total_cost'],2),flush=True)
        return summary
    for i in range(len(grid)): tuning.append(run(i,config['tune_indices'],'tuning'))
    tuning=pd.DataFrame(tuning); tuning.to_csv(output/'tuning_grid.csv',index=False)
    selected=select_candidates(tuning)
    frozen={r.family:{'candidate_id':int(r.candidate_id),'spec':asdict(grid[int(r.candidate_id)])} for r in selected.itertuples()}
    frozen_path=output/'selected_before_evaluation.json'; frozen_path.write_text(json.dumps(frozen,indent=2))
    selected_hash=sha256(frozen_path)
    evaluation=pd.DataFrame([run(int(r.candidate_id),config['evaluation_indices'],'evaluation') for r in selected.itertuples()])
    evaluation.to_csv(output/'evaluation_comparison.csv',index=False)
    allpaths=pd.concat(paths,ignore_index=True); allpaths.to_parquet(output/'inventory_paths.parquet',index=False)
    pd.concat(explanations,ignore_index=True).to_parquet(output/'order_explanations.parquet',index=False)
    for boundary,state in evaluator.common.items():
        pd.DataFrame({'End Inventory':state.on_hand,'In Transit W+1':state.pipeline.get(state.week+1,state.zeros()),
                      'In Transit W+2':state.pipeline.get(state.week+2,state.zeros())}).reset_index().to_csv(output/f'common_initial_after_index{boundary}.csv',index=False)
    for scope,window in [('tuning',config['tune_indices']),('evaluation',config['evaluation_indices'])]:
        labels=DemandSegmenter().fit(data,training_end=evaluator.dates[window[0]-1]).labels_[KEYS+['demand_segment']]
        joined=allpaths.loc[allpaths.scope.eq(scope)].merge(labels,on=KEYS,validate='many_to_one')
        for level,group in [('sku',['candidate_id',*KEYS]),('pattern',['candidate_id','demand_segment'])]:
            records=[]
            for key,g in joined.groupby(group):
                if not isinstance(key,tuple): key=(key,)
                demand=g.Sales.sum()+g['Missed Sales'].sum()
                records.append({**dict(zip(group,key)),'holding_cost':g['Holding Cost'].sum(),'shortage_cost':g['Shortage Cost'].sum(),
                    'total_cost':g['Holding Cost'].sum()+g['Shortage Cost'].sum(),'lost_sales':g['Missed Sales'].sum(),
                    'fill_rate':g.Sales.sum()/demand if demand else np.nan,'average_inventory':g['End Inventory'].mean()})
            pd.DataFrame(records).to_csv(output/f'{scope}_metrics_{level}.csv',index=False)
    for scope,table in [('tuning',tuning),('evaluation',evaluation)]:
        fig,ax=plt.subplots(figsize=(11,6))
        for family,g in table.groupby('family'):
            ax.scatter(g.fill_rate*100,g.total_cost,label=family)
            for row in g.itertuples(): ax.annotate(str(row.candidate_id),(row.fill_rate*100,row.total_cost),fontsize=8)
        ax.set(title=f'Cost–service trade-off — {scope}, mô phỏng lịch sử',xlabel='Fill rate (%)',ylabel='Total cost (EUR / 20 tuần)')
        ax.legend(); fig.tight_layout(); fig.savefig(output/f'cost_service_{scope}.png'); fig.savefig(output/f'cost_service_{scope}.svg'); plt.close(fig)
    summary={'run_time':datetime.now(ZoneInfo('Asia/Saigon')).isoformat(),'input':provenance,'forecast_sha256':sha256(forecast_path),
        'config':config,'candidate_count':len(grid),'evaluated_family_winners':len(evaluation),'initial_state':'common MA13 simulated warmup',
        'selected_hash_before':selected_hash,'selection_unchanged_after_evaluation':sha256(frozen_path)==selected_hash,
        'reference_unchanged':before==reference_hashes(),'protocol_sha256':sha256(ROOT/'docs/PHASE7_PROTOCOL.md'),
        'code_hashes':{str(p.relative_to(ROOT)):sha256(p) for p in [ROOT/'src/optimization.py',ROOT/'src/order_explanation.py',ROOT/'src/policies/__init__.py',ROOT/'src/policies/official_benchmark.py',Path(__file__).resolve()]}}
    (output/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
    print(evaluation.sort_values('total_cost').to_string(index=False))


if __name__=='__main__': main()
