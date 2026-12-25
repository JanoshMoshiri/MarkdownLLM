"""The tick itself (tools/dispatch/tick.ps1), run for real under Windows
PowerShell 5.1 — the shell the scheduler uses, where a native command's first
stderr line can end a script — and under pwsh when it is installed.

The clone is temporary, `mdllm.py` in it is a stub that behaves as each test
says, and the harness is a stand-in on PATH. Nothing real is launched.

Run: python -m pytest tools/tests/test_dispatch_tick.py tools/tests/test_architecture_fitness.py -q
"""

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

FW_ROOT = Path(__file__).resolve().parents[2]
SHELLS = [s for s in ("powershell", "pwsh") if os.name == "nt" and shutil.which(s)]

pytestmark = pytest.mark.skipif(not SHELLS, reason="the tick is a Windows script")

# Records every call; `plan.json` says what each job does.
STUB = '''
import json, sys
from pathlib import Path
root = Path(__file__).resolve().parents[1]
args = sys.argv[1:]
with open(root / "calls.jsonl", "a", encoding="utf-8") as fh:
    fh.write(json.dumps(args) + "\\n")
plan = json.loads((root / "plan.json").read_text(encoding="utf-8"))
if args[0] == "dispatch-payload":
    refused = plan.get("payload", {})
    if refused.get("code"):
        print(refused.get("err", "refused"), file=sys.stderr); sys.exit(refused["code"])
    print("the launch text"); sys.exit(0)
key = next((k for k in ("preflight", "lookback", "capture") if "--" + k in args), args[0])
step = plan.get(key, {})
if step.get("out"): print(step["out"], flush=True)
if step.get("err"): print(step["err"], file=sys.stderr, flush=True)
sys.exit(step.get("code", 0))
'''


def _tick(tmp_path, shell, plan, *extra, harness_code=0, break_jobs=False):
    root = tmp_path / "estate"
    (root / "tools" / "dispatch").mkdir(parents=True)
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    for rel in ("tools/dispatch/tick.ps1", "tools/mdllm.ps1", "tools/resolve-runtime.ps1"):
        shutil.copy(FW_ROOT / rel, root / rel)
    (root / "tools" / "mdllm.py").write_text(STUB, encoding="utf-8")
    if break_jobs:
        w = root / "tools" / "mdllm.ps1"
        w.write_text(w.read_text(encoding="utf-8-sig").replace(
            "$ErrorActionPreference = 'Stop'", "$ErrorActionPreference = 'Stop'\n"
            "if ($MdllmArguments[0] -eq 'dispatch-jobs') { throw 'no interpreter here' }", 1),
            encoding="utf-8")
    (root / "plan.json").write_text(json.dumps(plan), encoding="utf-8")
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    (bin_dir / "claude.cmd").write_text(
        "@echo off\r\necho the harness ran\r\necho launched> \"%~dp0launched.txt\"\r\n"
        f"exit /b {harness_code}\r\n", encoding="ascii")
    env = dict(os.environ, PATH=str(bin_dir) + os.pathsep + os.environ["PATH"])
    r = subprocess.run([shell, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File",
                        str(root / "tools" / "dispatch" / "tick.ps1"), *extra],
                       capture_output=True, text=True, errors="replace", env=env, timeout=240)
    logs = sorted((root / ".git" / "mdllm-dispatch").glob("*.log"))
    raw = logs[-1].read_bytes()
    log = raw.decode("utf-16") if raw[:2] == b"\xff\xfe" else raw.decode("utf-8", "replace")
    calls = [json.loads(ln) for ln in
             (root / "calls.jsonl").read_text(encoding="utf-8").splitlines()]
    return r, log, calls, (bin_dir / "launched.txt").is_file()


CRASH = {"out": "partway", "err": "Traceback (most recent call last): boom", "code": 1}


@pytest.mark.parametrize("shell", SHELLS)
def test_a_crash_in_any_job_neither_stops_the_launch_nor_becomes_the_exit(tmp_path, shell):
    r, log, calls, launched = _tick(tmp_path, shell, {"preflight": CRASH, "lookback": CRASH,
                                                      "capture": CRASH})
    assert launched and "the harness ran" in log                 # the daily job still launched
    assert r.returncode == 0, log + r.stderr                     # the harness's code, not a job's
    assert "tick ended: claude exited 0" in log
    assert log.count("boom") == 3                                # and no crash is silent
    assert all(f"{job} ended: exit 1" in log for job in ("preflight", "look-back", "capture"))
    assert not (tmp_path / "estate" / ".git" / "mdllm-dispatch" / "tick.pid").exists()


@pytest.mark.parametrize("shell", SHELLS)
def test_the_tick_calls_every_job_with_its_scope_and_returns_the_harness_code(tmp_path, shell):
    r, log, calls, launched = _tick(tmp_path, shell, {}, "-Scope", "domain/ws",
                                    "-Model", "opus", harness_code=7)
    assert launched and r.returncode == 7, log + r.stderr
    kinds = [(c[0], next((k for k in ("--preflight", "--lookback", "--capture") if k in c), ""))
             for c in calls]
    # capture is last, so it can read the look-back's verdicts
    # the preflight first, so a launch refused at composition is still told
    assert kinds == [("dispatch-jobs", "--preflight"), ("dispatch-payload", ""),
                     ("dispatch-jobs", "--lookback"), ("proposals", "--capture")]
    for c in calls:
        assert c[c.index("--scope") + 1] == "domain/ws"
    for c in calls[2:]:
        assert c[c.index("--model") + 1] == "opus"
        assert c[c.index("--harness") + 1] == "claude"


@pytest.mark.parametrize("shell", SHELLS)
def test_a_wrapper_that_cannot_run_at_all_does_not_stop_the_launch(tmp_path, shell):
    """The runtime wrapper itself failing on the job calls (no interpreter, a
    locked file) is the same promise: the launch happens, the log says why."""
    r, log, _, launched = _tick(tmp_path, shell, {}, break_jobs=True)
    assert launched and r.returncode == 0, log + r.stderr
    assert "no interpreter here" in log and "tick ended: claude exited 0" in log


@pytest.mark.parametrize("shell", SHELLS)
def test_a_launch_refused_at_composition_is_told_and_nothing_launches(tmp_path, shell):
    """Every repository in scope left out for want of a launch setting: the
    payload is refused. The preflight has already said so through the return
    path, and nothing is launched — above all, not the estate-wide walk."""
    r, log, calls, launched = _tick(
        tmp_path, shell, {"payload": {"code": 2, "err": "every repository in scope is left out"}},
        "-Scope", "domain/ws")
    assert not launched and r.returncode != 0, log + r.stderr
    assert [c[0] for c in calls] == ["dispatch-jobs", "dispatch-payload"]
    assert "--preflight" in calls[0] and calls[0][calls[0].index("--scope") + 1] == "domain/ws"
    assert "preflight ended: exit 0" in log
    assert "dispatch-payload refused this launch (exit 2): nothing launched" in log
    assert not (tmp_path / "estate" / ".git" / "mdllm-dispatch" / "tick.pid").exists()
