"""Independent expected formulas, edge cases, thresholds and fold leakage checks."""
import numpy as np
import pandas as pd
import pytest

from src.segmentation import (DemandSegmenter, SegmentationConfig, classify_demand,
                              descriptive_segmentation, series_statistics)


def frame(values, product=1):
    """Tiny unit-test fixture, never a replacement for real VN2 data."""
    return pd.DataFrame({"Store": 1, "Product": product,
                         "date": pd.date_range("2023-01-02", periods=len(values), freq="W-MON"),
                         "sales": values, "split": "historical"})


@pytest.mark.parametrize("adi,cv2,label", [(1, .1, "Smooth"), (1, 1, "Erratic"),
                                          (2, .1, "Intermittent"), (2, 1, "Lumpy"),
                                          (1.32, .49, "Lumpy"), (1.32, .48, "Intermittent"),
                                          (1.31, .49, "Erratic"), (np.inf, .1, "Undefined"),
                                          (1, np.nan, "Undefined")])
def test_demand_quadrants_and_boundary_convention(adi, cv2, label):
    assert classify_demand(adi, cv2) == label


def test_adi_and_cv2_are_independently_calculated():
    # T=4, positive sales2/4: ADI=2; positive mean3, sample variance2 => CV²=2/9.
    # All-sales mean1.5, sample variance11/3 => CV=sqrt(11/3)/1.5.
    row = series_statistics(frame([0, 2, 0, 4])).iloc[0]
    assert row.adi == 2
    assert row.cv2_positive == pytest.approx(2 / 9)
    assert row.cv_all_sales == pytest.approx(np.sqrt(11 / 3) / 1.5)
    assert row.demand_segment == "Intermittent"
    assert row.xyz_segment == "Z"
    assert row.mean_event_gap == 2
    assert row.max_zero_run == 1
    assert row.leading_zero_weeks == 1
    assert row.trailing_zero_weeks == 0


def test_zero_constant_and_single_event_series():
    zero = series_statistics(frame([0, 0, 0])).iloc[0]
    assert np.isinf(zero.adi) and np.isnan(zero.cv2_positive)
    assert zero.segment_reason == "AllZero"
    assert zero.demand_segment == zero.xyz_segment == zero.abc_segment == "Undefined"
    one = series_statistics(frame([0, 5, 0])).iloc[0]
    assert one.adi == 3 and one.segment_reason == "InsufficientPositiveEvents"
    assert one.demand_segment == "Undefined"
    constant = series_statistics(frame([2, 2, 2])).iloc[0]
    assert constant.adi == 1 and constant.cv2_positive == 0
    assert constant.demand_segment == "Smooth" and constant.xyz_segment == "X"


def test_missing_values_and_absent_weeks_do_not_become_zero():
    partial = series_statistics(frame([0, np.nan, 4])).iloc[0]
    assert partial.missing_periods == 1 and partial.zero_periods == 1
    assert partial.observed_periods == 2
    assert partial.segment_reason == "MissingData" and np.isnan(partial.adi)
    combined = pd.concat([frame([1, 2, 3]), frame([3, 3, 3], product=2).drop(index=1)])
    stats = series_statistics(combined)
    assert stats.loc[stats.Product.eq(2), "missing_periods"].iloc[0] == 1
    assert stats.abc_segment.eq("Undefined").all()  # incomplete portfolio cannot rank reliably


def test_abc_crossing_item_and_volume_ties_are_kept_together():
    data = pd.concat([frame([v, v], product=i) for i, v in enumerate([70, 15, 10, 5], 1)])
    stats = series_statistics(data).set_index("Product")
    assert stats.abc_segment.to_dict() == {1: "A", 2: "A", 3: "B", 4: "C"}
    tied = pd.concat([frame([10, 10], product=i) for i in range(1, 5)])
    # A single tie group starts at0%; do not arbitrarily split equal items by ID.
    assert series_statistics(tied).abc_segment.eq("A").all()


def test_xyz_thresholds_are_configurable_and_not_cv2():
    data = frame([1, 3])
    # all-sales sample CV=sqrt(2)/2; with X cutoff0.8 => X, default => Y.
    assert series_statistics(data).xyz_segment.iloc[0] == "Y"
    assert series_statistics(data, SegmentationConfig(xyz_x=.8, xyz_y=1.2)).xyz_segment.iloc[0] == "X"


def test_training_fold_cutoff_and_future_perturbation():
    data = frame([2, 2, 2, 2, 0, 100])
    cutoff = "2023-01-23"
    fit = DemandSegmenter().fit(data, training_end=cutoff)
    future_changed = data.copy()
    future_changed.loc[future_changed.date.gt(cutoff), "sales"] = [900, 800]
    other = DemandSegmenter().fit(future_changed, training_end=cutoff)
    pd.testing.assert_frame_equal(fit.labels_, other.labels_)
    assert fit.labels_.total_sales.iloc[0] == 8
    assert fit.fitted_until_ == pd.Timestamp(cutoff)
    assert fit.labels_.scope.eq("training_fold_only").all()
    assert fit.labels_.demand_segment.iloc[0] == "Smooth"
    # Different training window is actually refit, not frozen from full-history EDA labels.
    expanded = DemandSegmenter().fit(data, training_end="2023-02-06")
    assert expanded.labels_.total_sales.iloc[0] == 108


def test_transform_never_refits_or_uses_supplied_future_sales():
    segmenter = DemandSegmenter().fit(frame([2, 2, 2]), training_end="2023-01-16")
    targets = pd.DataFrame({"Store": [1, 1], "Product": [1, 999], "sales": [99999, 88888]})
    transformed = segmenter.transform(targets)
    assert transformed.demand_segment.tolist() == ["Smooth", "Unseen"]
    assert segmenter.labels_.total_sales.iloc[0] == 6
    assert len(transformed) == 2
    with pytest.raises(RuntimeError):
        DemandSegmenter().transform(targets)
    with pytest.raises(TypeError):
        DemandSegmenter().fit(frame([1, 2]))  # cutoff is mandatory


def test_test_rows_duplicate_dates_negative_sales_rejected():
    with pytest.raises(ValueError, match="test"):
        descriptive_segmentation(frame([1, 2]).assign(date=pd.to_datetime(["2024-04-08", "2024-04-15"])))
    with pytest.raises(ValueError):
        descriptive_segmentation(frame([1, 2]).assign(split="official_test"))
    with pytest.raises(ValueError):
        descriptive_segmentation(pd.concat([frame([1, 2]), frame([1, 2])]))
    with pytest.raises(ValueError):
        descriptive_segmentation(frame([1, -2]))
    with pytest.raises(ValueError):
        DemandSegmenter().fit(frame([1, 2]), training_end="2024-04-15")


def test_all_real_pairs_are_preserved_for_reporting(history):
    result = descriptive_segmentation(history.long)
    assert len(result) == 599 and not result.duplicated(["Store", "Product"]).any()
    assert result.periods.eq(157).all()
    assert result.scope.eq("descriptive_only_not_model_features").all()
    assert result.total_sales.sum() == 276648
    assert result.demand_segment.value_counts().to_dict() == {
        "Intermittent": 318, "Lumpy": 193, "Smooth": 52, "Erratic": 36}
    assert result.missing_periods.sum() == 0
