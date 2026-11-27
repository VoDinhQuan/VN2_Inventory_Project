"""Portable paths and verified VN2 schema constants."""
from dataclasses import dataclass
from pathlib import Path
import os

ROOT = Path(__file__).resolve().parents[1]
KEYS = ["Store", "Product"]
HISTORY_START = "2021-04-12"
HISTORY_END = "2024-04-08"
MASTER_COLUMNS = KEYS + ["ProductGroup", "Division", "Department", "DepartmentGroup", "StoreFormat", "Format"]
STATE_COLUMNS = KEYS + ["Start Inventory", "Sales", "Missed Sales", "End Inventory",
                        "In Transit W+1", "In Transit W+2", "Holding Cost", "Shortage Cost",
                        "Cumulative Holding Cost", "Cumulative Shortage Cost"]
COST_COLUMNS = ["Holding Cost", "Shortage Cost", "Cumulative Holding Cost", "Cumulative Shortage Cost"]


@dataclass(frozen=True)
class DataConfig:
    """Paths may be supplied explicitly or via VN2_DATA_DIR; never depend on cwd."""

    data_dir: Path = ROOT / "reference/vn2_original/vn2-inventory-competition/Data"
    report_dir: Path = ROOT / "reports/data_audit"
    processed_dir: Path = ROOT / "data/processed"

    @classmethod
    def from_env(cls) -> "DataConfig":
        """Resolve optional raw-data override."""
        return cls(data_dir=Path(os.environ.get("VN2_DATA_DIR", str(cls().data_dir))))
