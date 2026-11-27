"""Reproduce the unchanged official benchmark in a disposable copied workspace."""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import argparse
import json
import logging
import platform
import shutil
import sys
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from src.config import ROOT
from src.data_audit import reference_hashes, sha256
from src.official_adapter import DEFAULT_OFFICIAL, OfficialAdapter
from src.submission import export_six_orders


def reproduce(source: Path = DEFAULT_OFFICIAL, output_root: Path = ROOT / "reports/benchmark") -> Path:
    """Execute README commands and retain only isolated reproduction evidence."""
    now = datetime.now(ZoneInfo("Asia/Saigon"))
    run = output_root / (now.strftime("%Y%m%dT%H%M%S") + "_" + uuid.uuid4().hex[:8])
    run.mkdir(parents=True, exist_ok=False)
    before = reference_hashes()
    with OfficialAdapter(source, allow_official_test=True) as official:
        cli = official.cli("vn2_play.py", "vn2_benchmark.py")
        (run / "official_replay_stdout.txt").write_text(cli.stdout, encoding="utf-8")
        (run / "official_replay_stderr.txt").write_text(cli.stderr, encoding="utf-8")
        original_folder = official.folder / "Orders - vn2_benchmark"
        shutil.copytree(original_folder, run / "orders_original")
        raw = official.simulator.read_orders(original_folder)
        index = official.data["template"].index
        orders = [official.simulator.check_order(frame, index) for frame in raw]
        export_six_orders(orders, official.data["template"].reset_index(), run / "submission")
        scorer_cli = official.cli("vn2_simulate.py", str((run / "submission").resolve()))
        (run / "official_simulate_stdout.txt").write_text(scorer_cli.stdout, encoding="utf-8")
        (run / "official_simulate_stderr.txt").write_text(scorer_cli.stderr, encoding="utf-8")
        states = official.simulator.run(orders, official.data)
        weekly = official.simulator.summarize(states)
        weekly.to_csv(run / "official_weekly.csv")
        setup = official.simulator.setup(weekly)
        score = official.simulator.score(weekly)
        pd.DataFrame({"Week": range(1, 7), "Total Order Quantity": [int(o.sum()) for o in orders]}).to_csv(
            run / "order_totals.csv", index=False)
        result = {
            "phase": 2, "purpose": "fixed_official_benchmark_reproduction_only", "run_time": now.isoformat(),
            "source_dir": str(source.resolve()),
            "source_relative_to_project": source.resolve().relative_to(ROOT).as_posix() if source.resolve().is_relative_to(ROOT) else None,
            "policy": "original vn2_benchmark.py; MOVING_AVERAGE=13, COVERAGE=4 unchanged",
            "readme_commands": ["python vn2_play.py vn2_benchmark.py", "python vn2_simulate.py <submission>"],
            "actual_replay_command": cli.args, "actual_scoring_command": scorer_cli.args,
            "isolation": "byte-identical temporary copy; separate subprocess, sanitized environment, no reference writes; same venv dependencies",
            "python": sys.version, "executable": sys.executable, "platform": platform.platform(),
            "numpy": np.__version__, "pandas": pd.__version__, "copy_hashes": official.copy_hashes,
            "reference_hashes_before": before,
            "setup_weeks_1_2": setup, "score_weeks_3_8": score,
            "setup_raw": float(weekly.loc[[1, 2], "Cost"].sum()),
            "score_raw": float(weekly.loc[range(3, 9), "Cost"].sum()),
            "total_weeks_1_8": float(weekly.Cost.sum()),
            "published_setup": 913.8, "published_score": 4334.0,
            "setup_matches_published": abs(setup - 913.8) <= 1e-9,
            "score_matches_published": abs(score - 4334.0) <= 1e-9,
            "code_hashes": {str(p.relative_to(ROOT)): sha256(p) for p in [
                ROOT / "scripts/reproduce_benchmark.py", ROOT / "src/official_adapter.py", ROOT / "src/submission.py"]},
        }
    result["reference_unchanged"] = reference_hashes() == before
    result["order_hashes"] = {p.name: sha256(p) for p in (run / "orders_original").glob("*.csv")}
    result["exported_order_hashes"] = {p.name: sha256(p) for p in (run / "submission").glob("*.csv")}
    (run / "reproduction.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    pointer = {"run_dir": run.name, "manifest_sha256": sha256(run / "reproduction.json")}
    (output_root / "latest_reproduction.json").write_text(json.dumps(pointer, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"run_dir": str(run), "setup": setup, "score": score,
                      "total_8_weeks": result["total_weeks_1_8"], "reference_unchanged": result["reference_unchanged"]}, indent=2))
    if not all(result[k] for k in ["setup_matches_published", "score_matches_published", "reference_unchanged"]):
        raise RuntimeError("Benchmark mismatch: inspect preserved CLI logs/manifest; no inputs were modified")
    return run


def main() -> None:
    """CLI with explicit source/output overrides."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--official-dir", type=Path, default=DEFAULT_OFFICIAL)
    parser.add_argument("--output-dir", type=Path, default=ROOT / "reports/benchmark")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO)
    reproduce(args.official_dir, args.output_dir)


if __name__ == "__main__":
    main()
