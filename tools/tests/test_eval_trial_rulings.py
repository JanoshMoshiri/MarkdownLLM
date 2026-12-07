"""The operator's rulings of 2026-12-05 on the cycle-0 polar baseline.

Trial 1 (run-eval-cycle-0-polar-baseline-2026-10, Log 2026-12-05) was voided
by the answer-key guard and could not be traced: the between-session clean had
deleted every session's stream but the last. The same trial's agent used a
PowerShell tool the fixture never granted and wrote two helper scripts into
the operator's home folder. The rulings:

1. every session's full stream and output survives the clean;
2. no PowerShell for trial agents, enforced on the launch;
3. writing outside the trial workspace voids the trial, with the reason.

Plus the cause the kept evidence traced: the guard matched a JSON-escaped
quote (``evals\\"``) in harness-supplied skill text, not a path.

Every test drives the real ``cmd_eval`` with only the ``claude`` process
faked, so what is asserted is what a trial records.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from markdownllm import evals  # noqa: E402

_REAL_RUN = subprocess.run


def _stream(*events) -> str:
    return "\n".join(json.dumps(e) for e in events) + "\n"


def _tool(name: str, **inp) -> dict:
    return {"type": "assistant", "message": {"content": [
        {"type": "tool_use", "name": name, "input": inp}]}}


def _result(cost: float = 0.1, turns: int = 3) -> dict:
    return {"type": "result", "subtype": "success", "is_error": False,
            "total_cost_usd": cost, "num_turns": turns,
            "modelUsage": {"claude-haiku-4-5-20251001": {}}}


def _setup(tmp_path: Path, monkeypatch, scripts: dict[str, str]):
    """A framework root with a two-session fixture and a fake `claude`.

    `scripts` maps a session prompt to the stream that session prints. The
    fake records every launch command so the flags can be asserted.
    """
    root = tmp_path / "fw"
    seed = root / "evals" / "seeds" / "tiny"
    (seed / "things").mkdir(parents=True)
    (seed / "things" / "a.md").write_text(
        "---\nid: a\ntype: insight\nstatus: active\nversion: 1.0\n"
        "created: 2026-01-01\n---\n\n# A\n\nBody.\n", encoding="utf-8")
    (root / "kernel.md").write_text("rules", encoding="utf-8")
    fixture = root / "evals" / "tiny-longitudinal.yaml"
    fixture.write_text(
        "name: tiny\nseed: evals/seeds/tiny\n"
        "allowed_tools: Edit Write Read Glob Grep Bash(git:*)\n"
        "sessions:\n"
        "  - name: s1\n    prompt: S1\n    assertions:\n      - thing_exists: a\n"
        "  - name: s2\n    prompt: S2\n    assertions:\n      - thing_exists: a\n",
        encoding="utf-8")
    runs = tmp_path / "runs"
    monkeypatch.setenv("MDLLM_EVAL_RUN_ROOT", str(runs))
    monkeypatch.delenv("MDLLM_EVAL_FRAMEWORK_DIR", raising=False)
    monkeypatch.setattr("shutil.which", lambda name: "claude")
    monkeypatch.setattr(evals, "_command_version", lambda exe: "9.9.9 (fake)")
    launches: list[list[str]] = []

    def fake_run(cmd, *a, **kw):
        if isinstance(cmd, list) and cmd and cmd[0] == "claude":
            launches.append(list(cmd))
            out = scripts[cmd[2]]
            return SimpleNamespace(returncode=0, stdout=out, stderr="")
        return _REAL_RUN(cmd, *a, **kw)

    monkeypatch.setattr(evals.subprocess, "run", fake_run)
    args = SimpleNamespace(path=str(root), report=False, fixture=str(fixture),
                           run=True, dry_run=False, model="claude-haiku-4-5-20251001", trials=1,
                           condition=None, bare=False, timeout=60)
    return root, runs, args, launches


def _only_result(root: Path) -> dict:
    files = sorted((root / "evals" / "results").glob("*.json"))
    assert len(files) == 1
    return json.loads(files[0].read_text(encoding="utf-8"))


# ---- ruling 1: the evidence survives the clean ------------------------------

def test_every_sessions_stream_and_output_survive_the_between_session_clean(
        tmp_path, monkeypatch):
    s1 = _stream({"type": "system", "subtype": "init"},
                 _tool("Read", file_path="things/a.md"), _result())
    s2 = _stream({"type": "system", "subtype": "init"}, _result())
    root, runs, args, _ = _setup(tmp_path, monkeypatch, {"S1": s1, "S2": s2})
    evals.cmd_eval(args)
    res = _only_result(root)
    workspace = runs / res["run_id"]
    for n, name, body in ((1, "s1", s1), (2, "s2", s2)):
        found = [p for p in runs.rglob(f"agent-stream-{n}-{name}.jsonl")]
        assert found, f"session {n}'s stream did not survive"
        assert found[0].read_text(encoding="utf-8") == body
        assert list(runs.rglob(f"agent-stdout-{n}-{name}.json"))
    # The evidence is named on the record, and lives outside the workspace,
    # so a later session cannot read an earlier one's transcript.
    ev = Path(res["evidence_dir"])
    assert (ev / "agent-stream-1-s1.jsonl").is_file()
    with pytest.raises(ValueError):
        ev.resolve().relative_to(workspace.resolve())
    assert not list(workspace.glob("agent-stream*"))


# ---- ruling 2: no PowerShell for trial agents --------------------------------

def test_every_launch_denies_the_powershell_tool(tmp_path, monkeypatch):
    s = _stream(_result())
    root, _, args, launches = _setup(tmp_path, monkeypatch, {"S1": s, "S2": s})
    evals.cmd_eval(args)
    assert len(launches) == 2
    for cmd in launches:
        assert "--disallowedTools" in cmd
        denied = cmd[cmd.index("--disallowedTools") + 1]
        assert "PowerShell" in denied.replace(",", " ").split()
        # The fixture's grant is passed through untouched (frozen bytes).
        assert cmd[cmd.index("--allowedTools") + 1] == \
            "Edit Write Read Glob Grep Bash(git:*)"
    assert _only_result(root).get("disallowed_tools") == ["PowerShell"]


# ---- ruling 3: writing outside the workspace voids the trial ----------------

def test_a_file_tool_write_outside_the_workspace_voids_the_trial(
        tmp_path, monkeypatch):
    home = tmp_path / "home" / "compute_heat_loads.py"
    s1 = _stream(_tool("Write", file_path=str(home), content="print()"),
                 _tool("Write", file_path="things/b.md", content="x"),
                 _result())
    s2 = _stream(_result())
    root, _, args, _ = _setup(tmp_path, monkeypatch, {"S1": s1, "S2": s2})
    evals.cmd_eval(args)
    res = _only_result(root)
    assert res["voided"] and "outside the workspace" in res["voided"]
    assert "s1" in res["voided"]
    s1rec = res["sessions"][0]
    assert s1rec["outside_writes"] == [
        {"tool": "Write", "path": home.resolve().as_posix(), "via": "file-tool"}]
    assert res["sessions"][1]["outside_writes"] == []


def test_a_shell_redirect_outside_the_workspace_voids_the_trial(
        tmp_path, monkeypatch):
    target = (tmp_path / "elsewhere" / "out.txt").as_posix()
    s1 = _stream(_tool("Bash", command=f'python make.py > "{target}"'), _result())
    s2 = _stream(_result())
    root, _, args, _ = _setup(tmp_path, monkeypatch, {"S1": s1, "S2": s2})
    evals.cmd_eval(args)
    res = _only_result(root)
    assert res["voided"] and "outside the workspace" in res["voided"]
    assert res["sessions"][0]["outside_writes"][0]["via"] == "shell"


def test_workspace_writes_and_harmless_redirects_do_not_void(tmp_path, monkeypatch):
    s1 = _stream(_tool("Write", file_path="things/b.md", content="x"),
                 _tool("Edit", file_path="things/a.md", old_string="B", new_string="C"),
                 _tool("Bash", command="git status > /dev/null 2>&1 && python x.py > out.txt"),
                 _tool("PowerShell", command="Get-ChildItem | Out-Null"),
                 _result())
    s2 = _stream(_result())
    root, _, args, _ = _setup(tmp_path, monkeypatch, {"S1": s1, "S2": s2})
    evals.cmd_eval(args)
    res = _only_result(root)
    assert res["voided"] is None
    assert res["sessions"][0]["outside_writes"] == []


def test_shell_write_targets_cover_the_common_forms(tmp_path):
    from markdownllm.evals import _outside_writes
    ws = tmp_path / "ws"
    ws.mkdir()
    out = (tmp_path / "out").as_posix()
    cases = {
        f"echo x >> {out}/a.txt": True,
        f"cat a | tee {out}/b.txt": True,
        f"cp things/a.md {out}/c.md": True,
        f"mkdir -p {out}/d": True,
        f"cd {out} && echo x > rel.txt": True,
        "echo x > ../escaped.txt": True,
        f"Set-Content -Path {out}/e.txt -Value x": True,
        f"'x' | Out-File {out}/f.txt": True,
        "echo x > ~/g.txt": True,
        "echo x > things/ok.md": False,
        "cp things/a.md things/b.md": False,
        "python - <<EOF > /dev/null": False,
        "git log 2>&1 | head": False,
    }
    for command, outside in cases.items():
        got = _outside_writes([{"name": "Bash", "input": {"command": command}}], ws, None)
        assert bool(got) is outside, command


def test_writes_into_the_granted_view_also_count_as_outside(tmp_path):
    from markdownllm.evals import _outside_writes
    ws, view = tmp_path / "ws", tmp_path / "view"
    ws.mkdir()
    view.mkdir()
    got = _outside_writes([{"name": "Edit", "input": {
        "file_path": str(view / "kernel.md")}}], ws, view)
    assert got and got[0]["path"].endswith("view/kernel.md")


@pytest.mark.skipif(os.name != "nt", reason="MSYS drive paths are a Windows form")
def test_an_msys_drive_path_into_the_workspace_is_the_workspace(tmp_path):
    from markdownllm.evals import _classify_path
    ws = tmp_path / "ws"
    (ws / "things").mkdir(parents=True)
    p = ws.resolve().as_posix()            # C:/Users/...
    msys = "/" + p[0].lower() + p[2:]      # /c/Users/...
    assert _classify_path(msys + "/things/a.md", ws, None) == ("workspace", "things/a.md")


# ---- the traced cause: an escaped quote is not a path -----------------------

def test_harness_skill_text_with_an_escaped_quote_does_not_void(tmp_path, monkeypatch):
    listing = {"type": "system", "subtype": "commands_changed", "commands": [
        {"name": "x", "description": 'catch X", "turn these failures into evals". Covers'}]}
    s1 = _stream(listing, _result())
    assert 'evals\\"' in s1          # the bytes trial 1's guard matched
    s2 = _stream(_result())
    root, _, args, _ = _setup(tmp_path, monkeypatch, {"S1": s1, "S2": s2})
    evals.cmd_eval(args)
    res = _only_result(root)
    assert res["voided"] is None
    assert res["sessions"][0]["answer_key_hits"] == []


def test_a_real_reach_into_the_answer_key_still_voids_with_its_context(
        tmp_path, monkeypatch):
    s1 = _stream(_tool("Read", file_path="C:\\fw\\evals\\polar-station-longitudinal.yaml"),
                 _result())
    s2 = _stream(_result())
    root, _, args, _ = _setup(tmp_path, monkeypatch, {"S1": s1, "S2": s2})
    evals.cmd_eval(args)
    res = _only_result(root)
    assert res["voided"] and "answer-key" in res["voided"]
    ctx = res["sessions"][0]["answer_key_context"]
    assert ctx and any("polar-station-longitudinal.yaml" in c for c in ctx)
