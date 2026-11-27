"""Read-only Phase 0 inventory: hash references and inspect CSV structure only."""
from pathlib import Path
import csv
import hashlib
import importlib
import importlib.metadata as metadata
import json
import platform
import sys

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    """Write reproducible structural evidence without evaluating test demand."""
    files = []
    for path in sorted((ROOT / "reference").rglob("*")):
        if not path.is_file():
            continue
        content = path.read_bytes()
        item = {"path": path.relative_to(ROOT).as_posix(), "bytes": len(content),
                "sha256": hashlib.sha256(content).hexdigest()}
        if path.suffix.lower() == ".csv":
            # Deliberately do not record, summarize or evaluate sales values.
            rows = list(csv.reader(content.decode("utf-8-sig").splitlines()))
            header = rows[0]
            keys = [tuple(row[:2]) for row in rows[1:]]
            item.update(encoding="utf-8-sig compatible", rows=len(keys), columns=header,
                        unique_keys=len(set(keys)), stores=len({k[0] for k in keys}),
                        products=len({k[1] for k in keys}),
                        rectangular=all(len(row) == len(header) for row in rows[1:]))
        files.append(item)
    dependencies = {}
    for package, module in [("numpy", "numpy"), ("pandas", "pandas"),
                            ("lightgbm", "lightgbm"), ("catboost", "catboost"),
                            ("scikit-learn", "sklearn"), ("streamlit", "streamlit"),
                            ("pytest", "pytest"), ("plotly", "plotly")]:
        try:
            importlib.import_module(module)
            dependencies[package] = {"version": metadata.version(package), "import": "ok"}
        except Exception as error:
            dependencies[package] = {"import": "failed", "error": str(error)}
    installed = {d.metadata["Name"].lower().replace("_", "-"): d.version
                 for d in metadata.distributions()}
    mismatches = []
    for line in (ROOT / "requirements-lock.txt").read_text(encoding="utf-8-sig").splitlines():
        if "==" in line:
            name, version = line.strip().split("==", 1)
            actual = installed.get(name.lower().replace("_", "-"))
            if actual != version:
                mismatches.append({"package": name, "expected": version, "installed": actual})
    tables = [f for f in files if "rows" in f]
    key_orders = []
    for table in tables:
        with (ROOT / table["path"]).open(encoding="utf-8-sig", newline="") as handle:
            key_orders.append([row[:2] for row in list(csv.reader(handle))[1:]])
    checks = {
        "reference_files_18": len(files) == 18,
        "csv_files_13": len(tables) == 13,
        "all_csv_599_unique_rows": all(t["rows"] == t["unique_keys"] == 599 for t in tables),
        "same_key_order": all(keys == key_orders[0] for keys in key_orders),
        "all_csv_rectangular": all(t["rectangular"] for t in tables),
        "dependency_imports": all(d["import"] == "ok" for d in dependencies.values()),
        "lock_matches_environment": not mismatches,
    }
    result = {"phase": 0, "date_local": "2026-11-27", "timezone": "Asia/Saigon",
              "python": sys.version, "executable": sys.executable, "platform": platform.platform(),
              "files": files, "dependencies": dependencies, "lock_mismatches": mismatches,
              "checks": checks,
              "scope": "Structural inspection only; no official simulation, training or demand metrics."}
    output = ROOT / "reports" / "phase0_audit.json"
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"checks": checks, "dependencies": dependencies,
                      "lock_mismatches": mismatches}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
