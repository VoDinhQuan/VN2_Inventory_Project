"""Explicit evaluation adapter; execute byte-identical VN2 copies outside reference/."""
from contextlib import AbstractContextManager
from pathlib import Path
import importlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

import numpy as np
import pandas as pd

from .config import ROOT
from .data_audit import reference_hashes, sha256
from .inventory_engine import InventoryConfig, InventoryEngine, SimulationResult
from .inventory_state import InventoryState

DEFAULT_OFFICIAL = ROOT / "reference/vn2_original/vn2-inventory-competition"
MODULES = ("vn2_simulate", "vn2_benchmark", "vn2_play")


class OfficialAdapter(AbstractContextManager):
    """Temporary copied source/data and scoped imports; opt-in test evaluation only.

    Not a security sandbox. The dependency environment is the current interpreter.
    Only the known three official scripts are executable entry points.
    """

    def __init__(self, source_dir: Path = DEFAULT_OFFICIAL, *, allow_official_test: bool = False) -> None:
        self.source_dir = Path(source_dir)
        self.allowed = allow_official_test

    def __enter__(self) -> "OfficialAdapter":
        if not self.allowed:
            raise PermissionError("Official evaluation requires allow_official_test=True")
        self._temp = tempfile.TemporaryDirectory(prefix="vn2_official_")
        self._saved_path = list(sys.path)
        self._saved_modules = {name: sys.modules.get(name) for name in MODULES}
        self._saved_bytecode = sys.dont_write_bytecode
        self.before = reference_hashes()
        try:
            self.folder = Path(self._temp.name) / "vn2"
            self.folder.mkdir()
            for name in ["README.md", *(f"{m}.py" for m in MODULES)]:
                shutil.copy2(self.source_dir / name, self.folder / name)
            shutil.copytree(self.source_dir / "Data", self.folder / "Data")
            self.copy_hashes = {p.relative_to(self.folder).as_posix(): sha256(p)
                                for p in self.folder.rglob("*") if p.is_file()}
            for relative, digest in self.copy_hashes.items():
                if sha256(self.source_dir / relative) != digest:
                    raise RuntimeError(f"Official copy differs: {relative}")
            sys.path.insert(0, str(self.folder))
            sys.dont_write_bytecode = True
            for name in MODULES:
                sys.modules.pop(name, None)
            self.simulator = importlib.import_module("vn2_simulate")
            self.benchmark = importlib.import_module("vn2_benchmark")
            self.replay = importlib.import_module("vn2_play")
            self.data = self.simulator.load(self.folder / "Data")
            return self
        except BaseException:
            self.__exit__(*sys.exc_info())
            raise

    def __exit__(self, exc_type, exc_value, traceback) -> bool:
        for name in MODULES:
            sys.modules.pop(name, None)
            if self._saved_modules[name] is not None:
                sys.modules[name] = self._saved_modules[name]
        sys.path[:] = self._saved_path
        sys.dont_write_bytecode = self._saved_bytecode
        unchanged = reference_hashes() == self.before
        self._temp.cleanup()
        if not unchanged:
            raise RuntimeError("Reference changed during official adapter evaluation")
        return False

    def cli(self, script: str, *arguments: str) -> subprocess.CompletedProcess:
        """Run original CLI from its copied folder; capture actual stdout/stderr."""
        if script not in {f"{m}.py" for m in MODULES}:
            raise ValueError("Only known official scripts may be executed")
        environment = {k: v for k, v in os.environ.items()
                       if not k.upper().startswith("PYTHON")}
        # -I removes script-directory imports, so use -E/-s with copied script cwd instead.
        command = [sys.executable, "-B", "-E", "-s", "-X", "utf8", script, *arguments]
        result = subprocess.run(command, cwd=self.folder, env=environment,
                                capture_output=True, text=True, encoding="utf-8", timeout=120, check=False)
        if result.returncode != 0:
            raise RuntimeError(f"Official CLI failed ({result.returncode}): {result.stderr}")
        return result

    def benchmark_orders(self) -> list[pd.Series]:
        """Original policy/replay for parity tests; never a model-selection entry point."""
        orders, _ = self.replay.play(self.benchmark.policy, self.data)
        return orders

    def own_run(self, orders: list[pd.Series]) -> SimulationResult:
        """Feed identical initial state, demand and fixed orders to independent engine."""
        if len(orders) != 6:
            raise ValueError("Official parity requires six orders")
        demand = self.data["sales"][[self.simulator.week_date(w) for w in range(1, 9)]].copy()
        demand.columns = list(range(1, 9))
        return InventoryEngine().run(InventoryState.from_official(self.data["initial"]), demand,
                                     dict(enumerate(orders, 1)))

    def compare(self, orders: list[pd.Series], *, atol: float = 1e-9) -> tuple[dict, pd.DataFrame, SimulationResult]:
        """Compare all 10 official fields by SKU/week, weekly totals and raw cost sums."""
        if not np.isfinite(atol) or atol < 0 or atol > 1e-6:
            raise ValueError("Parity tolerance must be finite, nonnegative and at most 1e-6")
        official_states = self.simulator.run(orders, self.data)
        weekly = self.simulator.summarize(official_states)
        own = self.own_run(orders)
        comparisons = []
        cost_names = {"Holding Cost", "Shortage Cost", "Cumulative Holding Cost", "Cumulative Shortage Cost"}
        for week, expected in enumerate(official_states[1:], 1):
            actual = own.records.loc[own.records.Week.eq(week)].set_index(["Store", "Product"])
            if not actual.index.equals(expected.index):
                raise ValueError("Parity key/order mismatch")
            for column in expected.columns:
                difference = (actual[column].astype(float) - expected[column].astype(float)).abs()
                tolerance = atol if column in cost_names else 0.0
                bad = ~np.isfinite(difference) | difference.gt(tolerance)
                comparisons.append({"Week": week, "field": column, "sku_count": len(expected),
                                    "max_abs_diff": float(difference.max()), "mismatches": int(bad.sum()),
                                    "atol": tolerance})
        table = pd.DataFrame(comparisons)
        own_weekly = own.weekly.rename(columns={"Missed Sales": "Lost Sales"})
        numeric_columns = [c for c in weekly.columns if c != "Date"]
        diffs = (own_weekly[numeric_columns] - weekly[numeric_columns]).abs()
        weekly_match = bool(np.isfinite(diffs.to_numpy()).all() and diffs.le(atol).all().all())
        official_setup_raw = float(weekly.loc[[1, 2], "Cost"].sum())
        official_score_raw = float(weekly.loc[range(3, 9), "Cost"].sum())
        summary = {
            "scenario": InventoryConfig().scenario, "purpose": "benchmark_reproduction_and_parity_only",
            "rtol": 0.0, "cost_atol": atol, "quantity_atol": 0.0,
            "sku_weeks": len(self.data["initial"]) * 8, "fields_per_week": len(official_states[1].columns),
            "compared_cells": int(table.sku_count.sum()), "mismatched_cells": int(table.mismatches.sum()),
            "max_abs_diff": float(table.max_abs_diff.max()), "weekly_max_abs_diff": float(diffs.max().max()),
            "weekly_match": weekly_match,
            "official_setup_raw": official_setup_raw, "official_score_raw": official_score_raw,
            "own_setup_raw": own.setup_cost, "own_score_raw": own.score,
            "official_setup": self.simulator.setup(weekly), "official_score": self.simulator.score(weekly),
            "total_8_weeks": float(weekly.Cost.sum()),
            "passed": bool(table.mismatches.sum() == 0 and weekly_match
                           and abs(official_setup_raw - own.setup_cost) <= atol
                           and abs(official_score_raw - own.score) <= atol),
        }
        return summary, table, own
