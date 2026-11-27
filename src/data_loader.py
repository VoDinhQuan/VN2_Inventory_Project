"""Validated, lossless VN2 loading with separate historical and official-test APIs."""
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
import csv
import logging

import numpy as np
import pandas as pd

from .config import (COST_COLUMNS, HISTORY_END, HISTORY_START, KEYS, MASTER_COLUMNS,
                     STATE_COLUMNS, DataConfig)

LOGGER = logging.getLogger(__name__)


class DataValidationError(ValueError):
    """Input violates the documented schema; original files remain untouched."""


def week_date(week: int) -> str:
    """Return the Monday of VN2 week 0..8."""
    if not isinstance(week, int) or isinstance(week, bool) or not 0 <= week <= 8:
        raise ValueError("week must be an integer from 0 to 8")
    return (date.fromisoformat(HISTORY_END) + timedelta(weeks=week)).isoformat()


def expected_dates(week: int = 0) -> list[str]:
    """Expected continuous weekly history through a given competition week."""
    return pd.date_range(HISTORY_START, week_date(week), freq="W-MON").strftime("%Y-%m-%d").tolist()


def read_raw(path: Path) -> pd.DataFrame:
    """Read UTF-8 CSV lexically; only empty cells are missing, never zero.

    Duplicate headers and ragged rows are rejected before pandas can rename/drop them.
    Literal NA/null strings remain strings and will fail numeric/boolean validation.
    """
    path = Path(path)
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        header = next(reader, [])
        if not header or len(header) != len(set(header)):
            raise DataValidationError(f"{path.name}: empty or duplicate header")
        for row_number, row in enumerate(reader, 2):
            if len(row) != len(header):
                raise DataValidationError(f"{path.name}: ragged row {row_number}")
    return pd.read_csv(path, encoding="utf-8-sig", dtype="string", keep_default_na=False,
                       na_values=[""], skip_blank_lines=False)


def validate_keys(frame: pd.DataFrame) -> None:
    """Require nonmissing unique integer Store–Product keys, without dropping rows."""
    if not set(KEYS).issubset(frame.columns):
        raise DataValidationError("Missing Store/Product key columns")
    if frame.empty or frame[KEYS].isna().any().any():
        raise DataValidationError("Empty table or missing Store/Product keys")
    for column in KEYS:
        values = pd.to_numeric(frame[column], errors="coerce")
        if values.isna().any() or (~np.isfinite(values.astype(float))).any() or (values % 1 != 0).any():
            raise DataValidationError(f"Invalid integer key {column}")
    numeric_keys = frame[KEYS].astype("int64")
    if numeric_keys.duplicated().any():
        raise DataValidationError("Duplicate Store/Product keys")


def validate_calendar(columns: list[str]) -> None:
    """Require canonical, sorted, continuous Monday date columns."""
    if not columns or len(columns) != len(set(columns)):
        raise DataValidationError("Empty or duplicate weekly dates")
    try:
        dates = [date.fromisoformat(c) for c in columns]
    except ValueError as error:
        raise DataValidationError("Invalid weekly date header") from error
    if any(d.isoformat() != c or d.weekday() != 0 for d, c in zip(dates, columns)):
        raise DataValidationError("Dates must be canonical Mondays")
    if any(b - a != timedelta(days=7) for a, b in zip(dates, dates[1:])):
        raise DataValidationError("Weekly dates must be ordered and continuous")


def convert_table(raw: pd.DataFrame, kind: str) -> pd.DataFrame:
    """Validate and normalize nullable types, retaining all missing observations."""
    validate_keys(raw)
    frame = raw.copy()
    if list(frame.columns[:2]) != KEYS:
        raise DataValidationError("First columns must be Store,Product")
    if kind in {"sales", "in_stock"}:
        validate_calendar(list(frame.columns[2:]))
    elif kind == "master":
        if list(frame.columns) != MASTER_COLUMNS:
            raise DataValidationError("Unexpected Master schema")
    elif kind == "initial":
        if list(frame.columns) != STATE_COLUMNS:
            raise DataValidationError("Unexpected Initial State schema")
    elif kind == "template":
        if list(frame.columns) != KEYS + ["0"]:
            raise DataValidationError("Unexpected Submission Template schema")
    else:
        raise ValueError(f"Unknown table kind: {kind}")
    for column in frame:
        if kind == "in_stock" and column not in KEYS:
            if not frame[column].dropna().isin(["True", "False"]).all():
                raise DataValidationError(f"Invalid boolean flag in {column}")
            frame[column] = frame[column].map({"True": True, "False": False}).astype("boolean")
            continue
        values = pd.to_numeric(frame[column], errors="coerce")
        invalid = frame[column].notna() & values.isna()
        if invalid.any() or (~np.isfinite(values.dropna().astype(float))).any():
            raise DataValidationError(f"Invalid numeric values in {column}")
        if column not in KEYS and (values.dropna() < 0).any():
            raise DataValidationError(f"Negative values in {column}")
        is_cost = kind == "initial" and column in COST_COLUMNS
        if not is_cost and (values.dropna() % 1 != 0).any():
            raise DataValidationError(f"Non-integer units/code in {column}")
        frame[column] = values.astype("Float64" if is_cost else "Int64")
    return frame


def to_long(wide: pd.DataFrame, value_name: str) -> pd.DataFrame:
    """Unpivot existing pairs only; preserve missing values and zero-valued cells."""
    validate_keys(wide)
    validate_calendar(list(wide.columns[2:]))
    long = wide.melt(id_vars=KEYS, var_name="date", value_name=value_name)
    long["date"] = pd.to_datetime(long["date"], format="%Y-%m-%d")
    return long.sort_values(KEYS + ["date"], kind="stable").reset_index(drop=True)


def join_history(sales: pd.DataFrame, flags: pd.DataFrame, master: pd.DataFrame) -> pd.DataFrame:
    """Join strictly by actual keys/date, reject lost or multiplied rows."""
    validate_keys(master)
    join_keys = KEYS + ["date"]
    if sales.duplicated(join_keys).any() or flags.duplicated(join_keys).any():
        raise DataValidationError("Duplicate Store/Product/date in long data")
    if set(map(tuple, sales[join_keys].to_numpy())) != set(map(tuple, flags[join_keys].to_numpy())):
        raise DataValidationError("Sales and flags have different key/date coverage")
    if set(map(tuple, sales[KEYS].drop_duplicates().to_numpy())) != set(map(tuple, master[KEYS].to_numpy())):
        raise DataValidationError("Master and sales have different pair coverage")
    joined = sales.merge(flags, on=join_keys, how="left", validate="one_to_one")
    joined = joined.merge(master, on=KEYS, how="left", validate="many_to_one")
    return joined.sort_values(join_keys, kind="stable").reset_index(drop=True)


@dataclass
class HistoricalData:
    """Historical observations and static data; no future flags/test demand included."""
    sales: pd.DataFrame
    in_stock: pd.DataFrame
    master: pd.DataFrame
    initial_state: pd.DataFrame | None
    template: pd.DataFrame
    long: pd.DataFrame


class VN2DataLoader:
    """Load VN2 from a configurable folder with explicit test access."""

    def __init__(self, config: DataConfig | None = None) -> None:
        self.config = config or DataConfig.from_env()

    def sales_path(self, week: int = 0) -> Path:
        """Resolve one official sales snapshot."""
        return self.config.data_dir / f"Week {week} - {week_date(week)} - Sales.csv"

    def read(self, filename: str, kind: str) -> pd.DataFrame:
        """Validate a named input CSV, without repair or imputation."""
        return convert_table(read_raw(self.config.data_dir / filename), kind)

    def load_history(self, as_of: str = HISTORY_END) -> HistoricalData:
        """Load history only; reject cutoff after Week 0 and never open Week 1–8."""
        cutoff = pd.Timestamp(as_of)
        if not pd.Timestamp(HISTORY_START) <= cutoff <= pd.Timestamp(HISTORY_END):
            raise ValueError("Historical cutoff must be within Week 0 history")
        sales = self.read(self.sales_path(0).name, "sales")
        if list(sales.columns[2:]) != expected_dates():
            raise DataValidationError("Week 0 does not have the expected historical calendar")
        dates = [c for c in sales.columns[2:] if pd.Timestamp(c) <= cutoff]
        sales = sales[KEYS + dates].copy()
        # Select columns BEFORE conversion so malformed future flag values cannot affect history.
        flag_raw = read_raw(self.config.data_dir / "Week 0 - In Stock.csv")
        validate_calendar(list(flag_raw.columns[2:]))
        if list(flag_raw.columns[2:]) != expected_dates(8):
            raise DataValidationError("Unexpected In Stock calendar")
        flags = convert_table(flag_raw[KEYS + dates], "in_stock")
        master = self.read("Week 0 - Master.csv", "master")
        initial = self.read("Week 0 - 2024-04-08 - Initial State.csv", "initial")
        template = self.read("Week 0 - Submission Template.csv", "template")
        base_keys = set(map(tuple, sales[KEYS].to_numpy()))
        for label, table in [("flags", flags), ("master", master), ("initial", initial), ("template", template)]:
            if set(map(tuple, table[KEYS].to_numpy())) != base_keys:
                raise DataValidationError(f"{label}: mismatched Store/Product pairs")
        long = join_history(to_long(sales, "sales"), to_long(flags, "in_stock"), master)
        long["sales_missing"] = long["sales"].isna()
        long["in_stock_missing"] = long["in_stock"].isna()
        long["suspected_censored"] = long["in_stock"].eq(False).astype("boolean")
        long["split"] = "historical"
        LOGGER.info("Loaded %s historical observations", len(long))
        # Official initial inventory is dated Week 0, never expose it at an earlier origin.
        return HistoricalData(sales, flags, master,
                              initial if cutoff == pd.Timestamp(HISTORY_END) else None, template, long)

    def load_official_test(self, *, allow_official_test: bool = False) -> pd.DataFrame:
        """Explicit evaluation-only API; default denies test demand access.

        Phase 1 auditing does not call this method and does not export test demand.
        """
        if not allow_official_test:
            raise PermissionError("Official test is isolated; explicit evaluation access required")
        snapshot = self.read(self.sales_path(8).name, "sales")
        if list(snapshot.columns[2:]) != expected_dates(8):
            raise DataValidationError("Unexpected Week 8 calendar")
        dates = [week_date(w) for w in range(1, 9)]
        result = to_long(snapshot[KEYS + dates], "simulation_input_demand")
        result["split"] = "official_test"
        return result
