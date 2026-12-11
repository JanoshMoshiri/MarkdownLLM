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
        "verdict: not-inflection\nverdict_reason: nothing moved\n"
        "subject: live-plan"))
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
        "verdict: not-inflection\nverdict_reason: nothing moved\n"
        "subject: live-plan"))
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


# ------------------------------------------------- Phase 2: mdllm archive

def _archive_cli(root: Path, **kw) -> int:
    from markdownllm.archive import cmd_archive
    ns = argparse.Namespace(path=str(root), apply=kw.get("apply", False),
                            id=kw.get("id"), restore=kw.get("restore"))
    return cmd_archive(ns)


def test_candidates_are_finished_and_unreferenced_by_live_work(tmp_path):
    from markdownllm.archive import candidates
    root = _repo(tmp_path)
    write(root, "things/cited.md", thing_text(
        "id: cited\ntype: decision\nstatus: made\ncreated: 2026-10-01"))
    write(root, "things/user.md", thing_text(
        "id: user\ntype: plan\nstatus: in-progress\ncreated: 2026-11-01\n"
        "linked_things:\n  - id: cited\n    relation: references"))
    write(root, "things/served.md", thing_text(
        "id: served\ntype: plan\nstatus: completed\ncreated: 2026-10-01\n"
        "exposed: true"))
    write(root, "things/armed.md", thing_text(
        "id: armed\ntype: plan\nstatus: completed\ncreated: 2026-10-01\n"
        "triggers:\n  - type: time\n    condition: \"on 2027-01-05\"\n"
        "    action: look again"))
    write(root, "spec-at-root.md", thing_text(
        "id: spec-at-root\ntype: plan\nstatus: completed\ncreated: 2026-10-01"))
    _commit(root, "more")
    corpus, _ = scan(root)
    found, held = candidates(corpus)
    ids = {c.id for c in found}
    why = {r.thing_id: r.reason for r in held}
    # finished, referenced only by a finished thing: a candidate
    assert {"done-cue", "old-note"} <= ids, ids
    assert "live-plan" not in ids and "user" not in ids  # not finished
    # a made decision is in force (RESERVED_IN_FORCE) before it is referenced
    assert "cited" not in ids and "in force" in why["cited"]
    assert "served" not in ids and "exposed" in why["served"]
    assert "armed" not in ids and "triggers" in why["armed"]
    assert "spec-at-root" not in ids  # outside things/: never archived


def test_apply_archives_stages_and_validates_clean(tmp_path, capsys):
    from markdownllm.indexes import index_drift_findings, rebuild_indexes
    root = _repo(tmp_path)
    rebuild_indexes(root, ["schema"])  # a deployed derived index
    head = _commit(root, "index")
    assert _archive_cli(root, apply=True, id=["done-cue"]) == 0
    assert not (root / "things/done-cue.md").exists()
    staged = _git(root, "diff", "--cached", "--name-status")
    assert "D\tthings/done-cue.md" in staged
    assert "A\tthings/_archive.yaml" in staged
    assert "M\tthings/_index/schema.md" in staged  # rebuilt with it
    corpus, _ = scan(root)
    assert index_drift_findings(root, corpus) == []
    corpus, _ = scan(root)
    assert corpus.archived["done-cue"].archived_from == head
    _commit(root, "archive: done-cue into git")
    assert _findings(root, "Error") == []
    # once archived, it is no longer a candidate, and a second apply says so
    assert _archive_cli(root, apply=True, id=["done-cue"]) == 2
    assert "already archived" in capsys.readouterr().out


def test_apply_refuses_non_terminal_and_live_referenced(tmp_path, capsys):
    root = _repo(tmp_path)
    write(root, "things/needed.md", thing_text(
        "id: needed\ntype: plan\nstatus: completed\ncreated: 2026-10-01"))
    write(root, "things/needer.md", thing_text(
        "id: needer\ntype: plan\nstatus: in-progress\ncreated: 2026-10-01\n"
        "dependencies: [needed]"))
    _commit(root, "needs")
    assert _archive_cli(root, apply=True, id=["live-plan"]) == 2
    assert "not a finished thing" in capsys.readouterr().out
    assert _archive_cli(root, apply=True, id=["needed"]) == 2
    assert "referenced by live `needer`" in capsys.readouterr().out
    assert (root / "things/needed.md").exists()
    assert (root / "things/live-plan.md").exists()


def test_apply_skips_a_file_with_uncommitted_changes(tmp_path, capsys):
    root = _repo(tmp_path)
    path = root / "things/done-cue.md"
    path.write_text(path.read_text(encoding="utf-8") + "\nAn unsaved line.\n",
                    encoding="utf-8")
    assert _archive_cli(root, apply=True, id=["done-cue"]) == 0
    assert "commit it first" in capsys.readouterr().out
    assert path.exists()


def test_restore_brings_the_file_back_and_removes_the_row(tmp_path):
    root = _repo(tmp_path)
    original = (root / "things/done-cue.md").read_bytes()
    assert _archive_cli(root, apply=True, id=["done-cue"]) == 0
    _commit(root, "archive: done-cue")
    assert _archive_cli(root, restore="done-cue") == 0
    assert (root / "things/done-cue.md").read_bytes() == original
    corpus, _ = scan(root)
    assert "done-cue" not in corpus.archived and "done-cue" in corpus.by_id()
    staged = _git(root, "diff", "--cached", "--name-status")
    assert "A\tthings/done-cue.md" in staged
    _commit(root, "restore: done-cue")
    assert _findings(root, "Error") == []
    assert _archive_cli(root, restore="done-cue") == 2  # live, not archived


# --------------------------------------------- Phase 3: guards and the close

def test_rates_count_an_archive_as_a_disposal(tmp_path):
    from markdownllm.reckon import rate_line, rates, reckon_report
    root = _repo(tmp_path)
    assert _archive_cli(root, apply=True, id=["done-cue", "old-note"]) == 0
    _commit(root, "archive: two finished things into git")
    corpus, _ = scan(root)
    rt = rates(root, corpus)
    assert rt["archived"] == 2 and rt["disposed"] >= 2, rt
    # the deleted files' removed lines are the archive, not surface changes
    assert rt["surface_changes"] == 0, rt
    line = rate_line(reckon_report(root, corpus, triggers=False), rt)
    assert "(2 archived)" in line, line


def test_the_digest_names_what_was_archived_since_its_baseline(tmp_path):
    from markdownllm.session import _archive_lines
    root = _repo(tmp_path)
    corpus, _ = scan(root)
    assert _archive_lines(corpus) == []  # quiet when nothing was archived
    assert _archive_cli(root, apply=True, id=["done-cue"]) == 0
    _commit(root, "archive: done-cue")
    corpus, _ = scan(root)
    lines = _archive_lines(corpus)
    assert len(lines) == 1 and "Archived since" in lines[0], lines
    assert "(1)" in lines[0] and "`done-cue`" in lines[0]


def test_the_close_archives_as_its_mechanical_band(tmp_path, capsys):
    from markdownllm.reckon import cmd_reckon, reckon_report
    root = _repo(tmp_path)
    corpus, _ = scan(root)
    mech = reckon_report(root, corpus, triggers=False)["bands"]["mechanical"]
    archive_items = [it for it in mech if it.kind == "archive"]
    assert len(archive_items) == 1
    assert set(archive_items[0].fields["archive"]) == {"done-cue", "old-note"}
    rc = cmd_reckon(argparse.Namespace(path=str(root), imports=False, apply=True,
                                       rates=False, close=True))
    out = capsys.readouterr().out
    assert rc == 0 and "applied: archive — 2 finished thing(s)" in out, out
    staged = _git(root, "diff", "--cached", "--name-status")
    assert "D\tthings/done-cue.md" in staged and "D\tthings/old-note.md" in staged
    _commit(root, "archive: 2 finished things into git")
    corpus, _ = scan(root)
    mech = reckon_report(root, corpus, triggers=False)["bands"]["mechanical"]
    assert not [it for it in mech if it.kind == "archive"]
    assert _findings(root, "Error") == []


def test_a_thing_finished_in_the_delta_in_hand_waits_for_the_next_close(tmp_path):
    """The close must not refuse a `session-end:` commit for an archive its own
    disposition makes possible: archiving pins HEAD, which does not yet hold
    the finished state — nor the settled state of a thing's last referrer."""
    from markdownllm.reckon import reckon_report
    root = _repo(tmp_path)
    assert _archive_cli(root, apply=True, id=["done-cue", "old-note"]) == 0
    _commit(root, "archive: the seed's finished things")
    write(root, "things/kept.md", thing_text(
        "id: kept\ntype: plan\nstatus: completed\ncreated: 2026-11-01"))
    _commit(root, "kept, referenced by live-plan below")
    plan = root / "things/live-plan.md"
    plan.write_text(thing_text(
        "id: live-plan\ntype: plan\nstatus: completed\ncreated: 2026-11-01\n"
        "dependencies: [kept]"), encoding="utf-8")
    corpus, _ = scan(root)
    mech = reckon_report(root, corpus, triggers=False)["bands"]["mechanical"]
    assert not [it for it in mech if it.kind == "archive"], mech
    _commit(root, "complete: live-plan")
    corpus, _ = scan(root)
    mech = reckon_report(root, corpus, triggers=False)["bands"]["mechanical"]
    items = [it for it in mech if it.kind == "archive"]
    assert items and set(items[0].fields["archive"]) == {"kept", "live-plan"}


def _candidates_out(root: Path, capsys, view: str) -> str:
    from markdownllm.touchpoints import cmd_candidates
    capsys.readouterr()
    assert cmd_candidates(argparse.Namespace(path=str(root), view=view)) == 0
    return capsys.readouterr().out


def test_candidates_stay_silent_for_a_registered_archive(tmp_path, capsys):
    root = _repo(tmp_path)
    assert _archive_cli(root, apply=True, id=["done-cue"]) == 0
    for view in ("index", "worktree"):
        assert "is deleted" not in _candidates_out(root, capsys, view)


def test_candidates_still_cue_a_deletion_with_no_register_row(tmp_path, capsys):
    root = _repo(tmp_path)
    _git(root, "rm", "-q", "things/done-cue.md")
    assert "`done-cue` is deleted" in _candidates_out(root, capsys, "index")


# ------------------------------------------------- the hold rule: in force

_SOP_TYPES = (
    "types:\n"
    "  plan:\n"
    "    statuses: [not-started, in-progress, blocked, paused, completed, cancelled]\n"
    "  sop:\n"
    "    statuses: [draft, approved-current, superseded, retired]\n"
    "    terminal_statuses: [approved-current, superseded, retired]\n")


def _in_force_repo(tmp_path: Path, in_force: str | None = None) -> Path:
    root = _repo(tmp_path)
    schema = "schema_version: 1\n" + _SOP_TYPES
    if in_force is not None:
        schema += f"    in_force: {in_force}\n"
    write(root, "_schema.yaml", schema)
    write(root, "things/sop-current.md", thing_text(
        "id: sop-current\ntype: sop\nstatus: approved-current\ncreated: 2026-10-01\n"
        "linked_things:\n  - id: form-a\n    relation: references"))
    write(root, "things/sop-old.md", thing_text(
        "id: sop-old\ntype: sop\nstatus: superseded\ncreated: 2026-09-01"))
    write(root, "things/sop-retired.md", thing_text(
        "id: sop-retired\ntype: sop\nstatus: retired\ncreated: 2026-09-01"))
    write(root, "things/form-a.md", thing_text(
        "id: form-a\ntype: plan\nstatus: completed\ncreated: 2026-10-01"))
    _commit(root, "sops")
    return root


def test_default_holds_a_terminal_status_outside_the_universal_set(tmp_path):
    from markdownllm.archive import candidates
    from markdownllm.model import is_in_force
    root = _in_force_repo(tmp_path)
    corpus, _ = scan(root)
    found, held = candidates(corpus)
    ids = {c.id for c in found}
    why = {r.thing_id: r.reason for r in held}
    # No `in_force` declared: terminal minus the universal set is in force,
    # so every domain-added settled status holds — over-holding, never loss.
    for held_id in ("sop-current", "sop-old", "sop-retired"):
        assert held_id not in ids and "in force" in why[held_id], why
    assert is_in_force("sop", "approved-current", corpus.schema)
    assert not is_in_force("sop", "draft", corpus.schema)
    # A held procedure is a live referrer: the form it cites stays.
    assert "form-a" not in ids and "sop-current" in why["form-a"]
    assert "old-note" in ids  # universal-terminal plan, unreferenced: leaves


def test_explicit_in_force_holds_only_what_it_lists(tmp_path):
    from markdownllm.archive import candidates
    root = _in_force_repo(tmp_path, in_force="[approved-current]")
    corpus, _ = scan(root)
    found, held = candidates(corpus)
    ids = {c.id for c in found}
    why = {r.thing_id: r.reason for r in held}
    assert "sop-current" not in ids and "in force" in why["sop-current"]
    assert {"sop-old", "sop-retired"} <= ids  # finished, not in force: leave
    assert "form-a" not in ids and "sop-current" in why["form-a"]
    assert not [m for m in _findings(root, "Warning") if "in_force" in m]


def test_in_force_outside_terminal_or_vocabulary_warns(tmp_path):
    from markdownllm.model import in_force_statuses_for
    root = _in_force_repo(tmp_path, in_force="[draft, approved-current, ghost]")
    warnings = [m for m in _findings(root, "Warning") if "in_force" in m]
    assert any("['ghost']" in m and "statuses" in m for m in warnings), warnings
    assert any("['draft']" in m and "terminal_statuses" in m for m in warnings), warnings
    corpus, _ = scan(root)
    assert in_force_statuses_for(corpus.schema, "sop") == {"approved-current"}


def test_register_row_in_force_under_explicit_declaration_warns(tmp_path):
    root = _in_force_repo(tmp_path, in_force="[approved-current]")
    _archive_by_hand(root, "sop-current", status="approved-current", typ="sop")
    warnings = [m for m in _findings(root, "Warning") if "in force" in m]
    assert any("sop-current" in m and "mdllm archive --restore sop-current" in m
               for m in warnings), warnings


def test_register_row_at_a_default_in_force_status_stays_quiet(tmp_path):
    root = _in_force_repo(tmp_path)
    _archive_by_hand(root, "sop-retired", status="retired", typ="sop")
    assert not [m for m in _findings(root, "Warning")
                if "in force" in m and "sop-retired" in m]


def test_reserved_in_force_is_tool_owned(tmp_path):
    """Operator ruling 2026-12-11: a decision at `made` is in force by the
    tool's reserved set; no other reserved type has an in-force reading, and
    a domain `in_force` on a reserved type is ignored with a Warning."""
    from markdownllm.archive import candidates
    from markdownllm.model import in_force_statuses_for, is_in_force
    assert in_force_statuses_for(None, "decision") == {"made"}
    for typ in ("insight", "cue", "specification", "workflow-run"):
        assert in_force_statuses_for(None, typ) == set()
    root = _repo(tmp_path)
    write(root, "_schema.yaml", "schema_version: 1\n" + _SOP_TYPES
          + "  decision:\n    in_force: []\n")
    write(root, "things/made.md", thing_text(
        "id: made\ntype: decision\nstatus: made\ncreated: 2026-10-01"))
    _commit(root, "decision")
    corpus, _ = scan(root)
    # the domain's empty declaration does not release the reserved default
    assert is_in_force(corpus.by_id()["made"], schema=corpus.schema)
    found, _ = candidates(corpus)
    assert "made" not in {c.id for c in found}
    assert {"done-cue", "old-note"} <= {c.id for c in found}
    assert any("framework-reserved" in m and "in_force" in m
               for m in _findings(root, "Warning"))


def _decision_repo(tmp_path: Path) -> Path:
    root = _repo(tmp_path)
    write(root, "things/made-alone.md", thing_text(
        "id: made-alone\ntype: decision\nstatus: made\ncreated: 2026-10-01"))
    write(root, "things/made-citer.md", thing_text(
        "id: made-citer\ntype: decision\nstatus: made\ncreated: 2026-10-01\n"
        "linked_things:\n  - id: input-plan\n    relation: references"))
    write(root, "things/input-plan.md", thing_text(
        "id: input-plan\ntype: plan\nstatus: completed\ncreated: 2026-09-01"))
    write(root, "things/replaced.md", thing_text(
        "id: replaced\ntype: decision\nstatus: superseded\ncreated: 2026-09-01"))
    _commit(root, "decisions")
    return root


def test_a_made_decision_with_no_live_referrer_is_held_in_force(tmp_path):
    from markdownllm.archive import candidates
    root = _decision_repo(tmp_path)
    corpus, _ = scan(root)
    found, held = candidates(corpus)
    why = {r.thing_id: r.reason for r in held}
    assert "made-alone" not in {c.id for c in found}
    assert "in force" in why["made-alone"] and "decision" in why["made-alone"]


def test_a_superseded_decision_still_archives(tmp_path):
    from markdownllm.archive import candidates
    root = _decision_repo(tmp_path)
    corpus, _ = scan(root)
    found, _ = candidates(corpus)
    assert "replaced" in {c.id for c in found}


def test_a_made_decision_is_a_live_referrer(tmp_path):
    from markdownllm.archive import candidates
    root = _decision_repo(tmp_path)
    corpus, _ = scan(root)
    found, held = candidates(corpus)
    why = {r.thing_id: r.reason for r in held}
    assert "input-plan" not in {c.id for c in found}
    assert "made-citer" in why["input-plan"]


def test_register_row_at_a_made_decision_warns(tmp_path):
    root = _decision_repo(tmp_path)
    _archive_by_hand(root, "made-alone", status="made", typ="decision")
    warnings = [m for m in _findings(root, "Warning") if "in force" in m]
    assert any("made-alone" in m and "reserved" in m
               and "mdllm archive --restore made-alone" in m
               for m in warnings), warnings


def test_register_row_at_a_superseded_decision_stays_quiet(tmp_path):
    root = _decision_repo(tmp_path)
    _archive_by_hand(root, "replaced", status="superseded", typ="decision")
    assert not [m for m in _findings(root, "Warning")
                if "in force" in m and "replaced" in m]
