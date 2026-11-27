"""Nonnegative raw-sales baselines with explicitly fixed hyperparameters."""
import numpy as np


def forecast(history: np.ndarray, model: str, horizon: int = 3, alpha: float = .1) -> np.ndarray:
    """Rows are series, columns completed weeks; output series×horizon."""
    x=np.asarray(history,dtype=float)
    if x.ndim!=2 or x.shape[1]==0 or not np.isfinite(x).all() or (x<0).any():
        raise ValueError('Need finite nonnegative complete history')
    if type(horizon) is not int or horizon<1 or not 0<alpha<1:
        raise ValueError('Invalid horizon/alpha')
    if model=='seasonal_naive':
        if x.shape[1]<52:
            raise ValueError('Need52weeks')
        return x[:,[-52+(h%52) for h in range(horizon)]].copy()
    if model=='naive': level=x[:,-1]
    elif model.startswith('ma_'):
        window=int(model.split('_')[1])
        if window<1: raise ValueError('Invalid window')
        level=x[:,-window:].mean(axis=1)
    elif model=='ets_ann':
        level=x[:,0].copy()
        for value in x[:,1:].T: level=alpha*value+(1-alpha)*level
    elif model in {'croston','sba'}:
        level=np.zeros(len(x))
        for i,series in enumerate(x):
            events=np.flatnonzero(series>0)
            if not len(events): continue
            first=events[0]; size=series[first]; interval=float(first+1); gap=1
            for value in series[first+1:]:
                if value>0:
                    size=alpha*value+(1-alpha)*size
                    interval=alpha*gap+(1-alpha)*interval
                    gap=1
                else: gap+=1
            level[i]=size/interval*(1-alpha/2 if model=='sba' else 1)
    else: raise ValueError(f'Unknown model {model}')
    return np.repeat(np.maximum(level,0)[:,None],horizon,axis=1)
