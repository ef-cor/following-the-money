"""The briefing's evidence for causes: dated policy-rate decisions of the Fed and the ECB.

Each change in an official policy-rate series is one event: on this day, this
central bank's rate went from x to y (decision 0043). The briefing may state a
cause only when one of these events supports it (decision 0041).

Retrieval is by date: between() picks the events in the period a briefing
covers. About a hundred events have happened since 2008, few enough to hand to
the LLM as a list, so no search index is needed.

The series are dated by the day a change takes effect, which can be a day or
more after the decision was announced. The ECB has two rates here: its deposit
rate, and its main refinancing rate, which FRED has only from 2008-10-15 (before
that the ECB set it by auction, a different series). The Bank of Japan's rate
decisions are not here: FRED has no series of them, only a monthly average of a
market rate.
"""

import dataclasses
import datetime as dt
import itertools
from dataclasses import dataclass

import pandas as pd

from following_money import sources

# The first day of the Fed's target range. Until the day before, the Fed set a
# single target rate (FRED series DFEDTAR); from this day, a range, whose upper
# limit (DFEDTARU) stands for it here.
FED_RANGE_FROM = pd.Timestamp("2008-12-16")

# A value older than this many days is not compared with the next one: the
# series has a gap (ECBMRRFR has none from 2000 to 2008-10-15), and a change
# across it would be dated wrongly.
MAX_GAP_DAYS = 31

# A change undone within this many days is marked, because the pair leaves the
# rate where it was and says little about the direction of policy (the ECB's
# deposit rate on 2008-10-08 and 2008-10-09, when it also changed the gap between
# its rates).
REVERSAL_DAYS = 7


@dataclass(frozen=True)
class PolicyEvent:
    """One change in a central bank's policy rate.

    - day: the day the new rate took effect;
    - bank: "Fed" or "ECB", the name the briefing cites it by;
    - rate: which rate, in words;
    - before, after: the rate in percent before and after the change;
    - series: the FRED series it was read from, so anyone can trace it;
    - note: anything the reader must know about this change, or "".
    """

    day: dt.date
    bank: str
    rate: str
    before: float
    after: float
    series: str
    note: str = ""

    def describe(self) -> str:
        """One line for the prompt, such as "2022-03-17 Fed raised its ... from 0.25% to 0.50%"."""
        verb = "raised" if self.after > self.before else "cut"
        note = f"; {self.note}" if self.note else ""
        return (
            f"{self.day} {self.bank} {verb} its {self.rate} from {self.before:.2f}% "
            f"to {self.after:.2f}% (FRED {self.series}{note})"
        )


def rate_changes(rates: "pd.Series[float]", bank: str, rate: str, series: str) -> list[PolicyEvent]:
    """One event for each day on which the rate differs from the last known value before it.

    Days without a value (weekends and holidays, in some series) are skipped,
    not read as changes. A last value more than MAX_GAP_DAYS old is not compared:
    the series had a gap, and the day of a change within it is unknown. Values
    are rounded to 4 decimals first, so that a difference in how a number was
    stored does not count as a decision.
    """
    known = rates.dropna().round(4)
    previous = known.shift(1)
    dates = pd.DatetimeIndex(known.index)
    gap = pd.Series(dates, index=known.index).diff().dt.days
    is_change = (known != previous) & previous.notna() & (gap <= MAX_GAP_DAYS)
    days = pd.DatetimeIndex(known.index)[is_change.to_numpy()]
    return [
        PolicyEvent(
            day=day.date(), bank=bank, rate=rate, before=float(old), after=float(new), series=series
        )
        for day, old, new in zip(days, previous[is_change], known[is_change], strict=True)
    ]


def fed_events(single: "pd.Series[float]", upper: "pd.Series[float]") -> list[PolicyEvent]:
    """The Fed's rate changes, from its single target (to 2008-12-15) and its range's upper limit.

    The two series are joined at FED_RANGE_FROM, so the move from a 1% target to
    a range of 0 to 0.25% on 2008-12-16 counts as a cut, which it was.
    """
    joined = pd.concat(
        [
            single[pd.DatetimeIndex(single.index) < FED_RANGE_FROM],
            upper[pd.DatetimeIndex(upper.index) >= FED_RANGE_FROM],
        ]
    )
    events = rate_changes(joined, "Fed", "federal funds target", "DFEDTAR")
    range_from = FED_RANGE_FROM.date()
    return [
        dataclasses.replace(e, rate="federal funds target range (upper limit)", series="DFEDTARU")
        if e.day >= range_from
        else e
        for e in events
    ]


def mark_reversals(events: list[PolicyEvent], days: int = REVERSAL_DAYS) -> list[PolicyEvent]:
    """The events, with a note on each change that the next change of the same rate undid within `days`.

    Both changes of such a pair get the note. `events` must be one rate's changes, oldest first.
    """
    reversed_at: set[int] = set()
    for i, (first, second) in enumerate(itertools.pairwise(events)):
        if (second.day - first.day).days <= days and second.after == first.before:
            reversed_at |= {i, i + 1}
    note = f"undone within {days} days"
    return [
        dataclasses.replace(e, note=note) if i in reversed_at else e for i, e in enumerate(events)
    ]


def policy_events(refresh: bool = False) -> list[PolicyEvent]:
    """Every rate change of the Fed and the ECB in the downloaded series, oldest first.

    Downloads the four series into data/raw/ the first time (sources.fred).
    """
    fed = fed_events(sources.fred("DFEDTAR", refresh), sources.fred("DFEDTARU", refresh))
    deposit = rate_changes(sources.fred("ECBDFR", refresh), "ECB", "deposit rate", "ECBDFR")
    main = rate_changes(
        sources.fred("ECBMRRFR", refresh), "ECB", "main refinancing rate", "ECBMRRFR"
    )
    ecb = mark_reversals(deposit) + mark_reversals(main)
    return sorted(fed + ecb, key=lambda e: (e.day, e.bank, e.series))


def between(events: list[PolicyEvent], first: dt.date, last: dt.date) -> list[PolicyEvent]:
    """The events from first to last, both days included: the retrieval step."""
    return [e for e in events if first <= e.day <= last]
