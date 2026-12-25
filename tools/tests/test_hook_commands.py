"""A hook's command starts alone and stays the same command.

The hooks start the tool several times for one edit and about ten times for
one commit. Those starts load only the command asked for; the command itself
must be the one the whole tool would have run.
"""

from __future__ import annotations

import argparse
import os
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


def _folder_link(link: Path, target: Path) -> None:
    """A junction on Windows, which needs no privilege; a symlink elsewhere."""
    if sys.platform == "win32":
        import _winapi
        _winapi.CreateJunction(str(target), str(link))
    else:
        link.symlink_to(target, target_is_directory=True)


def test_a_folder_link_asked_for_first_does_not_move_its_neighbours(tmp_path):
    for name in ("lib/gone.py", "lib/deep/z.py", "src/gate.py"):
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(name, encoding="utf-8")
    _folder_link(tmp_path / "src/link", tmp_path / "lib/deep")
    view = RepositoryView.worktree(tmp_path)
    with view.held_listing():
        view.exists("src/link")
        assert view.read_text("src/gate.py") == "src/gate.py"
        assert not view.exists("src/gone.py")  # lib/gone.py is not it
        assert view.read_text("src/link/z.py") == "lib/deep/z.py"


def test_a_held_run_still_refuses_a_folder_that_links_outside(tmp_path):
    root, outside = tmp_path / "ws", tmp_path / "outside"
    root.mkdir()
    outside.mkdir()
    (outside / "b.md").write_text("secret", encoding="utf-8")
    (root / "a.md").write_text("inside", encoding="utf-8")
    _folder_link(root / "out", outside)
    view = RepositoryView.worktree(root)
    with view.held_listing():
        assert view.read_text("a.md") == "inside"  # the folder is now known
        for path in ("out", "out/b.md"):
            with pytest.raises(RepositoryViewError, match="escapes"):
                view.read_bytes(path)


@pytest.mark.parametrize("command", ["validate", "session-start"])
def test_without_pyyaml_the_tool_says_what_to_install(command, tmp_path):
    (tmp_path / "yaml.py").write_text(
        'raise ImportError("no yaml")\n', encoding="utf-8")
    run = subprocess.run(
        [sys.executable, str(TOOLS / "mdllm.py"), command, str(tmp_path)],
        env={**os.environ, "PYTHONPATH": str(tmp_path)},
        capture_output=True, text=True, encoding="utf-8")
    assert run.returncode == 1
    assert run.stderr.startswith("mdllm: PyYAML is required")
    assert "Traceback" not in run.stderr


@pytest.mark.parametrize("argv", [
    ["validate", "--bogus"], ["validate", ".", "extra"],
    ["boundary", ".", "--view", "index"], ["validate", "--view", "neither"]])
def test_a_mistyped_hook_command_is_answered_by_the_whole_tool(
        argv, monkeypatch, capsys):
    from markdownllm import cli
    monkeypatch.setattr(sys, "argv", ["mdllm", *argv])
    answers = []
    for start in (cli.main, lambda: hook_commands.main(cli.main)):
        with pytest.raises(SystemExit) as stop:
            start()
        answers.append((stop.value.code, capsys.readouterr().err))
    assert answers[0] == answers[1]
    assert answers[0][0] == 2
