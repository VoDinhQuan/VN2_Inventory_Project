"""CLI: audit VN2 and export historical long data, without test demand analysis."""
from pathlib import Path
import argparse
import json
import logging
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.config import DataConfig
from src.data_audit import run_audit


def main() -> None:
    """Parse portable paths and execute the data audit."""
    defaults = DataConfig.from_env()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=defaults.data_dir)
    parser.add_argument("--report-dir", type=Path, default=defaults.report_dir)
    parser.add_argument("--processed-dir", type=Path, default=defaults.processed_dir)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    result = run_audit(DataConfig(args.data_dir, args.report_dir, args.processed_dir))
    print(json.dumps({"history": result["history"], "checks": result["checks"]}, indent=2))
    if any(value is False for value in result["checks"].values()):
        raise SystemExit("Audit consistency checks failed; inspect summary.json")


if __name__ == "__main__":
    main()
