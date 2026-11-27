"""Budgeted global direct ML experiment; Official Test never loaded."""
from pathlib import Path
import sys,json
from datetime import datetime
from zoneinfo import ZoneInfo
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
import optuna
import yaml
from src.config import ROOT
from src.eda import load_verified_history
from src.data_audit import reference_hashes,sha256
from src.forecasting import feature_panel
from src.model_training import fit_model,predict
from src.model_registry import save_bundle
from src.explainability import explain
from src.models.quantile_model import rearrange


def main() -> None:
    """Tune within initial training, freeze params, export all OOF/final bundles."""
    config=yaml.safe_load((ROOT/'configs/models/experiment.yaml').read_text())
    data,provenance=load_verified_history(); before=reference_hashes()
    dates=sorted(data.date.unique()); output=ROOT/'results/forecasting'; output.mkdir(parents=True,exist_ok=True)
    models=ROOT/'models/phase6'; models.mkdir(parents=True,exist_ok=True)
    cache={}
    for method in config['methods']:
        for scaling in config['scaling']:
            print('Building causal panel',method,scaling,flush=True)
            panel=feature_panel(data,method,scaling)
            cache[method,scaling]=panel
    allowed_dates=[dates[i] for i in range(52,157,4)]
    raw=cache['raw',False]; selected={}
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    for family in ['lightgbm','catboost']:
        def objective(trial):
            params=({'num_leaves':trial.suggest_categorical('num_leaves',[7,15]),'learning_rate':trial.suggest_float('learning_rate',.04,.1)}
                    if family=='lightgbm' else {'depth':trial.suggest_categorical('depth',[3,5]),'learning_rate':trial.suggest_float('learning_rate',.04,.1)})
            scores=[]
            for i in config['tuning_origin_indices']:
                for h in [1,2,3]:
                    part=raw.loc[raw.horizon.eq(h)]
                    train=part.loc[part.forecast_origin.isin(allowed_dates)]
                    bundle=fit_model(train,dates[i],family,params)
                    valid=part.loc[part.forecast_origin.eq(dates[i])]
                    scores.append(float(np.abs(predict(bundle,valid)-valid.target_observed).mean()))
            return float(np.mean(scores))
        study=optuna.create_study(direction='minimize',sampler=optuna.samplers.TPESampler(seed=config['seed'],n_startup_trials=1))
        study.optimize(objective,n_trials=config['trials_per_family'],timeout=config['study_timeout_seconds'])
        selected[family]=study.best_params
        study.trials_dataframe().to_csv(output/f'optuna_{family}.csv',index=False)
        print('Tuned',family,selected[family],flush=True)
    (output/'selected_params.json').write_text(json.dumps(selected,indent=2))
    records=[]; importances=[]; explanations=[]; curves=[]; fits=[]; crossing=0
    for family in ['lightgbm','catboost']:
        for (method,scaling),panel in cache.items():
            name=f'{family}_{method}_scale{int(scaling)}'
            for h in [1,2,3]:
                part=panel.loc[panel.horizon.eq(h)]; training=part.loc[part.forecast_origin.isin(allowed_dates)]
                for i in range(116,154):
                    if (i-116)%config['refit_every']==0:
                        bundle=fit_model(training,dates[i],family,selected[family]); fits.append({'model':name,'horizon':h,'cutoff':str(dates[i]),'trees':bundle['iterations'],'training_rows':bundle['training_rows']})
                        save_bundle(models/f'{name}_h{h}_origin{i}.joblib',bundle)
                        curves.append({'model':name,'horizon':h,'cutoff':str(dates[i]),'history':bundle['curve']})
                    rows=part.loc[part.forecast_origin.eq(dates[i])]
                    result=rows[['Store','Product','forecast_origin','target_week','horizon','target_observed']].rename(columns={'target_observed':'actual'}).copy()
                    result['prediction']=predict(bundle,rows); result['model']=name; result['fit_cutoff']=bundle['cutoff']; result['quantile']=np.nan
                    records.append(result)
                if h==1:
                    sample=rows.iloc[np.linspace(0,len(rows)-1,min(256,len(rows)),dtype=int)]
                    importance,shap=explain(bundle,sample); importance['model']=name; importance['horizon']=h
                    importances.append(importance); shap.to_csv(output/f'shap_{name}_h1.csv',index=False)
                    sample[['Store','Product','forecast_origin']].to_csv(output/f'shap_rows_{name}_h1.csv',index=False)
                final=fit_model(training,dates[-1],family,selected[family]); save_bundle(models/f'{name}_h{h}_final.joblib',final)
            print('Completed',name,flush=True)
    for h in [1,2,3]:
        part=raw.loc[raw.horizon.eq(h)]; train=part.loc[part.forecast_origin.isin(allowed_dates)]
        for i in range(116,154):
            if (i-116)%config['refit_every']==0:
                bundles=[fit_model(train,dates[i],'lightgbm',selected['lightgbm'],quantile=q) for q in config['quantiles']]
                for q,b in zip(config['quantiles'],bundles): save_bundle(models/f'quantile{q}_h{h}_origin{i}.joblib',b)
            rows=part.loc[part.forecast_origin.eq(dates[i])]
            uncorrected=np.column_stack([predict(b,rows) for b in bundles]); corrected,n=rearrange(uncorrected); crossing+=n
            for j,q in enumerate(config['quantiles']):
                result=rows[['Store','Product','forecast_origin','target_week','horizon','target_observed']].rename(columns={'target_observed':'actual'}).copy()
                result['prediction']=corrected[:,j]; result['prediction_raw']=uncorrected[:,j]; result['quantile']=q
                result['model']=f'lightgbm_quantile_{q}'; result['fit_cutoff']=bundles[j]['cutoff']; records.append(result)
        for q in config['quantiles']:
            save_bundle(models/f'quantile{q}_h{h}_final.joblib',fit_model(train,dates[-1],'lightgbm',selected['lightgbm'],quantile=q))
        print('Completed quantiles H',h,flush=True)
    oof=pd.concat(records,ignore_index=True); oof.to_parquet(output/'oof_predictions.parquet',index=False)
    pd.concat(importances).to_csv(output/'feature_importance.csv',index=False)
    pd.DataFrame(fits).to_csv(output/'fit_log.csv',index=False)
    (output/'learning_curves.json').write_text(json.dumps(curves))
    summary={'run_time':datetime.now(ZoneInfo('Asia/Saigon')).isoformat(),'input':provenance,'config':config,'selected_params':selected,
             'crossing_rows_before_rearrangement':crossing,'quantile_vectors':599*38*3,'oof_rows':len(oof),
             'reference_unchanged':before==reference_hashes(),'protocol_sha256':sha256(ROOT/'docs/PHASE6_PROTOCOL.md'),
             'model_bundles':len(list(models.glob('*.joblib'))),
             'code_hashes':{str(p.relative_to(ROOT)):sha256(p) for p in [ROOT/'src/forecasting.py',ROOT/'src/model_training.py',Path(__file__).resolve()]}}
    (output/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
    print('Finished',summary['oof_rows'],'rows',flush=True)


if __name__=='__main__': main()
