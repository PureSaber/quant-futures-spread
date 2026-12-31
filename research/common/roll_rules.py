"""Close-to-close holding schedules for offline contract roll comparisons."""

from collections.abc import Sequence

import pandas as pd


def delivery_roll(
    sessions: pd.DatetimeIndex,
    contracts: Sequence[tuple[str, pd.Timestamp]],
    *,
    pause: bool = True,
) -> pd.Series:
    """Return the contract held after each close, with None representing cash.

    Supply exchange sessions starting on the first entry day and covering the
    final expiry. Each (symbol, expiry) uses the next session for a holiday.
    Exit one session before expiry. When pause is true, re-enter one session
    after expiry, otherwise switch at the exit close. End flat at the last exit.
    """
    days = pd.DatetimeIndex(sessions)
    if not days.is_unique or not days.is_monotonic_increasing or days.hasnans:
        raise ValueError("sessions must be unique and increasing")
    if not contracts:
        raise ValueError("at least one contract is required")
    path = pd.Series([None] * len(days), index=days, dtype=object)
    entry = 0
    for symbol, expiry in contracts:
        delivery = int(days.searchsorted(pd.Timestamp(expiry)))
        if delivery >= len(days):
            raise ValueError(f"calendar does not cover expiry of {symbol}")
        exit_at = delivery - 1
        if exit_at <= entry:
            raise ValueError(f"no holding interval before expiry of {symbol}")
        path.iloc[entry:exit_at] = symbol
        # Expiry and the prior close are flat only in the paused comparison.
        entry = delivery + 1 if pause else exit_at
    return path.iloc[:delivery]
