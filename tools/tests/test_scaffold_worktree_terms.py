"""`scaffold` run from a linked worktree of the framework registers the new
workspace's name in the MAIN checkout's terms file.

It used to write `<framework checkout>/.boundary-terms` directly. In a
worktree that file is absent (it is gitignored, so `git worktree add` never
copies it), so scaffold created a worktree-local file from the template: the
new name never reached the main checkout's file, and the worktree's copy then
stood in for it. Pinned here against a synthetic framework checkout (a copy
of the sentinel and templates, its own repository, its own worktree) so the
real operator file is never touched. All names and terms are synthetic.

Run: python -m pytest tools/tests/test_scaffold_worktree_terms.py -q
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from markdownllm import hook_contract  # noqa: E402
from markdownllm import scaffold as scaffold_mod  # noqa: E402
from markdownllm.boundary import (  # noqa: E402
    TERMS_FILE, terms_write_target)

REAL_ROOT = Path(__file__).resolve().parents[2]


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *args],
                   cwd=root, check=True, capture_output=True)


def _framework_worktree(tmp_path: Path, terms: str | None) -> tuple[Path, Path]:
    """A synthetic framework main checkout and a linked worktree of it."""
    main = tmp_path / "fw-main"
    main.mkdir()
    _git(main, "init", "-q")
    shutil.copy2(REAL_ROOT / ".markdownllm", main / ".markdownllm")
    shutil.copytree(REAL_ROOT / "templates", main / "templates")
    entry = main / "tools" / "mdllm.py"
    entry.parent.mkdir()
    real_entry = REAL_ROOT / "tools" / "mdllm.py"
    entry.write_text(
        "import runpy, sys\n"
        f"sys.argv[0] = {str(real_entry)!r}\n"
        f"runpy.run_path({str(real_entry)!r}, run_name='__main__')\n",
        encoding="utf-8", newline="\n")
    (main / ".gitignore").write_text(TERMS_FILE + "\n", encoding="utf-8")
    _git(main, "add", "-A")
    _git(main, "commit", "-q", "-m", "seed")
    if terms is not None:
        (main / TERMS_FILE).write_text(terms, encoding="utf-8")
    wt = tmp_path / "fw-wt"
    _git(main, "worktree", "add", "-q", "-b", "fw-wt", str(wt))
    _git(wt, "config", "user.email", "t@t")
    _git(wt, "config", "user.name", "t")
    assert not (wt / TERMS_FILE).exists()
    return main, wt


def _scaffold_from(wt: Path, name: str, monkeypatch) -> None:
    monkeypatch.setattr(hook_contract, "MDLLM_ENTRY",
                        wt / "tools" / "mdllm.py")
    # The terms write precedes the first commit; whether the synthetic
    # checkout's hooks then let the birth complete is not what is pinned.
    scaffold_mod.cmd_scaffold(argparse.Namespace(
        path=str(wt / name), harness="none", autopush="false"))


def test_the_write_target_in_a_worktree_is_the_main_checkouts_file(tmp_path):
    main, wt = _framework_worktree(tmp_path, terms=None)
    assert terms_write_target(wt) == (main / TERMS_FILE).resolve()
    assert terms_write_target(main) == main / TERMS_FILE


def test_no_write_target_when_the_main_checkout_cannot_be_found(tmp_path):
    """A shadow file nobody else reads is never the answer: None, so
    scaffold writes nothing and says so."""
    main, wt = _framework_worktree(tmp_path, terms=None)
    main.rename(tmp_path / "moved-away")
    assert terms_write_target(wt) is None


def test_scaffold_from_a_worktree_adds_the_name_to_the_main_checkouts_file(
        tmp_path, monkeypatch):
    main, wt = _framework_worktree(tmp_path, terms="existing-term\n")
    _scaffold_from(wt, "synthspace", monkeypatch)
    assert not (wt / TERMS_FILE).exists()          # no shadow file
    lines = (main / TERMS_FILE).read_text(encoding="utf-8").splitlines()
    assert "existing-term" in lines and "synthspace" in lines


def test_scaffold_from_a_worktree_creates_the_main_checkouts_file_if_absent(
        tmp_path, monkeypatch):
    main, wt = _framework_worktree(tmp_path, terms=None)
    _scaffold_from(wt, "synthspace", monkeypatch)
    assert not (wt / TERMS_FILE).exists()
    assert "synthspace" in (main / TERMS_FILE).read_text(
        encoding="utf-8").splitlines()
