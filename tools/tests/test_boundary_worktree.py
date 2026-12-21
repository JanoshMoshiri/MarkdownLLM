"""The disclosure boundary in a linked git worktree.

The terms file is local and gitignored, so `git worktree add` never copies
it. Until 2026-12-20 that made the check a silent no-op in every worktree —
the place parallel agent writers are sent to work. Pinned here: a worktree
is checked against the main checkout's terms file; a file of its own is read
in addition, never instead; a worktree whose main checkout cannot be found
says so in one line; and where no terms file exists anywhere the check is
the same quiet no-op it is in every fresh clone. All fixture terms are
synthetic.

Run: python -m pytest tools/tests/test_boundary_worktree.py -q
"""

from __future__ import annotations

import subprocess
import sys
from argparse import Namespace
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from markdownllm.boundary import (  # noqa: E402
    TERMS_FILE, cmd_boundary, load_located_terms, load_terms, terms_file,
    terms_files)
from markdownllm.precommit import cmd_precommit  # noqa: E402

TERMS = "# synthetic fixture vocabulary\nsecretco ==> the client\ncodename-x\n"


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *args],
                   cwd=root, check=True, capture_output=True)


def _main(tmp_path: Path, terms: str | None = TERMS) -> Path:
    """A main checkout with one commit; its terms file is local, as it is in
    every real clone (ignored, never tracked)."""
    main = tmp_path / "main"
    main.mkdir()
    _git(main, "init", "-q")
    (main / ".gitignore").write_text(TERMS_FILE + "\n", encoding="utf-8")
    (main / "README.md").write_text("# Readme\n", encoding="utf-8")
    _git(main, "add", "-A")
    _git(main, "commit", "-q", "-m", "seed")
    if terms is not None:
        (main / TERMS_FILE).write_text(terms, encoding="utf-8")
    return main


def _worktree(main: Path, name: str = "wt") -> Path:
    wt = main.parent / name
    _git(main, "worktree", "add", "-q", "-b", name, str(wt))
    assert not (wt / TERMS_FILE).exists()       # git never copies an ignored file
    return wt


def _staged(args_root: Path, **kw) -> Namespace:
    return Namespace(path=str(args_root), message=None, history=False,
                     quiet=kw.pop("quiet", True), **kw)


def test_a_staged_term_is_refused_from_a_worktree(tmp_path, capsys):
    main = _main(tmp_path)
    wt = _worktree(main)
    (wt / "doc.md").write_text("work for SecretCo this week\n", encoding="utf-8")
    _git(wt, "add", "doc.md")
    rc = cmd_boundary(_staged(wt))
    out = capsys.readouterr().out
    assert rc == 1 and "BLOCKED" in out and "the client" in out
    # the hint names the file that was read, which is not in this worktree
    assert str((main / TERMS_FILE).resolve()) in out and "main checkout" in out


def test_the_pre_commit_legs_refuse_it_from_a_worktree(tmp_path, capsys):
    """The same refusal on the path `git commit` drives: the hook's legs."""
    main = _main(tmp_path)
    wt = _worktree(main)
    (wt / "codename-x-notes.md").write_text("clean body\n", encoding="utf-8")
    _git(wt, "add", "-A")
    rc = cmd_precommit(Namespace(path=str(wt)))
    out = capsys.readouterr().out
    assert rc == 1
    assert ("mdllm: staged content crosses the disclosure boundary — "
            "commit blocked.") in out


def test_a_clean_change_passes_from_a_worktree(tmp_path, capsys):
    main = _main(tmp_path)
    wt = _worktree(main)
    (wt / "doc.md").write_text("work for the client this week\n",
                               encoding="utf-8")
    _git(wt, "add", "doc.md")
    assert cmd_boundary(_staged(wt, quiet=False)) == 0
    assert "boundary: clean" in capsys.readouterr().out


def test_a_commit_message_is_checked_from_a_worktree(tmp_path, capsys):
    main = _main(tmp_path)
    wt = _worktree(main)
    msg = tmp_path / "COMMIT_EDITMSG"
    msg.write_text("fix: adjust CODENAME-X rollout\n", encoding="utf-8")
    rc = cmd_boundary(Namespace(path=str(wt), message=str(msg),
                                history=False, quiet=True))
    assert rc == 1 and "commit message" in capsys.readouterr().out


def test_the_worktree_reads_the_main_checkouts_file_line_for_line(tmp_path):
    main = _main(tmp_path)
    wt = _worktree(main)
    assert terms_file(wt) == (main / TERMS_FILE).resolve()
    assert load_located_terms(wt) == load_located_terms(main)
    assert load_terms(wt) == [("secretco", "the client"), ("codename-x", None)]


def test_a_worktrees_own_terms_file_is_read_with_the_main_checkouts(tmp_path):
    """Union, never replacement: the worktree's own entries come first, and
    the main checkout's are still read."""
    main = _main(tmp_path)
    wt = _worktree(main)
    (wt / TERMS_FILE).write_text("only-here\n", encoding="utf-8")
    assert terms_file(wt) == wt / TERMS_FILE
    assert terms_files(wt) == [wt / TERMS_FILE, (main / TERMS_FILE).resolve()]
    assert load_terms(wt) == [("only-here", None), ("secretco", "the client"),
                              ("codename-x", None)]


def test_an_empty_worktree_terms_file_does_not_hide_the_main_checkouts(
        tmp_path, capsys):
    """An empty (or partial) terms file in a worktree once replaced the main
    checkout's, so a staged term passed with nothing to check it against."""
    main = _main(tmp_path)
    wt = _worktree(main)
    (wt / TERMS_FILE).write_text("", encoding="utf-8")
    (wt / "doc.md").write_text("work for SecretCo this week\n", encoding="utf-8")
    _git(wt, "add", "doc.md")
    rc = cmd_boundary(_staged(wt))
    out = capsys.readouterr().out
    assert rc == 1 and "BLOCKED" in out and "the client" in out


def test_a_main_checkout_with_a_separate_git_dir_is_named_not_skipped(
        tmp_path, capsys):
    """A `--separate-git-dir` main checkout leaves git no path back to it
    (git lists the git dir as the main worktree). Its terms cannot be read,
    but the check now says so in one line instead of skipping silently."""
    main = tmp_path / "main"
    main.mkdir()
    _git(main, "init", "-q", "--separate-git-dir", str(tmp_path / "store"))
    (main / ".gitignore").write_text(TERMS_FILE + "\n", encoding="utf-8")
    _git(main, "add", "-A")
    _git(main, "commit", "-q", "-m", "seed")
    (main / TERMS_FILE).write_text(TERMS, encoding="utf-8")
    wt = _worktree(main)
    (wt / "doc.md").write_text("codename-x\n", encoding="utf-8")
    _git(wt, "add", "doc.md")
    assert cmd_boundary(_staged(wt)) == 0
    assert "main checkout could not be found" in capsys.readouterr().out


def test_a_worktree_whose_main_checkout_is_gone_says_so(tmp_path, capsys):
    """`.git` is a file but the main checkout cannot be found: the check
    still cannot read terms it cannot reach, but it no longer says nothing —
    not even under --quiet, which is how the hook runs it."""
    main = _main(tmp_path)
    wt = _worktree(main)
    main.rename(tmp_path / "moved-away")
    assert cmd_boundary(_staged(wt)) == 0
    out = capsys.readouterr().out
    assert "main checkout could not be found" in out
    assert out.count("\n") == 1                 # one line


def test_no_terms_file_anywhere_is_the_same_quiet_no_op(tmp_path, capsys):
    main = _main(tmp_path, terms=None)
    wt = _worktree(main)
    (wt / "doc.md").write_text("work for SecretCo this week\n", encoding="utf-8")
    _git(wt, "add", "doc.md")
    assert terms_file(wt) is None and load_terms(wt) is None
    assert cmd_boundary(_staged(wt, quiet=False)) == 0
    assert "skipped" in capsys.readouterr().out
    assert cmd_boundary(_staged(wt)) == 0
    assert capsys.readouterr().out == ""


def test_the_main_checkout_and_a_plain_clone_read_only_their_own(tmp_path):
    main = _main(tmp_path)
    assert terms_file(main) == main / TERMS_FILE
    clone = tmp_path / "clone"
    _git(tmp_path, "clone", "-q", str(main), str(clone))
    assert terms_file(clone) is None            # a clone is not a worktree


def test_a_worktree_of_a_bare_repository_has_no_checkout_to_read(tmp_path):
    main = _main(tmp_path)
    bare = tmp_path / "bare.git"
    _git(tmp_path, "clone", "-q", "--bare", str(main), str(bare))
    (tmp_path / TERMS_FILE).write_text("stray\n", encoding="utf-8")
    wt = tmp_path / "from-bare"
    _git(bare, "worktree", "add", "-q", "-b", "from-bare", str(wt))
    assert terms_file(wt) is None


def test_the_terms_audit_runs_from_a_worktree_and_prints_no_term(tmp_path,
                                                                 capsys):
    main = _main(tmp_path)
    (main / "leak.md").write_text("codename-x is committed\n", encoding="utf-8")
    _git(main, "add", "leak.md")
    _git(main, "commit", "-q", "-m", "seed a tracked occurrence")
    wt = _worktree(main)
    rc = cmd_boundary(Namespace(path=str(wt), message=None, history=False,
                                audit_terms=True, quiet=False))
    out = capsys.readouterr().out
    assert rc == 1 and f"{TERMS_FILE}:3" in out
    assert "codename-x" not in out.lower() and "secretco" not in out.lower()
