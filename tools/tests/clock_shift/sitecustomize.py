"""Process-wide clock shift: the floor suite's calendar-independence check.

Not a test module and never imported by the suite. Put this directory on
PYTHONPATH and set CLOCK_SHIFT_DAYS, and every Python process the run starts
(pytest, its xdist workers, and any `mdllm` child) sees the calendar moved
forward by that many days:

    PYTHONPATH=tools/tests/clock_shift CLOCK_SHIFT_DAYS=365 \\
        python -m pytest tools/tests -q -n auto

What moves, so the shifted world is the one a future run would really see:
- `date.today()`, `datetime.now()/today()/utcnow()`;
- `date.fromtimestamp()` — a file mtime this run writes is "now" in that world;
- git: every subprocess gets GIT_AUTHOR_DATE/GIT_COMMITTER_DATE set to the
  shifted now, unless the caller set them, so commits a test makes are dated
  in the same world and git-derived ages stay what they would be.

`datetime.fromtimestamp()` is left alone: the floor uses it on git epochs,
which are already shifted. `time.time()` is left alone. A pinned
`MDLLM_TODAY` (markdownllm/clock.py) is not moved — that is the point of it.

Stands in for moving the system clock (floor-tests-are-calendar-proof): a
fixture dated literally against a real-clock age rule fails here before it
fails in CI.
"""
import datetime as _real_dt
import os
import subprocess

_days = int(os.environ.get("CLOCK_SHIFT_DAYS", "0") or 0)

if _days:
    _D = _real_dt.date
    _DT = _real_dt.datetime
    _SHIFT = _real_dt.timedelta(days=_days)

    # isinstance/issubclass must still accept the real classes: YAML, date
    # arithmetic and C code hand back real `date`/`datetime` objects.
    class _DateMeta(type):
        def __instancecheck__(cls, obj):
            return isinstance(obj, _D)

        def __subclasscheck__(cls, sub):
            return issubclass(sub, _D)

    class _DatetimeMeta(type):
        def __instancecheck__(cls, obj):
            return isinstance(obj, _DT)

        def __subclasscheck__(cls, sub):
            return issubclass(sub, _DT)

    class ShiftedDate(_D, metaclass=_DateMeta):
        @classmethod
        def today(cls):
            return _D.today() + _SHIFT

        @classmethod
        def fromtimestamp(cls, ts):
            return _D.fromtimestamp(ts) + _SHIFT

    class ShiftedDatetime(_DT, metaclass=_DatetimeMeta):
        @classmethod
        def now(cls, tz=None):
            return _DT.now(tz) + _SHIFT

        @classmethod
        def utcnow(cls):
            return _DT.utcnow() + _SHIFT

        @classmethod
        def today(cls):
            return _DT.today() + _SHIFT

    _real_dt.date = ShiftedDate
    _real_dt.datetime = ShiftedDatetime

    _orig_init = subprocess.Popen.__init__

    def _init(self, *args, **kwargs):
        env = dict(os.environ if kwargs.get("env") is None else kwargs["env"])
        stamp = f"{int((_DT.now(_real_dt.timezone.utc) + _SHIFT).timestamp())} +0000"
        env.setdefault("GIT_AUTHOR_DATE", stamp)
        env.setdefault("GIT_COMMITTER_DATE", stamp)
        kwargs["env"] = env
        return _orig_init(self, *args, **kwargs)

    subprocess.Popen.__init__ = _init
