"""Fold-fitted demand/XYZ/volume-ABC segmentation; full-history reporting is explicit."""
from dataclasses import dataclass

import numpy as np
import pandas as pd

from .config import HISTORY_END, KEYS


@dataclass(frozen=True)
class SegmentationConfig:
    """Fixed method conventions, not optimized on VN2 outcomes.

    CV uses sample standard deviation (ddof=1). ADI/CV² demand cutoffs follow
    the approximate SBC scheme; XYZ and ABC cutoffs are declared conventions.
    """
    adi_threshold: float = 1.32
    cv2_threshold: float = 0.49
    xyz_x: float = 0.5
    xyz_y: float = 1.0
    abc_a: float = 0.8
    abc_b: float = 0.95

    def __post_init__(self) -> None:
        values = list(vars(self).values())
        if not all(np.isfinite(v) for v in values):
            raise ValueError("Thresholds must be finite")
        if not (self.adi_threshold > 0 and self.cv2_threshold > 0 and 0 <= self.xyz_x < self.xyz_y
                and 0 < self.abc_a < self.abc_b < 1):
            raise ValueError("Invalid segmentation thresholds")


def classify_demand(adi: float, cv2: float, config: SegmentationConfig | None = None) -> str:
    """At equality, classify on the high/intermittent side; undefined stays separate."""
    c = config or SegmentationConfig()
    if not np.isfinite(adi) or not np.isfinite(cv2) or adi <= 0 or cv2 < 0:
        return "Undefined"
    if adi < c.adi_threshold:
        return "Smooth" if cv2 < c.cv2_threshold else "Erratic"
    return "Intermittent" if cv2 < c.cv2_threshold else "Lumpy"


def validate_history(frame: pd.DataFrame) -> None:
    """Reject test rows, duplicate observations and invalid values; never repair."""
    required = set(KEYS + ["date", "sales"])
    if not required <= set(frame.columns) or frame.empty:
        raise ValueError("Need nonempty Store/Product/date/sales history")
    if frame[KEYS + ["date"]].isna().any().any() or frame.duplicated(KEYS + ["date"]).any():
        raise ValueError("Missing or duplicate observation keys")
    dates = pd.to_datetime(frame.date, errors="raise")
    if dates.dt.tz is not None or (dates.dt.day_of_week != 0).any() or (dates != dates.dt.normalize()).any():
        raise ValueError("Dates must be unzoned Mondays")
    if dates.gt(pd.Timestamp(HISTORY_END)).any():
        raise ValueError("Official test dates are forbidden in descriptive/model segmentation")
    if "split" in frame and not frame.split.eq("historical").all():
        raise ValueError("Only historical split is allowed")
    numeric = pd.to_numeric(frame.sales, errors="coerce")
    if (frame.sales.notna() & numeric.isna()).any() or not np.isfinite(numeric.dropna().astype(float)).all():
        raise ValueError("Invalid sales values")
    if numeric.dropna().lt(0).any() or numeric.dropna().mod(1).ne(0).any():
        raise ValueError("Sales must be nonnegative whole units, or missing")


def series_statistics(frame: pd.DataFrame, config: SegmentationConfig | None = None) -> pd.DataFrame:
    """Compute statistics on supplied history; no trimming initial/trailing zero weeks.

    Missing observations or absent weeks keep demand classification undefined;
    a single positive event cannot estimate sample variance. ADI is T/Npositive,
    not the mean of the observed consecutive-event gaps (which is reported separately).
    """
    validate_history(frame)
    c = config or SegmentationConfig()
    data = frame.copy()
    data["date"] = pd.to_datetime(data.date)
    calendar = pd.date_range(data.date.min(), data.date.max(), freq="W-MON")
    rows = []
    for key, group in data.groupby(KEYS, sort=True, observed=True):
        aligned = group.set_index("date").sales.reindex(calendar)
        values = pd.to_numeric(aligned, errors="raise").astype(float)
        observed = values.dropna()
        positive = values[values.gt(0)]
        n, npos, missing = len(values), len(positive), int(values.isna().sum())
        mean = float(observed.mean()) if len(observed) else np.nan
        std = float(observed.std(ddof=1)) if len(observed) >= 2 else np.nan
        cv = std / mean if mean > 0 else np.nan
        adi = n / npos if npos else np.inf
        cv2 = float((positive.std(ddof=1) / positive.mean()) ** 2) if npos >= 2 else np.nan
        reason = "MissingData" if missing else "AllZero" if npos == 0 else "InsufficientPositiveEvents" if npos == 1 else "ok"
        segment = classify_demand(adi, cv2, c) if reason == "ok" else "Undefined"
        xyz = "Undefined" if missing or not np.isfinite(cv) else "X" if cv <= c.xyz_x else "Y" if cv <= c.xyz_y else "Z"
        event_positions = np.flatnonzero(values.gt(0).to_numpy())
        gaps = np.diff(event_positions)
        zero_runs, run = [], 0
        for value in values:
            if value == 0:
                run += 1
            else:
                zero_runs.append(run)
                run = 0
        zero_runs.append(run)
        row = dict(zip(KEYS, key))
        row.update(periods=n, observed_periods=len(observed), missing_periods=missing,
                   positive_periods=npos, zero_periods=int(values.eq(0).sum()),
                   total_sales=float(observed.sum()) if len(observed) else np.nan,
                   mean_sales=mean, std_sales=std, cv_all_sales=cv,
                   zero_ratio=float(values.eq(0).sum() / len(observed)) if len(observed) else np.nan,
                   adi=adi if not missing else np.nan, cv2_positive=cv2 if not missing else np.nan,
                   demand_segment=segment, segment_reason=reason, xyz_segment=xyz,
                   mean_event_gap=float(gaps.mean()) if len(gaps) else np.nan,
                   max_zero_run=max(zero_runs),
                   leading_zero_weeks=int(event_positions[0]) if npos else n,
                   trailing_zero_weeks=int(n - event_positions[-1] - 1) if npos else n)
        rows.append(row)
    result = pd.DataFrame(rows)
    result["abc_segment"] = "Undefined"
    result["volume_share"] = np.nan
    # Missing sales make a portfolio ranking uncertain; do not treat missing as zero.
    if result.missing_periods.sum() == 0 and result.total_sales.sum() > 0:
        volumes = result.groupby("total_sales", sort=True).total_sales.sum().sort_index(ascending=False)
        before_group = (volumes.cumsum() - volumes) / volumes.sum()
        labels = {volume: "C" if volume == 0 else "A" if before < c.abc_a else "B" if before < c.abc_b else "C"
                  for volume, before in before_group.items()}
        result["abc_segment"] = result.total_sales.map(labels)
        result["volume_share"] = result.total_sales / result.total_sales.sum()
    return result


class DemandSegmenter:
    """Fit anew on each training fold. transform attaches frozen labels by keys only."""

    def __init__(self, config: SegmentationConfig | None = None) -> None:
        self.config = config or SegmentationConfig()

    def fit(self, history: pd.DataFrame, *, training_end: str | pd.Timestamp) -> "DemandSegmenter":
        """Mandatory cutoff filters future historical rows before any statistic is computed."""
        validate_history(history)
        cutoff = pd.Timestamp(training_end)
        if pd.isna(cutoff) or cutoff.tz is not None or cutoff > pd.Timestamp(HISTORY_END):
            raise ValueError("Invalid historical training cutoff")
        training = history.loc[pd.to_datetime(history.date).le(cutoff)].copy()
        if training.empty:
            raise ValueError("No observations before training cutoff")
        self.training_end_ = cutoff
        self.fitted_until_ = pd.to_datetime(training.date).max()
        self.labels_ = series_statistics(training, self.config)
        self.labels_["fit_cutoff"] = cutoff
        self.labels_["scope"] = "training_fold_only"
        return self

    def transform(self, keys: pd.DataFrame) -> pd.DataFrame:
        """Attach labels to any requested rows; unseen pairs remain Unseen, no refitting."""
        if not hasattr(self, "labels_"):
            raise RuntimeError("DemandSegmenter must be fit first")
        if not set(KEYS) <= set(keys.columns) or keys[KEYS].isna().any().any():
            raise ValueError("Need nonmissing Store/Product keys")
        if any(c in keys.columns for c in ["demand_segment", "xyz_segment", "abc_segment"]):
            raise ValueError("Input already has segmentation labels")
        output = keys.merge(self.labels_, on=KEYS, how="left", validate="many_to_one")
        for column in ["demand_segment", "xyz_segment", "abc_segment"]:
            output[column] = output[column].fillna("Unseen")
        return output


def descriptive_segmentation(history: pd.DataFrame, config: SegmentationConfig | None = None) -> pd.DataFrame:
    """Report-only full-history segmentation: never load this CSV as a model feature."""
    result = series_statistics(history, config)
    result["scope"] = "descriptive_only_not_model_features"
    result["fit_cutoff"] = pd.to_datetime(history.date).max()
    return result
