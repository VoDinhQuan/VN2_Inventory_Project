"""Forecast metrics with explicit undefined-denominator accounting."""
import numpy as np
import pandas as pd


def metrics(frame: pd.DataFrame) -> dict:
    """Bias positive means overforecast; MASE averages valid per-row scaled errors."""
    y=frame.actual.to_numpy(dtype=float); p=frame.prediction.to_numpy(dtype=float)
    if not len(y) or not np.isfinite(y).all() or not np.isfinite(p).all():
        raise ValueError('Metrics require finite nonempty paired values')
    e=p-y; scale=frame.mase_scale.to_numpy(dtype=float)
    valid=np.isfinite(scale)&(scale>0)
    return {'n':len(y),'MAE':float(np.abs(e).mean()),'RMSE':float(np.sqrt(np.mean(e**2))),
            'WAPE':float(np.abs(e).sum()/np.abs(y).sum()) if np.abs(y).sum()>0 else np.nan,
            'Bias':float(e.mean()),'MASE':float((np.abs(e[valid])/scale[valid]).mean()) if valid.any() else np.nan,
            'valid_mase_count':int(valid.sum()),'actual_sum':float(y.sum())}


def grouped_metrics(predictions: pd.DataFrame, groups: list[str]) -> pd.DataFrame:
    """Same metric definition for each reporting level."""
    rows=[]
    for key,frame in predictions.groupby(groups,sort=True,dropna=False):
        if not isinstance(key,tuple): key=(key,)
        rows.append({**dict(zip(groups,key)),**metrics(frame)})
    return pd.DataFrame(rows)
