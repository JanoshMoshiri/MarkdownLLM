"""D3 of public-docs-face-build — the newcomer path.

A newcomer acts on what the human-facing docs name: a link to follow, an
anchor to land on, a command to type, a flag to pass, a page that defines a
word. None of it was checked (review-docs-scoping-2026-12-03-claude, Part 0:
"Not checked by anything today: relative links and anchors …; command and
flag names in prose; the glossary's 'Defined in' column"), and the glossary
was wrong in two rows (items 5 and 6):

- **substrate** said it is defined in `README.md`, which has not used the
  word since the 2026-10-21 rewrite; the page that defines it is
  `docs/estate-mechanics.md`;
- **seat** merged two mechanisms — the declared actor of a clone
  (`mdllm seat`) and coordination-claim's `held_by` lease — and cited
  `coordination-claim.md`, which never uses the word. The framework's own
  clones were renamed on 2026-12-01 to the seats `substrate` and
  `substrate-workspace-2`, which is what the row now has to tell apart from
  the substrate the word.

What these tests hold:

- every relative link in README, CONTRIBUTING and `docs/*.md` reaches a file
  or folder in the tree, and every `#anchor` it names is a heading or an
  explicit anchor on the target page;
- every `mdllm <subcommand>` the docs name (outside generated blocks) is
  registered, and every `--flag` given with it belongs to that subcommand —
  nested subcommands included (`ticket send --add`);
- every glossary row's "Defined in" file exists and uses the row's word
  (or the spec word the row gives in italics); a dash means nowhere;
- the substrate row points at estate-mechanics, the seat row is split into
  seat and claim, and first-hour stops restating the harness list.

Each test failed at `210f471` (the commit D3 started from).
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from markdownllm import docs_blocks as db  # noqa: E402
from markdownllm.cli import build_cli  # noqa: E402
from markdownllm.model import SEV_ERROR  # noqa: E402

# Written before the build: every test below fails at 210f471. Strict, so a
# test that passes before the build is itself a failure. The build commit
# removes this mark and nothing else in the assertions.
pytestmark = pytest.mark.xfail(
    strict=True, reason="D3 not built yet: the check precedes the build")

FW_ROOT = Path(__file__).resolve().parents[2]
ROWS = db.rows_from_parser(build_cli())


def _read(rel: str) -> str:
    return (FW_ROOT / rel).read_text(encoding="utf-8").replace("\r\n", "\n")


def _errors(findings) -> list[str]:
    return [f.message for f in findings if f.severity == SEV_ERROR]


def _write(root: Path, rel: str, text: str) -> None:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="\n")


# --------------------------------------------------------------- links and anchors


def test_every_link_and_anchor_in_the_live_docs_resolves():
    assert _errors(db.link_findings(FW_ROOT)) == []


def test_a_broken_link_is_an_error(tmp_path):
    _write(tmp_path, "README.md", "Read [the guide](docs/missing.md).\n")
    msgs = _errors(db.link_findings(tmp_path))
    assert len(msgs) == 1 and "docs/missing.md" in msgs[0]


def test_a_broken_anchor_is_an_error_and_real_ones_pass(tmp_path):
    _write(tmp_path, "docs/a.md", "\n".join([
        "# A page", "",
        "## What runs at every commit", "",
        "## Notes", "", "## Notes", "",
        '| <a id="walk"></a>**walk** | x |', "",
        "[ok](#what-runs-at-every-commit) [dup](#notes-1) [explicit](b.md#walk)",
        "[bad](#nowhere)", "",
        "`[in code](#also-nowhere)`", "",
        "```", "[in a fence](#fenced-nowhere)", "```", "",
        "[outside](https://example.com/#x) [mail](mailto:a@b.c)", ""]))
    _write(tmp_path, "docs/b.md", '<a id="walk"></a>\n')
    msgs = _errors(db.link_findings(tmp_path))
    assert len(msgs) == 1, msgs
    assert "#nowhere" in msgs[0]


def test_a_link_to_a_folder_resolves(tmp_path):
    _write(tmp_path, "examples/demo/thing.md", "x\n")
    _write(tmp_path, "CONTRIBUTING.md", "See [the demo](examples/demo/).\n")
    assert _errors(db.link_findings(tmp_path)) == []


# --------------------------------------------------------------- commands and flags


def test_the_rows_carry_each_subcommands_flags_nested_ones_included():
    by = {r.name: r for r in ROWS}
    assert "--check" in by["docs"].options
    assert "send" in dict(by["ticket"].nested)
    assert "--add" in dict(by["ticket"].nested)["send"]


def test_every_command_and_flag_the_live_docs_name_is_registered():
    assert _errors(db.command_findings(FW_ROOT, None, ROWS)) == []


def test_an_unknown_subcommand_or_flag_is_an_error(tmp_path):
    _write(tmp_path, "docs/a.md", "\n".join([
        "Run `mdllm docs . --chek` and then `mdllm nosuch .`.",
        "Reply with `mdllm ticket send --add LINE`; `docs --check` is fine.",
        "Bare `estate-sync --stauts` is attributed to its subcommand.", "",
        "```bash", "mdllm validate . --strict-ish", "```", "",
        "```mermaid", "A[mdllm subcommand] --> B", "```", "",
        "<!-- generated:toolbox -->", "`mdllm ghost --x`", "<!-- /generated:toolbox -->",
        ""]))
    msgs = _errors(db.command_findings(tmp_path, None, ROWS))
    joined = "\n".join(msgs)
    assert "--chek" in joined
    assert "nosuch" in joined
    assert "--stauts" in joined
    assert "--strict-ish" in joined
    assert "ghost" not in joined           # generated blocks are the tool's own
    assert "--add" not in joined           # nested subcommand flags count
    assert len(msgs) == 4, msgs


# --------------------------------------------------------------- the glossary's "Defined in"


def test_every_live_glossary_row_is_defined_where_it_says():
    assert _errors(db.glossary_findings(FW_ROOT)) == []


def test_a_glossary_row_naming_a_missing_or_silent_file_is_an_error(tmp_path):
    _write(tmp_path, "docs/glossary.md", "\n".join([
        "| Word | Plain name | Nearest prior art | Defined in |",
        "|---|---|---|---|",
        '| <a id="walk"></a>**walk** | x | y | `walks.md` |',
        '| <a id="floor"></a>**floor** | x | y | `floor.md` |',
        '| <a id="workspace"></a>**workspace** | the specs call it a *domain* | y | `domain.md` |',
        '| <a id="folder"></a>**the folder** | x | — | — |',
        '| <a id="tiers"></a>**Tier 0 / 1 / 2** | x | y | `AGENTS.md` |',
        '| <a id="acc"></a>**training harness** | x | y | `m.md` → The Accumulation |',
        ""]))
    _write(tmp_path, "floor.md", "Nothing about the word here.\n")
    _write(tmp_path, "domain.md", "A domain is a repository.\n")
    _write(tmp_path, "AGENTS.md", "Tier 0 is always loaded.\n")
    _write(tmp_path, "m.md", "## The Accumulation\n\nA training harness.\n")
    msgs = _errors(db.glossary_findings(tmp_path))
    joined = "\n".join(msgs)
    assert "walks.md" in joined            # the file does not exist
    assert "floor.md" in joined            # the file never uses the word
    assert len(msgs) == 2, msgs


def test_a_glossary_section_pointer_must_name_a_heading(tmp_path):
    _write(tmp_path, "docs/glossary.md", "\n".join([
        "| Word | Plain name | Nearest prior art | Defined in |",
        "|---|---|---|---|",
        '| <a id="acc"></a>**training harness** | x | y | `m.md` → The Accretion |',
        ""]))
    _write(tmp_path, "m.md", "## The Accumulation\n\nA training harness.\n")
    msgs = _errors(db.glossary_findings(tmp_path))
    assert len(msgs) == 1 and "The Accretion" in msgs[0]


def _row(anchor: str) -> str:
    for line in _read("docs/glossary.md").splitlines():
        if f'<a id="{anchor}"></a>' in line:
            return line
    raise AssertionError(f"no glossary row with anchor {anchor!r}")


def test_the_substrate_row_points_at_the_page_that_defines_it():
    row = _row("substrate")
    assert row.rstrip(" |").endswith("`docs/estate-mechanics.md`")
    # The seat named for it is a different thing, and the row says so.
    assert "substrate-workspace-2" in row


def test_the_seat_row_is_split_from_the_claim():
    seat, claim = _row("seat"), _row("claim")
    assert "coordination-claim.md" not in seat
    assert "mdllm seat" in seat
    assert "substrate-workspace-2" in seat
    assert "held_by" in claim and "coordination-claim.md" in claim


def test_first_hour_does_not_restate_the_harness_list():
    text = _read("docs/first-hour.md")
    assert "(`claude`, `codex`, `cowork`, `all` or `none`" not in text


# --------------------------------------------------------------- one leg


def test_the_three_checks_run_in_the_docs_leg(tmp_path):
    _write(tmp_path, "README.md", "Read [the guide](docs/missing.md); run `mdllm nosuch`.\n")
    _write(tmp_path, "docs/glossary.md", "\n".join([
        "| Word | Plain name | Nearest prior art | Defined in |",
        "|---|---|---|---|",
        '| <a id="walk"></a>**walk** | x | y | `walks.md` |', ""]))
    joined = "\n".join(_errors(db.docs_block_findings(tmp_path, None, ROWS)))
    assert "docs/missing.md" in joined
    assert "nosuch" in joined
    assert "walks.md" in joined
