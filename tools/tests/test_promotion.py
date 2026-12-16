"""Where a promoted insight went (thing.md → promoted_to; session-memory.md →
Where A Promotion Lands). `promoted_to` may name a thing — a skill included,
since a skill is a thing whose id is its folder — with an optional
`#section`, or `AGENTS.md#section`. The floor warns when a promoted insight
names nothing, or names a place the workspace does not hold; the reckoning
treats an active insight whose every entry resolves as already promoted.

Run: python -m pytest tools/tests/test_promotion.py -q
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from corpus_harness import all_findings, messages, thing_text, write  # noqa: E402
from markdownllm.promotion import (  # noqa: E402
    heading_slug, promotion_targets, unresolved_targets,
)

AGENTS = "# Agent\n\n## Workspace Rules\n\n- one\n\n## Purpose, Persona and Expertise\n"
SKILL = """\
---
name: weekly-review
description: >-
  Run the weekly review. Use when the weekly trigger fires or the user asks
  to review the week.
id: weekly-review
type: skill
status: stable
version: 1.0
created: 2026-12-15
---

# Weekly Review

## Steps

1. Read what fired.
"""


def _corpus(tmp_path: Path, promoted_to: str | None, status: str = "promoted") -> Path:
    root = tmp_path / "ws"
    write(root, "AGENTS.md", AGENTS)
    write(root, "skills/weekly-review/SKILL.md", SKILL)
    fm = f"id: lesson\ntype: insight\nstatus: {status}\ncreated: 2026-12-01"
    if promoted_to is not None:
        fm += f"\npromoted_to: {promoted_to}"
    write(root, "things/insights/lesson.md", thing_text(fm))
    return root


def _promotion_warnings(root: Path) -> list[str]:
    return [m for m in messages(all_findings(root), "Warning")
            if "promoted" in m or "promoted_to" in m]


def test_forms_read_the_same():
    assert promotion_targets("a; b#x") == ["a", "b#x"]
    assert promotion_targets(["a", "b#x"]) == ["a", "b#x"]
    assert promotion_targets(None) == []
    assert heading_slug("Purpose, Persona and Expertise") == "purpose-persona-and-expertise"


def test_a_skill_id_resolves(tmp_path):
    root = _corpus(tmp_path, "weekly-review#steps")
    assert _promotion_warnings(root) == []


def test_an_agents_section_resolves_and_a_missing_one_does_not(tmp_path):
    root = _corpus(tmp_path, "[AGENTS.md#workspace-rules, weekly-review]")
    assert _promotion_warnings(root) == []
    root2 = _corpus(tmp_path / "b", "AGENTS.md#role-skills")
    warns = _promotion_warnings(root2)
    assert len(warns) == 1 and "AGENTS.md#role-skills" in warns[0]


def test_a_dissolved_target_warns(tmp_path):
    root = _corpus(tmp_path, "workspace-workflow-skill#failure-modes")
    warns = _promotion_warnings(root)
    assert len(warns) == 1 and "workspace-workflow-skill#failure-modes" in warns[0]


def test_promoted_with_no_target_warns(tmp_path):
    root = _corpus(tmp_path, None)
    warns = _promotion_warnings(root)
    assert len(warns) == 1 and "no `promoted_to`" in warns[0]


def test_an_active_insight_is_not_checked(tmp_path):
    root = _corpus(tmp_path, "nowhere-yet", status="active")
    assert _promotion_warnings(root) == []


def test_unresolved_targets_without_an_entry_file():
    def none(_):
        return None
    assert unresolved_targets("AGENTS.md#workspace-rules", set(), none) == [
        "AGENTS.md#workspace-rules"]
    assert unresolved_targets("x#y", {"x"}, none) == []


def test_a_template_path_resolves_when_the_file_is_there(tmp_path):
    root = _corpus(tmp_path, "templates/prompts/loop.md")
    assert len(_promotion_warnings(root)) == 1
    write(root, "templates/prompts/loop.md", "# Loop\n")
    assert _promotion_warnings(root) == []
