"""What crosses to another workspace is decided field by field, never by omission.

The served face used to strip a list of the producer's fields and send the
rest, so every field nobody had listed crossed until someone noticed:
`informed_by` and `parties` (c29f3293, after two versions), `exposed`
(927693f5, whose test e72b7afc had asserted the leak), and at cb31e3cc
`promoted_to`, `disposition`, `disposition_reason` and `settles_when` on three
exposed records of this repository. Now a field crosses only when it is
classified to: the tool's own fields by one table, a workspace's own by its
`_schema.yaml`; anything else is withheld, and the deliverable names it.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from markdownllm import egress  # noqa: E402
from markdownllm.mcp_server import (  # noqa: E402
    _mcp_egress_meta, mcp_get_deliverable, mcp_read_resource,
)
from markdownllm.model import CORE_FIELDS, scan  # noqa: E402
from markdownllm.structural_refs import (  # noqa: E402
    COMMIT_PIN_FIELDS, CommitPinScope, structural_field_names,
)


def _write(root: Path, relative: str, text: str) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="")


# The frontmatter of three records exposed at cb31e3cc, as they were served.
PROMOTED_INSIGHT = (
    "id: an-agent-in-a-loop-optimises-the-loop-not-the-goal\ntype: insight\n"
    "status: promoted\nversion: 1.2\ncreated: 2026-08-11\n"
    "promoted_to: templates/prompts/dispatch-loop.md\nsession: 2026-08-11\n"
    "source: both\nconfidence: high\norigin: inferred\nexposed: true\n"
    "tags: [operator, autonomy]\n")
KEPT_INSIGHT = (
    "id: an-adversarial-review-loop-converges-on-its-own-fix-residue\n"
    "type: insight\nstatus: active\nversion: 1.0\ncreated: 2026-08-11\n"
    "session: 2026-08-11\nsource: both\nconfidence: high\norigin: inferred\n"
    "exposed: true\ndisposition: keep-active\n"
    "disposition_reason: \"Condition not met: mechanical-coherence-checks-backlog"
    " is still in-progress\"\nsettles_when: 2027-01-08\n")
ROOT_SCHEMA = (
    "schema_version: 1\ndomain: framework\n"
    "known_fields: [session, source, promoted_to, decided_by]\n")


def _corpus(tmp_path: Path, *frontmatters: str, schema: str = ROOT_SCHEMA):
    _write(tmp_path, "_schema.yaml", schema)
    for i, fm in enumerate(frontmatters):
        _write(tmp_path, f"things/t{i}.md", f"---\n{fm}---\n\n# Record {i}\n\nBody.\n")
    corpus, _ = scan(tmp_path)
    return corpus


# ------------------------------------------------------- the real leaks


def test_the_three_leaks_at_cb31e3cc_no_longer_cross(tmp_path: Path) -> None:
    corpus = _corpus(tmp_path, PROMOTED_INSIGHT, KEPT_INSIGHT)
    for t in corpus.things:
        d = mcp_get_deliverable(tmp_path, corpus, "dom", t.id)
        sent = d["frontmatter"]
        for private in ("promoted_to", "disposition", "disposition_reason",
                        "settles_when", "session", "source", "origin", "exposed"):
            assert private not in sent, (t.id, private)
        # What describes the record still crosses.
        assert {"id", "type", "status", "created", "version",
                "confidence"} <= set(sent)
        # What was held back is counted, not named: a name can be private.
        assert d["withheld"] >= 3
        assert "promoted_to" not in str(d) and "settles_when" not in str(d)


def test_the_resource_read_withholds_the_same_fields(tmp_path: Path) -> None:
    corpus = _corpus(tmp_path, KEPT_INSIGHT)
    tid = corpus.things[0].id
    text = mcp_read_resource(tmp_path, corpus, "dom", f"thing://dom/{tid}")["text"]
    assert "settles_when" not in text and "disposition" not in text
    assert "mechanical-coherence-checks-backlog" not in text
    assert "Body." in text


def test_the_earlier_leaks_stay_closed(tmp_path: Path) -> None:
    # c29f3293 (informed_by, parties) and 927693f5 (exposed).
    meta = {"id": "x", "type": "deliverable", "status": "completed",
            "exposed": True, "parties": ["a"],
            "informed_by": [{"id": "a", "commit": "deadbee"}],
            "linked_things": [{"id": "a", "relation": "informs"}]}
    assert _mcp_egress_meta(meta) == {"id": "x", "type": "deliverable",
                                      "status": "completed"}


def test_a_field_nobody_classified_is_withheld_not_sent(tmp_path: Path) -> None:
    # The class of the mistake: a field added later, which no one remembered.
    meta = {"id": "x", "type": "note", "status": "active",
            "reckoned_by_the_producer": "its private state"}
    sent, withheld = egress.split(meta, None)
    assert "reckoned_by_the_producer" not in sent
    assert withheld == ["reckoned_by_the_producer"]


# ------------------------------------------- every field has a side


def test_every_core_field_is_classified() -> None:
    # A new tool field must be put on a side before the suite passes: this is
    # the test that turns "someone remembers" into a red build.
    structural = structural_field_names()
    classified = set(egress.CORE_FIELD_EGRESS)
    assert classified == CORE_FIELDS - structural, (
        "classify in egress.CORE_FIELD_EGRESS: "
        f"{sorted((CORE_FIELDS - structural) - classified)}; "
        f"stale: {sorted(classified - (CORE_FIELDS - structural))}")
    assert set(egress.CORE_FIELD_EGRESS.values()) <= {egress.CROSSES,
                                                       egress.PRODUCER}


def test_structural_fields_and_local_commit_pins_never_cross() -> None:
    for name in structural_field_names():
        assert not egress.core_crosses(name), name
    for spec in COMMIT_PIN_FIELDS:
        # Local pins name this repository's commits; the producer's own import
        # triple is its own record of where it got something.
        assert not egress.core_crosses(spec.field), spec.field
        if spec.scope is CommitPinScope.LOCAL:
            assert spec.field not in egress.crossing_field_names({}), spec.field


# ------------------------------------------- a workspace's own fields


def test_a_workspace_marks_its_own_fields_to_cross(tmp_path: Path) -> None:
    schema = ("schema_version: 1\nknown_fields: [amount, reviewer]\n"
              "crossing_fields: [amount]\n")
    corpus = _corpus(tmp_path, ("id: rent\ntype: deliverable\nstatus: completed\n"
                                "created: 2026-06-01\nexposed: true\n"
                                "amount: 12000\nreviewer: someone\n"),
                     schema=schema)
    d = mcp_get_deliverable(tmp_path, corpus, "dom", "rent")
    assert d["frontmatter"]["amount"] == 12000
    assert "reviewer" not in d["frontmatter"]
    assert d["withheld"] == 2  # exposed, reviewer


def test_a_workspace_cannot_mark_a_producer_field_to_cross(tmp_path: Path) -> None:
    schema = ("schema_version: 1\n"
              "crossing_fields: [linked_things, exposed, settles_when, raised_at]\n")
    corpus = _corpus(tmp_path, ("id: r\ntype: note\nstatus: active\n"
                                "created: 2026-06-01\nexposed: true\n"
                                "settles_when: 2027-01-01\n"), schema=schema)
    sent = mcp_get_deliverable(tmp_path, corpus, "dom", "r")["frontmatter"]
    assert "settles_when" not in sent and "exposed" not in sent


def test_a_malformed_crossing_list_crosses_nothing_extra(tmp_path: Path) -> None:
    for bad in ("crossing_fields: amount\n", "crossing_fields: {amount: true}\n",
                "crossing_fields: [[amount]]\n"):
        assert egress.crossing_field_names({"crossing_fields":
                                            __import__("yaml").safe_load(bad)
                                            ["crossing_fields"]}) == set()


# ------------------------------------------- found by the attack, repaired


def test_nested_values_that_can_carry_producer_ids_do_not_cross() -> None:
    meta = {"id": "x", "type": "workflow-definition", "status": "draft",
            "metadata": {"linked_things": [{"id": "private-x"}]},
            "stages": [{"id": "a", "to": [], "skill": "private-skill"}],
            "computed": {"total": "amount * 2"},
            "inputs": ["private-thing"], "priority": "high",
            "review_date": "2027-01-01"}
    sent, _ = egress.split(meta, None)
    assert sent == {"id": "x", "type": "workflow-definition", "status": "draft"}


def test_a_draft_schema_does_not_decide_what_a_committed_record_sends(
    tmp_path: Path,
) -> None:
    import os
    import subprocess
    _write(tmp_path, "_schema.yaml", "schema_version: 1\nknown_fields: [amount]\n")
    _write(tmp_path, "things/inv.md", ("---\nid: inv\ntype: note\nstatus: active\n"
                                       "created: 2026-06-01\nexposed: true\n"
                                       "amount: 100\n---\n\n# Inv\n"))
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@l",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@l"}
    for args in (["init", "-q"], ["add", "-A"], ["commit", "-q", "-m", "c"]):
        subprocess.run(["git", *args], cwd=tmp_path, check=True, env=env,
                       capture_output=True)
    # A draft edit, not committed, marks `amount` to cross.
    _write(tmp_path, "_schema.yaml", ("schema_version: 1\nknown_fields: [amount]\n"
                                      "crossing_fields: [amount]\n"))
    corpus, _ = scan(tmp_path)
    d = mcp_get_deliverable(tmp_path, corpus, "dom", "inv")
    assert d["source_state"]["state"] == "committed"
    assert "amount" not in d["frontmatter"]
    # Committed, the same declaration does cross it.
    for args in (["add", "-A"], ["commit", "-q", "-m", "cross amount"]):
        subprocess.run(["git", *args], cwd=tmp_path, check=True, env=env,
                       capture_output=True)
    from markdownllm import mcp_server
    mcp_server._SHARED_HEADS.clear()
    corpus, _ = scan(tmp_path)
    assert mcp_get_deliverable(tmp_path, corpus, "dom", "inv")["frontmatter"]["amount"] == 100
