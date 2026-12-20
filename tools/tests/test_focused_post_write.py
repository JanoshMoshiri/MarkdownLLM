"""The post-write check's scope follows the write's scope.

After one file is written the post-write hook checks that file and the links
into and out of it (`validate --file`), not the repository; the commit keeps
every whole-repository check. The focused findings must be a subset of what
the whole-repository validate reports, and the projected binding — every hook
byte and definition hash — must not move.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from markdownllm import lifecycle_runner as lr  # noqa: E402
from markdownllm.harness_ports import (  # noqa: E402
    DOMAIN_ROOT_ARG, HarnessContext, LIFECYCLE_BINDINGS,
)
from markdownllm.lifecycle_runner import (  # noqa: E402
    LifecycleExecution, NOT_A_THING, written_file,
)
from markdownllm.repository_view import RepositoryView  # noqa: E402
from markdownllm.validation import (  # noqa: E402
    FOCUSED_COMMIT_LINE, focused_findings, validation_reports,
)

MDLLM = Path(__file__).resolve().parents[1] / "mdllm.py"


def _thing(tid: str, *, links: tuple[str, ...] = (), created: bool = True,
           status: str = "active") -> str:
    lines = ["---", f"id: {tid}", "type: insight", f"status: {status}"]
    if created:
        lines.append("created: 2026-12-01")
    if links:
        lines.append("linked_things:")
        for target in links:
            lines += [f"  - id: {target}", "    relation: informs"]
    lines += ["---", "", f"# {tid}", "", "Body.", ""]
    return "\n".join(lines)


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t",
                    "-c", "commit.gpgsign=false", *args], cwd=root,
                   check=True, capture_output=True)


@pytest.fixture()
def corpus(tmp_path: Path) -> Path:
    root = tmp_path / "ws"
    things = root / "things"
    things.mkdir(parents=True)
    (things / "a.md").write_text(_thing("a"), encoding="utf-8")
    (things / "b.md").write_text(_thing("b", links=("t",)), encoding="utf-8")
    # The unrelated seeded error: another file's dangling link.
    (things / "c.md").write_text(_thing("c", links=("nowhere",)),
                                 encoding="utf-8")
    (things / "t.md").write_text(_thing("t", links=("a",)), encoding="utf-8")
    (root / "notes.txt").write_text("plain text\n", encoding="utf-8")
    _git(root, "init", "-q")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "seed")
    return root


def _key(f) -> tuple[str, str, str]:
    return (f.severity, f.thing, f.message)


def _whole(root: Path) -> set[tuple[str, str, str]]:
    out = set()
    for _, _, findings in validation_reports(root,
                                             RepositoryView.worktree(root)):
        out |= {_key(f) for f in findings}
    return out


def test_focused_findings_are_the_written_files_and_a_subset_of_the_whole(
        corpus):
    # The seeded error in the file under test: no `created`, a dangling link.
    target = corpus / "things" / "t.md"
    target.write_text(_thing("t", links=("a", "ghost"), created=False),
                      encoding="utf-8")
    _, focused = focused_findings(corpus, target)
    focused_keys = {_key(f) for f in focused}
    whole = _whole(corpus)

    assert focused_keys <= whole
    messages = {m for _, _, m in focused_keys}
    assert "missing required field `created`" in messages
    assert "`linked_things` references unknown id `ghost`" in messages
    # The other file's error is the whole check's, not this edit's.
    assert any("`nowhere`" in m for _, _, m in whole)
    assert not any("`nowhere`" in m for _, _, m in focused_keys)
    assert {thing for _, thing, _ in focused_keys} == {"t"}


def test_an_id_change_reports_the_referrer_it_broke(corpus):
    target = corpus / "things" / "t.md"
    target.write_text(_thing("t-renamed", links=("a",)), encoding="utf-8")
    _, focused = focused_findings(corpus, target)
    focused_keys = {_key(f) for f in focused}
    assert focused_keys <= _whole(corpus)
    assert ("Error", "b", "`linked_things` references unknown id `t`") \
        in focused_keys
    assert not any("`nowhere`" in m for _, _, m in focused_keys)


def test_cli_file_mode_prints_one_commit_line_and_exits_on_errors(corpus):
    target = corpus / "things" / "t.md"
    target.write_text(_thing("t", links=("ghost",)), encoding="utf-8")
    run = subprocess.run(
        [sys.executable, str(MDLLM), "validate", str(corpus), "--quiet",
         "--file", str(target)], capture_output=True, text=True,
        encoding="utf-8")
    assert run.returncode == 1
    assert FOCUSED_COMMIT_LINE in run.stdout
    assert "`ghost`" in run.stdout and "`nowhere`" not in run.stdout

    target.write_text(_thing("t", links=("a",)), encoding="utf-8")
    clean = subprocess.run(
        [sys.executable, str(MDLLM), "validate", str(corpus), "--quiet",
         "--file", str(target)], capture_output=True, text=True,
        encoding="utf-8")
    assert clean.returncode == 0 and clean.stdout == ""


def _payload(path, **extra) -> str:
    return json.dumps({"tool_name": "Edit", "tool_input": {
        "file_path": str(path)}, **extra})


def test_written_file_classifies_the_hook_input(corpus):
    thing = corpus / "things" / "t.md"
    assert written_file(_payload(thing), corpus) == thing.resolve()
    assert written_file(
        _payload("things/t.md", cwd=str(corpus)), corpus) == thing.resolve()
    # Not a thing: code, plain text, markdown without frontmatter, outside.
    (corpus / "tool.py").write_text("x = 1\n", encoding="utf-8")
    (corpus / "plain.md").write_text("# no frontmatter\n", encoding="utf-8")
    assert written_file(_payload(corpus / "tool.py"), corpus) == NOT_A_THING
    assert written_file(_payload(corpus / "notes.txt"), corpus) == NOT_A_THING
    assert written_file(_payload(corpus / "plain.md"), corpus) == NOT_A_THING
    assert written_file(_payload(corpus.parent / "x.md"), corpus) \
        == NOT_A_THING
    # Unreadable or naming no file: the whole check runs, never a skip.
    assert written_file("", corpus) is None
    assert written_file("not json", corpus) is None
    assert written_file(json.dumps({"tool_input": {"command": "ls"}}),
                        corpus) is None
    assert written_file(json.dumps([1]), corpus) is None


class _Adapter:
    name = "fake"

    def format_lifecycle_output(self, moment, text, passed):
        return "" if passed else f"envelope:{text}"


def _dispatch(monkeypatch, root: Path, hook_input: str):
    calls = []

    def fake_execute(exec_root, binding, **kwargs):
        calls.append(binding)
        return LifecycleExecution(moment=binding.moment, steps=(),
                                  text="", passed=True)

    monkeypatch.setattr(lr, "read_hook_input", lambda: hook_input)
    monkeypatch.setattr(lr, "execute_lifecycle", fake_execute)
    monkeypatch.setattr(lr, "record_execution_attestation",
                        lambda *a, **k: None)
    rc = lr.dispatch_lifecycle_event(
        root, HarnessContext(".").binding("post-write"), harness="fake",
        definition_hash="sha256:x", output_port=_Adapter())
    return rc, calls


def test_dispatch_narrows_a_thing_write_and_skips_a_code_write(
        corpus, monkeypatch, capsys):
    thing = corpus / "things" / "t.md"
    rc, calls = _dispatch(monkeypatch, corpus, _payload(thing))
    assert rc == 0
    assert calls[0].steps[0].argv == (
        DOMAIN_ROOT_ARG, "--quiet", "--file", str(thing.resolve()))

    rc, calls = _dispatch(monkeypatch, corpus, _payload(corpus / "x.py"))
    assert rc == 0 and calls == []
    assert capsys.readouterr().out == ""

    rc, calls = _dispatch(monkeypatch, corpus, "")
    assert calls[0] == HarnessContext(".").binding("post-write")


def test_the_projected_post_write_binding_is_unchanged():
    binding = next(b for b in LIFECYCLE_BINDINGS if b.moment == "post-write")
    assert [(s.operation, s.argv) for s in binding.steps] == [
        ("validate", (DOMAIN_ROOT_ARG, "--quiet"))]
