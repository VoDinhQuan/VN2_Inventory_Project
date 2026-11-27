"""Independent weekly lost-sales simulator; never calls official simulation code."""
from dataclasses import dataclass
import math
import logging

import pandas as pd

from .inventory_policy import InventoryPolicy, PolicyContext
from .inventory_state import InventoryState, quantity

LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True)
class InventoryConfig:
    """Weekly timing; nondefault settings are explicitly what-if scenarios.

    Decisions: 1, 1+review_period, ... through last_order_week. Zero lead time
    means a new order arrives before sales in its own decision week.
    """
    holding_cost: float = 0.2
    shortage_cost: float = 1.0
    lead_time: int = 2
    review_period: int = 1
    horizon: int = 8
    last_order_week: int = 6
    score_start: int = 3
    week_zero: str = "2024-04-08"

    def __post_init__(self) -> None:
        for name in ["holding_cost", "shortage_cost"]:
            value = getattr(self, name)
            if isinstance(value, bool) or not math.isfinite(value) or value < 0:
                raise ValueError(f"{name} must be finite and nonnegative")
        for name, lower in [("lead_time", 0), ("review_period", 1), ("horizon", 1),
                            ("last_order_week", 0), ("score_start", 1)]:
            if type(getattr(self, name)) is not int or getattr(self, name) < lower:
                raise ValueError(f"Invalid {name}")
        if self.last_order_week > self.horizon or self.score_start > self.horizon:
            raise ValueError("Decision/scoring window exceeds horizon")
        timestamp = pd.Timestamp(self.week_zero)
        if pd.isna(timestamp) or timestamp.day_of_week != 0 or timestamp != timestamp.normalize() or timestamp.tz is not None:
            raise ValueError("week_zero must be an unzoned Monday date")

    def decision_allowed(self, week: int) -> bool:
        """Whether orders may be placed at the start of this week."""
        return 1 <= week <= self.last_order_week and (week - 1) % self.review_period == 0

    @property
    def scenario(self) -> str:
        """Avoid labeling changed operational rules as official VN2 results."""
        return "official_vn2" if self == InventoryConfig() else "what_if"


@dataclass
class SimulationResult:
    """Per-SKU weekly records, end states and aggregate costs without hidden rounding."""
    config: InventoryConfig
    records: pd.DataFrame
    states: list[InventoryState]

    @property
    def weekly(self) -> pd.DataFrame:
        """Sum inventory/flow/cost, excluding cumulative columns from total cost."""
        columns = ["Receipts", "Orders", "Start Inventory", "Sales", "Missed Sales", "End Inventory",
                   "In Transit", "Holding Cost", "Shortage Cost"]
        grouped = self.records.groupby("Week", sort=True)[columns].sum()
        grouped["Cost"] = grouped["Holding Cost"] + grouped["Shortage Cost"]
        return grouped

    @property
    def setup_cost(self) -> float:
        """Cost before score_start, without rounding."""
        weekly = self.weekly
        return float(weekly.loc[weekly.index < self.config.score_start, "Cost"].sum())

    @property
    def score(self) -> float:
        """Cost from score_start through horizon, without rounding."""
        weekly = self.weekly
        return float(weekly.loc[weekly.index >= self.config.score_start, "Cost"].sum())


class InventoryEngine:
    """Receive absolute-week arrivals, serve demand and carry only excess stock."""

    def __init__(self, config: InventoryConfig | None = None) -> None:
        self.config = config or InventoryConfig()

    def step(self, previous: InventoryState, demand: pd.Series,
             orders: pd.Series) -> tuple[InventoryState, pd.DataFrame]:
        """One week: validate order, schedule arrival, receive, sell, cost, snapshot."""
        week = previous.week + 1
        if week > self.config.horizon:
            raise ValueError("State is already at the configured horizon")
        demand = quantity(demand, previous.index, "Demand")
        orders = quantity(orders, previous.index, "Orders")
        if not self.config.decision_allowed(week) and orders.any():
            raise ValueError(f"Orders are not allowed in week {week}")
        pipeline = {arrival: units.copy() for arrival, units in previous.pipeline.items()}
        arrival = week + self.config.lead_time
        if orders.any():
            pipeline[arrival] = pipeline.get(arrival, previous.zeros()) + orders
        receipts = pipeline.pop(week, previous.zeros())
        start = previous.on_hand + receipts
        served = pd.concat([start, demand], axis=1).min(axis=1).astype("int64")
        lost = demand - served
        ending = start - served
        holding = ending * self.config.holding_cost
        shortage = lost * self.config.shortage_cost
        state = InventoryState(week, ending, pipeline,
                               previous.cumulative_holding + holding,
                               previous.cumulative_shortage + shortage)
        frame = pd.DataFrame({
            "Week": week, "Date": pd.Timestamp(self.config.week_zero) + pd.Timedelta(weeks=week),
            "Receipts": receipts, "Orders": orders, "Start Inventory": start,
            "Sales": served, "Missed Sales": lost, "End Inventory": ending,
            "In Transit": state.inventory_position() - ending,
            "Holding Cost": holding, "Shortage Cost": shortage,
            "Cumulative Holding Cost": state.cumulative_holding,
            "Cumulative Shortage Cost": state.cumulative_shortage,
        }, index=previous.index)
        # Relative slots are a presentation of the absolute schedule, not a second pipeline.
        for offset in range(1, max(2, self.config.lead_time) + 1):
            frame[f"In Transit W+{offset}"] = state.pipeline.get(week + offset, state.zeros())
        return state, frame

    def run(self, initial: InventoryState, demand: pd.DataFrame,
            orders: dict[int, pd.Series]) -> SimulationResult:
        """Evaluate fixed orders; demand columns must be integer weeks 1..horizon."""
        self._validate_run(initial, demand)
        for week in orders:
            if type(week) is not int or not 1 <= week <= self.config.horizon:
                raise ValueError("Order week outside simulation")
        states, frames = [initial.copy()], []
        for week in range(1, self.config.horizon + 1):
            state, frame = self.step(states[-1], demand[week], orders.get(week, initial.zeros()))
            states.append(state)
            frames.append(frame.reset_index())
        LOGGER.info("Simulated %s weeks (%s)", self.config.horizon, self.config.scenario)
        return SimulationResult(self.config, pd.concat(frames, ignore_index=True), states)

    def _validate_run(self, initial: InventoryState, demand: pd.DataFrame) -> None:
        """Reject ambiguous week/index alignment before evaluating any demand."""
        if initial.week != 0 or not demand.index.equals(initial.index):
            raise ValueError("Run requires week 0 state and matching demand index")
        if list(demand.columns) != list(range(1, self.config.horizon + 1)):
            raise ValueError("Demand columns must be weeks 1..horizon in order")

    def replay(self, initial: InventoryState, demand: pd.DataFrame, policy: InventoryPolicy,
               sales_history: pd.DataFrame, in_stock: pd.DataFrame, master: pd.DataFrame) -> SimulationResult:
        """Policy replay with as-of-date copies; full demand never enters its context.

        Newly observed sales are the dataset's simulation-input demand, matching
        official replay; they are not this policy's served sales.
        """
        self._validate_run(initial, demand)
        cutoff = pd.Timestamp(self.config.week_zero)
        if (pd.to_datetime(sales_history.columns) > cutoff).any():
            raise ValueError("Initial sales_history contains future observations")
        known = sales_history.copy()
        states, frames = [initial.copy()], []
        for week in range(1, self.config.horizon + 1):
            if self.config.decision_allowed(week):
                as_of = cutoff + pd.Timedelta(weeks=week - 1)
                known_flags = in_stock.loc[:, pd.to_datetime(in_stock.columns) <= as_of]
                known_flags = known_flags.loc[:, known.columns]
                context = PolicyContext(week, as_of, known.copy(), known_flags.copy(), master.copy(), states[-1].copy())
                order = policy(context)
            else:
                order = initial.zeros()
            state, frame = self.step(states[-1], demand[week], order)
            states.append(state)
            frames.append(frame.reset_index())
            known[(cutoff + pd.Timedelta(weeks=week)).strftime("%Y-%m-%d")] = demand[week]
        return SimulationResult(self.config, pd.concat(frames, ignore_index=True), states)
