"""D6 of public-docs-face-build — the README compatibility table, the
calculation reference, and the catalog.

Three surfaces sat outside every check (review-docs-scoping-2026-12-03-claude,
item 12 and Part 2):

- the README's "Which agent tools work" table was hand-kept and short a row:
  five adapters are registered and the table had no Perplexity row. The plan
  deferred "should this table ever be hand-written again?" until the vendor
  plan's Phase 7 closed; that plan is `completed`, so the question is due;
- `docs/calculation-reference.md` had no frontmatter, so it stood outside
  validate, the framework map's View 2 and the AGENTS.md catalog — last
  walked at 3.33.0;
- nothing checked that every spec and guide has a catalog bullet in
  AGENTS.md: the annotation check reads the bullets that exist, so a spec
  with no bullet was invisible to it.

What these tests hold:

- the README's adapter rows are a generated block, `compat`, built from the
  registry through D2's `adapter_rows()` — registration facts only, saying
  in so many words that registration is not a compatibility claim;
- the evidence stays written, one line per registered adapter under the
  block, and is checked both ways: a registered adapter with no evidence
  line, or a line for an adapter the registry does not hold, is an Error;
- the "designed for" tail (no adapter, no execution record) stays written;
- the calculation reference is a `guide` thing: on the map and in the
  catalog;
- every `.markdownllm` foundational spec and every root or `docs/` spec,
  guide or manifesto has a bullet in the AGENTS.md catalog.

Each test failed at `606b56d` (the commit D6 started from).
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from markdownllm import adapters as registry  # noqa: E402
from markdownllm import coherence  # noqa: E402
from markdownllm import docs_blocks as db  # noqa: E402
from markdownllm.cli import build_cli  # noqa: E402
from markdownllm.harness_ports import AdapterCapabilities  # noqa: E402
from markdownllm.model import SEV_ERROR, parse_frontmatter  # noqa: E402

# Written before the build: every test below fails at 606b56d. Strict, so a
# test that passes before the build is itself a failure. The build commit
# removes this mark and nothing else in the assertions.
pytestmark = pytest.mark.xfail(
    strict=True, reason="D6 not built yet: the check precedes the build")

FW_ROOT = Path(__file__).resolve().parents[2]
ROWS = db.rows_from_parser(build_cli())
BLOCK = "compat"
README = "README.md"


def _read(rel: str) -> str:
    return (FW_ROOT / rel).read_text(encoding="utf-8").replace("\r\n", "\n")


def _errors(findings) -> list[str]:
    return [f.message for f in findings if f.severity == SEV_ERROR]


@dataclass
class _FakeAdapter:
    name: str

    def capabilities(self) -> AdapterCapabilities:
        return AdapterCapabilities(harness=self.name,
                                   lifecycle_moments=("session-start",))

    def render(self, context) -> dict[str, bytes]:
        return {}


@pytest.fixture
def a_fake():
    fake = _FakeAdapter("zz-fake-harness")
    registry.register(fake)
    try:
        yield fake
    finally:
        registry.unregister(fake.name)


# --------------------------------------------------------------- the generated rows


def test_the_compat_block_is_built_from_the_registry(a_fake):
    body = db._db_compat(FW_ROOT, None, None)
    for row in db.adapter_rows():
        assert f"`{row.name}`" in body, row.name
        for moment in row.moments:
            assert f"`{moment}`" in body
    assert "`zz-fake-harness`" in body


def test_the_compat_block_claims_nothing_the_registry_does_not_say():
    body = db._db_compat(FW_ROOT, None, None)
    assert "not a compatibility claim" in body
    lowered = body.lower()
    for word in ("verified", "accepted", "works", "supported", "tested"):
        assert word not in lowered, word


def test_the_readme_carries_the_compat_block_in_sync():
    assert db.README in db.build_docs_blocks(FW_ROOT, None, ROWS)
    assert BLOCK in db.build_docs_blocks(FW_ROOT, None, ROWS)[db.README]
    text = _read(README)
    head = text.find("\n## Which agent tools work\n")
    start = text.find(f"<!-- generated:{BLOCK} -->")
    nxt = text.find("\n## ", head + 1)
    assert 0 <= head < start < nxt, "the block sits under ## Which agent tools work"
    stale = [m for m in _errors(db.docs_block_findings(FW_ROOT, None, ROWS))
             if f"`{BLOCK}`" in m]
    assert stale == []


def test_the_compat_block_joins_wherever_a_readme_carries_its_marker(tmp_path):
    (tmp_path / README).write_text("# A README with no compat block\n",
                                   encoding="utf-8")
    assert BLOCK not in db.build_docs_blocks(tmp_path, None, ROWS).get(db.README, {})
    (tmp_path / README).write_text(
        f"# R\n\n<!-- generated:{BLOCK} -->\n<!-- /generated:{BLOCK} -->\n",
        encoding="utf-8")
    assert BLOCK in db.build_docs_blocks(tmp_path, None, ROWS).get(db.README, {})


# --------------------------------------------------------------- the written evidence


def test_every_registered_adapter_has_a_written_evidence_line_in_the_readme():
    assert _errors(db.compat_evidence_findings(_read(README), db.adapter_rows())) == []
    names = {r.name for r in db.adapter_rows()}
    assert "perplexity" in names     # the row the hand table lacked


def test_the_evidence_check_runs_both_ways(a_fake):
    text = "\n".join([
        "## Which agent tools work", "",
        db.COMPAT_EVIDENCE_HEADING, "",
        "- **`claude-code`** — verified; see the record.",
        "- **`ghost-harness`** — a line for an adapter nobody registered.",
        ""])
    msgs = "\n".join(_errors(db.compat_evidence_findings(text, db.adapter_rows())))
    assert "ghost-harness" in msgs
    assert "zz-fake-harness" in msgs
    for name in ("codex", "cowork", "openclaw", "perplexity"):
        assert f"`{name}`" in msgs
    assert "`claude-code` has no" not in msgs


def test_the_designed_for_tail_stays_written_outside_the_block():
    text = _read(README)
    end = text.find(f"<!-- /generated:{BLOCK} -->")
    assert end > 0
    tail = text[end:text.find("\n## ", end)]
    for tool in ("Copilot", "Cursor", "Windsurf", "Gemini CLI"):
        assert tool in tail


def test_the_hand_table_is_gone():
    text = _read(README)
    assert "| Tool | Status | Evidence |" not in text


# --------------------------------------------------------------- the calculation reference


def test_the_calculation_reference_is_a_guide_thing_on_the_map_and_in_the_catalog():
    meta, _, err = parse_frontmatter(_read("docs/calculation-reference.md"))
    assert err is None and isinstance(meta, dict)
    assert meta.get("id") == "calculation-reference"
    assert meta.get("type") == "guide"
    assert "docs/calculation-reference.md" in {s.rel for s in db.spec_set(FW_ROOT)}
    assert "**docs/calculation-reference.md**" in _read("AGENTS.md")
    view2 = [m for m in _errors(db.docs_block_findings(FW_ROOT, None, ROWS))
             if "calculation-reference" in m]
    assert view2 == []


# --------------------------------------------------------------- the catalog guard


def test_the_live_catalog_is_complete():
    atext = _read("AGENTS.md")
    assert _errors(coherence._catalog_completeness_findings(FW_ROOT, atext, None)) == []


def test_a_spec_with_no_catalog_bullet_is_an_error(tmp_path):
    (tmp_path / ".markdownllm").write_text(
        "framework: X\nversion: 0.0.1\nfoundational_specs:\n  - thing.md\n"
        "  - listed.md\n", encoding="utf-8")
    for name, typ in (("thing.md", "specification"), ("listed.md", "specification"),
                      ("unlisted.md", "guide")):
        (tmp_path / name).write_text(
            f"---\nid: {name[:-3]}\ntype: {typ}\nstatus: draft\n---\n\n# x\n",
            encoding="utf-8")
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "page.md").write_text(
        "---\nid: page\ntype: guide\nstatus: draft\n---\n\n# x\n", encoding="utf-8")
    atext = "\n".join([
        "# Agent", "", "## Framework Specifications (Things)", "",
        "- **thing.md** — the unit. (`type: specification`, `status: draft`)",
        "- **listed.md** — listed.", "", "## Next", ""])
    msgs = "\n".join(_errors(
        coherence._catalog_completeness_findings(tmp_path, atext, None)))
    assert "unlisted.md" in msgs
    assert "docs/page.md" in msgs
    assert "`thing.md`" not in msgs and "`listed.md`" not in msgs


def test_the_catalog_guard_runs_in_coherence():
    src = Path(coherence.__file__).read_text(encoding="utf-8")
    assert "findings.extend(_catalog_completeness_findings(" in src
