"""`mdllm archive` — the outflow half of the record (archive-into-git).

A thing that is finished and that no live thing references leaves the working
tree in one `archive:` commit. Git already holds every version, so the file
is not lost: the commit that last held it is recorded in the archive register
(`things/_archive.yaml`, model.py), staged in the same change because the
pre-commit floor cannot see a commit message. The floor reads the register:
a reference to an archived id is Info, an id in neither the tree nor the
register is still an Error, and every reader that asks "is this finished?"
reads an archived id at its last status.

The rule, as the operator ruled it on 2026-12-10:

* only `things/` — never a root specification;
* only a thing that is finished — terminal by its type's vocabulary
  (`is_terminal` under the domain schema);
* only a thing that is not in force — a settled status that still governs
  (`in_force` in `_schema.yaml`, or by default a domain terminal status
  outside the universal set; `is_in_force`, model.py);
* only a thing no live thing references by any structural field — live is
  non-terminal or in force, so a held procedure keeps the form it cites.

A link does not bring a record back. `--restore <id>` is the deliberate
return: the file from its pin, the row removed, both staged.

Four refusals the rule's words leave to mechanism, each because removing the
file would silence something the floor or another workspace still reads:

* a reserved operative type (specification, guide, manifesto, skill, prompt,
  workflow-definition, index, continuity-brief) — read by name, not by edge;
* a thing on the served face (`exposed: true`) — a consumer may rest on it;
* a thing that declares `triggers` — a dated obligation on a settled carrier
  is surfaced, never dropped (triggers.py);
* a conflict whose parties carry a `contradicts` link — validate requires the
  conflict listing both parties to be in the tree.

`--apply` deletes, writes the rows, rebuilds the deployed derived indexes and
stages all of it; the caller commits with an `archive:` subject. The
reckoning's close applies it as part of its mechanical band (reckon.py).
"""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from . import clock
from .model import (ARCHIVE_REGISTER, ArchivedThing, Corpus, Thing, is_in_force,
                    is_terminal, render_archive_register, scan)
from .structural_refs import iter_structural_references

# Reserved types whose settled state is in force and read by name — never
# archived whatever their status (a `stable` skill is operative, not done).
OPERATIVE_TYPES = frozenset({
    "specification", "guide", "manifesto", "skill", "prompt",
    "workflow-definition", "index", "continuity-brief"})


@dataclass(frozen=True)
class Candidate:
    thing: Thing
    rel: str  # corpus-relative POSIX path

    @property
    def id(self) -> str:
        return str(self.thing.id)


@dataclass(frozen=True)
class Refusal:
    thing_id: str
    reason: str


def _rel(corpus: Corpus, t: Thing) -> str | None:
    try:
        return t.path.resolve().relative_to(corpus.root.resolve()).as_posix()
    except ValueError:
        return None


def _git(root: Path, *args: str, stdin: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=root, input=stdin,
                          capture_output=True, text=True, encoding="utf-8",
                          errors="replace")


def live_referrers(corpus: Corpus) -> dict[str, set[str]]:
    """{target id: ids of live things referencing it, any field}.

    Live means non-terminal OR in force (`is_in_force`): a held procedure
    keeps the form it cites, because it still governs."""
    out: dict[str, set[str]] = {}
    for t in corpus.things:
        if not t.id:
            continue
        if is_terminal(corpus.schema, t.meta) and not is_in_force(t.meta, schema=corpus.schema):
            continue
        for ref in iter_structural_references(t.meta):
            out.setdefault(ref.target, set()).add(t.id)
    return out


def _contradiction_pairs(corpus: Corpus) -> set[frozenset[str]]:
    pairs: set[frozenset[str]] = set()
    for t in corpus.things:
        if not t.id or str(t.meta.get("type")) == "conflict":
            continue
        for e in t.meta.get("linked_things") or []:
            if isinstance(e, dict) and e.get("relation") == "contradicts" \
                    and isinstance(e.get("id"), str):
                pairs.add(frozenset({t.id, e["id"]}))
    return pairs


def candidates(corpus: Corpus) -> tuple[list[Candidate], list[Refusal]]:
    """What the rule archives, and the finished things it holds back and why.

    Refusals name only finished things in `things/` — a live thing is not a
    candidate and is not listed."""
    live_in = live_referrers(corpus)
    pairs = _contradiction_pairs(corpus)
    out: list[Candidate] = []
    held: list[Refusal] = []
    for t in sorted(corpus.things, key=lambda x: x.id or ""):
        rel = _rel(corpus, t)
        if not t.id or rel is None:
            continue
        parts = PurePosixPath(rel).parts
        if len(parts) < 2 or parts[0] != "things" or parts[1] == "_index":
            continue
        if not is_terminal(corpus.schema, t.meta):
            continue
        typ = str(t.meta.get("type"))
        if typ in OPERATIVE_TYPES:
            continue  # in force by type, not finished: never a candidate
        if is_in_force(t.meta, schema=corpus.schema):
            held.append(Refusal(t.id, f"in force (`{t.meta.get('status')}` for "
                                      f"type `{typ}`)"))
            continue
        if t.meta.get("exposed") is True:
            held.append(Refusal(t.id, "on the served face (`exposed: true`)"))
            continue
        if t.meta.get("triggers"):
            held.append(Refusal(t.id, "declares `triggers`"))
            continue
        referrers = live_in.get(t.id)
        if referrers:
            shown = ", ".join(f"`{r}`" for r in sorted(referrers)[:3])
            more = f" and {len(referrers) - 3} more" if len(referrers) > 3 else ""
            held.append(Refusal(t.id, f"referenced by live {shown}{more}"))
            continue
        if typ == "conflict":
            parties = {str(p) for p in (t.meta.get("parties") or [])}
            if any(pair <= parties for pair in pairs):
                held.append(Refusal(t.id, "its parties carry a `contradicts` link"))
                continue
        out.append(Candidate(t, rel))
    return out, held


def _dirty(root: Path, rels: list[str]) -> set[str] | None:
    """Paths whose worktree or index bytes differ from HEAD, or are untracked:
    their latest content is not in git yet, so archiving would lose it. None
    when git cannot say — every caller then treats everything as dirty."""
    if not rels:
        return set()
    r = _git(root, "status", "--porcelain=v1", "-z", "--untracked-files=all",
             "--", *rels)
    if r.returncode != 0:
        return None
    dirty: set[str] = set()
    for entry in (r.stdout or "").split("\0"):
        if len(entry) > 3:
            dirty.add(entry[3:].replace("\\", "/"))
    top = _git(root, "rev-parse", "--show-prefix")
    prefix = (top.stdout or "").strip() if top.returncode == 0 else ""
    return {d[len(prefix):] if prefix and d.startswith(prefix) else d
            for d in dirty}


def committed_candidates(root: Path, corpus: Corpus) -> list[Candidate]:
    """The candidates whose finished state is already committed — what the
    reckoning's mechanical band archives. A thing finished in the delta in
    hand is left for the next close: archiving pins HEAD, which does not yet
    hold that state, and a `session-end:` commit carrying the disposition
    must not be refused for an archive it makes possible. The same holds for
    a referrer: a thing whose last live referrer was settled in the delta in
    hand waits until that settlement is committed too."""
    found, _ = candidates(corpus)
    if not found:
        return []
    dirty = _dirty(Path(root).resolve(), ["things"])
    if dirty is None:
        return []  # git cannot say what is committed: archive nothing
    referrers: dict[str, set[str]] = {}
    for t in corpus.things:
        rel = _rel(corpus, t)
        if not t.id or rel is None or rel not in dirty:
            continue
        for ref in iter_structural_references(t.meta):
            referrers.setdefault(ref.target, set()).add(rel)
    return [c for c in found if c.rel not in dirty and c.id not in referrers]


def _deployed_signals(root: Path) -> list[str]:
    from .indexes import INDEX_FILES
    idx = root / "things" / "_index"
    return [s for s, name in INDEX_FILES.items() if (idx / name).is_file()]


def _rebuild_and_stage(root: Path) -> list[str]:
    from .indexes import INDEX_FILES, rebuild_indexes
    signals = _deployed_signals(root)
    if not signals:
        return []
    rebuild_indexes(root, signals)
    paths = [f"things/_index/{INDEX_FILES[s]}" for s in signals]
    _git(root, "add", "--", *paths)
    return paths


def _write_register(root: Path, rows: dict[str, ArchivedThing]) -> None:
    path = root / Path(*ARCHIVE_REGISTER.parts)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_archive_register(rows.values()), encoding="utf-8",
                    newline="\n")


def apply(root: Path, corpus: Corpus, chosen: list[Candidate],
          today: str | None = None) -> tuple[list[ArchivedThing], list[Refusal]]:
    """Archive ``chosen``: pin HEAD, remove the files, write the rows, rebuild
    the deployed indexes, stage everything. Returns (archived, skipped)."""
    root = Path(root).resolve()
    head = _git(root, "rev-parse", "--verify", "HEAD^{commit}")
    if head.returncode != 0:
        raise RuntimeError("no commit to archive from: commit the things first")
    sha = head.stdout.strip().lower()
    dirty = _dirty(root, [c.rel for c in chosen])
    if dirty is None:
        dirty = {c.rel for c in chosen}
    skipped = [Refusal(c.id, "has changes not yet committed — commit it first")
               for c in chosen if c.rel in dirty]
    ready = [c for c in chosen if c.rel not in dirty]
    if not ready:
        return [], skipped
    day = today or clock.today().isoformat()
    rows = dict(corpus.archived)
    added: list[ArchivedThing] = []
    for c in ready:
        row = ArchivedThing(id=c.id, type=str(c.thing.meta.get("type")),
                            status=str(c.thing.meta.get("status")), path=c.rel,
                            archived_from=sha, archived=day)
        rows[c.id] = row
        added.append(row)
    removed = _git(root, "rm", "-q", "--", *[c.rel for c in ready])
    if removed.returncode != 0:
        raise RuntimeError(f"git rm failed: {removed.stderr.strip()}")
    _write_register(root, rows)
    _git(root, "add", "--", ARCHIVE_REGISTER.as_posix())
    _rebuild_and_stage(root)
    return added, skipped


def restore(root: Path, corpus: Corpus, thing_id: str) -> ArchivedThing:
    """The deliberate return: the file from its pin, its row removed, both
    staged (and the deployed indexes rebuilt). Raises ValueError when the id
    cannot be restored."""
    root = Path(root).resolve()
    row = corpus.archived.get(thing_id)
    if row is None:
        live = corpus.by_id().get(thing_id)
        raise ValueError(f"`{thing_id}` is live in the tree, not archived" if live
                         else f"`{thing_id}` is not in the archive register")
    target = root / Path(*PurePosixPath(row.path).parts)
    if target.exists():
        raise ValueError(f"`{row.path}` already exists — restoring would overwrite it")
    # `checkout <pin> -- <path>` writes the file through the clone's own
    # checkout filters (line endings) and stages it, as any checkout would.
    shown = _git(root, "checkout", row.archived_from, "--", row.path)
    if shown.returncode != 0:
        raise ValueError(f"git holds no `{row.path}` at {row.archived_from[:12]} "
                         f"— the register row is wrong; validate names it")
    rows = {k: v for k, v in corpus.archived.items() if k != thing_id}
    _write_register(root, rows)
    _git(root, "add", "--", row.path, ARCHIVE_REGISTER.as_posix())
    _rebuild_and_stage(root)
    return row


ARCHIVE_WINDOW_DAYS = 30  # the baseline for a domain that has never written a retrospective


def archive_baseline(corpus: Corpus):
    """(date, why) the session-start digest's archived line counts from: the
    newest retrospective's period end, else a fixed window. It was the cue
    sweep's baseline until that sweep was retired (cue-at-creation); the
    archived line is its only reader now, with no change in behaviour."""
    import datetime as dt
    from .model import ISO_RE
    newest = None
    for t in corpus.things:
        if str(t.meta.get("type")) != "retrospective":
            continue
        for fld in ("period_end", "created"):
            v = t.meta.get(fld)
            if isinstance(v, dt.datetime):
                v = v.date()
            elif isinstance(v, str) and ISO_RE.match(v):
                v = dt.date.fromisoformat(v[:10])
            if isinstance(v, dt.date):
                newest = max(newest, v) if newest else v
                break
    if newest is not None:
        return newest, "the newest retrospective"
    return (clock.today() - dt.timedelta(days=ARCHIVE_WINDOW_DAYS),
            f"{ARCHIVE_WINDOW_DAYS} days — no retrospective yet")


def archived_since(corpus: Corpus, since) -> list[ArchivedThing]:
    """Register rows applied on or after ``since`` (a date), newest first —
    the session-start digest's archived line reads this."""
    day = since.isoformat()
    return sorted((r for r in corpus.archived.values() if r.archived >= day),
                  key=lambda r: (r.archived, r.id), reverse=True)


def cmd_archive(args) -> int:
    """List the candidates (default); `--apply` archives them (or `--id`
    ones), `--restore <id>` brings one back. Exit 0; 2 on a refusal."""
    root = Path(args.path).resolve()
    corpus, _ = scan(root)
    restore_id = getattr(args, "restore", None)
    if restore_id:
        try:
            row = restore(root, corpus, restore_id)
        except ValueError as exc:
            print(f"mdllm: archive --restore: {exc}")
            return 2
        print(f"restored: `{row.id}` → {row.path} from {row.archived_from[:12]}; "
              "its register row is removed and both are staged — commit as "
              f"`restore: {row.id} — <what relies on it>`")
        return 0

    found, held = candidates(corpus)
    only = list(getattr(args, "id", None) or [])
    if only:
        by = {c.id: c for c in found}
        why = {r.thing_id: r.reason for r in held}
        missing = [i for i in only if i not in by]
        for i in missing:
            reason = (why.get(i) or ("already archived" if i in corpus.archived
                                     else "not a finished thing in `things/`"))
            print(f"mdllm: archive: `{i}` is not a candidate — {reason}")
        if missing:
            return 2
        found = [by[i] for i in only]

    if not getattr(args, "apply", False):
        print(f"## Archive candidates — {root}")
        print(f"- **{len(found)} finished thing(s) no live thing references** "
              f"— `mdllm archive . --apply` removes them in one `archive:` "
              f"commit; git keeps each at the commit that last held it:")
        for c in found:
            print(f"    - `{c.id}` ({c.thing.meta.get('type')}, "
                  f"{c.thing.meta.get('status')}) — {c.rel}")
        if held:
            print(f"- **Held ({len(held)}):** finished, but kept in the tree:")
            for r in held:
                print(f"    - `{r.thing_id}` — {r.reason}")
        print(f"- **Archived so far:** {len(corpus.archived)} "
              f"(`{ARCHIVE_REGISTER.as_posix()}`)")
        return 0

    try:
        added, skipped = apply(root, corpus, found)
    except RuntimeError as exc:
        print(f"mdllm: archive --apply: {exc}")
        return 2
    print(f"- **Archived ({len(added)}):** removed from the tree, a register row "
          "each, staged with the rebuilt indexes — commit it as "
          f"`archive: {len(added)} finished thing(s) into git — …`:")
    for row in added:
        print(f"    - `{row.id}` ({row.type}, {row.status}) — held at "
              f"{row.archived_from[:12]}")
    for r in skipped:
        print(f"    - skipped `{r.thing_id}` — {r.reason}")
    if not added and not skipped:
        print("    - nothing to archive")
    return 0
