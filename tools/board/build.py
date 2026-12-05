#!/usr/bin/env python3
"""The board builder: one self-contained HTML work board, derived from records.

A board is a derived view (board-skill plan). Every run regenerates it from
the repositories named on the command line; moving a card means changing a
record's status, never editing the board. The builder reads, it never
writes into any repository's worktree or history and never publishes: it
writes exactly one file, ``--out`` (default ``<git-dir>/mdllm/board.html``
of ``--root``). Publishing the page is the calling seat's job; the seat
keeps only the published address, in its clone-local git config
(``--record-address``; ``mdllm.board.slug`` / ``mdllm.board.url``).

Scope is a parameter: ``--root`` (default: the working directory) plus any
number of ``--include`` repositories. Nothing about a particular workspace
lives here.

Every input is derived, none is copied in by hand:

* today        -- ``markdownllm.clock.today()`` (``MDLLM_TODAY`` pins it)
* triggers     -- the floor's own ``triggers.evaluate_results`` per repository
* cue owed     -- the floor's own ``touchpoints.cues_report`` per repository
* runs         -- explicit ``workflow-run`` things and carrier-bound things
                  (the floor's ``workflows.carrier_types`` / ``stage_of``)
* records      -- ``markdownllm.model.scan`` per repository
* last touched -- ``git log --name-only`` over ``things``
* publication  -- files changed in ``<upstream>..HEAD`` per repository

Run it with an interpreter that can ``import yaml`` (the floor's route:
``sh tools/mdllm.sh`` picks one; the repository ``.venv`` is one):

    python tools/board/build.py --root . --out /tmp/board.html

or through the floor's own launch route, which carries the same arguments:

    sh tools/mdllm.sh board --root . [--include ../other-repo]
"""

from __future__ import annotations

import argparse
import collections
import datetime as dt
import html
import json
import re
import subprocess
import sys
from pathlib import Path

_TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_TOOLS))

try:
    import yaml  # noqa: F401
except ImportError:  # pragma: no cover - environment guard
    sys.exit("board: this interpreter cannot import yaml. Run it with the "
             "interpreter the floor selects (sh tools/mdllm.sh resolves one; "
             "the repository .venv is one).")

from markdownllm.clock import today as floor_today  # noqa: E402
from markdownllm.model import is_terminal, scan  # noqa: E402
from markdownllm.touchpoints import cues_report  # noqa: E402
from markdownllm.triggers import TriggerOutcome, evaluate_results  # noqa: E402
from markdownllm.workflows import carrier_types, stage_of  # noqa: E402

TEMPLATE = Path(__file__).resolve().with_name("board.tpl.html")
WORK_TYPES = {"plan", "workflow-run", "ticket", "cue", "conflict"}
TERMINAL = {"completed", "cancelled", "closed", "resolved", "answered",
            "abandoned"}
DOING_DAYS = 21
DONE_DAYS = 7
_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


def git(repo: Path, *args: str) -> str:
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True,
                       text=True, encoding="utf-8")
    return r.stdout.strip() if r.returncode == 0 else ""


def publication(repo: Path) -> dict:
    """Head, branch, remote ref and the files committed but not yet there."""
    head = git(repo, "rev-parse", "--short", "HEAD")
    branch = git(repo, "rev-parse", "--abbrev-ref", "HEAD")
    ref = git(repo, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
    if not ref and branch and git(repo, "rev-parse", "--verify", "-q",
                                  f"origin/{branch}"):
        ref = f"origin/{branch}"
    if not ref:
        return {"head": head, "branch": branch, "ref": "", "ahead": 0,
                "local": set()}
    ahead = int(git(repo, "rev-list", "--count", f"{ref}..HEAD") or 0)
    local = {ln for ln in git(repo, "log", f"{ref}..HEAD", "--name-only",
                              "--format=").splitlines() if ln}
    return {"head": head, "branch": branch, "ref": ref, "ahead": ahead,
            "local": local}


def touch_map(repo: Path) -> dict[str, str]:
    out = git(repo, "log", "--name-only", "--format=@@%cs", "--", "things")
    touched: dict[str, str] = {}
    cur = ""
    for ln in out.splitlines():
        if ln.startswith("@@"):
            cur = ln[2:]
        elif ln.strip() and ln.strip() not in touched:
            touched[ln.strip()] = cur
    return touched


def trigger_dates(repo: Path, today: dt.date):
    """(fired, upcoming, counts): thing id -> ISO date, from the floor's own
    evaluation. A fired time trigger carries the date its condition names."""
    fired: dict[str, str] = {}
    upcoming: dict[str, str] = {}
    for r in evaluate_results(repo):
        if r.thing_id.startswith("_"):
            continue
        if r.outcome is TriggerOutcome.FIRED:
            m = _DATE.search(r.condition) if isinstance(r.condition, str) else None
            day = m.group(0) if m else today.isoformat()
            if r.thing_id not in fired or day < fired[r.thing_id]:
                fired[r.thing_id] = day
        elif (r.outcome is TriggerOutcome.NOT_FIRED and r.timing == "upcoming"
              and r.days_until is not None):
            day = (today + dt.timedelta(days=r.days_until)).isoformat()
            if r.thing_id not in upcoming or day < upcoming[r.thing_id]:
                upcoming[r.thing_id] = day
    return fired, upcoming


def cue_owed(repo: Path, corpus) -> tuple[set[str], int]:
    """Subjects changed with no cue raised, and the count of open cues."""
    try:
        rep = cues_report(repo, corpus)
    except Exception:
        return set(), 0
    return {u["subject"] for u in rep["unraised"]}, len(rep["open"])


def phase_counts(body: str) -> str:
    phs = re.findall(r"^- \[([ xX])\] \*\*Phase", body, re.M)
    ph = f"{sum(x != ' ' for x in phs)}/{len(phs)}" if phs else ""
    secs = re.split(r"^### Phase\s+(\d+)", body, flags=re.M)
    items = []
    for k in range(1, len(secs) - 1, 2):
        bx = re.findall(r"^- \[([ xX])\]", secs[k + 1], re.M)
        if bx:
            items.append(f"P{secs[k]} {sum(x != ' ' for x in bx)}/{len(bx)}")
    return " · ".join(items) if items else ph


def lane(t: str, s: str, fired: bool, age: int | None) -> str:
    """First matching rule wins (terminal statuses are handled by the caller)."""
    if t == "ticket":
        return "waiting"
    if t in ("cue", "conflict"):
        return "decide"
    if fired:
        return "review"
    if s == "blocked":
        return "waiting"
    if s == "paused":
        return "paused"
    if s in ("in-progress", "active"):
        return "doing" if age is not None and age <= DOING_DAYS else "stalled"
    return "backlog"


def stage_label(t: str, s: str, meta: dict, bound: dict) -> str:
    """Explicit run: its cursor. Carrier-bound thing: its status as the
    definition's stage (through `map` when present)."""
    if t == "workflow-run":
        return str(meta.get("current_stage") or "")
    if t in bound:
        return stage_of(bound[t], s) or s
    return ""


def read_repo(repo: Path, label: str, today: dt.date) -> dict:
    pub = publication(repo)
    touched = touch_map(repo)
    fired, upcoming = trigger_dates(repo, today)
    corpus, _ = scan(repo)
    owed, open_cues = cue_owed(repo, corpus)
    # Carrier binding (workflow-state.md): every thing of a definition's
    # carrier type is a run of it, and its status (through `map`) is its stage.
    bound: dict[str, dict] = {}
    for th in corpus.things:
        if str(th.meta.get("type")) == "workflow-definition":
            for ct in carrier_types(th.meta):
                bound.setdefault(ct, th.meta)
    cards = []
    for th in corpus.things:
        meta = th.meta
        t, s = str(meta.get("type")), str(meta.get("status"))
        try:
            rel = th.path.resolve().relative_to(repo).as_posix()
        except ValueError:
            continue
        if (t not in WORK_TYPES and t not in bound) or not rel.startswith("things/") or "/imports/" in rel:
            continue
        i = str(meta.get("id"))
        stamp = touched.get(rel) or str(meta.get("created") or "")
        try:
            age = (today - dt.date.fromisoformat(stamp[:10])).days
        except ValueError:
            age = None
        is_local = rel in pub["local"]
        if s in TERMINAL or (t in bound and is_terminal(corpus.schema, meta)):
            if not (is_local or (age is not None and age <= DONE_DAYS)):
                continue
            col = "done"
        else:
            col = lane(t, s, i in fired, age)
        title = next((ln[2:].strip() for ln in th.body.splitlines()
                      if ln.startswith("# ")), i)
        cards.append({
            "c": col, "id": i, "t": html.escape(t), "s": html.escape(s),
            "p": html.escape(str(meta.get("priority") or "")),
            "ti": str(title)[:150], "age": age, "path": rel,
            "fired": fired.get(i, ""), "soon": upcoming.get(i, ""),
            "cue": i in owed, "local": is_local, "ph": phase_counts(th.body),
            "stage": html.escape(stage_label(t, s, meta, bound)),
            "ready": meta.get("agent_ready") is True,
            "repo": "",
        })
    return {"label": label, "pub": pub, "cards": cards, "fired": fired,
            "upcoming": upcoming, "owed": len(owed), "open_cues": open_cues}


def health_tile(light: str, key: str, text: str) -> str:
    return (f'  <div class="h"><span class="k"><span class="light" '
            f'style="background:var({light})"></span>{html.escape(key)}</span>'
            f'<span class="v">{text}</span></div>')


def build(roots: list[Path], title: str, today: dt.date) -> tuple[str, list[dict]]:
    repos = [read_repo(r, r.name, today) for r in roots]
    cards = []
    for rp in repos:
        for c in rp["cards"]:
            c["repo"] = html.escape(rp["label"]) if len(repos) > 1 else ""
            cards.append(c)
    tiles = []
    for rp in repos:
        p = rp["pub"]
        name = f"Repository {rp['label']}" if len(repos) > 1 else "Repository"
        if not p["ref"]:
            tiles.append(health_tile("--med", name,
                f"No remote ref for <code>{html.escape(p['branch'])}</code> "
                f"at <code>{p['head']}</code>; publication cannot be read."))
        elif p["ahead"]:
            tiles.append(health_tile("--high", name,
                f"{p['ahead']} commit(s) ahead of {html.escape(p['ref'])} at "
                f"<code>{p['head']}</code>: committed locally, not yet published."))
        else:
            tiles.append(health_tile("--ok", name,
                f"In sync with {html.escape(p['ref'])} at <code>{p['head']}</code>. "
                f"Nothing unpublished."))
    nf = sum(len(r["fired"]) for r in repos)
    nu = sum(len(r["upcoming"]) for r in repos)
    tiles.append(health_tile("--high" if nf else "--ok", "Triggers",
        f"{nf} record(s) with a fired trigger; {nu} more within 30 days "
        f"(<code>mdllm triggers .</code>)."))
    owed = sum(r["owed"] for r in repos)
    opened = sum(r["open_cues"] for r in repos)
    tiles.append(health_tile("--high" if owed or opened else "--ok",
        "Reconciliation cues",
        f"{owed} record(s) changed with no cue raised; {opened} raised and "
        f"unanswered (<code>mdllm cues .</code>)."))
    runs = sum(1 for c in cards if c["stage"] and c["c"] != "done")
    tiles.append(health_tile("--ok", "Workflow runs",
        f"{runs} active run(s), each shown at its current stage."))
    heads = ", ".join(f"{html.escape(r['label'])} <code>{r['pub']['head']}</code>"
                      for r in repos)
    sub = (f"Open work read from local HEAD ({heads}) on {today.isoformat()}: "
           f"plans, runs, tickets, open cues and conflicts. Lanes come from "
           f"status, fired review triggers and the last commit that touched "
           f"each record.")
    soon = sorted((d, i) for r in repos for i, d in r["upcoming"].items()
                  if 0 <= (dt.date.fromisoformat(d) - today).days <= 7)
    up = (" Upcoming within 7 days: " + ", ".join(
        f"<code>{html.escape(i)}</code> ({d})" for d, i in soon) + "."
          if soon else "")
    foot = ('Click a card to see its id and file path. "Cue owed" means the '
            'record changed with no reconciliation cue raised. "Agent-ready" '
            'is read from the owning record and never stored here.' + up)
    data = json.dumps(cards, ensure_ascii=False).replace("</", "<\\/")
    page = TEMPLATE.read_text(encoding="utf-8")
    for key, val in (("__TITLE__", html.escape(title)), ("__SUB__", sub),
                     ("__HEALTH__", "\n".join(tiles)), ("__FOOTER__", foot)):
        page = page.replace(key, val)
    page = page.replace("__DATA__", data)  # last: data may hold marker text
    return page, cards


# --- the seat's address (board-skill Phase 3) ------------------------------
# A seat stores where its board is published, never the board. The address is
# clone-local git config beside the seat itself (`mdllm.seat.*`, seat.py):
# it is per seat, not per repository history, so it never enters a commit,
# never reaches a remote, and a public repository's seats keep their private
# board addresses private. Nothing here publishes; publication is the
# harness's act (templates/commands/board.md).

ADDRESS_KEYS = ("mdllm.board.slug", "mdllm.board.url")
_SLUG = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:-]{0,199}")


def default_out(repo: Path) -> Path | None:
    """Inside the git dir: per clone, never in the worktree, never tracked."""
    gd = git(repo, "rev-parse", "--absolute-git-dir")
    return (Path(gd) / "mdllm" / "board.html").resolve() if gd else None


def read_address(repo: Path) -> dict[str, str]:
    out = {}
    for key in ADDRESS_KEYS:
        out[key.rsplit(".", 1)[1]] = git(repo, "config", "--local", "--get", key)
    return out


def address_line(repo: Path) -> str:
    a = read_address(repo)
    if not a["slug"] and not a["url"]:
        return ("board-address: none (publish the file, then record it: "
                "mdllm board --record-address <slug> [--url <url>])")
    return f"board-address: slug={a['slug'] or '-'} url={a['url'] or '-'}"


def record_address(repo: Path, slug: str, url: str | None) -> int:
    if not _SLUG.fullmatch(slug):
        print(f"board: refused slug {slug!r}: one token of letters, digits "
              "and . _ : - (an artifact id)", file=sys.stderr)
        return 2
    if url is not None and (not url.startswith(("https://", "http://"))
                            or any(c.isspace() for c in url)):
        print(f"board: refused url {url!r}: an http(s) address with no spaces",
              file=sys.stderr)
        return 2
    pairs = [("mdllm.board.slug", slug)]
    if url is not None:
        pairs.append(("mdllm.board.url", url))
    for key, val in pairs:
        r = subprocess.run(["git", "-C", str(repo), "config", "--local", key,
                            val], capture_output=True, text=True,
                           encoding="utf-8")
        if r.returncode != 0:
            print(f"board: could not set {key}: {r.stderr.strip()}",
                  file=sys.stderr)
            return 2
    print(address_line(repo))
    return 0


def add_arguments(ap: argparse.ArgumentParser) -> None:
    """The one argument surface, shared by this script and `mdllm board`."""
    ap.add_argument("--root", default=".",
                    help="the seat's own repository (default: cwd); its local "
                         "git config holds the board's address")
    ap.add_argument("--include", action="append", default=[], metavar="PATH",
                    help="another repository the seat covers; repeatable")
    ap.add_argument("--out", default=None,
                    help="HTML file to write (default: <git-dir>/mdllm/"
                         "board.html of --root, outside the worktree)")
    ap.add_argument("--title", default="Work Board")
    ap.add_argument("--cards", action="store_true",
                    help="also list every card, one per line")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--address", action="store_true",
                      help="print the stored board address and build nothing")
    mode.add_argument("--record-address", metavar="SLUG",
                      help="store the published board's id in --root's local "
                           "git config (mdllm.board.slug) and build nothing")
    ap.add_argument("--url", help="with --record-address: also store the "
                                  "board's URL (mdllm.board.url)")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    add_arguments(ap)
    return run(ap.parse_args(argv))


def run(args: argparse.Namespace) -> int:
    seat = git(Path(args.root), "rev-parse", "--show-toplevel")
    if not seat:
        print(f"board: {args.root} is not inside a git repository",
              file=sys.stderr)
        return 2
    seat_root = Path(seat).resolve()
    if args.url is not None and args.record_address is None:
        print("board: --url is recorded only with --record-address",
              file=sys.stderr)
        return 2
    if args.record_address is not None:
        return record_address(seat_root, args.record_address, args.url)
    if args.address:
        print(address_line(seat_root))
        return 0
    roots = []
    for p in [args.root, *args.include]:
        top = git(Path(p), "rev-parse", "--show-toplevel")
        if not top:
            print(f"board: {p} is not inside a git repository", file=sys.stderr)
            return 2
        r = Path(top).resolve()
        if r not in roots:
            roots.append(r)
    today = floor_today()
    page, cards = build(roots, args.title, today)
    out = Path(args.out).resolve() if args.out else default_out(seat_root)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8", newline="\n")
    counts = collections.Counter(c["c"] for c in cards)
    print(f"board: {len(cards)} cards, {today.isoformat()}: "
          + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    if args.cards:
        for c in sorted(cards, key=lambda c: (c["c"], c["id"])):
            print(c["c"], c["t"], c["s"], c["p"], c["id"], c["age"])
    print(f"board-file: {out}")
    print(address_line(seat_root))
    return 0


if __name__ == "__main__":
    sys.exit(main())
