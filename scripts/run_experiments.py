"""Preflight, freeze, sequential Official Test, then immutable scientific diagnostics."""
from pathlib import Path
import sys,json,time,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from src.config import ROOT,KEYS
from src.data_audit import sha256
from src.eda import load_verified_history
from src.metrics import grouped_metrics
from src.experiment_tracking import freeze_experiment,verify_frozen,append_event
from scripts.run_official_test import run_official
from scripts.run_ablation import run_ablation
from scripts.run_sensitivity import run_sensitivity


def summarize(run: Path) -> None:
    """Report predefined metrics; this function never changes forecasts or decisions."""
    config=verify_frozen(run)['config']; paths=pd.read_parquet(run/'inventory_paths.parquet')
    predictions=pd.read_parquet(run/'forecasts.parquet'); actual=pd.read_parquet(run/'revealed_actuals.parquet')
    history,_=load_verified_history()
    scale=history.sort_values(KEYS+['date']).groupby(KEYS).sales.apply(lambda s: s.astype(float).diff().abs().mean()).rename('mase_scale').reset_index()
    predictions=predictions.merge(actual[KEYS+['date','sales']].rename(columns={'date':'target_week','sales':'actual'}),on=KEYS+['target_week'],validate='many_to_one')
    predictions=predictions.merge(scale,on=KEYS,validate='many_to_one'); predictions['model']=predictions.experiment
    predictions['forecast_valid']=np.isfinite(predictions.prediction.to_numpy(dtype=float))
    valid=predictions.loc[predictions.forecast_valid]
    grouped_metrics(valid,['model','horizon']).to_csv(run/'forecast_metrics_horizon.csv',index=False)
    grouped_metrics(valid,['model']).to_csv(run/'forecast_metrics_overall.csv',index=False)
    support=predictions.groupby(KEYS+['origin','horizon']).forecast_valid.all().rename('common').reset_index()
    common=predictions.merge(support,on=KEYS+['origin','horizon'],validate='many_to_one')
    grouped_metrics(common.loc[common.common],['model','horizon']).to_csv(run/'forecast_metrics_common_support.csv',index=False)
    predictions.groupby(['experiment','horizon']).forecast_valid.agg(['sum','size']).to_csv(run/'forecast_support_counts.csv')
    predictions.to_parquet(run/'scored_forecasts.parquet',index=False)
    weekly=paths.groupby(['experiment','Week'])[['Sales','Missed Sales','End Inventory','Holding Cost','Shortage Cost','Orders']].sum().reset_index()
    weekly['Cost']=weekly['Holding Cost']+weekly['Shortage Cost']; weekly.to_csv(run/'weekly_costs.csv',index=False)
    scored=paths.loc[paths.Week.ge(3)]; comparison=[]
    for exp,g in scored.groupby('experiment'):
        whole=weekly.loc[weekly.experiment.eq(exp)]
        demand=g.Sales.sum()+g['Missed Sales'].sum()
        comparison.append({'experiment':exp,'score':g['Holding Cost'].sum()+g['Shortage Cost'].sum(),
            'setup':whole.loc[whole.Week.le(2),'Cost'].sum(),'holding_cost':g['Holding Cost'].sum(),'shortage_cost':g['Shortage Cost'].sum(),
            'lost_sales':g['Missed Sales'].sum(),'fill_rate':g.Sales.sum()/demand if demand else np.nan,
            'stockout_rate':g['Missed Sales'].gt(0).mean(),'average_inventory':g['End Inventory'].mean(),
            'total_orders_weeks1_6':whole.Orders.sum()})
    comparison=pd.DataFrame(comparison); baseline=comparison.loc[comparison.experiment.eq('EXP01'),'score'].iloc[0]
    comparison['cost_reduction']=1-comparison.score/baseline
    accuracy=grouped_metrics(valid,['model']).rename(columns={'model':'experiment'})
    comparison=comparison.merge(accuracy,on='experiment',validate='one_to_one')
    specs=pd.DataFrame(config['experiments']).rename(columns={'id':'experiment','model':'forecast_model'})
    comparison=comparison.merge(specs,on='experiment',validate='one_to_one'); comparison.to_csv(run/'comparison.csv',index=False)
    comparison.groupby('policy').agg(experiments=('experiment','size'),min_cost=('score','min'),max_cost=('score','max')).to_csv(run/'cost_by_policy.csv')
    sku=scored.groupby(['experiment',*KEYS]).agg(holding_cost=('Holding Cost','sum'),shortage_cost=('Shortage Cost','sum'),lost_sales=('Missed Sales','sum'),served=('Sales','sum'),average_inventory=('End Inventory','mean')).reset_index()
    sku['total_cost']=sku.holding_cost+sku.shortage_cost
    b=sku.loc[sku.experiment.eq('EXP01'),KEYS+['total_cost']].rename(columns={'total_cost':'benchmark_cost'})
    sku=sku.merge(b,on=KEYS,validate='many_to_one'); sku['cost_difference']=sku.total_cost-sku.benchmark_cost
    sku.to_csv(run/'sku_metrics.csv',index=False)
    sku.groupby('experiment').cost_difference.agg(['mean','median','std','min','max']).to_csv(run/'sku_effect_distribution.csv')
    correlation={'n_experiments':len(comparison),'pearson_MAE_cost':comparison.MAE.corr(comparison.score),
                 'spearman_MAE_cost':comparison.MAE.corr(comparison.score,method='spearman'),
                 'interpretation':'Descriptive only; repeated forecasts/shared data; no independence assumption, p-value or causal claim.'}
    (run/'error_cost_correlation.json').write_text(json.dumps(correlation,indent=2))
    q=pd.read_parquet(run/'quantiles.parquet'); q['target_week']=q.origin+pd.to_timedelta(q.horizon*7,unit='D')
    q=q.merge(actual[KEYS+['date','sales']].rename(columns={'date':'target_week','sales':'actual'}),on=KEYS+['target_week'],validate='many_to_one')
    quantile_metrics=[]
    for (h,a),g in q.groupby(['horizon','quantile']):
        e=g.actual-g.prediction; quantile_metrics.append({'horizon':h,'quantile':a,'pinball':np.maximum(a*e,(a-1)*e).mean(),'coverage':g.actual.le(g.prediction).mean()})
    pd.DataFrame(quantile_metrics).to_csv(run/'quantile_metrics.csv',index=False)
    figures=ROOT/'reports/final_experiments'/run.name; figures.mkdir(parents=True,exist_ok=True)
    fig,ax=plt.subplots(figsize=(13,6)); ax.bar(comparison.experiment,comparison.score,label='Week3–8'); ax.tick_params(axis='x',rotation=50); ax.set(title='Chi phí chính thức theo experiment',xlabel='Experiment đã khóa',ylabel='EUR / 6 tuần'); ax.legend(); fig.tight_layout(); fig.savefig(figures/'cost_comparison.png'); plt.close(fig)
    fig,ax=plt.subplots(figsize=(13,6)); ax.bar(comparison.experiment,comparison.holding_cost,label='Holding'); ax.bar(comparison.experiment,comparison.shortage_cost,bottom=comparison.holding_cost,label='Shortage'); ax.tick_params(axis='x',rotation=50); ax.set(title='Holding và shortage — Week3–8',xlabel='Experiment',ylabel='EUR'); ax.legend(); fig.tight_layout(); fig.savefig(figures/'cost_breakdown.png'); plt.close(fig)
    fig,ax=plt.subplots(figsize=(13,6)); ax.bar(comparison.experiment,comparison.fill_rate*100,label='Fill rate'); ax.tick_params(axis='x',rotation=50); ax.set(title='Mức độ phục vụ chính thức Week3–8',xlabel='Experiment',ylabel='% đơn vị nhu cầu được phục vụ'); ax.legend(); fig.tight_layout(); fig.savefig(figures/'fill_rate.png'); plt.close(fig)
    fig,ax=plt.subplots(figsize=(13,6))
    for exp,g in weekly.groupby('experiment'): ax.plot(g.Week,g['End Inventory'],label=exp)
    ax.set(title='Inventory trajectory — tổng 599 SKU',xlabel='Week',ylabel='Đơn vị tồn cuối tuần'); ax.legend(ncol=4,fontsize=8); fig.tight_layout(); fig.savefig(figures/'inventory_trajectory.png'); plt.close(fig)
    fig,ax=plt.subplots(figsize=(13,6))
    for exp,g in valid.loc[valid.horizon.eq(1)].groupby('experiment'):
        t=g.groupby('target_week')[['actual','prediction']].sum(); ax.plot(t.index,t.prediction,label=exp)
    ax.plot(t.index,t.actual,color='black',lw=3,label='Observed sales (common support may differ for benchmark)'); ax.set(title='Actual vs forecast H1, Week1–6',xlabel='Target week',ylabel='Đơn vị / tuần'); ax.legend(ncol=3,fontsize=7); fig.autofmt_xdate(); fig.tight_layout(); fig.savefig(figures/'actual_forecast.png'); plt.close(fig)
    fig,ax=plt.subplots(figsize=(10,6)); ax.scatter(comparison.MAE,comparison.score)
    for r in comparison.itertuples(): ax.annotate(r.experiment,(r.MAE,r.score),fontsize=8)
    ax.set(title='Forecast error và chi phí — chỉ tương quan mô tả',xlabel='MAE (đơn vị/SKU-tuần)',ylabel='Score EUR'); fig.tight_layout(); fig.savefig(figures/'error_cost.png'); plt.close(fig)
    print(comparison[['experiment','score','cost_reduction','fill_rate','MAE']].sort_values('score').to_string(index=False))


def preflight() -> dict:
    """Run tests and verify earlier manifests before freezing any new-policy test run."""
    from src.model_registry import load_bundle
    selected=json.loads((ROOT/'results/forecasting/selected_params.json').read_text())
    policies=json.loads((ROOT/'results/policy_validation/selected_before_evaluation.json').read_text())
    import yaml
    config=yaml.safe_load((ROOT/'configs/experiments/final.yaml').read_text())
    assert config['point_coverage']==policies['order_up_to']['spec']['coverage']
    assert config['safety_factor']==policies['safety_stock']['spec']['safety_factor']
    assert config['quantile']==policies['quantile']['spec']['quantile']
    for p in (ROOT/'models/phase6').glob('*_final.joblib'):
        bundle=load_bundle(p)
        assert bundle['params']==selected[bundle['family']]
        assert pd.Timestamp(bundle['cutoff'])==pd.Timestamp('2024-04-08')
    for script in ['verify_simulator.py','verify_forecasting.py','verify_policy_results.py']:
        result=subprocess.run([sys.executable,str(ROOT/'scripts'/script)],cwd=ROOT,capture_output=True,text=True)
        (ROOT/'reports/final_experiments').mkdir(parents=True,exist_ok=True)
        (ROOT/'reports/final_experiments'/f'preflight_{script}.txt').write_text(result.stdout+result.stderr,encoding='utf-8')
        if result.returncode: raise RuntimeError(f'Preflight failed: {script}')
    result=subprocess.run([sys.executable,'-m','pytest','-q','--junitxml=reports/final_experiments/preflight_tests.xml'],cwd=ROOT,capture_output=True,text=True)
    (ROOT/'reports/final_experiments/preflight_tests.txt').write_text(result.stdout+result.stderr,encoding='utf-8')
    if result.returncode: raise RuntimeError('Preflight tests failed')
    source=[*ROOT.glob('src/**/*.py'),*ROOT.glob('scripts/*.py'),*ROOT.glob('configs/**/*.yaml'),*ROOT.glob('tests/*.py'),ROOT/'docs/PHASE8_PROTOCOL.md']
    return {'tests_passed':True,'test_xml_sha256':sha256(ROOT/'reports/final_experiments/preflight_tests.xml'),
            'source_hashes':{p.relative_to(ROOT).as_posix():sha256(p) for p in source},
            'official_parity_checked':True,'forecast_and_policy_artifacts_verified':True}


def main() -> None:
    """Prepare-only preflight, or freeze and run after local commit exists."""
    if '--preflight-only' in sys.argv:
        result=preflight(); (ROOT/'reports/final_experiments/preflight.json').write_text(json.dumps(result,indent=2)); print(result); return
    pre=json.loads((ROOT/'reports/final_experiments/preflight.json').read_text())
    if sha256(ROOT/'reports/final_experiments/preflight_tests.xml')!=pre['test_xml_sha256']: raise ValueError('Preflight evidence changed')
    run=freeze_experiment(ROOT/'configs/experiments/final.yaml',pre)
    print('Frozen run',run,flush=True)
    stages={}
    try:
        for name,function in [('official_replay',run_official),('summary',summarize),('ablation_and_stability',run_ablation),('sensitivity',run_sensitivity)]:
            timer=time.perf_counter(); function(run); stages[name]=time.perf_counter()-timer
        (run/'stage_runtime.json').write_text(json.dumps(stages,indent=2))
        append_event(run,{'event':'all_stages_completed','runtime':stages})
        (ROOT/'results/official_test/latest.json').write_text(json.dumps({'run_dir':run.name,'manifest_sha256':sha256(run/'manifest.json')},indent=2))
    except BaseException as error:
        append_event(run,{'event':'run_failed','error':repr(error)}); raise


if __name__=='__main__': main()
