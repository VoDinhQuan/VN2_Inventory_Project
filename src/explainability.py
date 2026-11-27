"""Native tree SHAP and importance without fitting an extra explainer on test."""
import numpy as np
import pandas as pd
from catboost import Pool


def explain(bundle: dict,rows: pd.DataFrame) -> tuple[pd.DataFrame,pd.DataFrame]:
    """SHAP sums to raw model output, before nonnegative clipping and rescaling."""
    x=bundle['schema'].transform(rows,bundle['family']); model=bundle['model']
    if bundle['family']=='lightgbm':
        shap=model.booster_.predict(x,pred_contrib=True)
        importance=model.booster_.feature_importance(importance_type='gain')
    else:
        pool=Pool(x,cat_features=list(bundle['schema'].categories))
        shap=model.get_feature_importance(pool,type='ShapValues'); importance=model.feature_importances_
    if not np.allclose(shap.sum(axis=1),model.predict(x),atol=1e-6): raise ValueError('SHAP additivity failed')
    table=pd.DataFrame({'feature':x.columns,'importance':importance,'mean_abs_shap':np.abs(shap[:,:-1]).mean(axis=0)})
    return table,pd.DataFrame(shap,columns=list(x.columns)+['base_value'])
