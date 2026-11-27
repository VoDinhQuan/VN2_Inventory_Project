"""Compare independent and official simulation using a frozen benchmark order set."""
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import argparse
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
from src.config import ROOT
from src.data_audit import reference_hashes, sha256
from src.official_adapter import OfficialAdapter


def verify(run: Path) -> dict:
    """Verify order hashes first; write detailed parity evidence without tuning."""
    run = Path(run)
    manifest = json.loads((run / "reproduction.json").read_text(encoding="utf-8"))
    for name, digest in manifest["order_hashes"].items():
        if sha256(run / "orders_original" / name) != digest:
            raise ValueError(f"Frozen benchmark order changed: {name}")
    before = reference_hashes()
    source = (ROOT / manifest["source_relative_to_project"]
              if manifest.get("source_relative_to_project") else Path(manifest["source_dir"]))
    with OfficialAdapter(source, allow_official_test=True) as official:
        if official.copy_hashes != manifest["copy_hashes"]:
            raise ValueError("Official source/data differs from reproduction run")
        raw = official.simulator.read_orders(run / "orders_original")
        orders = [official.simulator.check_order(frame, official.data["template"].index) for frame in raw]
        summary, comparison, own = official.compare(orders)
        comparison.to_csv(run / "parity_by_week_field.csv", index=False)
        own.records.to_csv(run / "own_states.csv", index=False)
        own.weekly.to_csv(run / "own_weekly.csv")
        expected_states = official.simulator.run(orders, official.data)
        expected = pd.concat([table.reset_index().assign(Week=week)
                              for week, table in enumerate(expected_states[1:], 1)], ignore_index=True)
        expected.to_csv(run / "official_states.csv", index=False)
        summary["verified_at"] = datetime.now(ZoneInfo("Asia/Saigon")).isoformat()
        summary["code_hashes"] = {str(p.relative_to(ROOT)): sha256(p) for p in [
            ROOT / "src/inventory_engine.py", ROOT / "src/inventory_state.py", ROOT / "src/inventory_policy.py",
            ROOT / "src/official_adapter.py", ROOT / "scripts/verify_simulator.py"]}
    summary["reference_unchanged"] = reference_hashes() == before
    summary["passed"] = summary["passed"] and summary["reference_unchanged"]
    (run / "parity_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if not summary["passed"]:
        raise RuntimeError("Simulator parity failed; inspect field-level and per-SKU state outputs")
    return summary


def main() -> None:
    """Default to the latest frozen reproduction; never generate orders here."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", type=Path)
    args = parser.parse_args()
    if args.run_dir is None:
        pointer = json.loads((ROOT / "reports/benchmark/latest_reproduction.json").read_text(encoding="utf-8"))
        run = ROOT / "reports/benchmark" / pointer["run_dir"]
        if sha256(run / "reproduction.json") != pointer["manifest_sha256"]:
            raise ValueError("Reproduction manifest changed")
    else:
        run = args.run_dir
    verify(run)


if __name__ == "__main__":
    main()
