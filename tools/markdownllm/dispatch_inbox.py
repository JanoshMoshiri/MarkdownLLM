"""The one reader of a clone's local dispatch directory (`mdllm dispatch-inbox`).

The unattended run (the dispatcher tick, `tools/dispatch/tick.ps1`, and any
background job after it) writes into `<common git dir>/mdllm-dispatch/` —
per clone, never committed, never pushed. Until 2026-12-20 nothing read that
directory back to the operator: session start saw only committed digests,
and only for the silence line. Session start is the one moment that fires
every time, so it is where a background run's output is delivered
(closed-loop-operating-state → "Next build"). This module is that reader,
and the only one: session start, the silence line in `estate-sync` and the
`dispatch-inbox` command all call it.

What it reads, for one clone:

(a) the newest ``check-*.json`` (by modification time) — the mechanical
    scheduled check, `mdllm triggers --json` (schema ``mdllm-triggers/1``) —
    and its fired lines;
(b) the newest launch log ``YYYY-MM-DDTHH-MM-SS.log`` — the tick's own log —
    and its outcome: returned, failed sign-in, returned an error, refused
    (another tick held the lock), never closed (launched and wrote nothing),
    or died before its closing ``tick ended:`` line. This is the silence
    line's second source: a dead tick and a tick failing at launch no longer
    look alike. And when a clone that launches on a schedule has written no
    launch log today or yesterday, a line says so: a task that never started
    leaves nothing else behind;
(c) RESULT files addressed to the operator (the contract below);
(d) the items the newest dispatch digest leaves the operator
    (templates/prompts/dispatch-loop.md, step 10): its ``## Seat items``
    section, and any section whose heading starts ``Overdue``. Read for the
    repository itself and, at the clone that holds the directory, for every
    repository the last scheduled run covered (the ``scope=`` its launch log
    names). Until 2026-12-24 only the first was read, so the framework root
    said nothing was waiting while a workspace's digest named items past
    their date.

THE RESULT FILE — the stable contract for every background job
--------------------------------------------------------------
A result is a markdown file under ``mdllm-dispatch/results/`` named
``<job>-<UTC stamp>.md`` (job: lower-case letters, digits and hyphens;
stamp: ``YYYYMMDDTHHMMSSZ``). It opens with a tiny YAML header:

    ---
    job: retrospective-14d          # which background job wrote it
    ran_at: 2026-12-20T07:42:00Z    # when it ran, UTC, ISO 8601
    status: ok                      # ok | partial | failed
    summary:                        # at most 5 short lines, what the operator reads
      - Drafted the fortnightly look-back; 3 items want a ruling.
    draft: things/retrospectives/retro-2026-12-20.md   # optional, estate-relative
    repo: domain/<name>             # optional: the repository the result is about,
                                    # relative to the clone that holds this directory
    ---
    Free body: anything the job wants kept beside it.

`write_result()` is the one writer; launchers call it rather than hand-roll
the format. A result is re-listed at every session start until it is
acknowledged (`mdllm dispatch-inbox . --ack <name>` moves it to
``results/seen/``) or is older than 30 days. Nothing here deletes anything.

A result that names a `repo` is shown at that repository's session start and
at the session start of the clone that holds the directory (the framework
root, where the tick runs: its operator sees the whole estate); a workspace
reading its framework root's directory does not see another workspace's.
A result with no `repo` is shown everywhere the directory is read.

One subfolder has a reader of its own: ``proposals/``, the questions the
operator is asked at session start (proposals.py), found through this module.

Session start never fails on this directory: an unreadable check, a
malformed header or a missing directory produces one plain line saying what
could not be read — never silence, never an exception. Nothing to say means
no line at all (a line that is always there is a line the operator learns
to skip).

Which directory: the session clone's own; when it holds none and its
AGENTS.md names a `framework_root`, that root's clone's — the tick runs from
the framework root, so a workspace session still receives what it filed.
The git directory is found on the filesystem (`.git`, or a worktree's
`gitdir:` file and its `commondir`), never by spawning git: session start's
git-spawn budget is test-pinned.
"""

from __future__ import annotations

import datetime as dt
import json
import re
import time
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from . import clock

# How a committed dispatch digest is recognised: a file whose NAME says
# digest, whose frontmatter says `type: dispatch-digest`. Owned here, where
# the dispatch record is read; `sync.py` imports them for the silence line.
DIGEST_GLOB = "things/**/*digest*.md"
DIGEST_DATE_RE = re.compile(r"^\s*created:\s*['\"]?(\d{4}-\d{2}-\d{2})")
DIGEST_TYPE_RE = re.compile(r"^\s*type:\s*['\"]?dispatch-digest\b")

DISPATCH_DIR = "mdllm-dispatch"
RESULTS_DIR = "results"
SEEN_DIR = "seen"
STATUSES = ("ok", "partial", "failed")
MAX_AGE_DAYS = 30
MAX_SUMMARY_LINES = 5
CHECK_SCHEMA = "mdllm-triggers/1"

# The session-start section's hard bounds. The hook channel carries about
# 9,800 characters for estate-sync and the digest together, and the root's
# digest alone measured ~5,600 on 2026-12-20; this section may take at most
# SECTION_CAP_CHARS of what is left, and the runner cuts the digest's tail on
# whole lines, so a section that cannot grow cannot push the triggers out.
SECTION_CAP_CHARS = 1_500
MAX_RESULTS_SHOWN = 3
MAX_FIRED_SHOWN = 5
MAX_ITEMS_SHOWN = 3             # per repository
MAX_ITEM_LINE = 110
DIGEST_STALE_DAYS = 3           # behind the last run by more than this: not news
NEWEST_READ = 5                 # digests or launch logs opened to find one that counts
MAX_LINE = 160
MAX_TALLY = 600                 # the workspaces with items not shown, by name
RUNNING_GRACE_SECONDS = 3_600   # a launch log younger than this may still be running

_JOB_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
_RESULT_NAME_RE = re.compile(r"^([a-z0-9][a-z0-9-]*)-(\d{8}T\d{6}Z)(?:-\d+)?\.md$")
_LOG_NAME_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})T(\d{2})-(\d{2})-(\d{2})\.log$")
_TICK_ENDED_RE = re.compile(r"^tick ended: (\S+) exited (-?\d+)", re.MULTILINE)
_AUTH_MARKERS = ("failed to authenticate", "oauth", "not logged in",
                 "please run /login", "invalid api key", "authentication_error")
_ITEM_RE = re.compile(r"^(?:[-*+]|\d+[.)])\s+(.*)")


# --- where -----------------------------------------------------------------

def common_git_dir(root: Path) -> Path | None:
    """The clone's common git directory, read from the filesystem."""
    p = Path(root).resolve()
    for cand in (p, *p.parents):
        g = cand / ".git"
        if g.is_dir():
            return g
        if g.is_file():
            try:
                text = g.read_text(encoding="utf-8", errors="replace").strip()
            except OSError:
                return None
            if not text.startswith("gitdir:"):
                return None
            gd = Path(text[len("gitdir:"):].strip())
            if not gd.is_absolute():
                gd = (cand / gd).resolve()
            cd = gd / "commondir"
            if cd.is_file():
                try:
                    c = Path(cd.read_text(encoding="utf-8").strip())
                except OSError:
                    return gd
                return c if c.is_absolute() else (gd / c).resolve()
            return gd
    return None


def dispatch_dir(root: Path) -> Path | None:
    """`<common git dir>/mdllm-dispatch` of this clone (it may not exist)."""
    g = common_git_dir(root)
    return g / DISPATCH_DIR if g is not None else None


def _framework_root(root: Path) -> Path | None:
    agents = Path(root) / "AGENTS.md"
    try:
        text = agents.read_text(encoding="utf-8", errors="replace")[:4000]
    except OSError:
        return None
    m = re.search(r"(?m)^framework_root:\s*['\"]?([^'\"\n#]+)", text)
    if not m:
        return None
    fw = (Path(root) / m.group(1).strip()).resolve()
    return fw if (fw / ".markdownllm").is_file() else None


def inbox_dir(root: Path) -> Path | None:
    """The dispatch directory this clone's session start reads: its own, or,
    when it holds none, its framework root's clone's. None when neither
    exists — nothing to say."""
    own = dispatch_dir(root)
    if own is not None and own.is_dir():
        return own
    fw = _framework_root(root)
    if fw is not None:
        theirs = dispatch_dir(fw)
        if theirs is not None and theirs.is_dir():
            return theirs
    return None


# --- the result contract ---------------------------------------------------

@dataclass
class Result:
    name: str
    path: Path
    job: str
    ran_at: dt.datetime
    status: str
    summary: list[str]
    draft: str | None = None
    body: str = ""
    repo: str | None = None


def _utc(value) -> dt.datetime | None:
    if isinstance(value, dt.datetime):
        return value if value.tzinfo else value.replace(tzinfo=dt.timezone.utc)
    if isinstance(value, dt.date):
        return dt.datetime(value.year, value.month, value.day, tzinfo=dt.timezone.utc)
    if isinstance(value, str):
        s = value.strip()
        if s.endswith("Z"):
            s = s[:-1] + "+00:00"
        try:
            parsed = dt.datetime.fromisoformat(s)
        except ValueError:
            return None
        return parsed if parsed.tzinfo else parsed.replace(tzinfo=dt.timezone.utc)
    return None


def write_result(root: Path, job: str, status: str, summary, draft: str | None = None,
                 body: str = "", *, now: dt.datetime | None = None,
                 repo: str | None = None) -> Path:
    """Write one result file in the contract's format and return its path.

    The format's one owner: the tick and every future launcher call this
    rather than writing the header themselves. Refuses (ValueError) a job
    name outside ``[a-z0-9-]``, a status outside ok|partial|failed, or more
    than five summary lines — a summary the operator cannot read at a glance
    is a body.
    """
    if not isinstance(job, str) or not _JOB_RE.match(job):
        raise ValueError(f"job must be lower-case letters, digits and hyphens: {job!r}")
    if status not in STATUSES:
        raise ValueError(f"status must be one of {', '.join(STATUSES)}: {status!r}")
    if isinstance(summary, str):
        summary = [summary]
    summary = [str(s).strip() for s in (summary or []) if str(s).strip()]
    if len(summary) > MAX_SUMMARY_LINES:
        raise ValueError(f"summary holds at most {MAX_SUMMARY_LINES} lines "
                         f"(got {len(summary)}); put the rest in the body")
    d = dispatch_dir(root)
    if d is None:
        raise ValueError(f"{root} is not inside a git clone")
    when = (now or dt.datetime.now(dt.timezone.utc)).astimezone(dt.timezone.utc)
    stamp = when.strftime("%Y%m%dT%H%M%SZ")
    out = d / RESULTS_DIR
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"{job}-{stamp}.md"
    n = 2
    while path.exists():
        path = out / f"{job}-{stamp}-{n}.md"
        n += 1
    header = {"job": job, "ran_at": when.strftime("%Y-%m-%dT%H:%M:%SZ"),
              "status": status, "summary": summary}
    if draft:
        header["draft"] = str(draft).replace("\\", "/")
    if repo:
        header["repo"] = str(repo).replace("\\", "/")
    text = ("---\n" + yaml.safe_dump(header, sort_keys=False, allow_unicode=True)
            + "---\n" + (body.rstrip() + "\n" if body else ""))
    path.write_text(text, encoding="utf-8")
    return path


def parse_result(path: Path) -> Result:
    """One result file, or ValueError saying plainly what is wrong with it."""
    try:
        text = path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as exc:
        raise ValueError(f"unreadable ({exc.__class__.__name__})") from None
    if not text.startswith("---"):
        raise ValueError("no YAML header")
    parts = text.split("\n---", 1)
    if len(parts) != 2:
        raise ValueError("YAML header is not closed")
    try:
        meta = yaml.safe_load(parts[0][3:])
    except yaml.YAMLError:
        raise ValueError("header is not valid YAML") from None
    if not isinstance(meta, dict):
        raise ValueError("header is not a mapping")
    job = meta.get("job")
    if not isinstance(job, str) or not job.strip():
        raise ValueError("header has no `job`")
    ran_at = _utc(meta.get("ran_at"))
    if ran_at is None:
        raise ValueError("header has no readable `ran_at`")
    status = meta.get("status")
    if status not in STATUSES:
        raise ValueError(f"`status` is not one of {'|'.join(STATUSES)}")
    summary = meta.get("summary") or []
    if isinstance(summary, str):
        summary = [summary]
    if not isinstance(summary, list):
        raise ValueError("`summary` is not a list")
    draft = meta.get("draft")
    repo = meta.get("repo")
    body = parts[1].split("\n", 1)[1] if "\n" in parts[1] else ""
    return Result(name=path.name, path=path, job=job.strip(), ran_at=ran_at,
                  status=status,
                  summary=[str(s).strip() for s in summary if str(s).strip()][:MAX_SUMMARY_LINES],
                  draft=str(draft) if draft else None, body=body,
                  repo=str(repo).strip() if repo else None)


def read_results(d: Path | None, today: dt.date | None = None):
    """(waiting, expired_count, problems) — waiting newest first, each
    problem one plain string naming the file."""
    today = today or clock.today()
    waiting: list[Result] = []
    expired = 0
    problems: list[str] = []
    if d is None:
        return waiting, expired, problems
    rd = d / RESULTS_DIR
    if not rd.is_dir():
        return waiting, expired, problems
    for path in sorted(rd.glob("*.md")):
        try:
            r = parse_result(path)
        except ValueError as exc:
            problems.append(f"result `{path.name}` — {exc}")
            continue
        if (today - r.ran_at.date()).days > MAX_AGE_DAYS:
            expired += 1
            continue
        waiting.append(r)
    waiting.sort(key=lambda r: (r.ran_at, r.name), reverse=True)
    return waiting, expired, problems


def ack(root: Path, name: str) -> tuple[bool, str]:
    """Move one result to `results/seen/`. (done, message)."""
    d = inbox_dir(root) or dispatch_dir(root)
    if d is None:
        return False, f"{root} is not inside a git clone"
    rd = d / RESULTS_DIR
    fname = name if name.endswith(".md") else name + ".md"
    if "/" in fname or "\\" in fname:
        return False, f"a result name, not a path: {name!r}"
    src = rd / fname
    if not src.is_file():
        return False, f"no waiting result named `{fname}` in {rd}"
    seen = rd / SEEN_DIR
    seen.mkdir(parents=True, exist_ok=True)
    dest = seen / fname
    n = 2
    while dest.exists():
        dest = seen / f"{fname[:-3]}-{n}.md"
        n += 1
    src.replace(dest)
    return True, f"acknowledged `{fname}` — moved to {RESULTS_DIR}/{SEEN_DIR}/"


# --- (a) the scheduled check -------------------------------------------------

def _read_text_any(path: Path) -> str:
    b = path.read_bytes()
    if b[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return b.decode("utf-16")
    return b.decode("utf-8-sig", errors="replace")


def newest_check(d: Path | None, today: dt.date | None = None):
    """(record, problem): the newest check-*.json parsed, or a plain
    problem. (None, None) when there is none, or it is older than the
    window — a stale check is not news."""
    today = today or clock.today()
    if d is None or not d.is_dir():
        return None, None
    checks = [p for p in d.glob("check-*.json") if p.is_file()]
    if not checks:
        return None, None
    path = max(checks, key=lambda p: (p.stat().st_mtime, p.name))
    try:
        data = json.loads(_read_text_any(path) or "null")
    except (OSError, UnicodeError, ValueError):
        return None, f"check `{path.name}` — not readable JSON"
    if not isinstance(data, dict) or data.get("schema") != CHECK_SCHEMA:
        return None, f"check `{path.name}` — not a `{CHECK_SCHEMA}` record"
    try:
        when = dt.date.fromisoformat(str(data.get("date")))
    except ValueError:
        when = dt.date.fromtimestamp(path.stat().st_mtime)
    if (today - when).days > MAX_AGE_DAYS:
        return None, None
    fired = []
    for repo in data.get("repos") or []:
        if not isinstance(repo, dict):
            continue
        for line in repo.get("fired") or []:
            fired.append((str(repo.get("name") or "?"), str(repo.get("path") or ""),
                          str(line)))
    return {"name": path.name, "date": when.isoformat(), "fired": fired}, None


# --- (b) the last launch -------------------------------------------------------

def launch_outcome(d: Path | None, today: dt.date | None = None,
                   now: float | None = None) -> dict | None:
    """The newest tick launch log's outcome: a dict with `stamp`, `state`
    (returned | sign-in | error | refused | never-closed | died | running)
    and `text` (a short plain clause), or None when there is no log, it is
    older than the window, or it is unreadable (then `state` is
    `unreadable`)."""
    today = today or clock.today()
    if d is None or not d.is_dir():
        return None
    logs = sorted(p for p in d.glob("*.log") if _LOG_NAME_RE.match(p.name))
    if not logs:
        return None
    path = logs[-1]
    m = _LOG_NAME_RE.match(path.name)
    day = dt.date.fromisoformat(m.group(1))
    if (today - day).days > MAX_AGE_DAYS:
        return None
    stamp = f"{m.group(1)} {m.group(2)}:{m.group(3)}"
    try:
        text = _read_text_any(path).replace("\x00", "")
    except (OSError, UnicodeError):
        return {"stamp": stamp, "state": "unreadable", "name": path.name,
                "text": f"launch log `{path.name}` — not readable"}
    lines = [ln for ln in text.splitlines() if ln.strip()]
    low = text.lower()
    ended = _TICK_ENDED_RE.findall(text)
    auth = any(k in low for k in _AUTH_MARKERS)
    if "another tick is running" in low:
        state, clause = "refused", "refused — another tick held the lock"
    elif ended:
        code = int(ended[-1][1])
        if code == 0:
            state, clause = "returned", "ran and returned (exit 0)"
        elif auth:
            state, clause = "sign-in", (f"failed sign-in — the harness could not "
                                        f"authenticate under the scheduler's user (exit {code})")
        else:
            state, clause = "error", f"ran and returned an error (exit {code})"
    else:
        age = (now if now is not None else time.time()) - path.stat().st_mtime
        if age < RUNNING_GRACE_SECONDS:
            state, clause = "running", "may still be running"
        elif auth:
            state, clause = "sign-in", "failed sign-in, and never wrote its closing line"
        elif len(lines) <= 2:
            state, clause = "never-closed", ("never closed — launched and wrote nothing "
                                             "after its launch line (hung or killed)")
        else:
            state, clause = "died", ("died before its closing line — output stopped "
                                     "without `tick ended:`, so its exit was not recorded")
    return {"stamp": stamp, "state": state, "name": path.name, "text": clause}


def launch_gap(d: Path | None, today: dt.date | None = None) -> str | None:
    """A plain clause when a clone that launches on a schedule has stopped:
    three or more launches in the window, and none today or yesterday. A
    scheduled task that does not start (the machine off or asleep at its
    time) writes no log at all, so without this a missed day says nothing."""
    today = today or clock.today()
    if d is None or not d.is_dir():
        return None
    days = sorted({dt.date.fromisoformat(m.group(1)) for p in d.glob("*.log")
                   if (m := _LOG_NAME_RE.match(p.name))})
    recent = [x for x in days if (today - x).days <= MAX_AGE_DAYS]
    if len(recent) < 3 or (today - recent[-1]).days < 2:
        return None
    return (f"no launch since {recent[-1].isoformat()} — the scheduled task did not "
            f"start (was the machine off or asleep at its time?)")


# --- (d) the newest digests' items for the operator ---------------------------

DECLARED_OVERDUE, OVERDUE, DATED, UNDATED = range(4)   # most urgent first

_MONTHS = {m: i for i, m in enumerate(
    "jan feb mar apr may jun jul aug sep oct nov dec".split(), 1)}
_DATE_RE = re.compile(
    r"\b(?:(?P<iso>\d{4}-\d{2}-\d{2})"
    r"|(?P<d>\d{1,2})/(?P<m>\d{2})(?:/(?P<y>\d{4}))?"
    r"|(?P<d2>\d{1,2}) (?P<mon>jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*"
    r"(?: (?P<y2>\d{4}))?)\b", re.IGNORECASE)
_OVERDUE_RE = re.compile(
    r"\boverdue\b|\bpast due\b|\b(?:days?|weeks?|months?) (?:past|over|late)\b"
    r"|\bpast (?:its|their|the) (?:[\w-]+ ){0,3}(?:date|deadline)\b"
    r"|\b(?:date|deadline)\b[^.;]{0,30}\bhas passed\b", re.IGNORECASE)
_NOT_OVERDUE_RE = re.compile(r"\b(?:no|not|none|nothing)\b[^.;]{0,20}\boverdue\b",
                             re.IGNORECASE)
_DUE_BEFORE_RE = re.compile(r"\b(?:due|deadline)\b[^.;]{0,20}$"
                            r"|\b(?:by|before) (?:the |end of |close of |noon (?:on )?|"
                            r"(?:mon|tues|wednes|thurs|fri|satur|sun)day,? )*$", re.IGNORECASE)
_HELD_BEFORE_RE = re.compile(r"\bheld (?:to|until)\s*$", re.IGNORECASE)
_NOTHING_RE = re.compile(r"^(?:none|nothing)(?: in this (?:repo|repository|workspace))?\.?$",
                         re.IGNORECASE)
_SEAT_LABEL_RE = re.compile(r"^([^:]{1,40}?)\s*\(seat \d+\):?\s*"
                            r"|^(options|ambiguity|irreversibles|breakage):\s*",
                            re.IGNORECASE)
_NAME_DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")


@dataclass
class Item:
    text: str
    rank: int
    due: dt.date | None = None


@dataclass
class Digest:
    """What one repository's newest dispatch digest leaves the operator."""
    did: str = ""
    created: dt.date | None = None
    items: list[Item] = field(default_factory=list)
    problem: str = ""          # why there are no items to show, in plain words
    unread: list[str] = field(default_factory=list)   # sections whose text gave no item


def _dates_in(text: str, near: dt.date):
    """(position, date) for each date written in `text`; a date with no year
    takes the one nearest `near`."""
    for m in _DATE_RE.finditer(text):
        try:
            if m.group("iso"):
                yield m.start(), dt.date.fromisoformat(m.group("iso"))
                continue
            day = int(m.group("d") or m.group("d2"))
            month = int(m.group("m") or _MONTHS[m.group("mon")[:3].lower()])
            year = m.group("y") or m.group("y2")
            if year:
                yield m.start(), dt.date(int(year), month, day)
            else:
                yield m.start(), min((dt.date(near.year + n, month, day) for n in (-1, 0, 1)),
                                     key=lambda x: abs((x - near).days))
        except ValueError:     # 31/02, or 29 Feb in a neighbouring year
            continue


def _urgency(text: str, created: dt.date, today: dt.date) -> tuple[int, dt.date | None]:
    """(rank, date) read from the item's own words. Ids in backticks often
    carry a date that is a name, not a deadline, so they are not read."""
    plain = " ".join(re.sub(r"`[^`]*`", " _ ", text).split())
    dates = list(_dates_in(plain, created))
    missed = [d for at, d in dates if d < today and _DUE_BEFORE_RE.search(plain[:at])]
    if missed or (_OVERDUE_RE.search(plain) and not _NOT_OVERDUE_RE.search(plain)):
        return OVERDUE, min(missed, default=None)
    coming = [d for at, d in dates if d >= today and not _HELD_BEFORE_RE.search(plain[:at])]
    return (DATED, min(coming)) if coming else (UNDATED, None)


def _nothing(text: str) -> bool:
    return bool(_NOTHING_RE.match(text))


def _entries(lines: list[str]) -> tuple[list[str], list[str], bool]:
    """(table rows, list items, unread) of one section. Wrapped lines are
    joined, and a list under an item joins it, unless the item is only a
    seat's label (``- **Options (seat 1):**``): then that list is the items.
    ``none`` is not an item. `unread`: there is text here and no item."""
    rows: list[str] = []
    out: list[list[str]] = []  # each: the item's own text, then its nested items
    prose: list[str] = []
    head: list[str] | None = None        # of the table being read
    top, depth, gap, in_prose = 0, None, True, False
    for ln in lines:
        body = ln.strip().replace("**", "")
        indent = len(ln) - len(ln.lstrip())
        m = _ITEM_RE.match(body)
        if body.startswith("|"):
            cells = [c.strip() for c in body.strip("|").split("|")]
            if head is None:
                head = cells
                prose.append(body)       # unread, unless a row follows
            elif any(c.strip(":-") for c in cells):
                rows.append("; ".join(f"{h} {c}".strip()
                                      for h, c in zip([""] + head[1:], cells)
                                      if c.strip("-–—")))
            gap = True
            continue
        head = None
        if not body:
            gap = True
            continue
        in_prose = in_prose and not gap and not m      # a paragraph still running
        if m and (not out or indent <= top):
            out.append([m.group(1).strip()])
            top, depth = indent, None
        elif m:
            depth = indent if depth is None else depth
            if indent <= depth:
                out[-1].append(m.group(1).strip())
            else:
                out[-1][-1] += f"; {m.group(1).strip()}"
        elif in_prose:
            prose[-1] += f" {body}"
        elif out and not body.startswith("#") and (indent > top or not gap):
            out[-1][-1] += f" {body}"
        else:
            prose.append(body)
            in_prose = True
        gap = body.startswith("#")
    said_none = any(map(_nothing, prose))
    items: list[str] = []
    for lead, *nested in out:
        m = _SEAT_LABEL_RE.match(lead)
        label = (m.group(1) or m.group(2)) + ": " if m else ""
        rest = lead[m.end():] if m else lead
        said_none |= _nothing(rest) or any(map(_nothing, nested))
        nested = [n for n in nested if not _nothing(n)]
        if m and not rest:
            items += nested
        elif nested:
            items.append(f"{label}{rest.rstrip(' .:')}: {'; '.join(nested)}")
        elif not _nothing(rest):
            items.append(label + rest)
    said_none |= any(map(_nothing, rows))
    rows = [r for r in rows if not _nothing(r)]
    # The digest's closing line on exposure falls under its last heading.
    left = [p for p in prose if re.search(r"\w", p) and not _nothing(p)
            and not p.startswith("Exposure:")
            and not (said_none and p.startswith(("#", "|")))]
    return rows, items, bool(left) and not rows and not items


def _items_of(text: str, created: dt.date, today: dt.date
              ) -> tuple[list[Item], list[str]] | None:
    """(every item a digest leaves the operator, the sections whose text gave
    none), or None when it has no section for them."""
    sections: dict[str, list[str]] = {}
    current = None
    for ln in text.splitlines():
        if ln.startswith("## "):
            title = ln[3:].strip().lower()
            current = next((k for k in ("Overdue", "Seat items")
                            if title.startswith(k.lower())), None)
            if current:
                sections.setdefault(current, [])
        elif current:
            sections[current].append(ln)
    if not sections:
        return None
    items, unread = [], []
    for name, lines in sections.items():
        rows, listed, lost = _entries(lines)
        # Under `Overdue` the table is what is overdue, and a list beside it
        # may be remarks on it; with no table the list is.
        late = [] if name != "Overdue" else rows or listed
        for it in rows + listed:
            rank, due = _urgency(it, created, today)
            items.append(Item(it, DECLARED_OVERDUE if it in late else rank, due))
        if lost:
            unread.append(name)
    return items, unread


def _repo_digests(repo: Path) -> list[tuple[dt.date | None, str, str, bool]]:
    """(created, id, text, still open) for the newest dispatch digests in the
    tree, newest first. Names are sorted by the date they carry and only the
    newest few are opened; earlier ones are archived into git and not sought."""
    def by_name(p: Path):
        m = _NAME_DATE_RE.search(p.name)
        return (m.group(0) if m else "9999", p.name)

    out = []
    dated = 0
    for path in sorted(Path(repo).glob(DIGEST_GLOB), key=by_name, reverse=True):
        if dated >= NEWEST_READ:
            break
        try:
            text = path.read_text(encoding="utf-8-sig", errors="replace")
        except OSError:
            continue
        if not text.startswith("---"):
            continue
        front = text.split("\n---", 1)[0].splitlines()
        if not any(DIGEST_TYPE_RE.match(ln) for ln in front):
            continue
        dated += bool(_NAME_DATE_RE.search(path.name))
        try:
            created = dt.date.fromisoformat(next(
                (m.group(1) for m in map(DIGEST_DATE_RE.match, front) if m), ""))
        except ValueError:
            created = None
        did = next((ln.split(":", 1)[1].strip().strip("'\"") for ln in front
                    if ln.startswith("id:")), path.stem)
        is_open = any(re.match(r"status:\s*['\"]?in-flight\b", ln) for ln in front)
        out.append((created, did, text, is_open))
    out.sort(key=lambda x: (x[0] or dt.date.max, x[1]), reverse=True)
    return out


def read_digest(repo: Path, today: dt.date, last_run: dt.date | None = None) -> Digest:
    """The newest digest's items in `repo`, most urgent first. `last_run` is the day of the run that should
    have written it. A digest a run still holds open is passed over for the
    one before it."""
    if not Path(repo).is_dir():
        return Digest(problem="not found on this machine")
    found = _repo_digests(repo)
    closed = [x for x in found if not x[3]]
    if not closed:
        return Digest(problem="its digest is still open" if found else "no digest")
    created, did, text, _ = closed[0]
    if created is None:
        return Digest(did, problem=f"`{did}` has no readable `created` date")
    if (today - created).days > MAX_AGE_DAYS or (
            last_run and (last_run - created).days > DIGEST_STALE_DAYS):
        return Digest(did, created, problem=f"newest digest is from {created.isoformat()}")
    got = _items_of(text, created, today)
    if got is None:
        return Digest(did, created, problem=f"`{did}` has no `## Seat items` section")
    items, unread = got
    items.sort(key=lambda it: (it.rank, it.due or dt.date.max))
    return Digest(did, created, items, unread=unread)


def covered_repos(d: Path | None, today: dt.date) -> tuple[dt.date | None, list[Path]]:
    """(day, repositories) of the last scheduled run, from the ``scope=`` on
    the first line of the newest launch log that launched one."""
    if d is None or not d.is_dir() or d.parent.name != ".git":
        return None, []
    holder = d.parent.parent
    logs = sorted((p for p in d.glob("*.log") if _LOG_NAME_RE.match(p.name)), reverse=True)
    for path in logs[:NEWEST_READ]:
        day = dt.date.fromisoformat(_LOG_NAME_RE.match(path.name).group(1))
        if (today - day).days > MAX_AGE_DAYS:
            break
        try:
            text = _read_text_any(path).replace("\x00", "")
        except (OSError, UnicodeError):
            continue
        m = re.search(r"(?m)^tick .*?\sscope=(.+?)\s*$", text)
        if not m or re.search(r"(?m)^dry run\b", text):
            continue
        if m.group(1).startswith("("):       # the estate-wide walk names no repository
            repos = [holder] + sorted(p.parent for g in ("domain/*/.git", "domains/*/.git")
                                      for p in holder.glob(g))
        else:
            repos = [holder / s.strip() for s in m.group(1).split(",") if s.strip()]
        return day, repos
    return None, []


def digests_for(domain: Path, d: Path | None, today: dt.date) -> list[tuple[str, Digest]]:
    """(name, digest) for each repository whose items belong at `domain`'s
    session start: its own, and at the clone that holds the dispatch directory
    those the last run covered. One that has nothing to show is left out."""
    domain = Path(domain)
    day, repos = None, []
    own = dispatch_dir(domain)
    if d is not None and own is not None and own.resolve() == d.resolve():
        day, repos = covered_repos(d, today)
    mine = domain.resolve()
    out = []
    for repo in ([] if mine in {r.resolve() for r in repos} else [mine]) + repos:
        try:
            got = read_digest(repo, today, day if repo in repos else None)
        except Exception as exc:  # one repository's digest never hides another's
            got = Digest(problem=f"unreadable ({exc.__class__.__name__})")
        # No run was due where none covered it, so nothing there is not news.
        if got.items or got.unread or (got.problem and repo in repos):
            out.append((repo.name, got))
    return out


def _picks(items: list[Item]) -> list[tuple[float, Item]]:
    """(turn, item) for the few of one repository's items session start may
    show: its most urgent, with one place kept for the nearest date ahead."""
    picks = items[:MAX_ITEMS_SHOWN]
    ahead = next((it for it in items if it.rank == DATED), None)
    # What the digest itself calls overdue never gives up its place for it.
    if ahead and ahead not in picks:
        full = len(picks) == MAX_ITEMS_SHOWN and picks[-1].rank != DECLARED_OVERDUE
        picks = (picks[:-1] if full else picks) + [ahead]
    # The date ahead takes its turn before any repository's second item, or
    # those would fill the section and the kept place would show nothing.
    return [(min(n, 0.5) if it is ahead else n, it) for n, it in enumerate(picks)]


def _digest_lines(found: list[tuple[str, Digest]], today: dt.date) -> list[tuple[int, str, str]]:
    """(rank, repository, line) in the order the lines are given their place:
    what a digest calls overdue, then one from each repository before a
    second from any, the undated last."""
    out = []
    for i, (name, g) in enumerate(found):
        old = f" ({g.created.isoformat()})" if g.created and g.created != today else ""
        for turn, it in _picks(g.items):
            tier = {DECLARED_OVERDUE: 0, UNDATED: 2}.get(it.rank, 1)
            out.append((tier, turn, it.rank, i, name,
                        f"        - `{name}`{old}: {_clip(it.text, MAX_ITEM_LINE)}"))
    return [(rank, name, line) for _, _, rank, _, name, line in sorted(out)]


def _digest_gaps(found: list[tuple[str, Digest]]) -> list[str]:
    """At most two plain sentences: the covered repositories with no current
    digest, and the digests with text no item could be read from."""
    missing = "; ".join(f"`{n}`: {g.problem}" for n, g in found if g.problem)
    unread = "; ".join(f"`{n}`: `## {t}` in `{g.did}`" for n, g in found for t in g.unread)
    return ([f"no current digest from {missing}"] if missing else []) + (
        [f"text but no list in these digest sections, read them there: {unread}"] if unread else [])


# --- the session-start section ------------------------------------------------

def _clip(text: str, limit: int = MAX_LINE) -> str:
    text = " ".join(str(text).split())
    return text if len(text) <= limit else text[:limit - 1].rstrip() + "…"


def _same_repo(domain: Path, name: str, path: str) -> bool:
    if path:
        try:
            return Path(path).resolve() == Path(domain).resolve()
        except OSError:
            pass
    return name == Path(domain).resolve().name


def section_lines(domain: Path, today: dt.date | None = None,
                  now: float | None = None) -> list[str]:
    """The bounded "From the last unattended run" section, or [] when there
    is nothing to say. Never raises."""
    try:
        return _section_lines(Path(domain), today or clock.today(), now)
    except clock.PinRefused as exc:   # name the cause, not the directory
        return [clock.refused_section("From the last unattended run", exc)]
    except Exception as exc:  # the floor's promise: session start never fails here
        return [f"- **From the last unattended run:** could not read the dispatch "
                f"directory ({exc.__class__.__name__})."]


def result_is_for(domain: Path, d: Path, r: Result) -> bool:
    """Whether result `r`, read from dispatch directory `d`, belongs at
    `domain`'s session start: the clone holding the directory sees every
    result; another clone sees those with no `repo` and its own."""
    holder = d.parent.parent if d.parent.name == ".git" else None
    own = dispatch_dir(domain)
    if own is not None and own.resolve() == d.resolve():
        return True
    if not r.repo:
        return True
    base = holder if holder is not None else Path(domain)
    try:
        return (base / r.repo).resolve() == Path(domain).resolve()
    except (OSError, ValueError):   # ValueError: a path no system accepts
        return False


def _section_lines(domain: Path, today: dt.date, now: float | None) -> list[str]:
    d = inbox_dir(domain)
    # (block, the form that always has room): a block is emitted whole, or in
    # that form, or, when it has none, counted in the last line.
    blocks: list[tuple[list[str], list[str]]] = []
    problems: list[str] = []
    more: list[str] = []

    waiting, _expired, rproblems = read_results(d, today)
    waiting = [r for r in waiting if result_is_for(domain, d, r)]
    problems += rproblems
    for r in waiting[:MAX_RESULTS_SHOWN]:
        about = f" for `{r.repo}`" if r.repo else ""
        block = [f"    - result `{r.job}`{about} ({r.status}, ran "
                 f"{r.ran_at.strftime('%Y-%m-%d %H:%M')} UTC):"]
        block += [f"        - {_clip(s)}" for s in r.summary]
        tail = f"ack: `mdllm dispatch-inbox . --ack {r.name[:-3]}`"
        short = f"    - result `{r.job}`{about} ({r.status}) · {tail}"
        if r.draft:
            tail = f"full draft: `{_clip(r.draft, 100)}` · " + tail
        block.append(f"        - {tail}")
        blocks.append((block, [short]))
    if len(waiting) > MAX_RESULTS_SHOWN:
        more.append(f"{len(waiting) - MAX_RESULTS_SHOWN} more result(s)")

    check, cproblem = newest_check(d, today)
    if cproblem:
        problems.append(cproblem)
    if check:
        fired = [f for f in check["fired"] if not _same_repo(domain, f[0], f[1])]
        if fired:
            block = [f"    - scheduled check {check['date']}: {len(fired)} trigger(s) "
                     f"fired elsewhere in the estate:"]
            block += [f"        - `{n}`: {_clip(line, 130)}"
                      for n, _, line in fired[:MAX_FIRED_SHOWN]]
            blocks.append((block, []))
            if len(fired) > MAX_FIRED_SHOWN:
                more.append(f"{len(fired) - MAX_FIRED_SHOWN} more fired line(s) "
                            f"(`mdllm triggers . --estate`)")

    launch = launch_outcome(d, today, now)
    if launch and launch["state"] == "unreadable":
        problems.append(launch["text"])
    elif launch and launch["state"] not in ("returned", "running"):
        line = [f"    - last launch {launch['stamp']}: {launch['text']}."]
        blocks.append((line, line))
    gap = launch_gap(d, today)
    if gap:
        blocks.append(([f"    - {gap}."],) * 2)

    found = digests_for(domain, d, today)
    for sentence in _digest_gaps(found):
        blocks.append((["    - " + _clip(sentence, MAX_LINE * 2) + "."],) * 2)
    for p in problems:
        blocks.append(([f"    - could not read {p}."], []))
    if not blocks and not any(g.items for _, g in found):
        return []

    unshown = {n: len(g.items) for n, g in found if g.items}

    def last_line(dropped: int) -> str:
        left = ", ".join(f"`{n}` {c}" for n, c in unshown.items() if c)
        parts = ([_clip(f"digest items not shown: {left}", MAX_TALLY)] if left else []) + (
            [f"{dropped} more entr{'y' if dropped == 1 else 'ies'} past this section's cap"]
            if dropped else []) + more
        return f"    - … {'; '.join(parts)} — `mdllm dispatch-inbox .`" if parts else ""

    def size(lines: list[str]) -> int:
        return sum(len(ln) + 1 for ln in lines)

    out = ["- **From the last unattended run:**"]
    room = SECTION_CAP_CHARS - size(out) - size([last_line(len(blocks))])
    room -= sum(size(short) for _, short in blocks)

    def place(lines: list[tuple[int, str, str]], title: str) -> None:
        nonlocal room
        shown = []
        for rank, name, line in lines:
            cost = size([line]) + (0 if shown else size([title]))
            if cost > room:
                break
            room -= cost
            unshown[name] -= 1
            shown.append((rank, line))
        if shown:
            out.extend([title] + [ln for _, ln in sorted(shown, key=lambda x: x[0])])

    # What is late or dated goes ahead of a job's result; the rest after all.
    lines = _digest_lines(found, today)
    place([x for x in lines if x[0] != UNDATED],
          "    - the operator is needed, from the newest digests, overdue first:")
    dropped = 0
    for block, short in blocks:
        room += size(short)
        chosen = block if size(block) <= room else short
        dropped += not chosen
        room -= size(chosen)
        out += chosen
    place([x for x in lines if x[0] == UNDATED],
          "    - also for the operator, with no date:")
    end = last_line(dropped)
    return out + [end] if end else out


# --- the command ---------------------------------------------------------------

def cmd_dispatch_inbox(args) -> int:
    root = Path(getattr(args, "path", ".") or ".").resolve()
    name = getattr(args, "ack", None)
    if name:
        done, message = ack(root, name)
        print(message)
        return 0 if done else 1
    d = inbox_dir(root)
    today = clock.today()
    found = digests_for(root, d, today)
    asked = any(g.items or g.unread for _, g in found)
    if d is None and not asked:
        print("dispatch-inbox: no dispatch directory for this clone — nothing waiting.")
        return 0
    waiting, expired, problems = read_results(d, today)
    waiting = [r for r in waiting if result_is_for(root, d, r)]
    print(f"## Dispatch inbox — {d or root}")
    if not waiting and not asked:
        print("No result waiting.")
    for repo, g in found:
        if g.items:
            print(f"- `{repo}`, digest `{g.did}`: {len(g.items)} item(s) for the operator, "
                  f"most urgent first")
            for it in g.items:
                print(f"    - {it.text}")
    for sentence in _digest_gaps(found):
        print(sentence[0].upper() + sentence[1:] + ".")
    for r in waiting:
        about = f" for `{r.repo}`" if r.repo else ""
        print(f"- `{r.name[:-3]}` — {r.job}{about}, {r.status}, ran "
              f"{r.ran_at.strftime('%Y-%m-%d %H:%M')} UTC")
        for s in r.summary:
            print(f"    - {s}")
        if r.draft:
            print(f"    - full draft: `{r.draft}`")
    if expired:
        print(f"({expired} older than {MAX_AGE_DAYS} days, no longer shown at session start)")
    check, cproblem = newest_check(d, today)
    if check:
        print(f"Scheduled check {check['date']} (`{check['name']}`): "
              f"{len(check['fired'])} fired line(s).")
        for n, _, line in check["fired"]:
            print(f"    - `{n}`: {line}")
    launch = launch_outcome(d, today)
    if launch:
        print(f"Last launch {launch['stamp']} (`{launch['name']}`): {launch['text']}.")
    gap = launch_gap(d, today)
    if gap:
        print(gap[0].upper() + gap[1:] + ".")
    for p in problems + ([cproblem] if cproblem else []):
        print(f"Could not read {p}.")
    if waiting:
        print("Acknowledge one with `mdllm dispatch-inbox . --ack <name>`.")
    return 0
