"""CatBoost with explicit categorical columns and native numeric missingness."""
from catboost import CatBoostRegressor


def create_model(params: dict,trees=80):
    """Avoid category ordinal interpretation and filesystem training side effects."""
    return CatBoostRegressor(iterations=trees,loss_function='RMSE',random_seed=2026,
                            thread_count=2,verbose=False,allow_writing_files=False,**params)
