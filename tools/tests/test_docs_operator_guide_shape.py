"""D5 of public-docs-face-build — the operator guide to its shape.

The operator guide had grown to 59 KB, the largest page on the site; the
plan recorded 25 KB as the largest page in `docs/` when it was written
(review-docs-scoping-2026-12-03-claude, Part 2 and Phase 5). Three things
made it so, and each was a copy of something with an owner elsewhere:

- the generated toolbox and its 45 when-lines — the tool's reference, not
  the operator's walkthrough — sat in the middle of it, with the commit
  legs and the adapter registry beside them;
- its prose restated plan statuses by hand ("Explorer is **parked**",
  "planned and **paused**"), and one had drifted: the plan it cited is
  `blocked`;
- its when-lines restated argparse defaults (an hour, a day, 120 turns, ten
  decisions a day, at most four) and its first scenario restated the hook
  channel's cap — correct today, and exactly the copies that drift.

It also dated itself: "Working In A Domain Since v3", covering "what changed
between v2.9 and v3.4", at framework 3.51.

What these tests hold:

- the toolbox, its when-lines, what runs at every commit and the harness
  adapters move to their own page, `docs/toolbox.md`, a guide thing on the
  map and in the catalog; every link to them follows;
- the guide carries a generated `plan-status` block: every plan or decision
  the guide names in backticks, with its status read from frontmatter, and
  the prose stops saying paused, parked or frozen;
- restated defaults are gone, and each fact is still reachable where it is
  owned (`--help`, the spec, the plan);
- the guide is under 25 KB and no longer dated to v3.4.

Each test failed at `2a2409c` (the commit D5 started from).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from markdownllm import coherence  # noqa: E402
from markdownllm import docs_blocks as db  # noqa: E402
from markdownllm.cli import build_cli  # noqa: E402
from markdownllm.model import SEV_ERROR, parse_frontmatter  # noqa: E402

# Written before the build: every test below fails at 2a2409c. Strict, so a
# test that passes before the build is itself a failure. The build commit
# removes this mark and nothing else in the assertions.
pytestmark = pytest.mark.xfail(
    strict=True, reason="D5 not built yet: the check precedes the build")

FW_ROOT = Path(__file__).resolve().parents[2]
ROWS = db.rows_from_parser(build_cli())
GUIDE = "docs/operator-guide.md"
TOOLBOX = "docs/toolbox.md"
GEN = re.compile(r"<!-- generated:([\w-]+) -->.*?<!-- /generated:\1 -->", re.DOTALL)


def _read(rel: str) -> str:
    return (FW_ROOT / rel).read_text(encoding="utf-8").replace("\r\n", "\n")


def _prose(rel: str) -> str:
    """The page outside its frontmatter and its generated blocks."""
    _, body, _ = parse_frontmatter(_read(rel))
    return GEN.sub("", body)


def _errors(findings) -> list[str]:
    return [f.message for f in findings if f.severity == SEV_ERROR]


def _status_of(thing_id: str) -> str:
    for p in (FW_ROOT / "things").glob(f"*/{thing_id}.md"):
        meta, _, _ = parse_frontmatter(p.read_text(encoding="utf-8"))
        return str(meta["status"])
    raise AssertionError(thing_id)


# --------------------------------------------------------------- the size


def test_the_operator_guide_is_under_25_kb():
    size = len((FW_ROOT / GUIDE).read_bytes())
    assert size < 25_000, size


def test_the_guide_is_no_longer_dated_to_v3_4():
    text = _read(GUIDE)
    assert "Since v3" not in text.split("\n# ", 1)[1].splitlines()[0]
    assert "between v2.9 and v3.4" not in text


# --------------------------------------------------------------- the toolbox page


def test_the_reference_blocks_live_on_the_toolbox_page():
    assert db.TOOLBOX == TOOLBOX
    assert set(db.DOCS_BLOCKS[db.TOOLBOX]) == {"toolbox", "commit-legs", "adapters"}
    assert db.DOCS_BLOCKS[db.OPERATOR_GUIDE] == ("plan-status",)
    guide = _read(GUIDE)
    assert db.WHEN_HEADING not in guide
    for name in ("toolbox", "commit-legs", "adapters"):
        assert f"<!-- generated:{name} -->" not in guide
        assert f"<!-- generated:{name} -->" in _read(TOOLBOX)
    assert db.WHEN_HEADING in _read(TOOLBOX)


def test_the_toolbox_page_is_a_guide_on_the_map_and_in_the_catalog():
    meta, _, err = parse_frontmatter(_read(TOOLBOX))
    assert err is None and meta["type"] == "guide" and meta["id"] == "toolbox"
    assert TOOLBOX in {s.rel for s in db.spec_set(FW_ROOT)}
    assert f"**{TOOLBOX}**" in _read("AGENTS.md")
    assert _errors(coherence._catalog_completeness_findings(
        FW_ROOT, _read("AGENTS.md"), None)) == []
    # And every block, on its new page, is in sync with a fresh build.
    assert _errors(db.docs_block_findings(FW_ROOT, None, ROWS)) == []


def test_the_when_lines_are_alphabetical_and_requirements_stand_alone():
    text = _read(TOOLBOX)
    section = text[text.find(db.WHEN_HEADING):]
    section = section[:re.search(r"\n#{1,3} ", section[1:]).start() + 1]
    names = re.findall(r"^- \*\*`([a-z0-9-]+)`\*\*", section, re.MULTILINE)
    assert names == sorted(names)
    assert "\n\nRequires Python 3.10+" in text


def test_every_link_to_what_runs_at_every_commit_reaches_the_toolbox():
    for rel in ("README.md", "docs/glossary.md", "docs/limitations.md",
                "docs/first-hour.md", "docs/estate-mechanics.md"):
        assert "operator-guide.md#what-runs-at-every-commit" not in _read(rel), rel
    index = _read("docs/index.html")
    assert "'/toolbox.html' | relative_url }}#what-runs-at-every-commit" in index


# --------------------------------------------------------------- plan statuses, generated


def test_the_plan_status_block_reads_status_from_frontmatter():
    body = db._db_plan_status(FW_ROOT, None, None)
    for plan in ("explorer-publication-readiness",
                 "operator-seat-and-harness-native-onramp",
                 "harness-native-onramp-supersedes-desktop"):
        row = next(line for line in body.splitlines() if f"`{plan}`" in line)
        assert f"`{_status_of(plan)}`" in row, row
    # The scoping's example: the guide said "parked"; the plan says blocked.
    assert "`explorer-publication-readiness`" in body
    # An insight the guide names is not a plan or a decision.
    assert "divergence-is-an-unrouted-decision" not in body


def test_the_plan_status_block_moves_with_the_records(tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / GUIDE).write_text(
        "---\nid: operator-guide\ntype: guide\nstatus: draft\n---\n\n"
        "# G\n\nSee `plan-a`, `dec-b` and `ins-c`.\n\n"
        "<!-- generated:plan-status -->\n\n`plan-z`\n\n<!-- /generated:plan-status -->\n",
        encoding="utf-8")
    for sub, tid, typ, status in (("plans", "plan-a", "plan", "in-progress"),
                                  ("decisions", "dec-b", "decision", "made"),
                                  ("insights", "ins-c", "insight", "active"),
                                  ("plans", "plan-z", "plan", "paused")):
        d = tmp_path / "things" / sub
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{tid}.md").write_text(
            f"---\nid: {tid}\ntype: {typ}\nstatus: {status}\n---\n\n# x\n",
            encoding="utf-8")
    body = db._db_plan_status(tmp_path, None, None)
    assert "`plan-a`" in body and "`in-progress`" in body
    assert "`dec-b`" in body and "`made`" in body
    assert "ins-c" not in body
    assert "plan-z" not in body          # named only inside the block itself
    (tmp_path / "things" / "plans" / "plan-a.md").write_text(
        "---\nid: plan-a\ntype: plan\nstatus: completed\n---\n\n# x\n",
        encoding="utf-8")
    assert "`completed`" in db._db_plan_status(tmp_path, None, None)


def test_the_guide_prose_names_no_plan_status_by_hand():
    prose = _prose(GUIDE)
    for word in ("parked", "paused", "frozen"):
        assert not re.search(rf"\b{word}\b", prose, re.IGNORECASE), word


# --------------------------------------------------------------- restated defaults


def test_restated_defaults_are_gone_and_each_fact_is_still_owned():
    toolbox = _prose(TOOLBOX)
    guide = _prose(GUIDE)
    for copy in ("(120 by default)", "an hour unless the clone declares",
                 "an hour by default", "(120 turns,", "ten decisions a day",
                 "at most four", "(a day)", "a day); past the ceiling"):
        assert copy not in toolbox, copy
    assert "10,000 characters" not in guide
    # The facts are still where they are owned.
    seat_help = db._subparsers(build_cli())["seat"].format_help()
    assert "else 1)" in seat_help and "else 24)" in seat_help and "else 120)" in seat_help
    reckon_help = db._subparsers(build_cli())["reckon"].format_help()
    assert "ten decisions a day" in " ".join(reckon_help.split())
    assert "at most four" in _read("session-memory.md")
    assert "10,000 characters" in _read("orchestration.md")
