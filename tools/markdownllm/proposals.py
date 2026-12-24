"""The question the operator is asked at session start, and the score of the
answers (`mdllm proposals`; the-learning-loop step 4).

The scheduled run proposes (capture.py); the operator decides every one, for
now (the-operator-rules-on-every-proposal-for-now-2026-12-22). A proposal is
a pain point in plain words, dated evidence, and one suggested change with
its destination. This module is everything after the run: where proposals
wait, which one is put to the operator, what a ruling does, and the tally by
model that will say whether the asking can stop.

THE LADDER. A lesson goes as high as it can, and the words it replaces are
deleted (the-learning-loop, The Climb). DESTINATIONS is in that order: change
the design, keep a check, and only then words. A proposal names the words that
go, as exact quotes; one the operator agreed to is made when a commit names it
AND those quotes are gone from the committed files AND, for a check, the check
is there. All three are read from HEAD each time and never remembered: another
branch may be checked out tomorrow. Agreed is not the end either: what comes
up again afterwards is a new proposal that names the old one (`again_after`).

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
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

from . import clock
from .dispatch_inbox import dispatch_dir, inbox_dir, result_is_for

PROPOSALS_DIR = "proposals"
UNATTENDED_ENV = "MDLLM_UNATTENDED"
# Ladder order, highest first; `fix` and `watch` stand beside the ladder.
DESTINATIONS = {"design": "a design change, so it cannot happen again",
                "check": "a check that refuses it",
                "skill": "words in a skill", "agents": "words in AGENTS.md",
                "spec": "words in a spec",
                "fix": "a plain fix", "watch": "keep watching"}
WORDS = ("skill", "agents", "spec")
CLIMBS = ("design", "check", *WORDS)          # the ladder itself
NEEDS_WHY = ("check", *WORDS)                 # says why it is not higher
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
    def repo_path(self) -> Path:
        """The repository, from <root>/.git/mdllm-dispatch/proposals/<file>."""
        git_dir = self.path.parent.parent.parent
        return (git_dir.parent if git_dir.name == ".git" else Path(".")) / self.repo

    @property
    def replaces(self) -> list[dict]:
        """The words that go when the change is made: [{path, quote}]."""
        return self.data.get("replaces") or []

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
            word_count(p.replaces)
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


# --- the words a change replaces --------------------------------------------------

def collapse(text) -> str:
    return " ".join(str(text or "").split())


def word_count(replaces: list[dict]) -> int:
    return sum(len(collapse(e["quote"]).split()) for e in replaces if e["path"])


def _plain(text) -> str:
    """The words alone: a rule with a comma added is the same rule."""
    return " ".join(re.findall(r"\w+", str(text or "").casefold()))


def committed_text(repo: Path, path: str) -> str | None:
    """A file as committed on the checked-out branch, or None. One read
    answers both "is it tracked" and "what does it say", and an edit nobody
    has committed counts neither way."""
    r = _git(repo, "cat-file", "blob", f"HEAD:{path}")
    return r.stdout if r is not None and r.returncode == 0 else None


def standing(p: Proposal) -> list[dict]:
    """The entries of `replaces` whose words are still in their file. A
    repository that cannot be read proves nothing gone."""
    texts = {path: committed_text(p.repo_path, path) for path in {e["path"] for e in p.replaces}}
    if None in texts.values():
        head = _git(p.repo_path, "rev-parse", "--verify", "-q", "HEAD")
        if head is None or head.returncode:
            return p.replaces
    texts = {path: f" {_plain(text)} " for path, text in texts.items()}
    return [e for e in p.replaces if f" {_plain(e['quote'])} " in texts[e["path"]]]


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess | None:
    try:
        return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True,
                              encoding="utf-8", errors="replace")
    except OSError:
        return None


def _files(replaces: list[dict]) -> str:
    paths = list(dict.fromkeys(e["path"] for e in replaces))
    return f"`{_clip(paths[0], 80)}`" + (f" and {len(paths) - 1} more file(s)"
                                         if len(paths) > 1 else "")


def _going(p: Proposal) -> str:
    """How many words would go, in the operator's terms; "" where there is
    nothing to say (a fix, or a proposal filed before this was asked)."""
    left = standing(p)
    if left:
        return f"{word_count(left)} words go from {_files(left)}"
    if p.data["destination"] in ("design", "check"):
        return "no words to delete"
    return ("it adds words and deletes none"
            if p.data["destination"] in WORDS and "replaces" in p.data else "")


def _place(p: Proposal) -> str:
    kind = DESTINATIONS.get(p.data["destination"], p.data["destination"])
    place = _clip(p.data.get("place"), 80)
    return f"{kind}, `{place}`" if place and place not in kind else kind


def question(p: Proposal, limit: int = MAX_TEXT, going: str | None = None) -> str:
    """The words the operator is asked, figures computed here."""
    where = "" if p.repo == "." else f"In `{p.repo}`: "
    if p.data.get("again_after"):
        where += (f"You agreed to a change for this before (`{p.data['again_after']}`), and it "
                  "has come up again since. ")
    lands = "; ".join(x for x in (_place(p), _going(p) if going is None else going) if x)
    return (f"{where}Over {p.span_days} days ({p.dates[0]} to {p.dates[-1]}) this came up on "
            f"{p.occasions} separate days: {_clip(p.data['pain'], limit).rstrip('.')}. "
            f"I suggest: {_clip(p.data['suggestion'], limit).rstrip('.')} ({lands}). "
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
        p, going = ask[0], _going(ask[0])
        shown = int(p.data.get("shown") or 0)
        more = f"; {len(ask) - 1} more waiting, one per session" if len(ask) > 1 else ""
        out += [
            f"- **QUESTION FOR THE OPERATOR — owed this session** (`{p.id}`{more}). Answer "
            "their first request, then ask this before you end that same reply:",
            f"    - Ask: \"{question(p, going=going)}\"",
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
            del out[2]   # the evidence is one command away
            limit = MAX_TEXT
            while limit > 60 and sum(len(x) + 1 for x in out) > QUESTION_CAP_CHARS:
                limit -= 20      # then the two sentences are shortened, and nothing else
                out[1] = f"    - Ask: \"{question(p, limit, going)}\""
        _note_shown(p)
    owed = [(p, why) for p in mine if (why := _unmade(p))]
    if owed:
        out.append("- **Agreed by the operator and not made yet:** "
                   + ", ".join(f"`{p.id}` ({p.final['on']}: {why})"
                               for p, why in owed[:3])
                   + (" …" if len(owed) > 3 else "") + " — `mdllm proposals .`")
    kept = [(p, left) for p in mine if p not in [o for o, _ in owed]
            and (left := _words_kept(p))]
    for p, left in kept[:3]:
        out.append(f"- `{p.id}` was **agreed and made, but the words it replaces are still in "
                   f"{_files(left)}.** Delete them — `mdllm proposals .` quotes them.")
    if len(kept) > 3:
        out.append(f"- … and {len(kept) - 3} more like it.")
    if bad:
        out.append(f"- **Proposals:** could not read {', '.join(f'`{b}`' for b in bad[:3])}.")
    return out + [""] if out else []


def _agreed(p: Proposal) -> bool:
    return bool(p.final) and p.final["ruling"] != "drop-it"


def names(message: str, pid: str) -> bool:
    """The whole id: `wide-tables` is not named by `wide-tables-two`."""
    return bool(re.search(rf"(^|[^A-Za-z0-9-]){re.escape(pid)}([^A-Za-z0-9-]|$)", message, re.M))


def _unmade(p: Proposal) -> str:
    """Why an agreed proposal is not made yet, or "". Read from HEAD each
    time. A session-end message lists what was agreed, so it makes nothing."""
    if not _agreed(p):
        return ""
    # As `names` reads it.
    r = _git(p.repo_path, "log", "--format=%s", "--extended-regexp",
             f"--grep=(^|[^A-Za-z0-9-]){p.id}([^A-Za-z0-9-]|$)",
             f"--since={p.final['at']}")
    if r is None or r.returncode or all(s.startswith("session-end:")
                                        for s in r.stdout.splitlines()):
        return "no commit names it yet"
    # The operator may have turned it into something else, and a check may be
    # retired later: what counts is that this branch's history once added it.
    held = f"checks/{p.id}/check.py"
    if p.data["destination"] == "check" and p.final["ruling"] == "do-it":
        r = _git(p.repo_path, "log", "-1", "--format=%h", "--diff-filter=A", "--", held)
        if r is None or not r.stdout.strip():
            return f"a commit names it, but `{held}` is not there"
    return ""


def _words_kept(p: Proposal) -> list[dict]:
    """Named by a commit, and the words it replaces still stand. Where the
    operator changed the suggestion they may have kept the words, so then it
    is said in the report and does not hold the proposal open."""
    return standing(p) if _agreed(p) and p.final["ruling"] == "do-it" else []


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
    return (f"Now make {what}, in this session, through the normal commit gates:{where}\n"
            + "\n".join(f"- {step}" for step in _steps(p))
            + f"\n- Name `{p.id}` in the commit message: that is how it is known to be made.")


def _steps(p: Proposal) -> list[str]:
    """What making it takes, by where it lands. Printed at the ruling, so no
    skill has to carry it."""
    kind, insight = p.data["destination"], p.data.get("insight")
    place = f"`{_clip(p.data['place'], 120)}`" if p.data.get("place") else _place(p)
    if kind == "watch":
        return [f"Hold the insight: `mdllm reckon . --keep {insight} --reason \"…\"`." if insight
                else f"Write it as `things/insights/{p.id}.md`, `status: active`, from its "
                     "evidence."]
    if kind == "design":
        steps = ["Change the code, form or template so the mistake cannot be made again, and "
                 "leave a test that fails if it can."]
    elif kind == "check":
        steps = [f"Put it in `checks/{p.id}/`: `check.py`, the first line of its docstring being "
                 "the rule; `bad/<case>/` holding the real past mistake; `good/<case>/` holding "
                 "work it must let through.",
                 "Register it under `hard_hooks` in `AGENTS.md` as "
                 f"`{{hook: pre-commit, run: checks/{p.id}}}` (`commit-msg` for a rule about the "
                 "message) and nothing more: the rule's words live in the check.",
                 "Show that it refuses the past mistake: `mdllm checks . --prove`."]
    elif kind == "fix":
        steps = ["Make the fix as an ordinary fix."]
    else:
        steps = [f"Fold it into {place}."]
    going = [e for e in p.replaces if not e.get("gone_before")]
    if going:
        steps.append("In the same commit, delete the words it replaces"
                     + (", except any the operator kept:" if p.final
                        and p.final["ruling"] == "change-it" else ":")
                     + "".join(f"\n    - `{e['path']}`: \"{collapse(e['quote'])}\""
                               for e in going))
    if kind != "fix":
        target = {"check": f"`checks/{p.id}/check.py`", "design": "the file that now prevents it"}.get(kind, place)
        steps.append((f"Set `{insight}` to" if insight else
                      f"Write `things/insights/{p.id}.md` with")
                     + f" `status: promoted`, `promoted_to` naming {target}, with one line "
                       "saying what should change, so the look-back can check.")
    return steps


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
    if ruling in ("do-it", "change-it"):   # words already gone are not this change's credit
        left = standing(p)
        p.data["replaces"] = [e if e in left else {**e, "gone_before": True} for e in p.replaces]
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
    return out + _landed_lines([p for p in found if _agreed(p)])


def _landed_lines(agreed: list[Proposal]) -> list[str]:
    """Where agreed proposals landed, and the words that went. Only what is
    made has landed; words count only when gone from the committed file."""
    if not agreed:
        return []
    named = [p for p in agreed if not _unmade(p)]      # a commit names it, and a check is there
    made = [p for p in named if not _words_kept(p)]
    c = Counter("words" if p.data["destination"] in WORDS else p.data["destination"]
                for p in made)
    gone = 0
    for p in named:
        left = standing(p)
        gone += word_count([e for e in p.replaces if e not in left and not e.get("gone_before")])
    return ["Where the agreed ones landed: "
            + ", ".join(f"{k} {c[k]}" for k in ("design", "check", "words", "fix", "watch"))
            + (f"; {len(agreed) - len(made)} not made yet" if len(agreed) > len(made) else "")
            + ".", f"Words deleted: {gone}."]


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
        if p.data.get("why_not_higher"):
            out.append(f"    - Why nothing stronger: {_clip(p.data['why_not_higher'])}")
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
        if why := _unmade(p):
            out.append(f"Agreed {p.final['on']}, {why}: `{p.id}` — "
                       f"{_clip(p.data['suggestion'])} The operator said: \"{p.final['words']}\"")
        elif _agreed(p) and (left := standing(p)):
            said = ("agreed and made, but the words it replaces are still in"
                    if p.final["ruling"] == "do-it" else
                    "made as the operator changed it; the words first named still stand in")
            out.append(f"`{p.id}`: {said} {_files(left)}:")
            out += [f"    - `{e['path']}`: \"{collapse(e['quote'])}\"" for e in left]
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
