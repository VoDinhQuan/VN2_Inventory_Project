"""Causal raw/mask/weight/imputation alternatives; never claim latent demand recovery."""
import numpy as np
import pandas as pd
from .config import KEYS


def handle_stockouts(frame: pd.DataFrame, method='raw', window=13, stockout_weight=.25) -> pd.DataFrame:
    """Impute suspected censoring only from earlier observed, explicitly in-stock weeks.

    Original missing sales remain missing. Unknown flags are not inferred from zero
    or simulation inventory and are never used as donors for historical imputation.
    """
    if method not in {'raw', 'mask', 'weight', 'historical'} or window < 1 or not 0 <= stockout_weight <= 1:
        raise ValueError("Invalid stockout handling configuration")
    parts = []
    for _, group in frame.groupby(KEYS, sort=True):
        group = group.sort_values('date').copy()
        raw = group.raw_sales.astype(float)
        suspected = group.suspected_censored.fillna(False) & raw.notna()
        donors = raw.where(group.in_stock.eq(True).fillna(False))
        estimate = donors.shift(1).rolling(window, min_periods=1).mean()
        effective = raw.copy()
        if method == 'mask':
            effective = raw.mask(suspected)
        elif method == 'historical':
            effective = raw.where(~suspected, np.maximum(raw, estimate))
        group['effective_sales'] = effective
        group['estimated_sales'] = estimate.where(suspected) if method == 'historical' else np.nan
        group['is_imputed'] = suspected & effective.notna() if method == 'historical' else False
        group['observation_weight'] = np.where(raw.isna(), 0., np.where(suspected, stockout_weight, 1.)) if method == 'weight' else np.where(effective.notna(), 1., 0.)
        parts.append(group)
    return pd.concat(parts, ignore_index=True)
