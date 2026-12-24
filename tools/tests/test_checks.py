"""A workspace keeps a check of its own (checks.py; the-learning-loop.md → The
Climb). A `hard_hooks` entry with `run: checks/<id>` is held by a program the
git hooks run; it is proved over its kept cases before it is trusted, and a
read of the workspace never runs it.

Run: python -m pytest tools/tests/test_checks.py -q
"""

from __future__ import annotations

import ast
import os
import subprocess
import sys
from argparse import Namespace
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import mdllm  # noqa: E402
from corpus_harness import (  # noqa: E402
    _git_repo, _git_supports_hook_run, all_findings, messages, thing_text,
)
from markdownllm import checks, precommit  # noqa: E402
from markdownllm.boundary import cmd_boundary  # noqa: E402
from markdownllm.checks import cmd_checks, declared_checks  # noqa: E402
from markdownllm.hook_contract import HOOK_TEST_ENV  # noqa: E402
from markdownllm.indexes import build_index_body  # noqa: E402
from markdownllm.repository_view import RepositoryView  # noqa: E402

RULE = "A letter names its addressee"
ENTRY = "  - {hook: pre-commit, run: checks/addressee, from: lesson-one}\n"
MSG_ENTRY = "  - {hook: commit-msg, run: checks/say-why}\n"
SCISSORS = "# ------------------------ >8 ------------------------\n"

ADDRESSEE = f'''\
"""{RULE}

More words, which nobody lists."""
''' + '''\
import sys
from pathlib import Path

bad = [p for p in sorted(Path(sys.argv[1]).rglob("*.txt"))
       if not p.read_text(encoding="utf-8").startswith("Dear ")]
for p in bad:
    print(f"{p.name} names nobody. Start it with: Dear <name>")
sys.exit(1 if bad else 0)
'''
SAY_WHY = '''\
"""Say why"""
import sys
from pathlib import Path

text = Path(sys.argv[1], "COMMIT_MSG").read_text(encoding="utf-8")
if "because" not in text:
    sys.exit("Say why: add a line with 'because'")
'''


def _put(root: Path, rel: str, text: str) -> None:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(text.encode("utf-8"))


def _git(root: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=root, check=True,
                          capture_output=True, text=True).stdout


def _agents(root: Path, *entries: str) -> None:
    _put(root, "AGENTS.md",
         "---\nname: W\nhard_hooks:\n" + "".join(entries) + "---\n\n# W\n")


def _addressee(root: Path, script: str = ADDRESSEE) -> None:
    _put(root, "checks/addressee/check.py", script)
    _put(root, "checks/addressee/bad/no-name/a letter.txt", "Hello\n")
    _put(root, "checks/addressee/good/named/letter.txt", "Dear Ann\n")


@pytest.fixture
def ws(tmp_path):
    """A workspace whose one check is committed and proved."""
    root = tmp_path / "ws"
    root.mkdir()
    _git_repo(root)
    _git(root, "config", "core.autocrlf", "false")
    _agents(root, ENTRY)
    _addressee(root)
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "a check")
    return root


def _staged(root: Path) -> int:
    _git(root, "add", "-A")
    return cmd_checks(Namespace(path=str(root), staged=True))


def _prove(root: Path, check_id: str = "") -> int:
    return cmd_checks(Namespace(path=str(root), prove=check_id))


# ------------------------------------------------------------ the declaration


def test_an_entry_without_run_is_not_a_check():
    text = "---\nhard_hooks:\n  - hook: post-write\n    action: run the index\n---\n"
    assert declared_checks(text) == ([], [])
    assert declared_checks("# no frontmatter, says run: and hard_hooks\n") == ([], [])


@pytest.mark.parametrize("entry", [
    "{pre-commit: {rule: r, run: checks/a}}",
    "{hook: pre-commit, rule: r, Run: checks/a}",
    "{hook: pre-commit, rule: r, run: checks/../tools}",
    "{hook: pre-commit, rule: r, run: tools/x}",
    "{hook: pre-commit, rule: r, run: 'checks/a; rm -rf .'}",
    "{hook: pre-commit, rule: r, run: 'checks\\a'}",
    "{hook: post-write, rule: r, run: checks/a}",
])
def test_a_run_entry_that_cannot_be_honoured_is_a_problem_not_a_skip(ws, entry, capsys):
    text = f"---\nhard_hooks:\n  - {entry}\n---\n"
    held, problems = declared_checks(text)
    assert held == [] and len(problems) == 1
    _agents(ws, f"  - {entry}\n")
    assert _staged(ws) == 1
    assert "could not run" in capsys.readouterr().out


def test_crlf_agents_file_declares_the_same():
    text = f"---\nhard_hooks:\n{ENTRY}---\n\n# W\n".replace("\n", "\r\n")
    held, problems = declared_checks(text)
    assert problems == []
    assert [(c.id, c.hook, c.source) for c in held] == [
        ("addressee", "pre-commit", "lesson-one")]


@pytest.mark.parametrize("reshape,refusal", [
    (lambda t: b"\xef\xbb\xbf" + t.encode(), "names nobody"),   # still held
    (lambda t: t.encode("utf-16"), "AGENTS.md cannot be read"),
    (lambda t: b"\n" + t.encode(), "AGENTS.md cannot be read"),
    (lambda t: t.encode().removeprefix(b"---\n"), "AGENTS.md cannot be read"),
    (lambda t: t.replace("name: W", "name: [W").encode(), "AGENTS.md cannot be read"),
    (lambda t: t.replace("  - {", "  a: {").encode(), "must be a list"),
])
def test_no_way_of_saving_agents_md_switches_a_check_off(ws, capsys, reshape, refusal):
    text = (ws / "AGENTS.md").read_text(encoding="utf-8")
    (ws / "AGENTS.md").write_bytes(reshape(text))
    _put(ws, "letter.txt", "Hi\n")
    assert _staged(ws) == 1
    assert refusal in capsys.readouterr().out
    listed = cmd_checks(Namespace(path=str(ws)))
    out = capsys.readouterr().out
    assert "No rule here" not in out
    assert (listed == 0) == (refusal == "names nobody")


def test_the_rule_is_read_from_the_script_and_a_check_without_one_is_refused(
        ws, capsys):
    # Read, never imported: this script would print and stop if it ran.
    _put(ws, "checks/addressee/check.py", '"""\nSaid here\n"""\nprint("RAN")\n')
    assert cmd_checks(Namespace(path=str(ws))) == 0
    out = capsys.readouterr().out
    assert "| Said here | pre-commit |" in out and "RAN" not in out
    _put(ws, "checks/addressee/check.py", ADDRESSEE.split('"""\n', 1)[1])
    assert _staged(ws) == 1
    assert "check.py states no rule" in capsys.readouterr().out
    assert cmd_checks(Namespace(path=str(ws))) == 1
    capsys.readouterr()
    _agents(ws, ENTRY.replace("run:", 'rule: "In the entry", run:'))
    assert _staged(ws) == 0
    assert cmd_checks(Namespace(path=str(ws))) == 0
    assert "| In the entry | pre-commit |" in capsys.readouterr().out


# ------------------------------------------------------------ pre-commit


def test_the_mistake_is_refused_with_what_the_check_said(ws, capsys):
    _put(ws, "out/the letter.txt", "Hi\n")
    assert _staged(ws) == 1
    assert capsys.readouterr().out == (
        "the letter.txt names nobody. Start it with: Dear <name>\n")


def test_good_work_goes_through_silently(ws, capsys):
    _put(ws, "out/letter.txt", "Dear Bo\r\n")
    assert _staged(ws) == 0
    assert capsys.readouterr().out == ""


def test_the_staged_bytes_are_judged_not_the_worktree(ws):
    _put(ws, "letter.txt", "Hi\n")
    _git(ws, "add", "-A")
    _put(ws, "letter.txt", "Dear Bo\n")
    assert cmd_checks(Namespace(path=str(ws), staged=True)) == 1


def test_a_repaired_worktree_script_cannot_excuse_the_staged_one(ws):
    # The committed check is the one that runs, whatever the worktree holds.
    _put(ws, "letter.txt", "Hi\n")
    _git(ws, "add", "-A")
    _put(ws, "checks/addressee/check.py", "")
    assert cmd_checks(Namespace(path=str(ws), staged=True)) == 1


def test_the_folder_holds_changed_files_exactly_and_lists_deleted_ones(ws, capsys):
    _put(ws, "old one.txt", "Dear X\n")
    _put(ws, "same.txt", "Dear X\n")
    _git(ws, "add", "-A")
    _git(ws, "commit", "-q", "-m", "before")
    show = ('"""show"""\nimport sys, pathlib\nr = pathlib.Path(sys.argv[1])\n'
            'for p in sorted(r.rglob("*")):\n'
            '    if p.is_file(): print(p.relative_to(r).as_posix(), p.read_bytes())\n'
            'sys.exit(1)\n')
    _put(ws, "checks/show/check.py", show)
    _put(ws, "checks/show/bad/any/x", "x")
    _agents(ws, "  - {hook: pre-commit, run: checks/show}\n")
    _git(ws, "add", "-A")
    _git(ws, "commit", "-q", "-m", "show")
    (ws / "old one.txt").unlink()
    _put(ws, "new dir/a file.txt", "one\r\ntwo\r\n")
    assert _staged(ws) == 1
    assert capsys.readouterr().out.splitlines() == [
        ".deleted b'old one.txt\\n'",
        "new dir/a file.txt b'one\\r\\ntwo\\r\\n'"]


def test_a_missing_script_refuses_as_could_not_run(ws, capsys):
    (ws / "checks/addressee/check.py").unlink()
    assert _staged(ws) == 1
    out = capsys.readouterr().out
    assert "could not run" in out and "checks/addressee/check.py" in out


@pytest.mark.parametrize("script,why", [
    ("raise ValueError('oops')\n", "it crashed"),
    ("raise KeyboardInterrupt\n", "it crashed"),
    ("def broken(:\n", "it crashed"),
    ("import time\ntime.sleep(60)\n", "it ran past"),
])
def test_a_crash_or_a_timeout_is_not_a_refusal(ws, monkeypatch, capsys, script, why):
    """And so cannot prove a check either: the bad case was not caught."""
    monkeypatch.setattr(checks, "TIME_LIMIT", 20 if "crash" in why else 1)
    _agents(ws, ENTRY.replace("run:", f'rule: "{RULE}", run:'))
    _put(ws, "checks/addressee/check.py", script)
    _git(ws, "add", "-A")
    _git(ws, "commit", "-q", "-m", "broken")   # no hooks installed here
    _put(ws, "note.md", "x\n")
    assert _staged(ws) == 1
    out = capsys.readouterr().out
    assert "could not run" in out and why in out and RULE in out
    assert _prove(ws) == 1
    assert "bad/no-name: could not run" in capsys.readouterr().out


# ------------------------------------------------------------ the proof


def test_prove_says_what_was_refused_and_let_through(ws, capsys):
    assert _prove(ws) == 0
    assert "addressee is proved: 1 bad refused, 1 good let through" in (
        capsys.readouterr().out)
    assert _prove(ws, "addressee") == 0
    assert _prove(ws, "../x") == 2


@pytest.mark.parametrize("change,said", [
    (lambda r: _put(r, "checks/addressee/check.py", "'r'\n"),
     "bad/no-name was let through"),
    (lambda r: _put(r, "checks/addressee/check.py", "'r'\nraise SystemExit(1)\n"),
     "good/named was refused"),
    (lambda r: (r / "checks/addressee/bad/no-name/a letter.txt").unlink(),
     "no case in checks/addressee/bad/"),
    (lambda r: _put(r, "checks/addressee/bad/loose.txt", "Hi\n"),
     "not inside a case folder"),
])
def test_a_changed_check_that_is_not_proved_refuses_its_commit(ws, capsys, change, said):
    change(ws)
    assert _prove(ws) == 1
    assert said in capsys.readouterr().out
    assert _staged(ws) == 1
    out = capsys.readouterr().out
    assert "NOT proved" in out and said in out


def test_an_entry_put_to_work_later_is_proved_then(ws, capsys):
    _agents(ws)
    _put(ws, "checks/addressee/check.py", "'r'\n")   # proves nothing
    _git(ws, "add", "-A")
    _git(ws, "commit", "-q", "-m", "undeclared")
    _agents(ws, ENTRY)
    assert _staged(ws) == 1
    assert "NOT proved" in capsys.readouterr().out


def test_a_new_check_does_not_refuse_its_own_commit(ws, capsys):
    """Neither for its kept mistakes nor for naming the word it forbids."""
    _put(ws, "checks/wording/check.py", '"""Never write forbidden"""\n'
         "import sys\nfrom pathlib import Path\n"
         "sys.exit(any(b'forbidden' in p.read_bytes()\n"
         "             for p in Path(sys.argv[1]).rglob('*') if p.is_file()))\n")
    _put(ws, "checks/wording/bad/one/a.md", "forbidden\n")
    _agents(ws, ENTRY, "  - {hook: pre-commit, run: checks/wording}\n")
    assert _staged(ws) == 0, capsys.readouterr().out
    _put(ws, "a.md", "forbidden\n")
    assert _staged(ws) == 1


@pytest.mark.parametrize("code", ["-1", "256", "97", "'no'", "''"])
def test_any_other_exit_is_a_refusal_on_every_system(ws, capsys, code):
    _put(ws, "checks/addressee/check.py",
         ADDRESSEE.replace("sys.exit(1 if", f"sys.exit({code} if"))
    assert _prove(ws) == 0, capsys.readouterr().out


# ------------------------------------------------------------ the message


def _say_why(root: Path) -> None:
    _agents(root, ENTRY, MSG_ENTRY)
    _put(root, "checks/say-why/check.py", SAY_WHY)
    _put(root, "checks/say-why/bad/bare/COMMIT_MSG", "fix\n")
    _put(root, "checks/say-why/good/why/COMMIT_MSG", "fix because\n")


def test_the_message_route_the_installed_hook_calls_asks_the_check(ws, tmp_path, capsys):
    _say_why(ws)
    assert _staged(ws) == 0
    message = tmp_path / "a message"
    args = Namespace(path=str(ws), message=str(message), quiet=True)
    message.write_text("fix: a thing\n", encoding="utf-8")
    capsys.readouterr()
    assert cmd_boundary(args) == 1
    out = capsys.readouterr().out
    assert "Say why: add a line with 'because'" in out
    assert "That is not the reason" in out
    message.write_text("fix: because\n", encoding="utf-8")
    assert cmd_boundary(args) == 0


def test_the_diff_below_the_scissors_is_not_the_message(ws, tmp_path, monkeypatch):
    _say_why(ws)
    _git(ws, "add", "-A")
    message = tmp_path / "m"
    message.write_text("fix\n# because\n" + SCISSORS + "+because\n", encoding="utf-8")
    monkeypatch.delenv("GIT_EDITOR", raising=False)
    assert checks.refuse_message(ws, message) == 1


@pytest.mark.parametrize("config", [
    [], ["core.commentChar=;"], ["core.commentChar=auto"],
    ["commit.cleanup=verbatim"], ["commit.cleanup=whitespace"],
    ["commit.cleanup=scissors"], ["commit.cleanup=strip"],
])
@pytest.mark.parametrize("how", [["-v"], [], ["-m", "fix\n\n#12 stays?\n\n\nend"]])
def test_the_message_judged_is_the_one_git_records(
        tmp_path, monkeypatch, config, how):
    """Compared with what git itself wrote down, editor or none."""
    root = tmp_path / "r"
    root.mkdir()
    _git_repo(root)
    _git(root, "config", "core.autocrlf", "false")
    for pair in config:
        _git(root, "config", *pair.split("=", 1))
    kept = tmp_path / "kept"
    hook = root / ".git" / "hooks" / "commit-msg"
    hook.parent.mkdir(exist_ok=True)
    hook.write_bytes(f'#!/bin/sh\ncp "$1" "{kept.as_posix()}"\n'
                     f'printf %s "$GIT_EDITOR" > "{kept.as_posix()}.editor"\n'.encode())
    hook.chmod(0o755)
    editor = tmp_path / "edit.py"
    editor.write_text("import sys\np = sys.argv[1]\n"
                      "old = open(p, 'rb').read()\n"
                      "open(p, 'wb').write(b'fix\\n\\n#12 stays?\\n\\n\\nend\\n' + old)\n",
                      encoding="utf-8")
    _put(root, "a.txt", "because\n")
    _git(root, "add", "-A")
    monkeypatch.setenv("GIT_EDITOR", f'"{Path(sys.executable).as_posix()}" '
                                     f'"{editor.as_posix()}"')
    _git(root, "commit", *how)
    recorded = subprocess.run(["git", "cat-file", "commit", "HEAD"], cwd=root,
                              check=True, capture_output=True).stdout
    monkeypatch.setenv("GIT_EDITOR", Path(f"{kept}.editor").read_text(encoding="utf-8"))
    assert checks._as_recorded(root, kept.read_bytes()) == (
        recorded.split(b"\n\n", 1)[1])


def test_a_merge_in_progress_is_asked_the_pre_commit_checks(ws, tmp_path, capsys):
    """Git runs commit-msg on a merge it completes alone, and not pre-commit."""
    main = _git(ws, "rev-parse", "--abbrev-ref", "HEAD").strip()
    _git(ws, "checkout", "-q", "-b", "side")
    _put(ws, "letter.txt", "Hi\n")
    _git(ws, "add", "-A")
    _git(ws, "commit", "-q", "-m", "unchecked")
    _git(ws, "checkout", "-q", main)
    _put(ws, "note.md", "x\n")
    _git(ws, "add", "-A")
    _git(ws, "commit", "-q", "-m", "other")
    message = tmp_path / "m"
    message.write_text("merge\n", encoding="utf-8")
    assert checks.refuse_message(ws, message) == 0
    _git(ws, "merge", "-q", "--no-commit", "side")
    assert checks.refuse_message(ws, message) == 1
    assert "letter.txt names nobody" in capsys.readouterr().out


# ------------------------------------------------------------ the coordinator


def test_no_run_entry_starts_no_program(tmp_path, monkeypatch):
    root = tmp_path / "plain"
    root.mkdir()
    _git_repo(root)
    _put(root, "AGENTS.md", "---\nname: W\n---\n\n# W\n")
    _git(root, "add", "-A")
    ran = []
    monkeypatch.setattr(precommit, "_run_leg",
                        lambda name, *a: ran.append(name) or (name, 0, ""))
    assert precommit.cmd_precommit(Namespace(path=str(root))) == 0
    assert "checks" not in ran and "validate" in ran
    _agents(root, ENTRY)
    _git(root, "add", "-A")
    precommit.cmd_precommit(Namespace(path=str(root)))
    assert "checks" in ran


def test_precommit_blocks_on_the_workspaces_own_check(ws, capsys, monkeypatch):
    _put(ws, "letter.txt", "Hi\n")
    _git(ws, "add", "-A")
    assert precommit.cmd_precommit(Namespace(path=str(ws))) == 1
    out = capsys.readouterr().out
    assert "letter.txt names nobody" in out
    assert "this workspace's own check refused" in out
    # A test of the hook runs none of it, and says so.
    monkeypatch.setenv(HOOK_TEST_ENV, "1")
    precommit.cmd_precommit(Namespace(path=str(ws)))
    out = capsys.readouterr().out
    assert "names nobody" not in out
    assert "own checks were not run" in out


@pytest.mark.skipif(not _git_supports_hook_run(), reason="old git")
def test_the_installed_hooks_hold_both_checks(ws):
    _say_why(ws)
    _git(ws, "add", "-A")
    _git(ws, "commit", "-q", "-m", "message check")
    assert mdllm.cmd_install_hook(Namespace(path=str(ws))) == 0

    def commit(message: str) -> subprocess.CompletedProcess:
        _git(ws, "add", "-A")
        return subprocess.run(["git", "commit", "-m", message], cwd=ws,
                              capture_output=True, text=True, encoding="utf-8")
    _put(ws, "a letter.txt", "Hi\n")
    refused = commit("because")
    assert refused.returncode != 0
    assert "a letter.txt names nobody" in refused.stdout + refused.stderr
    _put(ws, "a letter.txt", "Dear Bo\n")
    refused = commit("no reason")
    assert refused.returncode != 0
    assert "Say why" in refused.stdout + refused.stderr
    assert commit("because").returncode == 0
    # A clean merge, which git completes without the pre-commit hook.
    main = _git(ws, "rev-parse", "--abbrev-ref", "HEAD").strip()
    _git(ws, "checkout", "-q", "-b", "side")
    _put(ws, "b letter.txt", "Hi\n")
    _git(ws, "add", "-A")
    _git(ws, "-c", f"core.hooksPath={os.devnull}", "commit", "-q", "-m", "x")
    _git(ws, "checkout", "-q", main)
    merged = subprocess.run(
        ["git", "merge", "--no-ff", "-m", "because", "side"], cwd=ws,
        capture_output=True, text=True, encoding="utf-8")
    assert merged.returncode != 0
    assert "b letter.txt names nobody" in merged.stdout + merged.stderr


# ------------------------------------------------------------ who may run one


def test_only_the_hooks_and_the_command_reach_the_module():
    package = Path(checks.__file__).parent
    importers = set()
    for path in package.rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.ImportFrom) and (
                    (node.module or "").split(".")[-1] == "checks"
                    or any(a.name == "checks" for a in node.names)):
                importers.add(path.name)
    assert importers == {"boundary.py", "hook_commands.py", "precommit.py"}


def test_reading_a_workspace_never_runs_its_checks(ws, tmp_path):
    marker = tmp_path / "ran"
    _put(ws, "checks/addressee/check.py",
         f"'r'\nopen({str(marker)!r}, 'w').close()\nraise SystemExit(1)\n")
    _git(ws, "add", "-A")
    tool = Path(mdllm.__file__)
    for command in (["validate", "."], ["validate", ".", "--view", "index"],
                    ["coherence", "."], ["session-start", "."],
                    ["domain-kernel", "."], ["checks", "."], ["boundary", "."],
                    ["install-hook", "."], ["doctor", "."]):
        done = subprocess.run([sys.executable, str(tool), *command], cwd=ws,
                              capture_output=True, timeout=120)
        assert not marker.exists(), command
    if _git_supports_hook_run():   # doctor did execute the hook
        assert b"pre-commit hook EXECUTES" in done.stdout
    subprocess.run([sys.executable, str(tool), "checks", ".", "--prove"],
                   cwd=ws, capture_output=True, timeout=120)
    assert marker.exists()   # the marker does show a run


# ------------------------------------------------------------ what is shown


def test_the_table_lists_rule_and_holder(ws, capsys):
    _put(ws, "checks/spare/check.py", "")
    assert cmd_checks(Namespace(path=str(ws))) == 0
    out = capsys.readouterr().out
    assert f"| {RULE} | pre-commit | checks/addressee | lesson-one |" in out
    assert "Not run: checks/spare" in out


def test_held_rules_leave_the_generated_block(tmp_path):
    run = {"hook": "pre-commit", "rule": RULE, "run": "checks/addressee"}
    plain = {"hook": "post-write", "action": "rebuild the index"}

    def block(*entries):
        return mdllm.build_domain_kernel_blocks(
            tmp_path, {"hard_hooks": list(entries)})["hooks"]
    two = block(plain, run, run)
    assert RULE not in two and "checks/addressee" not in two
    assert ("2 rules are held by this workspace's own checks and say so when "
            "broken: `mdllm checks .`") in two
    assert "rebuild the index" in two
    assert "1 rule is held" in block(run)
    assert "own checks" not in block(plain)


# ------------------------------------------------------------ not things


def test_nothing_under_checks_is_a_thing_in_either_view(ws):
    broken = thing_text("id: Bad Id\ntype: nonsense\nstatus: open")
    _put(ws, "checks/addressee/bad/record/things/x.md", broken)
    _put(ws, "things/checks/kept.md", thing_text(
        "id: kept\ntype: task\nstatus: in-progress\ncreated: 2026-06-01"))
    _git(ws, "add", "-A")
    indexes = []
    for view in (RepositoryView.worktree(ws), RepositoryView.index(ws)):
        corpus, findings = mdllm.scan(ws, view)
        assert [t.id for t in corpus.things] == ["kept"]
        assert findings == []
        indexes.append(build_index_body(corpus, "schema"))
    assert indexes[0] == indexes[1]


def test_a_lesson_can_be_promoted_to_its_check(ws):
    _put(ws, "things/lesson.md", thing_text(
        "id: lesson\ntype: insight\nstatus: promoted\ncreated: 2026-12-01\n"
        "promoted_to: checks/addressee/check.py"))

    def warned() -> list[str]:
        return [m for m in messages(all_findings(ws), "Warning")
                if "promoted_to" in m]
    assert warned() == []
    (ws / "checks/addressee/check.py").unlink()
    assert len(warned()) == 1 and "checks/addressee/check.py" in warned()[0]
