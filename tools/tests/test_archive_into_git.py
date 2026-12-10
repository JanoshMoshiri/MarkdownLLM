"""archive-into-git — a finished thing no live thing references leaves the
tree in an `archive:` commit with a staged register row; git holds it.

Phase 1 (register and floor): a reference to an archived id is Info, an
unknown id is still an Error, every register row is checked (absent now,
finished, present at its pin), and triggers, cascade, the reckoning, watch
and the vault map read an archived id as finished at its last status.

Run: python -m pytest tools/tests/test_archive_into_git.py -q
"""

from __future__ import annotations

import argparse
import datetime as dt
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from corpus_harness import thing_text, write  # noqa: E402
from markdownllm.model import (  # noqa: E402
    ARCHIVE_REGISTER, ArchivedThing, parse_archive_register,
    render_archive_register, scan)
from markdownllm.validation import validate_corpus  # noqa: E402

for _key in ("GIT_AUTHOR_NAME", "GIT_COMMITTER_NAME"):
    os.environ.setdefault(_key, "archive-tests")
for _key in ("GIT_AUTHOR_EMAIL", "GIT_COMMITTER_EMAIL"):
    os.environ.setdefault(_key, "archive-tests@local")


def _git(root: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=root, check=True,
                          capture_output=True, text=True).stdout.strip()


def _commit(root: Path, msg: str) -> str:
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", msg)
    return _git(root, "rev-parse", "HEAD")


def _repo(tmp_path: Path) -> Path:
    root = tmp_path / "dom"
    (root / "things").mkdir(parents=True)
    _git(root, "init", "-q")
    write(root, "things/done-cue.md", thing_text(
        "id: done-cue\ntype: cue\nstatus: answered\ncreated: 2026-11-01\n"
        "verdict: not-inflection\nsubject: live-plan"))
    write(root, "things/old-note.md", thing_text(
        "id: old-note\ntype: plan\nstatus: completed\ncreated: 2026-10-01\n"
        "linked_things:\n  - id: done-cue\n    relation: references"))
    write(root, "things/live-plan.md", thing_text(
        "id: live-plan\ntype: plan\nstatus: in-progress\ncreated: 2026-11-01"))
    _commit(root, "seed")
    return root


def _archive_by_hand(root: Path, *ids: str, status: str = "answered",
                     typ: str = "cue") -> str:
    """What `mdllm archive --apply` does, spelled out: pin HEAD, remove the
    files, write the rows. Phase 1 tests the floor independently of the tool."""
    head = _git(root, "rev-parse", "HEAD")
    rows = []
    for thing_id in ids:
        rel = f"things/{thing_id}.md"
        (root / rel).unlink()
        rows.append(ArchivedThing(thing_id, typ, status, rel, head, "2026-12-10"))
    (root / ARCHIVE_REGISTER).write_text(render_archive_register(rows),
                                         encoding="utf-8")
    return head


def _findings(root: Path, severity: str | None = None) -> list[str]:
    _, findings = validate_corpus(root)
    return [f"{f.thing}: {f.message}" for f in findings
            if severity is None or f.severity == severity]


# ------------------------------------------------------------- the register

def test_register_round_trips_and_is_not_a_thing(tmp_path):
    root = _repo(tmp_path)
    head = _archive_by_hand(root, "done-cue")
    corpus, findings = scan(root)
    assert not [f for f in findings if f.severity == "Error"]
    assert set(corpus.archived) == {"done-cue"}
    row = corpus.archived["done-cue"]
    assert (row.status, row.archived_from, row.path) == ("answered", head,
                                                         "things/done-cue.md")
    assert "done-cue" not in corpus.by_id()
    assert corpus.by_id_with_archived()["done-cue"].meta["status"] == "answered"
    text = (root / ARCHIVE_REGISTER).read_text(encoding="utf-8")
    assert text.count("\n  - {") == 1  # one flow-mapping line per row


def test_register_shape_errors_are_loud():
    rows, findings = parse_archive_register(
        "archived:\n"
        "  - {id: a, type: cue, status: answered, path: things/a.md, "
        "archived_from: abc123, archived: 2026-12-10}\n"
        "  - {id: b, type: cue, status: answered, path: specs/b.md, "
        f"archived_from: {'a' * 40}, archived: 2026-12-10}}\n"
        "  - {id: c, type: cue, status: answered, path: things/c.md, "
        f"archived_from: {'a' * 40}, archived: 2026-12-10}}\n"
        "  - {id: c, type: cue, status: answered, path: things/c.md, "
        f"archived_from: {'b' * 40}, archived: 2026-12-10}}\n")
    messages = " | ".join(f.message for f in findings)
    assert set(rows) == {"c"}
    assert "never typed" in messages           # a short pin
    assert "things/" in messages               # outside things/
    assert "archived twice" in messages        # a doubled id (a union merge)


# ------------------------------------------------------------ the floor

def test_reference_to_archived_id_is_info_and_unknown_stays_error(tmp_path):
    root = _repo(tmp_path)
    _archive_by_hand(root, "done-cue")
    errors = _findings(root, "Error")
    assert errors == [], errors
    infos = _findings(root, "Info")
    assert any("references archived `done-cue`" in m for m in infos), infos

    write(root, "things/stray.md", thing_text(
        "id: stray\ntype: plan\nstatus: completed\ncreated: 2026-10-01\n"
        "dependencies: [never-existed]"))
    errors = _findings(root, "Error")
    assert any("unknown id `never-existed`" in m for m in errors), errors


def test_row_for_a_live_id_is_an_error(tmp_path):
    root = _repo(tmp_path)
    head = _git(root, "rev-parse", "HEAD")
    (root / ARCHIVE_REGISTER).write_text(render_archive_register([
        ArchivedThing("done-cue", "cue", "answered", "things/done-cue.md",
                      head, "2026-12-10")]), encoding="utf-8")
    errors = _findings(root, "Error")
    assert any("restore left half done" in m for m in errors), errors


def test_row_at_a_non_terminal_status_is_an_error(tmp_path):
    root = _repo(tmp_path)
    _archive_by_hand(root, "live-plan", status="in-progress", typ="plan")
    errors = _findings(root, "Error")
    assert any("not terminal" in m for m in errors), errors


def test_row_whose_pin_lacks_the_file_is_an_error(tmp_path):
    root = _repo(tmp_path)
    first = _git(root, "rev-parse", "HEAD")
    write(root, "things/late.md", thing_text(
        "id: late\ntype: cue\nstatus: answered\ncreated: 2026-11-01\n"
        "verdict: not-inflection\nsubject: live-plan"))
    _commit(root, "late")
    (root / "things/late.md").unlink()
    (root / ARCHIVE_REGISTER).write_text(render_archive_register([
        ArchivedThing("late", "cue", "answered", "things/late.md", first,
                      "2026-12-10")]), encoding="utf-8")
    errors = _findings(root, "Error")
    assert any("has no such file" in m for m in errors), errors


def test_row_whose_pin_names_no_commit_is_an_error(tmp_path):
    root = _repo(tmp_path)
    (root / "things/done-cue.md").unlink()
    (root / ARCHIVE_REGISTER).write_text(render_archive_register([
        ArchivedThing("done-cue", "cue", "answered", "things/done-cue.md",
                      "f" * 40, "2026-12-10")]), encoding="utf-8")
    errors = _findings(root, "Error")
    assert any("resolves to no commit" in m for m in errors), errors


# ----------------------------------------- archived reads as finished

def test_triggers_read_archived_as_terminal_at_last_status(tmp_path):
    from markdownllm.triggers import TriggerOutcome, evaluate_typed
    root = _repo(tmp_path)
    write(root, "things/waiter.md", thing_text(
        "id: waiter\ntype: plan\nstatus: in-progress\ncreated: 2026-11-01\n"
        "triggers:\n  - type: dependency\n    on: status_changed_to\n"
        "    watch: [old-note]\n    value: completed\n    action: start"))
    _commit(root, "waiter")
    _archive_by_hand(root, "old-note", status="completed", typ="plan")
    results = [r for r in evaluate_typed(root).results if r.thing_id == "waiter"]
    assert [r.outcome for r in results] == [TriggerOutcome.FIRED], results


def test_cascade_counts_an_archived_prerequisite_as_met(tmp_path, capsys):
    from markdownllm.cascade import cmd_cascade
    root = _repo(tmp_path)
    write(root, "things/step-a.md", thing_text(
        "id: step-a\ntype: plan\nstatus: completed\ncreated: 2026-11-01"))
    write(root, "things/next.md", thing_text(
        "id: next\ntype: plan\nstatus: not-started\ncreated: 2026-11-01\n"
        "dependencies: [old-note, step-a]"))
    _commit(root, "steps")
    _archive_by_hand(root, "old-note", status="completed", typ="plan")
    assert cmd_cascade(argparse.Namespace(path=str(root), id="step-a")) == 0
    out = capsys.readouterr().out
    assert "all 2 prerequisite(s) now terminal" in out, out


def test_reckoning_resolves_archived_promotions_and_parties(tmp_path):
    from markdownllm.reckon import keep, reckon_report
    root = _repo(tmp_path)
    write(root, "things/lesson.md", thing_text(
        "id: lesson\ntype: insight\nstatus: active\ncreated: 2026-11-01\n"
        "promoted_to: old-note"))
    write(root, "things/side-a.md", thing_text(
        "id: side-a\ntype: plan\nstatus: cancelled\ncreated: 2026-11-01"))
    write(root, "things/tension.md", thing_text(
        "id: tension\ntype: conflict\nstatus: open\ncreated: 2026-11-01\n"
        "parties: [side-a, old-note]"))
    _commit(root, "attention")
    _archive_by_hand(root, "old-note", status="completed", typ="plan")
    corpus, _ = scan(root)
    rep = reckon_report(root, corpus, today=dt.date(2026, 12, 10), triggers=False)
    mech = {it.thing_id: it.proposal for it in rep["bands"]["mechanical"]}
    assert mech.get("lesson") == "promote", mech
    assert mech.get("tension") == "resolve: dismissed", mech
    try:
        keep(root, corpus, "old-note", "still needed")
    except ValueError as exc:
        assert "archive --restore old-note" in str(exc)
    else:  # pragma: no cover
        raise AssertionError("a hold on an archived id must be refused")


def test_watch_reports_an_archived_departure_without_ringing():
    from markdownllm.watch import _Gone
    plain = _Gone(thing_id="t", was="review")
    archived = _Gone(thing_id="t", was="review", archived_at="a" * 40)
    assert plain.line().startswith("GONE:")
    assert archived.line().startswith("ARCHIVED:")
    assert "nothing to stop" in archived.line()


def test_vault_map_links_an_archived_id_as_archived():
    from markdownllm.vault_map import DomainMap, Resolver
    dm = DomainMap(name="dom", root=Path("."))
    dm.archived = {"gone": ("answered", "a" * 40)}
    shown, ok = Resolver([dm]).link("gone", "dom")
    assert ok and "archived" in shown
    shown, ok = Resolver([dm]).link("never", "dom")
    assert not ok
