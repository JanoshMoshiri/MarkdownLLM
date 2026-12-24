"""A hook's command starts alone and stays the same command.

The hooks start the tool several times for one edit and about ten times for
one commit. Those starts load only the command asked for; the command itself
must be the one the whole tool would have run.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from markdownllm import hook_commands  # noqa: E402
from markdownllm.cli import build_cli  # noqa: E402
from markdownllm.precommit import _LEGS  # noqa: E402
from markdownllm.repository_view import (  # noqa: E402
    RepositoryView, RepositoryViewError,
)

TOOLS = Path(__file__).resolve().parents[1]


def _subparsers(parser: argparse.ArgumentParser) -> dict:
    return next(a for a in parser._actions
                if isinstance(a, argparse._SubParsersAction)).choices


@pytest.mark.parametrize("name", sorted(hook_commands.HOOK_COMMANDS))
def test_a_hook_command_is_the_whole_tools_command(name):
    alone = argparse.ArgumentParser(prog="mdllm")
    hook_commands.HOOK_COMMANDS[name](
        alone.add_subparsers(dest="cmd", required=True))
    one, whole = _subparsers(alone)[name], _subparsers(build_cli())[name]
    assert one.format_help() == whole.format_help()
    assert one.get_default("fn") is whole.get_default("fn")


def test_every_commit_leg_starts_alone_but_the_one_that_reads_all_commands():
    assert ({leg[0] for leg in _LEGS} - set(hook_commands.HOOK_COMMANDS)
            == {"coherence"})


@pytest.mark.parametrize("argv", [
    ["done", "guard", "."], ["candidates", "."],
    ["validate", ".", "--quiet", "--file", "missing.md"]])
def test_a_hook_command_does_not_load_the_whole_tool(argv, tmp_path):
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    run = subprocess.run(
        [sys.executable, "-X", "importtime", str(TOOLS / "mdllm.py"), *argv],
        cwd=tmp_path, input="{}", capture_output=True, text=True,
        encoding="utf-8", errors="replace")
    assert "markdownllm.hook_commands" in run.stderr
    assert "markdownllm.cli" not in run.stderr


def test_any_other_command_still_reaches_the_whole_tool():
    run = subprocess.run(
        [sys.executable, str(TOOLS / "mdllm.py"), "no-such-command"],
        capture_output=True, text=True, encoding="utf-8")
    assert run.returncode == 2 and "invalid choice" in run.stderr
    assert "session-start" in run.stderr


def test_a_held_run_still_refuses_a_file_that_links_outside(tmp_path):
    root, outside = tmp_path / "ws", tmp_path / "outside.md"
    root.mkdir()
    outside.write_text("secret", encoding="utf-8")
    (root / "a.md").write_text("inside", encoding="utf-8")
    try:
        (root / "b.md").symlink_to(outside)
    except OSError:
        pytest.skip("this machine does not allow links")
    view = RepositoryView.worktree(root)
    with view.held_listing():
        assert view.read_text("a.md") == "inside"  # the folder is now known
        with pytest.raises(RepositoryViewError, match="escapes"):
            view.read_text("b.md")


def test_views_that_share_contents_still_answer_for_their_own_commit(tmp_path):
    def git(*args):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t",
                        "-c", "commit.gpgsign=false", *args], cwd=tmp_path,
                       check=True, capture_output=True)
    git("init", "-q")
    for name, text in (("a.md", "old"), ("same.md", "same")):
        (tmp_path / name).write_text(text, encoding="utf-8")
    git("add", ".")
    git("commit", "-qm", "one")
    (tmp_path / "a.md").write_text("new", encoding="utf-8")
    (tmp_path / "added.md").write_text("added", encoding="utf-8")
    git("add", ".")
    index = RepositoryView.index(tmp_path)
    assert index.read_text("a.md") == "new"
    head = RepositoryView.commit(tmp_path, "HEAD", blobs_from=index)
    assert head.read_text("a.md") == "old" and head.read_text("same.md") == "same"
    assert not head.exists("added.md")
    assert index.read_text("a.md") == "new"
