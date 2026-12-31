import pandas as pd
import pytest

from research.common.roll_rules import delivery_roll


def test_pause_is_counted_in_exchange_sessions():
    days = pd.bdate_range("2025-01-02", periods=8)
    # Saturday expiry advances to Monday. Friday and Monday close in cash.
    contracts = [("A", pd.Timestamp("2025-01-04")), ("B", days[6])]
    held = delivery_roll(days, contracts)
    assert held.index.equals(days[:6])
    assert held.tolist() == ["A", None, None, "B", "B", None]
    assert delivery_roll(days, contracts, pause=False).tolist() == ["A", "B", "B", "B", "B", None]


def test_reject_incomplete_or_reversed_calendar():
    days = pd.bdate_range("2025-01-02", periods=8)
    with pytest.raises(ValueError, match="cover"):
        delivery_roll(days[:-1], [("A", days[-1])])
    with pytest.raises(ValueError, match="increasing"):
        delivery_roll(days[::-1], [("A", days[-1])])
    with pytest.raises(ValueError, match="interval"):
        delivery_roll(days, [("A", days[4]), ("B", days[3])])
    with pytest.raises(ValueError, match="contract"):
        delivery_roll(days, [])
