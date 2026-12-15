"""`index rebuild` and the commit-time drift check read the same corpus.

Pilot 2026-12-15: a workspace held another agent's UNTRACKED thing under
things/. The commit-time check compares the derived indexes against the
staged tree (which cannot contain the untracked file); `index rebuild` walked
the working tree and counted it. Rebuild -> commit -> drift, forever, until an
untracked file that belongs to someone else was committed or deleted.

The drift finding now names `index rebuild --staged` when the check read the
staged tree: that rebuild reads the same candidate and stages the indexes, so
it cannot count an untracked file. The plain worktree rebuild keeps counting
new files (write, rebuild, `git add -A` is the everyday flow) but says when it
counted untracked ones. Untracked files are never required to be committed or
removed.
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from markdownllm.coherence import coherence_findings  # noqa: E402
from markdownllm.indexes import INDEX_FILES, rebuild_indexes  # noqa: E402
from markdownllm.model import SEV_ERROR  # noqa: E402
from markdownllm.repository_view import RepositoryView  # noqa: E402

SIGNALS = list(INDEX_FILES)
MDLLM = Path(__file__).resolve().parents[1] / "mdllm.py"


def _git(root: Path, *args: str) -> None:
    env = os.environ.copy()
    env.update({"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
                "GIT_COMMITTER_NAME": "t",
                "GIT_COMMITTER_EMAIL": "t@example.invalid"})
    subprocess.run(["git", *args], cwd=root, check=True,
                   capture_output=True, env=env)


def _note(note_id: str, tag: str) -> str:
    return (f"---\nid: {note_id}\ntype: note\nstatus: in-progress\n"
            f"created: 2026-12-15\ntags: [{tag}]\n---\n\n# {note_id}\n")


def _errors(root: Path, view: RepositoryView) -> list:
    return [f for f in coherence_findings(root, 15, view)
            if f.severity == SEV_ERROR]


def _repo(tmp_path: Path) -> Path:
    root = tmp_path / "domain"
    (root / "things").mkdir(parents=True)
    _git(root, "init", "-q")
    (root / "things" / "a.md").write_text(_note("a", "one"), encoding="utf-8")
    rebuild_indexes(root, SIGNALS)
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "base")
    return root


def _untracked_and_staged(root: Path) -> None:
    # Someone else's draft: never staged, never ours to commit or delete.
    (root / "things" / "theirs.md").write_text(
        _note("theirs", "zzz-theirs"), encoding="utf-8")
    # Our change: a new tracked thing, staged.
    (root / "things" / "b.md").write_text(_note("b", "two"), encoding="utf-8")
    _git(root, "add", "things/b.md")


def test_worktree_rebuild_is_the_pilot_loop_and_the_hint_escapes_it(tmp_path):
    root = _repo(tmp_path)
    _untracked_and_staged(root)
    rebuild_indexes(root, SIGNALS)
    _git(root, "add", "things/_index")
    drift = _errors(root, RepositoryView.index(root))
    assert drift, "premise: worktree rebuild counted the untracked file"
    assert all("rebuild --staged" in f.message for f in drift)


def test_staged_rebuild_ignores_an_untracked_thing_and_converges(tmp_path):
    root = _repo(tmp_path)
    _untracked_and_staged(root)

    rebuild_indexes(root, SIGNALS, staged=True)

    assert not _errors(root, RepositoryView.index(root))
    assert (root / "things" / "theirs.md").exists()
    for fname in INDEX_FILES.values():
        assert "zzz-theirs" not in (root / "things" / "_index"
                                    / fname).read_text(encoding="utf-8")


def test_worktree_view_drift_keeps_the_plain_hint(tmp_path):
    root = _repo(tmp_path)
    (root / "things" / "b.md").write_text(_note("b", "two"), encoding="utf-8")
    drift = _errors(root, RepositoryView.worktree(root))
    assert drift and all("--staged" not in f.message for f in drift)


def test_plain_rebuild_says_when_it_counted_untracked_things(tmp_path):
    root = _repo(tmp_path)
    _untracked_and_staged(root)
    out = subprocess.run(
        [sys.executable, str(MDLLM), "index", str(root), "rebuild"],
        capture_output=True, text=True, encoding="utf-8", errors="replace")
    assert out.returncode == 0, out.stdout + out.stderr
    assert "untracked thing file(s) were counted" in out.stdout
    assert "things/theirs.md" in out.stdout
    assert "rebuild --staged" in out.stdout
