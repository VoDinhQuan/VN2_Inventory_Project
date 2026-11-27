"""Quantile crossing diagnosis and monotone rearrangement."""
import numpy as np


def rearrange(predictions: np.ndarray) -> tuple[np.ndarray,int]:
    """Columns must be ordered by increasing q; record rows crossing before repair."""
    if predictions.ndim!=2 or not np.isfinite(predictions).all(): raise ValueError('Invalid quantiles')
    crossing=int((np.diff(predictions,axis=1)<0).any(axis=1).sum())
    return np.sort(np.maximum(predictions,0),axis=1),crossing
