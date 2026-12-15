"""Derived indexes — build, check, rebuild, and drift-detect.

The four opt-in derived views (triggers, schema, relationships, provenance)
under `things/_index/`. `index_drift_findings` is shared with coherence so
the two surfaces agree on what "in sync" means.
"""

from __future__ import annotations

import datetime as dt
import subprocess
from pathlib import Path

from .model import Corpus, Finding, SEV_ERROR, SEV_WARNING, parse_frontmatter, scan
from .repo import framework_version, git_short_sha
from .repository_view import RepositoryView, RepositoryViewMode
from .structural_refs import REFERENCE_BY_FIELD, iter_structural_references
from .yaml_loader import load_version_sentinel

def build_index_body(corpus: Corpus, signal: str) -> tuple[str, int]:
    """Returns (body, coverage)."""
    lines: list[str] = []
    if signal == "triggers":
        covered = 0
        for t in sorted(corpus.things, key=lambda x: x.id or ""):
            trigs = t.meta.get("triggers") or []
            due = t.meta.get("due_date")
            if not trigs and not due:
                continue
            covered += 1
            lines.append(f"## {t.id}")
            lines.append(f"- status: {t.meta.get('status')}  due_date: {due or '—'}")
            for tr in trigs:
                if isinstance(tr, dict):
                    lines.append("- trigger: " + ", ".join(f"{k}={v}" for k, v in tr.items()))
            lines.append("")
        return "\n".join(lines), covered
    if signal == "schema":
        fields: dict[str, int] = {}
        for t in corpus.things:
            for k in t.meta:
                fields[k] = fields.get(k, 0) + 1
        lines.append("| field | things using it |")
        lines.append("|---|---|")
        for k in sorted(fields, key=lambda x: -fields[x]):
            lines.append(f"| {k} | {fields[k]} |")
        return "\n".join(lines), len(corpus.things)
    if signal == "relationships":
        for t in sorted(corpus.things, key=lambda x: x.id or ""):
            for ref in iter_structural_references(t.meta, reverse_only=True):
                owner = ref.field.split(".", 1)[0]
                if REFERENCE_BY_FIELD[owner].index_signal != "relationships":
                    continue
                lines.append(f"- {t.id} --{ref.relation}--> {ref.target}")
        return "\n".join(lines), len(corpus.things)
    if signal == "provenance":
        # Reverse map: for each knowledge thing, which decisions pin it and
        # which outputs derive from those decisions. See provenance.md.
        dependents: dict[str, list[str]] = {}
        for t in sorted(corpus.things, key=lambda x: x.id or ""):
            for ref in iter_structural_references(t.meta, reverse_only=True):
                owner = ref.field.split(".", 1)[0]
                if REFERENCE_BY_FIELD[owner].index_signal == "provenance":
                    dependents.setdefault(ref.target, []).append(
                        f"{t.id} (pinned @{ref.commit or '?'})")
            for e in t.meta.get("linked_things") or []:
                if isinstance(e, dict) and e.get("relation") == "derived-from":
                    dependents.setdefault(str(e.get("id")), []).append(
                        f"{t.id} (derived-from)")
        for src in sorted(dependents):
            lines.append(f"## {src}")
            for d in dependents[src]:
                lines.append(f"- {d}")
            lines.append("")
        return "\n".join(lines), len(dependents)
    raise SystemExit(f"unknown signal: {signal}")


INDEX_FILES = {"triggers": "triggers.md", "schema": "schema.md",
               "relationships": "relationships.md", "provenance": "provenance.md"}


def _stored_index_payload(body: str) -> str:
    """Remove the generated title without inventing content for an empty index.

    The old ``strip().split("\\n", 1)[-1]`` spelling returned the title itself
    when a legitimately empty index had no second line.  That made an empty
    triggers index report drift immediately after its own rebuild.
    """
    lines = body.strip().splitlines()
    if not lines:
        return ""
    if lines[0].startswith("# "):
        return "\n".join(lines[1:]).strip()
    return "\n".join(lines).strip()


def _view_framework_version(root: Path, view: RepositoryView | None) -> str:
    """Read the sentinel from the same repository view when it owns one."""
    if view is not None:
        sentinel = Path(root).resolve() / ".markdownllm"
        try:
            logical = sentinel.relative_to(view.root).as_posix()
        except ValueError:
            logical = ""
        if logical and view.exists(logical):
            data = load_version_sentinel(
                view.read_text(logical), source=logical)
            return str(data.get("version", "unknown"))
    # A downstream domain's framework sentinel lives outside its repository
    # view; that external version dependency remains an explicitly ambient
    # input, while a framework-root candidate never leaks to the worktree.
    return framework_version(root)


def _anchor_notes(
    root: Path, meta: dict, signal: str, view: RepositoryView | None = None,
) -> list[str]:
    """Integrity of a stored index's own generation stamp — content parity is
    not the whole story. `generated_from` must still resolve (a history rewrite
    kills the anchor while the body stays "in sync" — found live on the
    framework's own provenance index, 2026-08-01), and `framework_version`
    staleness means the index predates shapes the current floor writes.
    Advisory: a rebuild re-pins both."""
    notes: list[str] = []
    gf = str(meta.get("generated_from", ""))
    sha = gf.split("@", 1)[1].strip() if "@" in gf else ""
    if sha:
        ok = subprocess.run(["git", "cat-file", "-e", f"{sha}^{{commit}}"],
                            cwd=root, capture_output=True).returncode == 0
        if not ok:
            notes.append(f"`generated_from` anchor `{gf}` no longer resolves "
                         f"(history rewritten?) — rebuild to re-pin")
    stamped = str(meta.get("framework_version", ""))
    current = _view_framework_version(root, view)
    if stamped and current and stamped != str(current):
        notes.append(f"stamped at framework {stamped}, current is {current} — "
                     f"rebuild to re-pin")
    return notes


def index_drift_findings(root: Path, corpus: Corpus) -> list[Finding]:
    """Drift Errors for every *deployed* derived index (one missing is not
    drift — indexes are opt-in), plus advisory anchor-integrity Warnings.
    Shares `build_index_body` and the body-vs-stored comparison with
    `index check`, so coherence and the index command agree."""
    out: list[Finding] = []
    idx_dir = root / "things" / "_index"
    for signal, fname in INDEX_FILES.items():
        path = idx_dir / fname
        view = corpus.view
        if view is not None:
            logical = path.resolve().relative_to(view.root).as_posix()
            exists = view.exists(logical)
            existing = view.read_text(logical) if exists else None
        else:
            exists = path.exists()
            existing = path.read_text(encoding="utf-8") if exists else None
        if not exists:
            continue  # not deployed — opt-in, not a defect
        body, _ = build_index_body(corpus, signal)
        meta, ex_body, _ = parse_frontmatter(existing or "", source=path)
        if _stored_index_payload(ex_body) != f"{body}".strip():
            # The fix must read the bytes the check read. A staged-candidate
            # check cannot see untracked files, but a worktree rebuild counts
            # them — so another agent's draft made rebuild->commit drift
            # forever (2026-12-15 pilot). `--staged` rebuilds from the same
            # staged tree and stages the result.
            staged_flag = (" --staged" if view is not None
                           and view.mode is RepositoryViewMode.INDEX else "")
            out.append(Finding(SEV_ERROR, f"{signal}-index",
                       f"DRIFT — stored body differs from rebuild; run "
                       f"`mdllm index {root} rebuild{staged_flag} "
                       f"--signal {signal}`"))
        for note in _anchor_notes(root, meta or {}, signal, corpus.view):
            out.append(Finding(SEV_WARNING, f"{signal}-index", note))
    return out


_TITLES = {"triggers": "Triggers Index", "schema": "Schema Registry",
           "relationships": "Relationships Index",
           "provenance": "Provenance Index (reverse)"}

# One rebuild pass converges unless the corpus it scanned held an index file
# that did not parse (a merge's conflict markers) or was absent (an index
# deployed for the first time): index things are things, so the schema signal
# counts their own frontmatter fields, and a missing one shifts its counts by
# one. That is why merges were rebuilt by hand twice. The rebuild now rescans
# and repeats until every stored body equals a fresh build; three is a cap.
_MAX_PASSES = 3


def _render_index(root: Path, corpus: Corpus, signal: str) -> tuple[str, str, int]:
    """Returns (file content, body, coverage) for one signal."""
    body, coverage = build_index_body(corpus, signal)
    domain = (corpus.schema or {}).get("domain", root.name)
    content = (
        "---\n"
        f"id: {domain}-{signal}-index\n"
        "type: index\n"
        "status: live\n"
        f"index_of: {signal}\n"
        f"created: {dt.date.today().isoformat()}\n"
        f"generated: {dt.datetime.now().isoformat(timespec='seconds')}\n"
        f"generated_from: HEAD@{git_short_sha(root)}\n"
        f"coverage: {coverage}\n"
        f"framework_version: {framework_version(root)}\n"
        "---\n\n"
        f"# {_TITLES[signal]} — {domain}\n\n"
        f"{body}\n"
    )
    return content, body, coverage


def _stored_index_text(root: Path, signal: str,
                       view: RepositoryView | None) -> str | None:
    path = root / "things" / "_index" / INDEX_FILES[signal]
    if view is not None:
        logical = path.resolve().relative_to(view.root).as_posix()
        return view.read_text(logical) if view.exists(logical) else None
    return path.read_text(encoding="utf-8") if path.exists() else None


def _in_sync(stored: str | None, body: str) -> bool:
    if stored is None:
        return False
    try:
        _, ex_body, _ = parse_frontmatter(stored)
    except Exception:  # conflict markers or other unparseable bytes
        return False
    return _stored_index_payload(ex_body) == body.strip()


def untracked_things(root: Path) -> list[str]:
    """Untracked, un-ignored `.md` files under `things/` — drafts the worktree
    rebuild counts but a commit of the staged tree cannot carry."""
    try:
        out = subprocess.run(
            ["git", "ls-files", "-z", "--others", "--exclude-standard",
             "--", "things"], cwd=root, capture_output=True, check=True,
        ).stdout
    except (OSError, subprocess.CalledProcessError):
        return []
    names = [n.decode("utf-8", errors="replace") for n in out.split(b"\0") if n]
    return sorted(n for n in names
                  if n.endswith(".md") and not n.startswith("things/_index/"))


def rebuild_indexes(root: Path, signals: list[str], *,
                    staged: bool = False) -> dict[str, int]:
    """Rebuild `signals` to a fixed point; returns {signal: coverage} written.

    Worktree mode (the default) writes every named signal on the first pass,
    as `index rebuild` always has, then rewrites only what still differs.
    Staged mode is the merge leg of the pre-commit hook: it reads the staged
    candidate, touches only indexes deployed there whose body differs from a
    fresh build, and stages each file it writes — so the merge commit carries
    the regenerated index and the floor's unchanged drift check reads it in
    sync. It never deploys an index the candidate does not already carry.
    """
    root = Path(root).resolve()
    idx_dir = root / "things" / "_index"
    written: dict[str, int] = {}
    for _ in range(_MAX_PASSES):
        view = RepositoryView.index(root) if staged else None
        corpus, _ = scan(root, view)
        pending: list[tuple[str, str, int]] = []
        for signal in signals:
            stored = _stored_index_text(root, signal, view)
            if staged and stored is None:
                continue  # not deployed in the candidate — opt-in
            content, body, coverage = _render_index(root, corpus, signal)
            if (staged or signal in written) and _in_sync(stored, body):
                continue
            pending.append((signal, content, coverage))
        if not pending:
            return written
        idx_dir.mkdir(parents=True, exist_ok=True)
        paths: list[str] = []
        for signal, content, coverage in pending:
            path = idx_dir / INDEX_FILES[signal]
            path.write_text(content, encoding="utf-8")
            paths.append(str(path))
            written[signal] = coverage
        if staged:
            subprocess.run(["git", "add", "--", *paths], cwd=root, check=True)
    raise SystemExit(f"mdllm: derived indexes under {idx_dir} did not "
                     f"converge in {_MAX_PASSES} passes")


def cmd_index(args) -> int:
    root = Path(args.path).resolve()
    signals = [args.signal] if args.signal else ["triggers", "schema",
                                                 "relationships", "provenance"]
    staged = getattr(args, "staged", False)
    if args.action == "rebuild":
        written = rebuild_indexes(root, signals, staged=staged)
        for signal, coverage in written.items():
            path = root / "things" / "_index" / INDEX_FILES[signal]
            print(f"rebuilt {path.relative_to(root)} (coverage {coverage})")
        if not staged and (extra := untracked_things(root)):
            shown = ", ".join(extra[:5]) + (" ..." if len(extra) > 5 else "")
            print(f"note: {len(extra)} untracked thing file(s) were counted "
                  f"({shown}). A commit cannot carry them unless you add "
                  f"them; if they are not yours to commit, stage your own "
                  f"changes and run `mdllm index {root} rebuild --staged` "
                  f"instead — it reads the staged tree and stages the "
                  f"indexes.")
        if staged and not written:
            print("derived indexes: the staged candidate is already in sync")
        return 0
    if staged:
        raise SystemExit("mdllm: --staged applies to `index rebuild` only")
    corpus, _ = scan(root)
    idx_dir = root / "things" / "_index"
    rc = 0
    for signal in signals:
        body, coverage = build_index_body(corpus, signal)
        path = idx_dir / INDEX_FILES[signal]
        if not path.exists():
            print(f"{signal}: no index at {path.relative_to(root)} — not deployed")
            continue
        existing = path.read_text(encoding="utf-8")
        ex_meta, ex_body, _ = parse_frontmatter(existing)
        if _stored_index_payload(ex_body) != (f"{body}").strip():
            print(f"{signal}: DRIFT — stored body differs from rebuild; "
                  f"run `mdllm index {root} rebuild --signal {signal}`")
            rc = 1
        else:
            print(f"{signal}: in sync (coverage {coverage})")
        for note in _anchor_notes(root, ex_meta or {}, signal):
            print(f"{signal}: ANCHOR — {note}")
    return rc
