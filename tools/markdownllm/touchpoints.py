"""The Assimilate beat (change-reconciliation.md) as a floor affordance.

Inbound set for one thing: declared edges, structural pointers, provenance
pins, plus the literal-reference grep tier. Human-invoked, never hooked.

`candidates` is the companion the deep dive of 2026-08-04 added
(`inflection-candidates-are-computable`): the cue VERDICT stays human and
`touchpoints` stays invoked-never-hooked — but the cue QUESTION is a
mechanical predicate. Additions, deletions, and renames receive their own
truthful duplicate/contradiction/removal/path questions in one advisory line
each; never blocks, never scores, never runs the pass. A modification's
question is the gate's (`cues --staged`): a claim moved in a definition
surface, or a thing closed under live work — the single point a cue is made
(cue-at-creation-2026-12-12).
"""

from __future__ import annotations

import datetime as dt
import os
import re
import subprocess
from pathlib import Path

from . import clock
from .model import ISO_RE, load_schema, scan
from .repository_view import RepositoryView, RepositoryViewError
from .structural_refs import iter_structural_references


def cmd_touchpoints(args) -> int:
    """The Assimilate beat (change-reconciliation.md) as a floor affordance.

    Given a thing id, report the COMPLETE declared inbound set — every
    `linked_things` edge, the singular structural pointers (`parent`,
    `definition`), and provenance pins (`informed_by`) that point AT it — plus
    the literal textual references a corpus grep reaches. One read answers "what
    did I just put at risk?" instead of a remembered three-step stitch.

    Two deliberate properties:
    (1) Human-invoked, never wired into the pre-commit hook. The Cue stays the
        driver's ("The Driver Names The Inflection"); this makes the blast
        radius impossible to not see, it does not decide a change is
        consequential or initiate the pass.
    (2) Computed fresh from the live corpus, not from the committed
        `relationships`/`provenance` indexes (which can drift) — assimilation
        must be complete AND current.
    The conceptual residue (a thing that reasons about the target without
    naming it) is the irreducible human walk; no mechanical pass reaches it."""
    root = Path(args.path).resolve()
    target = args.id
    corpus, _ = scan(root)
    if target not in corpus.by_id():
        print(f"mdllm: no thing with id `{target}` in {root}")
        return 1

    declared: list[str] = []
    declared_srcs: set[str] = set()
    for t in corpus.things:
        src = t.id or t.path.name
        if src == target:
            continue
        hits: list[str] = []
        for ref in iter_structural_references(t.meta, reverse_only=True):
            if ref.target != target:
                continue
            if ref.field == "linked_things":
                hits.append(f"(linked_things) relation `{ref.relation}`")
            elif ref.field == "informed_by":
                hits.append(f"(provenance) informed_by @{ref.commit or '?'}")
            else:
                hits.append(f"(structural) via `{ref.field}`")
        if hits:
            declared_srcs.add(src)
            for h in hits:
                declared.append(f"{src} -> {target}  {h}")

    literal: list[str] = []
    for t in corpus.things:
        src = t.id or t.path.name
        if src == target or src in declared_srcs:
            continue
        if target in t.body:
            literal.append(src)

    print(f"## Touch points of `{target}` — {root}")
    print(f"({len(declared)} declared edge(s), {len(literal)} literal reference(s))\n")
    print("### Declared edges — the floor guarantees this set is complete")
    for d in sorted(declared) or ["- (none declares an edge to this thing)"]:
        print(d if d.startswith("- ") else f"- {d}")
    print("\n### Literal references — the id appears in another body (grep tier)")
    for src in sorted(literal):
        print(f"- {src}")
    if not literal:
        print("- (none)")
    print("\n### Conceptual residue — the human walk")
    print(f"Walk the set above: does each still hold given the change? Then ask "
          f"what reasons about `{target}` WITHOUT naming it — no mechanical pass "
          f"reaches that tier (change-reconciliation.md -> Walking the Dark Region).")
    if not declared and not literal:
        print(f"\nNothing points at `{target}`: a leaf or fresh thing carries no "
              f"consistency risk (change-reconciliation.md -> the premise).")
    return 0


# Types whose entire function is to be reasoned from — the gate's rule 1 asks
# of them when a claim moves. Data things are asked only when they close under
# live work (rule 2); the fan-in path retired with the sweep (cue-at-creation).
# `insight` and `decision` joined at v3.26.1: both meet this set's own
# criterion (an insight exists only to be reasoned from; a decision is
# reasoned-from the moment anything cites it), and the operator felt the
# gap live — porch-bound insights modified with no cue (substrate-currency-sweep).
DEFINITION_SURFACE_TYPES = {"specification", "skill", "guide", "manifesto",
                            "prompt", "workflow-definition", "insight",
                            "decision"}
def _parse_name_status_z(raw: bytes) -> list[tuple[str, str | None, str]]:
    """Parse ``git diff --name-status -z`` without a line/text boundary.

    With ``-z`` Git emits ``status NUL path NUL`` (and two paths for a
    rename/copy).  Paths may themselves contain tabs or newlines, so neither
    ``splitlines`` nor tab splitting is a valid parser.  Decode with
    ``surrogateescape`` so even non-UTF-8 Git path bytes round-trip through the
    local filesystem boundary rather than being replaced.
    """
    fields = raw.split(b"\0")
    if fields and fields[-1] == b"":
        fields.pop()
    changes: list[tuple[str, str | None, str]] = []
    cursor = 0
    while cursor < len(fields):
        try:
            status_text = fields[cursor].decode("ascii")
        except UnicodeDecodeError:
            break
        cursor += 1
        if not status_text:
            continue
        state = status_text[0]
        path_count = 2 if state in {"R", "C"} else 1
        if cursor + path_count > len(fields):
            break
        paths = [field.decode("utf-8", errors="surrogateescape")
                 for field in fields[cursor:cursor + path_count]]
        cursor += path_count
        if state == "R":
            old_rel, rel = paths
            if old_rel.endswith(".md") or rel.endswith(".md"):
                changes.append((state, old_rel, rel))
        elif state in {"A", "M", "D"}:
            rel = paths[0]
            if rel.endswith(".md"):
                changes.append((state, rel if state == "D" else None, rel))
    return changes


def cmd_candidates(args) -> int:
    """Advisory, exit 0 always: classify every staged Markdown state.

    Additions ask about duplicate ownership/latent contradiction; deletions
    ask where their dependants go; renames ask about path and identity.
    A modification's question is the gate's (`cues --staged`, rule 1 and
    rule 2), not this advisory's.  Exposure is named independently because
    add/change/delete all alter the served face.
    """
    root = Path(args.path).resolve()
    try:
        r = subprocess.run(
            ["git", "diff", "--cached", "--name-status", "-z", "-M"],
            cwd=root, capture_output=True, timeout=20)
    except Exception:
        return 0
    if r.returncode != 0:
        return 0
    changes = _parse_name_status_z(r.stdout)
    if not changes:
        return 0

    mode = getattr(args, "view", "worktree")
    try:
        view = (RepositoryView.index(root) if mode == "index"
                else RepositoryView.worktree(root))
    except RepositoryViewError:
        return 0  # advisory only; validation reports an unavailable index
    corpus, _ = scan(root, view)
    by_path = {t.path.resolve(): t for t in corpus.things}
    prior_by_path = {}
    if any(state in {"M", "D", "R"} for state, _, _ in changes):
        try:
            prior, _ = scan(root, RepositoryView.commit(root))
            prior_by_path = {t.path.resolve(): t for t in prior.things}
        except RepositoryViewError:
            pass  # unborn/no HEAD: there can be no committed deletion
    lines: list[str] = []
    for state, old_rel, rel in changes:
        t = by_path.get((root / rel).resolve())
        prior_rel = old_rel if old_rel else (rel if state == "M" else None)
        old = (prior_by_path.get((root / prior_rel).resolve())
               if prior_rel else None)
        if state == "D":
            if old is None or not old.id:
                lines.append(f"cue: deleted `{rel}` — inspect whether the removed "
                             "identity had conceptual or literal consumers.")
                continue
            if old.id in corpus.archived:
                continue  # registered archive (staged row): no dependant to route
            if old.meta.get("exposed") is True:
                lines.append(f"porch: `{old.id}` was exposed — this deletion "
                             "withdraws it from consumers on their next imports-check.")
            lines.append(f"cue: `{old.id}` is deleted — route its inbound, provenance, "
                         "and conceptual dependants before accepting removal; "
                         "inspect the prior commit's inbound set before it disappears.")
            continue

        # A Git modification can still be a semantic remove/add operation:
        # frontmatter may disappear, appear, or change identity while the path
        # remains stable.  These are exactly the states an A/M/D/R cue must not
        # let fall silent.
        if state in {"M", "R"} and old and old.id and (t is None or not t.id):
            if old.id in corpus.archived:
                continue  # registered archive: nothing dangles
            if old.meta.get("exposed") is True:
                lines.append(f"porch: `{old.id}` was exposed — this change withdraws "
                             "it from consumers on their next imports-check.")
            removal = ("removing its thing frontmatter" if state == "M"
                       else f"moving `{old_rel}` outside the Markdown corpus")
            lines.append(f"cue: `{old.id}` is deleted as a thing by {removal} — "
                         "route its inbound, provenance, and conceptual dependants "
                         "before accepting removal.")
            continue
        if t is None or not t.id:
            continue
        if str(t.meta.get("type")) == "cue":
            continue  # a cue IS the answer to a cue question; asking one of it recurses
        semantic_addition = state == "M" and (old is None or not old.id)
        identity_change = bool(
            state == "M" and old and old.id and old.id != t.id)
        any_identity_change = bool(
            state in {"M", "R"} and old and old.id and old.id != t.id)
        if state == "A":
            lines.append(f"cue: `{t.id}` is new — check duplicate ownership, latent "
                         "contradiction, and whether existing things should link to it; "
                         f"`mdllm touchpoints {t.id}`")
        elif semantic_addition:
            lines.append(f"cue: `{t.id}` is new as a thing at existing path `{rel}` — "
                         "check duplicate ownership, latent contradiction, and whether "
                         "existing things should link to it.")
        elif identity_change:
            lines.append(f"cue: modification changes identity `{old.id}` -> `{t.id}` "
                         f"at `{rel}` — treat it as a removal plus an addition and "
                         "reconcile both.")
        elif state == "R":
            if old and old.id == t.id:
                lines.append(f"cue: `{t.id}` moved `{old_rel}` -> `{rel}` with identity "
                             "stable — check literal/path consumers and loading routes.")
            else:
                old_id = old.id if old and old.id else old_rel
                lines.append(f"cue: rename changes identity `{old_id}` -> `{t.id}` — "
                             "treat it as a removal plus an addition and reconcile both.")

        old_exposed = bool(old and old.meta.get("exposed") is True)
        new_exposed = t.meta.get("exposed") is True
        if any_identity_change and old_exposed:
            lines.append(f"porch: `{old.id}` was exposed — its identity removal "
                         "withdraws it from consumers on their next imports-check.")
        elif old_exposed and not new_exposed:
            lines.append(f"porch: `{old.id}` was exposed — this {state.lower()} "
                         "withdraws it from consumers on their next imports-check.")
        if new_exposed:
            if state == "A" or semantic_addition or any_identity_change:
                verb = "addition publishes"
            elif old_exposed:
                verb = "change publishes"
            else:
                verb = "change begins publishing"
            lines.append(f"porch: `{t.id}` is exposed — this {verb}; "
                         f"consumers' pins go stale on their next imports-check.")
    if lines:
        print("-- change-reconciliation advisories (never blocking) --")
        for ln in lines:
            print(ln)
    return 0


# ------------------------------------------------------------------- cues
# The cue carrier (unattended-cue-carrier-2026-09-12; change-reconciliation.md
# → The Cue Persists), made at the gate (cue-at-creation-2026-12-12). The gate
# below is the single point a cue is created; what persists is the open cue
# itself, listed by `mdllm cues` and every session-start digest until its walk
# is recorded. The floor no longer reads the commit stream back for changes no
# cue covers: that sweep read cover from the tree, lost it when answered cues
# were archived, and was retired by the operator's ruling of 2026-12-12.


def open_cues(corpus) -> list[dict]:
    """The cue things still `open`, sorted by id: the whole listing."""
    out: list[dict] = []
    for t in corpus.things:
        if str(t.meta.get("type")) != "cue" or not t.id:
            continue
        if str(t.meta.get("status")) != "open":
            continue
        created = t.meta.get("created")
        if isinstance(created, dt.datetime):
            created = created.date()
        elif isinstance(created, str) and ISO_RE.match(created):
            created = dt.date.fromisoformat(created[:10])
        elif not isinstance(created, dt.date):
            created = None
        subj = t.meta.get("subject")
        out.append({"id": t.id, "subject": str(subj) if subj else "",
                    "created": created,
                    "raised_by": str(t.meta.get("raised_by") or "")})
    return sorted(out, key=lambda e: e["id"])


# ------------------------------------------------------------- the gate
# The walk runs on detection; the ruling is the residue
# (the-walk-runs-on-detection-the-ruling-is-the-residue-2026-10-05).
# `cues --staged` reads the commit in hand — the delta against HEAD, not the
# commit stream — and is the one mode of this command that is not advisory:
# exit 1 says a definition surface changes with no walk on record, and the
# `pre-commit` lifecycle moment turns that into a harness refusal whose text
# tells the agent to walk the dependants now, revising at restatement level
# in the same commit and asking the operator, through the harness's native
# choice prompt, only for what it may not settle. `--staged --raise` writes
# the cue with the subject's declared and literal dependants as a checklist —
# the Assimilate beat done by the floor, the Walk left to the agent, the
# residue to the human. The four bounds, in code: scope is the gate's two
# rules (a claim moved in a definition surface; any thing closed under live
# work — `claim_moved`, `closed_under_live_work`); depth is one hop (the
# checklist); rate is one walk per subject per day (a cue created today, or
# in the delta, covers); attendance is the caller's (MDLLM_UNATTENDED: raise
# the checklist, apply nothing). A change confined to generated blocks is not
# a walk candidate: a generated surface collapses its walk. The delta is read
# from the worktree, not the index, because the common `git add -A && git
# commit` chain stages *after* a PreToolUse hook has asked. The floor detects,
# assembles and refuses; it never judges a dependant and never answers.

UNATTENDED_ENV = "MDLLM_UNATTENDED"   # set by the dispatcher's tick: no human to ask
GATE_DEPENDANTS_SHOWN = 4
_GENERATED_BLOCK_RE = re.compile(
    r"<!-- generated:([A-Za-z0-9_-]+) -->.*?<!-- /generated:\1 -->", re.S)


def _without_generated(text: str) -> str:
    """The authored part of a surface: every managed generated block
    collapsed to its marker, so a change confined to such a block compares
    equal (`a-generated-surface-collapses-its-walk`)."""
    return _GENERATED_BLOCK_RE.sub(lambda m: f"<!-- generated:{m.group(1)} -->", text)


def _walkable(text: str) -> str:
    """What a walk reads: the authored text with generated blocks collapsed
    and the disposition fields out — a change to either moves no claim
    (`reckon.without_disposition`; the-reckoning Phase 3)."""
    from .reckon import without_disposition
    return without_disposition(_without_generated(text.replace("\r\n", "\n")))


# The gate's two rules (cue-at-creation; `cue-at-creation-2026-12-12`). The
# gate is the single point a cue is made, so it asks exactly where the record
# of 352 answered cues found real catches, and nowhere else:
#   rule 1, a claim moved — a definition surface loses or replaces a body
#     line, or gains one inside a `<!-- kernel -->` span (an operative rule
#     for every session). A pure addition elsewhere does not ask; nor does
#     frontmatter, except a workflow-definition's, whose stages and
#     transitions are its claims. Generated blocks collapse first.
#   rule 2, a thing closed — any thing but a cue or an index that was live at
#     HEAD and is not live in the candidate while a live thing still points
#     at it, by a structural reference or by naming it in its body.

_BODY_RULE = "a line lost or replaced"
_CLOSE_RULE = "closed under live work"


def _split(text: str) -> tuple[str, str]:
    """(frontmatter text, body) of a Markdown thing; ('', text) without one."""
    m = re.match(r"^---[ \t]*\n(.*?)\n---[ \t]*\n?(.*)$", text, re.S)
    return (m.group(1), m.group(2)) if m else ("", text)


def _lose_or_replace(before: list[str], after: list[str],
                     inserted_counts=None) -> bool:
    """Does `after` lose or replace any line of `before`? An insertion counts
    only where `inserted_counts(j)` says the inserted line `j` does."""
    import difflib
    sm = difflib.SequenceMatcher(None, before, after, autojunk=False)
    for tag, _i1, _i2, j1, j2 in sm.get_opcodes():
        if tag in ("delete", "replace"):
            return True
        if tag == "insert" and inserted_counts is not None \
                and any(inserted_counts(j) for j in range(j1, j2)):
            return True
    return False


def _body_lines(body: str) -> tuple[list[str], list[bool]]:
    """Non-blank body lines, right-stripped, each flagged when it falls
    inside a `<!-- kernel -->` … `<!-- /kernel -->` span."""
    from .kernel_gen import KERNEL_RE
    spans = [(m.start(), m.end()) for m in KERNEL_RE.finditer(body)]
    lines: list[str] = []
    flags: list[bool] = []
    pos = 0
    for raw in body.split("\n"):
        start = pos
        pos += len(raw) + 1
        if not raw.strip():
            continue
        lines.append(raw.rstrip())
        flags.append(any(a <= start < b for a, b in spans))
    return lines, flags


def claim_moved(before: str, after: str, typ: str) -> bool:
    """Rule 1 on two texts of one definition surface: did a claim move?"""
    b = _without_generated(before.replace("\r\n", "\n"))
    a = _without_generated(after.replace("\r\n", "\n"))
    b_fm, b_body = _split(b)
    a_fm, a_body = _split(a)
    b_lines, _ = _body_lines(b_body)
    a_lines, a_kernel = _body_lines(a_body)
    if _lose_or_replace(b_lines, a_lines, lambda j: a_kernel[j]):
        return True
    if typ == "workflow-definition":
        from .reckon import without_disposition

        def claims(fm: str) -> list[str]:
            kept = _split(without_disposition(f"---\n{fm}\n---\n"))[0]
            return [ln.rstrip() for ln in kept.split("\n")
                    if ln.strip() and not re.match(r"^status\s*:", ln)]
        return _lose_or_replace(claims(b_fm), claims(a_fm))
    return False


def _sides(root: Path, before_rel: str, rel: str,
           view: RepositoryView | None = None) -> tuple[str | None, str | None]:
    """(HEAD text of `before_rel`, candidate text of `rel`); None for a side
    that cannot be read. With an index view the candidate is the staged blob
    (the git hook's question), else the worktree file (the harness's)."""
    before = after = None
    try:
        r = subprocess.run(["git", "show", f"HEAD:{before_rel}"], cwd=root,
                           capture_output=True, timeout=20)
        if r.returncode == 0:
            before = r.stdout.decode("utf-8", "replace").replace("\r\n", "\n")
    except Exception:
        pass
    try:
        if view is not None and view.immutable:
            after = view.read_text(rel).replace("\r\n", "\n")
        else:
            after = (root / rel).read_text(encoding="utf-8", errors="replace"
                                           ).replace("\r\n", "\n")
    except (OSError, RepositoryViewError):
        pass
    return before, after


def is_live(schema: dict | None, meta: dict | None) -> bool:
    """Is this thing live work for rule 2 — still read as standing by what
    points at it? Not terminal, or in force (`archive.live_referrers`'
    definition), or the settled state of an operative type (a `stable`
    specification still governs: `archive.OPERATIVE_TYPES`), or a promoted
    insight (its claim carries on in `promoted_to`). A withdrawing status
    (`reckon.WITHDRAWING`) is never live."""
    from .archive import OPERATIVE_TYPES
    from .model import is_in_force, is_terminal
    from .reckon import WITHDRAWING
    if not isinstance(meta, dict) or not meta:
        return False
    status = str(meta.get("status", ""))
    if status in WITHDRAWING:
        return False
    if not is_terminal(schema, meta) or is_in_force(meta, schema=schema):
        return True
    typ = str(meta.get("type"))
    return typ in OPERATIVE_TYPES or (typ == "insight" and status == "promoted")


def closed_under_live_work(corpus, thing, prior_meta: dict | None,
                           prior_schema: dict | None = None) -> list[tuple[str, str]]:
    """Rule 2: when `thing` was live at HEAD (`prior_meta`) and is not live
    in `corpus` (the candidate), the live things in the candidate that still
    point at it — a structural reference or its id named in the body. Empty
    when it did not close, or when nothing live points at it any more (the
    walk already happened)."""
    target = thing.id
    if not target or str(thing.meta.get("type")) in {"cue", "index"}:
        return []
    schema = corpus.schema
    if not is_live(prior_schema if prior_schema is not None else schema, prior_meta) \
            or is_live(schema, thing.meta):
        return []
    named = re.compile(r"(?<![\w-])" + re.escape(target) + r"(?![\w-])")
    declared: list[tuple[str, str]] = []
    literal: list[tuple[str, str]] = []
    for t in corpus.things:
        src = t.id
        if not src or src == target or str(t.meta.get("type")) in {"cue", "index"}:
            continue
        if not is_live(schema, t.meta):
            continue  # finished, or closing in the same commit
        hows: list[str] = []
        for ref in iter_structural_references(t.meta):
            if ref.target != target:
                continue
            if ref.field == "linked_things":
                hows.append(f"linked_things `{ref.relation}`")
            elif ref.field == "informed_by":
                hows.append("informed_by pin")
            else:
                hows.append(f"via `{ref.field}`")
        if hows:
            declared.append((src, "; ".join(dict.fromkeys(hows))))
        elif named.search(t.body or ""):
            literal.append((src, "names it in the body"))
    return sorted(declared) + sorted(literal)


def _dependants(corpus, target: str) -> list[tuple[str, str]]:
    """The one-hop walk list — the same two tiers `touchpoints` reports:
    every declared edge that points at the target (linked_things, structural
    pointers, provenance pins), then every other thing whose body names it.
    Cues and indexes are not dependants: one carries the question, the other
    names everything."""
    declared: list[tuple[str, str]] = []
    seen: set[str] = set()
    for t in corpus.things:
        src = t.id or t.path.name
        if src == target or str(t.meta.get("type")) in {"cue", "index"}:
            continue
        hows: list[str] = []
        for ref in iter_structural_references(t.meta, reverse_only=True):
            if ref.target != target:
                continue
            if ref.field == "linked_things":
                hows.append(f"linked_things `{ref.relation}`")
            elif ref.field == "informed_by":
                hows.append("informed_by pin")
            else:
                hows.append(f"via `{ref.field}`")
        if hows:
            seen.add(src)
            declared.append((src, "; ".join(dict.fromkeys(hows))))
    literal: list[tuple[str, str]] = []
    for t in corpus.things:
        src = t.id or t.path.name
        if src == target or src in seen or str(t.meta.get("type")) in {"cue", "index"}:
            continue
        try:
            body = t.path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        if target in body:
            literal.append((src, "names it in the body"))
    return sorted(declared) + sorted(literal)


class GateCannotLook(RuntimeError):
    """The gate's question could not be asked although there is a HEAD to ask
    it against — git failed, or the candidate could not be read. The gate
    refuses on this (fail closed,
    `the-gate-is-git-the-harness-is-convenience-2026-12-02`)."""


def _has_head(root: Path) -> bool:
    try:
        r = subprocess.run(["git", "rev-parse", "--verify", "-q", "HEAD"],
                           cwd=root, capture_output=True, timeout=20)
    except Exception as exc:
        raise GateCannotLook(f"git rev-parse failed: {type(exc).__name__}") from exc
    return r.returncode == 0


def _delta_against_head(root: Path, view: RepositoryView | None = None):
    """The commit in hand against HEAD: with an index view, the frozen staged
    tree (the git hook's exact candidate); else staged and unstaged tracked
    changes in the worktree (the harness asks before `git add` has run).
    None when there is no HEAD yet — a first commit adds everything, so
    nothing is modified and the gate opens. Any other failure raises
    `GateCannotLook`: the gate fails closed."""
    if not _has_head(root):
        return None
    if view is not None and view.immutable and view.tree_sha:
        argv = ["git", "diff-tree", "-r", "-z", "-M", "--name-status",
                "HEAD", view.tree_sha]
    else:
        argv = ["git", "diff", "HEAD", "--name-status", "-z", "-M"]
    try:
        r = subprocess.run(argv, cwd=root, capture_output=True, timeout=20)
    except Exception as exc:
        raise GateCannotLook(f"git diff failed: {type(exc).__name__}") from exc
    if r.returncode != 0:
        raise GateCannotLook("git diff failed: "
                             + r.stderr.decode("utf-8", "replace").strip()[:200])
    return _parse_name_status_z(r.stdout)


def _untracked(root: Path) -> set[str]:
    try:
        r = subprocess.run(["git", "ls-files", "--others", "--exclude-standard", "-z"],
                           cwd=root, capture_output=True, timeout=20)
    except Exception:
        return set()
    if r.returncode != 0:
        return set()
    return {p.decode("utf-8", "surrogateescape") for p in r.stdout.split(b"\0") if p}


def _inbound_ids(corpus) -> dict[str, list[str]]:
    """Who depends on whom, by id: linked_things, structural pointers and
    provenance pins (`cue_only` edges), kept as names so the ask can say
    which dependants wait."""
    out: dict[str, list[str]] = {}
    for t in corpus.things:
        if not t.id:
            continue
        for ref in iter_structural_references(t.meta, cue_only=True):
            out.setdefault(ref.target, []).append(t.id)
    return out


def staged_report(root: Path, corpus, today: dt.date | None = None,
                  view: RepositoryView | None = None) -> dict:
    """The gate's question: the things in the commit in hand that owe a walk
    by rule 1 (a claim moved in a definition surface) or rule 2 (a thing
    closed under live work) and that no cue covers. With an index view (the
    git pre-commit hook)
    the commit in hand is the staged candidate and a cue covers only when it
    is staged too; without one (the harness, before `git add`) it is the
    worktree and a cue on disk covers. Raises `GateCannotLook` when git
    cannot answer although there is a HEAD."""
    today = today or clock.today()
    delta = _delta_against_head(root, view)
    if delta is None:
        return {"walk_ok": False, "owed": [], "head": "",
                "unattended": bool(os.environ.get(UNATTENDED_ENV))}
    index_mode = view is not None and view.immutable
    changed = {rel: (old or rel) for state, old, rel in delta
               if state.startswith(("M", "R"))}
    in_delta = ({rel for _, _, rel in delta}
                | {old for _, old, _ in delta if old}
                | (set() if index_mode else _untracked(root)))
    cues_by_subject: dict[str, list[dict]] = {}
    by_path = {}
    for t in corpus.things:
        if not t.id:
            continue
        by_path[t.path.resolve()] = t
        if str(t.meta.get("type")) != "cue":
            continue
        subj = t.meta.get("subject")
        if not subj:
            continue
        created = t.meta.get("created")
        if isinstance(created, dt.datetime):
            created = created.date()
        elif isinstance(created, str) and ISO_RE.match(created):
            created = dt.date.fromisoformat(created[:10])
        elif not isinstance(created, dt.date):
            created = None
        try:
            rel = t.path.resolve().relative_to(root).as_posix()
        except ValueError:
            rel = ""
        cues_by_subject.setdefault(str(subj), []).append(
            {"created": created, "path": rel})
    inbound: dict[str, list[str]] | None = None
    prior_schema: dict | None = None
    prior_schema_read = False
    owed: list[dict] = []
    for rel in sorted(changed):
        t = by_path.get((root / rel).resolve())
        if t is None:
            continue
        typ = str(t.meta.get("type"))
        if typ in {"cue", "index"}:
            continue
        if any(c["created"] == today or (c["path"] and c["path"] in in_delta)
               for c in cues_by_subject.get(t.id, [])):
            continue
        before, after = _sides(root, changed[rel], rel, view)
        rules: list[str] = []
        if typ in DEFINITION_SURFACE_TYPES and (
                before is None or after is None or claim_moved(before, after, typ)):
            rules.append(_BODY_RULE)  # HEAD cannot say: the gate asks, never assumes
        prior_meta = None
        if before is not None:
            from .model import parse_frontmatter
            prior_meta = parse_frontmatter(before)[0]
        referrers: list[tuple[str, str]] = []
        if prior_meta is not None:
            if not prior_schema_read:
                prior_schema_read = True
                try:
                    prior_schema = load_schema(root, RepositoryView.commit(root, "HEAD"))
                except Exception:
                    prior_schema = corpus.schema
            referrers = closed_under_live_work(corpus, t, prior_meta, prior_schema)
            if referrers:
                rules.append(_CLOSE_RULE)
        if not rules:
            continue  # an addition, a regenerated block, a disposition: no claim moved
        if inbound is None:
            inbound = _inbound_ids(corpus)
        owed.append({"subject": t.id, "type": typ, "path": rel, "rules": rules,
                     "prior_status": str((prior_meta or {}).get("status", "")),
                     "status": str(t.meta.get("status", "")),
                     "dependants": sorted(inbound.get(t.id, [])),
                     "walk": (_dependants(corpus, t.id) if _BODY_RULE in rules
                              else referrers)})
    try:
        head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root,
                              capture_output=True, text=True, timeout=20
                              ).stdout.strip().lower()
    except Exception:
        head = ""
    return {"walk_ok": True, "owed": owed, "head": head,
            "unattended": bool(os.environ.get(UNATTENDED_ENV))}


def _why(o: dict) -> str:
    """Which rule asked, in words the walker reads for."""
    parts = []
    if _BODY_RULE in o.get("rules", [_BODY_RULE]):
        parts.append(f"definition surface (`{o['type']}`), {_BODY_RULE}")
    if _CLOSE_RULE in o.get("rules", []):
        parts.append(f"`{o['type']}` {_CLOSE_RULE} (`{o.get('prior_status')}` → "
                     f"`{o.get('status')}`): does each still read it as live?")
    return "; ".join(parts)


def staged_text(rep: dict) -> list[str]:
    """The refusal's text — what the agent reads in the tool's own channel.
    Vendor-neutral: the harness adapter names its own prompt tool."""
    if not rep["walk_ok"]:
        return ["## The cue question — could not look",
                "- git has no HEAD to diff against here; the gate opens with "
                "nothing checked"]
    head = ("## The walk — the commit in hand changes what the domain "
            "reasons from")
    if not rep["owed"]:
        return [head, "- none — no claim moved and nothing closed under live "
                      "work without its cue"]
    lines = [head]
    for o in rep["owed"]:
        deps = ([src for src, _ in o["walk"]] if o.get("walk") is not None
                else o["dependants"])  # the walk list: cues and indexes excluded
        shown = ", ".join(f"`{d}`" for d in deps[:GATE_DEPENDANTS_SHOWN])
        if len(deps) > GATE_DEPENDANTS_SHOWN:
            shown += f", +{len(deps) - GATE_DEPENDANTS_SHOWN} more"
        lines.append(f"- `{o['subject']}` — {_why(o)}; "
                     f"{len(deps)} dependant(s)"
                     + (f": {shown}" if deps else "")
                     + f" (`mdllm touchpoints {o['subject']}`)")
    if rep["unattended"]:
        lines += [
            "",
            "Unattended run (`unattended-cue-carrier-2026-09-12`): assimilate "
            "and file, apply nothing. `mdllm cues . --staged --raise` writes the "
            "cue with the walk list; leave it open, the checklist unmarked, and "
            "write your proposed revisions beneath it; `git add things/cues`; "
            "commit again; name the cue in your digest as a seat item.",
        ]
    else:
        lines += [
            "",
            "Walk it now, here, while the change is warm "
            "(`the-walk-runs-on-detection-the-ruling-is-the-residue-2026-10-05`; "
            "the `walk-cue` skill carries the steps):",
            "  1. `mdllm cues . --staged --raise` — writes the cue with every "
            "declared and literal dependant as a checklist.",
            "  2. Judge each: `consistent` (holds as written), `revised` "
            "(restatement level only — a name, a path, a count, a reference, a "
            "regenerated block — in this commit, say what), or `ruling`. A "
            "revision that would change a dependant's meaning, or a dependant "
            "that contradicts the change, is the operator's: ask it now through "
            "the harness's native choice prompt, one question per touchpoint, "
            "the concrete alternatives as options, *defer to the seat* among "
            "them, and record the answer in their words.",
            "  3. In the cue: mark each line; `verdict: inflection` if anything "
            "was revised or ruled, else `not-inflection`; one-line "
            "`verdict_reason`; `status: answered`. `git add things/cues` with "
            "the revisions; commit again.",
        ]
    return lines


CUE_STAGED_BODY = """---
id: {cue_id}
type: cue
status: open
version: 1.0
created: {today}
subject: {subject}
raised_at: {sha}
raised_by: "floor — mdllm cues --staged --raise"
verdict:
verdict_reason:
tags: [cue, raised-mechanically, commit-boundary]
---

# Cue: `{subject}` was modified — inflection?

## The Change
Raised by the floor at the commit boundary on {today}: `{subject}` — {why} —
in the commit this cue rides in, on top of `{sha7}`. {dependants} `git show`
on the carrying commit shows what moved. The raise and the walk list below are mechanical; the judgement on
each line is the agent's, within the four bounds; the ruling on what the
agent may not settle is the operator's
(`the-walk-runs-on-detection-the-ruling-is-the-residue-2026-10-05`).

## The Walk
{walk}
Mark each line: `consistent` — holds as written; `revised` — a
restatement-level edit in this commit (say what); `ruling` — the operator's
answer, in their words, to a question you could not settle. The conceptual
residue — a thing that reasons about `{subject}` without naming it — is yours
to read; add a line for it if you find one.

## The Answer
Open until every line above is marked. `verdict: inflection` if any line is
`revised` or `ruling`; `not-inflection` if every line held. One-line
`verdict_reason`; `status: answered`; the revisions in this commit. An
unattended run leaves this open, the checklist unmarked, and writes its
proposed revisions here (`unattended-cue-carrier-2026-09-12`).
"""


def raise_staged_cues(root: Path, rep: dict) -> list[Path]:
    """Write one open cue per owed subject, pinned to HEAD (the parent of the
    commit the cue will ride in). Never overwrites a cue already on disk
    today for that subject. The verdict is left empty."""
    today = clock.today().isoformat()
    cues_dir = root / "things" / "cues"
    written: list[Path] = []
    for o in rep["owed"]:
        cue_id = f"cue-{o['subject']}-{today}"
        path = cues_dir / f"{cue_id}.md"
        if path.exists():
            continue
        cues_dir.mkdir(parents=True, exist_ok=True)
        sha = rep["head"] or "HEAD"
        deps = ([src for src, _ in o["walk"]] if o.get("walk") is not None
                else o["dependants"])  # the walk list: cues and indexes excluded
        dependants = (f"{len(deps)} thing(s) depend on it: "
                      + ", ".join(f"`{d}`" for d in deps[:GATE_DEPENDANTS_SHOWN])
                      + (f", +{len(deps) - GATE_DEPENDANTS_SHOWN} more" if len(deps) > GATE_DEPENDANTS_SHOWN else "")
                      + "." if deps else "Nothing links to it yet.")
        walk = "\n".join(f"- [ ] `{src}` — {how}" for src, how in o.get("walk", []))
        if not walk:
            walk = "- (no declared or literal dependant found — the conceptual residue is still yours to read)"
        path.write_text(CUE_STAGED_BODY.format(
            cue_id=cue_id, today=today, subject=o["subject"], sha=sha,
            sha7=sha[:7], why=_why(o), dependants=dependants, walk=walk),
            encoding="utf-8", newline="\n")
        written.append(path)
    return written


def _close_refuses(root: Path, corpus) -> bool:
    """The gate's second question, asked only of a `session-end:` commit (the
    lifecycle runner sets the flag from the command it guards; the git
    `commit-msg` hook sets it from the message itself): has this close given
    the reckoning what it owes? Prints the close's short form and returns
    True to refuse. A floor error refuses too and names the remedy — the
    gate fails closed (`the-gate-is-git-the-harness-is-convenience-2026-12-02`
    reversed the 2026-10 "a broken reckoning must not lock the repository")."""
    from .reckon import SESSION_END_ENV, close_report, close_text, reckon_report
    if not os.environ.get(SESSION_END_ENV):
        return False
    try:
        rep = reckon_report(root, corpus, workflows=True)
        cr = close_report(root, corpus, rep,
                          unattended=bool(os.environ.get(UNATTENDED_ENV)))
    except Exception as exc:
        print(f"## The close — could not look ({type(exc).__name__}: {exc})")
        print("- the gate refuses: a close it cannot read is not a close that "
              "is met (fail closed, "
              "`the-gate-is-git-the-harness-is-convenience-2026-12-02`). "
              "Run `mdllm reckon . --close` to see the error, and "
              "`mdllm doctor .` for the floor's health.")
        return True
    print()
    for ln in close_text(cr, gate=True):
        print(ln)
    return not cr["met"]


def _cmd_cues_staged(args, root: Path, corpus,
                     view: RepositoryView | None = None) -> int:
    try:
        rep = staged_report(root, corpus, view=view)
    except GateCannotLook as exc:
        print("## The cue question — could not look")
        print(f"- {exc}")
        print("- the gate refuses: a question it cannot ask is not a question "
              "answered (fail closed, "
              "`the-gate-is-git-the-harness-is-convenience-2026-12-02`). "
              "Run `mdllm doctor .` for the floor's health, fix the cause, "
              "and commit again.")
        return 2
    for ln in staged_text(rep):
        print(ln)
    if not rep["owed"]:
        if getattr(args, "raise_", False):
            if rep["walk_ok"]:
                print("- nothing to raise")
            return 0
        return 1 if _close_refuses(root, corpus) else 0
    if getattr(args, "raise_", False):
        written = raise_staged_cues(root, rep)
        print(f"- **Raised ({len(written)}):** cue thing(s) written, pinned to HEAD, "
              f"each with its walk list — mark every line, then `git add "
              f"things/cues` and commit them with the change and the revisions:")
        for p in written:
            print(f"    - {p.relative_to(root).as_posix()}")
        if len(written) < len(rep["owed"]):
            print("    - (a cue already on disk today for a subject was kept, "
                  "not overwritten)")
        return 0
    return 1


# The git gate's mode (conformance Phase 1 item 2, rollout ruled 2026-12-02):
# whether the two legs item 2 added to git's hooks — the cue question in
# `pre-commit`, the close in `commit-msg` — refuse the commit or report what
# they would refuse and let it through. Every workspace hook runs the framework
# root's LIVE tool (`MDLLM_ROUTE="../../tools/mdllm.py"`), so a leg added here
# reaches every workspace at once, not at its next domain refresh: the mode is
# decided here, per repository, never by the installed hook bytes.
GIT_GATE_OPTION = "git_gate"
GIT_GATE_MODES = ("report", "block")
REPORT_ONLY_PREFIX = "mdllm (report-only):"
# The undeclared modes. `git_gate_mode` reads these at call time and the
# operator guide's generated "what runs at every commit" block
# (`git_gate_rule_lines`, `mdllm docs`) prints them, so flipping a default
# here is the whole edit — the docs follow on the next `mdllm docs`, and the
# drift gate refuses a commit that forgets it (public-docs-face-build D1).
GIT_GATE_DEFAULT_AT_FRAMEWORK_ROOT = "block"
GIT_GATE_DEFAULT_ELSEWHERE = "block"   # ruled 2026-12-13 (cue-at-creation-2026-12-12)


def git_gate_mode(root: Path) -> tuple[str, str]:
    """(`report` | `block`, why) for the git hooks' cue and close legs here.

    Declared per repository in the schema beside `session_gate`:
    `options: {git_gate: report|block}`. Read from HEAD, not from the
    candidate: the gate a commit faces is the one already on record, so no
    commit loosens its own gate, and a flip takes effect from the commit
    after the one that records it. Undeclared, every repository blocks: the
    framework root (the `.markdownllm` sentinel) since 2026-12-02, every
    other repository since the operator's ruling of 2026-12-13
    (`cue-at-creation-2026-12-12`: "Definitely blocking now"), which ended
    the report-only rollout once the gate's two rules were its tuning and
    no sweep remained to list a miss afterwards. A workspace may still
    declare `report`. A declaration that cannot be read, or that names
    neither mode, blocks: the gate fails closed on its own setting too."""
    root = Path(root).resolve()
    if (root / ".markdownllm").is_file():
        default, whose = GIT_GATE_DEFAULT_AT_FRAMEWORK_ROOT, "the framework root"
    else:
        default, whose = (GIT_GATE_DEFAULT_ELSEWHERE,
                          "a repository that is not the framework root")
    try:
        head = RepositoryView.commit(root, "HEAD")
    except RepositoryViewError:
        return default, (f"undeclared, and no commit yet to declare it; "
                         f"{whose} defaults to `{default}`")
    try:
        schema = load_schema(root, head)
    except Exception as exc:
        return "block", (f"the schema at HEAD could not be read "
                         f"({type(exc).__name__}); the gate fails closed")
    options = schema.get("options") if isinstance(schema, dict) else None
    declared = (options.get(GIT_GATE_OPTION)
                if isinstance(options, dict) else None)
    if declared is None:
        return default, f"undeclared; {whose} defaults to `{default}`"
    if declared in GIT_GATE_MODES:
        return str(declared), f"declared `{GIT_GATE_OPTION}: {declared}` at HEAD"
    return "block", (f"`{GIT_GATE_OPTION}: {declared!r}` names neither "
                     "`report` nor `block`; the gate fails closed")


def git_gate_rule_lines() -> list[str]:
    """`git_gate_mode` in words, for the operator guide's generated "what
    runs at every commit" block (`docs_blocks`, `mdllm docs`). It sits beside
    the function it describes and is built from the same constants, so a
    change to the rule and to its description is one edit in one place."""
    report, block = GIT_GATE_MODES
    if GIT_GATE_DEFAULT_AT_FRAMEWORK_ROOT == GIT_GATE_DEFAULT_ELSEWHERE:
        undeclared = (f"Undeclared, every repository uses "
                      f"`{GIT_GATE_DEFAULT_ELSEWHERE}` — the framework root "
                      f"and the workspaces alike.")
    else:
        undeclared = (f"Undeclared, the framework root uses "
                      f"`{GIT_GATE_DEFAULT_AT_FRAMEWORK_ROOT}` and every other "
                      f"repository uses `{GIT_GATE_DEFAULT_ELSEWHERE}`.")
    return [
        f"**The git gate.** A leg marked *per the git gate* refuses only where "
        f"the repository's git gate is `{block}`. A repository declares it in "
        f"its schema as `options: {{{GIT_GATE_OPTION}: {report}|{block}}}`. "
        f"It is read at HEAD, so no commit changes its own gate: a change "
        f"takes effect from the commit after the one that records it.",
        "",
        f"{undeclared} A declaration that cannot be "
        f"read, or names neither mode, uses `{block}`.",
        "",
        f"Under `{report}` the leg still asks its question and prints its "
        f"answer, then two lines beginning `{REPORT_ONLY_PREFIX}` name what it "
        f"would have refused, and the commit goes through.",
    ]


def report_only_lines(would: str, remedy: str, why: str) -> list[str]:
    """What a report-only leg prints in place of its refusal. One marked,
    greppable prefix, so the would-be refusals the operator tunes from can be
    counted from any captured hook output."""
    return [
        "",
        f"{REPORT_ONLY_PREFIX} this commit would have been refused — {would}; "
        f"it was let through. {remedy}",
        f"{REPORT_ONLY_PREFIX} `{GIT_GATE_OPTION}: report` here ({why}); "
        f"declare `options: {{{GIT_GATE_OPTION}: block}}` in the schema to "
        "make it refuse.",
    ]


def message_subject(path: Path) -> str:
    """The subject git will record: the first line of the message file that
    is neither blank nor a comment."""
    with path.open(encoding="utf-8", errors="replace") as fh:
        for line in fh:
            text = line.strip()
            if text and not text.startswith("#"):
                return text
    return ""


def _cmd_cues_message(root: Path, message: Path) -> int:
    """The git `commit-msg` half of the gate: the close, asked of a
    `session-end:` message. The `pre-commit` hook cannot see the message
    (git has not collected it), so the second question rides here
    (`the-gate-is-git-the-harness-is-convenience-2026-12-02`). Any other
    subject is not this question's: exit 0 without a scan. Fails closed:
    an unreadable message or a corpus that cannot be scanned refuses.

    Whether a refusal refuses is the repository's git gate
    (`git_gate_mode`): under `report` the close is still asked and its
    answer printed, then a marked report-only line replaces the refusal and
    the exit is 0 — decided here, because the installed `commit-msg` bytes
    turn any non-zero exit into a block and are not rewritten until a
    repository reinstalls its hooks."""
    from .reckon import SESSION_END_ENV
    try:
        subject = message_subject(message)
    except OSError as exc:
        print(f"mdllm: the commit message could not be read ({exc}) — the "
              "close cannot be asked.")
        return _message_gate(root, 2, "the close could not be asked: the "
                             "commit message could not be read", _DOCTOR)
    if not subject.startswith("session-end:"):
        return 0
    try:
        corpus, _ = scan(root)
    except Exception as exc:
        print(f"mdllm: cues cannot scan {root}: {exc} — the close cannot be "
              "asked. Run `mdllm doctor .`.")
        return _message_gate(root, 2, "the close could not be asked: the "
                             "corpus could not be scanned", _DOCTOR)
    os.environ[SESSION_END_ENV] = "1"
    if _close_refuses(root, corpus):
        return _message_gate(root, 1, "a `session-end:` commit with the "
                             "reckoning's close unmet",
                             "Settle it with `mdllm reckon . --close --apply`.")
    return 0


_DOCTOR = "Run `mdllm doctor .` for the floor's health and fix the cause."


def _message_gate(root: Path, code: int, would: str, remedy: str) -> int:
    """The commit-msg leg's refusal, passed through the repository's git
    gate: `block` keeps `code`; `report` prints the marked line and opens.
    A mode that cannot be read blocks (fail closed)."""
    try:
        mode, why = git_gate_mode(root)
    except Exception as exc:  # the gate's own setting: fail closed
        mode, why = "block", f"the gate's mode could not be read ({exc})"
    if mode != "report":
        return code
    for ln in report_only_lines(would, remedy, why):
        print(ln)
    return 0


def cmd_cues(args) -> int:
    """Advisory, exit 0: the open cues, each held until its walk is recorded.
    The exceptions are `--staged`, the gate's question for the commit in
    hand, which exits 1 while a claim moved or a thing closed with no cue on
    record (and writes the cue with `--raise`), and `--message`, the close of
    a `session-end:` commit. A bare `--raise` is refused (exit 2): the gate
    is the single point a cue is made (`cue-at-creation-2026-12-12`)."""
    root = Path(args.path).resolve()
    message = getattr(args, "message", None)
    if message:
        return _cmd_cues_message(root, Path(message))
    if getattr(args, "raise_", False) and not getattr(args, "staged", False):
        print("mdllm: cues --raise works with --staged only — the gate is the "
              "single point a cue is made (`cue-at-creation-2026-12-12`); run "
              "`mdllm cues . --staged --raise` on the commit in hand.")
        return 2
    view = None
    if getattr(args, "staged", False) and getattr(args, "view", "worktree") == "index":
        try:
            view = RepositoryView.index(root)
        except RepositoryViewError as exc:
            print(f"mdllm: cues cannot freeze the staged candidate in {root}: {exc}")
            return 2
    try:
        corpus, _ = scan(root, view)
    except Exception as exc:
        print(f"mdllm: cues cannot scan {root}: {exc}")
        return 2
    if getattr(args, "staged", False):
        return _cmd_cues_staged(args, root, corpus, view)
    rows = open_cues(corpus)
    print(f"## Reconciliation cues — {root}")
    if not rows:
        print("- none — no cue is open.")
        return 0
    print(f"- **Open ({len(rows)}):** cue things the commit gate raised — a "
          f"walk is owed on each (the agent walks and marks the `verdict` + "
          f"`verdict_reason`, `status: answered`; the operator rules on the "
          f"residue):")
    for c in rows:
        who = f" by {c['raised_by']}" if c["raised_by"] else ""
        print(f"    - `{c['id']}` on `{c['subject']}` — raised "
              f"{c['created'] or '?'}{who}")
    return 0
