"""Derived blocks in the human-facing docs — `public-docs-face-build` Phase 1.

Two surfaces under `docs/` restated a mechanical source by hand and drifted
against it: the operator guide's toolbox table restated `mdllm --help`, and
the framework map restated spec frontmatter. Each restatement was a walk step
per CLI change (`a-generated-surface-collapses-its-walk`): one flag cost four
hand edits on 2026-08-13 and eight on 2026-09-15. This module makes the
mechanical half of those surfaces *generated*, drift-gated at the commit
boundary, and leaves the authored half authored — but *checked* for
completeness against the same mechanical source.

D1 of the same plan (2026-12-03) added the third: what runs at every
commit. Seven pages told it by hand, and the day the git gate changed
(4d8da05) the copies no walk could reach kept saying a commit is refused
everywhere. The `commit-legs` block is now the one telling, read from the
hook legs in `precommit` and the git gate in `touchpoints`; the
estate-mechanics commit diagram, which cannot host a block, is checked
against the same legs.

D2 (2026-12-03) did the same for the map and the adapters. The operator
guide's adapter list is the `adapters` block, read from the adapter registry
through its front; the map's View 4 is checked against the same registry,
View 2's drawn edges against the frontmatter, View 3's accessible
description against the subcommands, and every count the map states against
its source.

D3 (2026-12-05) guarded the newcomer path. Nothing checked what a reader
acts on: every relative link and anchor in README, CONTRIBUTING and
`docs/*.md` must now resolve in the tree, every `mdllm <subcommand>` and
`--flag` named there must be registered (nested subcommands included), and
every glossary row's "Defined in" page must exist and use the row's word.

D6 (2026-12-05) derived the README's adapter rows. The `compat` block is
built from the registry through `adapter_rows` — registration facts, never a
compatibility claim — and the written evidence beneath it is checked to
answer for every registered adapter, and for no other.

D5 (2026-12-05) gave the operator guide back its shape. The toolbox, its
when-lines, the commit legs and the adapters moved to `docs/toolbox.md` (one
change to `DOCS_BLOCKS`), and the guide gained `plan-status`: every plan or
decision it names, with the status its frontmatter holds now, so its prose
no longer restates a status that can drift.

The split follows the precedent `coherence-mechanism-build` Phase 1 set for
the entry file: generate where a block can own the whole fact; check where
authored prose wraps a derivable one. A mermaid diagram cannot host a managed
block (HTML comments break the renderer), so both map views are checked, not
generated, and the map gains a generated *companion* — every declared edge,
as data — beside the curated drawing.

Layer: the generator/adapter edge. Reads spec frontmatter and the two docs;
writes the two docs. **The CLI's inventory is injected, never imported.**
`cli.py` is the composition root — it imports `coherence`, which imports this
module — so this module reaching back for `build_cli` would close a cycle,
and the architecture gate refuses cycles even through a function-local
import (initialization order becomes observable). Instead the root hands the
parser's rows down: `rows_from_parser` is a pure walk over an argparse
object, and every builder and check that needs the inventory takes `rows`.
A call without them says so as a Warning ("could not look"), never a pass.
"""

from __future__ import annotations

import hashlib
import posixpath
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote

from . import adapters as harness_adapters
from .domain_kernel import apply_domain_kernel, domain_kernel_status
from .harness_ports import HarnessContext
from .kernel_gen import normalize_newlines
from .model import (Finding, SEV_ERROR, SEV_WARNING, load_schema,
                    parse_frontmatter)
from .precommit import (REFUSES_ALWAYS, REFUSES_NEVER, REFUSES_PER_GATE,
                        GitHook, git_hooks)
from .repository_view import RepositoryView
from .touchpoints import git_gate_rule_lines

OPERATOR_GUIDE = "docs/operator-guide.md"
# D5: the tool's reference — every subcommand, what runs at every commit,
# the adapters — left the walkthrough for a page of its own.
TOOLBOX = "docs/toolbox.md"
FRAMEWORK_MAP = "docs/framework-map.md"
ESTATE_MECHANICS = "docs/estate-mechanics.md"
README = "README.md"
SITE_CONFIG = "docs/_config.yml"

# Which managed blocks each doc carries. The registry is the one place the
# fact lives; `cmd_docs`, the drift check, and the tests all read it.
# `commit-legs` (public-docs-face-build D1) is the one place the docs say
# what runs at every commit; every other page links to it.
DOCS_BLOCKS: dict[str, tuple[str, ...]] = {
    TOOLBOX: ("toolbox", "commit-legs", "adapters"),
    OPERATOR_GUIDE: ("plan-status",),
    FRAMEWORK_MAP: ("spec-edges",),
}

# The estate-mechanics commit diagram: the first mermaid block under this
# heading is checked against the legs (`_commit_diagram_findings`).
COMMIT_DIAGRAM_HEADING = "1 · Inside a single workspace"

# The README's verified-install block (documentation arc, package 2). It is
# built from the release record rather than from a file: the newest commit
# whose subject is `release: X.Y.Z`, and the sha256 of that commit's two
# installers. It is optional per root — a root without a README, or a README
# without the marker, carries no install block — so it lives beside the
# registry, not in it. Until 2026-10-20 this block was hand-kept and pinned
# v3.32.0 for seventeen releases: nothing tied it to a release.
INSTALL_BLOCK = "install"
_RELEASE_SUBJECT = re.compile(r"^release: (\d+\.\d+\.\d+)\b")
_SITE_REPOSITORY = re.compile(r"^repository:\s*([\w.-]+/[\w.-]+)", re.MULTILINE)
_INSTALL_MARKER = f"<!-- generated:{INSTALL_BLOCK} -->"

# Blocks that cannot be built without the CLI inventory.
_NEEDS_ROWS = {"toolbox"}

# The spec layer the map draws: root + docs/ files whose frontmatter type is
# one of these. Mirrors the map's own "Keeping This Map Honest" rule for
# View 1, so the two cannot disagree about what counts as a spec.
SPEC_TYPES = ("specification", "guide", "manifesto")

# The authored half of the toolbox: one bullet per subcommand, under this
# heading, in this shape. Parsed by the completeness check.
WHEN_HEADING = "### When you'd type each one yourself"
_WHEN_BULLET = re.compile(r"^- \*\*`([a-z0-9-]+)`\*\*\s+—", re.MULTILINE)

_STATUS_TAG = re.compile(r"\((draft|evolving|stable|deprecated)\)\s*$")
_MERMAID_NODE = re.compile(r'^\s*([A-Za-z][A-Za-z0-9_]*)\["([^"]*)"\]', re.MULTILINE)


# --------------------------------------------------------------- readers


def _read(root: Path, rel: str, view: RepositoryView | None) -> str | None:
    """One text under a view, newline-normalised. None when absent."""
    p = root / rel
    if view is None:
        if not p.is_file():
            return None
        return normalize_newlines(p.read_text(encoding="utf-8"))
    logical = p.resolve().relative_to(view.root).as_posix()
    if not view.exists(logical):
        return None
    return normalize_newlines(view.read_text(logical))


def _list_md(root: Path, sub: str, view: RepositoryView | None) -> list[str]:
    """Relative `.md` paths directly under `root/sub` (sub may be '')."""
    if view is None:
        base = root / sub if sub else root
        if not base.is_dir():
            return []
        return sorted((f"{sub}/{p.name}" if sub else p.name)
                      for p in base.iterdir() if p.suffix == ".md" and p.is_file())
    prefix = f"{sub}/" if sub else ""
    out = []
    for logical in view.list_paths(suffix=".md"):
        s = logical.as_posix()
        if not s.startswith(prefix):
            continue
        rest = s[len(prefix):]
        if "/" in rest:
            continue
        out.append(s)
    return sorted(out)


# --------------------------------------------------------------- the CLI's inventory


@dataclass(frozen=True)
class SubcommandRow:
    name: str
    usage: str      # `mdllm <name> ...` — exact, from argparse, `[-h]` dropped
    help: str       # the subparser's own one-line help
    # D3: the long flags valid after `mdllm <name>` (the top parser's
    # included), and each nested subcommand's own — what a docs line that
    # names the command may pass. Defaults keep a hand-built row valid.
    options: frozenset[str] = frozenset()
    nested: tuple[tuple[str, frozenset[str]], ...] = ()


def _subparsers(parser) -> dict:
    """The choices of a parser's subparsers action, or {} when it has none."""
    for a in parser._actions:
        if a.__class__.__name__ == "_SubParsersAction":
            return a.choices
    return {}


def _long_flags(parser) -> frozenset[str]:
    return frozenset(s for a in parser._actions for s in a.option_strings
                     if s.startswith("--"))


def _clean_usage(name: str, raw: str) -> str:
    text = " ".join(raw.split())
    marker = f" {name} "
    at = text.find(marker)
    tail = text[at + len(marker):] if at >= 0 else ""
    tail = tail.replace("[-h] ", "").replace(" [-h]", "").strip()
    return f"mdllm {name}" + (f" {tail}" if tail else "")


def rows_from_parser(parser) -> tuple[SubcommandRow, ...]:
    """Every registered subcommand of an argparse parser, alphabetically.

    A pure walk over the parser object: this module never imports the
    composition root that builds it. Alphabetical rather than registration
    order — inserting a parser mid-file is a code-layout choice, and a
    derived surface must not drift on it.
    """
    subs = next(a for a in parser._actions
                if a.__class__.__name__ == "_SubParsersAction")
    helps = {c.dest: (c.help or "") for c in subs._choices_actions}
    top = _long_flags(parser)
    rows = []
    for name in sorted(subs.choices):
        sp = subs.choices[name]
        rows.append(SubcommandRow(
            name=name,
            usage=_clean_usage(name, sp.format_usage()),
            help=" ".join((helps.get(name) or "").split()),
            options=top | _long_flags(sp),
            nested=tuple((n, _long_flags(p))
                         for n, p in sorted(_subparsers(sp).items()))))
    return tuple(rows)


def subcommand_names(rows: tuple[SubcommandRow, ...]) -> set[str]:
    return {r.name for r in rows}


# --------------------------------------------------------------- the spec layer


@dataclass(frozen=True)
class SpecRef:
    rel: str            # e.g. "docs/quick-setup.md"
    basename: str       # "quick-setup.md"
    stem: str           # "quick-setup"
    id: str
    type: str
    status: str
    edges: tuple[tuple[str, str], ...]   # (relation, target id)

    @property
    def label_keys(self) -> set[str]:
        """Strings a map node label may use to name this spec."""
        keys = {self.basename, self.stem}
        if self.type == "manifesto":
            keys.add("the manifesto")
        return keys


def spec_set(root: Path, view: RepositoryView | None = None) -> tuple[SpecRef, ...]:
    """The spec layer: every root or docs/ `.md` typed specification, guide or
    manifesto — read from frontmatter, the same rule the map states for
    itself. Sorted by relative path."""
    out: list[SpecRef] = []
    for rel in _list_md(root, "", view) + _list_md(root, "docs", view):
        text = _read(root, rel, view)
        if text is None:
            continue
        meta, _, err = parse_frontmatter(text, source=root / rel)
        if err or not isinstance(meta, dict):
            continue
        typ = str(meta.get("type", ""))
        if typ not in SPEC_TYPES:
            continue
        edges = []
        for e in meta.get("linked_things") or []:
            if isinstance(e, dict) and isinstance(e.get("id"), str):
                edges.append((str(e.get("relation", "")), e["id"]))
        base = rel.rsplit("/", 1)[-1]
        out.append(SpecRef(rel=rel, basename=base, stem=base[:-3],
                           id=str(meta.get("id", "")), type=typ,
                           status=str(meta.get("status", "")),
                           edges=tuple(edges)))
    return tuple(sorted(out, key=lambda s: s.rel))


# --------------------------------------------------------------- builders


def _cell(text: str) -> str:
    return text.replace("|", "\\|")


def _db_toolbox(root: Path, view: RepositoryView | None,
                rows: tuple[SubcommandRow, ...]) -> str:
    """The toolbox table, wholly mechanical: name, exact usage, the tool's
    own help. The authored half — when you'd reach for it — lives in the
    bullets below the block and is checked for completeness, not generated."""
    lines = ["| Subcommand | Usage | The tool's own description |",
             "|---|---|---|"]
    for r in rows:
        lines.append(f"| `{r.name}` | `{_cell(r.usage)}` | {_cell(r.help)} |")
    return "\n".join(lines)


def _db_spec_edges(root: Path, view: RepositoryView | None,
                   rows: tuple[SubcommandRow, ...] | None) -> str:
    """Every declared edge between specs, from frontmatter — the companion
    to the curated View 2 drawing, which shows load-bearing edges only."""
    specs = spec_set(root, view)
    by_id = {s.id: s for s in specs if s.id}
    lines = []
    for s in specs:
        groups: dict[str, list[str]] = {}
        outside = 0
        for rel, target in s.edges:
            t = by_id.get(target)
            if t is None:
                outside += 1
                continue
            groups.setdefault(rel, []).append(f"`{t.basename}`")
        parts = [f"{rel} → {', '.join(targets)}"
                 for rel, targets in sorted(groups.items())]
        tail = f" · +{outside} edge(s) outside the spec layer" if outside else ""
        body = "; ".join(parts) if parts else "no edges to other specs"
        lines.append(f"- **`{s.rel}`** (`{s.type}`, `{s.status}`): {body}{tail}")
    return "\n".join(lines)


_REFUSES_WORDS = {
    REFUSES_ALWAYS: "always",
    REFUSES_PER_GATE: "per the git gate",
    REFUSES_NEVER: "never",
}


def _db_commit_legs(root: Path, view: RepositoryView | None,
                    rows: tuple[SubcommandRow, ...] | None) -> str:
    """What runs at every commit, wholly from the code: the three git hooks'
    legs (`precommit.git_hooks`), whether each refuses, on what, and the git
    gate that decides the governed ones (`touchpoints.git_gate_rule_lines`).
    Until 2026-12-03 this was seven hand copies, and the ones a walk could
    not reach kept the old rule a day after it changed (D1)."""
    hooks = git_hooks()
    lines = ["| Hook | Leg | Refuses the commit | When it refuses |",
             "|---|---|---|---|"]
    for hook in hooks:
        for leg in hook.legs:
            cmd = " ".join(p for p in ("mdllm", leg.command, leg.args) if p)
            lines.append(f"| `{hook.name}` | `{_cell(cmd)}` | "
                         f"{_REFUSES_WORDS[leg.refuses]} | "
                         f"{_cell(leg.when) if leg.when else '—'} |")
    guarded = [f"`{h.name}`" for h in hooks if h.refuses_without_floor]
    unguarded = [f"`{h.name}`" for h in hooks if not h.refuses_without_floor]
    lines += [
        "",
        f"{' and '.join(guarded)} also refuse the commit when the hook cannot "
        "find an interpreter that imports PyYAML, or cannot find the tool"
        + (f"; {' and '.join(unguarded)} does nothing in that case." if unguarded
           else "."),
        "",
        *git_gate_rule_lines(),
    ]
    return "\n".join(lines)


# --------------------------------------------------------------- the adapter registry


# The two binding shapes, as the map's View 4 and the guide name them. The
# shape is read from the renderer — an adapter whose render owns no project
# artifact binds at run time — the same signal `harness_diagnostics` reads
# for "configuration: not-applicable". Never a per-adapter list here.
SHAPE_PROJECT = "project-bound"
SHAPE_RUNTIME = "run-time-bound"
_SHAPE_CONTEXT_ROOT = ".."   # any relative root: a render is pure


@dataclass(frozen=True)
class AdapterRow:
    name: str
    aliases: tuple[str, ...]     # CLI spellings that resolve to this adapter
    moments: tuple[str, ...]     # lifecycle moments it binds mechanically
    shape: str                   # SHAPE_PROJECT or SHAPE_RUNTIME
    artifacts: tuple[str, ...]   # the project paths its render owns


def adapter_rows() -> tuple[AdapterRow, ...]:
    """Every registered harness adapter, by name, read through the registry
    front and the declared ports alone (D2). Rendering is pure, so the shape
    is computed, not declared."""
    context = HarnessContext(framework_root_rel=_SHAPE_CONTEXT_ROOT)
    rows = []
    for name in harness_adapters.names():
        adapter = harness_adapters.get(name)
        rendered = tuple(sorted(adapter.render(context)))
        rows.append(AdapterRow(
            name=name,
            aliases=tuple(sorted(alias for alias, target
                                 in harness_adapters.ALIASES.items()
                                 if target == name)),
            moments=tuple(adapter.capabilities().lifecycle_moments),
            shape=SHAPE_PROJECT if rendered else SHAPE_RUNTIME,
            artifacts=rendered))
    return tuple(rows)


def _db_adapters(root: Path, view: RepositoryView | None,
                 rows: tuple[SubcommandRow, ...] | None) -> str:
    """The operator guide's adapter list, from the registry (D2). Until
    2026-12-03 the guide named three adapters by hand while five were
    registered. Registration facts only; which build was verified on which
    surface stays written, in the prose and the plans that own the evidence."""
    lines = ["| Adapter | Also accepted as | Lifecycle moments it binds | Binding shape |",
             "|---|---|---|---|"]
    for r in adapter_rows():
        aliases = ", ".join(f"`{a}`" for a in r.aliases) or "—"
        moments = ", ".join(f"`{m}`" for m in r.moments) or "—"
        if r.shape == SHAPE_PROJECT:
            shape = (f"{SHAPE_PROJECT} — renders "
                     + ", ".join(f"`{_cell(a)}`" for a in r.artifacts))
        else:
            shape = f"{SHAPE_RUNTIME} — renders no project artifact"
        lines.append(f"| `{r.name}` | {aliases} | {moments} | {shape} |")
    lines += [
        "",
        f"A {SHAPE_PROJECT} adapter renders files into the project, which "
        "`mdllm adapter-install` reviews before writing. A "
        f"{SHAPE_RUNTIME} adapter renders nothing into the project and binds "
        "when a session starts; `mdllm doctor` reports its project "
        "configuration as not applicable.",
        "",
        "Registration means the adapter meets the build-time contracts. It "
        "is not a compatibility claim.",
    ]
    return "\n".join(lines)


# The README's adapter rows (D6). Like the install block, it joins only where
# the README carries its marker. The evidence stays written, one line per
# registered adapter under this heading, and is checked both ways.
COMPAT_BLOCK = "compat"
_COMPAT_MARKER = f"<!-- generated:{COMPAT_BLOCK} -->"
COMPAT_EVIDENCE_HEADING = "### What each adapter has been shown to do"
_EVIDENCE_BULLET = re.compile(r"^- \*\*`([a-z0-9-]+)`\*\*", re.MULTILINE)


def _db_compat(root: Path, view: RepositoryView | None,
               rows: tuple[SubcommandRow, ...] | None) -> str:
    """The README's adapter rows, from the registry through `adapter_rows`
    (D6). Until 2026-12-05 the README's table was hand-kept and was short
    the fifth registered adapter. Registration facts only: what each one
    has been shown to do on which product is written evidence, below the
    block, never generated here."""
    lines = ["| Adapter | Also spelled | Lifecycle moments it binds | Binding shape |",
             "|---|---|---|---|"]
    for r in adapter_rows():
        aliases = ", ".join(f"`{a}`" for a in r.aliases) or "—"
        moments = ", ".join(f"`{m}`" for m in r.moments) or "—"
        lines.append(f"| `{r.name}` | {aliases} | {moments} | {r.shape} |")
    lines += [
        "",
        "These are the adapters the tool registers, read from its registry. "
        "Registration means an adapter meets the framework's build-time "
        "contracts; it is not a compatibility claim. What each has been shown "
        "to do, on which product, is the evidence below.",
    ]
    return "\n".join(lines)


def compat_evidence_findings(text: str,
                             adapters: tuple[AdapterRow, ...]) -> list[Finding]:
    """One written evidence line per registered adapter, under
    `COMPAT_EVIDENCE_HEADING`, and none for an adapter the registry does not
    hold (D6) — the toolbox when-lines' rule, keyed to the registry."""
    at = text.find(COMPAT_EVIDENCE_HEADING)
    if at < 0:
        return [Finding(SEV_WARNING, README,
            f"`{COMPAT_EVIDENCE_HEADING}` not found — the per-adapter evidence "
            "check could not run")]
    section = text[at + len(COMPAT_EVIDENCE_HEADING):]
    nxt = re.search(r"\n#{1,3} ", section)
    if nxt:
        section = section[:nxt.start()]
    written = set(_EVIDENCE_BULLET.findall(section))
    names = {r.name for r in adapters}
    out = []
    for n in sorted(names - written):
        out.append(Finding(SEV_ERROR, README,
            f"adapter `{n}` has no evidence line under "
            f"`{COMPAT_EVIDENCE_HEADING}` — say what it has been shown to do, "
            f"or that there is no execution record yet"))
    for n in sorted(written - names):
        out.append(Finding(SEV_ERROR, README,
            f"`{COMPAT_EVIDENCE_HEADING}` has a line for `{n}`, which the "
            f"adapter registry does not hold — a harness with no adapter "
            f"belongs in the designed-for line"))
    return out


# The guide's plan statuses (D5). The guide named plans and decisions and
# restated their status in prose ("parked", "paused", "frozen"); one had
# drifted. The block lists every plan or decision the guide names in
# backticks, outside its generated blocks, with the status its frontmatter
# holds now. A record is found by its file name under `things/` and kept
# only when its frontmatter id matches — no list of names here.
_PLAN_TYPES = ("plan", "decision")
_BACKTICKED_ID = re.compile(r"`([a-z0-9][a-z0-9-]*[a-z0-9])`")


def _things_by_stem(root: Path, view: RepositoryView | None) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    if view is None:
        base = root / "things"
        paths = ([p.relative_to(root).as_posix() for p in base.rglob("*.md")]
                 if base.is_dir() else [])
    else:
        paths = [p.as_posix() for p in view.list_paths(suffix=".md")
                 if p.as_posix().startswith("things/")]
    for rel in paths:
        out.setdefault(rel.rsplit("/", 1)[-1][:-3], []).append(rel)
    return out


def _db_plan_status(root: Path, view: RepositoryView | None,
                    rows: tuple[SubcommandRow, ...] | None) -> str:
    text = _read(root, OPERATOR_GUIDE, view) or ""
    _, body, _ = parse_frontmatter(text, source=root / OPERATOR_GUIDE)
    prose = _GENERATED.sub("", body if body else text)
    named = sorted(set(_BACKTICKED_ID.findall(prose)))
    by_stem = _things_by_stem(root, view)
    found = []
    for tid in named:
        for rel in sorted(by_stem.get(tid, [])):
            meta, _, err = parse_frontmatter(_read(root, rel, view) or "",
                                             source=root / rel)
            if err or not isinstance(meta, dict) or meta.get("id") != tid:
                continue
            if str(meta.get("type", "")) in _PLAN_TYPES:
                found.append((tid, str(meta["type"]), str(meta.get("status", ""))))
                break
    if not found:
        return "This guide names no plan or decision."
    lines = ["| Named in this guide | Type | Status now |", "|---|---|---|"]
    lines += [f"| `{tid}` | {typ} | `{status}` |" for tid, typ, status in found]
    return "\n".join(lines)


_DB_BUILDERS = {
    "plan-status": _db_plan_status,
    "toolbox": _db_toolbox,
    "commit-legs": _db_commit_legs,
    "adapters": _db_adapters,
    "spec-edges": _db_spec_edges,
}


def latest_release(root: Path, revision: str = "HEAD") -> tuple[str, str] | None:
    """(full commit id, version) of the newest `release: X.Y.Z` commit
    reachable from `revision`, or None when there is no such record (not a
    repository, no release yet). At a release commit's own pre-commit the
    newest release is the previous one, so the block it carries names the
    previous release; the first commit after the release regenerates it."""
    try:
        r = subprocess.run(
            ["git", "log", "--format=%H%x09%s", "--end-of-options", revision],
            cwd=root, capture_output=True, text=True, encoding="utf-8")
    except OSError:
        return None
    if r.returncode != 0:
        return None
    for line in r.stdout.splitlines():
        sha, _, subject = line.partition("\t")
        m = _RELEASE_SUBJECT.match(subject)
        if m:
            return sha.strip().lower(), m.group(1)
    return None


def _db_install(root: Path, view: RepositoryView | None) -> str | None:
    """The verified-install block for the newest release, or None when the
    release record, the public repository identity or an installer cannot
    be read — the caller reports that as could-not-look, never as clean."""
    revision = getattr(view, "commit_sha", None) or "HEAD"
    release = latest_release(root, revision)
    config = _read(root, SITE_CONFIG, view)
    repo = _SITE_REPOSITORY.search(config) if config else None
    if release is None or repo is None:
        return None
    sha, version = release
    try:
        at = RepositoryView.commit(root, sha)
        at.prefetch(("install.sh", "install.ps1"))  # two files, not the tree
        sh = hashlib.sha256(at.read_bytes("install.sh")).hexdigest()
        ps = hashlib.sha256(at.read_bytes("install.ps1")).hexdigest()
    except Exception:
        return None
    url = f"https://github.com/{repo.group(1)}.git"
    return "\n".join([
        f"The newest release is **{version}**, commit `{sha[:12]}`. Fetch exactly",
        "that commit, check the installer's bytes, then run it:",
        "",
        "```bash",
        "# macOS / Linux",
        f"RELEASE_COMMIT={sha}",
        f"INSTALLER_SHA256={sh}",
        "git init MarkdownLLM",
        "git -C MarkdownLLM config core.autocrlf false",
        f"git -C MarkdownLLM remote add origin {url}",
        'git -C MarkdownLLM fetch --depth 1 origin "$RELEASE_COMMIT:refs/remotes/origin/verified-release"',
        'git -C MarkdownLLM checkout --detach "$RELEASE_COMMIT"',
        'test "$(git -C MarkdownLLM rev-parse HEAD)" = "$RELEASE_COMMIT"',
        "cd MarkdownLLM",
        "printf '%s  install.sh\\n' \"$INSTALLER_SHA256\" | sha256sum -c -",
        "./install.sh",
        "```",
        "",
        "```powershell",
        "# Windows (PowerShell 7+)",
        f"$ReleaseCommit = '{sha}'",
        f"$InstallerSha256 = '{ps}'",
        "git init MarkdownLLM",
        "git -C MarkdownLLM config core.autocrlf false",
        f"git -C MarkdownLLM remote add origin {url}",
        'git -C MarkdownLLM fetch --depth 1 origin "${ReleaseCommit}:refs/remotes/origin/verified-release"',
        "git -C MarkdownLLM checkout --detach $ReleaseCommit",
        "if ((git -C MarkdownLLM rev-parse HEAD) -ne $ReleaseCommit) { throw 'release commit mismatch' }",
        "Set-Location MarkdownLLM",
        "if ((Get-FileHash ./install.ps1 -Algorithm SHA256).Hash.ToLowerInvariant() -ne $InstallerSha256) { throw 'installer hash mismatch' }",
        "./install.ps1",
        "```",
    ])


def build_docs_blocks(root: Path, view: RepositoryView | None = None,
                      rows: tuple[SubcommandRow, ...] | None = None,
                      ) -> dict[str, dict[str, str]]:
    """Canonical body for every managed block that can be built with what
    was supplied, keyed by doc then block name. Shared by `mdllm docs` and
    the coherence drift check — one source. Blocks that need the CLI
    inventory are omitted when `rows` is None; the check reports that. The
    README's install block joins only where the README carries its marker
    and the release record can be read."""
    out: dict[str, dict[str, str]] = {}
    for rel, names in DOCS_BLOCKS.items():
        out[rel] = {name: _pad(_DB_BUILDERS[name](root, view, rows)) for name in names
                    if rows is not None or name not in _NEEDS_ROWS}
    readme = _read(root, README, view)
    if readme is not None:
        readme_blocks: dict[str, str] = {}
        if _COMPAT_MARKER in readme:
            readme_blocks[COMPAT_BLOCK] = _pad(_db_compat(root, view, rows))
        if _INSTALL_MARKER in readme:
            body = _db_install(root, view)
            if body is not None:
                readme_blocks[INSTALL_BLOCK] = _pad(body)
        if readme_blocks:
            out[README] = readme_blocks
    return out


def _pad(body: str) -> str:
    """A blank line inside each marker. GitHub's renderer ends an HTML
    comment block at its own line; kramdown (the Pages build) does not, and
    swallows a table or list that follows the marker directly into one raw
    paragraph — the first live build of the operator guide showed the whole
    toolbox as unbroken text. Padding is part of the canonical body, so the
    same-builder drift check keeps it there."""
    return f"\n{body}\n"


# --------------------------------------------------------------- checks


def _mermaid_section(text: str, heading: str) -> str | None:
    """The first ```mermaid``` fence under a `## heading` line."""
    at = text.find(f"\n## {heading}")
    if at < 0:
        return None
    start = text.find("```mermaid", at)
    if start < 0:
        return None
    end = text.find("\n```", start + 10)
    return text[start:end] if end > 0 else text[start:]


def _when_bullets(text: str) -> set[str] | None:
    at = text.find(WHEN_HEADING)
    if at < 0:
        return None
    section = text[at + len(WHEN_HEADING):]
    nxt = re.search(r"\n#{1,3} ", section)
    if nxt:
        section = section[:nxt.start()]
    return set(_WHEN_BULLET.findall(section))


def _toolbox_findings(text: str, names: set[str]) -> list[Finding]:
    bullets = _when_bullets(text)
    if bullets is None:
        return [Finding(SEV_WARNING, TOOLBOX,
                        f"`{WHEN_HEADING}` not found — the toolbox annotation "
                        "completeness check could not run")]
    out = []
    for n in sorted(names - bullets):
        out.append(Finding(SEV_ERROR, TOOLBOX,
            f"subcommand `{n}` has no authored line under "
            f"`{WHEN_HEADING}` — say when a human would type it, or "
            f"the guide is silently incomplete"))
    for n in sorted(bullets - names):
        out.append(Finding(SEV_ERROR, TOOLBOX,
            f"`{WHEN_HEADING}` annotates `{n}`, which is not an mdllm "
            f"subcommand — remove the line or the guide documents a ghost"))
    return out


def _view3_findings(text: str, names: set[str]) -> list[Finding]:
    """Every subcommand has a node in View 3's `cli` subgraph, and every node
    there is a subcommand. The spec each one serves stays judgement."""
    section = _mermaid_section(text, "View 3")
    if section is None:
        return [Finding(SEV_WARNING, FRAMEWORK_MAP,
                        "View 3's mermaid block not found — the subcommand "
                        "node check could not run")]
    cli_at = section.find("subgraph cli")
    cli_end = section.find("\n    end", cli_at) if cli_at >= 0 else -1
    if cli_at < 0 or cli_end < 0:
        return [Finding(SEV_WARNING, FRAMEWORK_MAP,
                        "View 3 has no `subgraph cli` — the subcommand node "
                        "check could not run")]
    nodes = set()
    for _, label in _MERMAID_NODE.findall(section[cli_at:cli_end]):
        nodes.add(label.split("<br")[0].strip())
    out = []
    for n in sorted(names - nodes):
        out.append(Finding(SEV_ERROR, FRAMEWORK_MAP,
            f"View 3 has no node for subcommand `{n}` — add it to `subgraph "
            f"cli` and draw the one edge to what it serves"))
    for n in sorted(nodes - names):
        out.append(Finding(SEV_ERROR, FRAMEWORK_MAP,
            f"View 3 draws `{n}`, which is not an mdllm subcommand"))
    return out


def _view2_findings(text: str, specs: tuple[SpecRef, ...]) -> list[Finding]:
    """Every spec on disk has a node in View 2, and any status tag a node
    carries matches the spec's frontmatter. Absence of a tag is not a claim;
    unknown nodes are not checked (the manifesto's label is prose)."""
    section = _mermaid_section(text, "View 2")
    if section is None:
        return [Finding(SEV_WARNING, FRAMEWORK_MAP,
                        "View 2's mermaid block not found — the spec node "
                        "check could not run")]
    labels = []
    for _, label in _MERMAID_NODE.findall(section):
        first = label.split("<br")[0].strip()
        m = _STATUS_TAG.search(first)
        tag = m.group(1) if m else None
        name = _STATUS_TAG.sub("", first).strip() if m else first
        labels.append((name, tag))
    out = []
    for s in specs:
        hits = [(name, tag) for name, tag in labels if name in s.label_keys]
        if not hits:
            out.append(Finding(SEV_ERROR, FRAMEWORK_MAP,
                f"View 2 has no node for `{s.rel}` — every spec on disk "
                f"belongs on the map (add it to its band)"))
            continue
        for name, tag in hits:
            if tag and tag != s.status:
                out.append(Finding(SEV_ERROR, FRAMEWORK_MAP,
                    f"View 2 tags `{name}` as `({tag})` but `{s.rel}` is "
                    f"`{s.status}` — fix the label in the commit that "
                    f"changed the spec"))
    return out


_SUBGRAPH = re.compile(r'^\s*subgraph\s+[A-Za-z0-9_]+\s*\["([^"]*)"\]\s*$')
_ANY_NODE = re.compile(r'\b[A-Za-z][A-Za-z0-9_]*\["([^"]*)"\]')


def _subgraphs(section: str) -> list[tuple[str, list[str]]]:
    """(title, node labels) for each top-level `subgraph ID["title"] … end`
    in a mermaid block — nodes declared inline on an edge line included."""
    out: list[tuple[str, list[str]]] = []
    current: tuple[str, list[str]] | None = None
    depth = 0
    for line in section.splitlines():
        m = _SUBGRAPH.match(line)
        if m:
            depth += 1
            if depth == 1:
                current = (m.group(1), [])
            continue
        if line.strip() == "end" and depth:
            depth -= 1
            if depth == 0 and current is not None:
                out.append(current)
                current = None
            continue
        if current is not None:
            current[1].extend(_ANY_NODE.findall(line))
    return out


def _leading_word(label: str) -> str:
    return label.split("<br")[0].strip().split(" ")[0] if label.strip() else ""


def _commit_diagram_findings(text: str, hooks: tuple[GitHook, ...]
                             ) -> list[Finding]:
    """Estate-mechanics diagram 1 against the legs (D1). For each git hook
    with a leg that can refuse the commit, the diagram draws a subgraph whose
    title starts with the hook's name, and in it a node whose label starts
    with each such leg's command. A leg the git gate governs says so in its
    label (`git gate`), and a leg that never refuses is not drawn among the
    refusing. Keyed to `precommit.git_hooks` alone; the drawing's other
    nodes and every label's prose stay authored."""
    section = _mermaid_section("\n" + text, COMMIT_DIAGRAM_HEADING)
    if section is None:
        return [Finding(SEV_WARNING, ESTATE_MECHANICS,
            f"diagram 1 (the mermaid block under `## {COMMIT_DIAGRAM_HEADING}`) "
            "not found — the commit-diagram check could not run")]
    graphs = _subgraphs(section)
    out: list[Finding] = []
    for hook in hooks:
        refusing = [leg for leg in hook.legs if leg.refuses != REFUSES_NEVER]
        if not refusing:
            continue
        graph = next((g for g in graphs
                      if g[0].strip().lower().startswith(hook.name)), None)
        if graph is None:
            out.append(Finding(SEV_ERROR, ESTATE_MECHANICS,
                f"diagram 1 draws no `{hook.name}` subgraph — draw one titled "
                f"`{hook.name} …` with a node for each leg that can refuse the "
                f"commit: "
                + ", ".join(f"`{leg.command}`" for leg in refusing)))
            continue
        title, labels = graph
        drawn: dict[str, list[str]] = {}
        for label in labels:
            drawn.setdefault(_leading_word(label), []).append(label)
        for leg in refusing:
            hits = drawn.get(leg.command)
            if not hits:
                out.append(Finding(SEV_ERROR, ESTATE_MECHANICS,
                    f"diagram 1's `{hook.name}` subgraph has no node for the "
                    f"`{leg.command}` leg, which refuses the commit "
                    f"{_REFUSES_WORDS[leg.refuses]} — draw it "
                    f"(`{' '.join(p for p in (leg.command, leg.args) if p)}`)"))
            elif (leg.refuses == REFUSES_PER_GATE
                  and not any(re.search(r"git[ _]gate", h, re.IGNORECASE)
                              for h in hits)):
                out.append(Finding(SEV_ERROR, ESTATE_MECHANICS,
                    f"diagram 1 draws the `{leg.command}` leg of `{hook.name}` "
                    f"without its git gate — it refuses only where the "
                    f"repository's git gate blocks; say so in its label "
                    f"(`git gate`)"))
        for leg in hook.legs:
            if leg.refuses == REFUSES_NEVER and leg.command in drawn:
                out.append(Finding(SEV_ERROR, ESTATE_MECHANICS,
                    f"diagram 1 draws `{leg.command}` inside `{title}`, among "
                    f"`{hook.name}`'s refusing legs, but it never refuses — "
                    f"draw it outside that subgraph"))
    return out


# --------------------------------------------------------------- D2: the map against its owners


_ACC_DESCR = re.compile(r"accDescr\s*\{(.*?)\n\s*\}", re.DOTALL)
_NODE_DEF = re.compile(r'\b([A-Za-z][A-Za-z0-9_]*)\["([^"]*)"\]')
_SUBGRAPH_ID = re.compile(r'^\s*subgraph\s+([A-Za-z0-9_]+)\s*\["([^"]*)"\]\s*$')
_EDGE = re.compile(r'^\s*([A-Za-z][A-Za-z0-9_]*)\s*(-->|---|-\.->)\s*'
                   r'\|"?([^|"]*?)"?\|\s*([A-Za-z][A-Za-z0-9_]*)\s*$')
_SUBCOMMAND_COUNT = re.compile(
    r"\b(\d+)\s+(?:mechanical\s+|mdllm\s+)?subcommands\b")
_SPEC_COUNT = re.compile(r"\b(\d+)\s+spec(?:\s+things|s)\b")


def _acc_descr(section: str) -> str | None:
    """The text of a mermaid block's `accDescr { … }` — what a screen
    reader speaks in place of the drawing."""
    m = _ACC_DESCR.search(section)
    return m.group(1) if m else None


def _names_word(text: str, word: str) -> bool:
    """`word` appears as a whole name: a hyphen joins words, so
    `standing-watch` does not name `watch`."""
    return re.search(rf"(?<![\w-]){re.escape(word)}(?![\w-])", text,
                     re.IGNORECASE) is not None


def _label_names(label: str) -> set[str]:
    """The names a View 4 node label gives, normalised to registry
    spelling: `Claude Code / Codex` gives `claude-code` and `codex`."""
    first = re.sub(r"\(.*?\)", "", label.split("<br")[0]).strip().lower()
    return {re.sub(r"\s+", "-", part.strip()) for part in first.split("/")
            if part.strip()}


def _view4_findings(text: str, adapters: tuple[AdapterRow, ...]) -> list[Finding]:
    """View 4 against the adapter registry (D2): a node naming each
    registered adapter, inside the band whose title names its binding
    shape, and the accessible description naming each. The drawing's other
    nodes and every evidence note stay authored."""
    section = _mermaid_section("\n" + text, "View 4")
    if section is None:
        return [Finding(SEV_WARNING, FRAMEWORK_MAP,
                        "View 4's mermaid block not found — the adapter "
                        "check could not run")]
    graphs = _subgraphs(section)
    labels = [label for _, label in _NODE_DEF.findall(section)]
    acc = _acc_descr(section) or ""
    out: list[Finding] = []
    for row in adapters:
        keys = {row.name, *row.aliases}
        if not any(keys & _label_names(label) for label in labels):
            out.append(Finding(SEV_ERROR, FRAMEWORK_MAP,
                f"View 4 has no node for adapter `{row.name}` — the registry "
                f"holds it; draw it inside the `{row.shape}` band"))
        else:
            bands = [title for title, members in graphs
                     if any(keys & _label_names(m) for m in members)]
            if not any(row.shape in title.lower() for title in bands):
                owns = ("owns a project artifact" if row.shape == SHAPE_PROJECT
                        else "owns no project artifact")
                out.append(Finding(SEV_ERROR, FRAMEWORK_MAP,
                    f"View 4 draws adapter `{row.name}` outside the "
                    f"`{row.shape}` band — its render {owns}"))
        spellings = {s for n in keys for s in (n, n.replace("-", " "))}
        if not any(_names_word(acc, s) for s in spellings):
            out.append(Finding(SEV_ERROR, FRAMEWORK_MAP,
                f"View 4's accessible description does not name adapter "
                f"`{row.name}` — a screen reader hears that text in place of "
                f"the drawing"))
    return out


def _subgraph_members(section: str) -> dict[str, tuple[str, list[str]]]:
    """{subgraph id: (title, member node ids)} for each top-level subgraph."""
    out: dict[str, tuple[str, list[str]]] = {}
    current: str | None = None
    depth = 0
    for line in section.splitlines():
        m = _SUBGRAPH_ID.match(line)
        if m:
            depth += 1
            if depth == 1:
                current = m.group(1)
                out[current] = (m.group(2), [])
            continue
        if line.strip() == "end" and depth:
            depth -= 1
            if depth == 0:
                current = None
            continue
        if current is not None:
            out[current][1].extend(nid for nid, _ in _NODE_DEF.findall(line))
    return out


def _view2_edge_findings(text: str, specs: tuple[SpecRef, ...],
                         relations) -> list[Finding]:
    """Every View 2 edge whose label is a declared relation exists in the
    frontmatter (D2). An edge drawn from a band applies to each member; a
    `---` edge is symmetric and may sit on either side. A label that is not
    a relation is a conceptual arrow and is not checked — a rule about the
    label, not a list of exceptions."""
    section = _mermaid_section("\n" + text, "View 2")
    if section is None:
        return [Finding(SEV_WARNING, FRAMEWORK_MAP,
                        "View 2's mermaid block not found — the drawn-edge "
                        "check could not run")]
    rels = {str(r) for r in relations}
    labels = dict(_NODE_DEF.findall(section))
    groups = _subgraph_members(section)

    def spec_of(nid: str) -> SpecRef | None:
        label = labels.get(nid)
        if label is None:
            return None
        name = _STATUS_TAG.sub("", label.split("<br")[0].strip()).strip()
        return next((s for s in specs if name in s.label_keys), None)

    out: list[Finding] = []
    for line in section.splitlines():
        m = _EDGE.match(line)
        if not m:
            continue
        src, arrow, label, dst = m.groups()
        rel = label.strip()
        if rel not in rels:
            continue
        band = f" (drawn from the band `{groups[src][0]}`)" if src in groups else ""
        for s_id in (groups[src][1] if src in groups else [src]):
            for t_id in (groups[dst][1] if dst in groups else [dst]):
                s, t = spec_of(s_id), spec_of(t_id)
                if s is None or t is None:
                    continue
                if (rel, t.id) in s.edges:
                    continue
                if arrow == "---" and (rel, s.id) in t.edges:
                    continue
                out.append(Finding(SEV_ERROR, FRAMEWORK_MAP,
                    f"View 2 draws `{s.rel}` `{rel}` `{t.rel}`{band}, but "
                    f"`{s.rel}` declares no `{rel}` edge to `{t.id}` — the "
                    f"frontmatter wins; move the node to a band whose label "
                    f"is true of it, or draw the edge it declares"))
    return out


def _view3_accdescr_findings(text: str, names: set[str]) -> list[Finding]:
    """View 3's accessible description names every subcommand (D2; the
    plan's routed accDescr check, in its completeness form)."""
    section = _mermaid_section("\n" + text, "View 3")
    acc = _acc_descr(section) if section is not None else None
    if acc is None:
        return [Finding(SEV_WARNING, FRAMEWORK_MAP,
                        "View 3's accessible description not found — the "
                        "accDescr check could not run")]
    return [Finding(SEV_ERROR, FRAMEWORK_MAP,
                f"View 3's accessible description does not name subcommand "
                f"`{n}` — a screen reader hears that text in place of the "
                f"drawing, which carries it")
            for n in sorted(names) if not _names_word(acc, n)]


def _map_count_findings(text: str, subcommands: int | None,
                        specs: int) -> list[Finding]:
    """Every count the map states, at every occurrence (D2, folding in
    `mechanical-coherence-checks-backlog`'s View 1 count). The spec-thing
    count drifted by hand twice; the coherence check that replaced it read
    only the first "N mechanical subcommands" on the page. `subcommands` is
    None when the CLI inventory was not supplied — the caller says so."""
    out: list[Finding] = []

    def line_of(at: int) -> int:
        return text.count("\n", 0, at) + 1

    if subcommands is not None:
        for m in _SUBCOMMAND_COUNT.finditer(text):
            if int(m.group(1)) != subcommands:
                out.append(Finding(SEV_ERROR, FRAMEWORK_MAP,
                    f"line {line_of(m.start())} says {m.group(1)} subcommands "
                    f"but the CLI defines {subcommands} — fix every count in "
                    f"the commit the subcommand lands"))
    for m in _SPEC_COUNT.finditer(text):
        if int(m.group(1)) != specs:
            out.append(Finding(SEV_ERROR, FRAMEWORK_MAP,
                f"line {line_of(m.start())} says {m.group(1)} spec things but "
                f"{specs} root and docs/ files are typed "
                f"{', '.join(SPEC_TYPES)}"))
    return out


# --------------------------------------------------------------- D3: the newcomer path


GLOSSARY = "docs/glossary.md"
CONTRIBUTING = "CONTRIBUTING.md"

_FENCE_OPEN = re.compile(r"^\s*(```|~~~)\s*([\w-]*)")
_CODE_SPAN = re.compile(r"`[^`\n]*`")
_MD_LINK = re.compile(r"!?\[[^\]\n]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
_EXPLICIT_ANCHOR = re.compile(r"""<a\s+(?:id|name)\s*=\s*["']([^"']+)["']""")
_ATTR_ANCHOR = re.compile(r"\{:?\s*#([\w-]+)\s*\}")
_GENERATED = re.compile(r"<!-- generated:([\w-]+) -->.*?<!-- /generated:\1 -->",
                        re.DOTALL)
_SHELL_FENCES = {"bash", "sh", "shell", "console", "zsh", "powershell",
                 "pwsh", "ps1", "ps", "bat", "cmd"}


def public_docs(root: Path, view: RepositoryView | None = None) -> list[str]:
    """The human-facing pages D3 guards: README, CONTRIBUTING and every
    `docs/*.md` — the pages a newcomer reads and acts on."""
    out = [rel for rel in (README, CONTRIBUTING)
           if _read(root, rel, view) is not None]
    return out + _list_md(root, "docs", view)


def _prose_lines(text: str) -> list[tuple[int, str]]:
    """(line number, line) outside fenced code, with code spans blanked —
    what a reader follows as a link, not what a code sample shows."""
    out, fence = [], None
    for n, line in enumerate(text.split("\n"), 1):
        m = _FENCE_OPEN.match(line)
        if m:
            if fence is None:
                fence = m.group(1)
                continue
            if line.strip().startswith(fence):
                fence = None
                continue
        if fence is None:
            out.append((n, _CODE_SPAN.sub("", line)))
    return out


def _slug(heading: str) -> str:
    """The anchor GitHub's renderer — and the Pages build's GFM input —
    gives a heading: markup dropped, lowercased, punctuation but hyphens
    removed, spaces to hyphens."""
    h = re.sub(r"<[^>]+>", "", heading)
    h = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", h)
    h = h.replace("`", "").strip().lower()
    h = re.sub(r"[^\w\- ]", "", h)
    return h.replace(" ", "-")


def page_anchors(text: str) -> set[str]:
    """Every anchor a page offers: its headings' slugs (a repeated heading
    gets `-1`, `-2`, as the renderer numbers it) and its explicit anchors."""
    seen: dict[str, int] = {}
    out: set[str] = set()
    fence = None
    for line in text.split("\n"):
        m = _FENCE_OPEN.match(line)
        if m:
            if fence is None:
                fence = m.group(1)
            elif line.strip().startswith(fence):
                fence = None
            continue
        if fence is not None:
            continue
        h = _HEADING.match(line)
        if h:
            s = _slug(_ATTR_ANCHOR.sub("", h.group(2)))
            k = seen.get(s, 0)
            seen[s] = k + 1
            out.add(s if k == 0 else f"{s}-{k}")
        out.update(_EXPLICIT_ANCHOR.findall(line))
        out.update(_ATTR_ANCHOR.findall(line))
    return out


class _Tree:
    """File and folder existence under a root, through a view when given."""

    def __init__(self, root: Path, view: RepositoryView | None):
        self.root, self.view = root, view
        self._dirs: set[str] | None = None

    def is_file(self, rel: str) -> bool:
        if self.view is None:
            return (self.root / rel).is_file()
        return _read(self.root, rel, self.view) is not None

    def is_dir(self, rel: str) -> bool:
        rel = rel.rstrip("/")
        if self.view is None:
            return (self.root / rel).is_dir() if rel else True
        if self._dirs is None:
            dirs: set[str] = {""}
            for p in self.view.list_paths():
                parts = p.as_posix().split("/")[:-1]
                for i in range(1, len(parts) + 1):
                    dirs.add("/".join(parts[:i]))
            self._dirs = dirs
        return rel in self._dirs


def link_findings(root: Path, view: RepositoryView | None = None) -> list[Finding]:
    """Every relative link in the public docs reaches a file or folder in the
    tree, and every `#anchor` it names exists on the target page (D3).
    External links, mail links and code are not read. A link that climbs
    out of the repository is broken by definition."""
    tree = _Tree(root, view)
    anchors: dict[str, set[str]] = {}
    out: list[Finding] = []
    for rel in public_docs(root, view):
        text = _read(root, rel, view) or ""
        here = posixpath.dirname(rel)
        for n, line in _prose_lines(text):
            for m in _MD_LINK.finditer(line):
                target = m.group(1)
                if re.match(r"^[a-zA-Z][\w+.-]*:", target) or target.startswith("//"):
                    continue
                path, _, frag = target.partition("#")
                path = unquote(path.split("?", 1)[0])
                if path:
                    dest = posixpath.normpath(posixpath.join(here, path))
                    if dest == ".":
                        dest = ""
                    if dest.startswith("../") or dest == "..":
                        out.append(Finding(SEV_ERROR, rel,
                            f"line {n}: link `{target}` climbs out of the "
                            f"repository — link inside it, or to the web"))
                        continue
                    if not (tree.is_file(dest) or tree.is_dir(dest)):
                        out.append(Finding(SEV_ERROR, rel,
                            f"line {n}: link `{target}` reaches nothing — "
                            f"`{dest}` is not in the tree"))
                        continue
                else:
                    dest = rel
                if not frag or not dest.endswith(".md") or not tree.is_file(dest):
                    continue
                if dest not in anchors:
                    anchors[dest] = page_anchors(_read(root, dest, view) or "")
                if unquote(frag) not in anchors[dest]:
                    out.append(Finding(SEV_ERROR, rel,
                        f"line {n}: link `{target}` names an anchor `#{frag}` "
                        f"that `{dest}` does not have — no heading or "
                        f"explicit anchor by that name"))
    return out


_LAUNCHER = re.compile(
    r"(?<![\w/.-])(?:mdllm|(?:[\w./\\-]*[/\\])?mdllm\.(?:py|sh|ps1))[\"']?"
    r"\s+([a-z][a-z0-9-]*)((?:[ \t]+[^\s`|]+)*)")
_FLAG = re.compile(r"^--[a-z0-9][a-z0-9-]*$")


def _flag_errors(rel: str, n: int, sub: str, rest: str,
                 by: dict[str, SubcommandRow]) -> list[Finding]:
    row = by.get(sub)
    if row is None:
        return [Finding(SEV_ERROR, rel,
            f"line {n}: `mdllm {sub}` is not a registered subcommand — "
            f"`mdllm --help` lists them")]
    tokens = rest.split()
    nested = dict(row.nested)
    chosen = next((t for t in tokens if t in nested), None)
    if chosen is not None:
        allowed = row.options | nested[chosen]
    else:
        allowed = row.options.union(*nested.values()) if nested else row.options
    out = []
    for t in tokens:
        flag = t.split("=", 1)[0].rstrip(".,;:)]")
        if _FLAG.match(flag) and flag not in allowed:
            where = f"{sub} {chosen}" if chosen else sub
            out.append(Finding(SEV_ERROR, rel,
                f"line {n}: `mdllm {where}` takes no `{flag}` — "
                f"`mdllm {where} --help` lists what it takes"))
    return out


def command_findings(root: Path, view: RepositoryView | None,
                     rows: tuple[SubcommandRow, ...]) -> list[Finding]:
    """Every `mdllm <subcommand>` the public docs name outside generated
    blocks is registered, and every `--flag` given with it belongs to it,
    nested subcommands included (D3). Read where a reader would copy a
    command from: code spans and shell fences. A code span that starts with
    a subcommand's bare name and passes a flag (`docs --check`) is read as
    that subcommand. A flag named on its own, with no subcommand beside it,
    cannot be attributed, so it is not read."""
    by = {r.name: r for r in rows}
    out: list[Finding] = []
    for rel in public_docs(root, view):
        raw = _read(root, rel, view) or ""
        # Blank generated blocks but keep their lines, so numbers stay true.
        text = _GENERATED.sub(lambda m: "\n" * m.group(0).count("\n"), raw)
        fence, lang = None, ""
        for n, line in enumerate(text.split("\n"), 1):
            m = _FENCE_OPEN.match(line)
            if m:
                if fence is None:
                    fence, lang = m.group(1), m.group(2).lower()
                    continue
                if line.strip().startswith(fence):
                    fence = None
                    continue
            if fence is not None:
                if lang in _SHELL_FENCES and not line.lstrip().startswith("#"):
                    for c in _LAUNCHER.finditer(line):
                        out.extend(_flag_errors(rel, n, c.group(1), c.group(2), by))
                continue
            for span in _CODE_SPAN.findall(line):
                body = span.strip("`")
                hits = list(_LAUNCHER.finditer(body))
                for c in hits:
                    out.extend(_flag_errors(rel, n, c.group(1), c.group(2), by))
                if not hits:
                    tokens = body.split()
                    if (tokens and tokens[0] in by
                            and any(t.startswith("--") for t in tokens[1:])):
                        out.extend(_flag_errors(rel, n, tokens[0],
                                                " ".join(tokens[1:]), by))
    return out


_GLOSSARY_ROW = re.compile(
    r'^\|\s*<a id="([^"]+)"></a>(.*?)\|(.*?)\|(.*?)\|(.*?)\|\s*$', re.MULTILINE)


def _glossary_words(word_cell: str, plain_cell: str) -> set[str]:
    """The spellings a defining page may use for a row: the bold word, each
    of its `/` alternatives, a parenthesised alias in the word cell, and
    any word the row gives in italics as the specs' own."""
    words: set[str] = set()
    for bold in re.findall(r"\*\*([^*]+)\*\*", word_cell):
        words.add(bold.strip())
        words.update(p.strip() for p in bold.split("/"))
    words.update(re.findall(r"(?<!\*)\*([^*]+)\*(?!\*)", f"{word_cell} {plain_cell}"))
    words.update(re.findall(r"\(([^)`*]+)\)", word_cell))
    return {w.strip() for w in words
            if len(w.strip()) > 1 and not w.strip().isdigit()}


def glossary_findings(root: Path, view: RepositoryView | None = None) -> list[Finding]:
    """Every glossary row's "Defined in" names files that exist and use the
    row's word (D3). A dash means the word is defined nowhere; a `→ Section`
    after a file must name a heading on it, or the heading's opening words. Keyed to the files themselves —
    no list of exceptions."""
    text = _read(root, GLOSSARY, view)
    if text is None:
        return []
    out: list[Finding] = []
    for m in _GLOSSARY_ROW.finditer(text):
        anchor, word_cell, plain_cell, _, defined = m.groups()
        refs = re.findall(r"`([^`]+)`(?:\s*→\s*([^,|`]+))?", defined)
        if not refs:
            if defined.strip() not in ("—", "-", ""):
                out.append(Finding(SEV_ERROR, GLOSSARY,
                    f"row `{anchor}`: \"Defined in\" names no file in "
                    f"backticks and is not a dash — name the page, or say "
                    f"nowhere with —"))
            continue
        words = _glossary_words(word_cell, plain_cell)
        for ref, section in refs:
            body = _read(root, ref, view)
            if body is None:
                out.append(Finding(SEV_ERROR, GLOSSARY,
                    f"row `{anchor}`: defined in `{ref}`, which does not exist"))
                continue
            if not any(_names_word(body, w) for w in words):
                out.append(Finding(SEV_ERROR, GLOSSARY,
                    f"row `{anchor}`: defined in `{ref}`, which never uses "
                    f"the word ({', '.join(sorted(words))}) — point the row "
                    f"at the page that does"))
            # A pointer may name a heading by its opening words: "→ The
            # Accumulation" lands on "The Accumulation: Why Capture This Way".
            section = section.strip()
            if section and not any(a.startswith(_slug(section))
                                   for a in page_anchors(body)):
                out.append(Finding(SEV_ERROR, GLOSSARY,
                    f"row `{anchor}`: points at `{ref}` → {section}, and "
                    f"`{ref}` has no such heading"))
    return out


def docs_block_findings(root: Path, view: RepositoryView | None = None,
                        rows: tuple[SubcommandRow, ...] | None = None,
                        ) -> list[Finding]:
    """The coherence leg: block drift (Error) plus the completeness checks
    over the authored halves, and the estate-mechanics commit diagram against
    the hook legs. Framework root only — the caller gates.
    Without the CLI inventory the inventory-dependent checks say they could
    not look; they never pass by omission."""
    findings: list[Finding] = []
    blocks = build_docs_blocks(root, view, rows)
    texts = {rel: _read(root, rel, view) for rel in (*DOCS_BLOCKS, *blocks)}
    readme = _read(root, README, view)
    if (readme is not None and _INSTALL_MARKER in readme
            and INSTALL_BLOCK not in blocks.get(README, {})):
        findings.append(Finding(SEV_WARNING, README,
            "the install block could not be built — no `release: X.Y.Z` commit, "
            f"no `repository:` in {SITE_CONFIG}, or an installer missing at the "
            "release — so the pin was not checked"))
    # D6: where the README carries the generated adapter rows, the written
    # evidence beneath them answers for every registered adapter.
    if readme is not None and _COMPAT_MARKER in readme:
        findings.extend(compat_evidence_findings(readme, adapter_rows()))
    for rel, bodies in blocks.items():
        text = texts[rel]
        if text is None:
            findings.append(Finding(SEV_WARNING, rel,
                "not readable from the selected view — its derived blocks "
                "could not be checked"))
            continue
        present, drifted = domain_kernel_status(text, bodies)
        for name in sorted(set(bodies) - set(present)):
            findings.append(Finding(SEV_ERROR, rel,
                f"managed block `{name}` is missing — add "
                f"`<!-- generated:{name} -->…<!-- /generated:{name} -->` and "
                f"run `mdllm docs .`"))
        for name in drifted:
            findings.append(Finding(SEV_ERROR, rel,
                f"managed block `{name}` drifted from a fresh build — run "
                f"`mdllm docs .` and commit the result"))
    if rows is None:
        findings.append(Finding(SEV_WARNING, TOOLBOX,
            "the CLI's subcommand inventory was not supplied to this call — "
            "the toolbox drift and annotation checks, View 3's node and "
            "accessible-description checks, and the map's subcommand counts "
            "could not run (`mdllm coherence` and `mdllm docs --check` "
            "supply it)"))
    else:
        names = subcommand_names(rows)
        if texts[TOOLBOX] is not None:
            findings.extend(_toolbox_findings(texts[TOOLBOX], names))
        if texts[FRAMEWORK_MAP] is not None:
            findings.extend(_view3_findings(texts[FRAMEWORK_MAP], names))
            findings.extend(_view3_accdescr_findings(texts[FRAMEWORK_MAP], names))
    fmap = texts[FRAMEWORK_MAP]
    if fmap is not None:
        specs = spec_set(root, view)
        findings.extend(_view2_findings(fmap, specs))
        relations = (load_schema(root, view) or {}).get("relations")
        if isinstance(relations, list):
            findings.extend(_view2_edge_findings(fmap, specs, relations))
        else:
            findings.append(Finding(SEV_WARNING, FRAMEWORK_MAP,
                "no relation vocabulary declared in _schema.yaml — View 2's "
                "drawn-edge check could not tell a relation from a "
                "conceptual arrow, so it did not run"))
        findings.extend(_view4_findings(fmap, adapter_rows()))
        findings.extend(_map_count_findings(
            fmap, len(rows) if rows is not None else None, len(specs)))
    # D3: the newcomer path — links, anchors, commands, flags, and where
    # the glossary says each word is defined.
    findings.extend(link_findings(root, view))
    findings.extend(glossary_findings(root, view))
    if rows is not None:
        findings.extend(command_findings(root, view, rows))
    # The commit diagram is checked where the page exists; a root without
    # it makes no claim to check (the same rule the map's views follow).
    mechanics = _read(root, ESTATE_MECHANICS, view)
    if mechanics is not None:
        findings.extend(_commit_diagram_findings(mechanics, git_hooks()))
    return findings


# --------------------------------------------------------------- the command


def cmd_docs(args, rows: tuple[SubcommandRow, ...] | None = None) -> int:
    """Regenerate the derived blocks in docs/, or `--check` them for drift.
    `rows` is injected by the CLI (the composition root) — see the module
    docstring for why this module never fetches it."""
    root = Path(args.path).resolve()
    if not (root / ".markdownllm").is_file():
        sys.exit("mdllm: docs requires a framework root (.markdownllm not found)")
    if rows is None:
        sys.exit("mdllm: docs needs the CLI's subcommand inventory — run it as "
                 "`mdllm docs`, which supplies it")
    blocks = build_docs_blocks(root, None, rows)

    if args.check:
        findings = docs_block_findings(root, None, rows)
        errors = [f for f in findings if f.severity == SEV_ERROR]
        for f in findings:
            print(f"  {f.severity:<8} {f.thing}: {f.message}")
        if errors:
            print(f"docs: {len(errors)} Error(s) — run `mdllm docs {args.path}` "
                  "for block drift; the completeness findings are authored fixes")
            return 1
        print(f"docs: in sync ({sum(len(b) for b in blocks.values())} block(s), "
              f"{len(rows)} subcommands)")
        return 0

    total = 0
    for rel, bodies in blocks.items():
        p = root / rel
        if not p.is_file():
            print(f"docs: {rel} not found — skipped")
            continue
        text = p.read_text(encoding="utf-8")
        new_text, written, missing = apply_domain_kernel(text, bodies)
        if new_text != text:
            p.write_text(new_text, encoding="utf-8", newline="\n")
        total += len(written)
        print(f"docs: {rel} — wrote {len(written)} block(s)"
              + (f"; not present: {', '.join(missing)}" if missing else ""))
    if not total:
        print("docs: no managed blocks found — add the markers, then re-run")
        return 1
    return 0
