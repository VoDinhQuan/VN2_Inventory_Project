"""Validated inventory state and an absolute-week delivery pipeline."""
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from .config import KEYS


def validate_index(index: pd.Index) -> None:
    """Require unique Store/Product pairs in a known order."""
    if not isinstance(index, pd.MultiIndex) or list(index.names) != KEYS or not index.is_unique or len(index) == 0:
        raise ValueError("Expected nonempty unique MultiIndex named Store,Product")
    keys = index.to_frame(index=False)
    if keys.isna().any().any():
        raise ValueError("Missing Store/Product keys")
    for column in keys:
        values = pd.to_numeric(keys[column], errors="coerce").to_numpy(dtype=float)
        if not np.isfinite(values).all() or not (values == np.floor(values)).all():
            raise ValueError("Store/Product keys must be finite integers")


def quantity(values: pd.Series, index: pd.Index, name: str) -> pd.Series:
    """Validate ordered, nonnegative integer units without rounding or filling."""
    validate_index(index)
    if not isinstance(values, pd.Series) or not values.index.equals(index):
        raise ValueError(f"{name}: Series index must exactly match Store/Product order")
    numeric = pd.to_numeric(values, errors="coerce").to_numpy(dtype=float, na_value=np.nan)
    if not np.isfinite(numeric).all() or (numeric < 0).any() or not (numeric == np.floor(numeric)).all():
        raise ValueError(f"{name}: units must be finite nonnegative integers")
    # float64 cannot distinguish every integer beyond 2**53; refuse unsafe quantities.
    if (numeric > 2**53 - 1).any():
        raise ValueError(f"{name}: units exceed exact supported integer range")
    return pd.Series(numeric.astype("int64"), index=index.copy(), name=name)


def cost_vector(values: pd.Series, index: pd.Index, name: str) -> pd.Series:
    """Validate monetary state independently from unit quantities."""
    if not values.index.equals(index):
        raise ValueError(f"{name}: index mismatch")
    numeric = pd.to_numeric(values, errors="coerce").to_numpy(dtype=float, na_value=np.nan)
    if not np.isfinite(numeric).all() or (numeric < 0).any():
        raise ValueError(f"{name}: invalid monetary values")
    return pd.Series(numeric, index=index.copy(), name=name)


@dataclass
class InventoryState:
    """End of `week`, with pipeline entries keyed by absolute delivery week.

    No backlog field exists. Missing pipeline entry means no scheduled delivery,
    not missing observed data. Snapshot objects are copied before policy access.
    """
    week: int
    on_hand: pd.Series
    pipeline: dict[int, pd.Series] = field(default_factory=dict)
    cumulative_holding: pd.Series | None = None
    cumulative_shortage: pd.Series | None = None

    def __post_init__(self) -> None:
        if type(self.week) is not int or self.week < 0:
            raise ValueError("State week must be a nonnegative integer")
        self.on_hand = quantity(self.on_hand, self.on_hand.index, "End Inventory")
        for arrival, units in self.pipeline.items():
            if type(arrival) is not int or arrival <= self.week:
                raise ValueError("Pipeline must contain future absolute delivery weeks")
            self.pipeline[arrival] = quantity(units, self.index, f"Arrival {arrival}")
        for name in ["cumulative_holding", "cumulative_shortage"]:
            value = getattr(self, name)
            setattr(self, name, cost_vector(value if value is not None else self.zeros(), self.index, name))

    @property
    def index(self) -> pd.MultiIndex:
        """Stable order of actual Store/Product pairs."""
        return self.on_hand.index

    def zeros(self) -> pd.Series:
        """A zero order/receipt over actual pairs, never a Cartesian product."""
        return pd.Series(0, index=self.index, dtype="int64")

    def copy(self) -> "InventoryState":
        """Deep snapshot preventing a policy from changing the live state."""
        return InventoryState(self.week, self.on_hand.copy(), {w: s.copy() for w, s in self.pipeline.items()},
                              self.cumulative_holding.copy(), self.cumulative_shortage.copy())

    def inventory_position(self) -> pd.Series:
        """On-hand plus every pending receipt; lost sales are never subtracted."""
        position = self.on_hand.copy()
        for units in self.pipeline.values():
            position = position + units
        return position.rename("Inventory Position")

    @classmethod
    def from_official(cls, table: pd.DataFrame, week: int = 0) -> "InventoryState":
        """Convert the official two-slot snapshot without inventing past inventory."""
        return cls(week, table["End Inventory"],
                   {week + offset: table[f"In Transit W+{offset}"] for offset in [1, 2]},
                   table["Cumulative Holding Cost"], table["Cumulative Shortage Cost"])
