"""A commit pin must be in the repository's history, not only on this disk.

The real mistakes this replays (decf609c, 2026-12-16; d9a3655a, 2026-12-19):
a cue was raised in a build worktree and pinned `raised_at` to the commit it
rode on; the branch was then rebased onto main, so the published commit had a
new id. The old object stayed in that clone's object store, every local
`validate` passed, and CI — a fresh clone — failed all the pins. Six ordinary
commits were made on top while the pins named nothing anyone else could see.

The good cases it must let through: a pin in history; a pin brought in by a
merge being concluded; a pin held by another branch or a remote-tracking
branch (fragile, so said, never refused); a rebase in progress (cannot
decide); a shallow clone (cannot see).
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from markdownllm.model import SEV_ERROR, SEV_WARNING, scan  # noqa: E402
from markdownllm.repository_view import RepositoryView  # noqa: E402
from markdownllm.structural_pins import structural_pin_findings  # noqa: E402
from markdownllm.validation import validate_corpus  # noqa: E402

pytestmark = pytest.mark.gitfs


def _git(root: Path, *args: str, check: bool = True) -> str:
    env = dict(os.environ)
    env.update({
        "GIT_AUTHOR_NAME": "pin-history-tests",
        "GIT_COMMITTER_NAME": "pin-history-tests",
        "GIT_AUTHOR_EMAIL": "pin-history-tests@local",
        "GIT_COMMITTER_EMAIL": "pin-history-tests@local",
        "GIT_CONFIG_NOSYSTEM": "1",
    })
    return subprocess.run(["git", *args], cwd=root, check=check,
                          capture_output=True, text=True,
                          env=env).stdout.strip()


def _write(root: Path, relative: str, text: str) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="")


def _commit(root: Path, relative: str, text: str, message: str) -> str:
    _write(root, relative, text)
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", message)
    return _git(root, "rev-parse", "HEAD")


def _cue(raised_at: str, cue_id: str = "cue-glossary-2026-12-16") -> str:
    # The shape of the real cue decf609c re-pinned, trimmed to what the floor
    # reads: a terminal cue whose `raised_at` names the commit it rode on.
    return (
        "---\n"
        f"id: {cue_id}\n"
        "type: cue\n"
        "status: answered\n"
        "version: 1.0\n"
        "created: 2026-12-16\n"
        "subject: glossary\n"
        f"raised_at: {raised_at}\n"
        "verdict: inflection\n"
        "verdict_reason: \"Insight row's exit rule widened.\"\n"
        "---\n\n"
        "## The Change\nRaised by the floor at the commit boundary.\n"
    )


def _glossary() -> str:
    return ("---\nid: glossary\ntype: guide\nstatus: draft\n"
            "created: 2026-12-01\n---\n\n# Glossary\n")


def _main(root: Path) -> str:
    root.mkdir(parents=True, exist_ok=True)
    _git(root, "init", "-q", "-b", "main")
    return _commit(root, "things/glossary.md", _glossary(), "glossary")


def _rebased_away(root: Path) -> tuple[str, str]:
    """Replay the incident: build on a branch, main moves, rebase the branch.

    Returns (the pre-rebase id, the id the same change has in history).
    """
    _main(root)
    _git(root, "checkout", "-q", "-b", "build")
    old = _commit(root, "things/glossary.md",
                  _glossary() + "\nSkill extraction.\n", "skill extraction")
    _git(root, "checkout", "-q", "main")
    _commit(root, "README.md", "main moved\n", "main moved meanwhile")
    _git(root, "checkout", "-q", "build")
    _git(root, "rebase", "-q", "main")
    new = _git(root, "rev-parse", "HEAD")
    assert new != old
    # The old object is still on this disk — the whole of the trap.
    assert _git(root, "cat-file", "-t", old) == "commit"
    return old, new


def _findings(root: Path, view: RepositoryView | None = None):
    corpus, _ = scan(root, view)
    return structural_pin_findings(root, corpus)


def _sev(findings, severity):
    return [f for f in findings if f.severity == severity]


# ------------------------------------------------------- the real mistakes


def test_a_pin_to_a_rebased_away_commit_is_refused(tmp_path: Path) -> None:
    root = tmp_path / "framework"
    old, new = _rebased_away(root)
    _write(root, "things/cues/cue-glossary-2026-12-16.md", _cue(old))

    errors = _sev(_findings(root), SEV_ERROR)
    assert len(errors) == 1
    message = errors[0].message
    assert errors[0].thing == "cue-glossary-2026-12-16"
    assert "`raised_at`" in message and old in message
    assert "no branch or tag holds" in message
    # The way out arrives with the refusal: the same change, found in history.
    assert new in message


def test_the_refusal_reaches_the_pass_the_pre_commit_leg_runs(tmp_path: Path) -> None:
    root = tmp_path / "framework"
    old, _ = _rebased_away(root)
    _write(root, "things/cues/cue-glossary-2026-12-16.md", _cue(old))
    _, findings = validate_corpus(root)
    assert any(f.severity == SEV_ERROR and "no branch or tag holds" in f.message
               for f in findings)


def test_the_pin_as_published_passes(tmp_path: Path) -> None:
    # decf609c's own repair: the same cue re-pinned to the commit in history.
    root = tmp_path / "framework"
    _, new = _rebased_away(root)
    _write(root, "things/cues/cue-glossary-2026-12-16.md", _cue(new))
    assert _findings(root) == []


def test_an_amended_commit_left_behind_is_refused(tmp_path: Path) -> None:
    root = tmp_path / "framework"
    _main(root)
    old = _commit(root, "things/note.md", _glossary().replace("glossary", "note"),
                  "a note")
    _git(root, "commit", "-q", "--amend", "-m", "a note, reworded")
    _write(root, "things/cues/cue-glossary-2026-12-16.md", _cue(old))
    errors = _sev(_findings(root), SEV_ERROR)
    assert len(errors) == 1 and old in errors[0].message


def test_a_short_pin_is_judged_by_the_commit_it_names(tmp_path: Path) -> None:
    root = tmp_path / "framework"
    old, _ = _rebased_away(root)
    _write(root, "things/cues/cue-glossary-2026-12-16.md", _cue(old[:7]))
    assert len(_sev(_findings(root), SEV_ERROR)) == 1


def test_informed_by_pins_are_held_to_history(
    tmp_path: Path,
) -> None:
    root = tmp_path / "framework"
    old, _ = _rebased_away(root)
    _write(root, "things/d.md", (
        "---\nid: d\ntype: decision\nstatus: made\ncreated: 2026-12-16\n"
        f"informed_by:\n  - id: glossary\n    commit: {old}\n---\n\n# D\n"))
    errors = _sev(_findings(root), SEV_ERROR)
    assert [e.thing for e in errors] == ["d"]
    assert "`informed_by[0].commit`" in errors[0].message


def test_definition_commit_is_held_to_history_and_reported_once(
    tmp_path: Path,
) -> None:
    root = tmp_path / "framework"
    old, _ = _rebased_away(root)
    _write(root, "things/run.md", (
        "---\nid: run\ntype: workflow-run\nstatus: active\ncreated: 2026-12-16\n"
        f"definition: glossary\ndefinition_commit: {old}\n---\n\n# Run\n"))
    errors = [f for f in _findings(root) if f.severity == SEV_ERROR]
    assert len(errors) == 1 and "`definition_commit`" in errors[0].message


# ------------------------------------------- what it must let through or say


def test_a_pin_held_by_another_branch_is_said_not_refused(tmp_path: Path) -> None:
    # An unmerged branch: the tool cannot know whether it will be merged.
    root = tmp_path / "framework"
    _main(root)
    _git(root, "checkout", "-q", "-b", "side")
    side = _commit(root, "side.txt", "side\n", "side work")
    _git(root, "checkout", "-q", "main")
    _write(root, "things/cues/cue-glossary-2026-12-16.md", _cue(side))

    findings = _findings(root)
    assert _sev(findings, SEV_ERROR) == []
    warnings = _sev(findings, SEV_WARNING)
    assert len(warnings) == 1 and "refs/heads/side" in warnings[0].message


def test_a_pin_held_only_by_a_remote_tracking_branch_is_said(tmp_path: Path) -> None:
    root = tmp_path / "framework"
    _main(root)
    _git(root, "checkout", "-q", "-b", "side")
    side = _commit(root, "side.txt", "side\n", "side work")
    _git(root, "update-ref", "refs/remotes/origin/side", side)
    _git(root, "checkout", "-q", "main")
    _git(root, "branch", "-q", "-D", "side")
    _write(root, "things/cues/cue-glossary-2026-12-16.md", _cue(side))

    findings = _findings(root)
    assert _sev(findings, SEV_ERROR) == []
    assert "refs/remotes/origin/side" in _sev(findings, SEV_WARNING)[0].message


def test_a_pin_brought_in_by_a_merge_being_concluded_passes(tmp_path: Path) -> None:
    root = tmp_path / "framework"
    _main(root)
    _git(root, "checkout", "-q", "-b", "side")
    side = _commit(root, "side.txt", "side\n", "side work")
    _git(root, "checkout", "-q", "main")
    _commit(root, "main.txt", "main\n", "main work")
    _git(root, "merge", "-q", "--no-commit", "--no-ff", "side")
    _git(root, "branch", "-q", "-D", "side")  # MERGE_HEAD is now the only holder
    _write(root, "things/cues/cue-glossary-2026-12-16.md", _cue(side))
    assert _findings(root) == []


def test_a_rebase_in_progress_says_it_cannot_decide(tmp_path: Path) -> None:
    root = tmp_path / "framework"
    old, _ = _rebased_away(root)
    _write(root, "things/cues/cue-glossary-2026-12-16.md", _cue(old))
    git_dir = Path(_git(root, "rev-parse", "--absolute-git-dir"))
    (git_dir / "rebase-merge").mkdir()
    try:
        findings = _findings(root)
    finally:
        (git_dir / "rebase-merge").rmdir()
    assert _sev(findings, SEV_ERROR) == []
    assert any("being rewritten" in f.message for f in _sev(findings, SEV_WARNING))


def test_a_shallow_clone_does_not_refuse(tmp_path: Path) -> None:
    source = tmp_path / "source"
    _main(source)
    for i in range(3):
        _commit(source, f"f{i}.txt", f"{i}\n", f"commit {i}")
    deep = _git(source, "rev-parse", "HEAD~2")
    _commit(source, "things/cues/cue-glossary-2026-12-16.md", _cue(deep), "cue")
    clone = tmp_path / "clone"
    subprocess.run(["git", "clone", "-q", "--depth", "1",
                    f"file://{source.as_posix()}", str(clone)], check=True)
    assert _sev(_findings(clone), SEV_ERROR) == []


def test_a_commit_view_is_judged_by_its_own_history(tmp_path: Path) -> None:
    # Validating an older commit: its pins stand on that commit's history,
    # whatever HEAD has become since.
    root = tmp_path / "framework"
    _main(root)
    _git(root, "checkout", "-q", "-b", "old")
    pinned = _commit(root, "a.txt", "a\n", "pinned work")
    at = _commit(root, "things/cues/cue-glossary-2026-12-16.md", _cue(pinned),
                 "cue")
    _git(root, "checkout", "-q", "main")
    findings = _findings(root, RepositoryView.commit(root, at))
    assert _sev(findings, SEV_ERROR) == []


# ------------------------------------------- found by the attack, repaired


def test_a_replace_ref_does_not_make_a_good_pin_fail(tmp_path: Path) -> None:
    # Replace refs are not fetched by default: other clones see the history
    # without them, so the check must too.
    root = tmp_path / "framework"
    x = _main(root)
    _commit(root, "y.txt", "y\n", "y")
    _git(root, "replace", "--graft", "HEAD")
    _write(root, "things/cues/cue-glossary-2026-12-16.md", _cue(x))
    assert _sev(_findings(root), SEV_ERROR) == []


def test_a_pushed_branch_rebased_since_is_refused(tmp_path: Path) -> None:
    # The incident with one more step: the build branch had been pushed, so
    # its pre-rebase copy is still held by the remote-tracking branch.
    root = tmp_path / "framework"
    old, new = _rebased_away(root)
    _git(root, "update-ref", "refs/remotes/origin/build", old)
    _write(root, "things/cues/cue-glossary-2026-12-16.md", _cue(old))
    errors = _sev(_findings(root), SEV_ERROR)
    assert len(errors) == 1
    assert "rewritten" in errors[0].message and new in errors[0].message


def test_a_commit_that_only_shares_a_subject_is_not_offered(tmp_path: Path) -> None:
    root = tmp_path / "framework"
    _main(root)
    _git(root, "checkout", "-q", "-b", "b")
    old = _commit(root, "a.txt", "one thing\n", "wip")
    _git(root, "checkout", "-q", "main")
    _git(root, "branch", "-q", "-D", "b")
    unrelated = _commit(root, "b.txt", "another thing\n", "wip")
    _write(root, "things/cues/cue-glossary-2026-12-16.md", _cue(old))
    errors = _sev(_findings(root), SEV_ERROR)
    assert len(errors) == 1 and unrelated not in errors[0].message


def test_a_reworded_amend_is_still_found_as_the_same_change(tmp_path: Path) -> None:
    root = tmp_path / "framework"
    _main(root)
    old = _commit(root, "a.txt", "a\n", "first wording")
    _git(root, "commit", "-q", "--amend", "-m", "second wording")
    new = _git(root, "rev-parse", "HEAD")
    _write(root, "things/cues/cue-glossary-2026-12-16.md", _cue(old))
    assert new in _sev(_findings(root), SEV_ERROR)[0].message


def test_a_rebase_in_progress_is_quiet_about_pins_in_history(tmp_path: Path) -> None:
    root = tmp_path / "framework"
    _, new = _rebased_away(root)
    _write(root, "things/cues/cue-glossary-2026-12-16.md", _cue(new))
    git_dir = Path(_git(root, "rev-parse", "--absolute-git-dir"))
    (git_dir / "rebase-merge").mkdir()
    try:
        assert _findings(root) == []
    finally:
        (git_dir / "rebase-merge").rmdir()


def test_the_error_names_no_cause_it_cannot_see(tmp_path: Path) -> None:
    root = tmp_path / "framework"
    _main(root)
    _write(root, "x.txt", "stashed\n")
    _git(root, "add", "x.txt")
    _git(root, "stash", "-q")
    stashed = _git(root, "rev-parse", "stash@{0}")
    _write(root, "things/cues/cue-glossary-2026-12-16.md", _cue(stashed))
    message = _sev(_findings(root), SEV_ERROR)[0].message
    assert "rebase" not in message and "amend" not in message
