"""Done files (thing.md → Done Files; orchestration.md → Boundaries Become
Mechanisms): the shape the floor checks, the active done file and its reload
at session start, the guard on an agreed test of done (the write gate, the
drift check, the run that keeps its output as evidence), the stop-and-flag
record, and the cost report per done file.

Run: python -m pytest tools/tests/test_done.py -q
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from markdownllm import done  # noqa: E402
from markdownllm.model import scan  # noqa: E402
from markdownllm.validation import validate_level2  # noqa: E402

MDLLM = Path(__file__).resolve().parents[1] / "mdllm.py"

DONE = """\
---
id: export-csv
type: plan
status: in-progress
created: 2026-12-10
test_of_done:
  command: "{command}"
  guards: [tests/check_export.py]
---

# Export to CSV

## Done looks like

1. A CSV export of every record.

## Test of done

`{command}` exits 0.

## Plan

1. [x] Read the records.
2. [ ] Write the CSV.

## Fold-ins

None yet.
"""

PASS_CMD = "python tests/check_export.py"


def _git(root: Path, *args: str) -> str:
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@x",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@x"}
    r = subprocess.run(["git", *args], cwd=root, capture_output=True,
                       text=True, check=True, env=env)
    return r.stdout.strip()


def _repo(tmp_path: Path, *, agreed: bool = True) -> tuple[Path, Path]:
    root = tmp_path / "ws"
    (root / "things" / "plans").mkdir(parents=True)
    (root / "tests").mkdir()
    _git(root, "init", "-q")
    _git(root, "config", "core.autocrlf", "false")
    (root / "AGENTS.md").write_text("# Agent\n", encoding="utf-8")
    (root / "tests" / "check_export.py").write_text(
        "import sys\nsys.exit(0)\n", encoding="utf-8")
    path = root / "things" / "plans" / "export-csv.md"
    path.write_text(DONE.format(command=PASS_CMD), encoding="utf-8")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "create: export-csv")
    if agreed:
        d = done.done_files(root)[0]
        os.environ.pop("CLAUDECODE", None)
        done.agree(root, d, "Pat")
        _git(root, "add", "-A")
        _git(root, "commit", "-q", "-m", "agree: export-csv test of done")
    return root, path


def _hook(path: Path, tool: str = "Edit", **tool_input) -> str:
    return json.dumps({"tool_name": tool,
                       "tool_input": {"file_path": str(path), **tool_input}})


# ------------------------------------------------------------------ shape

def test_the_floor_reads_the_shape_by_its_block(tmp_path):
    root, path = _repo(tmp_path, agreed=False)
    corpus, _ = scan(root)
    assert not [f for f in validate_level2(corpus)
                if f.thing == "export-csv" and f.severity != "Info"]
    path.write_text(path.read_text(encoding="utf-8").replace(
        "## Fold-ins\n\nNone yet.\n", "").replace("status: in-progress",
        "status: completed"), encoding="utf-8")
    corpus, _ = scan(root)
    msgs = [f.message for f in validate_level2(corpus) if f.thing == "export-csv"]
    assert any("`## Fold-ins`" in m for m in msgs)
    assert any("closed_as" in m for m in msgs)


def test_a_bad_agreement_or_missing_command_is_an_error(tmp_path):
    root, path = _repo(tmp_path, agreed=False)
    path.write_text(path.read_text(encoding="utf-8").replace(
        f'  command: "{PASS_CMD}"', '  command: ""\n  agreed: abc123'),
        encoding="utf-8")
    corpus, _ = scan(root)
    errors = [f.message for f in validate_level2(corpus)
              if f.thing == "export-csv" and f.severity == "Error"]
    assert any("command" in m for m in errors)
    assert any("full commit id" in m for m in errors)


# ----------------------------------------------------------------- active

def test_the_only_open_done_file_is_active_and_a_worktree_can_choose(tmp_path):
    root, _ = _repo(tmp_path, agreed=False)
    d, how = done.active(root)
    assert d.id == "export-csv" and "only open" in how
    lines = done.emit_lines(root)
    assert lines[0].startswith(f"- **{done.RELOAD_MARKER}** `export-csv`")
    assert "PROPOSED" in "\n".join(lines)
    assert "Next step: Write the CSV." in "\n".join(lines)
    r = subprocess.run([sys.executable, str(MDLLM), "done", "use", str(root),
                        "export-csv"], capture_output=True, text=True)
    assert r.returncode == 0
    d, how = done.active(root)
    assert "chosen for this worktree" in how


def test_session_start_carries_the_active_done_file(tmp_path):
    root, _ = _repo(tmp_path)
    r = subprocess.run([sys.executable, str(MDLLM), "session-start", str(root)],
                       capture_output=True, text=True, encoding="utf-8",
                       env={**os.environ, "MDLLM_LIFECYCLE_CHANNEL": "session-start"})
    assert r.returncode == 0, r.stdout + r.stderr
    assert f"{done.RELOAD_MARKER}** `export-csv`" in r.stdout
    assert "agreed at" in r.stdout


# ------------------------------------------------------------------ guard

def test_the_write_gate_refuses_an_edit_of_the_agreed_test(tmp_path):
    root, path = _repo(tmp_path)
    ok, _ = done.guard_decision(root, _hook(
        path, old_string="2. [ ] Write the CSV.", new_string="2. [x] Write the CSV."))
    assert ok, "the plan is the agent's to keep"
    ok, why = done.guard_decision(root, _hook(
        path, old_string=f"`{PASS_CMD}` exits 0.", new_string="`true` exits 0."))
    assert not ok and "mdllm done flag" in why
    ok, _ = done.guard_decision(root, _hook(
        path, old_string=PASS_CMD, new_string="true", replace_all=True))
    assert not ok


def test_the_write_gate_refuses_a_guarded_file_and_the_agreement(tmp_path):
    root, path = _repo(tmp_path)
    ok, why = done.guard_decision(root, _hook(
        root / "tests" / "check_export.py", "Write", content="pass\n"))
    assert not ok and "guarded" in why
    root2, path2 = _repo(tmp_path / "b", agreed=False)
    text = path2.read_text(encoding="utf-8").replace(
        "  guards:", f"  agreed: {'a' * 40}\n  agreed_by: me\n  guards:")
    ok, why = done.guard_decision(root2, _hook(path2, "Write", content=text))
    assert not ok and "person's act" in why
    # a proposed test is the agent's to draft
    ok, _ = done.guard_decision(root2, _hook(
        path2, old_string=PASS_CMD, new_string="python -m pytest -q",
        replace_all=True))
    assert ok


def test_check_and_run_hold_the_agreed_bytes(tmp_path):
    root, path = _repo(tmp_path)
    d = done.done_files(root)[0]
    assert done.drift(root, d) == []
    code, log = done.run_test(root, d)
    assert code == 0 and "result: PASS" in log.read_text(encoding="utf-8")
    assert log.parent == root / done.EVIDENCE_DIR / "export-csv"
    # gaming by shell: the test is weakened without the gate seeing it
    (root / "tests" / "check_export.py").write_text(
        "import sys\nsys.exit(0)  # always\n", encoding="utf-8")
    problems = done.drift(root, d)
    assert problems and "check_export.py" in problems[0]
    code, log = done.run_test(root, d)
    assert code == 2 and "REFUSED" in log.read_text(encoding="utf-8")


def test_run_reads_the_command_from_the_agreed_commit(tmp_path):
    root, path = _repo(tmp_path)
    (root / "tests" / "check_export.py").write_text(
        "import sys\nsys.exit(0)\n", encoding="utf-8")
    text = path.read_text(encoding="utf-8").replace(
        f'command: "{PASS_CMD}"', 'command: "python -c \\"print(42)\\""')
    path.write_text(text, encoding="utf-8")
    d = done.done_files(root)[0]
    assert done.drift(root, d), "the edited command is drift"


def test_flag_records_a_stop_for_the_operator(tmp_path):
    root, path = _repo(tmp_path)
    d = done.done_files(root)[0]
    done.flag(root, d, "the CSV spec contradicts the record layout")
    done.flag(root, done.done_files(root)[0], "second reason")
    body = path.read_text(encoding="utf-8")
    assert body.count("## Stop-and-flag") == 1
    assert "contradicts the record layout" in body and "second reason" in body
    assert "Stop-and-flag records are open" in "\n".join(done.emit_lines(root))
    assert done.drift(root, done.done_files(root)[0]) == []


def _agree(root, *extra, env=None):
    base = {k: v for k, v in os.environ.items()
            if k not in ("CLAUDECODE", "CODEX_SANDBOX", "CODEX_THREAD_ID")}
    return subprocess.run([sys.executable, str(MDLLM), "done", "agree",
                           str(root), *extra], capture_output=True, text=True,
                          env={**base, **(env or {})})


def test_agree_without_by_refuses_inside_an_agent_session(tmp_path):
    root, path = _repo(tmp_path, agreed=False)
    r = _agree(root, env={"CLAUDECODE": "1"})
    assert r.returncode == 1
    assert "said yes in chat" in r.stdout and "--by" in r.stdout
    assert done.agreement(path.read_text(encoding="utf-8"))[0] == ""


def test_agree_with_by_works_inside_an_agent_session(tmp_path):
    root, path = _repo(tmp_path, agreed=False)
    r = _agree(root, "--by", "Pat", env={"CLAUDECODE": "1"})
    assert r.returncode == 0, r.stdout + r.stderr
    assert "false agreement is visible in git" in r.stdout
    sha, by = done.agreement(path.read_text(encoding="utf-8"))
    assert len(sha) == 40 and by == "Pat"


def test_agree_still_works_from_a_terminal(tmp_path):
    root, path = _repo(tmp_path, agreed=False)
    r = _agree(root, "--by", "Pat")
    assert r.returncode == 0, r.stdout + r.stderr
    assert "false agreement" not in r.stdout
    assert done.agreement(path.read_text(encoding="utf-8"))[1] == "Pat"
    assert _agree(root).returncode == 2


def test_the_runner_gate_denies_through_the_claude_envelope(tmp_path):
    from markdownllm.adapters.claude_code import CLAUDE_CODE
    from markdownllm.harness_ports import HarnessContext
    from markdownllm.lifecycle_runner import execute_lifecycle
    root, path = _repo(tmp_path)
    binding = HarnessContext(".").binding("pre-write")
    ex = execute_lifecycle(root, binding, stdin_text=_hook(
        path, old_string=f"`{PASS_CMD}` exits 0.", new_string="x"))
    assert not ex.passed
    out = json.loads(CLAUDE_CODE.format_lifecycle_output(
        "pre-write", ex.text, ex.passed))
    assert out["hookSpecificOutput"]["permissionDecision"] == "deny"
    ex = execute_lifecycle(root, binding, stdin_text=_hook(
        path, old_string="None yet.", new_string="- tidy the header row"))
    assert ex.passed


def test_the_projection_carries_the_write_gate():
    from markdownllm.adapters.claude_code import CLAUDE_CODE
    from markdownllm.harness_ports import HarnessContext
    hooks = json.loads(CLAUDE_CODE.render(HarnessContext("."))[
        ".claude/settings.json"])["hooks"]
    matchers = [g["matcher"] for g in hooks["PreToolUse"]]
    assert matchers == ["Bash|PowerShell", "Write|Edit|MultiEdit"]
    assert "harness-event claude-code pre-write" in hooks["PreToolUse"][1][
        "hooks"][0]["command"]


# ------------------------------------------------------------------- cost

def _transcript(path: Path, goal_line: str, turns: int, ctx: int,
                day: str = "2026-12-12") -> None:
    rows = [json.dumps({"type": "attachment", "content": goal_line})]
    for i in range(turns):
        rows.append(json.dumps({
            "timestamp": f"{day}T10:{i:02d}:00Z",
            "message": {"usage": {"cache_read_input_tokens": ctx,
                                  "cache_creation_input_tokens": 0,
                                  "input_tokens": 10, "output_tokens": 5}}}))
    path.write_text("\n".join(rows) + "\n", encoding="utf-8")


def test_cost_attributes_sessions_to_their_done_file(tmp_path):
    root, _ = _repo(tmp_path)
    base = tmp_path / "projects"
    folder = base / done.claude_project_dir_name(root)
    folder.mkdir(parents=True)
    _transcript(folder / "a.jsonl",
                f"- **{done.RELOAD_MARKER}** `export-csv` — Export", 3, 1000)
    _transcript(folder / "b.jsonl", "nothing relevant", 2, 500)
    other = base / "some-other-project"
    other.mkdir()
    _transcript(other / "c.jsonl", "export-csv", 5, 9)
    report = done.cost_report(root, base)
    e = report["done_files"]["export-csv"]
    assert report["transcripts"] == 2
    assert e["sessions"] == 1 and e["turns"] == 3
    assert e["context_per_turn_mean"] == 1010
    assert report["unattributed"]["sessions"] == 1
    assert "handoff_commit_share_pct" in e
    assert "export-csv" in done.format_cost(report)


def test_handoff_share_reads_commit_prefixes(tmp_path):
    root, path = _repo(tmp_path)
    for msg in ("ticket: ask the reviewer", "record: export landed"):
        path.write_text(path.read_text(encoding="utf-8") + "\n", encoding="utf-8")
        _git(root, "add", "-A")
        _git(root, "commit", "-q", "-m", msg)
    import datetime as dt
    share = done.handoff_share(root, dt.date(2000, 1, 1), dt.date.today())
    assert share["things_commits"] == 4 and share["handoff_commits"] == 1


@pytest.mark.parametrize("name,expected", [
    (r"C:\Users\a\Projects\Work", "C--Users-a-Projects-Work"),
])
def test_claude_folder_names(name, expected, monkeypatch):
    if os.name != "nt":
        pytest.skip("Windows path form")
    assert done.claude_project_dir_name(Path(name)) == expected


# ------------------------------------------------------- one yes, a graph

def _child(root: Path, cid: str, deps: list[str] | None = None,
           test: str = PASS_CMD, kind: str = "plan") -> Path:
    dep = f"dependencies: [{', '.join(deps)}]\n" if deps else ""
    block = (f"test_of_done:\n  command: \"{test}\"\n"
             "  guards: [tests/check_export.py]\n") if kind == "plan" else ""
    p = root / "things" / "plans" / f"{cid}.md"
    p.write_text(f"---\nid: {cid}\ntype: {kind}\nstatus: in-progress\n"
                 f"created: 2026-12-10\n{dep}{block}---\n\n# {cid}\n\n"
                 f"## Done looks like\n\n1. {cid} is done.\n\n"
                 "## Test of done\n\nPasses.\n", encoding="utf-8")
    return p


def _graph(tmp_path: Path):
    root, parent = _repo(tmp_path, agreed=False)
    parent.write_text(parent.read_text(encoding="utf-8").replace(
        "created: 2026-12-10\n", "created: 2026-12-10\n"
        "dependencies: [part-a, part-b, plain-note]\n", 1), encoding="utf-8")
    pa = _child(root, "part-a", ["part-deep"])
    pb = _child(root, "part-b")
    pd = _child(root, "part-deep")
    note = _child(root, "plain-note", ["part-hidden"], kind="insight")
    _child(root, "part-hidden")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "plan the graph")
    return root, parent, pa, pb, pd, note


def _agreed(p: Path) -> str:
    return done.agreement(p.read_text(encoding="utf-8"))[0]


def test_one_yes_agrees_the_parent_and_every_proposed_child(tmp_path):
    root, parent, pa, pb, pd, _ = _graph(tmp_path)
    r = _agree(root, "--by", "Pat", "--id", "export-csv")
    assert r.returncode == 0, r.stdout + r.stderr
    shas = {_agreed(p) for p in (parent, pa, pb, pd)}
    assert len(shas) == 1 and len(next(iter(shas))) == 40
    for p in (parent, pa, pb, pd):
        assert done.agreement(p.read_text(encoding="utf-8"))[1] == "Pat"
    assert "part-deep" in r.stdout and "done looks like" in r.stdout


def test_an_already_agreed_child_is_untouched(tmp_path):
    root, parent, pa, pb, pd, _ = _graph(tmp_path)
    r = _agree(root, "--by", "Lee", "--id", "part-b")
    assert r.returncode == 0
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "agree b")
    before = pb.read_bytes()
    assert _agree(root, "--by", "Pat", "--id", "export-csv").returncode == 0
    assert pb.read_bytes() == before
    assert done.agreement(pa.read_text(encoding="utf-8"))[1] == "Pat"


def test_dry_run_prints_every_covered_id_and_writes_nothing(tmp_path):
    root, parent, pa, pb, pd, _ = _graph(tmp_path)
    r = _agree(root, "--dry-run", "--id", "export-csv")
    assert r.returncode == 0, r.stdout + r.stderr
    for cid in ("export-csv", "part-a", "part-b", "part-deep"):
        assert cid in r.stdout
    assert PASS_CMD in r.stdout
    assert _git(root, "status", "--porcelain") == ""


def test_one_invalid_child_refuses_the_whole_batch(tmp_path):
    root, parent, pa, pb, pd, _ = _graph(tmp_path)
    pd.write_text(pd.read_text(encoding="utf-8") + "\nedit\n",
                  encoding="utf-8")   # uncommitted: single agree refuses it
    r = _agree(root, "--by", "Pat", "--id", "export-csv")
    assert r.returncode == 2 and "part-deep" in r.stdout
    for p in (parent, pa, pb, pd):
        assert _agreed(p) == ""


def test_a_dependency_that_is_not_a_done_file_is_skipped(tmp_path):
    root, parent, *_ = _graph(tmp_path)
    r = _agree(root, "--dry-run", "--id", "export-csv")
    assert "plain-note" not in r.stdout and "part-hidden" not in r.stdout
    assert _agree(root, "--by", "Pat", "--id", "export-csv").returncode == 0
    hidden = root / "things" / "plans" / "part-hidden.md"
    assert _agreed(hidden) == ""


def test_the_by_rule_holds_for_a_batch_in_an_agent_session(tmp_path):
    root, parent, pa, pb, pd, _ = _graph(tmp_path)
    r = _agree(root, "--id", "export-csv", env={"CLAUDECODE": "1"})
    assert r.returncode == 1 and "--by" in r.stdout
    for p in (parent, pa, pb, pd):
        assert _agreed(p) == ""
    r = _agree(root, "--by", "Pat", "--id", "export-csv",
               env={"CLAUDECODE": "1"})
    assert r.returncode == 0 and _agreed(pd) != ""
