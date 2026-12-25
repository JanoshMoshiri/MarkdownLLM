"""Provenance-chain checks (provenance.md).

Pinned commits must be reachable, pinned inputs present, external things
verified before anything rests on them; drift since a pin is surfaced as Info.
"""

from __future__ import annotations

import datetime as dt
import subprocess
from pathlib import Path

from .model import (Finding, SEV_ERROR, SEV_INFO, SEV_WARNING,
                    origin_is_external, scan)
from .repository_view import (
    RepositoryView, RepositoryViewError, RepositoryViewMode,
)


def _provenance_view(root: Path, args) -> RepositoryView:
    """Resolve one explicit source of repository bytes.

    ``getattr`` keeps direct/legacy callers that predate the CLI option on the
    worktree.  A commit revision is resolved immediately by RepositoryView and
    therefore appears as a full object id in the report.
    """
    requested = getattr(args, "view", "worktree") or "worktree"
    revision = getattr(args, "revision", None)
    if isinstance(requested, RepositoryView):
        if revision is not None:
            raise RepositoryViewError(
                "revision cannot accompany an already constructed view")
        return requested
    mode = str(requested)
    if mode == RepositoryViewMode.WORKTREE.value:
        if revision is not None:
            raise RepositoryViewError(
                "--revision is valid only with --view commit")
        return RepositoryView.worktree(root)
    if mode == RepositoryViewMode.INDEX.value:
        if revision is not None:
            raise RepositoryViewError(
                "--revision is valid only with --view commit")
        return RepositoryView.index(root)
    if mode == RepositoryViewMode.COMMIT.value:
        return RepositoryView.commit(root, revision or "HEAD")
    raise RepositoryViewError(
        f"unknown provenance view {mode!r}; expected worktree, index, or commit")


def cmd_provenance(args) -> int:
    """Mechanical checks for provenance chains (provenance.md)."""
    root = Path(args.path).resolve()
    try:
        view = _provenance_view(root, args)
        corpus, _ = scan(root, view)
    except RepositoryViewError as exc:
        print(f"mdllm: cannot construct provenance view: {exc}")
        return 1
    by_id = corpus.by_id()
    findings: list[Finding] = []
    today = dt.date.today()
    history_tip = (view.commit_sha
                   if view.mode is RepositoryViewMode.COMMIT
                   else "HEAD")

    def commit_exists(sha: str) -> bool:
        return subprocess.run(["git", "cat-file", "-e", f"{sha}^{{commit}}"],
                              cwd=root, capture_output=True).returncode == 0

    def exists_at(sha: str, thing_id: str) -> bool:
        out = subprocess.run(["git", "ls-tree", "-r", "--name-only", sha],
                             cwd=root, capture_output=True, text=True)
        # Exact basename, never a suffix: `endswith(f"{thing_id}.md")` let a
        # similarly-named neighbour (`bar-foo.md` for pin `foo`) satisfy the
        # pin and suppress the broken-chain Error this check exists to raise
        # (substrate-totality-residue #3).
        wanted = f"{thing_id}.md"
        return out.returncode == 0 and any(
            p.rsplit("/", 1)[-1] == wanted for p in out.stdout.splitlines())

    for t in corpus.things:
        name = t.id or t.path.name
        for i, pin in enumerate(t.meta.get("informed_by") or []):
            if not isinstance(pin, dict) or not pin.get("id") or not pin.get("commit"):
                findings.append(Finding(SEV_ERROR, name,
                                f"`informed_by[{i}]` must have `id` and `commit`"))
                continue
            pid, sha = str(pin["id"]), str(pin["commit"])
            src = by_id.get(pid)
            if not commit_exists(sha):
                # The pinned commit is not in this repository's object store
                # (whether it is in history is the floor's structural-pin check). The tool
                # cannot know *why* — the history it referenced may have been
                # rewritten (rebase/squash/filter re-hashes every commit), or the
                # pin may never have been a valid commit here — so it reports only
                # the observable fact and never asserts a cause. Severity is
                # decided by whether the reasoning chain still holds: if the cited
                # input is present in the corpus the decision can still be traced,
                # so this is a non-blocking Warning to re-pin; only when the input
                # is *also* absent is the chain genuinely broken.
                # An archived input (archive-into-git) is still traceable: git
                # holds it at its register pin, so the chain is not broken.
                if src is not None or pid in corpus.archived:
                    where = ("is still in the corpus" if src is not None else
                             f"is archived, held at "
                             f"{corpus.archived[pid].archived_from[:12]}")
                    findings.append(Finding(SEV_WARNING, name,
                                    f"pinned commit `{sha}` for `{pid}` names no "
                                    f"commit in this repository; the cited input "
                                    f"{where} — re-pin to a current commit"))
                else:
                    findings.append(Finding(SEV_ERROR, name,
                                    f"pinned commit `{sha}` names no commit here and "
                                    f"input `{pid}` is not in the corpus — "
                                    f"provenance chain is broken"))
                continue
            if src is None and not exists_at(sha, pid):
                findings.append(Finding(SEV_ERROR, name,
                                f"pinned input `{pid}` not found (current corpus "
                                f"or at {sha})"))
            if src is not None:
                if (origin_is_external(src.meta)
                        and src.meta.get("verified") is not True):
                    findings.append(Finding(SEV_ERROR, name,
                                    f"pins UNVERIFIED external thing `{pid}` — "
                                    f"quarantine rule violated"))
                rel = src.path.relative_to(root).as_posix()
                log = subprocess.run(["git", "log", "--oneline",
                                      f"{sha}..{history_tip}",
                                      "--", rel], cwd=root, capture_output=True,
                                     text=True)
                if log.returncode == 0 and log.stdout.strip():
                    n = len(log.stdout.strip().splitlines())
                    findings.append(Finding(SEV_INFO, name,
                                    f"input `{pid}` changed in {n} commit(s) since "
                                    f"pin {sha} — decision may be dated"))

        if origin_is_external(t.meta) and t.meta.get("verified") is not True:
            created = t.meta.get("created")
            age = ""
            if isinstance(created, (dt.date, dt.datetime)):
                c = created.date() if isinstance(created, dt.datetime) else created
                days = (today - c).days
                age = f" ({days}d old)"
                sev = SEV_INFO if days > 30 else None
            else:
                sev = SEV_INFO
            if sev:
                findings.append(Finding(sev, t.id or t.path.name,
                                f"external thing still unverified{age}"))

    errors = [x for x in findings if x.severity == SEV_ERROR]
    print(f"## Provenance Report — {root}")
    print(f"view: {view.identifier}\n")
    if not findings:
        print("No provenance issues found.")
    for title, group in (("Errors", errors),
                         ("Warnings", [x for x in findings if x.severity == SEV_WARNING]),
                         ("Info", [x for x in findings if x.severity == SEV_INFO])):
        if group:
            print(f"### {title}")
            for x in group:
                print(f"- **{x.thing}**: {x.message}")
            print()
    return 1 if errors else 0
