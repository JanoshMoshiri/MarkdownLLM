"""The question the operator is asked at session start, and the score of the
answers (`mdllm proposals`; the-learning-loop step 4).

The scheduled run proposes (capture.py); the operator decides every one, for
now (the-operator-rules-on-every-proposal-for-now-2026-12-22). A proposal is
a pain point in plain words, dated evidence, and one suggested change with
its destination. This module is everything after the run: where proposals
wait, which one is put to the operator, what a ruling does, and the tally by
model that will say whether the asking can stop.

WHERE THEY WAIT. One JSON file each under
``<common git dir>/mdllm-dispatch/proposals/``, beside the results the same
run leaves. Not in the tree: they are unruled, they are drawn partly from
private transcripts while the repository may be public, and a tree copy would
need a record type nobody asked for or an `active` insight nobody agreed to.
The cost is that they, and the score, live on one machine and die with the
clone. What the operator agrees to reaches git as the change itself.

WHAT IS CODE. The two figures (days spanned, separate days it came up) are
computed from the dates of commits, sessions and insight files that resolve,
never taken from the model. Only a proposal seen on two or more days is
asked. The question is printed at every attended session start until it is
ruled, one at a time, strongest first. An unattended session
(MDLLM_UNATTENDED) is shown nothing and `--rule` refuses it.

WHAT IS NOT. A hook can put text in front of the agent; it cannot open a
prompt. Whether the operator is asked, asked after their own request, and
quoted honestly is the agent's to do. `shown` counts the session starts that
carried the question without a ruling, so skipping it leaves a figure.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import subprocess
import sys
from collections import Counter
from pathlib import Path

from . import clock
from .dispatch_inbox import dispatch_dir, inbox_dir, result_is_for

PROPOSALS_DIR = "proposals"
UNATTENDED_ENV = "MDLLM_UNATTENDED"
DESTINATIONS = {"skill": "a skill", "agents": "AGENTS.md", "spec": "a spec",
                "fix": "a plain fix", "watch": "keep watching"}
RULINGS = ("do-it", "change-it", "not-now", "drop-it")
FINAL = ("do-it", "change-it", "drop-it")
MIN_DAYS_TO_ASK = 2          # seen on one day only: it waits until it is seen again
NOT_NOW_DAYS = 14
SHOWN_AGAIN_MINUTES = 30     # a clear, a compaction or /orient is not a new session start
QUESTION_CAP_CHARS = 1_700
MAX_TEXT = 260


class Proposal:
    """One proposal file. `data` is the JSON; the figures are derived."""

    def __init__(self, path: Path, data: dict):
        self.path, self.data = path, data

    @property
    def id(self) -> str:
        return str(self.data["id"])

    @property
    def repo(self) -> str:
        return str(self.data.get("repo") or ".")

    @property
    def evidence(self) -> list[dict]:
        return sorted(self.data.get("evidence") or [], key=lambda e: e["date"])

    @property
    def dates(self) -> list[str]:
        return sorted({e["date"] for e in self.evidence})

    @property
    def occasions(self) -> int:
        """Separate days it came up. A commit and the session it was made in
        are one occasion, so days are counted, not references."""
        return len(self.dates)

    @property
    def span_days(self) -> int:
        d = self.dates
        return (dt.date.fromisoformat(d[-1]) - dt.date.fromisoformat(d[0])).days + 1 if d else 0

    @property
    def rulings(self) -> list[dict]:
        return self.data.get("rulings") or []

    @property
    def final(self) -> dict | None:
        return next((r for r in self.rulings if r["ruling"] in FINAL), None)

    def askable(self, today: dt.date) -> bool:
        if self.final or self.occasions < MIN_DAYS_TO_ASK:
            return False
        until = self.rulings[-1].get("until") if self.rulings else None
        return not until or today.isoformat() >= until

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.data, indent=2, ensure_ascii=False) + "\n",
                       encoding="utf-8")
        tmp.replace(self.path)


def load(d: Path | None) -> tuple[list[Proposal], list[str]]:
    """(proposals strongest first, names of files that could not be read)."""
    out: list[Proposal] = []
    bad: list[str] = []
    for path in sorted((d / PROPOSALS_DIR).glob("*.json")) if d is not None else []:
        try:
            p = Proposal(path, json.loads(path.read_text(encoding="utf-8")))
            for key in ("id", "pain", "suggestion", "destination"):
                p.data[key]
            p.occasions, p.span_days, p.final  # noqa: B018 — malformed evidence shows here
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            bad.append(path.name)
            continue
        out.append(p)
    out.sort(key=lambda p: (-p.occasions, -p.span_days, p.repo, p.id))
    return out, bad


def _mine(domain: Path) -> tuple[Path | None, list[Proposal], list[str]]:
    """The proposals this clone's session sees: its own, and every
    repository's at the clone that holds the folder (as results are)."""
    d = inbox_dir(domain)
    found, bad = load(d)
    return d, [p for p in found if result_is_for(domain, d, p)], bad


def _clip(text, limit: int = MAX_TEXT) -> str:
    text = " ".join(str(text or "").split())
    return text if len(text) <= limit else text[:limit - 1].rstrip() + "…"


def _place(p: Proposal) -> str:
    kind = DESTINATIONS.get(p.data["destination"], p.data["destination"])
    place = _clip(p.data.get("place"), 80)
    return f"{kind}, `{place}`" if place and place != kind else kind


def question(p: Proposal) -> str:
    """The words the operator is asked, figures computed here."""
    where = "" if p.repo == "." else f"In `{p.repo}`: "
    return (f"{where}Over {p.span_days} days ({p.dates[0]} to {p.dates[-1]}) this came up on "
            f"{p.occasions} separate days: {_clip(p.data['pain']).rstrip('.')}. "
            f"I suggest: {_clip(p.data['suggestion']).rstrip('.')} ({_place(p)}). "
            "Do it, change it, not now, or drop it?")


def _evidence_line(e: dict, limit: int = 110) -> str:
    return f"{e['date']} {e['ref']}: {_clip(e.get('what'), limit)}"


def _note_shown(p: Proposal) -> None:
    now = dt.datetime.now(dt.timezone.utc)
    try:
        last = dt.datetime.fromisoformat(str(p.data.get("last_shown")))
    except ValueError:
        last = None
    if last is not None and now - last < dt.timedelta(minutes=SHOWN_AGAIN_MINUTES):
        return
    p.data["shown"] = int(p.data.get("shown") or 0) + 1
    p.data["last_shown"] = now.isoformat(timespec="seconds")
    try:
        p.save()
    except OSError:
        pass  # a count, not a promise


def session_lines(domain: Path) -> list[str]:
    """The one question for this session start, or []. Placed above every
    status line, so a tail cut of the digest never reaches it."""
    if os.environ.get(UNATTENDED_ENV):
        return []
    today = clock.today()
    d, mine, bad = _mine(Path(domain))
    out: list[str] = []
    ask = [p for p in mine if p.askable(today)]
    if ask:
        p = ask[0]
        shown = int(p.data.get("shown") or 0)
        more = f"; {len(ask) - 1} more waiting, one per session" if len(ask) > 1 else ""
        out += [
            f"- **QUESTION FOR THE OPERATOR — owed this session** (`{p.id}`{more}). Answer "
            "their first request, then ask this before you end that same reply:",
            f"    - Ask: \"{question(p)}\"",
            "    - Evidence, if they want it: "
            + "; ".join(_evidence_line(e, 80) for e in p.evidence[-3:]),
            "    - Ask through the harness's own choice prompt with those four options (plain "
            "chat where there is none). Never ahead of their request; never answer it "
            "yourself; change nothing it suggests before they rule.",
            f"    - Record the answer: `mdllm proposals . --rule {p.id} --as "
            f"{'|'.join(RULINGS)} --words \"<their words>\"`. It returns every session until "
            "ruled" + (f"; {shown} earlier session start(s) carried it with no ruling." if shown
                       else "."),
        ]
        if sum(len(x) + 1 for x in out) > QUESTION_CAP_CHARS:
            del out[2]   # the evidence is one command away; the question is not cut
        _note_shown(p)
    owed = [p for p in mine if _unmade(p, d)]
    if owed:
        out.append("- **Agreed by the operator and not made yet:** "
                   + ", ".join(f"`{p.id}` ({p.final['on']})" for p in owed[:3])
                   + (" …" if len(owed) > 3 else "") + " — `mdllm proposals .`")
    if bad:
        out.append(f"- **Proposals:** could not read {', '.join(f'`{b}`' for b in bad[:3])}.")
    return out + [""] if out else []


def _unmade(p: Proposal, d: Path) -> bool:
    """Agreed, and no commit since the ruling names it. Read once per
    session while it is owed; the commit is remembered when found."""
    if not p.final or p.final["ruling"] == "drop-it" or p.data.get("made_in"):
        return False
    base = d.parent.parent if d.parent.name == ".git" else Path(".")
    r = subprocess.run(["git", "log", "--all", "-1", "--format=%h", "--fixed-strings",
                        f"--grep={p.id}", f"--since={p.final['at']}"], cwd=base / p.repo,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode or not r.stdout.strip():
        return True
    p.data["made_in"] = r.stdout.strip()
    try:
        p.save()
    except OSError:
        pass
    return False


# --- the ruling ----------------------------------------------------------------

def _next_step(p: Proposal, ruling: str, until: str | None) -> str:
    insight = p.data.get("insight")
    if ruling == "not-now":
        return f"Nothing changes. It comes back on {until}."
    if ruling == "drop-it":
        return ("Nothing changes and it will not be proposed again."
                + (f" The insight `{insight}` stays as it is; retiring it is the reckoning's."
                   if insight else " Nothing of it enters the record."))
    what = ("the change as the operator put it, not as proposed" if ruling == "change-it"
            else "the suggested change")
    where = "" if p.repo == "." else f" In `{p.repo}`, under that workspace's own rules."
    if p.data["destination"] == "watch":
        how = (f"hold the insight: `mdllm reckon . --keep {insight} --reason \"…\"`." if insight else
               f"write it as `things/insights/{p.id}.md`, `status: active`, from its evidence.")
    elif p.data["destination"] == "fix":
        how = "make the fix as an ordinary fix."
    else:
        how = (f"fold it into {_place(p)}, "
               + (f"and set `{insight}`" if insight else f"write `things/insights/{p.id}.md`")
               + " to `status: promoted` with `promoted_to` (session-memory.md → Where A "
                 "Promotion Lands). State in it what should change, so the look-back can check.")
    return (f"Now make {what}, in this session, through the normal commit gates:{where} {how} "
            f"Name `{p.id}` in the commit message: that is how it is known to be made.")


def rule(domain: Path, pid: str, ruling: str, words: str, until: str | None = None
         ) -> tuple[bool, str]:
    if os.environ.get(UNATTENDED_ENV):
        return False, "refused — an unattended session never rules on a proposal"
    if ruling not in RULINGS:
        return False, f"refused — --as must be one of {', '.join(RULINGS)}"
    if not (words or "").strip():
        return False, "refused — --words must carry what the operator said"
    today = clock.today()
    if ruling == "not-now":
        try:
            back = dt.date.fromisoformat(until) if until else today + dt.timedelta(days=NOT_NOW_DAYS)
        except ValueError:
            return False, f"refused — --until is not a date (YYYY-MM-DD): {until!r}"
        if back <= today:
            return False, "refused — --until must be after today"
        until = back.isoformat()
    elif until:
        return False, "refused — --until goes with not-now only"
    _, mine, _ = _mine(Path(domain))
    hits = [p for p in mine if p.id == pid]
    if len(hits) > 1:   # the same insight id in two repositories: this one's, if it has one
        hits = [p for p in hits if p.repo == "."] or hits
    if len(hits) != 1:
        return False, (f"refused — no proposal `{pid}` here" if not hits else
                       f"refused — `{pid}` is waiting in {len(hits)} workspaces; rule from its own")
    p = hits[0]
    if p.final:
        return False, (f"refused — `{pid}` was already ruled {p.final['ruling']} on "
                       f"{p.final['on']}")
    entry = {"ruling": ruling, "words": " ".join(words.split()), "on": today.isoformat(),
             "at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
             "model": p.data.get("model") or "not reported",
             "days": p.span_days, "occasions": p.occasions}
    if until:
        entry["until"] = until
    p.data["rulings"] = [*p.rulings, entry]
    p.save()
    return True, f"recorded `{pid}`: {ruling}.\n{_next_step(p, ruling, until)}"


# --- the score -------------------------------------------------------------------

def tally_lines(found: list[Proposal]) -> list[str]:
    """Agreed / changed / dropped, by the model that proposed. `not now` is
    a matter of timing, so it is counted apart from the three."""
    rows: dict[str, Counter] = {}
    for p in found:
        for r in p.rulings:
            rows.setdefault(r.get("model") or "not reported", Counter())[r["ruling"]] += 1
    if not rows:
        return ["Score: no ruling recorded yet."]
    out = ["Score, by the model that proposed:"]
    for model in sorted(rows):
        c = rows[model]
        n = sum(c[k] for k in FINAL)
        out.append(f"- {model}: {n} ruled — agreed {c['do-it']}, changed {c['change-it']}, "
                   f"dropped {c['drop-it']}" + (f"; put off {c['not-now']} time(s)"
                                                if c["not-now"] else ""))
    return out


def report_lines(domain: Path) -> list[str]:
    today = clock.today()
    d, mine, bad = _mine(Path(domain))
    out = [f"## Proposals — {d / PROPOSALS_DIR if d else 'no dispatch folder for this clone'}"]
    ask = [p for p in mine if p.askable(today)]
    out.append(f"Waiting for the operator: {len(ask)}.")
    for p in ask:
        out.append(f"- `{p.id}` (proposed by {p.data.get('model') or 'a model not reported'}; at "
                   f"{int(p.data.get('shown') or 0)} session start(s) so far)")
        out.append(f"    - {question(p)}")
        out += [f"    - {_evidence_line(e)}" for e in p.evidence]
    later = [p for p in mine if not p.final and not p.askable(today)
             and p.occasions >= MIN_DAYS_TO_ASK]
    if later:
        out.append("Put off: " + ", ".join(f"`{p.id}` until {p.rulings[-1]['until']}"
                                           for p in later) + ".")
    once = [p for p in mine if not p.final and p.occasions < MIN_DAYS_TO_ASK]
    if once:
        out.append(f"Seen on one day only, not asked until seen again: {len(once)}.")
        out += [f"- `{p.id}`: {_clip(p.data['pain'])}" for p in once]
    for p in mine:
        if p.final and _unmade(p, d):
            out.append(f"Agreed {p.final['on']}, no commit names it yet: `{p.id}` — "
                       f"{_clip(p.data['suggestion'])} The operator said: \"{p.final['words']}\"")
    out += [f"Could not read `{b}`." for b in bad]
    return out + tally_lines(mine)


def cmd_report_or_rule(args) -> int:
    root = Path(args.path).resolve()
    if args.rule:
        done, message = rule(root, args.rule, args.ruling or "", args.words or "", args.until)
        print(f"proposals: {message}", file=sys.stdout if done else sys.stderr)
        return 0 if done else 2
    print("\n".join(tally_lines(_mine(root)[1]) if args.tally else report_lines(root)))
    return 0


def store_dir(root: Path) -> Path:
    d = dispatch_dir(root)
    if d is None:
        raise ValueError(f"{root} is not inside a git clone")
    return d / PROPOSALS_DIR
