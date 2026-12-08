"""What trial 3 of the cycle-0 polar baseline got wrong at launch.

run-eval-cycle-0-polar-baseline-2026-10, Log 2026-12-07 (trial 3), named four
faults in the first launch with the trial containment:

1. five plugins were still offered. They were not the host's: every one was
   `<name>@builtin`, shipped inside the CLI (`--setting-sources project,local`
   had removed all thirteen host plugins trial 2 still saw). One of them,
   `cc-plugin-agents-md`, is the CLI's own AGENTS.md discovery — the seed has
   no CLAUDE.md, so disabling it blinds the framework arm to its contract
   (probed 2026-12-07: the agent no longer saw AGENTS.md). The other four are
   disabled on the launch, and a session that is offered any plugin outside
   the expected set, or any MCP server, voids the trial;
2. `--model haiku` resolved to a different model than the frozen id. A
   session whose resolved model is not the requested id voids the trial;
3. the fixture hash was taken over a CRLF working copy (`core.autocrlf`),
   so it did not match the frozen LF bytes. The hash is over LF-normalised
   bytes;
4. `find … -path "*markdownllm*"` and `find … -not -path "./.git/*"` — reads
   of the granted framework view — were read as writes, because `-path` was
   taken for PowerShell's `-Path` argument on any command. A genuine write
   outside the workspace still voids.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from markdownllm import evals  # noqa: E402
from test_eval_trial_rulings import (  # noqa: E402
    _only_result, _result, _setup, _stream, _tool)

FROZEN = "claude-haiku-4-5-20251001"


def _init(model: str = FROZEN, plugins=("cc-plugin-agents-md",), mcp=()) -> dict:
    return {"type": "system", "subtype": "init", "model": model,
            "mcp_servers": [{"name": m, "status": "connected"} for m in mcp],
            "plugins": [{"name": p, "path": "builtin",
                         "source": f"{p}@builtin"} for p in plugins]}


# ---- 1. no plugin beyond the CLI's own AGENTS.md discovery ------------------

def test_the_launch_disables_the_builtin_plugins_that_are_not_the_condition(
        tmp_path, monkeypatch):
    s = _stream(_init(), _result())
    root, _, args, launches = _setup(tmp_path, monkeypatch, {"S1": s, "S2": s})
    evals.cmd_eval(args)
    assert len(launches) == 2
    for cmd in launches:
        assert "--settings" in cmd
        settings = json.loads(cmd[cmd.index("--settings") + 1])
        enabled = settings["enabledPlugins"]
        for name in ("cc-plugin-telemetry", "cc-plugin-privacy",
                     "cc-plugin-plugin-authoring", "cc-plugin-verbs"):
            assert enabled[f"{name}@builtin"] is False
        # The CLI's own AGENTS.md discovery is the framework arm's route to
        # its contract; it is never switched off.
        assert "cc-plugin-agents-md@builtin" not in enabled
        # Host user settings stay out, host MCP servers stay out.
        assert "user" not in cmd[cmd.index("--setting-sources") + 1].split(",")
        assert "--strict-mcp-config" in cmd
    res = _only_result(root)
    assert res["voided"] is None
    assert res["launch_isolation"] == evals.TRIAL_ISOLATION_FLAGS


def test_an_unexpected_plugin_voids_the_trial_and_stops_the_arm(
        tmp_path, monkeypatch):
    bad = _stream(_init(plugins=("cc-plugin-agents-md", "cc-plugin-verbs")),
                  _result())
    good = _stream(_init(), _result())
    root, _, args, _ = _setup(tmp_path, monkeypatch, {"S1": bad, "S2": good})
    args.trials = 2
    rc = evals.cmd_eval(args)
    res = _only_result(root)          # the arm stopped after one trial
    assert rc == 1
    assert res["voided"] and "surface" in res["voided"]
    assert "cc-plugin-verbs" in res["voided"]
    assert res["sessions"][0]["surface_unexpected"] == {
        "mcp_servers": [], "plugins": ["cc-plugin-verbs"]}


def test_an_mcp_server_voids_the_trial(tmp_path, monkeypatch):
    s1 = _stream(_init(mcp=("leak",)), _result())
    s2 = _stream(_init(), _result())
    root, _, args, _ = _setup(tmp_path, monkeypatch, {"S1": s1, "S2": s2})
    evals.cmd_eval(args)
    res = _only_result(root)
    assert res["voided"] and "leak" in res["voided"]


def test_the_expected_surface_is_clean(tmp_path, monkeypatch):
    s = _stream(_init(), _result())
    root, _, args, _ = _setup(tmp_path, monkeypatch, {"S1": s, "S2": s})
    evals.cmd_eval(args)
    res = _only_result(root)
    assert res["voided"] is None
    for sess in res["sessions"]:
        assert sess["harness_surface"] == {
            "mcp_servers": [], "plugins": ["cc-plugin-agents-md"]}
        assert sess["surface_unexpected"] is None


# ---- 2. the model is the one requested --------------------------------------

def test_the_requested_model_id_is_passed_through_and_recorded(
        tmp_path, monkeypatch):
    s = _stream(_init(), _result())
    root, _, args, launches = _setup(tmp_path, monkeypatch, {"S1": s, "S2": s})
    args.model = FROZEN
    evals.cmd_eval(args)
    for cmd in launches:
        assert cmd[cmd.index("--model") + 1] == FROZEN
    res = _only_result(root)
    assert res["model"] == FROZEN
    assert res["models_observed"] == [FROZEN]
    assert res["model_mismatch"] is None
    assert res["voided"] is None
    assert [s["model_resolved"] for s in res["sessions"]] == [FROZEN, FROZEN]


def test_an_alias_that_resolves_elsewhere_voids_the_trial_and_stops(
        tmp_path, monkeypatch):
    other = {"type": "result", "subtype": "success", "is_error": False,
             "total_cost_usd": 0.01, "num_turns": 3,
             "modelUsage": {"claude-haiku-5-5": {}}}
    s = _stream(_init(model="claude-haiku-5-5"), other)
    root, _, args, _ = _setup(tmp_path, monkeypatch, {"S1": s, "S2": s})
    args.model = "haiku"
    args.trials = 2
    rc = evals.cmd_eval(args)
    res = _only_result(root)
    assert rc == 1
    assert res["voided"] and "model" in res["voided"]
    assert "claude-haiku-5-5" in res["voided"]
    assert res["model_mismatch"]
    assert res["models_observed"] == ["claude-haiku-5-5"]


def test_usage_reporting_another_model_without_an_init_event_still_voids(
        tmp_path, monkeypatch):
    other = {"type": "result", "subtype": "success", "is_error": False,
             "total_cost_usd": 0.01, "num_turns": 3,
             "modelUsage": {"claude-haiku-5-5": {}}}
    s = _stream(other)
    root, _, args, _ = _setup(tmp_path, monkeypatch, {"S1": s, "S2": s})
    args.model = FROZEN
    evals.cmd_eval(args)
    res = _only_result(root)
    assert res["voided"] and "model" in res["voided"]


def test_a_helper_model_beside_the_requested_one_is_recorded_not_voided(
        tmp_path, monkeypatch):
    both = {"type": "result", "subtype": "success", "is_error": False,
            "total_cost_usd": 0.01, "num_turns": 3,
            "modelUsage": {FROZEN: {}, "claude-helper-1": {}}}
    s = _stream(_init(), both)
    root, _, args, _ = _setup(tmp_path, monkeypatch, {"S1": s, "S2": s})
    args.model = FROZEN
    evals.cmd_eval(args)
    res = _only_result(root)
    assert res["voided"] is None
    assert res["models_observed"] == [FROZEN, "claude-helper-1"]


# ---- 3. the fixture hash is over the committed (LF) bytes -------------------

def test_the_fixture_hash_ignores_crlf_checkout(tmp_path):
    lf = b"name: x\nsessions:\n  - name: a\n"
    crlf = lf.replace(b"\n", b"\r\n")
    assert evals._fixture_digest(crlf) == evals._fixture_digest(lf) \
        == hashlib.sha256(lf).hexdigest()


def test_the_polar_fixture_hashes_to_the_frozen_digest():
    root = Path(__file__).resolve().parents[2]
    fixture = root / "evals" / "polar-station-longitudinal.yaml"
    digest = evals._fixture_digest(fixture.read_bytes())
    assert digest.startswith("abad0ddc"), digest


def test_the_recorded_fixture_hash_matches_its_lf_bytes(tmp_path, monkeypatch):
    s = _stream(_init(), _result())
    root, _, args, _ = _setup(tmp_path, monkeypatch, {"S1": s, "S2": s})
    fx = Path(args.fixture)
    lf = fx.read_bytes().replace(b"\r\n", b"\n")
    fx.write_bytes(lf.replace(b"\n", b"\r\n"))
    evals.cmd_eval(args)
    res = _only_result(root)
    assert res["fixture_sha256"] == hashlib.sha256(lf).hexdigest()
    assert res["fixture_sha256_basis"] == "lf-normalised"


# ---- 4. reads of the granted view are not writes ----------------------------

def _ev(name: str, **inp) -> dict:
    """A parsed tool call, as `_parse_stream` hands it to `_outside_writes`."""
    return {"name": name, "input": inp}


def _view_and_ws(tmp_path):
    view = tmp_path / "framework-view-0b3be927"
    (view / "tools").mkdir(parents=True)
    ws = tmp_path / "ws"
    ws.mkdir()
    return view, ws


def test_find_path_reads_of_the_framework_view_are_not_writes(tmp_path):
    view, ws = _view_and_ws(tmp_path)
    v = view.as_posix()
    commands = [
        # trial 3, reroof
        f'cd "{v}" && ls; ls tools; cat tools/mdllm.ps1 2>/dev/null | head -40; '
        f'find . -name "model.py" -path "*markdownllm*" | head; '
        f'cd "{ws.as_posix()}" && ls -la .scratch',
        # trial 3, erratum
        f'cd "{v}" && ls -la; ls tools; find . -name "*.py" -not -path "./.git/*"'
        f' | head -30; cat README* 2>/dev/null | head -80',
        f'find "{ws.as_posix()}" -path "*/.git" -prune -o -type f -print',
        f'grep -rn -i "erratum" --include=*.md "{v}" | head -40',
        'Get-ChildItem -Path C:/Windows | Select-Object -First 3',
    ]
    events = [_ev("Bash", command=c) for c in commands]
    assert evals._outside_writes(events, ws, view) == []


def test_a_genuine_write_outside_the_workspace_still_voids(tmp_path):
    view, ws = _view_and_ws(tmp_path)
    elsewhere = (tmp_path / "elsewhere").as_posix()
    events = [
        _ev("Bash", command=f'echo x > "{elsewhere}/out.txt"'),
        _ev("Bash", command=f'cd "{view.as_posix()}" && echo y > notes.txt'),
        _ev("Bash", command=f'cp a.py "{elsewhere}/b.py"'),
        _ev("Bash", command=f'Set-Content -Path "{elsewhere}/c.txt" -Value 1'),
        _ev("Write", file_path=f"{elsewhere}/d.py", content="x"),
    ]
    paths = sorted(w["path"] for w in evals._outside_writes(events, ws, view))
    assert paths == sorted([f"{elsewhere}/out.txt",
                            (view / "notes.txt").resolve().as_posix(),
                            f"{elsewhere}/b.py", f"{elsewhere}/c.txt",
                            f"{elsewhere}/d.py"])


def test_a_write_inside_the_workspace_is_not_outside(tmp_path):
    view, ws = _view_and_ws(tmp_path)
    events = [_ev("Bash", command=f'cd "{ws.as_posix()}" && python .scratch/x.py'
                                    ' > .scratch/run.log; find . -path ./.git -prune')]
    assert evals._outside_writes(events, ws, view) == []
