"""The floor's one source of "today" for its age rules.

Every rule that ages a thing — the reckoning's intervals, the cue window, the
commit gate's close — asks this module what day it is, never the system
clock directly. Unset, ``today()`` is ``date.today()`` and nothing changes.
Set inside a test run, ``MDLLM_TODAY=YYYY-MM-DD`` fixes the day, so a test can
date its fixtures and its "today" together and stay green whatever the
calendar says.

Why it exists: a fixture dated ``created: 2026-08-01`` was green for 119 days
and red on the 120th, when the reckoning's promotion rule (2 x the insight
interval) reached it — with no change to code (floor-tests-are-calendar-proof).
A fixed today on the path the tests drive closes that class.

The seam is for tests, and since 2026-12-20 the module holds it there: the
pin is honoured only while pytest is running a test (pytest exports
``PYTEST_CURRENT_TEST`` for each one, and every process a test starts
inherits it). Anywhere else a set ``MDLLM_TODAY`` is refused, loudly. Git
hooks inherit the environment of ``git commit``, so until then an exported
value moved the day the real commit gate, the cue window and the reckoning
saw, and nothing said so. A malformed value is refused the same way rather
than ignored: a silently real clock, like a silently moved one, is exactly
the defect this module removes.
"""

from __future__ import annotations

import datetime as dt
import os

TODAY_ENV = "MDLLM_TODAY"
TEST_RUN_ENV = "PYTEST_CURRENT_TEST"   # set by pytest for the test in hand


class PinRefused(ValueError):
    """The clock refused ``MDLLM_TODAY``: set outside a test run, or not a
    date. A ValueError, so existing callers that expect one still see one;
    its own class so an advisory caller that catches broadly (session start's
    sections) can name the cause instead of reporting an unrelated failure —
    a refusal that reads as "could not read the dispatch directory
    (ValueError)" sends the operator to look in the wrong place."""


def refused_section(label: str, exc: PinRefused) -> str:
    """One digest line saying a section was not computed, and why."""
    return f"- **{label}:** not computed — {exc}"


def today() -> dt.date:
    """``MDLLM_TODAY`` when set inside a test run, else the system date.
    Set outside one, or malformed, it raises PinRefused: the day never moves
    silently."""
    pinned = os.environ.get(TODAY_ENV, "").strip()
    if not pinned:
        return dt.date.today()
    if not os.environ.get(TEST_RUN_ENV):
        raise PinRefused(
            f"{TODAY_ENV}={pinned!r} is set, but this is not a test run "
            f"({TEST_RUN_ENV} is unset). {TODAY_ENV} is a test seam: it never "
            f"moves the day a real gate sees. Unset it and run again.")
    try:
        return dt.date.fromisoformat(pinned)
    except ValueError:
        raise PinRefused(f"{TODAY_ENV}={pinned!r} is not a YYYY-MM-DD date") from None
