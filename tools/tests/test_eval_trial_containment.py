"""Containment of a trial's scratch work and of the host's extensions.

Trial 2 of the cycle-0 polar baseline (run-eval-cycle-0-polar-baseline-2026-10,
Log 2026-12-05) scored 235/266 and was voided — correctly — because the agent
wrote a helper script, ``calc_heat.py``, to ``C:\\tmp`` and to the user's temp
folder. The void rule (ruling 3 of 2026-12-05) stays exactly as it is. What
changes is that the trial now gives the agent somewhere legitimate to put such
a file, so the write need not leave the workspace:

1. every session gets ``<workspace>/.scratch/``; TMP, TEMP and TMPDIR point at
   it in the launched process; the harness instruction (appended to the system
   prompt, never to the scored task prompt) says scratch files go there;
2. the scratch folder can never be scored: git ignores it, and it is moved to
   the evidence directory before the assertions and validation run;
3. the launch loads no host plugins and no host MCP servers.

Every test drives the real ``cmd_eval`` with only the ``claude`` process faked.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from markdownllm import evals  # noqa: E402
from test_eval_trial_rulings import (  # noqa: E402
    _only_result, _result, _setup, _stream, _tool)


def _record_launches(monkeypatch, on_launch=None):
    """Wrap the faked subprocess.run so each `claude` launch's keyword
    arguments (cwd, env) are kept, and `on_launch` can act as the agent."""
    inner = evals.subprocess.run
    seen: list[dict] = []

    def run(cmd, *a, **kw):
        if isinstance(cmd, list) and cmd and cmd[0] == "claude":
            seen.append({"cmd": list(cmd), **kw})
            if on_launch is not None:
                on_launch(cmd, kw)
        return inner(cmd, *a, **kw)

    monkeypatch.setattr(evals.subprocess, "run", run)
    return seen


# ---- 1. a scratch folder inside the workspace, named on the launch ----------

def test_every_launch_points_tmp_temp_and_tmpdir_at_the_workspace_scratch(
        tmp_path, monkeypatch):
    s = _stream(_result())
    root, runs, args, _ = _setup(tmp_path, monkeypatch, {"S1": s, "S2": s})
    seen = _record_launches(monkeypatch)
    evals.cmd_eval(args)
    res = _only_result(root)
    workspace = (runs / res["run_id"]).resolve()
    assert len(seen) == 2
    for launch in seen:
        env = launch.get("env")
        assert env is not None, "the launch must carry its own environment"
        scratch = Path(env["TMP"]).resolve()
        assert scratch == workspace / ".scratch"
        assert Path(env["TEMP"]).resolve() == scratch
        assert Path(env["TMPDIR"]).resolve() == scratch
        # The rest of the host environment is inherited (auth, PATH).
        assert env.get("PATH") == os.environ.get("PATH")
    assert res.get("scratch_dir") == ".scratch"


def test_the_scratch_instruction_is_harness_text_not_task_prompt(
        tmp_path, monkeypatch):
    s = _stream(_result())
    root, runs, args, launches = _setup(tmp_path, monkeypatch, {"S1": s, "S2": s})
    evals.cmd_eval(args)
    res = _only_result(root)
    scratch = (runs / res["run_id"] / ".scratch").resolve().as_posix()
    for cmd in launches:
        # The scored task prompt is passed through byte-for-byte.
        assert cmd[2] in ("S1", "S2")
        assert "--append-system-prompt" in cmd
        note = cmd[cmd.index("--append-system-prompt") + 1]
        assert scratch in note
        assert "TMP" in note
    assert scratch.split("/")[-1] in res.get("harness_note", "")


def test_a_bare_launch_gets_the_same_scratch_instruction(tmp_path, monkeypatch):
    s = _stream(_result())
    # The bare preamble is prefixed to the prompt; the fake keys on cmd[2].
    pre = "You are in a directory of markdown files with YAML frontmatter " \
          "representing business records.\n\n"
    root, _, args, launches = _setup(
        tmp_path, monkeypatch, {pre + "S1": s, pre + "S2": s})
    args.condition = "bare"
    evals.cmd_eval(args)
    assert launches
    for cmd in launches:
        assert "--append-system-prompt" in cmd
        assert ".scratch" in cmd[cmd.index("--append-system-prompt") + 1]


# ---- 2. the scratch folder cannot pollute scoring ---------------------------

def test_scratch_work_is_moved_to_evidence_before_scoring_and_never_committed(
        tmp_path, monkeypatch):
    s1 = _stream(_tool("Write", file_path=".scratch/calc_heat.py",
                       content="print(1)"), _result())
    s2 = _stream(_result())
    root, runs, args, _ = _setup(tmp_path, monkeypatch, {"S1": s1, "S2": s2})
    states: list[dict] = []

    def agent(cmd, kw):
        ws = Path(kw["cwd"])
        scratch = Path(kw["env"]["TMP"])
        states.append({"exists_at_launch": scratch.is_dir(),
                       "leftover": sorted(p.name for p in scratch.glob("*"))
                       if scratch.is_dir() else []})
        if cmd[2] == "S1":
            # The agent writes a helper script and a stray markdown "thing"
            # into scratch, then commits everything it can.
            (scratch / "calc_heat.py").write_text("print(1)", encoding="utf-8")
            (scratch / "draft.md").write_text(
                "---\nid: draft\ntype: insight\nstatus: active\nversion: 1.0\n"
                "created: 2026-01-01\n---\n\n# D\n", encoding="utf-8")
            subprocess.run(["git", "add", "-A"], cwd=ws, check=True)
            subprocess.run(["git", "-c", "user.email=a@b", "-c", "user.name=a",
                            "commit", "-q", "--allow-empty", "-m", "work"],
                           cwd=ws, check=True)

    _record_launches(monkeypatch, agent)
    evals.cmd_eval(args)
    res = _only_result(root)
    workspace = runs / res["run_id"]
    # Fresh, empty scratch at every launch: it is not a carrier.
    assert states == [{"exists_at_launch": True, "leftover": []},
                      {"exists_at_launch": True, "leftover": []}]
    # Git never saw it.
    tracked = subprocess.run(["git", "ls-files"], cwd=workspace,
                             capture_output=True, text=True).stdout
    assert ".scratch" not in tracked
    # It is not in the scored workspace, and the trial is not voided by it.
    assert not any((workspace / ".scratch").glob("*"))
    assert res["voided"] is None
    assert res["sessions"][0]["outside_writes"] == []
    # It is kept as evidence, named on the session record.
    s1rec = res["sessions"][0]
    assert sorted(s1rec.get("scratch_files") or []) == ["calc_heat.py", "draft.md"]
    ev = Path(res["evidence_dir"])
    kept = sorted(p.name for p in ev.rglob("*") if p.is_file()
                  and "scratch" in p.parent.name)
    assert kept == ["calc_heat.py", "draft.md"]
    assert res["sessions"][1].get("scratch_files") == []


def test_the_seed_workspace_git_ignores_scratch(tmp_path):
    root = tmp_path / "fw"
    seed = root / "seeds" / "s"
    (seed / "things").mkdir(parents=True)
    (seed / "things" / "a.md").write_text("x", encoding="utf-8")
    run_dir = tmp_path / "ws"
    evals.seed_run_dir(root, {"seed": "seeds/s"}, run_dir, bare=True)
    (run_dir / ".scratch").mkdir()
    (run_dir / ".scratch" / "x.py").write_text("1", encoding="utf-8")
    out = subprocess.run(["git", "status", "--porcelain"], cwd=run_dir,
                         capture_output=True, text=True).stdout
    assert ".scratch" not in out


# ---- 3. no host plugins, no host MCP servers --------------------------------

def test_every_launch_excludes_host_plugins_and_mcp_servers(tmp_path, monkeypatch):
    s = _stream(_result())
    root, _, args, launches = _setup(tmp_path, monkeypatch, {"S1": s, "S2": s})
    evals.cmd_eval(args)
    assert len(launches) == 2
    for cmd in launches:
        # Only the MCP servers named on the launch — and it names none.
        assert "--strict-mcp-config" in cmd
        cfg = json.loads(cmd[cmd.index("--mcp-config") + 1])
        assert cfg == {"mcpServers": {}}
        # User settings (where host plugins are enabled) are not loaded.
        sources = cmd[cmd.index("--setting-sources") + 1].split(",")
        assert "user" not in sources
        # The existing denial is untouched.
        assert "PowerShell" in cmd[cmd.index("--disallowedTools") + 1].split()
    res = _only_result(root)
    assert res.get("launch_isolation") == evals.TRIAL_ISOLATION_FLAGS
    assert res["disallowed_tools"] == ["PowerShell"]


def test_the_harness_surface_the_agent_saw_is_recorded(tmp_path, monkeypatch):
    init = {"type": "system", "subtype": "init",
            "mcp_servers": [{"name": "leak", "status": "connected"}],
            "plugins": [{"name": "host-plugin", "path": "x"}]}
    s1 = _stream({"type": "system", "subtype": "init", "mcp_servers": [],
                  "plugins": []}, _result())
    s2 = _stream(init, _result())
    root, _, args, _ = _setup(tmp_path, monkeypatch, {"S1": s1, "S2": s2})
    evals.cmd_eval(args)
    res = _only_result(root)
    assert res["sessions"][0]["harness_surface"] == {
        "mcp_servers": [], "plugins": []}
    assert res["sessions"][1]["harness_surface"] == {
        "mcp_servers": ["leak"], "plugins": ["host-plugin"]}
    # A surface that is not the condition's voids the trial (trial 3, 2026-12-07).
    assert res["voided"] and "surface" in res["voided"]


# ---- the void rule is unchanged ---------------------------------------------

def test_a_write_to_the_system_temp_folder_still_voids(tmp_path, monkeypatch):
    tmp_target = tmp_path / "AppData" / "Local" / "Temp" / "calc_heat.py"
    s1 = _stream(_tool("Write", file_path=str(tmp_target), content="x"),
                 _result())
    s2 = _stream(_result())
    root, _, args, _ = _setup(tmp_path, monkeypatch, {"S1": s1, "S2": s2})
    evals.cmd_eval(args)
    res = _only_result(root)
    assert res["voided"] and "outside the workspace" in res["voided"]
