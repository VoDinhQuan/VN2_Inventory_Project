"""Causal vectorized Phase4-equivalent panel plus frozen categorical schema."""
import numpy as np
import pandas as pd
from .preprocessing import preprocess
from .stockout_handler import handle_stockouts
from .config import KEYS

CATEGORICAL=KEYS+['ProductGroup','Division','Department','DepartmentGroup','StoreFormat','Format']
META=['date','forecast_origin','target_week','horizon','target_observed','target_proxy','sample_weight','target_scaled','mase_scale','demand_pattern']


def feature_panel(data: pd.DataFrame, method: str, scaling: bool) -> pd.DataFrame:
    """Vectorized trailing windows, equivalent to default Phase4 on complete calendar."""
    p=handle_stockouts(preprocess(data,data.date.max()),method)
    chunks=[]
    for _,g in p.groupby(KEYS,sort=True):
        g=g.sort_values('date').reset_index(drop=True)
        x=g.effective_sales.astype(float); raw=g.raw_sales.astype(float)
        out=g[KEYS+['date']+[c for c in CATEGORICAL if c not in KEYS]].copy()
        scale=x.rolling(53,min_periods=1).mean().clip(lower=1).fillna(1) if scaling else pd.Series(1.,index=g.index)
        out['scale']=scale; out['history_weeks']=np.arange(1,len(g)+1)
        for lag in [1,2,3,4,8,13,26,52]: out[f'lag_{lag}']=x.shift(lag-1)/scale
        for w in [4,13,26]:
            r=x.rolling(w,min_periods=1)
            for name in ['mean','median','std','min','max']: out[f'rolling_{name}_{w}']=getattr(r,name)()/scale
        out['trend_4_13']=(x.rolling(4,min_periods=1).mean()-x.rolling(13,min_periods=1).mean())/scale
        out['zero_ratio_13']=raw.eq(0).rolling(13,min_periods=1).sum()/raw.notna().rolling(13,min_periods=1).sum()
        pos=pd.Series(np.where(raw.gt(0),np.arange(len(raw)),np.nan)).ffill()
        out['weeks_since_positive']=np.arange(len(raw))-pos
        out['adi_asof']=(np.arange(len(raw))+1)/raw.gt(0).cumsum().replace(0,np.nan)
        flags=g.in_stock
        out['stockout_ratio_13']=flags.eq(False).astype(float).rolling(13,min_periods=1).sum()/flags.notna().rolling(13,min_periods=1).sum().replace(0,np.nan)
        out['flag_missing_ratio_13']=flags.isna().rolling(13,min_periods=1).mean()
        out['sales_missing_ratio_13']=raw.isna().rolling(13,min_periods=1).mean()
        out['imputed_ratio_13']=g.is_imputed.astype(float).rolling(13,min_periods=1).mean()
        for h in [1,2,3]:
            row=out.copy(); row['forecast_origin']=g.date; row['horizon']=h
            row['target_week']=g.date+pd.Timedelta(weeks=h)
            row['target_observed']=raw.shift(-h); row['target_proxy']=x.shift(-h)
            row['sample_weight']=g.observation_weight.shift(-h)
            row['target_scaled']=row.target_proxy/scale
            row['target_iso_week']=row.target_week.dt.isocalendar().week.astype(int)
            row['target_year']=row.target_week.dt.year
            row['week_sin']=np.sin(2*np.pi*row.target_iso_week/52.1775)
            row['week_cos']=np.cos(2*np.pi*row.target_iso_week/52.1775)
            chunks.append(row)
    return pd.concat(chunks,ignore_index=True)


class InputSchema:
    """Fit feature order/category vocab on training only; unknown categories are missing."""
    def fit(self,frame: pd.DataFrame):
        self.columns=[c for c in frame if c not in META]
        self.categories={c:sorted(frame[c].dropna().astype(str).unique()) for c in CATEGORICAL if c in self.columns}
        return self

    def transform(self,frame: pd.DataFrame,family: str) -> pd.DataFrame:
        x=frame[self.columns].copy()
        for c in x:
            if c in self.categories:
                v=x[c].astype(str).where(x[c].astype(str).isin(self.categories[c]),'__unknown__')
                x[c]=v if family=='catboost' else pd.Categorical(v,categories=self.categories[c])
            else: x[c]=pd.to_numeric(x[c],errors='raise').astype(float)
        return x
