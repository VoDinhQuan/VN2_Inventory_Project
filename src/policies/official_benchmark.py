"""Historical-only invocation of original benchmark; never loads official simulator data."""
from pathlib import Path
from types import ModuleType
import pandas as pd
import numpy as np
from ..config import ROOT
from ..inventory_state import InventoryState


class OfficialBenchmark:
    """Execute reviewed source in a private module namespace, without main guard."""
    def __init__(self,source: Path | None=None):
        self.source=source or ROOT/'reference/vn2_original/vn2-inventory-competition/vn2_benchmark.py'
        module=ModuleType('_historical_vn2_benchmark')
        exec(compile(self.source.read_text(encoding='utf-8'),str(self.source),'exec'),module.__dict__)
        self.policy=module.policy

    def __call__(self,sales: pd.DataFrame,flags: pd.DataFrame,master: pd.DataFrame,state: InventoryState) -> pd.Series:
        """Frames must already be cut to the last completed week by evaluator."""
        if flags.isna().any().any(): raise ValueError('Original benchmark needs known stock flags')
        # Match numpy-backed dtypes produced by the original pd.read_csv loader.
        sales=sales.astype(float)
        flags=flags.astype(bool)
        frame=pd.DataFrame({'End Inventory':state.on_hand,
            'In Transit W+1':state.pipeline.get(state.week+1,state.zeros()),
            'In Transit W+2':state.pipeline.get(state.week+2,state.zeros())})
        result=self.policy(sales.copy(),flags.copy(),master.copy(),frame)
        if not result.index.equals(state.index) or not np.isfinite(result).all() or result.lt(0).any() or result.mod(1).ne(0).any():
            raise ValueError('Invalid official benchmark decision')
        s=sales.copy(); s.columns=pd.to_datetime(s.columns)
        availability=flags.copy(); availability.columns=pd.to_datetime(availability.columns)
        s[~availability]=np.nan
        season=s.mean().rename('Demand').to_frame()
        season['Week Number']=season.index.isocalendar().week
        season=season.groupby('Week Number').mean(); season=season/season.mean()
        base=(s/season.loc[s.columns.isocalendar().week.values].values.reshape(-1)).iloc[:,-13:].mean(axis=1)
        future=pd.date_range(start=s.columns[-1],periods=10,inclusive='neither',freq='W-MON')
        predictions=base.to_numpy()[:,None]*season.loc[future.isocalendar().week.values].values.reshape(1,-1)
        self.last_forecast=predictions
        # Original forecast.sum(axis=1) skips NaN; retain unknown horizon forecasts in trace.
        self.last_target=np.nansum(self.last_forecast[:,:4],axis=1)
        traced=np.round(np.maximum(self.last_target-state.inventory_position().to_numpy(),0)).astype(int)
        if not np.array_equal(result.to_numpy(),traced): raise ValueError('Official explanatory trace diverged')
        return result
