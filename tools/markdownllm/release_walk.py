"""The release walk, made a gate: a release commit must carry its walked set.

git-workflow.md → The Release Walk has said since v3.33 that a release runs
the four beats on itself and that "the CHANGELOG entry records the walked
set". Nothing checked it, and no release recorded one: 3.60.0 shipped a
README saying a workspace is born with no skills, the day after the
framework began shipping eight (found by hand 2026-12-19, fixed in 9c73615).
The documentation audit of 2026-10-20 had found the same class once and
left no standing step behind. A procedure nothing runs is an honour-system
promise, and this repository's record is that those hold only as far as a
mechanism checks them.

So the release commit is now recognised by what it does, not by what its
message says: the candidate CHANGELOG gains a `## [X.Y.Z]` heading that HEAD
does not have (every release since 3.0 cut its heading in the `release:`
commit itself). That new section must carry a `### Walked set` subsection
naming every file of the walk perimeter, each with a verdict:

    ### Walked set

    - `README.md` — revised: the skills line said none at birth
    - `docs/toolbox.md` — consistent

The perimeter is the human-facing prose no gate cues — front-door files that
are not things (README, CONTRIBUTING, CLAUDE.md), every top-level page under
`docs/` — plus the two authored surfaces whose aspirational prose outlived
what was built: the manifesto, and AGENTS.md (its routing descriptions and
spec catalog are the dark region the commit gate cannot read). Derived from
the tree, never listed by hand, so a new doc joins the walk the day it lands.

The verdict is the walker's judgement; the gate checks only that one was
recorded for every file. The walk asks two questions of each file, not one:
does it contradict what this release changed, and what does this release add
that it fails to mention? The second is the question the per-commit gate
structurally cannot ask (an addition moves no claim), and the one today's
stale docs failed.
"""

from __future__ import annotations

import re
import subprocess
from pathlib import Path

from .model import Finding, SEV_ERROR, parse_frontmatter

WALKED_SET_HEADING = "### Walked set"
VERDICTS = ("consistent", "revised", "contradiction")

_VERSION_HEADING = re.compile(r"^## \[(\d+\.\d+\.\d+)\]", re.MULTILINE)
_ALWAYS_WALKED = ("AGENTS.md", "llm-driven-systems.manifesto.md")
_NEVER_WALKED = {"CHANGELOG.md", "kernel.md"}   # the entry itself; generated
_ENTRY = re.compile(r"^\s*[-*]\s+`([^`]+)`(.*)$")


def released_versions(changelog: str) -> list[str]:
    """Every `## [X.Y.Z]` heading in a CHANGELOG, in order."""
    return _VERSION_HEADING.findall(changelog or "")


def section(changelog: str, version: str) -> str:
    """The body of one version's CHANGELOG section, heading excluded."""
    m = re.search(rf"^## \[{re.escape(version)}\][^\n]*\n", changelog,
                  re.MULTILINE)
    if not m:
        return ""
    rest = changelog[m.end():]
    nxt = re.search(r"^## ", rest, re.MULTILINE)
    return rest[:nxt.start()] if nxt else rest


def walked_set(section_text: str) -> dict[str, str] | None:
    """{path: verdict or ""} from a section's `### Walked set`, or None
    when the subsection is absent. A path whose line names no verdict maps
    to ""; the first verdict word on the line is the one taken."""
    lines = section_text.splitlines()
    try:
        start = next(i for i, ln in enumerate(lines)
                     if ln.strip().lower() == WALKED_SET_HEADING.lower())
    except StopIteration:
        return None
    out: dict[str, str] = {}
    for ln in lines[start + 1:]:
        if ln.startswith("### ") or ln.startswith("## "):
            break
        m = _ENTRY.match(ln)
        if not m:
            continue
        path, tail = m.group(1).strip(), m.group(2).lower()
        found = [(tail.find(v), v) for v in VERDICTS if v in tail]
        out[path] = min(found)[1] if found else ""
    return out


def walk_perimeter(root: Path, paths: list[str], read_text) -> list[str]:
    """The files a release must walk, from the candidate's own path list.

    `paths` are the candidate's repository-relative paths; `read_text(rel)`
    reads one from the same candidate. Top-level markdown that is not a
    `type: specification` (the catalog and the commit gate own those), every
    top-level `docs/*.md`, and the always-walked authored surfaces."""
    out: set[str] = set()
    present = set(paths)
    for rel in paths:
        parts = rel.split("/")
        top = len(parts) == 1 and rel.endswith(".md")
        doc = len(parts) == 2 and parts[0] == "docs" and rel.endswith(".md")
        if not (top or doc) or rel in _NEVER_WALKED:
            continue
        if top and rel not in _ALWAYS_WALKED:
            meta, _, err = parse_frontmatter(read_text(rel) or "",
                                             source=root / rel)
            if not err and isinstance(meta, dict) and meta.get("type"):
                continue            # a thing: the commit gate can cue it
        out.add(rel)
    out.update(p for p in _ALWAYS_WALKED if p in present)
    return sorted(out)


def _head_changelog(root: Path) -> str | None:
    """CHANGELOG.md at HEAD; None when there is no HEAD to compare with."""
    try:
        shown = subprocess.run(
            ["git", "show", "HEAD:CHANGELOG.md"], cwd=root,
            capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None
    return shown.stdout if shown.returncode == 0 else None


def release_walk_findings(root: Path, candidate_changelog: str | None,
                          paths: list[str], read_text,
                          head_changelog: str | None = None) -> list[Finding]:
    """Errors for a release being cut without its walked set.

    A release is being cut when the candidate CHANGELOG has a version
    heading HEAD's does not. No HEAD, or no CHANGELOG, means nothing to
    compare and nothing is refused."""
    if not candidate_changelog:
        return []
    if head_changelog is None:
        head_changelog = _head_changelog(root)
        if head_changelog is None:
            return []
    cut = [v for v in released_versions(candidate_changelog)
           if v not in set(released_versions(head_changelog))]
    findings: list[Finding] = []
    perimeter = walk_perimeter(root, paths, read_text)
    for version in cut:
        recorded = walked_set(section(candidate_changelog, version))
        where = f"CHANGELOG [{version}]"
        if recorded is None:
            findings.append(Finding(SEV_ERROR, where,
                f"release {version} is being cut with no `{WALKED_SET_HEADING}` "
                f"— walk the {len(perimeter)} perimeter file(s) and record each "
                f"as `- `path` — consistent | revised | contradiction`; ask of "
                f"each both what this release changed that it contradicts and "
                f"what this release adds that it fails to mention "
                f"(git-workflow.md → The Release Walk)"))
            continue
        missing = [p for p in perimeter if p not in recorded]
        unjudged = [p for p in perimeter if recorded.get(p) == ""]
        if missing:
            findings.append(Finding(SEV_ERROR, where,
                f"the walked set omits {len(missing)} perimeter file(s): "
                + ", ".join(f"`{p}`" for p in missing)
                + " — walk each and record its verdict"))
        if unjudged:
            findings.append(Finding(SEV_ERROR, where,
                f"the walked set names {len(unjudged)} file(s) with no "
                f"verdict ({' | '.join(VERDICTS)}): "
                + ", ".join(f"`{p}`" for p in unjudged)))
    return findings
