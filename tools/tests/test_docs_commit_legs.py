"""D1 of public-docs-face-build — the gate, told once.

The fact of what runs at every commit lived as hand copies: the operator
guide's `install-hook` line, the estate-mechanics commit diagram, the
glossary's walk-gate row, the limitations page, the first hour, the README
and the site's front door. When `4d8da05` made the cue leg and the
session-end close *report* in workspaces and *block* only at the framework
root, the copies the change's walk could reach were revised; the rest kept
saying a commit is refused everywhere. Two had no edge to the spec that
changed (glossary, limitations); two sit outside the floor (README,
`docs/index.html`).

What these tests hold:

- the hook legs are read from the code (`precommit._LEGS`, the installed
  hook bodies, the repository's git gate), never restated;
- one generated block says what runs at every commit, and the drift gate
  refuses it missing or stale;
- the estate-mechanics commit diagram is checked against the same legs;
- the glossary and limitations declare the edges that let the next gate
  change's walk reach them;
- each hand copy points to the block and no longer says a commit is refused
  everywhere.

Each test failed at `7c65e7d` (the commit D1 started from).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from corpus_harness import _ns  # noqa: E402
from markdownllm import docs_blocks as db  # noqa: E402
from markdownllm import precommit  # noqa: E402
from markdownllm import touchpoints  # noqa: E402
from markdownllm.cli import build_cli  # noqa: E402
from markdownllm.model import SEV_ERROR, SEV_WARNING, parse_frontmatter  # noqa: E402
from markdownllm.touchpoints import _dependants  # noqa: E402
from markdownllm.yaml_loader import load_yaml  # noqa: E402

FW_ROOT = Path(__file__).resolve().parents[2]
ROWS = db.rows_from_parser(build_cli())
BLOCK = "commit-legs"
ANCHOR = "what-runs-at-every-commit"
GATE_SPECS = ("change-reconciliation-specification", "orchestration-specification")


def _read(rel: str) -> str:
    return (FW_ROOT / rel).read_text(encoding="utf-8").replace("\r\n", "\n")


# --------------------------------------------------------------- the legs, from the code


def test_git_hooks_are_read_from_the_code_not_restated():
    hooks = precommit.git_hooks()
    assert [h.name for h in hooks] == ["pre-commit", "commit-msg", "post-commit"]
    pre, msg, post = hooks

    # pre-commit first runs the merge leg (only while MERGE_HEAD exists: the
    # derived indexes regenerated and staged before the freeze), then the
    # coordinator's legs, in its own order and with its own blocking flags;
    # the git gate governs exactly the legs it says.
    merge, *coordinated = pre.legs
    assert (merge.command, merge.args, merge.refuses) == (
        "index", "rebuild --staged", "always")
    assert merge.when == "could not regenerate the derived indexes for this merge"
    assert [leg.command for leg in coordinated] == [n for n, *_ in precommit._LEGS]
    for leg, (name, suffix, blocking, _message) in zip(coordinated, precommit._LEGS):
        assert leg.args == " ".join(suffix)
        expected = ("never" if not blocking else
                    "gate" if name in precommit._GATE_GOVERNED else "always")
        assert leg.refuses == expected, leg

    # commit-msg and post-commit are read from the installed hook bodies.
    assert [(leg.command, leg.args, leg.refuses) for leg in msg.legs] == [
        ("boundary", "--message FILE --quiet", "always"),
        ("checks", "--message FILE", "always"),   # carried by the leg above
        ("cues", "--message FILE", "gate"),
    ]
    assert [(leg.command, leg.refuses) for leg in post.legs] == [("autopush", "never")]

    # What a blocked author reads is what the table says it refuses on.
    by = {(leg.hook, leg.command): leg for h in hooks for leg in h.legs}
    assert by[("pre-commit", "cues")].when == (
        "a claim moved or a thing closed with no cue on record")
    assert by[("commit-msg", "cues")].when == (
        "a session-end: commit with the reckoning's close unmet")
    assert by[("pre-commit", "candidates")].when == ""

    # A hook that cannot find its interpreter or the tool: the two that
    # guard the commit refuse it; post-commit, after the fact, does nothing.
    assert pre.refuses_without_floor and msg.refuses_without_floor
    assert not post.refuses_without_floor


def test_commit_legs_block_names_every_leg_and_where_it_refuses():
    body = db._db_commit_legs(FW_ROOT, None, None)
    for name, suffix, _blocking, _message in precommit._LEGS:
        assert f"`mdllm {' '.join((name, *suffix))}`" in body, name
    for hook in ("pre-commit", "commit-msg", "post-commit"):
        assert f"`{hook}`" in body
    assert "`mdllm boundary --message FILE --quiet`" in body
    assert "`mdllm cues --message FILE`" in body
    assert "`mdllm autopush`" in body
    # The git gate, from git_gate_mode's own module.
    assert f"options: {{{touchpoints.GIT_GATE_OPTION}: report|block}}" in body
    assert touchpoints.REPORT_ONLY_PREFIX in body
    # One default everywhere renders as one sentence, not two equal halves.
    assert (f"Undeclared, every repository uses "
            f"`{touchpoints.GIT_GATE_DEFAULT_ELSEWHERE}`" in body)
    assert "every other repository" not in body
    # Ruled 2026-12-13 (cue-at-creation-2026-12-12): blocking everywhere.
    assert touchpoints.GIT_GATE_DEFAULT_ELSEWHERE == "block"
    # Table-safe: a raw pipe inside a cell would split the row.
    for line in body.splitlines():
        if line.startswith("| `"):
            assert line.count("|") - line.count("\\|") == 5, line


def test_commit_legs_block_moves_with_the_legs(monkeypatch):
    before = db._db_commit_legs(FW_ROOT, None, None)
    monkeypatch.setattr(precommit, "_LEGS", precommit._LEGS + (
        ("tripwire", ("--view", "index"), True,
         "mdllm: a tripwire was crossed — commit blocked. Fix it."),))
    after = db._db_commit_legs(FW_ROOT, None, None)
    assert after != before
    assert "`mdllm tripwire --view index`" in after
    assert "a tripwire was crossed" in after


def test_the_gate_defaults_are_one_source_for_the_mode_and_the_block(
        monkeypatch, tmp_path):
    # Not a repository: git_gate_mode falls back to its default. Flip the
    # default and both the gate and the block follow; nothing else to edit.
    bare = tmp_path / "workspace"
    bare.mkdir()
    assert touchpoints.git_gate_mode(bare)[0] == touchpoints.GIT_GATE_DEFAULT_ELSEWHERE
    monkeypatch.setattr(touchpoints, "GIT_GATE_DEFAULT_ELSEWHERE", "report")
    assert touchpoints.git_gate_mode(bare)[0] == "report"
    assert "every other repository uses `report`" in db._db_commit_legs(
        FW_ROOT, None, None)


# --------------------------------------------------------------- the block, gated


def test_operator_guide_carries_the_commit_legs_block_in_sync():
    # D5 moved the block, with the toolbox, to its own page.
    text = _read(db.TOOLBOX)
    assert f"<!-- generated:{BLOCK} -->" in text
    assert f"<!-- /generated:{BLOCK} -->" in text
    assert "\n## What runs at every commit\n" in text, (
        f"the block's heading is the anchor `#{ANCHOR}` every copy links to")
    assert BLOCK in db.DOCS_BLOCKS[db.TOOLBOX]
    stale = [f for f in db.docs_block_findings(FW_ROOT, None, ROWS)
             if f.severity == SEV_ERROR and f"`{BLOCK}`" in f.message]
    assert stale == [], "\n".join(f.message for f in stale)


def _guide_root(tmp_path: Path, *, marker: bool) -> Path:
    root = tmp_path / "fw"
    (root / "docs").mkdir(parents=True)
    (root / ".markdownllm").write_text(
        "framework: T\nversion: 0.0.1\nrole: canonical-version-sentinel\n",
        encoding="utf-8")
    block = (f"<!-- generated:{BLOCK} -->\n\n<!-- /generated:{BLOCK} -->\n"
             if marker else "")
    (root / db.TOOLBOX).write_text(
        "---\nid: toolbox\ntype: guide\nstatus: draft\ncreated: 2026-12-05\n---\n\n"
        "# Toolbox\n\n<!-- generated:toolbox -->\n\n<!-- /generated:toolbox -->\n\n"
        f"## What runs at every commit\n\n{block}", encoding="utf-8")
    return root


def test_a_missing_or_hand_edited_commit_legs_block_is_an_error(tmp_path, capsys):
    root = _guide_root(tmp_path, marker=False)
    missing = [f for f in db.docs_block_findings(root, None, ROWS)
               if f.severity == SEV_ERROR and f"`{BLOCK}`" in f.message]
    assert len(missing) == 1 and "is missing" in missing[0].message

    root = _guide_root(tmp_path / "second", marker=True)
    assert db.cmd_docs(_ns(path=str(root), check=False), rows=ROWS) == 0
    capsys.readouterr()
    assert not [f for f in db.docs_block_findings(root, None, ROWS)
                if f"`{BLOCK}`" in f.message]

    # Someone "corrects" the gate by hand inside the block.
    guide = root / db.TOOLBOX
    text = guide.read_text(encoding="utf-8")
    assert "every repository uses `block`" in text
    guide.write_text(text.replace("every repository uses `block`",
                                  "every repository uses `report`"),
                     encoding="utf-8")
    drift = [f for f in db.docs_block_findings(root, None, ROWS)
             if f.severity == SEV_ERROR and f"`{BLOCK}`" in f.message]
    assert len(drift) == 1 and "drifted" in drift[0].message
    assert db.cmd_docs(_ns(path=str(root), check=True), rows=ROWS) == 1
    capsys.readouterr()


# --------------------------------------------------------------- the commit diagram


# Diagram 1 of docs/estate-mechanics.md as it stood at 7c65e7d: the floor drawn
# as validate then coherence, the cue among the advisories that never block,
# commit-msg as the disclosure boundary alone.
OLD_DIAGRAM = '''\
## 1 · Inside a single workspace — the life of one commit

```mermaid
flowchart TD
    W["Add · modify · delete · rename"]
    subgraph FLOOR["Pre-commit — the floor (blocks)"]
        V["validate --view index<br/>structure · schema · refs"] --> C["coherence --view index<br/>generated artifacts fresh"]
    end
    subgraph ADV["Advisories — never blocking"]
        Q["cue: A / M / D / R question"]
        P["porch: exposure publication notice"]
    end
    B["commit-msg — disclosure boundary (blocks)"]
    K["Commit — real on this machine"]
    subgraph AP["Post-commit — fail-closed autopush"]
        O["published · disabled · debt · REJECTED"]
    end
    W --> FLOOR --> ADV --> B --> K --> AP
```
'''


def _messages(findings) -> list[str]:
    return [f.message for f in findings]


def test_the_diagram_check_finds_what_the_old_drawing_missed():
    findings = db._commit_diagram_findings(OLD_DIAGRAM, precommit.git_hooks())
    assert all(f.severity == SEV_ERROR for f in findings), findings
    assert all(f.thing == db.ESTATE_MECHANICS for f in findings)
    text = "\n".join(_messages(findings))
    missing = sorted(leg for leg in ("boundary", "validate", "coherence", "cues",
                                     "index", "checks")
                     if f"no node for the `{leg}` leg" in text)
    assert missing == ["boundary", "checks", "cues", "index"], text
    assert "draws no `commit-msg` subgraph" in text, text
    assert len(findings) == 5, text


_GOOD_DIAGRAM = '''\
## 1 · Inside a single workspace — the life of one commit

```mermaid
flowchart TD
    subgraph FLOOR["Pre-commit — the floor"]
        IX["index rebuild --staged<br/>merge only (blocks if it cannot)"]
        BD["boundary --quiet<br/>disclosure (blocks)"]
        V["validate --view index<br/>(blocks)"] --> C["coherence --view index<br/>(blocks)"]
        CG["cues --staged --view index<br/>blocks or reports: the git gate"]
        WC["checks --staged<br/>(blocks)"]
    end
    subgraph ADV["Advisory — never refuses"]
        CA["candidates --view index<br/>the cue question"]
    end
    subgraph MSG["commit-msg — the message"]
        MB["boundary --message<br/>(blocks)"]
        MW["checks --message<br/>(blocks)"]
        MC["cues --message<br/>the close · git gate"]
    end
```
'''


def test_the_diagram_check_passes_a_drawing_that_matches_the_legs():
    assert db._commit_diagram_findings(_GOOD_DIAGRAM, precommit.git_hooks()) == []


def test_the_diagram_check_names_an_ungated_gate_leg_and_a_never_leg_drawn_refusing():
    drawn = (_GOOD_DIAGRAM
             .replace("blocks or reports: the git gate", "(blocks)")
             .replace('        CA["candidates --view index<br/>the cue question"]\n', "")
             .replace('        CG["cues', '        CA["candidates --view index"]\n        CG["cues'))
    text = "\n".join(_messages(
        db._commit_diagram_findings(drawn, precommit.git_hooks())))
    assert "`cues` leg" in text and "git gate" in text, text
    assert "`candidates`" in text and "never refuses" in text, text


def test_a_missing_diagram_is_could_not_look_not_all_clear():
    findings = db._commit_diagram_findings("# no diagram here\n", precommit.git_hooks())
    assert [f.severity for f in findings] == [SEV_WARNING]
    assert "could not run" in findings[0].message


def test_this_repositorys_commit_diagram_matches_the_legs():
    findings = db._commit_diagram_findings(_read(db.ESTATE_MECHANICS),
                                           precommit.git_hooks())
    assert findings == [], "\n".join(_messages(findings))
    live = [f for f in db.docs_block_findings(FW_ROOT, None, ROWS)
            if f.thing == db.ESTATE_MECHANICS]
    assert live == [], "\n".join(_messages(live))


# --------------------------------------------------------------- the edges


def _relations() -> set[str]:
    schema = load_yaml(_read("_schema.yaml")) or {}
    return set(schema.get("relations") or [])


@pytest.mark.parametrize("rel,thing_id", [
    ("docs/glossary.md", "glossary"),
    ("docs/limitations.md", "limitations-guide"),
])
def test_the_gate_specs_walk_reaches_glossary_and_limitations(rel, thing_id):
    """The walk a change to a gate spec owes (`touchpoints._dependants`, the
    list `cues --staged --raise` prefills) must name these pages. At 7c65e7d
    neither declared an edge to either spec, so 4d8da05's walk never saw them."""
    meta, body, err = parse_frontmatter(_read(rel), source=FW_ROOT / rel)
    assert err is None and isinstance(meta, dict)
    thing = SimpleNamespace(id=meta["id"], meta=meta, path=FW_ROOT / rel)
    corpus = SimpleNamespace(things=[thing])
    relations = _relations()
    for spec in GATE_SPECS:
        walked = dict(_dependants(corpus, spec))
        assert thing_id in walked, f"{rel} is not on {spec}'s walk"
        assert walked[thing_id].startswith("linked_things"), walked
        edge = next(e for e in meta["linked_things"] if e.get("id") == spec)
        assert edge.get("relation") in relations, edge


# --------------------------------------------------------------- the hand copies


# Each copy points to the generated block instead of restating it.
# D5 moved the block to the toolbox page; every pointer followed it.
POINTERS = [
    ("README.md", f"docs/toolbox.md#{ANCHOR}"),
    ("docs/glossary.md", f"toolbox.md#{ANCHOR}"),
    ("docs/limitations.md", f"toolbox.md#{ANCHOR}"),
    ("docs/quick-setup.md", f"toolbox.md#{ANCHOR}"),
    ("docs/index.html", f"'/toolbox.html' | relative_url }}}}#{ANCHOR}"),
    ("docs/estate-mechanics.md", f"toolbox.md#{ANCHOR}"),
]


@pytest.mark.parametrize("rel,link", POINTERS, ids=[r for r, _ in POINTERS])
def test_each_copy_of_the_gate_points_to_the_block(rel, link):
    assert link in _read(rel), f"{rel} does not link the generated block"


def test_the_install_hook_line_points_to_the_block_instead_of_listing_legs():
    guide = _read(db.TOOLBOX)
    line = next(ln for ln in guide.splitlines() if ln.startswith("- **`install-hook`**"))
    assert f"(#{ANCHOR})" in line, line
    for name, *_ in precommit._LEGS:
        assert not re.search(rf"\b{name}\b", line), (
            f"the install-hook line still lists the `{name}` leg by hand: {line}")


# The sentences that said, unconditionally, that the commit is refused. Each
# was true at the framework root and false in every workspace from 4d8da05.
UNCONDITIONAL = [
    ("README.md", "records rely on refused until a recorded question names every dependant"),
    ("README.md", "Here the commit is refused until a recorded question names"),
    ("docs/limitations.md", "the commit that changes it is refused until a question"),
    ("docs/limitations.md", "The pre-commit gate\n  protects the record"),
    ("docs/glossary.md", "a pre-commit refusal: a change to a definition surface "
                         "cannot be committed until its walk is on record"),
    ("docs/index.html", "cannot land until the agent has worked through what depends on it"),
    ("docs/quick-setup.md", "(Claude Code does)"),
]


@pytest.mark.parametrize("rel,sentence", UNCONDITIONAL,
                         ids=[f"{r}:{i}" for i, (r, _) in enumerate(UNCONDITIONAL)])
def test_no_copy_says_the_commit_is_refused_everywhere(rel, sentence):
    assert sentence not in _read(rel), f"{rel} still says: {sentence!r}"
