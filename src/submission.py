"""Independent official-schema order validation and template-ordered CSV export."""
from pathlib import Path
from collections.abc import Sequence

import pandas as pd

from .config import KEYS
from .data_loader import week_date
from .inventory_state import quantity, validate_index


def template_index(template: pd.DataFrame) -> pd.MultiIndex:
    """Extract canonical template keys, retaining the supplied row order."""
    if not set(KEYS).issubset(template.columns):
        raise ValueError("Template needs Store and Product")
    index = pd.MultiIndex.from_frame(template[KEYS])
    validate_index(index)
    return index


def normalize_order(order: pd.Series | pd.DataFrame | Sequence[int], index: pd.MultiIndex,
                    *, align_by_key: bool = False) -> pd.Series:
    """Reject invalid quantities; optional explicit reindex by complete unique keys.

    No flooring, rounding, NaN fill or row truncation. Unindexed sequences are
    assumed already in template order. Indexed data must have matching key names.
    """
    validate_index(index)
    if isinstance(order, pd.DataFrame):
        frame = order.copy()
        if set(KEYS).issubset(frame.columns):
            frame = frame.set_index(KEYS)
        if frame.shape[1] != 1:
            raise ValueError("Order must have one quantity column besides keys")
        order = frame.iloc[:, 0]
    if not isinstance(order, pd.Series):
        if len(order) != len(index):
            raise ValueError("Order length does not match template")
        order = pd.Series(order, index=index)
    validate_index(order.index)
    if align_by_key:
        if set(order.index) != set(index):
            raise ValueError("Order keys differ from template")
        order = order.reindex(index)
    return quantity(order, index, "Orders")


def export_order(order: pd.Series | pd.DataFrame | Sequence[int], template: pd.DataFrame,
                 destination: Path, *, overwrite: bool = False) -> Path:
    """Export keys and one Orders column in exact template order, safely by default."""
    index = template_index(template)
    normalized = normalize_order(order, index, align_by_key=True)
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w" if overwrite else "x", encoding="utf-8", newline="") as handle:
        normalized.to_frame().reset_index().to_csv(handle, index=False)
    return path


def export_six_orders(orders: Sequence[pd.Series], template: pd.DataFrame,
                      folder: Path) -> list[Path]:
    """Use official filenames for Weeks 1..6; refuse to overwrite previous runs."""
    if len(orders) != 6:
        raise ValueError("Official submission needs exactly six orders")
    index = template_index(template)
    normalized = [normalize_order(o, index, align_by_key=True) for o in orders]
    paths = [Path(folder) / f"Week {week} - {week_date(week)} - Order.csv" for week in range(1, 7)]
    if any(p.exists() for p in paths):
        raise FileExistsError("Submission folder already contains order files")
    return [export_order(o, template, p) for o, p in zip(normalized, paths)]
