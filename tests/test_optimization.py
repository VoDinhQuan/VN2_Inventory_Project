import pandas as pd
import pytest
import yaml
from src.config import ROOT
from src.optimization import candidate_grid,select_candidates


def test_finite_grid_and_selection_uses_only_tuning():
    config=yaml.safe_load((ROOT/'configs/policies/search.yaml').read_text())
    assert len(candidate_grid(config))==22
    rows=pd.DataFrame({'family':['projected']*3,'candidate_id':[2,1,0],'total_cost':[10,5,5],'scope':'tuning'})
    assert select_candidates(rows).candidate_id.tolist()==[0]
    with pytest.raises(ValueError): select_candidates(rows.assign(scope='evaluation'))


def test_official_module_does_not_load_test(monkeypatch):
    from pathlib import Path
    from src.policies.official_benchmark import OfficialBenchmark
    original=Path.open
    def guard(p,*args,**kwargs):
        if any(f'Week {w} -' in p.name for w in range(1,9)): raise AssertionError('Test file access')
        return original(p,*args,**kwargs)
    monkeypatch.setattr(Path,'open',guard)
    assert callable(OfficialBenchmark().policy)


def test_official_accepts_audited_nullable_schema():
    from src.policies.official_benchmark import OfficialBenchmark
    from src.inventory_state import InventoryState
    index=pd.MultiIndex.from_tuples([(1,2)],names=['Store','Product'])
    dates=pd.date_range('2021-01-04',periods=104,freq='W-MON').strftime('%Y-%m-%d')
    sales=pd.DataFrame(2,index=index,columns=dates).astype('Int64')
    flags=pd.DataFrame(True,index=index,columns=dates).astype('boolean')
    s=lambda x:pd.Series([x],index=index)
    benchmark=OfficialBenchmark()
    result=benchmark(sales,flags,pd.DataFrame(index=index),InventoryState(0,s(2),{1:s(1),2:s(4)}))
    assert result.iloc[0]==1  # Four weeks forecast8 minus inventory position7.
    assert benchmark.last_target[0]==8
