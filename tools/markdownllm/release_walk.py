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


def _git(root: Path, *args: str) -> subprocess.CompletedProcess | None:
    """One git question; None when git could not be run or did not return."""
    try:
        return subprocess.run(
            ["git", *args], cwd=root, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None


ABSENT, PRESENT, UNKNOWN = "absent", "present", "unknown"


def head_changelog_state(root: Path) -> tuple[str, str | None]:
    """What HEAD holds for CHANGELOG.md: `(state, text)`.

    `(PRESENT, text)` when HEAD's tree has it. `(ABSENT, None)` when there is
    nothing before this commit to hold one: no HEAD yet (the first commit, an
    orphan branch), or a HEAD whose tree has no CHANGELOG.md. `(UNKNOWN,
    None)` when git could not answer (it could not be run, it timed out, or
    it failed in any other way): "could not look" is never "no release".
    Until 2026-12-20 all three read as one None and the gate passed on each."""
    shown = _git(root, "show", "HEAD:CHANGELOG.md")
    if shown is None:
        return UNKNOWN, None
    if shown.returncode == 0:
        return PRESENT, shown.stdout
    head = _git(root, "rev-parse", "--verify", "-q", "HEAD")
    if head is None:
        return UNKNOWN, None
    if head.returncode == 1 and not head.stdout.strip():
        return ABSENT, None         # no HEAD yet: nothing was released before
    if head.returncode != 0:
        return UNKNOWN, None
    listed = _git(root, "ls-tree", "HEAD", "--", "CHANGELOG.md")
    if listed is None or listed.returncode != 0:
        return UNKNOWN, None
    if not listed.stdout.strip():
        return ABSENT, None         # HEAD's tree holds no CHANGELOG.md
    return UNKNOWN, None            # it is there, and git could not show it


def _head_changelog(root: Path) -> str | None:
    """The previous CHANGELOG's text: empty when HEAD holds none, None when
    git could not answer. `head_changelog_state` keeps the two apart from an
    empty file at HEAD."""
    state, text = head_changelog_state(root)
    if state == UNKNOWN:
        return None
    return text if state == PRESENT else ""


def _version_key(version: str) -> tuple[int, ...]:
    return tuple(int(part) for part in version.split("."))


def _could_not_look(what: str) -> Finding:
    return Finding(SEV_ERROR, "CHANGELOG.md",
        f"the previous CHANGELOG could not be read — git did not answer for "
        f"`HEAD:CHANGELOG.md` (not a repository, a timeout, or a git error) "
        f"— so the release gate cannot tell {what}. Run `git status` here, "
        f"fix what it reports, and run again")


def release_walk_findings(root: Path, candidate_changelog: str | None,
                          paths: list[str], read_text,
                          head_changelog: str | None = None) -> list[Finding]:
    """Errors for a release being cut without its walked set.

    A release is being cut when the candidate CHANGELOG has a version
    heading HEAD's does not. Where HEAD holds no previous CHANGELOG (no HEAD
    yet, an orphan or rewritten history, a HEAD whose tree has none) only the
    candidate's newest heading is a cut: it still fails closed for a real new
    release, but counting every historical heading made a first commit of a
    real tree a gate nobody could pass. When git cannot say what HEAD holds
    the gate cannot tell, and says so as an Error.

    The candidate side fails closed too. `candidate_changelog` is None when
    the candidate holds no readable CHANGELOG; `paths` says which: a
    CHANGELOG.md that is in the candidate's paths but could not be read is
    an Error, and so is a candidate without one when HEAD has one (the
    commit deletes it). Only a candidate and a HEAD that both lack one — a
    tree that never had a CHANGELOG — cut nothing.

    `head_changelog`, when handed in, is HEAD's text; empty text means HEAD
    holds none."""
    if candidate_changelog is None and "CHANGELOG.md" in paths:
        return [Finding(SEV_ERROR, "CHANGELOG.md",
            "the candidate's CHANGELOG.md is in the tree but could not be "
            "read, so the release gate cannot tell whether a release is "
            "being cut. Make it readable UTF-8 text and run again")]
    if candidate_changelog is not None and not released_versions(
            candidate_changelog):
        return []                   # no version heading: nothing can be cut
    if head_changelog is not None:
        state = PRESENT if head_changelog else ABSENT
        head_text = head_changelog or None
    else:
        state, head_text = head_changelog_state(root)
    if candidate_changelog is None:
        if state == UNKNOWN:
            return [_could_not_look("whether this commit deletes it")]
        if state == PRESENT:
            return [Finding(SEV_ERROR, "CHANGELOG.md",
                "this commit deletes CHANGELOG.md, which HEAD has — the "
                "release record is not removed by a commit. Restore it "
                "(`git restore --staged --worktree CHANGELOG.md`)")]
        return []                   # never had one: nothing to cut or delete
    if state == UNKNOWN:
        return [_could_not_look("whether a release is being cut")]
    candidate_versions = released_versions(candidate_changelog)
    if state == ABSENT:
        # Nothing before this commit to compare with: a first commit, an
        # orphan or rewritten history. Only the newest heading can be the
        # release this commit cuts; the rest is history it carries. Counting
        # all of them asked a real tree's first commit for 86 walked sets.
        cut = [max(candidate_versions, key=_version_key)]
    else:
        previous = set(released_versions(head_text or ""))
        cut = [v for v in candidate_versions if v not in previous]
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
