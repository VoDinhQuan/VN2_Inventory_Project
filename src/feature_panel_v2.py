"""Versioned correction for missing-observation ADI, preserving frozen v1 research source."""
import pandas as pd
from .forecasting import feature_panel as frozen_v1_panel
from .config import KEYS


def feature_panel(data: pd.DataFrame, method: str, scaling: bool) -> pd.DataFrame:
    """v2: ADI is unknown after any raw missing history, matching reference Phase4.

    On the audited complete dataset v1/v2 are numerically identical. This is not
    substituted into any existing frozen model or experiment.
    """
    panel=frozen_v1_panel(data,method,scaling)
    history=data.sort_values(KEYS+['date']).copy()
    history['has_missing_history']=history.sales.isna().groupby([history[k] for k in KEYS]).cummax()
    marker=history[KEYS+['date','has_missing_history']].rename(columns={'date':'forecast_origin'})
    panel=panel.merge(marker,on=KEYS+['forecast_origin'],validate='many_to_one')
    panel.loc[panel.has_missing_history,'adi_asof']=float('nan')
    return panel.drop(columns='has_missing_history')
