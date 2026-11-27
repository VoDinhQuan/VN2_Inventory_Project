"""Finite-grid policies operating only on forecasts and known inventory state."""
from dataclasses import dataclass
import numpy as np
import pandas as pd
from ..inventory_state import InventoryState


@dataclass(frozen=True)
class PolicySpec:
    """Immutable choice; no per-SKU optimization using evaluation demand."""
    family: str
    coverage: float = 3.
    safety_factor: float = 0.
    quantile: float = .5

    def __post_init__(self) -> None:
        if self.family not in {'official','fixed_wos','order_up_to','safety_stock','projected','quantile'}:
            raise ValueError('Unknown policy')
        if not np.isfinite([self.coverage,self.safety_factor,self.quantile]).all() or self.coverage<0 or self.safety_factor<0 or not 0<self.quantile<1:
            raise ValueError('Invalid policy parameter')


def project_inventory(state: InventoryState, forecast: np.ndarray) -> tuple[np.ndarray,np.ndarray]:
    """Lost-sales projection through H1/H2; add existing receipts in delivery week H3."""
    week=state.week+1
    remaining=state.on_hand.to_numpy(dtype=float).copy(); lost=np.zeros(len(remaining))
    for h in range(2):
        start=remaining+state.pipeline.get(week+h,state.zeros()).to_numpy()
        lost+=np.maximum(forecast[:,h]-start,0)
        remaining=np.maximum(start-forecast[:,h],0)
    remaining+=state.pipeline.get(week+2,state.zeros()).to_numpy()
    return remaining,lost


def decide(spec: PolicySpec, state: InventoryState, forecast: np.ndarray,
           quantiles: dict[float,np.ndarray]) -> pd.DataFrame:
    """Explain and order, without accepting any realized current/future demand argument."""
    f=np.asarray(forecast,dtype=float)
    if f.shape!=(len(state.index),3) or not np.isfinite(f).all() or (f<0).any():
        raise ValueError('Expected finite nonnegative H1–H3 for every SKU')
    for q in [.1,.5,.9]:
        if q not in quantiles or quantiles[q].shape!=f.shape or not np.isfinite(quantiles[q]).all() or (quantiles[q]<0).any():
            raise ValueError('Invalid quantile forecast')
    if (quantiles[.1]>quantiles[.5]).any() or (quantiles[.5]>quantiles[.9]).any():
        raise ValueError('Quantile crossing must be resolved before policy')
    projected,lost=project_inventory(state,f)
    position=state.inventory_position().to_numpy(dtype=float)
    halfwidth=(quantiles[.9]-quantiles[.1])/2
    base=position
    if spec.family=='fixed_wos': target=spec.coverage*f[:,0]
    elif spec.family in {'order_up_to','safety_stock'}:
        if spec.coverage>3: raise ValueError('Forecast coverage exceeds H3')
        weights=np.clip(spec.coverage-np.arange(3),0,1)
        target=(f*weights).sum(axis=1)
        if spec.family=='safety_stock': target+=spec.safety_factor*halfwidth.sum(axis=1)
    elif spec.family=='projected':
        target=spec.coverage*f[:,2]+spec.safety_factor*halfwidth[:,2]; base=projected
    elif spec.family=='quantile':
        if spec.quantile not in quantiles: raise ValueError('No forecast for chosen quantile')
        target=quantiles[spec.quantile][:,2]; base=projected
    else: raise ValueError('Official benchmark uses its unmodified source adapter')
    orders=np.ceil(np.maximum(target-base,0)).astype('int64')
    return pd.DataFrame({'on_hand':state.on_hand,'pipeline':position-state.on_hand.to_numpy(),
        'inventory_position':position,'forecast_h1':f[:,0],'forecast_h2':f[:,1],'forecast_h3':f[:,2],
        'projected_before_receipt':projected,'projected_lead_lost':lost,'target_inventory':target,
        'inventory_base':base,'Orders':orders,'shortage_risk_units':np.maximum(f[:,2]-projected-orders,0)},index=state.index)
