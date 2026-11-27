"""Temporal inner early stopping followed by full-cutoff refit."""
import numpy as np
import pandas as pd
import lightgbm as lgb
from .forecasting import InputSchema
from .models.lightgbm_model import create_model as light_model
from .models.catboost_model import create_model as cat_model


def fit_model(frame: pd.DataFrame,cutoff,family: str,params: dict,quantile=None) -> dict:
    """No training target or early-stop row may exceed cutoff."""
    train=frame.loc[frame.target_week.le(cutoff)&frame.target_scaled.notna()&frame.sample_weight.gt(0)].copy()
    if train.empty: raise ValueError('No valid training targets')
    boundary=pd.Timestamp(cutoff)-pd.Timedelta(weeks=8)
    early=train.loc[train.target_week.le(boundary)]; valid=train.loc[train.target_week.gt(boundary)]
    if early.empty or valid.empty: raise ValueError('Need temporal early-stopping split')
    schema=InputSchema().fit(early)
    x=schema.transform(early,family); v=schema.transform(valid,family)
    if family=='lightgbm':
        model=light_model(params,quantile=quantile)
        model.fit(x,early.target_scaled,sample_weight=early.sample_weight,eval_set=[(x,early.target_scaled),(v,valid.target_scaled)],
                  callbacks=[lgb.early_stopping(10,verbose=False)])
        iterations=model.best_iteration_ or 80; curve=model.evals_result_
    else:
        model=cat_model(params)
        model.fit(x,early.target_scaled,sample_weight=early.sample_weight,cat_features=list(schema.categories),
                  eval_set=(v,valid.target_scaled),early_stopping_rounds=10,verbose=False)
        iterations=max(1,model.get_best_iteration()+1); curve=model.get_evals_result()
    # New schema fit on full-cutoff data is valid only after selecting iteration count.
    schema=InputSchema().fit(train); x=schema.transform(train,family)
    model=light_model(params,trees=iterations,quantile=quantile) if family=='lightgbm' else cat_model(params,trees=iterations)
    kwargs={'cat_features':list(schema.categories)} if family=='catboost' else {}
    model.fit(x,train.target_scaled,sample_weight=train.sample_weight,**kwargs)
    return {'model':model,'schema':schema,'family':family,'cutoff':str(cutoff),'params':params,
            'iterations':iterations,'curve':curve,'quantile':quantile,'training_rows':len(train)}


def predict(bundle: dict,frame: pd.DataFrame) -> np.ndarray:
    """Return nonnegative original units using the origin-specific scale."""
    return np.maximum(bundle['model'].predict(bundle['schema'].transform(frame,bundle['family']))*frame.scale.to_numpy(),0)
