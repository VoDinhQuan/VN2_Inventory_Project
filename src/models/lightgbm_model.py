"""LightGBM native categorical boosting."""
import lightgbm as lgb


def create_model(params: dict,trees=80,quantile=None):
    """Deterministic CPU learner, point L2 or pinball objective."""
    return lgb.LGBMRegressor(n_estimators=trees,objective='regression' if quantile is None else 'quantile',
        alpha=.9 if quantile is None else quantile,random_state=2026,n_jobs=2,verbosity=-1,
        deterministic=True,force_col_wise=True,**params)
