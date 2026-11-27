"""Data-quality evidence; official test receives integrity checks only."""
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo
import hashlib
import json
import logging
import platform
import subprocess
import sys

import pandas as pd

from .config import HISTORY_END, KEYS, ROOT, DataConfig
from .data_loader import VN2DataLoader, convert_table, expected_dates, read_raw

LOGGER = logging.getLogger(__name__)


def sha256(path: Path) -> str:
    """Hash bytes without changing the reference file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def reference_hashes() -> dict[str, str]:
    """Inventory all reference files, including PDF and original source."""
    return {p.relative_to(ROOT).as_posix(): sha256(p)
            for p in sorted((ROOT / "reference").rglob("*")) if p.is_file()}


def numeric_quality(frame: pd.DataFrame) -> dict[str, int]:
    """Count missing versus malformed/nonfinite/negative/fractional cells; never repair."""
    values = frame.apply(pd.to_numeric, errors="coerce")
    return {
        "missing_cells": int(frame.isna().sum().sum()),
        "invalid_numeric_cells": int((frame.notna() & values.isna()).sum().sum()),
        "nonfinite_cells": int(values.isin([float("inf"), float("-inf")]).sum().sum()),
        "negative_cells": int(values.lt(0).sum().sum()),
        "fractional_cells": int((values.notna() & values.mod(1).ne(0)).sum().sum()),
    }


def _kind(name: str) -> str:
    for fragment, kind in [("Sales", "sales"), ("In Stock", "in_stock"),
                           ("Master", "master"), ("Initial State", "initial"),
                           ("Submission Template", "template")]:
        if fragment in name:
            return kind
    raise ValueError(f"Unrecognized input CSV: {name}")


def run_audit(config: DataConfig | None = None) -> dict:
    """Write reproducible CSV/JSON/parquet evidence and historical-only summaries.

    Fail on unavailable input or schema violation rather than invent missing files.
    For test weeks, only validity counts, dates, keys and snapshot equality are reported.
    """
    config = config or DataConfig.from_env()
    before = reference_hashes()
    baseline_path = ROOT / "reports/phase0_audit.json"
    baseline = json.loads(baseline_path.read_text(encoding="utf-8")) if baseline_path.exists() else None
    phase0_match = (all(before.get(f["path"]) == f["sha256"] for f in baseline["files"])
                    if baseline is not None else None)
    config.report_dir.mkdir(parents=True, exist_ok=True)
    config.processed_dir.mkdir(parents=True, exist_ok=True)
    loader = VN2DataLoader(config)
    required = [loader.sales_path(w) for w in range(9)] + [
        config.data_dir / f"Week 0 - {label}.csv"
        for label in ["In Stock", "Master", "Submission Template"]] + [
        config.data_dir / "Week 0 - 2024-04-08 - Initial State.csv"]
    missing_files = [str(p) for p in required if not p.is_file()]
    if missing_files:
        raise FileNotFoundError(f"Missing required input files: {missing_files}")
    input_before = {p.name: sha256(p) for p in sorted(config.data_dir.glob("*.csv"))}
    tables = {}
    file_records, schema_records = [], []
    for path in sorted(config.data_dir.glob("*.csv")):
        kind = _kind(path.name)
        raw = read_raw(path)
        table = convert_table(raw, kind)
        tables[path.name] = table
        dates = list(raw.columns[2:]) if kind in {"sales", "in_stock"} else []
        payload = raw.iloc[:, 2:]
        quality = (numeric_quality(payload) if kind != "in_stock" else {
            "missing_cells": int(payload.isna().sum().sum()),
            "invalid_boolean_cells": int((payload.notna() & ~payload.isin(["True", "False"])).sum().sum()),
        })
        record = {
            "file": path.name, "kind": kind, "bytes": path.stat().st_size,
            "sha256": sha256(path),
            "encoding": "UTF-8 BOM" if path.read_bytes().startswith(b"\xef\xbb\xbf") else "ASCII (UTF-8 compatible)" if path.read_bytes().isascii() else "UTF-8",
            "rows": len(raw), "columns": len(raw.columns),
            "stores": int(table.Store.nunique()), "products": int(table.Product.nunique()),
            "unique_pairs": len(table[KEYS].drop_duplicates()),
            "duplicate_records": int(raw.duplicated().sum()),
            "duplicate_keys": int(raw.duplicated(KEYS).sum()),
            "missing_keys": int(raw[KEYS].isna().sum().sum()),
            "weeks": len(dates), "first_date": dates[0] if dates else None,
            "last_date": dates[-1] if dates else None,
            "scope": "integrity_only" if kind == "sales" and path != loader.sales_path(0) else "data_quality",
            **quality,
        }
        file_records.append(record)
        inferred = pd.read_csv(path, encoding="utf-8-sig")
        schema_records.extend({"file": path.name, "column": c, "position": i,
                               "raw_inferred_dtype": str(inferred[c].dtype),
                               "normalized_dtype": str(table[c].dtype),
                               "missing_cells": int(raw[c].isna().sum())}
                              for i, c in enumerate(raw.columns))
    history = loader.load_history()
    long = history.long
    counts = {
        "observations": len(long), "pairs": len(history.sales),
        "stores": int(long.Store.nunique()), "products": int(long.Product.nunique()),
        "weeks": int(long.date.nunique()), "start": str(long.date.min().date()), "end": str(long.date.max().date()),
        "missing_sales": int(long.sales.isna().sum()), "zero_sales": int(long.sales.eq(0).sum()),
        "positive_sales": int(long.sales.gt(0).sum()), "zero_sales_ratio": float(long.sales.eq(0).mean()),
        "missing_flags": int(long.in_stock.isna().sum()),
        "false_flags": int(long.in_stock.eq(False).sum()),
        "false_flags_ratio": float(long.in_stock.eq(False).mean()),
        "zero_and_false": int((long.sales.eq(0) & long.in_stock.eq(False)).sum()),
        "zero_and_true": int((long.sales.eq(0) & long.in_stock.eq(True)).sum()),
        "positive_and_false": int((long.sales.gt(0) & long.in_stock.eq(False)).sum()),
        "all_zero_series": int(long.groupby(KEYS).sales.max().eq(0).sum()),
    }
    # Compare shared observations by keys/date, not by row position; no demand summary.
    snapshot_checks = []
    previous = tables[loader.sales_path(0).name].set_index(KEYS)
    template_keys = history.template[KEYS].reset_index(drop=True)
    key_checks = []
    for name, table in tables.items():
        key_checks.append({"file": name,
                           "same_key_set": set(map(tuple, table[KEYS].to_numpy())) == set(map(tuple, template_keys.to_numpy())),
                           "same_key_order": table[KEYS].reset_index(drop=True).equals(template_keys)})
    for week in range(1, 9):
        current_table = tables[loader.sales_path(week).name]
        current = current_table.set_index(KEYS).reindex(previous.index)
        shared = list(previous.columns)
        equal = (current[shared].eq(previous) | (current[shared].isna() & previous.isna())).fillna(False)
        snapshot_checks.append({"week": week,
                                "calendar_matches": list(current_table.columns[2:]) == expected_dates(week),
                                "shared_cells": int(equal.size), "mismatches": int((~equal).sum().sum())})
        previous = current
    pd.DataFrame(file_records).to_csv(config.report_dir / "file_inventory.csv", index=False)
    pd.DataFrame(schema_records).to_csv(config.report_dir / "column_schema.csv", index=False)
    pd.DataFrame(key_checks).to_csv(config.report_dir / "key_consistency.csv", index=False)
    pd.DataFrame(snapshot_checks).to_csv(config.report_dir / "snapshot_consistency.csv", index=False)
    # Summary intentionally restricted to historical data quality, not forecasting EDA.
    by_series = long.groupby(KEYS, observed=True).agg(
        weeks=("date", "size"), missing_sales=("sales", lambda s: int(s.isna().sum())),
        zero_sales=("sales", lambda s: int(s.eq(0).sum())),
        false_flags=("in_stock", lambda s: int(s.eq(False).sum())))
    by_series.reset_index().to_csv(config.report_dir / "historical_series_quality.csv", index=False)
    pd.DataFrame([
        {"sales_status": "zero", "in_stock": True, "observations": counts["zero_and_true"]},
        {"sales_status": "zero", "in_stock": False, "observations": counts["zero_and_false"]},
        {"sales_status": "positive", "in_stock": False, "observations": counts["positive_and_false"]},
        {"sales_status": "positive", "in_stock": True,
         "observations": int((long.sales.gt(0) & long.in_stock.eq(True)).sum())},
    ]).to_csv(config.report_dir / "historical_zero_stockout.csv", index=False)
    hierarchy_checks = []
    for determinant, dependent in [("Product", c) for c in ["ProductGroup", "Division", "Department", "DepartmentGroup"]] + [
        ("Store", "StoreFormat"), ("Store", "Format"), ("ProductGroup", "Division"),
        ("Division", "Department"), ("Department", "DepartmentGroup"), ("StoreFormat", "Format")]:
        conflicts = history.master.groupby(determinant)[dependent].nunique(dropna=False).gt(1)
        hierarchy_checks.append({"determinant": determinant, "dependent": dependent,
                                 "conflicting_codes": int(conflicts.sum())})
    pd.DataFrame(hierarchy_checks).to_csv(config.report_dir / "hierarchy_consistency.csv", index=False)
    long.to_parquet(config.processed_dir / "historical_long.parquet", index=False)
    long.to_csv(config.processed_dir / "historical_long.csv", index=False, date_format="%Y-%m-%d")
    after = reference_hashes()
    checks = {
        "reference_unchanged_during_run": before == after,
        "reference_matches_phase0": phase0_match,
        "inputs_unchanged_during_run": input_before == {
            p.name: sha256(p) for p in sorted(config.data_dir.glob("*.csv"))},
        "all_key_sets_match": all(k["same_key_set"] for k in key_checks),
        "all_key_orders_match": all(k["same_key_order"] for k in key_checks),
        "snapshot_history_consistent": all(c["mismatches"] == 0 for c in snapshot_checks),
        "snapshot_calendars_valid": all(c["calendar_matches"] for c in snapshot_checks),
        "historical_shape_valid": (counts["observations"], counts["pairs"], counts["weeks"]) == (94043, 599, 157),
        "historical_cutoff_valid": bool(long.date.le(pd.Timestamp(HISTORY_END)).all()),
        "long_key_unique": not bool(long.duplicated(KEYS + ["date"]).any()),
        "hierarchies_consistent": all(h["conflicting_codes"] == 0 for h in hierarchy_checks),
    }
    outputs = {p.name: {"sha256": sha256(p), "bytes": p.stat().st_size}
               for p in [config.processed_dir / "historical_long.csv", config.processed_dir / "historical_long.parquet"]}
    revision = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=False)
    result = {
        "phase": 1, "run_time": datetime.now(ZoneInfo("Asia/Saigon")).isoformat(),
        "environment": {"python": sys.version, "executable": sys.executable,
                        "platform": platform.platform(), "pandas": pd.__version__,
                        "git_revision": revision.stdout.strip() if revision.returncode == 0 else None},
        "code_hashes": {p.relative_to(ROOT).as_posix(): sha256(p)
                        for p in [ROOT / "src/config.py", ROOT / "src/data_loader.py", ROOT / "src/data_audit.py",
                                  ROOT / "scripts/run_data_audit.py"]},
        "data_dir": str(config.data_dir.resolve()), "history": counts, "checks": checks,
        "files": file_records, "snapshot_checks": snapshot_checks,
        "hierarchy_checks": hierarchy_checks, "reference_hashes": before,
        "outputs": outputs,
        "protocol": "Test values used only for schema/domain/missing and shared-cell equality checks; no test demand statistics exported. Missing values retained; no imputation/outlier removal.",
    }
    (config.report_dir / "summary.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    LOGGER.info("Audit complete: %s", counts)
    return result
