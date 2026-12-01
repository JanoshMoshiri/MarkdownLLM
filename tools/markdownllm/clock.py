"""The floor's one source of "today" for its age rules.

Every rule that ages a thing — the reckoning's intervals, the cue window, the
commit gate's close — asks this module what day it is, never the system
clock directly. Unset, ``today()`` is ``date.today()`` and nothing changes.
Set, ``MDLLM_TODAY=YYYY-MM-DD`` fixes the day, so a test can date its fixtures
and its "today" together and stay green whatever the calendar says.

Why it exists: a fixture dated ``created: 2026-08-01`` was green for 119 days
and red on the 120th, when the reckoning's promotion rule (2 x the insight
interval) reached it — with no change to code (floor-tests-are-calendar-proof).
A fixed today on the path the tests drive closes that class.

The seam is for tests. A malformed value is refused loudly rather than
ignored: a silently real clock is exactly the defect this module removes.
"""

from __future__ import annotations

import datetime as dt
import os

TODAY_ENV = "MDLLM_TODAY"


def today() -> dt.date:
    """``MDLLM_TODAY`` when set, else the system date."""
    pinned = os.environ.get(TODAY_ENV, "").strip()
    if not pinned:
        return dt.date.today()
    try:
        return dt.date.fromisoformat(pinned)
    except ValueError:
        raise ValueError(f"{TODAY_ENV}={pinned!r} is not a YYYY-MM-DD date") from None
