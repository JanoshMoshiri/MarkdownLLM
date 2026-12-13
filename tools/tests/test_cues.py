"""The cue carrier, made at the gate (cue-at-creation; change-reconciliation.md
→ The Cue Persists, The Walk Where The Change Lands).

The commit gate is the single point a cue is created
(`cue-at-creation-2026-12-12`): `cues --staged` owes a walk when a
definition surface loses or replaces a body line (or adds one inside a
kernel block) — rule 1, a claim moved — or when any thing closes or
withdraws while live work still points at it — rule 2, a thing closed.
`cues` and the session-start digest list only the open cues the gate raised;
the commit-stream sweep is retired. These tests pin the two rules, the
listing, the receipt's shape (answered ⇒ verdict + reason), and the
session-start line.

Run: python -m pytest tools/tests/test_cues.py -q
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest  # noqa: E402

from corpus_harness import (  # noqa: E402
    FIXED_TODAY, _sync_git, all_findings, messages, pin_today, thing_text, write)


@pytest.fixture(autouse=True)
def _fixed_today(monkeypatch):
    """Every test here measures ages from FIXED_TODAY, not the calendar: the
    seeded things carry literal 2026-08-01 dates, and the gate path (cues,
    the close) reads the floor clock (floor-tests-are-calendar-proof)."""
    pin_today(monkeypatch)


def _head(root: Path) -> str:
    return subprocess.run(["git", "rev-parse", "HEAD"], cwd=root,
                          capture_output=True, text=True).stdout.strip()


def _seed(tmp_path: Path) -> Path:
    """A spine with three inbound edges (reasoned-from by fan-in) and one leaf,
    committed once."""
    root = tmp_path / "dom"
    (root / "things").mkdir(parents=True)
    _sync_git(root, "init", "-q")
    write(root, "things/spine.md",
          "---\nid: spine\ntype: note\nstatus: active\ncreated: 2026-08-01\n---\n# S\n")
    for i in range(3):
        write(root, f"things/leaf{i}.md",
              "---\nid: leaf%d\ntype: note\nstatus: active\ncreated: 2026-08-01\n"
              "linked_things:\n  - id: spine\n    relation: references\n---\n# L\n" % i)
    _sync_git(root, "add", "-A")
    _sync_git(root, "commit", "-q", "-m", "seed")
    return root


def _modify(root: Path, rel: str, msg: str) -> str:
    p = root / rel
    p.write_text(p.read_text(encoding="utf-8") + f"\n{msg}\n", encoding="utf-8")
    _sync_git(root, "add", "-A")
    _sync_git(root, "commit", "-q", "-m", msg)
    return _head(root)


def _cue(subject: str, sha: str, status: str = "open", verdict: str | None = None,
         reason: str | None = None, created: str = "2026-09-12") -> str:
    fm = (f"id: cue-{subject}\ntype: cue\nstatus: {status}\ncreated: {created}\n"
          f"subject: {subject}\nraised_at: {sha}\nraised_by: test")
    if verdict is not None:
        fm += f"\nverdict: {verdict}"
    if reason is not None:
        fm += f"\nverdict_reason: {reason}"
    return thing_text(fm, "# Cue\n\nbody\n")


def _run_cues(root: Path, capsys, **kw):
    from markdownllm.touchpoints import cmd_cues
    rc = cmd_cues(argparse.Namespace(path=str(root), **kw))
    return rc, capsys.readouterr().out


def test_candidates_asks_nothing_of_a_new_cue_thing(tmp_path, capsys):
    # A cue is the answer to a cue question; the boundary advisory must not
    # ask "is this new thing a duplicate?" of it, or every raise recurses.
    from markdownllm.touchpoints import cmd_candidates
    root = _seed(tmp_path)
    sha = _modify(root, "things/spine.md", "revise spine")
    write(root, "things/cue-spine.md", _cue("spine", sha))
    _sync_git(root, "add", "-A")
    rc = cmd_candidates(argparse.Namespace(path=str(root)))
    out = capsys.readouterr().out
    assert rc == 0 and "cue-spine" not in out


def test_candidates_no_longer_asks_the_modification_question(tmp_path, capsys):
    # The M line ("reasoned-from — inflection?") moved into the gate; the
    # advisory keeps the A / D / R questions only.
    from markdownllm.touchpoints import cmd_candidates
    root = _seed_surface(tmp_path)
    _touch(root, "things/surface.md", "a claim rewritten")
    _sync_git(root, "add", "-A")
    rc = cmd_candidates(argparse.Namespace(path=str(root)))
    out = capsys.readouterr().out
    assert rc == 0 and "reasoned-from" not in out and "inflection?" not in out


# ------------------------------------------------------------ the listing
# `mdllm cues .` lists the open cues and nothing else: no commit-stream walk,
# no baseline, no "Unraised" half, no `--since`, no bare `--raise`.

def test_the_listing_names_open_cues_only(tmp_path, capsys):
    root = _seed(tmp_path)
    sha = _modify(root, "things/spine.md", "revise spine")
    write(root, "things/cue-spine.md", _cue("spine", sha))
    write(root, "things/cue-leaf0.md",
          _cue("leaf0", sha, status="answered", verdict="not-inflection",
               reason="held").replace("id: cue-spine", "id: cue-leaf0"))
    _sync_git(root, "add", "-A")
    _sync_git(root, "commit", "-q", "-m", "one open cue, one answered")
    _modify(root, "things/spine.md", "a later, uncovered change")
    rc, out = _run_cues(root, capsys)
    assert rc == 0
    assert "Open (1)" in out and "`cue-spine` on `spine`" in out and "by test" in out
    assert "cue-leaf0" not in out
    assert "Unraised" not in out and "baseline" not in out


def test_the_listing_says_none_when_no_cue_is_open(tmp_path, capsys):
    root = _seed(tmp_path)
    _modify(root, "things/spine.md", "revise spine")
    rc, out = _run_cues(root, capsys)
    assert rc == 0 and "- none" in out and "Unraised" not in out


def test_the_listing_has_no_since_and_no_bare_raise(tmp_path, capsys):
    from markdownllm.cli import build_cli
    with pytest.raises(SystemExit):
        build_cli().parse_args(["cues", ".", "--since", "2026-01-01"])
    root = _seed(tmp_path)
    _modify(root, "things/spine.md", "revise spine")
    rc, out = _run_cues(root, capsys, raise_=True)
    assert rc == 2 and "--staged" in out
    assert not (root / "things" / "cues").exists()


def test_open_cues_reads_the_open_cue_rows(tmp_path):
    from markdownllm.model import scan
    from markdownllm.touchpoints import open_cues
    write(tmp_path, "things/spine.md", thing_text(
        "id: spine\ntype: note\nstatus: active\ncreated: 2026-08-01"))
    write(tmp_path, "things/cue-spine.md", _cue("spine", "0" * 40))
    corpus, _ = scan(tmp_path)
    rows = open_cues(corpus)
    assert [r["id"] for r in rows] == ["cue-spine"]
    assert rows[0]["subject"] == "spine" and rows[0]["raised_by"] == "test"


# --------------------------------------------------------- the receipt's shape
def test_answered_cue_needs_verdict_and_reason(tmp_path):
    write(tmp_path, "things/spine.md", thing_text(
        "id: spine\ntype: note\nstatus: active\ncreated: 2026-08-01"))
    write(tmp_path, "things/cue-spine.md",
          _cue("spine", "0" * 40, status="answered"))
    errs = messages(all_findings(tmp_path), "Error")
    assert any("answered cue needs `verdict: inflection | not-inflection`" in e for e in errs)
    assert any("no `verdict_reason`" in e for e in errs)


def test_answered_cue_with_verdict_and_reason_is_clean(tmp_path):
    write(tmp_path, "things/spine.md", thing_text(
        "id: spine\ntype: note\nstatus: active\ncreated: 2026-08-01"))
    write(tmp_path, "things/cue-spine.md",
          _cue("spine", "0" * 40, status="answered", verdict="inflection",
               reason="walked and sealed"))
    assert not [m for m in messages(all_findings(tmp_path), "Error") if "cue" in m]


def test_open_cue_with_a_verdict_warns(tmp_path):
    write(tmp_path, "things/spine.md", thing_text(
        "id: spine\ntype: note\nstatus: active\ncreated: 2026-08-01"))
    write(tmp_path, "things/cue-spine.md",
          _cue("spine", "0" * 40, status="open", verdict="inflection"))
    warns = messages(all_findings(tmp_path), "Warning")
    assert any("open cue already carries `verdict: inflection`" in w for w in warns)


def test_cue_subject_must_resolve_and_must_exist(tmp_path):
    write(tmp_path, "things/cue-ghost.md", _cue("ghost", "0" * 40))
    errs = messages(all_findings(tmp_path), "Error")
    assert any("`subject` references unknown id `ghost`" in e for e in errs)
    write(tmp_path, "things/cue-none.md", thing_text(
        "id: cue-none\ntype: cue\nstatus: open\ncreated: 2026-09-12"))
    errs = messages(all_findings(tmp_path), "Error")
    assert any("cue has no `subject`" in e for e in errs)


def test_cue_status_vocabulary_is_reserved(tmp_path):
    write(tmp_path, "things/spine.md", thing_text(
        "id: spine\ntype: note\nstatus: active\ncreated: 2026-08-01"))
    write(tmp_path, "things/cue-spine.md", _cue("spine", "0" * 40, status="pending"))
    errs = messages(all_findings(tmp_path), "Error")
    assert any("status `pending` not in" in e and "`cue`" in e for e in errs)


def test_cue_is_not_counted_as_a_dependant_of_its_subject(tmp_path):
    # A cue's `subject` edge is reverse-indexed but not cue-relevant: raising
    # one must not make its subject look depended on.
    from markdownllm.touchpoints import _inbound_ids
    from markdownllm.model import scan
    write(tmp_path, "things/spine.md", thing_text(
        "id: spine\ntype: note\nstatus: active\ncreated: 2026-08-01"))
    write(tmp_path, "things/cue-spine.md", _cue("spine", "0" * 40))
    corpus, _ = scan(tmp_path)
    assert _inbound_ids(corpus).get("spine", []) == []


# ------------------------------------------------------------ the loud half

def test_session_start_names_open_cues_only(tmp_path, capsys):
    from markdownllm.session import cmd_session_start
    root = _seed(tmp_path)
    sha = _modify(root, "things/spine.md", "revise spine")
    write(root, "things/leaf0.md",  # a reasoned-from thing, by type
          "---\nid: leaf0\ntype: skill\nstatus: draft\ncreated: 2026-08-01\n"
          "linked_things:\n  - id: spine\n    relation: references\n---\n# L\n")
    write(root, "things/cue-spine.md", _cue("spine", sha))
    _sync_git(root, "add", "-A")
    _sync_git(root, "commit", "-q", "-m", "raise cue; leaf0 becomes a skill")
    _modify(root, "things/leaf0.md", "revise the skill")  # around the gate
    cmd_session_start(argparse.Namespace(path=str(root)))
    out = capsys.readouterr().out
    assert "Reconciliation cues (1 open)" in out
    assert "`cue-spine` — open on `spine`" in out
    assert "modified-and-unraised" not in out and "`leaf0` — modified" not in out
    assert " since 20" not in out.split("Reconciliation cues")[1].split("\n")[0]
    # An open cue is a question, not a loop: it must not also appear there.
    assert "`cue-spine` (cue, open)" not in out


def test_session_start_is_quiet_when_every_cue_is_answered(tmp_path, capsys):
    from markdownllm.session import cmd_session_start
    root = _seed(tmp_path)
    sha = _modify(root, "things/spine.md", "revise spine")
    write(root, "things/cue-spine.md",
          _cue("spine", sha, status="answered", verdict="not-inflection",
               reason="wording only"))
    _sync_git(root, "add", "-A")
    _sync_git(root, "commit", "-q", "-m", "answer cue")
    _modify(root, "things/spine.md", "revise spine again")  # nothing lists it
    cmd_session_start(argparse.Namespace(path=str(root)))
    out = capsys.readouterr().out
    assert "Reconciliation cues" not in out


def test_archiving_answered_cues_leaves_the_cue_line_unchanged(tmp_path, capsys):
    # Acceptance 2: the digest's cue line is byte-identical before and after
    # every answered cue leaves the tree into git.
    from markdownllm.session import _cue_lines
    from markdownllm.model import scan
    from markdownllm.archive import cmd_archive
    root = _seed(tmp_path)
    sha = _modify(root, "things/spine.md", "revise spine")
    write(root, "things/cues/cue-spine.md", _cue("spine", sha))
    write(root, "things/cues/cue-leaf0.md",
          _cue("leaf0", sha, status="answered", verdict="not-inflection",
               reason="held").replace("id: cue-spine", "id: cue-leaf0"))
    _sync_git(root, "add", "-A")
    _sync_git(root, "commit", "-q", "-m", "one open cue, one answered")
    before = _cue_lines(root, scan(root)[0])
    assert before and "cue-spine" in before[1]
    cmd_archive(argparse.Namespace(path=str(root), apply=True, restore=None,
                                   json=False))
    capsys.readouterr()
    corpus, _ = scan(root)
    assert "cue-leaf0" in corpus.archived
    assert _cue_lines(root, corpus) == before


# ------------------------------------------------------------------ the gate
# `cues --staged` — the ask, where the change lands, and the only place a cue
# is made (cue-at-creation-2026-12-12): exit 1 while a claim moved in a
# definition surface (rule 1) or a thing closed under live work (rule 2) with
# no cue on record; `--staged --raise` writes the cue pinned to HEAD; one ask
# per subject per day; an unattended run is told to raise and file, never
# answer.

def _seed_surface(tmp_path: Path) -> Path:
    """A definition surface (`insight`) with two dependants, committed once."""
    root = tmp_path / "dom"
    (root / "things").mkdir(parents=True)
    _sync_git(root, "init", "-q")
    write(root, "things/surface.md",
          "---\nid: surface\ntype: insight\nstatus: active\ncreated: 2026-08-01\n---\n"
          "# I\n\nClaim: the seed holds.\n")
    for i in range(2):
        write(root, f"things/leaf{i}.md",
              "---\nid: leaf%d\ntype: note\nstatus: active\ncreated: 2026-08-01\n"
              "linked_things:\n  - id: surface\n    relation: references\n---\n# L\n" % i)
    _sync_git(root, "add", "-A")
    _sync_git(root, "commit", "-q", "-m", "seed")
    return root


def _touch(root: Path, rel: str, msg: str) -> None:
    """Modify without committing — the state a PreToolUse gate sees. A
    `Claim:` line is rewritten (a claim moved, rule 1); a file without one
    gains a line."""
    import re
    p = root / rel
    text = p.read_text(encoding="utf-8")
    if re.search(r"^Claim: .*$", text, re.M):
        text = re.sub(r"^Claim: .*$", f"Claim: {msg}", text, count=1, flags=re.M)
    else:
        text += f"\n{msg}\n"
    p.write_text(text, encoding="utf-8")


def _run_staged(root: Path, capsys, raise_: bool = False):
    from markdownllm.touchpoints import cmd_cues
    rc = cmd_cues(argparse.Namespace(path=str(root), raise_=raise_,
                                     staged=True))
    return rc, capsys.readouterr().out


def test_staged_owes_the_question_for_a_changed_definition_surface(tmp_path, capsys):
    root = _seed_surface(tmp_path)
    _touch(root, "things/surface.md", "this is how it needs to be")
    rc, out = _run_staged(root, capsys)
    assert rc == 1
    assert "`surface`" in out and "definition surface (`insight`)" in out
    assert "2 dependant(s): `leaf0`, `leaf1`" in out
    assert "Walk it now" in out and "restatement level" in out
    assert "native choice prompt" in out and "defer to the seat" in out
    assert "cues . --staged --raise" in out


def test_a_fan_in_data_thing_is_asked_only_when_it_closes_under_live_work(tmp_path, capsys):
    # The fan-in path is gone: a data thing with three inbound edges whose
    # content changes is not asked; the same thing closing while live work
    # still points at it is (rule 2).
    root = _seed(tmp_path)  # spine: type note, three live inbound edges
    _touch(root, "things/spine.md", "revise spine")
    rc, out = _run_staged(root, capsys)
    assert rc == 0 and "- none" in out
    _dispose(root, "things/spine.md", "status: active", "status: completed")
    rc, out = _run_staged(root, capsys)
    assert rc == 1 and "`spine`" in out and "closed under live work" in out
    assert "`leaf0`" in out


def test_staged_is_quiet_when_nothing_reasoned_from_changed(tmp_path, capsys):
    root = _seed_surface(tmp_path)
    _touch(root, "things/leaf0.md", "tweak a leaf")
    rc, out = _run_staged(root, capsys)
    assert rc == 0 and "- none" in out


def test_staged_raise_writes_the_cue_pinned_to_head_and_opens_the_gate(tmp_path, capsys):
    root = _seed_surface(tmp_path)
    head = _head(root)
    _touch(root, "things/surface.md", "this is how it needs to be")
    rc, out = _run_staged(root, capsys, raise_=True)
    assert rc == 0 and "Raised (1)" in out
    today = FIXED_TODAY
    cue = root / "things" / "cues" / f"cue-surface-{today}.md"
    assert cue.exists()
    text = cue.read_text(encoding="utf-8")
    assert f"raised_at: {head}" in text and "status: open" in text
    assert "verdict:\n" in text  # the verdict is left empty — never the floor's
    # The cue on disk (untracked, in the delta) opens the gate.
    rc, out = _run_staged(root, capsys)
    assert rc == 0 and "- none" in out
    # Committed together, the carrier reads it as raised and covered.
    _sync_git(root, "add", "-A")
    _sync_git(root, "commit", "-q", "-m", "revise surface, cue rides along")
    rc, out = _run_cues(root, capsys)
    assert "Open (1)" in out and "Unraised" not in out


def test_staged_raise_leaves_a_cue_the_validator_accepts(tmp_path):
    root = _seed_surface(tmp_path)
    _touch(root, "things/surface.md", "revise")
    from markdownllm.touchpoints import cmd_cues
    assert cmd_cues(argparse.Namespace(path=str(root), raise_=True,
                                       staged=True)) == 0
    assert messages(all_findings(root), "Error") == []


def test_a_cue_created_today_covers_the_days_later_edits(tmp_path, capsys, monkeypatch):
    # One ask per subject per day: the fifth refinement in one sitting is not
    # a fifth dialog, and the carrier agrees after the commit.
    # The carrier's half matches the cue's day against the commit's git date,
    # so this test's "today" is the run's own day, not the module pin — it
    # dates nothing literally, so the calendar cannot reach it.
    import datetime as dt
    today = pin_today(monkeypatch, dt.date.today().isoformat()).isoformat()
    root = _seed_surface(tmp_path)
    sha = _head(root)
    _touch(root, "things/surface.md", "first edit")
    write(root, "things/cue-surface.md",
          _cue("surface", sha, status="answered", verdict="not-inflection",
               reason="wording only", created=today))
    _sync_git(root, "add", "-A")
    _sync_git(root, "commit", "-q", "-m", "first edit, answered at the boundary")
    _touch(root, "things/surface.md", "second edit, same sitting")
    rc, out = _run_staged(root, capsys)
    assert rc == 0 and "- none" in out
    _sync_git(root, "add", "-A")
    _sync_git(root, "commit", "-q", "-m", "second edit")
    rc, out = _run_cues(root, capsys)
    assert "- none" in out  # the answered cue is not listed; nothing else is


def test_staged_unattended_is_told_to_raise_and_file_never_answer(tmp_path, capsys, monkeypatch):
    root = _seed_surface(tmp_path)
    _touch(root, "things/surface.md", "revise")
    monkeypatch.setenv("MDLLM_UNATTENDED", "1")
    rc, out = _run_staged(root, capsys)
    assert rc == 1
    assert "Unattended run" in out and "apply nothing" in out
    assert "native choice prompt" not in out and "Walk it now" not in out
    assert "cues . --staged --raise" in out


def test_staged_raise_prefills_the_walk_with_declared_and_literal_dependants(tmp_path, capsys):
    root = _seed_surface(tmp_path)
    # A thing that reasons about the surface without linking to it: the
    # literal tier. And a cue naming it, which is not a dependant.
    write(root, "things/mention.md",
          "---\nid: mention\ntype: note\nstatus: active\ncreated: 2026-08-01\n---\n"
          "# M\n\nThis note reasons from surface without a link.\n")
    _sync_git(root, "add", "-A")
    _sync_git(root, "commit", "-q", "-m", "a literal reference")
    _touch(root, "things/surface.md", "this is how it needs to be")
    rc, out = _run_staged(root, capsys, raise_=True)
    assert rc == 0 and "walk list" in out
    today = FIXED_TODAY
    text = (root / "things" / "cues" / f"cue-surface-{today}.md").read_text(encoding="utf-8")
    assert "## The Walk" in text
    assert "- [ ] `leaf0` — linked_things `references`" in text
    assert "- [ ] `leaf1` — linked_things `references`" in text
    assert "- [ ] `mention` — names it in the body" in text
    assert "cue-surface" not in text.split("## The Walk")[1].split("Mark each")[0]
    assert "verdict:\n" in text  # the judgement is the agent's, never the floor's


def test_a_change_confined_to_a_generated_block_is_not_a_walk_candidate(tmp_path, capsys):
    root = _seed_surface(tmp_path)
    p = root / "things" / "surface.md"
    p.write_text(p.read_text(encoding="utf-8")
                 + "\n<!-- generated:toolbox -->\nold rows\n<!-- /generated:toolbox -->\n",
                 encoding="utf-8")
    _sync_git(root, "add", "-A")
    _sync_git(root, "commit", "-q", "-m", "a managed block")
    p.write_text(p.read_text(encoding="utf-8").replace("old rows", "new rows"),
                 encoding="utf-8")
    rc, out = _run_staged(root, capsys)
    assert rc == 0 and "- none" in out  # the generator did the walk
    _touch(root, "things/surface.md", "an authored sentence")
    rc, out = _run_staged(root, capsys)
    assert rc == 1 and "`surface`" in out


def test_staged_opens_when_git_has_no_head(tmp_path, capsys):
    root = tmp_path / "dom"
    (root / "things").mkdir(parents=True)
    _sync_git(root, "init", "-q")
    write(root, "things/surface.md",
          "---\nid: surface\ntype: insight\nstatus: active\ncreated: 2026-08-01\n---\n# I\n")
    rc, out = _run_staged(root, capsys)
    assert rc == 0 and "could not look" in out


# ------------------------------------------ disposition is not a walk (Phase 3)
# A change that only records a disposition — a status the reckoning moved, a
# hold, a look-again date, a trigger re-dated — moves no claim, so neither the
# gate nor the cue listing owes a walk for it; withdrawing a claim still does.

def _dispose(root: Path, rel: str, old: str, new: str) -> None:
    p = root / rel
    p.write_text(p.read_text(encoding="utf-8").replace(old, new, 1), encoding="utf-8")


def test_a_disposition_only_change_owes_no_walk_at_the_gate(tmp_path, capsys):
    root = _seed_surface(tmp_path)
    _dispose(root, "things/surface.md", "status: active",
             "status: promoted\npromoted_to: leaf0\nversion: 1.1")
    rc, out = _run_staged(root, capsys)
    assert rc == 0 and "- none" in out
    _dispose(root, "things/surface.md", "status: promoted",
             "status: active\ndisposition: keep-active\ndisposition_reason: a razor\n"
             "settles_when: 2026-12-01")
    rc, out = _run_staged(root, capsys)
    assert rc == 0 and "- none" in out


def test_withdrawing_a_claim_is_still_walked(tmp_path, capsys):
    root = _seed_surface(tmp_path)
    _dispose(root, "things/surface.md", "status: active", "status: dismissed")
    rc, out = _run_staged(root, capsys)
    assert rc == 1 and "`surface`" in out



def _seed_close(tmp_path: Path) -> Path:
    """A surface and a plan with every box ticked: the mechanical band pends."""
    root = _seed_surface(tmp_path)
    write(root, "things/done.md",
          "---\nid: done\ntype: plan\nstatus: in-progress\ncreated: 2026-08-01\n---\n"
          "# D\n\n- [x] a\n")
    _sync_git(root, "add", "-A")
    _sync_git(root, "commit", "-q", "-m", "a finished plan")
    return root


def test_a_session_end_commit_owes_the_close(tmp_path, capsys, monkeypatch):
    from markdownllm.reckon import SESSION_END_ENV
    root = _seed_close(tmp_path)
    monkeypatch.delenv(SESSION_END_ENV, raising=False)
    rc, out = _run_staged(root, capsys)
    assert rc == 0 and "The close" not in out  # an ordinary commit is not asked
    monkeypatch.setenv(SESSION_END_ENV, "1")
    rc, out = _run_staged(root, capsys)
    assert rc == 1
    assert "## The close — what this session end owes the reckoning" in out
    assert "1 mechanical item(s) pending" in out and "`done`" in out
    assert "reckon . --close --apply" in out


def test_a_session_end_commit_opens_once_the_close_is_met(tmp_path, capsys, monkeypatch):
    from markdownllm.reckon import SESSION_END_ENV
    root = _seed_close(tmp_path)
    # The seeded insight is cited and dated 2026-08-01. Against the real
    # calendar it passed 2 x INTERVALS["insight"] on 2026-11-29, owed a
    # promotion item, and this close stopped being met (CI red). The module's
    # FIXED_TODAY pin keeps it 14 days old, so the close under test is the
    # plan's disposal alone, whatever the calendar says.
    _dispose(root, "things/done.md", "status: in-progress", "status: completed")
    monkeypatch.setenv(SESSION_END_ENV, "1")
    rc, out = _run_staged(root, capsys)
    assert rc == 0 and "## The close — met" in out


def test_an_unattended_session_end_is_held_to_the_mechanical_band(tmp_path, capsys, monkeypatch):
    from markdownllm.reckon import SESSION_END_ENV
    from markdownllm.touchpoints import UNATTENDED_ENV
    root = _seed_close(tmp_path)
    monkeypatch.setenv(SESSION_END_ENV, "1")
    monkeypatch.setenv(UNATTENDED_ENV, "1")
    rc, out = _run_staged(root, capsys)
    assert rc == 1 and "mechanical item(s) pending" in out
    _dispose(root, "things/done.md", "status: in-progress", "status: completed")
    rc, out = _run_staged(root, capsys)
    assert rc == 0


# ------------------------------------------------- rule 1: a claim moved
# A definition surface owes a walk when a body line is lost or replaced, or a
# line is added inside a `<!-- kernel -->` span. A pure addition elsewhere, a
# frontmatter-only change (bar a workflow-definition's stages), a generated
# block and a disposition do not ask (cue-at-creation, section 2).

RULEBOOK = (
    "---\nid: rulebook\ntype: specification\nstatus: draft\nversion: 0.1\n"
    "created: 2026-08-01\n---\n\n# Rulebook\n\n"
    "Every handoff names its next seat.\n"
    "A second rule stands here,\nwrapped over two lines.\n\n"
    "<!-- kernel -->\n- Kernel rule one.\n<!-- /kernel -->\n\n"
    "## Log\n\n- 2026-08-01 created.\n")


def _seed_rulebook(tmp_path: Path) -> Path:
    root = tmp_path / "dom"
    (root / "things").mkdir(parents=True)
    _sync_git(root, "init", "-q")
    write(root, "things/rulebook.md", RULEBOOK)
    write(root, "things/reader.md",
          "---\nid: reader\ntype: note\nstatus: active\ncreated: 2026-08-01\n"
          "linked_things:\n  - id: rulebook\n    relation: references\n---\n# R\n")
    _sync_git(root, "add", "-A")
    _sync_git(root, "commit", "-q", "-m", "seed")
    return root


def _edit(root: Path, rel: str, old: str, new: str) -> None:
    p = root / rel
    text = p.read_text(encoding="utf-8")
    assert old in text, old
    p.write_text(text.replace(old, new, 1), encoding="utf-8")


def test_rule1_a_replaced_body_line_is_owed(tmp_path, capsys):
    root = _seed_rulebook(tmp_path)
    _edit(root, "things/rulebook.md", "Every handoff names its next seat.",
          "Every handoff names its next seat and its deadline.")
    rc, out = _run_staged(root, capsys)
    assert rc == 1 and "`rulebook`" in out and "a line lost or replaced" in out
    assert "`reader`" in out


def test_rule1_a_deleted_body_line_is_owed(tmp_path, capsys):
    root = _seed_rulebook(tmp_path)
    _edit(root, "things/rulebook.md", "Every handoff names its next seat.\n", "")
    rc, out = _run_staged(root, capsys)
    assert rc == 1 and "`rulebook`" in out


def test_rule1_a_pure_addition_outside_a_kernel_block_is_not_owed(tmp_path, capsys):
    root = _seed_rulebook(tmp_path)
    _edit(root, "things/rulebook.md", "- 2026-08-01 created.\n",
          "- 2026-08-01 created.\n- 2026-08-02 a dated note.\n\n## New section\n\nMore.\n")
    rc, out = _run_staged(root, capsys)
    assert rc == 0 and "- none" in out


def test_rule1_an_addition_inside_a_kernel_block_is_owed(tmp_path, capsys):
    root = _seed_rulebook(tmp_path)
    _edit(root, "things/rulebook.md", "- Kernel rule one.\n",
          "- Kernel rule one.\n- Kernel rule two.\n")
    rc, out = _run_staged(root, capsys)
    assert rc == 1 and "`rulebook`" in out


def test_rule1_a_one_word_replacement_is_owed(tmp_path, capsys):
    root = _seed_rulebook(tmp_path)
    _edit(root, "things/rulebook.md", "names its next seat", "names its first seat")
    rc, out = _run_staged(root, capsys)
    assert rc == 1 and "`rulebook`" in out


def test_rule1_a_rewrapped_paragraph_is_owed(tmp_path, capsys):
    root = _seed_rulebook(tmp_path)
    _edit(root, "things/rulebook.md", "A second rule stands here,\nwrapped over two lines.",
          "A second rule stands here, wrapped over two lines.")
    rc, out = _run_staged(root, capsys)
    assert rc == 1 and "`rulebook`" in out


def test_rule1_blank_lines_and_trailing_spaces_do_not_ask(tmp_path, capsys):
    root = _seed_rulebook(tmp_path)
    _edit(root, "things/rulebook.md", "Every handoff names its next seat.\n",
          "Every handoff names its next seat.   \n\n\n")
    rc, out = _run_staged(root, capsys)
    assert rc == 0 and "- none" in out


def test_rule1_a_frontmatter_only_change_to_an_insight_is_not_owed(tmp_path, capsys):
    root = _seed_surface(tmp_path)
    _edit(root, "things/surface.md", "status: active\n",
          "status: active\nverified: true\nlinked_things:\n  - id: leaf0\n"
          "    relation: references\n    notes: a link note\n")
    rc, out = _run_staged(root, capsys)
    assert rc == 0 and "- none" in out


def _seed_workflow(tmp_path: Path) -> Path:
    root = tmp_path / "dom"
    (root / "things").mkdir(parents=True)
    _sync_git(root, "init", "-q")
    write(root, "things/flow.md",
          "---\nid: flow\ntype: workflow-definition\nstatus: draft\nversion: 0.1\n"
          "created: 2026-08-01\nstages:\n  - id: intake\n  - id: review\n"
          "  - id: release\ntransitions:\n  - from: intake\n    to: review\n"
          "  - from: review\n    to: release\n---\n# Flow\n\nThe body.\n")
    _sync_git(root, "add", "-A")
    _sync_git(root, "commit", "-q", "-m", "seed")
    return root


def test_rule1_a_workflow_definition_stage_removed_from_frontmatter_is_owed(tmp_path, capsys):
    root = _seed_workflow(tmp_path)
    _edit(root, "things/flow.md", "  - id: release\n", "")
    _edit(root, "things/flow.md", "  - from: review\n    to: release\n", "")
    rc, out = _run_staged(root, capsys)
    assert rc == 1 and "`flow`" in out


def test_rule1_a_workflow_definition_status_change_is_not_rule_1s(tmp_path, capsys):
    root = _seed_workflow(tmp_path)
    _edit(root, "things/flow.md", "status: draft\nversion: 0.1", "status: evolving\nversion: 0.2")
    rc, out = _run_staged(root, capsys)
    assert rc == 0 and "- none" in out


# ---------------------------------------------- rule 2: a thing closed
# Any type but cue and index owes a walk when it was live at HEAD and is not
# live in the candidate while a live thing in the candidate still points at
# it — by a structural reference or by naming it in its body.

def _plan(pid: str, status: str = "in-progress", refs: tuple[str, ...] = (),
          body: str = "") -> str:
    fm = f"id: {pid}\ntype: plan\nstatus: {status}\ncreated: 2026-08-01"
    if refs:
        fm += "\nlinked_things:" + "".join(
            f"\n  - id: {r}\n    relation: references" for r in refs)
    return thing_text(fm, f"# {pid}\n\n{body or 'Body.'}\n")


def _seed_plans(tmp_path: Path, referrer: str) -> Path:
    root = tmp_path / "dom"
    (root / "things").mkdir(parents=True)
    _sync_git(root, "init", "-q")
    write(root, "things/target.md", _plan("target"))
    write(root, "things/referrer.md", referrer)
    _sync_git(root, "add", "-A")
    _sync_git(root, "commit", "-q", "-m", "seed")
    return root


def _close_target(root: Path, to: str = "completed") -> None:
    _edit(root, "things/target.md", "status: in-progress", f"status: {to}")


def test_rule2_a_plan_completed_under_a_live_referencing_plan_is_owed(tmp_path, capsys):
    root = _seed_plans(tmp_path, _plan("referrer", refs=("target",)))
    _close_target(root)
    rc, out = _run_staged(root, capsys)
    assert rc == 1 and "`target`" in out and "closed under live work" in out
    assert "`referrer`" in out
    rc, out = _run_staged(root, capsys, raise_=True)
    assert rc == 0
    text = (root / "things" / "cues" / f"cue-target-{FIXED_TODAY}.md").read_text(encoding="utf-8")
    walk = text.split("## The Walk")[1].split("Mark each")[0]
    assert "- [ ] `referrer`" in walk
    assert "closed under live work" in text and "still read it as live" in text


def test_rule2_a_body_only_referrer_still_owes(tmp_path, capsys):
    root = _seed_plans(tmp_path, _plan("referrer", body="Waits on target first."))
    _close_target(root)
    rc, out = _run_staged(root, capsys)
    assert rc == 1 and "`target`" in out and "`referrer`" in out


def test_rule2_no_live_referrer_owes_nothing(tmp_path, capsys):
    root = _seed_plans(tmp_path, _plan("referrer", body="Unrelated."))
    _close_target(root)
    rc, out = _run_staged(root, capsys)
    assert rc == 0 and "- none" in out


def test_rule2_the_link_removed_in_the_same_commit_owes_nothing(tmp_path, capsys):
    root = _seed_plans(tmp_path, _plan("referrer", refs=("target",)))
    _close_target(root)
    write(root, "things/referrer.md", _plan("referrer", body="Its link walked away."))
    rc, out = _run_staged(root, capsys)
    assert rc == 0 and "- none" in out


def test_rule2_a_referrer_closing_in_the_same_commit_is_not_live(tmp_path, capsys):
    root = _seed_plans(tmp_path, _plan("referrer", refs=("target",)))
    _close_target(root)
    _edit(root, "things/referrer.md", "status: in-progress", "status: completed")
    rc, out = _run_staged(root, capsys)
    assert rc == 0 and "- none" in out


def test_rule2_a_decision_superseded_under_a_live_citer_is_owed(tmp_path, capsys):
    root = tmp_path / "dom"
    (root / "things").mkdir(parents=True)
    _sync_git(root, "init", "-q")
    write(root, "things/ruling.md", thing_text(
        "id: ruling\ntype: decision\nstatus: made\ncreated: 2026-08-01",
        "# Ruling\n\nDo it this way.\n"))
    write(root, "things/citer.md", _plan("citer", refs=("ruling",)))
    _sync_git(root, "add", "-A")
    _sync_git(root, "commit", "-q", "-m", "seed")
    _edit(root, "things/ruling.md", "status: made", "status: superseded")
    rc, out = _run_staged(root, capsys)
    assert rc == 1 and "`ruling`" in out and "`citer`" in out


def test_rule2_an_insight_dismissed_under_a_live_referrer_is_owed(tmp_path, capsys):
    root = _seed_surface(tmp_path)
    _dispose(root, "things/surface.md", "status: active", "status: dismissed")
    rc, out = _run_staged(root, capsys)
    assert rc == 1 and "`surface`" in out and "closed under live work" in out


def test_rule2_a_thing_referenced_only_by_finished_things_is_not_owed(tmp_path, capsys):
    root = _seed_plans(tmp_path, _plan("referrer", status="completed", refs=("target",)))
    _close_target(root)
    rc, out = _run_staged(root, capsys)
    assert rc == 0 and "- none" in out


def test_rule2_unattended_still_owes_and_is_told_to_raise_and_file(tmp_path, capsys, monkeypatch):
    root = _seed_plans(tmp_path, _plan("referrer", refs=("target",)))
    _close_target(root)
    monkeypatch.setenv("MDLLM_UNATTENDED", "1")
    rc, out = _run_staged(root, capsys)
    assert rc == 1 and "`target`" in out
    assert "Unattended run" in out and "apply nothing" in out
    assert "Walk it now" not in out


def test_an_unattended_rewrite_of_a_fan_in_plan_owes_nothing(tmp_path, capsys, monkeypatch):
    # Acceptance 4: the daily self-cue shape — an intake plan many things
    # point at, its body rewritten by an unattended run, still live.
    root = _seed(tmp_path)
    p = root / "things" / "spine.md"
    p.write_text(p.read_text(encoding="utf-8").replace("type: note", "type: plan")
                 .replace("status: active", "status: in-progress")
                 + "\nToday's intake: three rows.\n", encoding="utf-8")
    _sync_git(root, "add", "-A")
    _sync_git(root, "commit", "-q", "-m", "an intake plan")
    _edit(root, "things/spine.md", "Today's intake: three rows.", "Today's intake: five rows.")
    monkeypatch.setenv("MDLLM_UNATTENDED", "1")
    rc, out = _run_staged(root, capsys)
    assert rc == 0 and "- none" in out
