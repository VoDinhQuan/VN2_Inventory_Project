"""Origin-aligned features shared verbatim by training and inference."""
import numpy as np
import pandas as pd
from .config import KEYS


def build_features(processed: pd.DataFrame, origin, config: dict) -> pd.DataFrame:
    """At origin t, lag1 means latest known week t; target H1 is week t+1."""
    origin = pd.Timestamp(origin)
    rows = []
    for key, group in processed.groupby(KEYS, sort=True):
        group = group.set_index('date').sort_index()
        calendar = pd.date_range(group.index.min(), origin, freq='W-MON')
        g = group.reindex(calendar)
        x = g.effective_sales.astype(float)
        raw = g.raw_sales.astype(float)
        window = int(config.get('scale_window', 53))
        scale = max(1., float(x.iloc[-window:].mean())) if config.get('scaling', True) and x.iloc[-window:].notna().any() else 1.
        row = dict(zip(KEYS, key))
        row.update(forecast_origin=origin, scale=scale, history_weeks=len(g))
        for lag in config.get('lags', [1,2,3,4,8,13,26,52]):
            row[f'lag_{lag}'] = x.iloc[-lag] / scale if len(x) >= lag else np.nan
        for w in config.get('rolling_windows', [4,13,26]):
            recent = x.iloc[-w:]
            for name in ['mean','median','std','min','max']:
                row[f'rolling_{name}_{w}'] = getattr(recent, name)() / scale
        row['trend_4_13'] = (x.iloc[-4:].mean() - x.iloc[-13:].mean()) / scale
        row['zero_ratio_13'] = raw.iloc[-13:].eq(0).sum() / raw.iloc[-13:].notna().sum() if raw.iloc[-13:].notna().any() else np.nan
        positive = np.flatnonzero(raw.gt(0).to_numpy())
        row['weeks_since_positive'] = len(raw)-1-positive[-1] if len(positive) else np.nan
        row['adi_asof'] = len(raw)/len(positive) if len(positive) and raw.notna().all() else np.nan
        if config.get('stockout_features', True):
            flags = g.in_stock.iloc[-13:]
            row['stockout_ratio_13'] = flags.eq(False).sum()/flags.notna().sum() if flags.notna().any() else np.nan
            row['flag_missing_ratio_13'] = flags.isna().mean()
            row['sales_missing_ratio_13'] = raw.iloc[-13:].isna().mean()
            row['imputed_ratio_13'] = g.is_imputed.iloc[-13:].fillna(False).mean()
        if config.get('hierarchy', True):
            for name in ['ProductGroup','Division','Department','DepartmentGroup','StoreFormat','Format']:
                if name in group:
                    values = group[name].dropna().unique()
                    if len(values) > 1:
                        raise ValueError('Hierarchy changed within supplied history')
                    row[name] = values[0] if len(values) else np.nan
        rows.append(row)
    return pd.DataFrame(rows)
