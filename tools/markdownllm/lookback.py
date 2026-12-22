"""The look-back: the evidence a fortnightly reader judges, and the check of
what it wrote (the-learning-loop, step 3).

An insight is a hypothesis; a promotion is a hypothesis acted on, with a
stated change it should cause. The look-back merges each with what happened
since and proposes a verdict — right, a little off, wrong, or untested where
the record holds no evidence either way — for the operator to rule. It is the
retrospective's analyse-and-verify half, run unattended: it writes a
`type: retrospective` at `status: draft` (retrospective.md → When To Write
One: "An unattended run may perform the ritual ... completing it is an
attended act") and the reckoning's unattended half is its model — it drafts,
it never answers (session-memory.md → The Reckoning).

This module is the mechanical half and holds no launch:

- `gather()` reads one repository's record since the last look-back:
  commits, the open insights, the past promotions (when each was promoted,
  where to, and the line that states what it should change), and the
  operator's own words from the harness's session transcripts. Transcripts
  are read here, bounded, and put into the launch text, which lives in the
  clone's local dispatch directory and is never committed.
- `compose_payload()` turns that into the launch text, with the draft's
  path and skeleton.
- `verify_draft()` is the check the reader's output must pass before it is
  committed: a retrospective at draft status, a proposed verdict on every
  item, and no span of the transcripts carried across verbatim.

`dispatch_jobs.py` drives it: due or not, launch, verify, commit, result.
"""

from __future__ import annotations

import datetime as dt
import json
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from . import clock
from .done import claude_project_dir_name
from .model import declared_field_names, load_schema, parse_frontmatter, scan

VERDICTS = ("right", "a little off", "wrong", "untested")
INTERVAL_DAYS = 14
FIRST_LOOKBACK_FALLBACK_DAYS = 14   # no marker and no retrospective
MAX_PERIOD_DAYS = 90                # a first look-back reads at most this far back
MAX_COMMITS_LISTED = 150
TRANSCRIPT_BUDGET_CHARS = 30_000
MAX_MESSAGES_PER_SESSION = 10
MAX_MESSAGE_CHARS = 300
SHINGLE_WORDS = 12                  # a run of this many words copied = verbatim
LAUNCH_HEADINGS = ("# dispatch launch", "# look-back launch", "# capture launch")

_EXPECT_RE = re.compile(r"\b(predict|prediction|expect|expected|should (?:now )?"
                        r"(?:change|drop|fall|rise|stop|start|fire|go))", re.I)
_REMINDER_RE = re.compile(r"<system-reminder>.*?</system-reminder>", re.S)
_SKIP_PREFIXES = ("<command-", "<local-command", "caveat:", "[request interrupted",
                  "<bash-", "<task-notification")
_ROW_RE = re.compile(r"^\|\s*`([^`]+)`\s*\|([^|]*)\|([^|]*)\|")


# --- the record ------------------------------------------------------------

def _git(repo: Path, *args: str) -> str:
    r = subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    return r.stdout if r.returncode == 0 else ""


@dataclass
class Item:
    id: str
    kind: str                     # "open insight" | "promotion"
    title: str
    created: str
    rel: str
    confidence: str = ""
    hold: str = ""                # disposition / settles_when, when held
    promoted_to: str = ""
    promoted_on: str = ""         # "<date> <sha>" of the commit that promoted it
    expects: str = ""             # the body line that states the change it should cause
    cited_in: list[str] = field(default_factory=list)   # commit shas in the period naming it


@dataclass
class Evidence:
    repo: Path
    period_start: dt.date
    period_end: dt.date
    head: str
    commits: list[str]            # "<sha> <date> <subject>", newest first
    commit_total: int
    items: list[Item]
    transcripts: list[dict]       # {"date", "file", "messages": [str]}
    transcript_sessions_seen: int = 0

    def transcript_text(self) -> str:
        return "\n".join(m for t in self.transcripts for m in t["messages"])


def _title(body: str, fallback: str) -> str:
    for ln in body.splitlines():
        if ln.startswith("# "):
            return ln[2:].strip()
    return fallback


def _date_of(value) -> dt.date | None:
    if isinstance(value, dt.datetime):
        return value.date()
    if isinstance(value, dt.date):
        return value
    try:
        return dt.date.fromisoformat(str(value)[:10])
    except ValueError:
        return None


def period_start_for(repo: Path, last_run: dt.date | None, today: dt.date) -> dt.date:
    """Since the last look-back; for the first, since the newest complete
    retrospective's period end; failing both, a fortnight. Never further
    back than MAX_PERIOD_DAYS."""
    floor = today - dt.timedelta(days=MAX_PERIOD_DAYS)
    if last_run is not None:
        return max(last_run, floor)
    corpus, _ = scan(repo)
    newest = None
    for t in corpus.things:
        if str(t.meta.get("type")) != "retrospective" or str(t.meta.get("status")) != "complete":
            continue
        d = _date_of(t.meta.get("period_end")) or _date_of(t.meta.get("created"))
        if d and (newest is None or d > newest):
            newest = d
    start = newest or (today - dt.timedelta(days=FIRST_LOOKBACK_FALLBACK_DAYS))
    return max(start, floor)


def _promotion_commits(repo: Path) -> dict[str, str]:
    """file path -> "<date> <sha>" of the oldest commit that set
    `status: promoted` in it. One git spawn over the insights' history."""
    out = _git(repo, "log", "--reverse", "-p", "--unified=0",
               "--format=@@COMMIT %h %cs", "--", "things")
    found: dict[str, str] = {}
    commit = ""
    path = ""
    for ln in out.splitlines():
        if ln.startswith("@@COMMIT "):
            commit = ln[len("@@COMMIT "):].strip()
            continue
        if ln.startswith("+++ "):
            path = ln[4:].strip()
            path = path[2:] if path.startswith("b/") else path
            continue
        if ln.startswith("+status:") and "promoted" in ln and path and path not in found:
            sha, _, date = commit.partition(" ")
            found[path] = f"{date} {sha}"
    return found


def _commit_messages(repo: Path, since: dt.date) -> list[tuple[str, str, str, str]]:
    """(sha, date, subject, whole message) for every commit since `since`."""
    out = _git(repo, "log", f"--since={since.isoformat()}T00:00:00",
               "--format=%h%x1f%cs%x1f%s%x1f%B%x1e")
    rows = []
    for rec in out.split("\x1e"):
        rec = rec.strip("\n")
        if not rec:
            continue
        parts = rec.split("\x1f")
        if len(parts) >= 4:
            rows.append((parts[0], parts[1], parts[2], parts[3]))
    return rows


def transcript_folders(repo: Path, base: Path | None = None) -> list[Path]:
    """The harness's transcript folders for this repository: its own, and
    those of its worktrees under `.claude/worktrees/` — never a nested
    repository's (a workspace under the framework root has its own)."""
    base = base or (Path.home() / ".claude" / "projects")
    if not base.is_dir():
        return []
    stem = claude_project_dir_name(repo)
    return sorted(p for p in base.iterdir() if p.is_dir() and (
        p.name == stem or p.name.startswith(stem + "--claude-worktrees-")))


def _user_texts(entry: dict) -> list[str]:
    if entry.get("type") != "user" or entry.get("isSidechain") or entry.get("isMeta"):
        return []
    msg = entry.get("message") or {}
    content = msg.get("content")
    if isinstance(content, str):
        pieces = [content]
    elif isinstance(content, list):
        pieces = [c.get("text", "") for c in content
                  if isinstance(c, dict) and c.get("type") == "text"]
    else:
        return []
    out = []
    for p in pieces:
        p = _REMINDER_RE.sub("", p or "").strip()
        if not p or p.lower().startswith(_SKIP_PREFIXES):
            continue
        out.append(p)
    return out


def _ts(value) -> dt.datetime | None:
    try:
        t = dt.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)


def read_transcripts(repo: Path, since: dt.date, base: Path | None = None,
                     budget: int = TRANSCRIPT_BUDGET_CHARS,
                     per_session: int = MAX_MESSAGES_PER_SESSION) -> tuple[list[dict], int]:
    """The operator's own messages from sessions in this repository since
    `since`, newest session first, bounded. (sessions, sessions_seen).
    Launches by the unattended run itself are left out."""
    start = dt.datetime.combine(since, dt.time(), dt.timezone.utc)
    files = []
    for folder in transcript_folders(repo, base):
        for f in folder.glob("*.jsonl"):
            try:
                if dt.datetime.fromtimestamp(f.stat().st_mtime, dt.timezone.utc) >= start:
                    files.append(f)
            except OSError:
                continue
    files.sort(key=lambda f: f.stat().st_mtime, reverse=True)
    sessions: list[dict] = []
    used = 0
    seen = 0
    for f in files:
        messages: list[str] = []
        first_day = None
        launched = False
        try:
            with open(f, encoding="utf-8", errors="ignore") as fh:
                for line in fh:
                    if '"user"' not in line:
                        continue
                    try:
                        entry = json.loads(line)
                    except ValueError:
                        continue
                    t = _ts(entry.get("timestamp"))
                    if t is None or t < start:
                        continue
                    for text in _user_texts(entry):
                        if not messages and not launched and text.lower().lstrip().startswith(LAUNCH_HEADINGS):
                            launched = True
                        if launched:
                            break
                        first_day = first_day or t.date().isoformat()
                        if len(messages) < per_session:
                            clipped = " ".join(text.split())
                            if len(clipped) > MAX_MESSAGE_CHARS:
                                clipped = clipped[:MAX_MESSAGE_CHARS - 1] + "…"
                            messages.append(clipped)
                    if launched:
                        break
        except OSError:
            continue
        if launched or not messages:
            continue
        seen += 1
        size = sum(len(m) + 4 for m in messages) + 40
        if used + size > budget:
            continue
        used += size
        sessions.append({"date": first_day, "file": f.name, "messages": messages})
    return sessions, seen


def gather(repo: Path, since: dt.date, today: dt.date | None = None,
           transcripts_base: Path | None = None) -> Evidence:
    repo = Path(repo).resolve()
    today = today or clock.today()
    corpus, _ = scan(repo)
    messages = _commit_messages(repo, since)
    promotions = _promotion_commits(repo)
    items: list[Item] = []
    for t in corpus.things:
        if str(t.meta.get("type")) != "insight":
            continue
        status = str(t.meta.get("status"))
        if status not in ("active", "promoted"):
            continue
        tid = str(t.meta.get("id") or t.path.stem)
        try:
            rel = t.path.resolve().relative_to(repo).as_posix()
        except ValueError:
            rel = t.path.as_posix()
        it = Item(id=tid, kind="open insight" if status == "active" else "promotion",
                  title=_title(t.body, tid), created=str(_date_of(t.meta.get("created")) or ""),
                  rel=rel, confidence=str(t.meta.get("confidence") or ""))
        if t.meta.get("disposition"):
            it.hold = str(t.meta.get("disposition"))
            if t.meta.get("settles_when"):
                it.hold += f" until {t.meta.get('settles_when')}"
        if status == "promoted":
            pt = t.meta.get("promoted_to")
            it.promoted_to = ", ".join(map(str, pt)) if isinstance(pt, list) else str(pt or "")
            it.promoted_on = promotions.get(rel, "")
            for ln in t.body.splitlines():
                if _EXPECT_RE.search(ln) and len(ln.strip()) > 20:
                    s = " ".join(ln.split())
                    it.expects = s if len(s) <= 220 else s[:219] + "…"
                    break
        pat = re.compile(r"(?<![a-z0-9-])" + re.escape(tid) + r"(?![a-z0-9-])")
        it.cited_in = [sha for sha, _, _, body in messages if pat.search(body)]
        items.append(it)
    items.sort(key=lambda i: (i.kind != "promotion", i.id))
    sessions, seen = read_transcripts(repo, since, transcripts_base)
    head = _git(repo, "rev-parse", "HEAD").strip()
    return Evidence(repo=repo, period_start=since, period_end=today, head=head,
                    commits=[f"{sha} {date} {subj}" for sha, date, subj, _ in
                             messages[:MAX_COMMITS_LISTED]],
                    commit_total=len(messages), items=items,
                    transcripts=sessions, transcript_sessions_seen=seen)


# --- the launch text ---------------------------------------------------------

def draft_path(repo: Path, today: dt.date) -> str:
    base = f"things/retrospectives/look-back-{today.isoformat()}"
    rel = base + ".md"
    n = 2
    while (Path(repo) / rel).exists():
        rel = f"{base}-{n}.md"
        n += 1
    return rel


def skeleton(repo: Path, ev: Evidence, rel: str) -> str:
    schema = load_schema(repo)
    known = declared_field_names(schema)
    tid = Path(rel).stem
    front = [f"id: {tid}", "type: retrospective", "status: draft", "version: 0.1",
             f"created: {ev.period_end.isoformat()}"]
    if known is None or {"period_start", "period_end"} <= known:
        front += [f"period_start: {ev.period_start.isoformat()}",
                  f"period_end: {ev.period_end.isoformat()}"]
    front.append("tags: [look-back, unattended, draft]")
    return "\n".join(["---", *front, "---", "",
                      f"# Look-back, {ev.period_start.isoformat()} to {ev.period_end.isoformat()} (draft)",
                      "", "## What This Draft Is", "",
                      "<two or three sentences: written by the unattended run, nothing applied, "
                      "the operator rules in chat>", "",
                      "## Proposed Verdicts", "",
                      "| Item | Proposed verdict | Evidence |",
                      "|---|---|---|",
                      "| `<id>` | <right / a little off / wrong / untested> | <commit shas, dates, "
                      "a paraphrase of what happened> |", "",
                      "## What Worked", "", "## What Didn't Work", "",
                      "## Patterns We Noticed", "", "## What Should Change", "",
                      "## Open Questions Going Forward", ""])


def compose_payload(ev: Evidence, rel: str, mdllm_cmd: str, public: bool) -> str:
    out = [
        "# Look-back launch (composed by `mdllm dispatch-jobs`)",
        "",
        "You are the fortnightly look-back of this repository, launched by the "
        "scheduled run with no human present (MDLLM_UNATTENDED=1). Your job: "
        "merge each hypothesis below with what happened since and **propose** "
        "a verdict, so the operator can rule on it in chat. You draft; you never "
        "complete.",
        "",
        "## What you do",
        "",
        f"1. Run `{mdllm_cmd} session-start .` first and read what it emits. It "
        "renews this clone's session check the legitimate way; never work round it.",
        f"2. Write exactly one file: `{rel}`, starting from the skeleton below. "
        "Nothing else in the tree may change.",
        "3. In **Proposed Verdicts**, one row for **every** item listed under "
        "*Items*, its id in backticks in the first column, and one verdict from: "
        "`right` (the record bears it out), `a little off` (partly borne out, or "
        "true with an amendment you name), `wrong` (the record contradicts it), "
        "`untested` (nothing in the period bears on it either way; say what would "
        "test it). For a promotion, judge the change it said it would cause, not "
        "the idea. Cite evidence: commit shas and dates, and a short paraphrase "
        "of what happened. Use `git log`, `git show` and the files themselves.",
        "4. Fill the retrospective sections briefly from what the verdicts show.",
        "",
        "## What you never do",
        "",
        "- Commit, push, or stage anything. The run commits the draft after it "
        "checks it.",
        "- Change any status, disposition, `promoted_to`, trigger or other file: "
        "no insight is promoted, retired or held, nothing is closed. A verdict is "
        "a proposal until the operator rules.",
        "- Quote the transcripts. They are given so you know what the operator "
        "said; carry their meaning in your own words. The draft is checked for "
        "copied runs of words and refused if it carries one.",
    ]
    if public:
        out.append("- Name a private workspace, a person, or anything private: this "
                   "repository is public. Say \"a workspace\" and \"the operator\".")
    out += ["", "## Skeleton", "", "```markdown", skeleton(ev.repo, ev, rel), "```", "",
            f"## The record, {ev.period_start.isoformat()} to {ev.period_end.isoformat()}", "",
            f"HEAD `{ev.head[:12]}`. {ev.commit_total} commit(s) in the period"
            + (f"; the newest {len(ev.commits)} listed." if ev.commit_total > len(ev.commits) else "."),
            ""]
    out += [f"- {c}" for c in ev.commits] or ["- (none)"]
    out += ["", f"## Items ({len(ev.items)})", ""]
    for it in ev.items:
        line = f"- `{it.id}` — {it.kind}; created {it.created}; `{it.rel}`"
        if it.confidence:
            line += f"; confidence {it.confidence}"
        if it.hold:
            line += f"; held: {it.hold}"
        if it.kind == "promotion":
            line += f"; promoted to `{it.promoted_to or '?'}`"
            if it.promoted_on:
                line += f" on {it.promoted_on}"
            if it.expects:
                line += f"; states: \"{it.expects}\""
        line += (f"; named in {len(it.cited_in)} commit(s) this period: "
                 + ", ".join(it.cited_in[:5]) if it.cited_in else "; named in no commit this period")
        out.append(line)
        out.append(f"  title: {it.title}")
    out += ["", f"## The operator's words, from {len(ev.transcripts)} session transcript(s) "
            f"(of {ev.transcript_sessions_seen} in the period; read, never quote)", ""]
    if not ev.transcripts:
        out.append("(none found for this repository in the period)")
    for t in ev.transcripts:
        out.append(f"### session {t['date']}")
        out += [f"- {m}" for m in t["messages"]]
        out.append("")
    out += ["", "End by saying, in one line, how many items you gave each verdict."]
    return "\n".join(out) + "\n"


# --- the check of what came back ---------------------------------------------

def _words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9']+", text.lower())


def verbatim_spans(draft: str, source: str, n: int = SHINGLE_WORDS) -> list[str]:
    """Runs of `n` words that appear in both: the draft copied the source."""
    src = _words(source)
    if len(src) < n:
        return []
    grams = {" ".join(src[i:i + n]) for i in range(len(src) - n + 1)}
    dw = _words(draft)
    hits = []
    for i in range(len(dw) - n + 1):
        g = " ".join(dw[i:i + n])
        if g in grams and g not in hits:
            hits.append(g)
    return hits


@dataclass
class DraftCheck:
    ok: bool
    problems: list[str]
    verdicts: dict[str, str]      # item id -> verdict


def verify_draft(text: str, items: list[Item], transcript_text: str) -> DraftCheck:
    problems: list[str] = []
    meta, body, _ = parse_frontmatter(text)
    meta = meta or {}
    if str(meta.get("type")) != "retrospective":
        problems.append("the draft is not `type: retrospective`")
    if str(meta.get("status")) != "draft":
        problems.append(f"the draft's status is `{meta.get('status')}`, not `draft`")
    verdicts: dict[str, str] = {}
    for ln in (body or text).splitlines():
        m = _ROW_RE.match(ln.strip())
        if not m:
            continue
        verdict = " ".join(m.group(2).replace("*", "").split()).lower()
        verdicts[m.group(1).strip()] = verdict
    wanted = {i.id for i in items}
    missing = sorted(wanted - set(verdicts))
    if missing:
        problems.append(f"{len(missing)} item(s) carry no proposed verdict: "
                        + ", ".join(missing[:8]) + (" …" if len(missing) > 8 else ""))
    bad = sorted(k for k, v in verdicts.items() if k in wanted and v not in VERDICTS)
    if bad:
        problems.append(f"{len(bad)} verdict(s) outside {'/'.join(VERDICTS)}: "
                        + ", ".join(bad[:8]))
    spans = verbatim_spans(text, transcript_text)
    if spans:
        problems.append(f"{len(spans)} run(s) of {SHINGLE_WORDS} words copied from the "
                        f"transcripts (first: \"{spans[0][:80]}…\")")
    return DraftCheck(ok=not problems, problems=problems,
                      verdicts={k: v for k, v in verdicts.items() if k in wanted})
