"""D2 of public-docs-face-build — the map and the adapters.

The framework map and the operator guide restated three tool-owned facts by
hand, and each copy had drifted (review-docs-scoping-2026-12-03-claude,
items 2, 3 and 7):

- the adapter registry holds five adapters; View 4 of the map and the
  operator guide's "Harness adapters" named three;
- View 2 drew every member of the extension band with `extends → thing.md`,
  and three of them declare no such edge (universal-workflow,
  operating-model, reasoning-lenses);
- View 3's accessible description, the text a screen reader speaks in place
  of the drawing, left out subcommands the drawing itself carries.

Folded in from `mechanical-coherence-checks-backlog`: the map's stated
counts. The spec-thing count in View 1 drifted by hand twice; the coherence
check that replaced it read only the first "N mechanical subcommands" on the
page, so every later copy of the number was unchecked.

What these tests hold:

- the operator guide's adapter list is a generated block, built from the
  registry (name, aliases, lifecycle moments, and the binding shape read
  from whether the adapter renders a project artifact);
- View 4 names every registered adapter, inside the band for its shape, and
  its accessible description names each one too;
- every View 2 edge whose label is a declared relation exists in the
  frontmatter, for each member when it is drawn from a band;
- View 3's accessible description names every subcommand;
- every count the map states matches its source.

Each test failed at `2eb3847` (the commit D2 started from).
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from markdownllm import adapters as registry  # noqa: E402
from markdownllm import docs_blocks as db  # noqa: E402
from markdownllm.cli import build_cli  # noqa: E402
from markdownllm.harness_ports import AdapterCapabilities  # noqa: E402
from markdownllm.model import (Finding, SEV_ERROR, SEV_WARNING,  # noqa: E402
                               load_schema)

# The check, committed before the build: every test here fails at 2eb3847
# (recorded in the commit that adds this file). Strict, so a test that passes
# before the build is itself a failure. The build commit removes this mark
# and nothing else in the assertions.
pytestmark = pytest.mark.xfail(
    strict=True, reason="D2 not built yet: the check precedes the build")

FW_ROOT = Path(__file__).resolve().parents[2]
ROWS = db.rows_from_parser(build_cli())
NAMES = db.subcommand_names(ROWS)
BLOCK = "adapters"


def _read(rel: str) -> str:
    return (FW_ROOT / rel).read_text(encoding="utf-8").replace("\r\n", "\n")


def _messages(findings) -> str:
    return "\n".join(f.message for f in findings)


@dataclass
class _FakeAdapter:
    """Port-only adapter: a name, its capabilities, and a render that either
    owns a project artifact or owns none."""
    name: str
    artifact: str | None

    def capabilities(self) -> AdapterCapabilities:
        return AdapterCapabilities(harness=self.name,
                                   lifecycle_moments=("session-start",))

    def render(self, context) -> dict[str, bytes]:
        return {self.artifact: b"{}"} if self.artifact else {}


@pytest.fixture
def two_fakes():
    fakes = (_FakeAdapter("zz-project-fake", ".zz/hooks.json"),
             _FakeAdapter("zz-runtime-fake", None))
    for fake in fakes:
        registry.register(fake)
    try:
        yield fakes
    finally:
        for fake in fakes:
            registry.unregister(fake.name)


# --------------------------------------------------------------- the registry, read


def test_adapter_rows_are_read_from_the_registry():
    rows = db.adapter_rows()
    assert [r.name for r in rows] == list(registry.names())
    for row in rows:
        adapter = registry.get(row.name)
        assert row.moments == adapter.capabilities().lifecycle_moments
        assert row.aliases == tuple(sorted(
            alias for alias, target in registry.ALIASES.items()
            if target == row.name))
        assert row.shape in (db.SHAPE_PROJECT, db.SHAPE_RUNTIME)
    # The five registered on 2026-12-03, two binding shapes between them.
    assert len(rows) >= 5
    assert {r.shape for r in rows} == {db.SHAPE_PROJECT, db.SHAPE_RUNTIME}


def test_the_binding_shape_is_whether_the_adapter_renders_a_project_artifact(
        two_fakes):
    by = {r.name: r for r in db.adapter_rows()}
    project, runtime = two_fakes
    assert by[project.name].shape == db.SHAPE_PROJECT
    assert by[project.name].artifacts == (".zz/hooks.json",)
    assert by[runtime.name].shape == db.SHAPE_RUNTIME
    assert by[runtime.name].artifacts == ()


# --------------------------------------------------------------- the operator guide's list


def test_the_adapters_block_names_every_adapter_and_moves_with_the_registry(
        two_fakes):
    body = db._db_adapters(FW_ROOT, None, None)
    for row in db.adapter_rows():
        assert f"`{row.name}`" in body, row.name
        assert row.shape in body
        for alias in row.aliases:
            assert f"`{alias}`" in body
        for moment in row.moments:
            assert f"`{moment}`" in body
    assert "`zz-project-fake`" in body and "`.zz/hooks.json`" in body
    assert "`zz-runtime-fake`" in body
    for line in body.splitlines():
        if line.startswith("| `"):
            assert line.count("|") - line.count("\\|") == 5, line


def test_operator_guide_carries_the_adapters_block_in_sync():
    assert BLOCK in db.DOCS_BLOCKS[db.OPERATOR_GUIDE]
    text = _read(db.OPERATOR_GUIDE)
    head = text.find("\n### Harness adapters\n")
    start = text.find(f"<!-- generated:{BLOCK} -->")
    nxt = text.find("\n## ", head + 1)
    assert 0 <= head < start < nxt, "the block sits under ### Harness adapters"
    stale = [f for f in db.docs_block_findings(FW_ROOT, None, ROWS)
             if f.severity == SEV_ERROR and f"`{BLOCK}`" in f.message]
    assert stale == [], _messages(stale)


def test_the_hand_list_of_adapters_by_shape_is_gone():
    text = _read(db.OPERATOR_GUIDE)
    section = text[text.find("\n### Harness adapters\n"):]
    section = section[:section.find("\n## ")]
    # The two bullets that named three of five adapters by shape.
    assert "**Project-bound:** Claude Code and Codex render" not in section
    assert "**Run-time bound:** Cowork renders no project artifact" not in section
    assert "registry now contains two binding shapes" not in section


# --------------------------------------------------------------- View 4


# View 4 of docs/framework-map.md as it stood at 2eb3847, trimmed to what the
# check reads: three adapters drawn, one run-time-bound band, the accessible
# description naming the same three.
OLD_VIEW4 = '''\
## View 4 — Optional harness adapters around the portable core

```mermaid
flowchart TB
    accTitle: View 4 - optional harness adapters
    accDescr {
        Project-bound Claude Code and Codex adapters render owned project
        artifacts. The run-time-bound Cowork adapter renders no project
        artifact.
    }
    REG["adapter registry + declared ports"]
    subgraph PROJECT["project-bound adapters"]
        PC["Claude Code / Codex"]
        RENDER["render + inspect<br/>definition hash"]
    end
    subgraph RUNTIME["run-time-bound adapter"]
        CW["Cowork<br/>(registered; live gate open)"]
        BUNDLE["account bundle<br/>mechanism hash"]
    end
    REG --> PC
    REG --> CW
```
'''


def _row(name, shape, aliases=()):
    return db.AdapterRow(name=name, aliases=aliases, moments=("session-start",),
                         shape=shape, artifacts=())


def _five():
    """The registry as it stood on 2026-12-03, as rows (built lazily: the
    row type is part of what D2 builds)."""
    return (_row("claude-code", db.SHAPE_PROJECT, ("claude",)),
            _row("codex", db.SHAPE_PROJECT),
            _row("cowork", db.SHAPE_RUNTIME),
            _row("openclaw", db.SHAPE_RUNTIME),
            _row("perplexity", db.SHAPE_RUNTIME))


def test_view4_check_finds_the_two_adapters_the_old_drawing_missed():
    findings = db._view4_findings(OLD_VIEW4, _five())
    assert all(f.severity == SEV_ERROR for f in findings), findings
    assert all(f.thing == db.FRAMEWORK_MAP for f in findings)
    text = _messages(findings)
    for name in ("openclaw", "perplexity"):
        assert f"no node for adapter `{name}`" in text, text
        assert f"accessible description does not name adapter `{name}`" in text, text
    for name in ("claude-code", "codex", "cowork"):
        assert f"`{name}`" not in text, text
    assert len(findings) == 4, text


def test_view4_check_names_an_adapter_drawn_in_the_wrong_band():
    swapped = OLD_VIEW4.replace('PC["Claude Code / Codex"]', 'PC["Claude Code"]') \
        .replace('CW["Cowork', 'CX["Codex"]\n        CW["Cowork')
    rows = _five()[:3]
    text = _messages(db._view4_findings(swapped, rows))
    assert "`codex`" in text and db.SHAPE_PROJECT in text, text
    assert "`claude-code`" not in text and "`cowork`" not in text, text


def test_view4_check_passes_a_complete_drawing_and_could_not_look_without_one():
    complete = OLD_VIEW4.replace(
        'CW["Cowork<br/>(registered; live gate open)"]',
        'CW["Cowork"]\n        OC["OpenClaw"]\n        PX["Perplexity"]').replace(
        "The run-time-bound Cowork adapter",
        "The run-time-bound Cowork, OpenClaw and Perplexity adapters")
    assert db._view4_findings(complete, _five()) == []
    missing = db._view4_findings("# no view 4\n", _five())
    assert [f.severity for f in missing] == [SEV_WARNING]
    assert "could not run" in missing[0].message


def test_this_maps_view4_names_every_registered_adapter():
    findings = db._view4_findings(_read(db.FRAMEWORK_MAP), db.adapter_rows())
    assert findings == [], _messages(findings)


# --------------------------------------------------------------- View 2's drawn edges


RELATIONS = ["informs", "implements", "extends", "references", "complements",
             "documents", "validates"]

# The 2eb3847 View 2 shape, trimmed: a band drawn as `extends → thing.md`
# whose members include three that declare no such edge.
OLD_VIEW2 = '''\
## View 2 — The spec layer: what defines what

```mermaid
flowchart TD
    MAN["the manifesto<br/>the why"]
    subgraph core ["operative core"]
        GITW["git-workflow.md<br/>state machine"]
        THING["thing.md<br/>the atomic unit"]
        READ["read.thing.md<br/>analyse"]
    end
    subgraph ext ["extension specs — each extends thing.md"]
        TRIG["trigger-specification"]
        UWORK["universal-workflow (draft)"]
        OPMODEL["operating-model (draft)"]
        LENS["reasoning-lenses"]
    end
    MAN -->|defines| THING
    READ -->|operates on| THING
    GITW ---|complements| THING
    ext -->|extends| THING
```
'''


def _spec(stem, edges=(), typ="specification"):
    return db.SpecRef(rel=f"{stem}.md", basename=f"{stem}.md", stem=stem,
                      id=f"{stem}-id", type=typ, status="stable",
                      edges=tuple((rel, f"{t}-id") for rel, t in edges))


SPECS = (
    _spec("llm-driven-systems.manifesto", typ="manifesto"),
    _spec("thing", [("complements", "git-workflow")]),
    _spec("git-workflow"),
    _spec("read.thing", [("extends", "thing")]),
    _spec("trigger-specification", [("extends", "thing")]),
    _spec("universal-workflow", [("implements", "workflow-state")]),
    _spec("operating-model", [("extends", "universal-workflow")]),
    _spec("reasoning-lenses"),
)


def test_view2_edge_check_finds_the_three_members_that_do_not_extend_thing():
    findings = db._view2_edge_findings(OLD_VIEW2, SPECS, RELATIONS)
    assert all(f.severity == SEV_ERROR for f in findings), findings
    text = _messages(findings)
    for stem in ("universal-workflow", "operating-model", "reasoning-lenses"):
        assert f"`{stem}.md`" in text and "`extends`" in text, text
    # A declared member is fine; a label that is not a relation is not
    # checked; `---` is symmetric, so the edge may sit on either side.
    assert "trigger-specification" not in text, text
    assert "operates on" not in text and "defines" not in text, text
    assert "git-workflow" not in text, text
    assert len(findings) == 3, text


def test_view2_edge_check_names_a_missing_node_to_node_relation():
    drawn = OLD_VIEW2.replace("    MAN -->|defines| THING\n",
                              "    READ -->|validates| THING\n")
    text = _messages(db._view2_edge_findings(drawn, SPECS, RELATIONS))
    assert "`read.thing.md`" in text and "`validates`" in text, text


def test_this_maps_view2_edges_exist_in_frontmatter():
    schema = load_schema(FW_ROOT) or {}
    findings = db._view2_edge_findings(_read(db.FRAMEWORK_MAP),
                                       db.spec_set(FW_ROOT),
                                       schema.get("relations") or [])
    assert findings == [], _messages(findings)
    # The band label is true of every member, by the check above; the three
    # that declare no `extends → thing.md` are drawn elsewhere.
    section = db._mermaid_section(_read(db.FRAMEWORK_MAP), "View 2")
    ext = next(labels for title, labels in db._subgraphs(section)
               if "extends thing.md" in title)
    for stem in ("universal-workflow", "operating-model", "reasoning-lenses"):
        assert not any(label.startswith(stem) for label in ext), stem


# --------------------------------------------------------------- View 3's accessible description


OLD_VIEW3_ACC = '''\
## View 3 — The deterministic floor: subcommand → spec

```mermaid
flowchart LR
    accDescr {
        Enforcing: validate, triggers, the standing-watch doorbell.
        Generating: kernel and docs.
    }
    subgraph cli ["mdllm subcommand"]
        C1["validate"]
    end
```
'''


def test_view3_accdescr_check_names_every_subcommand_it_leaves_out():
    names = {"validate", "triggers", "kernel", "docs", "watch", "seat"}
    findings = db._view3_accdescr_findings(OLD_VIEW3_ACC, names)
    assert all(f.severity == SEV_ERROR for f in findings), findings
    text = _messages(findings)
    # `standing-watch` does not name the `watch` subcommand.
    assert "`watch`" in text and "`seat`" in text, text
    assert len(findings) == 2, text


def test_this_maps_view3_accdescr_names_every_subcommand():
    findings = db._view3_accdescr_findings(_read(db.FRAMEWORK_MAP), NAMES)
    assert findings == [], _messages(findings)


# --------------------------------------------------------------- the counts the map states


def test_every_stated_count_is_checked_not_only_the_first():
    text = ("View 1 shows 44 mechanical subcommands.\n"
            "View 3: a left column of 43 mdllm\nsubcommands.\n"
            "The layer holds 30 spec things.\n")
    findings = db._map_count_findings(text, 44, 32)
    assert all(f.severity == SEV_ERROR for f in findings), findings
    msgs = _messages(findings)
    assert "43" in msgs and "44" in msgs, msgs
    assert "30" in msgs and "32" in msgs, msgs
    assert len(findings) == 2, msgs
    assert db._map_count_findings("no numbers here", 44, 32) == []


def test_this_maps_counts_match_their_sources():
    findings = db._map_count_findings(_read(db.FRAMEWORK_MAP), len(NAMES),
                                      len(db.spec_set(FW_ROOT)))
    assert findings == [], _messages(findings)


# --------------------------------------------------------------- wired into the floor


def test_the_new_checks_run_in_the_coherence_leg(monkeypatch):
    marks = {}
    for fn in ("_view4_findings", "_view2_edge_findings",
               "_view3_accdescr_findings", "_map_count_findings"):
        mark = Finding(SEV_ERROR, db.FRAMEWORK_MAP, f"sentinel {fn}")
        marks[fn] = mark
        monkeypatch.setattr(db, fn, lambda *a, _m=mark, **k: [_m])
    findings = db.docs_block_findings(FW_ROOT, None, ROWS)
    for fn, mark in marks.items():
        assert mark in findings, fn
