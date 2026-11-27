"""As-of normalization without filling observations or trusting derived input flags."""
import numpy as np
import pandas as pd
from .config import KEYS


def preprocess(data: pd.DataFrame, origin, flags_available_through=None) -> pd.DataFrame:
    """Filter first, then validate. Dates represent completed weeks known at origin."""
    cutoff = pd.Timestamp(origin)
    if pd.isna(cutoff) or cutoff.tz is not None or cutoff.day_of_week != 0:
        raise ValueError("Origin must be an unzoned Monday")
    frame = data.loc[pd.to_datetime(data.date).le(cutoff)].copy()
    frame['date'] = pd.to_datetime(frame.date)
    if frame.empty or frame[KEYS + ['date']].isna().any().any() or frame.duplicated(KEYS + ['date']).any():
        raise ValueError("Empty, missing or duplicate observation keys")
    if (frame.date.dt.day_of_week != 0).any():
        raise ValueError("Observations must be weekly Mondays")
    values = pd.to_numeric(frame.sales, errors='coerce')
    if (frame.sales.notna() & values.isna()).any() or not np.isfinite(values.dropna().astype(float)).all() or values.dropna().lt(0).any() or values.dropna().mod(1).ne(0).any():
        raise ValueError("Invalid observed sales")
    frame['raw_sales'] = values.astype('Float64')
    if 'in_stock' not in frame:
        frame['in_stock'] = pd.NA
    available = cutoff if flags_available_through is None else pd.Timestamp(flags_available_through)
    frame['in_stock'] = frame.in_stock.astype(object)
    frame.loc[frame.date.gt(available), 'in_stock'] = pd.NA
    mapping = {True: True, False: False, 'True': True, 'False': False}
    if not frame.in_stock.dropna().isin(list(mapping)).all():
        raise ValueError("Invalid stock flag")
    frame['in_stock'] = frame.in_stock.map(mapping).astype('boolean')
    frame['sales_missing'] = frame.raw_sales.isna()
    frame['flag_missing'] = frame.in_stock.isna()
    frame['suspected_censored'] = frame.in_stock.eq(False)
    frame['observed_zero'] = frame.raw_sales.eq(0)
    frame['zero_with_stock'] = frame.observed_zero & frame.in_stock.eq(True)
    frame = frame.sort_values(KEYS + ['date']).reset_index(drop=True)
    gaps = frame.groupby(KEYS).date.diff().dropna()
    if not gaps.eq(pd.Timedelta(weeks=1)).all():
        raise ValueError('Missing calendar rows: represent unknown observations explicitly as NA')
    return frame
