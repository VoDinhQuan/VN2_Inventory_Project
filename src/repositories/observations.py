"""As-of observation access with an explicit evaluation-only test gate."""
from datetime import date
import sqlite3

from ..config import HISTORY_END


class ObservationRepository:
    """Parameter-bound queries; zero/False/NULL remain distinct."""

    def __init__(self, connection: sqlite3.Connection) -> None:
        self.connection = connection

    def history(self, as_of: str = HISTORY_END, *, include_official_test: bool = False,
                flags_available_through: str | None = None) -> list[sqlite3.Row]:
        """Return only completed business weeks; never auto-reveal future stock flags."""
        cutoff = date.fromisoformat(as_of).isoformat()
        if cutoff > HISTORY_END and not include_official_test:
            raise PermissionError('Official Test access requires explicit evaluation opt-in')
        flags_cutoff = date.fromisoformat(flags_available_through or cutoff).isoformat()
        if flags_cutoff > cutoff:
            raise ValueError('Stock-flag cutoff cannot exceed forecast origin')
        return self.connection.execute('''
            SELECT s.store_id,s.product_id,s.week_start,s.split,s.units,
                   CASE WHEN s.week_start<=? THEN a.in_stock ELSE NULL END AS in_stock
            FROM WeeklySales s LEFT JOIN StockAvailability a USING(store_id,product_id,week_start)
            WHERE s.week_start<=? AND (s.split='historical' OR ?=1)
            ORDER BY s.store_id,s.product_id,s.week_start
        ''',(flags_cutoff,cutoff,int(include_official_test))).fetchall()

    def initial_state(self, as_of: str) -> list[sqlite3.Row]:
        """Week0 snapshot cannot appear at an earlier historical origin."""
        cutoff = date.fromisoformat(as_of).isoformat()
        return self.connection.execute('SELECT * FROM RawInitialStates WHERE as_of_week<=? ORDER BY store_id,product_id',
                                       (cutoff,)).fetchall()
