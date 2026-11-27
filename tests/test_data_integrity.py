"""VN2 integration and regression tests; no test-demand descriptive statistics."""
import json
from pathlib import Path

import pandas as pd
import pytest

from src.config import DataConfig, HISTORY_END, KEYS, ROOT
from src.data_audit import numeric_quality, reference_hashes, run_audit
from src.data_loader import DataValidationError, VN2DataLoader, validate_keys


@pytest.mark.parametrize("keys", [
    {"Store": [1, 1], "Product": [2, 2]},
    {"Store": [None], "Product": [2]},
    {"Store": [1.5], "Product": [2]},
    {"Store": ["x"], "Product": [2]},
    {"Store": ["01", "1"], "Product": ["2", "2"]},
])
def test_bad_primary_keys_rejected(keys):
    with pytest.raises(DataValidationError):
        validate_keys(pd.DataFrame(keys))


def test_real_history_counts_and_cutoff(history):
    assert len(history.long) == 94043
    assert len(history.sales) == 599
    assert history.long.Store.nunique() == 67
    assert history.long.Product.nunique() == 297
    assert history.long.date.nunique() == 157
    assert history.long.date.min() == pd.Timestamp("2021-04-12")
    assert history.long.date.max() == pd.Timestamp(HISTORY_END)
    assert not history.long.duplicated(KEYS + ["date"]).any()
    assert set(history.long.split) == {"historical"}
    assert len(history.long[KEYS].drop_duplicates()) == 599  # not 67*297
    assert not history.long.sales_missing.any()
    assert history.long.sales.eq(0).sum() == 40614


def test_zero_sales_is_not_equivalent_to_stockout(history):
    data = history.long
    assert (data.sales.eq(0) & data.in_stock.eq(True)).sum() == 30097
    assert (data.sales.eq(0) & data.in_stock.eq(False)).sum() == 10517
    assert (data.sales.gt(0) & data.in_stock.eq(False)).sum() == 0


def test_numeric_quality_distinguishes_missing_invalid_and_negative():
    values = pd.DataFrame({"x": [None, "0", "-2", "1.5", "bad", "inf"]})
    assert numeric_quality(values) == {
        "missing_cells": 1, "invalid_numeric_cells": 1, "nonfinite_cells": 1,
        "negative_cells": 1, "fractional_cells": 2,
    }


def test_reference_checksums_match_phase0():
    baseline = json.loads((ROOT / "reports/phase0_audit.json").read_text(encoding="utf-8"))
    hashes = reference_hashes()
    assert len(hashes) == 18
    for entry in baseline["files"]:
        assert hashes[entry["path"]] == entry["sha256"]


def test_pipeline_audit_exports_only_history(tmp_path):
    report_dir, processed_dir = tmp_path / "report", tmp_path / "processed"
    summary = run_audit(DataConfig(report_dir=report_dir, processed_dir=processed_dir))
    assert all(summary["checks"].values())
    assert len(summary["files"]) == 13
    assert len(summary["snapshot_checks"]) == 8
    assert all(row["mismatches"] == 0 for row in summary["snapshot_checks"])
    parquet = pd.read_parquet(processed_dir / "historical_long.parquet")
    assert len(parquet) == 94043
    assert parquet.date.max() == pd.Timestamp("2024-04-08")
    assert sorted(p.name for p in processed_dir.iterdir()) == ["historical_long.csv", "historical_long.parquet"]
    inventory = pd.read_csv(report_dir / "file_inventory.csv")
    assert inventory.missing_cells.sum() == 0
    assert inventory.duplicate_keys.sum() == 0
    # 12 initial + 167 flags + 8 master + 3 template + sum(159..167) sales.
    assert len(pd.read_csv(report_dir / "column_schema.csv")) == 1657
