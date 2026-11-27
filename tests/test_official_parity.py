"""Evaluation-only parity; no model or inventory-policy search on Official Test."""
import json

import pandas as pd
import pytest

from src.config import ROOT
from src.data_audit import reference_hashes
from src.official_adapter import OfficialAdapter


def test_adapter_requires_explicit_official_access():
    with pytest.raises(PermissionError):
        with OfficialAdapter():
            pass


def test_frozen_cli_benchmark_parity_and_published_cost():
    pointer = json.loads((ROOT / "reports/benchmark/latest_reproduction.json").read_text(encoding="utf-8"))
    from pathlib import Path
    folder = ROOT / "reports/benchmark" / pointer["run_dir"]
    before = reference_hashes()
    with OfficialAdapter(allow_official_test=True) as adapter:
        raw = adapter.simulator.read_orders(folder / "orders_original")
        orders = [adapter.simulator.check_order(table, adapter.data["template"].index) for table in raw]
        summary, comparisons, result = adapter.compare(orders)
        assert summary["passed"]
        assert summary["compared_cells"] == 47920
        assert comparisons.mismatches.sum() == 0
        assert summary["max_abs_diff"] == 0
        assert result.setup_cost == pytest.approx(913.8, abs=1e-9, rel=0)
        assert result.score == pytest.approx(4334.0, abs=1e-9, rel=0)
    assert reference_hashes() == before


def test_zero_and_fixed_orders_also_have_full_parity():
    with OfficialAdapter(allow_official_test=True) as adapter:
        index = adapter.data["template"].index
        # Predetermined validation cases, never tuned to observed test demand.
        for constant in [0, 7]:
            orders = [pd.Series(constant, index=index) for _ in range(6)]
            summary, comparison, _ = adapter.compare(orders)
            assert summary["passed"]
            assert comparison.mismatches.sum() == 0


def test_adapter_restores_import_state_on_error():
    import sys
    before_path = list(sys.path)
    before_hashes = reference_hashes()
    with pytest.raises(RuntimeError, match="test exception"):
        with OfficialAdapter(allow_official_test=True):
            raise RuntimeError("test exception")
    assert sys.path == before_path
    assert reference_hashes() == before_hashes
