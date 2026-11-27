"""Direct multi-horizon targets; realized labels are separate from prediction inputs."""
import pandas as pd
from .config import KEYS


def attach_targets(features: pd.DataFrame, processed: pd.DataFrame, training_cutoff) -> pd.DataFrame:
    """Exclude every target beyond cutoff; keep observed labels separate from proxies."""
    chunks = []
    for h in [1,2,3]:
        f = features.copy()
        f['horizon'] = h
        f['target_week'] = f.forecast_origin + pd.Timedelta(weeks=h)
        f = f.loc[f.target_week.le(pd.Timestamp(training_cutoff))]
        labels = processed[KEYS + ['date','raw_sales','effective_sales','observation_weight']].rename(columns={
            'date':'target_week','raw_sales':'target_observed','effective_sales':'target_proxy','observation_weight':'sample_weight'})
        f = f.merge(labels, on=KEYS + ['target_week'], how='left', validate='many_to_one')
        f['sample_weight'] = f.sample_weight.fillna(0.)
        f['target_scaled'] = f.target_proxy / f.scale
        chunks.append(f)
    return pd.concat(chunks, ignore_index=True)


def prediction_inputs(features: pd.DataFrame) -> pd.DataFrame:
    """Expand origins to known future calendar weeks; no realized target values required."""
    chunks = []
    for h in [1,2,3]:
        f = features.copy()
        f['horizon'] = h
        f['target_week'] = f.forecast_origin + pd.Timedelta(weeks=h)
        week = f.target_week.dt.isocalendar().week.astype(int)
        import numpy as np
        f['target_iso_week'] = week
        f['target_year'] = f.target_week.dt.year
        f['week_sin'] = np.sin(2*np.pi*week/52.1775)
        f['week_cos'] = np.cos(2*np.pi*week/52.1775)
        chunks.append(f)
    return pd.concat(chunks, ignore_index=True)
