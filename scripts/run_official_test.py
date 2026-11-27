"""Sequential original-test decisions; reveal current demand only after decision journaling."""
from pathlib import Path
import sys,json,time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from src.config import ROOT,KEYS,HISTORY_END
from src.eda import load_verified_history
from src.data_loader import VN2DataLoader,week_date
from src.feature_pipeline import FeaturePipeline
from src.model_registry import load_bundle
from src.model_training import predict
from src.models.quantile_model import rearrange
from src.inventory_state import InventoryState
from src.inventory_engine import InventoryEngine
from src.policies import PolicySpec,decide
from src.policies.official_benchmark import OfficialBenchmark
from src.baselines import forecast
from src.submission import export_order
from src.experiment_tracking import verify_frozen,append_event


class FrozenForecaster:
    """Cached Phase4 inputs and frozen final bundles, never a test-time fit call."""
    def __init__(self,index: pd.MultiIndex):
        self.index=index; self.inputs={}; self.predictions={}; self.bundles={}

    def ml(self,history: pd.DataFrame,variant: str,flags='updated') -> np.ndarray:
        origin=history.date.max(); family,method,scale=variant.split('_')
        key=(origin,method,scale,flags)
        if key not in self.inputs:
            p=FeaturePipeline(); p.config.update(method=method,scaling=bool(int(scale[-1])))
            self.inputs[key]=p.inference(history,origin,flags_available_through=HISTORY_END if flags=='frozen_week0' else None)
        rows=self.inputs[key]; prediction_key=(origin,variant,flags)
        if prediction_key not in self.predictions:
            result=[]
            for h in [1,2,3]:
                name=f'{variant}_h{h}_final.joblib'
                if name not in self.bundles: self.bundles[name]=load_bundle(ROOT/'models/phase6'/name)
                x=rows.loc[rows.horizon.eq(h)].set_index(KEYS).reindex(self.index).reset_index()
                result.append(predict(self.bundles[name],x))
            self.predictions[prediction_key]=np.column_stack(result)
        return self.predictions[prediction_key]

    def quantiles(self,history: pd.DataFrame,flags='updated') -> tuple[dict,int]:
        self.ml(history,'lightgbm_raw_scale0',flags)
        origin=history.date.max(); rows=self.inputs[origin,'raw','scale0',flags]
        key=(origin,'quantiles',flags)
        if key not in self.predictions:
            matrices={q:[] for q in [.1,.5,.9]}; crossing=0
            for h in [1,2,3]:
                x=rows.loc[rows.horizon.eq(h)].set_index(KEYS).reindex(self.index).reset_index()
                raw=[]
                for q in [.1,.5,.9]:
                    name=f'quantile{q}_h{h}_final.joblib'
                    if name not in self.bundles: self.bundles[name]=load_bundle(ROOT/'models/phase6'/name)
                    raw.append(predict(self.bundles[name],x))
                corrected,n=rearrange(np.column_stack(raw)); crossing+=n
                for j,q in enumerate([.1,.5,.9]): matrices[q].append(corrected[:,j])
            self.predictions[key]=({q:np.column_stack(v) for q,v in matrices.items()},crossing)
        return self.predictions[key]


def run_official(run: Path) -> dict:
    """All experiments decide before reader opens that week's sales/stock-flag columns."""
    manifest=verify_frozen(run); config=manifest['config']; specs=config['experiments']
    history,_=load_verified_history(); loader=VN2DataLoader()
    initial=loader.read('Week 0 - 2024-04-08 - Initial State.csv','initial').set_index(KEYS)
    template=loader.read('Week 0 - Submission Template.csv','template').astype({'Store':'int64','Product':'int64'})
    index=pd.MultiIndex.from_frame(template[KEYS])
    initial=initial.reindex(index); master=loader.read('Week 0 - Master.csv','master').set_index(KEYS).reindex(index)
    states={e['id']:InventoryState.from_official(initial) for e in specs}
    predictor=FrozenForecaster(index); benchmark=OfficialBenchmark(); engine=InventoryEngine()
    paths=[]; forecasts=[]; actuals=[]; runtimes=[]; quantile_rows=[]
    for week in range(1,9):
        verify_frozen(run); origin=pd.Timestamp(HISTORY_END)+pd.Timedelta(weeks=week-1)
        orders={}; committed={}
        if week<=6:
            shared_timer=time.perf_counter()
            q,crossing=predictor.quantiles(history)
            runtimes.append({'experiment':'__shared_quantile__','week':week,'seconds':time.perf_counter()-shared_timer})
            for a,values in q.items():
                for h in [1,2,3]:
                    r=index.to_frame(index=False); r['origin']=origin; r['horizon']=h; r['quantile']=a; r['prediction']=values[:,h-1]; quantile_rows.append(r)
        for e in specs:
            timer=time.perf_counter(); name=e['id']; state=states[name]
            if week>6: order=state.zeros()
            elif e['model']=='official':
                wide=history.pivot(index=KEYS,columns='date',values='sales').reindex(index).astype(float)
                flags=history.pivot(index=KEYS,columns='date',values='in_stock').reindex(index)
                wide.columns=wide.columns.strftime('%Y-%m-%d'); flags.columns=wide.columns
                order=benchmark(wide,flags,master,state); f=benchmark.last_forecast[:,:3]
            else:
                if e['model'] in ['ma_26','croston','sba']:
                    wide=history.pivot(index=KEYS,columns='date',values='sales').reindex(index)
                    f=forecast(wide.to_numpy(dtype=float),e['model'])
                else: f=predictor.ml(history,e['model'],e.get('flags','updated'))
                spec=PolicySpec(e['policy'],e.get('coverage',config['point_coverage']),config['safety_factor'],config['quantile'])
                policy_quantiles=predictor.quantiles(history,'frozen_week0')[0] if e.get('flags')=='frozen_week0' else q
                order=decide(spec,state,f,policy_quantiles).Orders
            orders[name]=order
            if week<=6:
                path=run/'orders'/name/f'Week {week} - {week_date(week)} - Order.csv'
                export_order(order,template,path); from src.data_audit import sha256
                committed[name]=sha256(path)
                for h in [1,2,3]:
                    r=index.to_frame(index=False); r['experiment']=name; r['origin']=origin; r['horizon']=h
                    r['target_week']=origin+pd.Timedelta(weeks=h); r['prediction']=f[:,h-1]; forecasts.append(r)
            runtimes.append({'experiment':name,'week':week,'seconds':time.perf_counter()-timer})
        append_event(run,{'event':'decisions_committed','week':week,'order_hashes':committed,
                          'quantile_crossing_before_repair':crossing if week<=6 else None})
        # Only now read this completed week's realized data; never use Week8 file as upfront demand.
        date=week_date(week)
        demand=pd.read_csv(loader.sales_path(week),usecols=KEYS+[date]).set_index(KEYS).reindex(index)[date]
        flags=pd.read_csv(loader.config.data_dir/'Week 0 - In Stock.csv',usecols=KEYS+[date]).set_index(KEYS).reindex(index)[date]
        if demand.isna().any() or flags.isna().any(): raise ValueError('Missing revealed data, no replacement allowed')
        actual=index.to_frame(index=False); actual['date']=pd.Timestamp(date); actual['sales']=demand.to_numpy(); actual['in_stock']=flags.to_numpy()
        actuals.append(actual)
        for e in specs:
            name=e['id']; states[name],frame=engine.step(states[name],demand,orders[name])
            frame['experiment']=name; paths.append(frame.reset_index())
        new=actual.merge(master.reset_index(),on=KEYS,validate='one_to_one'); new['split']='official_revealed'
        history=pd.concat([history,new],ignore_index=True)
        append_event(run,{'event':'week_revealed_and_simulated','week':week,'date':date})
        print('Revealed and simulated week',week,flush=True)
    pd.concat(paths,ignore_index=True).to_parquet(run/'inventory_paths.parquet',index=False)
    pd.concat(forecasts,ignore_index=True).to_parquet(run/'forecasts.parquet',index=False)
    pd.concat(actuals,ignore_index=True).to_parquet(run/'revealed_actuals.parquet',index=False)
    pd.concat(quantile_rows,ignore_index=True).to_parquet(run/'quantiles.parquet',index=False)
    pd.DataFrame(runtimes).to_csv(run/'decision_runtime.csv',index=False)
    # Post-replay parity, after all weeks have been revealed and orders are immutable.
    from src.official_adapter import OfficialAdapter
    checks=[]
    with OfficialAdapter(allow_official_test=True) as adapter:
        for e in specs:
            raw=adapter.simulator.read_orders(run/'orders'/e['id'])
            orders_=[adapter.simulator.check_order(r,index) for r in raw]
            summary,_,_=adapter.compare(orders_); checks.append({'experiment':e['id'],**summary})
    pd.DataFrame(checks).to_csv(run/'official_parity.csv',index=False)
    if not all(c['passed'] for c in checks): raise ValueError('Official parity mismatch')
    append_event(run,{'event':'run_completed','parity_passed':True})
    return {'experiments':len(specs),'parity_passed':True}


if __name__=='__main__':
    run_official(Path(sys.argv[1]))
