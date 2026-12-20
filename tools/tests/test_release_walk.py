"""The release walk is a gate: a release commit records its walked set.

Pinned here: a candidate CHANGELOG that cuts a version HEAD lacks must carry
`### Walked set` naming every perimeter file with a verdict; the perimeter is
derived from the tree (front-door files that are not things, top-level
docs/*.md, AGENTS.md and the manifesto), and a commit that cuts no version is
never asked. Pure functions — no git, no network.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from markdownllm.release_walk import (  # noqa: E402
    release_walk_findings, walk_perimeter, walked_set)

ROOT = Path("/scratch")
HEAD = "# Changelog\n\n## [Unreleased]\n\n## [1.0.0] - 2026-12-01\n\nOld.\n"
FILES = {
    "README.md": "# Readme\n",
    "CONTRIBUTING.md": "# Contributing\n",
    "AGENTS.md": "# Agent\n",
    "llm-driven-systems.manifesto.md": "---\nid: m\ntype: manifesto\n---\n",
    "thing.md": "---\nid: thing\ntype: specification\n---\n",
    "CHANGELOG.md": HEAD,
    "kernel.md": "---\nid: kernel\n---\n",
    "docs/guide.md": "---\nid: g\ntype: guide\n---\n",
    "docs/plans/old.md": "# a plan\n",
    "tools/x.py": "",
}
PERIMETER = ["AGENTS.md", "CONTRIBUTING.md", "README.md", "docs/guide.md",
             "llm-driven-systems.manifesto.md"]


def _findings(candidate: str):
    return release_walk_findings(ROOT, candidate, list(FILES),
                                 FILES.get, head_changelog=HEAD)


def _release(walked: str | None) -> str:
    body = "\n## [1.1.0] - 2026-12-19\n\nNew things.\n"
    if walked is not None:
        body += "\n### Walked set\n\n" + walked + "\n"
    return HEAD.replace("\n## [1.0.0]", body + "\n## [1.0.0]")


def test_the_perimeter_is_derived_from_the_tree():
    assert walk_perimeter(ROOT, list(FILES), FILES.get) == PERIMETER


def test_a_commit_that_cuts_no_version_is_never_asked():
    assert _findings(HEAD + "\nAn unreleased note.\n") == []


def test_a_release_with_no_walked_set_is_refused():
    out = _findings(_release(None))
    assert len(out) == 1 and "no `### Walked set`" in out[0].message
    assert "fails to mention" in out[0].message


def test_a_release_omitting_a_perimeter_file_is_refused():
    walked = "\n".join(f"- `{p}` — consistent" for p in PERIMETER[:-1])
    out = _findings(_release(walked))
    assert len(out) == 1 and "omits 1" in out[0].message
    assert "llm-driven-systems.manifesto.md" in out[0].message


def test_a_file_named_without_a_verdict_is_refused():
    walked = "\n".join(f"- `{p}` — consistent" for p in PERIMETER[1:])
    walked += f"\n- `{PERIMETER[0]}` — looked at it"
    out = _findings(_release(walked))
    assert len(out) == 1 and "no verdict" in out[0].message


def test_a_complete_walked_set_passes():
    walked = "\n".join(
        f"- `{p}` — {v}" for p, v in zip(
            PERIMETER, ["revised: the routing row", "consistent",
                        "consistent", "contradiction: raised a conflict",
                        "consistent"]))
    assert _findings(_release(walked)) == []


def test_the_first_verdict_on_a_line_is_taken():
    got = walked_set("### Walked set\n- `a.md` — revised, now consistent\n")
    assert got == {"a.md": "revised"}
