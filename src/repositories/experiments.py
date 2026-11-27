"""Traceable run/cost/forecast and template-ordered submission read queries."""
import sqlite3


class ExperimentRepository:
    """Read-only repository API; caller controls connection lifetime."""

    def __init__(self, connection: sqlite3.Connection) -> None:
        self.connection = connection

    def costs(self, source_run_id: str) -> list[sqlite3.Row]:
        """Official score window is taken from each run, never hardcoded in consumers."""
        return self.connection.execute('''SELECT s.* FROM RunCostSummary s
            JOIN SimulationRuns r USING(run_id) WHERE r.source_run_id=? ORDER BY s.run_id''',
            (source_run_id,)).fetchall()

    def forecasts(self, run_id: str, origin: str) -> list[sqlite3.Row]:
        """One experiment/origin, preserving H1–H3 and auxiliary quantiles."""
        return self.connection.execute('SELECT * FROM Forecasts WHERE run_id=? AND forecast_origin=? ORDER BY model_id,store_id,product_id,horizon,quantile',
                                       (run_id,origin)).fetchall()

    def orders(self, run_id: str, decision_week: str) -> list[sqlite3.Row]:
        """Order rows in original submission-template order, including zero quantities."""
        return self.connection.execute('''SELECT o.store_id,o.product_id,o.quantity FROM PurchaseOrders o
            JOIN StoreProducts s USING(store_id,product_id)
            WHERE o.run_id=? AND o.decision_week=? ORDER BY s.template_ordinal''',
            (run_id,decision_week)).fetchall()

    def inventory_position(self, run_id: str, week: str) -> list[sqlite3.Row]:
        """On-hand plus future pipeline, no backlog subtraction."""
        return self.connection.execute('SELECT * FROM InventoryPositions WHERE run_id=? AND as_of_week=? ORDER BY store_id,product_id',
                                       (run_id,week)).fetchall()
