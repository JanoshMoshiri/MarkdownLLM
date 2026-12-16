"""A retired skill leaves the workspace into git like any finished record.

`mdllm archive --apply --id <name>` removes a whole `skills/<name>/` folder
whose `status` is `deprecated`, records a register row naming the folder's
SKILL.md and the pin, and `--restore <name>` brings the folder back. What
blocks it is a live use — a stage of a live workflow — never history
(`skills_used`, a retired workflow's stage); after it, history reads as an
Info that points at git.

Run: python -m pytest tools/tests/test_archive_skill.py -q
"""

from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from corpus_harness import _git_commit, _git_repo, thing_text, write  # noqa: E402
from markdownllm import skills as sk  # noqa: E402
from markdownllm.archive import cmd_archive  # noqa: E402
from markdownllm.model import ARCHIVE_REGISTER, scan  # noqa: E402
from markdownllm.validation import validate_corpus  # noqa: E402

for _key in ("GIT_AUTHOR_NAME", "GIT_COMMITTER_NAME"):
    os.environ.setdefault(_key, "archive-skill-tests")
for _key in ("GIT_AUTHOR_EMAIL", "GIT_COMMITTER_EMAIL"):
    os.environ.setdefault(_key, "archive-skill-tests@local")

DESC = ("Log a defect found in the software as a bug record. Use when a test "
        "or a user report shows the system doing something it should not.")
REFERENCE = "# Form\n\nThe fields a bug record carries.\n"


def _git(root: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=root, check=True,
                          capture_output=True, text=True).stdout.strip()


def _skill(root: Path, name: str = "log-a-bug", status: str = "deprecated",
           desc: str = DESC) -> None:
    meta = {"name": name, "description": desc, "status": status}
    write(root, f"skills/{name}/SKILL.md",
          thing_text(yaml.safe_dump(meta, sort_keys=False),
                     body="# Log a bug\n\n1. Write it up.\n"))
    write(root, f"skills/{name}/references/form.md", REFERENCE)
    write(root, f"skills/{name}/scripts/check.sh", "echo ok\n")


def _workflow(root: Path, wid: str, status: str, skill: str = "log-a-bug") -> None:
    meta = {"id": wid, "type": "workflow-definition", "status": status,
            "created": "2026-12-01",
            "stages": [{"id": "triage", "to": ["fixed"], "skill": skill},
                       {"id": "fixed", "to": []}]}
    write(root, f"things/{wid}.md",
          thing_text(yaml.safe_dump(meta, sort_keys=False)))


def _history(root: Path, tid: str, status: str, skill: str = "log-a-bug") -> None:
    write(root, f"things/{tid}.md", thing_text(
        f"id: {tid}\ntype: plan\nstatus: {status}\ncreated: 2026-11-01\n"
        f"skills_used: [{skill}]"))


def _repo(tmp_path: Path) -> Path:
    root = tmp_path / "ws"
    root.mkdir()
    _git_repo(root)
    return root


def _cli(root: Path, **kw) -> int:
    ns = argparse.Namespace(path=str(root), apply=kw.get("apply", False),
                            id=kw.get("id"), restore=kw.get("restore"))
    return cmd_archive(ns)


def _findings(root: Path):
    return validate_corpus(root)[1]


def _about(findings, text: str, severity: str | None = None):
    return [f for f in findings if text in f.message
            and (severity is None or f.severity == severity)]


def test_a_deprecated_skill_is_archived_whole_into_git(tmp_path, capsys):
    root = _repo(tmp_path)
    _skill(root)
    write(root, "things/seed.md", thing_text(
        "id: seed\ntype: plan\nstatus: in-progress\ncreated: 2026-11-01"))
    _git_commit(root, "seed")
    head = _git(root, "rev-parse", "HEAD")

    assert _cli(root, apply=True, id=["log-a-bug"]) == 0
    assert not (root / "skills" / "log-a-bug").exists()  # the whole folder
    staged = _git(root, "diff", "--cached", "--name-only").splitlines()
    assert {"skills/log-a-bug/SKILL.md", "skills/log-a-bug/references/form.md",
            "skills/log-a-bug/scripts/check.sh",
            ARCHIVE_REGISTER.as_posix()} <= set(staged)

    corpus, _ = scan(root)
    row = corpus.archived["log-a-bug"]
    assert (row.type, row.status, row.path, row.archived_from) == (
        "skill", "deprecated", "skills/log-a-bug/SKILL.md", head)
    _git_commit(root, "archive: 1 retired skill into git")
    assert not [f for f in _findings(root) if f.severity == "Error"]
    # the pin still holds the folder, so it can always be read back
    assert _git(root, "show", f"{head}:skills/log-a-bug/references/form.md"
                ).replace("\r\n", "\n") == REFERENCE.strip()


def test_a_skill_that_is_not_deprecated_is_refused_with_a_plain_reason(
        tmp_path, capsys):
    root = _repo(tmp_path)
    _skill(root, status="stable")
    _git_commit(root, "seed")
    capsys.readouterr()
    assert _cli(root, apply=True, id=["log-a-bug"]) == 2
    out = capsys.readouterr().out
    assert "live skill" in out and "not `deprecated`" in out
    assert (root / "skills/log-a-bug/SKILL.md").is_file()
    assert not (root / ARCHIVE_REGISTER).exists()


def test_a_live_workflow_stage_naming_the_skill_blocks_it(tmp_path, capsys):
    root = _repo(tmp_path)
    _skill(root)
    _workflow(root, "bug-loop", "evolving")
    _git_commit(root, "seed")
    capsys.readouterr()
    assert _cli(root, apply=True, id=["log-a-bug"]) == 2
    out = capsys.readouterr().out
    assert "live workflow" in out and "bug-loop" in out
    assert (root / "skills/log-a-bug/SKILL.md").is_file()


def test_history_and_a_retired_workflow_do_not_block_it(tmp_path, capsys):
    root = _repo(tmp_path)
    _skill(root)
    _workflow(root, "old-loop", "deprecated")
    _history(root, "past-work", "completed")
    _history(root, "current-work", "in-progress")  # a live thing that used it
    _git_commit(root, "seed")
    assert _cli(root, apply=True, id=["log-a-bug"]) == 0
    assert not (root / "skills" / "log-a-bug").exists()


def test_after_archiving_history_reads_as_info_and_a_live_stage_as_error(
        tmp_path, capsys):
    root = _repo(tmp_path)
    _skill(root)
    _workflow(root, "old-loop", "deprecated")
    _history(root, "past-work", "completed")
    _history(root, "current-work", "in-progress")
    _git_commit(root, "seed")
    assert _cli(root, apply=True, id=["log-a-bug"]) == 0
    _git_commit(root, "archive: a retired skill")

    findings = _findings(root)
    named = [f for f in findings if "log-a-bug" in f.message]
    assert named, "the references to the archived skill are reported"
    # every one is an Info that points at git — never a Warning or an Error
    assert {f.severity for f in named} == {"Info"}
    used = _about(findings, "`skills_used` references archived skill", "Info")
    assert {f.thing for f in used} == {"past-work", "current-work"}
    stage = _about(findings, "stage `triage` references archived skill", "Info")
    assert [f.thing for f in stage] == ["old-loop"]
    assert all("git show" in f.message and "--restore log-a-bug" in f.message
               for f in used + stage)

    # a live workflow naming it is still an Error: restore or name another
    _workflow(root, "new-loop", "draft")
    errors = _about(_findings(root), "log-a-bug", "Error")
    assert [f.thing for f in errors] == ["new-loop"]
    assert "live workflow" in errors[0].message


def test_restore_brings_back_the_whole_folder_and_removes_the_row(
        tmp_path, capsys):
    root = _repo(tmp_path)
    _skill(root)
    _history(root, "past-work", "completed")
    _git_commit(root, "seed")
    before = {p.relative_to(root).as_posix(): p.read_bytes()
              for p in (root / "skills").rglob("*") if p.is_file()}
    assert _cli(root, apply=True, id=["log-a-bug"]) == 0
    _git_commit(root, "archive: a retired skill")
    assert not (root / "skills" / "log-a-bug").exists()

    capsys.readouterr()
    assert _cli(root, restore="log-a-bug") == 0
    assert "whole folder" in capsys.readouterr().out
    after = {p.relative_to(root).as_posix(): p.read_bytes()
             for p in (root / "skills").rglob("*") if p.is_file()}
    assert after == before  # including the references/ and scripts/ files
    assert (root / "skills/log-a-bug/references/form.md").read_text(
        encoding="utf-8").replace("\r\n", "\n") == REFERENCE
    corpus, _ = scan(root)
    assert "log-a-bug" not in corpus.archived
    _git_commit(root, "restore: log-a-bug")
    assert not [f for f in _findings(root) if f.severity in ("Error", "Warning")
                and "log-a-bug" in f.message]
    # restoring what is live is refused
    assert _cli(root, restore="log-a-bug") == 2


def test_bulk_apply_never_removes_a_skill_folder(tmp_path, capsys):
    root = _repo(tmp_path)
    _skill(root)
    _git_commit(root, "seed")
    capsys.readouterr()
    assert _cli(root) == 0
    assert "retired skill(s) ready" in capsys.readouterr().out
    assert _cli(root, apply=True) == 0
    assert "only by name" in capsys.readouterr().out
    assert (root / "skills/log-a-bug/SKILL.md").is_file()


def test_sync_prunes_the_harness_copies_it_wrote_and_archive_says_to_run_it(
        tmp_path, capsys):
    root = _repo(tmp_path)
    _skill(root, status="stable")
    sk.sync_skills(root)  # the copies are sync-owned and committed
    _git_commit(root, "seed with copies")
    _skill(root, status="deprecated")  # retired, copies still in the tree
    _git_commit(root, "retire the skill")
    capsys.readouterr()
    assert _cli(root, apply=True, id=["log-a-bug"]) == 0
    out = capsys.readouterr().out
    assert "mdllm skills sync" in out and ".claude/skills/log-a-bug/" in out
    _git_commit(root, "archive: a retired skill")

    report = sk.sync_skills(root)  # the existing orphan pruning, source gone
    assert sorted(report.removed) == [f"{d}/log-a-bug/"
                                      for d in sk.skill_copy_dirs()]
    assert not any((root / d / "log-a-bug").exists()
                   for d in sk.skill_copy_dirs())
    # a hand-made folder of that name is left alone
    write(root, ".claude/skills/log-a-bug/SKILL.md", "my own notes\n")
    assert sk.sync_skills(root).left == [".claude/skills/log-a-bug/"]
