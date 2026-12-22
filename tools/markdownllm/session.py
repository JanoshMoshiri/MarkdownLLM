"""The session-start ritual, mechanically emitted.

The mechanical half of the session-start ritual, printed to stdout for a
registered harness lifecycle binding to inject. This is
the HARDENING that moves the `session-start:version-check` hook's anchor from
its `interpretation` default to `harness-session` where an adapter binds it: a
weak (or distracted) model receives the ritual at t=0 instead of having to
recall it from a buried entry file. Optional — the AGENTS.md prose stays the
interpretation floor where no adapter is installed. Read-only; safe on every
session.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import os
import re
import subprocess
from pathlib import Path

import yaml

from . import clock
from .yaml_loader import load_version_sentinel

from .clone_depth import clone_depth, shallow_warning_text

from .domain_kernel import build_domain_kernel_blocks, domain_kernel_status
from .model import (is_terminal, load_schema, origin_is_external, parse_frontmatter,
                    scan)
from .repository_view import RepositoryHeadMoved, RepositoryView, RepositoryViewError
from .session_contract import contract_fingerprint, kernel_path
from .validation import version_tuple

class _ThingsHistory:
    """Every backward signal session-start reads from the `things/` commit
    stream, parsed from ONE `git log` walk. Each consumer used to run its own
    full-history walk (velocity three calls, the touch map one, retrospective
    cadence two) and every git spawn costs ~350ms on a cold Windows machine —
    the walks, not the corpus, were most of the remaining hook budget."""

    def __init__(self, commits: list[tuple[dt.date, str, str]],
                 touch: dict[str, dt.date]):
        self.commits = commits  # newest-first: (commit date, %cr, subject)
        self.touch = touch      # repo-relative posix path -> newest commit date


def _things_history(domain: Path) -> _ThingsHistory | None:
    """None when there is no readable history over `things/` — the callers'
    no-history branches stay distinct from an empty-but-real history."""
    # encoding is explicit: git emits UTF-8, but `text=True` decodes with the
    # locale codepage, which mangles every em-dash and section sign in a commit
    # subject on Windows. The orientation output is the one place a domain's own
    # prose is quoted back at the operator — it must not arrive as mojibake.
    out = subprocess.run(
        ["git", "log", "--format=%x1e%cs%x1f%cr%x1f%s", "--name-only",
         "--", "things"], cwd=domain, capture_output=True, text=True,
        encoding="utf-8", errors="replace")
    if out.returncode != 0 or not out.stdout.strip():
        return None
    commits: list[tuple[dt.date, str, str]] = []
    touch: dict[str, dt.date] = {}
    for record in out.stdout.split("\x1e"):
        if not record.strip():
            continue
        header, _, paths = record.partition("\n")
        parts = header.split("\x1f")
        if len(parts) != 3:
            continue
        try:
            day = dt.date.fromisoformat(parts[0].strip())
        except ValueError:
            continue
        commits.append((day, parts[1].strip(), parts[2].strip()))
        for line in paths.splitlines():
            line = line.strip()
            if line:
                touch.setdefault(line, day)  # log is newest-first: first wins
    if not commits:
        return None
    return _ThingsHistory(commits, touch)


def _velocity_signal(domain: Path,
                     history: _ThingsHistory | None = None) -> str:
    things = domain / "things"
    if not things.is_dir():
        return "no `things/` directory yet."
    if history is None:
        history = _things_history(domain)
    if history is None:
        return "no committed history over `things/` yet."
    today = dt.date.today()
    _, when, subj = history.commits[0]
    n = sum(1 for d, _, _ in history.commits if (today - d).days <= 30)
    # Weekly buckets, not only a period total: a flat 30-day count masked a
    # three-week deceleration (85 → 16 → 9) that the deep velocity walk had
    # to be grilled into finding (session-start-hardening Phase 3 — the
    # trend is the computable core of that walk, emitted as a cue).
    trend_note = ""
    buckets = [0, 0, 0, 0]
    bucketed = False
    for d, _, _ in history.commits:
        age = (today - d).days
        if 0 <= age < 28:
            buckets[3 - age // 7] += 1
            bucketed = True
    if bucketed:
        trend_note = (" Weekly commits to `things/` (oldest→newest): "
                      + " · ".join(str(b) for b in buckets) + ".")
    return (f"last `things/` change {when} (\"{subj.strip()}\"); {n} commit(s) in 30d."
            f"{trend_note} "
            f"Read `git log -- things/` for the full picture.")


# Types that sit at a non-terminal status as a steady state (knowledge/reference),
# so they are NOT "open work" — excluded from the forward orientation view.
# Membership rule: every reserved type whose whole vocabulary is the
# knowledge lifecycle (draft/evolving/stable/deprecated) belongs here —
# `skill` was the one sibling missing while specification/guide/manifesto/
# prompt/workflow-definition were present, and four domains carried twelve
# phantom open loops for 16+ days on that gap (estate synthesis 2026-08,
# F6 defect 1; raised by a domain on 2026-08-10). A regression test keys
# this set to RESERVED_STATUSES so the next reserved sibling cannot repeat it.
_ORIENT_KNOWLEDGE_TYPES = {"specification", "guide", "manifesto", "skill",
                           "insight", "retrospective", "index",
                           "continuity-brief", "prompt",
                           "workflow-definition", "decision", "artifact"}

# The stall line the velocity prompt reasons from (default 21 days), now
# computed by the floor and emitted as a cue (session-start-hardening
# Phase 3): every emitted cue is a pull-router — two critical plans sat
# exactly on this line while four of five baseline sessions never ran the
# judgement walk that would have found them.
_STALL_DAYS = 21

def _stall_lines(domain: Path, corpus=None,
                 history: _ThingsHistory | None = None) -> list[str]:
    """Critical/high, non-terminal, native work things whose file has not
    moved in the commit stream past the stall line — looks active, is not.
    Staleness keys on git history, not mtime (clone-local noise). The corpus
    and history are passed in where the caller already has them: session-start
    scanned the same corpus three times and walked the same history five times
    before these were shared. The per-file alternative (`git log -1 -- <path>`
    per thing) cost a subprocess each and pushed the session-start hook past
    its 60s budget on a 232-thing corpus."""
    try:
        if corpus is None:
            corpus, _ = scan(domain)
    except Exception:
        return []
    if history is None:
        history = _things_history(domain)
    touched = history.touch if history is not None else {}
    today = dt.date.today()
    stalls: list[tuple[int, str]] = []
    for t in corpus.things:
        meta = t.meta
        if str(meta.get("priority")) not in ("critical", "high"):
            continue
        if str(meta.get("type")) in _ORIENT_KNOWLEDGE_TYPES:
            continue
        if origin_is_external(meta):
            continue
        if is_terminal(corpus.schema, meta):
            continue
        try:
            rel = t.path.resolve().relative_to(domain.resolve()).as_posix()
        except ValueError:
            continue
        last_day = touched.get(rel)
        if last_day is None:
            continue  # untracked / no history — creation is its own signal
        days = (today - last_day).days
        if days > _STALL_DAYS:
            stalls.append((days, f"`{t.id or t.path.name}` "
                                 f"({meta.get('priority')}, "
                                 f"{meta.get('status')}) untouched {days}d"))
    return [line for _, line in sorted(stalls, reverse=True)]


def open_loops(corpus) -> tuple[list, list, list]:
    """The forward set as data: (open conflicts, open loops, watched). One
    owner for "what is still open" — the digest renders it below, and a
    projection that shows the same fact elsewhere (`vault_map`) reads it
    here rather than restating the rule."""
    conflicts, loops, watched = [], [], []
    for t in corpus.things:
        typ, status = str(t.meta.get("type")), str(t.meta.get("status"))
        if typ == "conflict" and status == "open":
            conflicts.append(t.id)
        elif typ == "cue":
            continue  # its own digest line (_cue_lines): a question, not a loop
        elif typ not in _ORIENT_KNOWLEDGE_TYPES and not is_terminal(corpus.schema, t.meta):
            # Watched, not owned (v3.27.0): a mirror's status is the SOURCE's
            # state restated — this domain cannot advance, close, or edit it,
            # so it is not a loop here. Exclusion, not hiding: it gets its own
            # line. The distortion scaled with how well a domain consumed
            # (58% -> 81% of the count in one estate's measured session).
            if origin_is_external(t.meta):
                watched.append((t.id, typ, status))
            else:
                loops.append((t.id, typ, status))
    return conflicts, loops, watched


def _orient_forward(domain: Path, corpus=None) -> list[str]:
    """The forward half of orientation — the open loops the next session inherits,
    computed from the thing graph. Orient is the session-memory counterpart to
    change-reconciliation's work-content state: backward orientation is the commit
    stream (velocity), this is its forward complement (what is still open). Replaces
    the hand-maintained continuity brief (dissolve-continuity-into-reconciliation)."""
    try:
        if corpus is None:
            corpus, _ = scan(domain)
    except Exception:
        return []
    conflicts, loops, watched = open_loops(corpus)
    lines: list[str] = []
    if conflicts:
        lines.append("- **Open conflicts (%d):** %s — resolve or carry forward."
                     % (len(conflicts), ", ".join(f"`{c}`" for c in sorted(conflicts))))
    if loops:
        lines.append(f"- **Open loops ({len(loops)}):** forward work still in flight —")
        from .skills import run_stage_skills
        by_id = {t.id: t for t in corpus.things}
        for tid, typ, status in sorted(loops)[:15]:
            note = ""
            if tid in by_id:
                # The stage names its skill (stages[].skill): say so, so the
                # session resuming the run loads it (skills-as-skills Phase 3).
                hit = run_stage_skills(corpus, by_id[tid])
                if hit:
                    stage, names = hit
                    note = (f" — at `{stage}`, skill "
                            + ", ".join(f"`{n}`" for n in names))
            lines.append(f"    - `{tid}` ({typ}, {status}){note}")
        if len(loops) > 15:
            lines.append(f"    - …and {len(loops) - 15} more (`mdllm validate` lists all).")
    if watched:
        lines.append(f"- **Watched ({len(watched)}):** external things — the world's or a "
                     f"source's state, not this domain's work (`mdllm imports-check` "
                     f"reads their freshness) —")
        for tid, typ, status in sorted(watched)[:8]:
            lines.append(f"    - `{tid}` ({typ}, {status})")
        if len(watched) > 8:
            lines.append(f"    - …and {len(watched) - 8} more.")
    return lines


def _cue_lines(domain: Path, corpus) -> list[str]:
    """The cue carrier's loud half (unattended-cue-carrier-2026-09-12): every
    session, until its walk is recorded, the digest names each open cue. The
    gate is the single point a cue is made (`cue-at-creation-2026-12-12`), so
    the question waits here as the cue itself, not in anyone's memory and not
    recomputed from the commit stream — the countermeasure
    `partial-coverage-quiets-the-uncovered-steps` names (make the seam loud),
    applied to the one beat of change-reconciliation the floor cannot do.
    Quiet when healthy; advisory — session start never fails on it."""
    if corpus is None:
        return []
    try:
        from .touchpoints import open_cues
        rows = open_cues(corpus)
    except Exception:
        return []
    if not rows:
        return []
    lines = [f"- **Reconciliation cues ({len(rows)} open):** each waits here "
             f"until its walk is recorded (`mdllm cues .`; the agent walks and "
             f"marks the `verdict`, the operator rules on the residue):"]
    for c in rows[:8]:
        who = f" by {c['raised_by']}" if c["raised_by"] else ""
        lines.append(f"    - `{c['id']}` — open on `{c['subject']}`, raised "
                     f"{c['created'] or '?'}{who}")
    if len(rows) > 8:
        lines.append(f"    - …and {len(rows) - 8} more (`mdllm cues .` lists all).")
    return lines


def _archive_lines(corpus) -> list[str]:
    """How many things left the tree into git since the digest's baseline
    (archive-into-git): an archive removes a file and leaves no cue, so its
    loud half is this line. Quiet when nothing was archived in the window."""
    if corpus is None or not corpus.archived:
        return []
    try:
        from .archive import archive_baseline, archived_since
        since, why = archive_baseline(corpus)
        rows = archived_since(corpus, since)
    except clock.PinRefused as exc:     # name the cause; do not drop silently
        return [clock.refused_section("Archived", exc)]
    except Exception:
        return []
    if not rows:
        return []
    shown = ", ".join(f"`{r.id}`" for r in rows[:6])
    more = f" and {len(rows) - 6} more" if len(rows) > 6 else ""
    return [f"- **Archived since {since} ({len(rows)}):** finished things that "
            f"left the tree into git — {shown}{more}; read one with `git show "
            f"<archived_from>:<path>` from `things/_archive.yaml`, bring one "
            f"back with `mdllm archive . --restore <id>` only if live work "
            f"relies on it ({len(corpus.archived)} archived in all; baseline: {why})."]


def _verified_flips_recent(domain: Path) -> list[str]:
    """`verified: true` flips since the last `session-end:` commit (fallback:
    the last 15 commits) — the visibility leg of the quarantine flip
    discipline (verified-flip-enforcement plan). A wrong or rogue flip cannot
    hide when every flip is surfaced where the operator already looks.
    Silent (empty list) when there are none."""
    log = subprocess.run(["git", "log", "--format=%H%x1f%s", "-n", "200"],
                         cwd=domain, capture_output=True, text=True,
                         encoding="utf-8", errors="replace")
    if log.returncode != 0 or not log.stdout.strip():
        return []
    # Split on "\n" only: str.splitlines() also breaks on a stray "\r" inside a
    # subject, leaving a separator-less fragment that cannot unpack.
    commits = [ln.split("\x1f", 1) for ln in log.stdout.split("\n") if "\x1f" in ln]
    base = None
    for h, subj in commits[1:]:  # HEAD itself being a session-end still ends a session
        if subj.startswith("session-end"):
            base = h
            break
    if base is None:
        base = commits[min(15, len(commits) - 1)][0] if len(commits) > 1 else None
    if base is None:
        return []
    flips = subprocess.run(
        ["git", "log", "--format=%h", "--name-only",
         "-G", r"^verified: *[Tt]rue", f"{base}..HEAD"],
        cwd=domain, capture_output=True, text=True,
        encoding="utf-8", errors="replace")
    if flips.returncode != 0:
        return []
    lines: list[str] = []
    sha = None
    seen: set[str] = set()
    for ln in flips.stdout.splitlines():
        ln = ln.strip()
        if not ln:
            continue
        if "/" not in ln and " " not in ln and len(ln) in range(6, 13):
            sha = ln
            continue
        if not ln.endswith(".md") or ln in seen:
            continue
        seen.add(ln)
        f = domain / ln
        if not f.is_file():
            continue  # flipped then deleted/moved — git has the record
        meta, _, _ = parse_frontmatter(f.read_text(encoding="utf-8"))
        if not (meta and meta.get("verified") is True
                and origin_is_external(meta)):
            continue
        by = meta.get("verified_by")
        by = by.strip() if isinstance(by, str) and by.strip() else "UNATTRIBUTED"
        lines.append(f"    - `{meta.get('id') or ln}` @ {sha} (verified_by: {by})")
    return lines


def _declares_tickets(domain: Path) -> bool:
    """Does this workspace run agent-to-agent loops? The ticket type is the
    carrier every such loop uses (standing-watch.md → The Ticket)."""
    try:
        schema = load_schema(domain)
    except Exception:
        return False
    types = schema.get("types") if isinstance(schema, dict) else None
    return isinstance(types, dict) and "ticket" in types


def _floor_status(root: Path) -> str | None:
    """One line when the mechanical floor is absent or stale; None when healthy.

    Why session-start and not just `doctor`: git hooks live in `.git/hooks/`,
    which is NEVER cloned. A domain that is re-cloned (every fresh agent
    session that clones rather than copies) silently loses its git-fs anchor
    and orients perfectly cleanly the next session — the one command that
    would say so, `doctor`, requires already suspecting it. Surfacing it at
    orientation is what makes the domain aware of its own enforcement state.

    Deliberately cheap — presence and body-freshness only, no `git hook run`
    (that stays doctor's deep probe): this runs on every session start.
    Contract bytes come from the leaf — session diagnoses against the
    contract, never against the producer.
    """
    from .hook_contract import (COMMIT_MSG_HOOK_BODY, HOOK_BODY,
                                hook_mdllm_route, resolve_hooks_dir)

    inside = subprocess.run(["git", "rev-parse", "--git-dir"], cwd=root,
                            capture_output=True, text=True,
                            encoding="utf-8", errors="replace")
    if inside.returncode != 0:
        return None  # not a git repo — scaffold/doctor own that case
    hooks_dir = resolve_hooks_dir(root)
    missing = [n for n in ("pre-commit", "commit-msg")
               if not (hooks_dir / n).is_file()]
    if missing:
        return (f"- **Floor: NOT INSTALLED** — missing git {', '.join(missing)} "
                f"hook(s). Mechanical validation is NOT enforced at the commit "
                f"boundary (hooks live in .git/hooks and are never cloned). "
                f"Run `mdllm install-hook .`")
    rel = hook_mdllm_route(root)
    stale = []
    for name, body in (("pre-commit", HOOK_BODY),
                       ("commit-msg", COMMIT_MSG_HOOK_BODY)):
        installed = (hooks_dir / name).read_text(
            encoding="utf-8").replace("\r\n", "\n").strip()
        if installed != body.format(rel=rel).replace("\r\n", "\n").strip():
            stale.append(name)
    if stale:
        return (f"- **Floor: STALE** — {', '.join(stale)} hook body predates the "
                f"current framework; it may not run newer checks. Re-run "
                f"`mdllm install-hook .`")
    return None





_kernel_path = kernel_path


def _kernel_reference(domain: Path) -> str:
    """The path a reader in `domain` can actually open to reach the kernel.

    The kernel is framework state, so a domain-relative `kernel.md` resolves
    to a file that does not exist and the first read fails (field report
    2026-08-13). AGENTS.md already says `{framework_root}/kernel.md`; this
    renders the same fact resolved.
    """
    kernel = _kernel_path()
    try:
        return Path(os.path.relpath(kernel, domain.resolve())).as_posix()
    except ValueError:            # different drive — no relative path exists
        return kernel.as_posix()


def _kernel_integrity(text: str) -> tuple[int, str]:
    """Line count + short digest of the kernel as emitted, so "did it land
    whole" is checkable in-context (the trailer) and on disk (the
    attestation) instead of being a memory claim — the Terra failure mode:
    a load that *executed* but landed truncated produced sincere believed
    compliance that survived a casual grilling (2026-08-19). Normalised to
    `\\n` so the mark survives checkout line-ending differences."""
    normal = text.replace("\r\n", "\n")
    lines = normal.count("\n") + (0 if normal.endswith("\n") else 1)
    return lines, hashlib.sha256(normal.encode("utf-8")).hexdigest()[:12]


_contract_fingerprint = contract_fingerprint


# Evidence classes are ordered only by what additional observation each
# requires.  The producer writes ``emitted``; receipt, reading, application and
# outcome evidence must be added by the observing boundary that establishes
# them, never inferred from this attestation.
SESSION_EVIDENCE_LEVELS = (
    "emitted",
    "received-whole",
    "read-observed",
    "applied-evidence",
    "outcome-validated",
)


_KERNEL_TRAILER = ("[kernel emitted whole — {lines} lines, sha256 {digest}. "
                   "This trailer is the integrity mark: if it is missing, or "
                   "a [truncated] / [contract elided: marker appears in the "
                   "kernel above, the channel cut the emission — read "
                   "`{ref}` in full before acting.]")


def _kernel_emission(domain: Path) -> tuple[list[str], str]:
    """The operative kernel emitted inline, plus the attestation state:
    `whole:<sha12>:<lines>`, `elided`, or `absent`.

    Emission, not instruction — the five-run baseline (2026-08-18/19, two
    vendors, three harnesses, four models): emitted content is read,
    instructed content is economised. Only channels that can carry the
    kernel whole call this; the hook/runner channel defers loudly instead
    (see cmd_session_start), because truncation marked is not landing.
    """
    ref = _kernel_reference(domain)
    kernel = _kernel_path()
    if not kernel.is_file():
        return (["## The operative kernel — MISSING", "",
                 f"`{ref}` does not exist — regenerate it at the framework "
                 f"root (`mdllm kernel`) and re-run; the ritual below is "
                 f"ungoverned without it.", ""], "absent")
    text = kernel.read_text(encoding="utf-8")
    lines, digest = _kernel_integrity(text)
    if len(text) > CONTRACT_SECTION_CHARACTERS:
        return ([f"## The operative kernel — `{ref}`", "",
                 _elide(text, CONTRACT_SECTION_CHARACTERS, ref), ""],
                "elided")
    return ([f"## The operative kernel — `{ref}` (emitted)", "", text,
             _KERNEL_TRAILER.format(lines=lines, digest=digest, ref=ref),
             ""], f"whole:{digest}:{lines}")


# Contract emission bounds. The Tier-0 contract is inherently large (an
# operative kernel plus a domain entry file), so these are generous — but
# they are real: an unbounded emitter fails exactly once, on the domain
# whose entry file grew pathological (Gate 6R: protect every budget, or the
# failure moves to the unprotected one). Per-section, with marked elision
# naming the on-disk path; total output is bounded by construction because
# every unbounded input passes through a bounded section.
CONTRACT_SECTION_CHARACTERS = 48_000


def _elide(text: str, limit: int, read_path: str) -> str:
    if len(text) <= limit:
        return text
    return (text[:limit]
            + f"\n\n[contract elided: {len(text) - limit:,} of {len(text):,} "
              f"characters withheld by the emission bound — read "
              f"`{read_path}` in full before acting past this point]")


def _emit_contract(domain: Path, *, bounded: bool = True) -> list[str]:
    """The Tier-0 contract CONTENT, emitted — injection, not instruction.

    In harnesses with entry-file discovery, AGENTS.md is in context before
    the first action and this emission is redundant (harmlessly so). In a
    harness with none — where a bootstrap assembles the workspace after the
    session has started — an instruction to *go read* the contract loses to
    the live request, and the session gate's attestation would otherwise
    vouch for an emission of ritual, not contract. This emits the contract
    itself: the operative kernel, the entry file, and a reading list derived
    from the filesystem at emission time, which therefore cannot be short
    (the 2026-08-08 field failure: an authored handoff list omitted what the
    domain's own text named, invisibly — the list was the instrument the
    load was checked against).
    """
    from .domain_kernel import routed_prompts, routed_skills, standard_skills

    out = ["# MarkdownLLM — Tier-0 Contract (emitted)", "",
           "This is the contract itself, not a pointer at it. Everything "
           "below is in your context now; the derived list at the end names "
           "what remains on disk for you to read at the moments it states.",
           ""]

    kernel_ref = _kernel_reference(domain)
    kernel = _kernel_path()
    if kernel.is_file():
        text = kernel.read_text(encoding="utf-8")
        out += [f"## The operative kernel — `{kernel_ref}`", "",
                (_elide(text, CONTRACT_SECTION_CHARACTERS, kernel_ref)
                 if bounded else text)]
        if not bounded or len(text) <= CONTRACT_SECTION_CHARACTERS:
            lines_n, digest = _kernel_integrity(text)
            out.append(_KERNEL_TRAILER.format(
                lines=lines_n, digest=digest, ref=kernel_ref))
        out.append("")
    else:
        out += ["## The operative kernel — MISSING", "",
                f"`{kernel_ref}` does not exist — regenerate it at the "
                "framework root (`mdllm kernel`) and re-run. The contract "
                "is incomplete without it and this emission says so rather "
                "than papering over it.", ""]

    agents = domain / "AGENTS.md"
    if agents.is_file():
        agents_text = agents.read_text(encoding="utf-8")
        out += ["## The entry file — `AGENTS.md`", "",
                (_elide(agents_text, CONTRACT_SECTION_CHARACTERS, "AGENTS.md")
                 if bounded else agents_text), ""]
    else:
        out += ["## The entry file — MISSING", "",
                "No `AGENTS.md` at this root: nothing governs this position, "
                "and work here is work outside any domain contract.", ""]

    skills = routed_skills(domain)
    prompts = routed_prompts(domain)
    out += ["## Derived reading list (from the filesystem at emission time)",
            ""]
    if skills:
        out.append("**Domain skills** — the specification and write skills "
                   "are required reading before any write (kernel rule, not "
                   "discretionary); read/workflow skills per session intent:")
        out += [f"- `skills/{s}`" for s in skills]
        out.append("")
    standard = standard_skills(domain)
    if standard:
        out.append("**Workspace skills** — a harness offers each by its "
                   "description; load the one a task matches, or the one a "
                   "workflow stage names, before acting:")
        out += [f"- `skills/{n}/SKILL.md` — {d}" for n, d in standard]
        out.append("")
    if prompts:
        out.append("**Domain prompts** — the entry file's Session Start "
                   "block names when each runs:")
        out += [f"- `prompts/{p}`" for p in prompts]
        out.append("")
    if not skills and not standard and not prompts:
        out.append("_(no `skills/` or `prompts/` files at this root — "
                   "nothing further to route)_")
        out.append("")
    return out


def _write_contract_copy(domain: Path, text: str) -> str | None:
    """Write the full contract emission inside the git dir and return a
    domain-relative reference, or None (best-effort — emission never fails
    on its receipt copy)."""
    try:
        gd = subprocess.run(["git", "rev-parse", "--git-dir"], cwd=domain,
                            capture_output=True, text=True)
        if gd.returncode != 0 or not gd.stdout.strip():
            return None
        target = ((domain / gd.stdout.strip()).resolve()
                  / "mdllm-contract-emission.md")
        target.write_text(text + "\n", encoding="utf-8")
        try:
            return Path(os.path.relpath(target, domain.resolve())).as_posix()
        except ValueError:
            return target.as_posix()
    except Exception:
        return None


def _record_session_attestation(domain: Path, *,
                                contract_emitted: bool = False,
                                kernel_state: str = "",
                                delivery_state: str | None = None) -> None:
    """Record that the Tier-0 contract entered this session, per clone.

    Running session-start IS the mechanical proxy for the contract entering
    the session — this command's output is the contract's operative surface.
    Stored inside the git dir so it is uncommittable by construction;
    `mdllm validate` enforces freshness where the domain declares
    `options: {session_gate: warn|strict}`.

    **Every emitting path must call this.** The attestation attests to
    *emission*, not to a rendering format. When a second rendering existed and
    only one path attested, the gate fired against the harness integration
    that satisfies its own intent — a hook-opened session could never clear
    the gate it was designed to satisfy (field report 2026-08-13). One
    rendering remains today; the rule outlives it.

    Best-effort: orientation must never fail on it, and the gate reports
    absence itself.
    """
    try:
        gd = subprocess.run(["git", "rev-parse", "--git-dir"], cwd=domain,
                            capture_output=True, text=True)
        if gd.returncode == 0 and gd.stdout.strip():
            head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=domain,
                                  capture_output=True, text=True)
            sha = head.stdout.strip() if head.returncode == 0 else "unknown"
            stamp = dt.datetime.now(dt.timezone.utc).isoformat()
            # The contract token records that contract CONTENT was emitted,
            # not only the ritual — the distinction the gate's claim rests on
            # in harnesses with no entry-file injection.  Legacy two-token
            # attestations remain readable, but validation reports that their
            # contract currency is unknown.
            # A kernel token records what the emitter DID with the kernel:
            # whole:<sha12>:<lines> (emitted, checkable), elided (bounded),
            # deferred (hook channel, by design), or absent.  The gate also
            # checks the content fingerprint and surfaces `elided` as a
            # Warning — the remote Cowork evidence (2026-08-19) showed a
            # truncated emission clearing a timestamp-only gate.
            mark = f" kernel={kernel_state}" if kernel_state else ""
            contract_hash = _contract_fingerprint(domain)
            # Evidence levels are deliberately not collapsed.  This producer
            # can prove emission and describe its delivery attempt; it cannot
            # prove that a model read, applied, or complied with the contract.
            delivery = delivery_state or (
                "full-contract" if contract_emitted else
                ("kernel-whole" if kernel_state.startswith("whole:")
                 else kernel_state or "digest-only"))
            evidence = (f" contract={contract_hash} evidence=emitted "
                        f"delivery={delivery}")
            ((domain / gd.stdout.strip()).resolve() / "mdllm-attest").write_text(
                f"{stamp} {sha}{mark}{evidence}\n", encoding="utf-8")
    except Exception:
        pass










def _fired_by_thing(domain: Path, corpus=None):
    """{thing_id: [condition, ...]} for every trigger the floor evaluated as
    fired, plus the upcoming/horizon/skipped/self-answering buckets. The
    floor already computes this; session-start simply stopped asking — which
    is why the most urgent thing in a domain could be absent from the one
    output the operator always reads. `upcoming` (≤30d look-aheads) is
    carried SEPARATELY and must never be folded into `fired` — the v3.29.0
    conflation made a quiet domain read as a domain under pressure."""
    try:
        from .triggers import evaluate
        hits, upcoming, horizon, skipped, selfanswer = evaluate(domain, corpus)
    except Exception:
        return {}, [], [], [], []
    fired: dict[str, list[str]] = {}
    for h in hits:
        tid, _, rest = h.partition(": ")
        # Drop the `-> action` tail: the action is the *derivation*, retrievable
        # via --why. The line here says what matured, not what to do about it.
        fired.setdefault(tid.strip(), []).append(rest.split(" -> ")[0].strip())
    return fired, upcoming, horizon, skipped, selfanswer












def cmd_session_start(args) -> int:
    domain = Path(args.path).resolve()

    # A significant/full-corpus read is longer than one command and cannot be
    # made atomic by hoping HEAD stays still.  Session-start emits a full base
    # commit below; this narrowly-scoped check is the application boundary an
    # agent calls immediately before writing conclusions derived from that
    # immutable view.  Only a full object id is accepted: a moving branch name
    # or abbreviated id would weaken the very claim this check makes.
    expected_head = getattr(args, "assert_head", None)
    if expected_head is not None:
        expected = str(expected_head).strip().lower()
        if not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", expected):
            print("mdllm: --assert-head requires one full 40- or 64-hex "
                  "commit id")
            return 2
        try:
            snapshot = RepositoryView.commit(domain, expected)
            if snapshot.commit_sha != expected:
                # Defensive for future Git object formats: the supplied full
                # id must resolve to itself, not merely to some accepted name.
                print("mdllm: --assert-head did not resolve to the supplied "
                      "full commit id")
                return 2
            snapshot.assert_head_unchanged()
        except RepositoryHeadMoved as exc:
            print(f"mdllm: long-read base moved — expected commit:{exc.expected}; "
                  f"current commit:{exc.actual}. Reconcile before writing.")
            return 1
        except RepositoryViewError as exc:
            print(f"mdllm: cannot verify long-read base: {exc}")
            return 2
        print(f"long-read view current: commit:{expected}")
        return 0

    try:
        long_read_view = RepositoryView.commit(domain)
    except RepositoryViewError:
        long_read_view = None
    agents = domain / "AGENTS.md"
    meta = {}
    agents_text = ""
    if agents.is_file():
        try:
            agents_text = agents.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            raise SystemExit(
                f"mdllm: session-start cannot read AGENTS.md as UTF-8 — {exc}")
        meta, _, agents_error = parse_frontmatter(agents_text, source=agents)
        if agents_error:
            raise SystemExit(
                "mdllm: session-start refused invalid AGENTS.md frontmatter — "
                f"{agents_error}")
        meta = meta or {}

    # --contract: inject the Tier-0 contract content ahead of orientation.
    # Ordering is the point — the contract governs how the orientation below
    # is read and acted on, so it enters context first. Never part of the
    # hook lifecycle bindings (their output budget is two orders of magnitude
    # too small); this mode exists for bootstraps and adapterless harnesses
    # where nothing injects the entry file.
    emit_contract = bool(getattr(args, "contract", False))
    # --kernel / --digest: the one emission split in two, for a channel whose
    # inline ceiling sits just above the whole — a Claude Code slash command
    # injects each `!` block separately (~30k characters apiece), and the
    # single emission measured 27.2k on 2026-10-17 with one busy digest
    # between it and the overflow-to-file that recreates the hook channel's
    # failure. `--kernel` is content only: no ritual, no attestation.
    # `--digest` is the ritual, attesting that the kernel went in its own
    # block — step 1 names the trailer to check, never a read to perform.
    kernel_only = bool(getattr(args, "kernel", False))
    digest_only = bool(getattr(args, "digest", False))
    if sum((emit_contract, kernel_only, digest_only)) > 1:
        print("mdllm: --contract, --kernel and --digest are separate modes — "
              "pass one")
        return 2
    if kernel_only:
        block, _ = _kernel_emission(domain)
        print("\n".join(block))
        return 0

    # The kernel is EMITTED, not instructed, on every channel that can carry
    # it whole — the five-run baseline (session-start-hardening Phase 0):
    # emitted content is read; instructed content is economised. The one
    # channel that cannot is the hook/runner path (2,200-character budget,
    # two orders of magnitude below the kernel); the runner marks itself via
    # MDLLM_LIFECYCLE_CHANNEL and gets a loud, checkable deferral instead —
    # a partial kernel, even with elision marked, recreates the
    # believed-loaded failure (truncation marked is not landing).
    runner_channel = bool(os.environ.get("MDLLM_LIFECYCLE_CHANNEL"))
    out: list[str] = []
    receipt_contract: list[str] = []
    contract_prefix_lines = 0
    kernel_state = ""
    if emit_contract:
        contract_block = _emit_contract(domain)
        receipt_contract = _emit_contract(domain, bounded=False)
        out += contract_block
        contract_prefix_lines = len(contract_block)
        _, kernel_state = _kernel_emission(domain)
    elif digest_only:
        kernel_state = "separate"
    elif runner_channel:
        kernel_state = "deferred"
    else:
        block, kernel_state = _kernel_emission(domain)
        out += block

    kernel_ref = _kernel_reference(domain)
    if emit_contract or kernel_state.startswith("whole"):
        step1 = (f"1. Load `{kernel_ref}` (operative kernel). Already "
                 f"emitted above — loaded; do not re-read.")
    elif kernel_state == "deferred":
        kernel_file = _kernel_path()
        if kernel_file.is_file():
            lines_n, digest = _kernel_integrity(
                kernel_file.read_text(encoding="utf-8"))
            step1 = (f"1. **Kernel NOT emitted** (hook channel budget) — "
                     f"read `{kernel_ref}` END TO END before acting on "
                     f"anything below: {lines_n} lines, sha256 {digest}. "
                     f"A read that cannot account for both did not land "
                     f"whole.")
        else:
            step1 = (f"1. Load `{kernel_ref}` (operative kernel) — MISSING; "
                     f"regenerate at the framework root (`mdllm kernel`).")
    elif kernel_state == "separate":
        kernel_file = _kernel_path()
        if kernel_file.is_file():
            lines_n, digest = _kernel_integrity(
                kernel_file.read_text(encoding="utf-8"))
            step1 = (f"1. The operative kernel was emitted in its own block "
                     f"ahead of this digest (`session-start --kernel`) — "
                     f"loaded if that block ends with its integrity trailer "
                     f"({lines_n} lines, sha256 {digest}); if the trailer is "
                     f"missing or a [truncated] marker appears in it, read "
                     f"`{kernel_ref}` END TO END before acting on anything "
                     f"below.")
        else:
            step1 = (f"1. Load `{kernel_ref}` (operative kernel) — MISSING; "
                     f"regenerate at the framework root (`mdllm kernel`).")
    elif kernel_state == "elided":
        step1 = (f"1. The kernel above was ELIDED at the emission bound — "
                 f"read `{kernel_ref}` in full past the elision mark before "
                 f"acting.")
    else:  # absent
        step1 = (f"1. Load `{kernel_ref}` (operative kernel) — MISSING; "
                 f"regenerate at the framework root (`mdllm kernel`).")

    out += ["# MarkdownLLM — Session Start (run before the user's first request)", "",
           "The live request will pull you toward itself; do these first, then await intent:",
           step1,
           "2. Act on the version + velocity (backward) and open-loops (forward) status below.",
           "3. Surface the fired triggers below to the user; judge the ones the "
           "floor could not evaluate.", ""]

    # The one question the operator is owed (proposals.py): above every
    # status line, because the hook channel cuts the digest's tail and a line
    # among many is the form the record shows being skipped. Nothing in an
    # unattended session; never fails startup.
    try:
        from .proposals import session_lines as _question
        out += _question(domain)
    except clock.PinRefused as exc:
        out.append(clock.refused_section("Question for the operator", exc))
    except Exception as exc:
        out.append(f"- **Question for the operator:** could not be read "
                   f"({exc.__class__.__name__}) — `mdllm proposals .`")

    if long_read_view is not None and long_read_view.commit_sha is not None:
        base = long_read_view.commit_sha
        out += [
            f"- **Significant-read base:** `commit:{base}` — pin any full-corpus "
            "or other long read to these immutable bytes. Immediately before "
            "writing conclusions from it, run "
            f"`mdllm session-start . --assert-head {base}`; moved HEAD is a "
            "reconciliation stop, not permission to apply a mixed snapshot. "
            "This names and checks byte currency; it does not prove model reading "
            "or adherence.",
            "",
        ]

    # The active done file lands here, ahead of every status line, once the
    # corpus is scanned below: after a clear or a compact (both fire this
    # hook) the session restarts from the file, not from memory
    # (thing.md → Done Files).
    done_at = len(out)

    fr = meta.get("framework_root")
    if (domain / ".markdownllm").is_file():
        # This IS a framework root (it carries the sentinel), not a downstream
        # domain — `framework_root: .` points at itself, so the domain
        # version-check does not apply.
        domain_sentinel = domain / ".markdownllm"
        try:
            sentinel_data = load_version_sentinel(
                domain_sentinel.read_text(encoding="utf-8"),
                source=domain_sentinel)
        except (OSError, UnicodeError, yaml.YAMLError) as exc:
            raise SystemExit(
                "mdllm: session-start refused invalid/unreadable framework "
                f"sentinel {domain_sentinel} — {exc}")
        fv = str(sentinel_data.get("version"))
        out.append(f"- **Version:** framework root (v{fv}) — not a downstream domain; "
                   f"no refresh applies.")
    elif not fr:
        out.append("- **Version:** n/a — no `framework_root` in AGENTS.md.")
    else:
        sentinel = (domain / fr).resolve() / ".markdownllm"
        if not sentinel.is_file():
            out.append(f"- **Version:** unknown — `framework_root` `{fr}` has no .markdownllm.")
        else:
            try:
                sentinel_data = load_version_sentinel(
                    sentinel.read_text(encoding="utf-8"), source=sentinel)
            except (OSError, UnicodeError, yaml.YAMLError) as exc:
                raise SystemExit(
                    "mdllm: session-start refused invalid/unreadable framework "
                    f"sentinel {sentinel} — {exc}")
            fv = str(sentinel_data.get("version"))
            seen = str(meta.get("framework_version_seen", ""))
            if not seen:
                out.append(f"- **Version: STALE** — framework v{fv}; domain has no "
                           f"`framework_version_seen`. Run `mdllm refresh .` and adopt.")
            elif version_tuple(seen) != version_tuple(fv):
                out.append(f"- **Version: MISMATCH** — framework v{fv}; domain last saw "
                           f"v{seen}. Validate the domain, then `mdllm refresh .` → adopt "
                           f"→ `--seal`.")
            else:
                out.append(f"- **Version: in sync** (framework v{fv}).")

    # Enforcement state before content state: if the floor is not actually
    # installed, everything below it is unenforced. Quiet when healthy.
    floor = _floor_status(domain)
    if floor:
        out.append(floor)
    # The seat (the-seat Phase 1): who sits in this clone, and whether a turn
    # it committed never left. Two constant git spawns; the loop signal is
    # the schema's `ticket` type, read from disk, so the corpus scan below
    # stays the one scan.
    # The stall ring (the-seat, the ring) rides the same two reads: a turn
    # unpublished or a ticket unanswered past the window is an attention
    # line here, not only a count.
    from .seat import seat_lines
    out.extend(seat_lines(domain, loops=_declares_tickets(domain)))
    # History before velocity: a shallow clone makes velocity read low and
    # the stall section vanish, silently (clone_depth.py — the first cloud
    # session showed `0 · 3 · 21 · 17` and no stalls against a true
    # `44 · 14 · 21 · 17` with eleven). Say it before the figures it corrupts.
    depth = clone_depth(domain)
    if depth.truncated:
        out.append(f"- **History: SHALLOW** — {shallow_warning_text(depth)}. "
                   f"Velocity and stall lines below are NOT trustworthy until "
                   f"then.")

    # One worktree scan and ONE `things/` history walk shared by every
    # consumer below — stall lines, retrospective cadence, forward
    # orientation, velocity, and trigger evaluation each rescanned the same
    # corpus (four scans; the parameter existed but no caller passed it) and
    # re-walked the same history (five full walks at ~350ms+ per git spawn).
    try:
        session_corpus, _ = scan(domain)
    except Exception:
        session_corpus = None
    things_hist = _things_history(domain)
    try:
        from .done import emit_lines as _done_lines
        out[done_at:done_at] = _done_lines(domain, session_corpus)
    except Exception:
        pass  # advisory — session start never fails on it

    velocity = _velocity_signal(domain, things_hist)
    out.append(f"- **Velocity:** {velocity}")

    stalls = _stall_lines(domain, session_corpus, things_hist)
    if stalls:
        out.append(f"- **Stalled past the {_STALL_DAYS}-day line "
                   f"({len(stalls)}):** critical/high work whose file has "
                   f"not moved — looks active, is not:")
        out.extend(f"    - {s}" for s in stalls)

    flips = _verified_flips_recent(domain)
    if flips:
        out.append(f"- **Verified flips since last session ({len(flips)}):** "
                   f"external things marked human-verified — confirm each is real:")
        out.extend(flips)

    if agents.is_file():
        _, drifted = domain_kernel_status(
            agents_text,
            build_domain_kernel_blocks(domain, meta))
        if drifted:
            out.append(f"- **Domain kernel: DRIFT** in {', '.join(drifted)} — run "
                       f"`mdllm domain-kernel .` and commit.")

    # Retrospective cadence, computed once and emitted below at its own
    # position.
    retrospective_due: list[str] = []
    if session_corpus is not None:
        try:
            from .validation import retrospective_findings as _retro
            things_dates = ([d for d, _, _ in things_hist.commits]
                            if things_hist is not None else None)
            retrospective_due = [
                f.message for f in _retro(domain, session_corpus,
                                          things_dates=things_dates)]
        except Exception:
            retrospective_due = []  # advisory only — session start never fails on it

    # What the last unattended run left for the operator (the one reader of
    # the clone's local dispatch directory, dispatch_inbox.py): results a
    # background job addressed here, the newest scheduled check's fired
    # lines, a launch that did not return, the newest digest's seat items.
    # Session start is the one moment that fires every time, so it is where
    # a background run's output is delivered. Bounded; quiet when empty;
    # never fails startup.
    try:
        from .dispatch_inbox import section_lines as _inbox_lines
        out.extend(_inbox_lines(domain))
    except Exception:
        pass

    out.extend(_orient_forward(domain, session_corpus))
    out.extend(_cue_lines(domain, session_corpus))
    out.extend(_archive_lines(session_corpus))
    # The let-go list (the-reckoning-is-the-digestion-beat-2026-10-05; moved
    # here from the unattended run on 2026-12-05, the operator's approval):
    # what the reckoning found finished, by id, with the question the live
    # agent asks. Advisory; never fails startup.
    if session_corpus is not None:
        try:
            from .reckon import let_go_lines, reckon_report
            _rep = reckon_report(
                domain, session_corpus, triggers=False,
                touch=(things_hist.touch if things_hist is not None else {}))
            out.extend(let_go_lines(_rep))
        except clock.PinRefused as exc:  # name the cause; do not drop silently
            out.append(clock.refused_section("Let go?", exc))
        except Exception:
            pass

    # Trigger evaluation, mechanically — session start is the primary
    # evaluation point (trigger-specification.md); until v3.24.0 this emitter
    # only *instructed* the agent to evaluate, so the most urgent thing in a
    # domain could be absent from the one output the operator always reads
    # (2026-08-01 estate sweep). Fired hits verbatim from the same evaluator
    # `mdllm triggers` runs; horizon and not-evaluable compressed to counts —
    # quiet when healthy, one line when not.
    fired, upcoming, horizon, skipped, selfanswer = _fired_by_thing(
        domain, session_corpus)
    if fired:
        out.append(f"- **Triggers fired ({sum(len(v) for v in fired.values())}):**")
        for tid in sorted(fired):
            for reason in fired[tid]:
                out.append(f"    - `{tid}`: {reason}")
    else:
        out.append("- **Triggers:** none currently true.")
    if upcoming:
        # Look-aheads are a separate bucket by construction — labelling them
        # "fired" is how a quiet domain reads as a domain under pressure
        # (2026-08-08 field evidence; the fix is the label, not the listing).
        out.append(f"- **Upcoming (within 30d — not yet fired) "
                   f"({len(upcoming)}):**")
        for _, line in sorted(upcoming):
            tid, _, rest = line.partition(": ")
            out.append(f"    - `{tid.strip()}`: {rest.split(' -> ')[0].strip()}")
    tail = []
    if horizon:
        tail.append(f"{len(horizon)} beyond the 30-day horizon")
    if skipped:
        tail.append(f"{len(skipped)} not mechanically evaluable — yours to judge")
    if tail:
        out.append(f"    ({'; '.join(tail)} — `mdllm triggers .` for the full evaluation)")
    if selfanswer:
        # The pattern six armed triggers wore at once in one live domain: an
        # action text that already answers the condition, still set to fire
        # on a future date — it will fire on its own answer. Heuristic cue;
        # the disarm/re-condition judgement stays the agent's.
        out.append(f"- **Self-answering armed triggers ({len(selfanswer)}):** "
                   f"armed on a future date while the action text already "
                   f"answers the condition — each wants disarming or "
                   f"re-conditioning:")
        out.extend(f"    - {s}" for s in selfanswer)

    # Retrospective cadence at the moment it can be acted on (estate-cadence-
    # cluster Phase 2): the v3.24.0 sensor fired only in `validate` — mid-commit,
    # the moment of least receptivity — so the debt reached the operator through
    # feel instead of the floor (change-reconciliation.md routes every missed
    # cue to the retrospective; a net-beneath-the-net with no clock is down
    # exactly when the cue-missing rate is highest). Same check, surfaced at
    # t=0. Quiet when healthy — young and dormant domains stay silent.
    for message in retrospective_due:
        out.append(f"- **Retrospective cadence:** {message}")

    text = "\n".join(out)
    delivery_state: str | None = None
    if digest_only:
        delivery_state = "kernel-separate"
    if emit_contract:
        # Receipt path (cowork-remote-phase5-evidence-2026-08-19 F1/F2): a
        # harness may preview-truncate a large emission in its transcript
        # display — 76.4 KB became a ~2 KB preview and receipt required
        # manual recovery. The full emission is therefore also written to
        # disk (inside the git dir: uncommittable by construction) and named
        # in-band, so recovery is one file read on any harness — Read is
        # every harness's native full-content channel.
        # The transcript is intentionally bounded.  The receipt is not: it
        # replaces only the bounded Tier-0 prefix with the complete source
        # bytes, retaining the session-start digest that followed it.
        receipt_text = "\n".join(
            receipt_contract + out[contract_prefix_lines:])
        copy_ref = _write_contract_copy(domain, receipt_text)
        contract_complete = (_kernel_path().is_file()
                             and (domain / "AGENTS.md").is_file())
        preview_elided = "[contract elided:" in "\n".join(
            out[:contract_prefix_lines])
        if not contract_complete:
            delivery_state = "contract-incomplete"
        elif copy_ref:
            delivery_state = "full-contract-receipt-available"
        elif not preview_elided:
            delivery_state = "full-contract-inline"
        else:
            delivery_state = "contract-elided"
        if copy_ref:
            text += ("\n\n[receipt: this emission is also on disk at "
                     f"`{copy_ref}` — if any [truncated] or [contract "
                     "elided: marker appears above, read that file in full "
                     "instead of trusting the preview]")
    _record_session_attestation(
        domain, contract_emitted=emit_contract, kernel_state=kernel_state,
        delivery_state=delivery_state)
    print(text)
    return 0
