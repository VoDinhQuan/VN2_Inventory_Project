"""Sequential orchestration unit fixture: no official data or actual model is replaced in real runs."""
import hashlib,json
import numpy as np
import pandas as pd
from types import SimpleNamespace
from src.experiment_tracking import append_event


def test_journal_hash_chain(tmp_path):
    append_event(tmp_path,{'event':'decisions_committed','week':1})
    append_event(tmp_path,{'event':'week_revealed_and_simulated','week':1})
    lines=[json.loads(s) for s in (tmp_path/'events.jsonl').read_text(encoding='utf-8').splitlines()]
    previous='0'*64
    for line in lines:
        digest=line.pop('hash'); assert line['previous_hash']==previous
        assert digest==hashlib.sha256(json.dumps(line,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
        previous=digest


def test_reveal_only_after_decisions_committed(tmp_path,monkeypatch):
    import scripts.run_official_test as runner
    import src.official_adapter as adapter_module
    key={'Store':[1],'Product':[2]}
    history=pd.DataFrame({'Store':1,'Product':2,'date':pd.date_range(end='2024-04-08',periods=60,freq='W-MON'),'sales':2,'in_stock':True})
    for c in ['ProductGroup','Division','Department','DepartmentGroup','StoreFormat','Format']: history[c]=1
    initial=pd.DataFrame({**key,'End Inventory':[2],'In Transit W+1':[0],'In Transit W+2':[0],
                          'Cumulative Holding Cost':[0.],'Cumulative Shortage Cost':[0.]})
    master=history.drop_duplicates(['Store','Product']).drop(columns=['date','sales','in_stock'])
    class Loader:
        config=SimpleNamespace(data_dir=tmp_path)
        def read(self,name,kind):
            return initial.copy() if kind=='initial' else pd.DataFrame({**key,'0':[0]}) if kind=='template' else master.copy()
        def sales_path(self,week): return tmp_path/f'Week {week} Sales.csv'
    class Predictor:
        def __init__(self,index): self.index=index
        def quantiles(self,known):
            expected=pd.Timestamp('2024-04-08')+pd.Timedelta(weeks=len(calls)//2)
            assert known.date.max()==expected
            return {q:np.ones((1,3))*2 for q in [.1,.5,.9]},0
    calls=[]
    def reveal(path,usecols):
        event=json.loads((tmp_path/'events.jsonl').read_text(encoding='utf-8').splitlines()[-1])
        assert event['event']=='decisions_committed'
        week=event['week']; assert len(calls)//2+1==week
        assert (tmp_path/'orders/TEST'/f'Week {week} - {runner.week_date(week)} - Order.csv').exists() if week<=6 else True
        calls.append(week)
        return pd.DataFrame({**key,usecols[-1]:[True if 'In Stock' in str(path) else week]})
    class FakeAdapter:
        def __init__(self,**kwargs):
            self.simulator=SimpleNamespace(read_orders=lambda p:[0]*6,check_order=lambda x,index:pd.Series(0,index=index))
        def __enter__(self): return self
        def __exit__(self,*args): return False
        def compare(self,orders): return {'passed':True},None,None
    monkeypatch.setattr(runner,'verify_frozen',lambda run:{'config':{'experiments':[{'id':'TEST','model':'ma_26','policy':'order_up_to'}],'point_coverage':3,'safety_factor':0,'quantile':.9}})
    monkeypatch.setattr(runner,'load_verified_history',lambda:(history.copy(),{}))
    monkeypatch.setattr(runner,'VN2DataLoader',Loader); monkeypatch.setattr(runner,'FrozenForecaster',Predictor)
    monkeypatch.setattr(runner.pd,'read_csv',reveal); monkeypatch.setattr(adapter_module,'OfficialAdapter',FakeAdapter)
    result=runner.run_official(tmp_path)
    assert result['experiments']==1 and calls==[w for w in range(1,9) for _ in range(2)]


def test_no_updated_flags_quantile_branch_and_cache(monkeypatch):
    import scripts.run_official_test as runner
    index=pd.MultiIndex.from_tuples([(1,2)],names=['Store','Product'])
    p=runner.FrozenForecaster(index)
    history=pd.DataFrame({'date':pd.to_datetime(['2024-04-22'])})
    routes=[]
    def ml(known,variant,flags='updated'):
        routes.append(flags)
        rows=pd.DataFrame({'Store':1,'Product':2,'horizon':[1,2,3],'scale':1.,'flag_marker':0. if flags=='frozen_week0' else 1.})
        p.inputs[known.date.max(),'raw','scale0',flags]=rows
        return np.ones((1,3))
    monkeypatch.setattr(p,'ml',ml)
    monkeypatch.setattr(runner,'load_bundle',lambda path:{})
    monkeypatch.setattr(runner,'predict',lambda bundle,rows:rows.flag_marker.to_numpy())
    frozen,_=p.quantiles(history,'frozen_week0')
    updated,_=p.quantiles(history)
    assert routes==['frozen_week0','updated']
    assert (frozen[.9]==0).all() and (updated[.9]==1).all()
