"""Policy interface with explicit as-of information and no current-week demand."""
from dataclasses import dataclass
from typing import Protocol

import pandas as pd

from .inventory_state import InventoryState


@dataclass(frozen=True)
class PolicyContext:
    """A decision before `week` sales, after week−1, before this week's receipts.

    `state` includes receipts due this week in its pipeline. Forecast/policy code
    must not count these twice. Frames and state supplied by replay are copies.
    """
    week: int
    as_of: pd.Timestamp
    sales: pd.DataFrame
    in_stock: pd.DataFrame
    master: pd.DataFrame
    state: InventoryState

    def __post_init__(self) -> None:
        if self.state.week != self.week - 1:
            raise ValueError("Policy state must end in the preceding week")
        for table in [self.sales, self.in_stock]:
            if not table.index.equals(self.state.index):
                raise ValueError("Policy context key/order mismatch")
            dates = pd.to_datetime(table.columns)
            if dates.has_duplicates or (dates > self.as_of).any():
                raise ValueError("Policy context exposes future or duplicate dates")
        if not self.sales.columns.equals(self.in_stock.columns):
            raise ValueError("Sales and stock flags must have identical known weeks")
        if not self.master.index.equals(self.state.index):
            raise ValueError("Master key/order mismatch")


class InventoryPolicy(Protocol):
    """Return finite nonnegative integer orders indexed like context.state.index."""

    def __call__(self, context: PolicyContext) -> pd.Series:
        """Decide using only the supplied historical information."""
        ...
