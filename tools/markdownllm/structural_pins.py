"""Structural commit pins must name a commit that exists.

A structural pin is the one class of field the floor cannot check by parsing:
it is a *transcribed* identifier, and a wrong SHA is byte-indistinguishable
from a right one to any reader, human or model
(`a-transcribed-identifier-is-unverifiable-by-reading`).  The seams sprint
mistranscribed two pins in two days — one caught by hand, one that survived
five commits — which is the evidence that promoted this from the coherence
backlog into the floor.

`definition_commit` was already resolved at validation (workflow revision
binding, validation.py); `informed_by` commits were resolved only when
`mdllm provenance` was run on demand, so the commit boundary accepted a pin
that named no commit.  This closes that gap for every LOCAL pin the
structural-reference registry declares, and only those: the registry decides
the field set, this module decides nothing but resolvability.

Three properties make this checkable rather than judgement in mechanical
clothing:

* **Same builder.** The authority is git's own object database and history,
  so the check cannot disagree with truth and no suppression list is possible.
  An object on this disk is not enough: a rebase leaves the old commit there,
  where it resolves for this clone only, so a resolved pin must also be
  reachable from the history this validation stands on (``_history_findings``).
* **One batched consultation.** Every pin in a corpus is resolved by a single
  `git cat-file --batch-check` process, not one subprocess per pin.
* **Honest degradation.** Where git cannot be consulted the check says it
  could not look; it never reports a clean corpus it did not read
  (`a-check-run-where-it-cannot-see-mints-a-false-finding`).

**On severity, and its relation to `mdllm provenance`.**  Provenance grades an
*already-committed* chain by whether it is still traceable: an unreachable pin
whose cited input is still in the corpus is a Warning there, because the
reasoning survives a stale anchor.  This check answers a different question at
a different moment — *is this candidate's pin a commit at all* — where the
overwhelmingly likely cause is a transcription error the author can fix in the
same edit.  That is Error severity: fix now, at the boundary.  The two are
deliberately not the same number.

**The cost this design accepts, recorded rather than discovered later.**  A
history rewrite re-hashes every commit, so it invalidates every pin in the
corpus at once — including pins on terminal things — and the floor would then
block until each is re-pinned.  That is a real bill, and it is the honest one:
after a rewrite those pins genuinely name nothing, and a check that stayed
quiet about them would be asserting a traceability the repository no longer
has.  The remedy stays performable for a terminal thing (a pin is a factual
reference, not a state claim — you look the commit up and correct it), which
is what keeps this inside the backlog's standing scoping test.

Why `git cat-file --batch-check` rather than a literal batched `git rev-parse`:
rev-parse over many revisions is not line-oriented — it aborts at the first
unresolvable argument and never reports the rest, so a corpus with two bad
pins would surface one.  `--batch-check` emits exactly one answer line per
input line, in order, and exits 0 whatever it finds.  It is the same batched
primitive `RepositoryView.prefetch` already uses, and it satisfies the
one-process constraint the design is explicit about.
"""

from __future__ import annotations

import os
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from .clone_depth import UNSHALLOW_REMEDY, clone_depth
from .model import Corpus, Finding, SEV_ERROR, SEV_WARNING
from .repository_view import RepositoryViewMode
from .structural_refs import CommitPinScope, iter_commit_pins

#: Label for the corpus-level finding that reports a degraded consultation.
#: Not a thing id — the same convention `framework-version` and
#: `retrospective-cadence` already use for corpus-scoped findings.
PIN_SUBJECT = "structural-pins"

RESOLVED, UNRESOLVED, UNANSWERED = "resolved", "unresolved", "unanswered"


@dataclass(frozen=True)
class PinConsultation:
    """What one batched consultation of git established, and what it did not.

    ``obstacle`` is the null-result primitive made explicit: ``None`` means
    git was asked and answered, any other value means this run could not look
    and its silence about a pin is not evidence about that pin.
    """

    status: dict[str, str]
    obstacle: str | None = None
    #: The full object id each resolved pin peeled to, so a later question
    #: (is it in history?) is asked of the commit, not of the spelling.
    oids: dict[str, str] = field(default_factory=dict)
    #: The repository git was asked in, so later questions need not find it again.
    repo: Path | None = None

    def of(self, pin: str) -> str:
        return self.status.get(pin, UNANSWERED)


#: Replace refs and grafts are local: they are not fetched by default, so a
#: history they rewrite is one no other clone sees. Every question here is
#: asked of the history as it is published.
_GIT_ENV = {**os.environ, "GIT_NO_REPLACE_OBJECTS": "1"}


def _git(root: Path, args: list[str], stdin: str | None = None):
    """Run git, returning the completed process, or None if it cannot run.

    A missing git binary raises OSError from ``subprocess.run``; swallowing it
    here is what lets the caller report "could not look" instead of crashing
    the whole validation pass on an environment fact.
    """
    try:
        return subprocess.run(["git", *args], cwd=root, input=stdin,
                              capture_output=True, text=True,
                              encoding="utf-8", errors="replace",
                              env=_GIT_ENV)
    except OSError:
        return None


def repository_root(root: Path) -> Path | None:
    """The Git worktree root owning ``root``, or None if there is none.

    A corpus is often a nested slice of its repository — the framework's
    example corpora are the live case — and a pin in that slice names a commit
    in the owning repository, not in the slice.
    """
    out = _git(root, ["rev-parse", "--show-toplevel"])
    if out is None or out.returncode != 0 or not (out.stdout or "").strip():
        return None
    return Path(out.stdout.strip()).resolve()


def _sendable(pin: str) -> bool:
    """Whether a pin can be a line of the batch request.

    `--batch-check` reads one revision per line, so a value carrying
    whitespace could otherwise inject additional request lines and desynchronise
    the positional answer mapping.  Such a value also cannot be a commit id, so
    refusing to send it loses nothing: it is reported unresolved, which it is.
    """
    return bool(pin) and not any(ch.isspace() for ch in pin)


def consult_git(root: Path, pins: list[str]) -> PinConsultation:
    """Resolve every pin in ``pins`` with one git process.

    Answers are mapped positionally: `--batch-check` emits exactly one line per
    request line, in order.  Any pin left without an answer stays
    ``UNANSWERED`` rather than being read as either outcome.
    """
    status: dict[str, str] = {}
    oids: dict[str, str] = {}
    askable: list[str] = []
    for pin in pins:
        if _sendable(pin):
            askable.append(pin)
            status[pin] = UNANSWERED
        else:
            status[pin] = UNRESOLVED
    if not askable:
        # Every pin already has a verdict; git was never needed, so this is a
        # complete answer rather than a degraded one.
        return PinConsultation(status)

    repo = repository_root(root)
    if repo is None:
        return PinConsultation(
            status, "no Git repository owns this corpus (or git is unavailable)")

    request = "".join(f"{pin}^{{commit}}\n" for pin in askable)
    out = _git(repo, ["cat-file", "--batch-check"], stdin=request)
    if out is None:
        return PinConsultation(status, "git could not be executed")
    if out.returncode != 0:
        detail = (out.stderr or "").strip().splitlines()
        return PinConsultation(
            status, f"git cat-file failed: {detail[0] if detail else 'no detail'}")

    for pin, line in zip(askable, (out.stdout or "").splitlines()):
        fields = line.split()
        # Success is `<oid> commit <size>`; every failure form (`missing`,
        # `ambiguous`, `dangling`, ...) echoes the request and names the
        # obstacle instead. Only an actual commit counts as resolved.
        if len(fields) == 3 and fields[1] == "commit":
            status[pin] = RESOLVED
            oids[pin] = fields[0].lower()
        else:
            status[pin] = UNRESOLVED
    return PinConsultation(status, oids=oids, repo=repo)


#: Files in a git dir that mean history is being rewritten or replayed right
#: now. While one is present a pin to a commit outside the current history may
#: be one the operation has not reached yet, so the check says it cannot decide.
_REWRITE_MARKERS = ("rebase-merge", "rebase-apply", "CHERRY_PICK_HEAD",
                    "REVERT_HEAD", "sequencer")


@dataclass(frozen=True)
class HistoryReading:
    """The commits reachable from the tips this validation stands on.

    ``commits`` is None when the history could not be listed; ``undecided``
    then names why. ``rewriting`` names an operation in progress, during
    which a pin outside the listed history is not judged.
    """

    commits: frozenset[str] | None
    undecided: str | None = None
    rewriting: str | None = None
    tip: str = "HEAD"


def read_history(repo: Path, tip: str | None) -> HistoryReading:
    """Every commit reachable from ``tip`` (HEAD by default), with MERGE_HEAD.

    A merge being concluded holds the other side's commits as MERGE_HEAD
    before the merge commit exists, so a pin brought in by the merge is in the
    history the commit will have. Two spawns: the git dir, and one rev-list.
    """
    out = _git(repo, ["rev-parse", "--absolute-git-dir"])
    if out is None or out.returncode != 0 or not (out.stdout or "").strip():
        return HistoryReading(None, "the git directory could not be read")
    git_dir = Path(out.stdout.strip())
    rewriting = None
    tips = [tip or "HEAD"]
    if tip is None:
        busy = [m for m in _REWRITE_MARKERS if (git_dir / m).exists()]
        if busy:
            rewriting = (f"history is being rewritten or replayed ({busy[0]} "
                         f"present), so a commit outside it may be one the "
                         f"operation has not reached yet")
        merge_head = git_dir / "MERGE_HEAD"
        if merge_head.is_file():
            tips += [line.strip() for line in
                     merge_head.read_text(encoding="utf-8").splitlines()
                     if line.strip()]
    listed = _git(repo, ["rev-list", *tips, "--"])
    if listed is None or listed.returncode != 0:
        return HistoryReading(None, "the history could not be listed (no "
                                    "commit yet, or git failed)")
    return HistoryReading(frozenset(
        line.strip().lower() for line in (listed.stdout or "").splitlines()
        if line.strip()), rewriting=rewriting, tip=tips[0])


def _holders(repo: Path, oid: str) -> list[str]:
    """The branches, remote-tracking branches and tags whose history holds ``oid``."""
    out = _git(repo, ["for-each-ref", "--contains", oid, "--format=%(refname)",
                      "refs/heads", "refs/remotes", "refs/tags"])
    if out is None or out.returncode != 0:
        return []
    return [r.strip() for r in (out.stdout or "").splitlines() if r.strip()]


#: How far back from the tip a rewritten copy of a commit is looked for.
_EQUIVALENT_SEARCH = 2000


def _same_change_in_history(repo: Path, oid: str,
                            reading: HistoryReading) -> str | None:
    """The one commit in history carrying the same patch as ``oid``, if any.

    A rebase or a reworded amend keeps the patch, so ``git patch-id`` names
    its copy; two commits that merely share a subject are not the same
    change. Looked for only between the fork point and the tip. Four spawns,
    and only for a pin already outside history.
    """
    base = _git(repo, ["merge-base", oid, reading.tip])
    if base is None or base.returncode != 0 or not (base.stdout or "").strip():
        return None
    fmt = "--format=commit %H"
    old = _git(repo, ["log", "-1", "-p", "--no-color", fmt, oid, "--"])
    new = _git(repo, ["log", "-p", "--no-color", "--no-merges",
                      f"--max-count={_EQUIVALENT_SEARCH}", fmt,
                      f"{base.stdout.strip()}..{reading.tip}", "--"])
    if old is None or new is None or old.returncode or new.returncode:
        return None
    ids = _git(repo, ["patch-id", "--stable"],
               stdin=(old.stdout or "") + (new.stdout or ""))
    if ids is None or ids.returncode != 0:
        return None
    by_commit: dict[str, str] = {}
    for line in (ids.stdout or "").splitlines():
        parts = line.split()
        if len(parts) == 2:
            by_commit[parts[1].lower()] = parts[0]
    wanted = by_commit.get(oid)
    if wanted is None:
        return None
    hits = [c for c, pid in by_commit.items()
            if pid == wanted and c != oid and reading.commits
            and c in reading.commits]
    return hits[0] if len(hits) == 1 else None


def _history_findings(repo: Path, tip: str | None,
                      resolved: list[tuple[str, str, str, str]]) -> list[Finding]:
    """Pins that name a real commit this repository's history does not hold.

    The object can stay in this clone's store after a rebase, an amend or a
    deleted branch, long after every ref has moved past it, so existence
    alone passes a pin no other clone can resolve (decf609c, d9a3655a).
    ``resolved`` holds (thing, field label, pin, full oid).
    """
    if not resolved:
        return []
    reading = read_history(repo, tip)
    if reading.commits is None:
        return [Finding(
            SEV_WARNING, PIN_SUBJECT,
            f"{len(set(p for _, _, p, _ in resolved))} structural commit pin(s) "
            f"were not checked against this repository's history: "
            f"{reading.undecided} — this run cannot tell whether other clones "
            f"can resolve them")]
    outside = [r for r in resolved if r[3] not in reading.commits]
    if not outside:
        return []
    if reading.rewriting:
        return [Finding(
            SEV_WARNING, PIN_SUBJECT,
            f"{len(set(p for _, _, p, _ in outside))} structural commit pin(s) "
            f"name commits outside this branch's history, and "
            f"{reading.rewriting} — re-validate when it is done")]
    findings: list[Finding] = []
    judged: dict[str, tuple[list[str], str | None]] = {}
    for name, label, pin, oid in outside:
        if oid not in judged:
            holders = _holders(repo, oid)
            local = [h for h in holders
                     if h.startswith(("refs/heads/", "refs/tags/"))]
            same = (None if local
                    else _same_change_in_history(repo, oid, reading))
            judged[oid] = (holders, same)
        holders, same = judged[oid]
        if not holders:
            way_out = (f"the same change is in history as `{same}` — re-pin "
                       f"to it" if same else
                       "find the commit as it is in history and re-pin from "
                       "`git rev-parse`")
            findings.append(Finding(
                SEV_ERROR, name,
                f"`{label}` pin `{pin}` names a commit that no branch or tag "
                f"holds: it is in this clone's object store, and a clone of "
                f"the branches and tags will not have it — {way_out}"))
        elif same:
            findings.append(Finding(
                SEV_ERROR, name,
                f"`{label}` pin `{pin}` names a copy this branch has rewritten: "
                f"the same change is in history as `{same}`, and only "
                f"{', '.join(f'`{h}`' for h in holders[:3])} still holds the "
                f"old one, which the next forced push removes — re-pin to "
                f"`{same}`"))
        else:
            findings.append(Finding(
                SEV_WARNING, name,
                f"`{label}` pin `{pin}` is not in this branch's history; it is "
                f"held by {', '.join(f'`{h}`' for h in holders[:3])} — other "
                f"clones resolve it only while that ref is published there, "
                f"and not if it is rewritten"))
    return findings


def structural_pin_findings(root: Path, corpus: Corpus) -> list[Finding]:
    """Every local structural pin in ``corpus`` must name a real commit.

    Quiet when there is nothing to check: a corpus declaring no local pin gets
    no finding, in a Git repository or out of one.  There is then no absence to
    misread — the check made no claim because there was nothing to claim about.
    """
    declared: list[tuple[str, str, str]] = []  # (thing, field label, pin)
    # Pins another check already resolves (`definition_commit`): asked only
    # whether they are in history, so one wrong pin is not reported twice.
    history_only: list[tuple[str, str, str]] = []
    for thing in corpus.things:
        name = thing.id or thing.path.name
        for pin in iter_commit_pins(thing.meta):
            if pin.scope is not CommitPinScope.LOCAL:
                continue
            (history_only if pin.resolved_elsewhere else declared).append(
                (name, pin.field, pin.pin))
    # The archive register's pins (archive-into-git): each row's
    # `archived_from` is a local commit pin like any other, read from
    # `git rev-parse` when the archive was applied, and resolved here.
    for row in sorted(corpus.archived.values(), key=lambda r: r.id):
        declared.append((row.id, "archive register `archived_from`",
                         row.archived_from))
    if not declared and not history_only:
        return []

    unique = list(dict.fromkeys(pin for _, _, pin in declared + history_only))
    # A corpus may be a nested slice of its repository (the example corpora are
    # the live case), so start the repository walk where the view was bound —
    # the same discovery `WorkflowDefinitionResolver` performs for the same
    # reason.
    origin = corpus.view.root if corpus.view is not None else Path(root)
    consultation = consult_git(Path(origin).resolve(), unique)
    # In a shallow clone "no such commit" is not evidence: the pin may name a
    # real commit below the boundary (clone_depth.py — 148 false Errors in the
    # first cloud session that hit it). Resolved pins stay resolved; the rest
    # are reported as could-not-look, never as transcription errors.
    depth = clone_depth(Path(origin).resolve())
    shallow_unresolved: set[str] = set()

    findings: list[Finding] = []
    unanswered: set[str] = set()
    resolved: list[tuple[str, str, str, str]] = [
        (name, label, pin, consultation.oids[pin])
        for name, label, pin in declared + history_only
        if consultation.of(pin) == RESOLVED and pin in consultation.oids]
    for name, field, pin in declared:
        state = consultation.of(pin)
        if state == UNRESOLVED and depth.truncated and _sendable(pin):
            shallow_unresolved.add(pin)
            continue
        if state == UNRESOLVED:
            findings.append(Finding(
                SEV_ERROR, name,
                f"`{field}` pin `{pin}` resolves to no commit in this "
                f"repository — re-pin from `git rev-parse` (a transcribed "
                f"identifier is unverifiable by reading)"))
        elif state == UNANSWERED:
            unanswered.add(pin)
    if unanswered:
        findings.append(Finding(
            SEV_WARNING, PIN_SUBJECT,
            f"{len(unanswered)} structural commit pin(s) could not be "
            f"resolved: {consultation.obstacle or 'git returned no answer for them'}"
            f" — this run could not look, so it reports nothing about whether "
            f"those pins are valid"))
    if shallow_unresolved:
        findings.append(Finding(
            SEV_WARNING, PIN_SUBJECT,
            f"{len(shallow_unresolved)} structural commit pin(s) name no "
            f"commit visible in this clone, and the clone is SHALLOW "
            f"({depth.horizon()}) — they may be valid pins below the boundary "
            f"or transcription errors; this run cannot tell. Run "
            f"{UNSHALLOW_REMEDY} and re-validate"))
    # Resolving is not enough: the object may be on this disk only. In a
    # shallow clone the history walk stops at the boundary and cannot say;
    # the one `clone-depth` Warning already names commit pins among the checks
    # that clone cannot run.
    repo = consultation.repo
    if not depth.truncated and repo is not None and consultation.obstacle is None:
        view = corpus.view
        tip = (view.commit_sha if view is not None
               and view.mode is RepositoryViewMode.COMMIT else None)
        findings.extend(_history_findings(repo, tip, resolved))
    return findings


def archive_register_findings(root: Path, corpus: Corpus) -> list[Finding]:
    """Every archive register row must describe a real archive (archive-into-git).

    Three checks per row, beside the pin resolution `structural_pin_findings`
    already makes for `archived_from`:

    * **absent now** — an id archived and also live in the tree is a restore
      left half done (Error);
    * **finished** — the row's last status is terminal for its type under the
      domain schema: only finished things are archived (Error);
    * **present at its pin** — the file is at `path` in `archived_from`, so a
      reader can always get it back (Error; a shallow clone that cannot see
      the commit is the pin check's could-not-look Warning, not reported twice).

    Quiet when the corpus has archived nothing.
    """
    from .model import (RESERVED_IN_FORCE, declares_in_force, is_in_force,
                        terminal_statuses_for)

    if not corpus.archived:
        return []
    findings: list[Finding] = []
    live = corpus.by_id()
    for row in sorted(corpus.archived.values(), key=lambda r: r.id):
        here = live.get(row.id)
        if here is not None:
            findings.append(Finding(
                SEV_ERROR, row.id,
                f"is in the archive register and live in the tree "
                f"({here.path.name}) — a restore left half done: remove the "
                f"row (`mdllm archive --restore {row.id}` does both) or the file"))
        if row.status not in terminal_statuses_for(corpus.schema, row.type):
            findings.append(Finding(
                SEV_ERROR, row.id,
                f"archived at status `{row.status}`, which is not terminal for "
                f"type `{row.type}` — only finished things are archived"))
        elif row.type in RESERVED_IN_FORCE \
                and is_in_force(row.type, row.status, corpus.schema):
            # The tool's own in-force set (a `decision` at `made`): always
            # reported — no domain declaration is needed, or possible.
            findings.append(Finding(
                SEV_WARNING, row.id,
                f"archived at status `{row.status}`, which is in force for "
                f"type `{row.type}` (the tool's reserved set) — an in-force "
                f"record stays in the tree: `mdllm archive --restore {row.id}`"))
        elif declares_in_force(corpus.schema, row.type) \
                and is_in_force(row.type, row.status, corpus.schema):
            # Only under an explicit `in_force` declaration: the default
            # (terminal minus the universal set) would flag every existing
            # register row at a domain-added settled status, which is noise
            # until the domain has said which of them govern.
            findings.append(Finding(
                SEV_WARNING, row.id,
                f"archived at status `{row.status}`, which is in force for "
                f"type `{row.type}` (`in_force` in _schema.yaml) — an in-force "
                f"record stays in the tree: `mdllm archive --restore {row.id}`"))

    origin = Path(corpus.view.root if corpus.view is not None else root).resolve()
    repo = repository_root(origin)
    if repo is None:
        return findings  # the pin check already says it could not look
    rows = sorted(corpus.archived.values(), key=lambda r: r.id)
    shas = list(dict.fromkeys(r.archived_from for r in rows))
    paths: list[str] = []
    for r in rows:
        absolute = corpus.root.joinpath(*Path(r.path).parts).resolve()
        try:
            paths.append(absolute.relative_to(repo).as_posix())
        except ValueError:
            paths.append(r.path)
    request = "".join(f"{sha}^{{commit}}\n" for sha in shas)
    request += "".join(f"{r.archived_from}:{p}\n" for r, p in zip(rows, paths)
                       if _sendable(p))
    out = _git(repo, ["cat-file", "--batch-check"], stdin=request)
    if out is None or out.returncode != 0:
        findings.append(Finding(
            SEV_WARNING, PIN_SUBJECT,
            f"{len(rows)} archive register row(s) could not be checked against "
            f"git — this run could not look"))
        return findings
    answers = (out.stdout or "").splitlines()
    resolved = {sha for sha, line in zip(shas, answers)
                if len(line.split()) == 3 and line.split()[1] == "commit"}
    blob_answers = iter(answers[len(shas):])
    for r, p in zip(rows, paths):
        line = next(blob_answers, "") if _sendable(p) else ""
        if r.archived_from not in resolved:
            continue  # unresolvable pin: structural_pin_findings reports it
        fields = line.split()
        if not (len(fields) == 3 and fields[1] == "blob"):
            findings.append(Finding(
                SEV_ERROR, r.id,
                f"archive register says `{p}` is held at "
                f"{r.archived_from[:12]}, but that commit has no such file — "
                f"re-pin to the last commit that held it: the parent of "
                f"`git log -1 --format=%H --diff-filter=D -- {p}`"))
    return findings
