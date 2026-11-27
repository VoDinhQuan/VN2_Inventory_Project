"""Historical EDA integrity and independent statistical expectations."""
from pathlib import Path
import json

import numpy as np
import pandas as pd
import pytest

from src.config import ROOT
from src.eda import analysis_tables, load_verified_history, sample_acf


def test_acf_uses_full_sample_center_and_denominator():
    # For1,2,3,4 centered−1.5,−.5,.5,1.5; sum squares5.
    # Numerator lag1=0.75−0.25+0.75=1.25 =>0.25; lag2=−1.5=>−0.3.
    np.testing.assert_allclose(sample_acf(np.array([1, 2, 3, 4]), 2), [1, .25, -.3], rtol=0, atol=1e-12)
    assert np.isnan(sample_acf(np.array([1, 1, 1]), 1)).all()
    assert np.isnan(sample_acf(np.array([1, np.nan, 3]), 1)).all()


def test_verified_history_and_manifest_tampering(tmp_path):
    history, provenance = load_verified_history()
    assert len(history) == 94043
    assert history.date.max() == pd.Timestamp("2024-04-08")
    assert len(provenance["source_sha256"]) == 64
    bad = tmp_path / "tampered.parquet"
    bad.write_bytes(b"changed input")
    with pytest.raises(ValueError, match="differs"):
        load_verified_history(bad)


def test_eda_does_not_open_official_test_or_benchmark(monkeypatch):
    original = Path.open

    def guarded(path, *args, **kwargs):
        if any(f"Week {w} -" in path.name for w in range(1, 9)) or "benchmark" in path.parts:
            raise AssertionError("EDA attempted to read Official Test or benchmark")
        return original(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", guarded)
    history, _ = load_verified_history()
    tables = analysis_tables(history)
    for dimension in ["Store", "Product", "ProductGroup", "Division", "Department", "DepartmentGroup", "StoreFormat", "Format"]:
        assert tables[f"by_{dimension}"].total_sales.sum() == 276648
    assert tables["weekly_sales"].total_sales.sum() == 276648
    assert tables["zero_stockout_cross"].observations.sum() == 94043
    assert len(tables["series_statistics_descriptive"]) == 599
    assert tables["missing_values"].missing_cells.sum() == 0


def test_exported_figures_have_vietnamese_findings_and_tables():
    catalog = pd.read_csv(ROOT / "reports/eda/figure_catalog.csv")
    assert len(catalog) == 16
    for row in catalog.itertuples():
        assert len(row.title_vi) > 10 and len(row.finding_vi) > 20
        assert len(row.forecast_inventory_implication_vi) > 20
        assert (ROOT / "reports/eda/figures" / f"{row.figure}.png").stat().st_size > 10000
        assert (ROOT / "reports/eda/figures" / f"{row.figure}.svg").is_file()
    manifest = json.loads((ROOT / "reports/eda/summary.json").read_text(encoding="utf-8"))
    assert manifest["reference_unchanged"] and manifest["historical_input_unchanged"]
