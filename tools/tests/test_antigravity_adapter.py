"""The Antigravity adapter: the test of done for `antigravity-adapter`.

Done looks like (things/plans/antigravity-adapter.md), in the operator's
words: the flow works as it is expected to work in an Antigravity session,
and installing asks whether you will use Antigravity. This file checks items
1 to 5 without a signed-in Antigravity; item 6 is a live session recorded
under `evidence/`.

What Antigravity does is taken from the probe rounds
(`evidence/antigravity-cli-hook-probes-2026-12-18.md`), not from guesses:

- hooks live in `.agents/hooks.json`, keyed by a hook NAME; each name maps
  events to handlers. `SessionStart` takes a flat list of handlers;
  `PreToolUse` and `PostToolUse` take matcher groups.
- a handler is one `command`, run by `cmd /c` on Windows and `sh -c`
  elsewhere, with the folder holding `hooks.json` as its working directory.
- input is camelCase JSON on stdin: the shell tool is `run_command` with
  `toolCall.args.CommandLine`; the write tools are `write_file` and
  `edit_file`.
- output is strict JSON on stdout: `injectSteps[].systemMessage.systemMessage`
  injects context, `overwriteResult` replaces a tool's result, and
  `{"decision": "deny", "reason": ...}` blocks a tool call.

The end-to-end cases run the rendered command itself, on the platform's own
shell, against a scratch domain with the git hooks installed.

Run: python -m pytest tools/tests/test_antigravity_adapter.py -q
"""

from __future__ import annotations

import base64
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from markdownllm import adapters  # noqa: E402
from markdownllm import harness_ports as hp  # noqa: E402
from markdownllm import lifecycle_runner as lr  # noqa: E402
from markdownllm.adapter_install import (  # noqa: E402
    apply_install, preflight_install, target_for_adapter)
from markdownllm.adapters.antigravity import (  # noqa: E402
    ANTIGRAVITY, HOOKS_PATH, MEMBER)
from markdownllm.scaffold import install_hook  # noqa: E402

from corpus_harness import _sync_git, thing_text, write  # noqa: E402

FW_ROOT = Path(__file__).resolve().parents[2]
MDLLM = FW_ROOT / "tools" / "mdllm.py"
CTX = hp.HarnessContext("../..")
CMD_LIMIT = 8191  # cmd.exe's command-line ceiling
MOMENTS = ("session-start", "post-write", "pre-commit")


# ------------------------------------------------------------------ helpers

def _hooks(ctx: hp.HarnessContext = CTX) -> dict:
    rendered = ANTIGRAVITY.render(ctx)
    assert set(rendered) == {HOOKS_PATH}
    return json.loads(rendered[HOOKS_PATH].decode("utf-8"))


def _handler(hooks: dict, moment: str) -> dict:
    events = hooks[MEMBER]
    if moment == "session-start":
        return events["SessionStart"][0]
    event = "PostToolUse" if moment == "post-write" else "PreToolUse"
    return events[event][0]["hooks"][0]


def _parts(command: str) -> tuple[str, str]:
    sh_part, sep, cmd_part = command.partition(" #& ")
    assert sep, command
    return sh_part, cmd_part


def _decoded_windows(cmd_part: str) -> str:
    encoded = re.search(r"-EncodedCommand (\S+)", cmd_part)
    assert encoded, cmd_part
    return base64.b64decode(encoded.group(1)).decode("utf-16-le")


def _payload(event: str, root: Path, **extra) -> str:
    """An Antigravity hook payload, shaped as the probes recorded it."""
    data = {
        "conversationId": "00000000-0000-0000-0000-000000000000",
        "workspacePaths": [str(root)],
        "transcriptPath": str(root / "transcript.jsonl"),
        "artifactDirectoryPath": str(root / "artifacts"),
        "modelName": "gemini-test",
        "lastUserInput": "test",
        "hookEventName": event,
        "cwd": str(root),
    }
    data.update(extra)
    return json.dumps(data)


def _run_command(root: Path, command_line: str) -> str:
    return _payload("PreToolUse", root, stepIdx=3, toolCall={
        "id": "call_1", "name": "run_command",
        "args": {"CommandLine": command_line, "WaitMsBeforeAsync": 5000}})


def _write_file(root: Path, path: str) -> str:
    return _payload("PostToolUse", root, stepIdx=4, toolCall={
        "id": "call_2", "name": "write_file",
        "args": {"Path": path, "Content": "x"}})


def _sh() -> str | None:
    found = shutil.which("sh")
    if found:
        return found
    exec_path = subprocess.run(["git", "--exec-path"], capture_output=True,
                               text=True).stdout.strip()
    if exec_path:
        for candidate in (Path(exec_path).parents[2] / "usr" / "bin" / "sh.exe",
                          Path(exec_path).parents[2] / "bin" / "sh.exe"):
            if candidate.is_file():
                return str(candidate)
    return None


def _carriers() -> list[str]:
    """The shells Antigravity runs a hook command with, as far as this machine
    has them: cmd on Windows, sh wherever one exists."""
    found = []
    if os.name == "nt":
        found.append("cmd")
    if _sh():
        found.append("sh")
    return found


def _fire(root: Path, command: str, stdin: str, carrier: str,
          env: dict | None = None) -> str:
    """Run one rendered hook command the way Antigravity does: in the folder
    holding hooks.json, through the platform shell, stdin in, stdout out."""
    cwd = root / ".agents"
    cwd.mkdir(exist_ok=True)
    if carrier == "cmd":
        args: object = 'cmd.exe /d /s /c "' + command + '"'
    else:
        sh = _sh()
        args = [sh, "-c", command]
        # Where Antigravity runs the sh half, `sh` is on PATH (POSIX). The
        # shell found here may not be (Git's sh.exe found by its install
        # path from PowerShell), and the hook execs `sh` by name.
        env = dict(os.environ if env is None else env)
        env["PATH"] = os.path.dirname(sh) + os.pathsep + env.get("PATH", "")
    result = subprocess.run(args, cwd=cwd, input=stdin, capture_output=True,
                            encoding="utf-8", errors="replace", timeout=300,
                            env=env)
    assert result.returncode == 0, (result.stdout, result.stderr)
    return result.stdout.strip()


# ------------------------------------------------------------ the fixture

SURFACE_ID = "a-rule"
SURFACE_REL = f"things/{SURFACE_ID}.md"
PLAN_ID = "finished-plan"
NOTE_REL = "things/a-note.md"
SCHEMA = {
    "schema_version": 1,
    "domain": "antigravity-scratch",
    "options": {"git_gate": "block"},
    "types": {
        "plan": {"statuses": ["not-started", "in-progress", "completed",
                              "cancelled"],
                 "terminal_statuses": ["completed", "cancelled"]},
        "note": {"statuses": ["active", "archived"],
                 "terminal_statuses": ["archived"]},
    },
}


def _surface(body: str) -> str:
    meta = {"id": SURFACE_ID, "type": "insight", "status": "active",
            "created": "2026-12-01"}
    return thing_text(yaml.safe_dump(meta, sort_keys=False),
                      body=f"# A rule\n\n{body}\n")


def _note(body: str) -> str:
    meta = {"id": "a-note", "type": "note", "status": "active",
            "created": "2026-12-01",
            "linked_things": [{"id": SURFACE_ID, "relation": "references"}]}
    return thing_text(yaml.safe_dump(meta, sort_keys=False),
                      body=f"# A note\n\n{body}\n")


def _git(root: Path, *args: str) -> None:
    result = _sync_git(root, *args)
    assert result.returncode == 0, (args, result.stdout, result.stderr)


def _commit(root: Path, message: str) -> None:
    result = subprocess.run(["git", "commit", "-q", "-m", message], cwd=root,
                            capture_output=True, text=True, timeout=300)
    assert result.returncode == 0, (result.stdout, result.stderr)


@pytest.fixture
def domain(tmp_path: Path) -> Path:
    """A scratch domain with the git hooks installed and the Antigravity
    adapter's hooks rendered against this framework checkout."""
    root = tmp_path / "scratch-domain"
    root.mkdir()
    _git(root, "init", "-q")
    _git(root, "config", "user.email", "fixture@example.com")
    _git(root, "config", "user.name", "fixture")
    write(root, "AGENTS.md", "---\nname: scratch\n---\n\n# Scratch domain\n")
    write(root, "_schema.yaml", yaml.safe_dump(SCHEMA, sort_keys=False))
    write(root, SURFACE_REL, _surface("Every handoff names its next seat."))
    write(root, NOTE_REL, _note("Seat A applies the rule."))
    install_hook(root)
    _git(root, "add", "-A")
    _commit(root, "create: the scratch domain")
    return root


def _context_for(root: Path) -> hp.HarnessContext:
    return hp.HarnessContext(Path(os.path.relpath(FW_ROOT, root)).as_posix())


def _command_for(root: Path, moment: str) -> str:
    return _handler(_hooks(_context_for(root)), moment)["command"]


# ============================================== 1. install asks, and is safe

def test_antigravity_is_a_registered_harness_scaffold_offers():
    assert "antigravity" in adapters.names()
    assert "antigravity" in adapters.selection_choices()
    assert adapters.selection("antigravity") == ("antigravity",)
    assert adapters.get("antigravity") is ANTIGRAVITY


def test_render_owns_one_named_hook_in_the_agents_hook_file():
    hooks = _hooks()
    assert list(hooks) == [MEMBER]
    events = hooks[MEMBER]
    assert set(events) == {"SessionStart", "PostToolUse", "PreToolUse"}
    assert len(events["SessionStart"]) == 1
    assert "matcher" not in events["SessionStart"][0]  # flat, not grouped
    assert [g["matcher"] for g in events["PostToolUse"]] == ["write_file|edit_file"]
    assert [g["matcher"] for g in events["PreToolUse"]] == ["run_command"]
    for moment in MOMENTS:
        handler = _handler(hooks, moment)
        assert handler["type"] == "command"
        assert isinstance(handler["timeout"], int) and handler["timeout"] > 0


@pytest.mark.parametrize("moment", MOMENTS)
def test_each_command_serves_both_shells_and_enters_the_runner_once(moment):
    command = _handler(_hooks(), moment)["command"]
    assert len(command) < CMD_LIMIT
    assert "\n" not in command  # sh would end the comment at a newline
    sh_part, cmd_part = _parts(command)
    # cmd.exe must reach the `&` with the sh half doing nothing it can act on.
    assert not set(sh_part) & set("&|<>^%")
    assert sh_part.startswith("exec sh ")
    assert f" {moment} " in sh_part + " "
    windows = _decoded_windows(cmd_part)
    assert windows.count(f"harness-event antigravity {moment}") == 1


def test_install_keeps_the_operators_own_hooks_and_is_repeatable(tmp_path):
    operator = {"lint-checker": {"PostToolUse": [{"matcher": "run_command",
                "hooks": [{"type": "command", "command": "./lint.sh"}]}]}}
    path = tmp_path / HOOKS_PATH
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps(operator, indent=2) + "\n", encoding="utf-8")
    target = target_for_adapter(ANTIGRAVITY, CTX)
    apply_install(preflight_install(tmp_path, [target]))
    installed = json.loads(path.read_text(encoding="utf-8"))
    assert installed["lint-checker"] == operator["lint-checker"]
    assert installed[MEMBER] == _hooks()[MEMBER]
    again = preflight_install(tmp_path, [target])
    assert not again.refused
    assert {d.action for d in again.decisions} == {"no-op"}


def test_inspect_reads_the_install_back_as_current_then_stale(tmp_path):
    target = target_for_adapter(ANTIGRAVITY, CTX)
    apply_install(preflight_install(tmp_path, [target]))
    fragment = ANTIGRAVITY.inspect(tmp_path, CTX).fragments[0]
    assert fragment.present and fragment.current is True
    assert set(fragment.intents_realised) == set(MOMENTS)
    path = tmp_path / HOOKS_PATH
    hooks = json.loads(path.read_text(encoding="utf-8"))
    hooks[MEMBER]["PreToolUse"][0]["matcher"] = "view_file"
    path.write_text(json.dumps(hooks), encoding="utf-8")
    assert ANTIGRAVITY.inspect(tmp_path, CTX).fragments[0].current is False


# ===================================== 2-3. what the agent reads and is refused

def test_session_start_is_injected_as_a_system_message():
    out = json.loads(ANTIGRAVITY.format_lifecycle_output(
        "session-start", "the digest", True))
    assert out == {"injectSteps": [
        {"systemMessage": {"systemMessage": "the digest"}}]}


def test_post_write_is_quiet_on_a_pass_and_attached_to_the_write_on_a_fail():
    assert ANTIGRAVITY.format_lifecycle_output("post-write", "ok", True) == ""
    out = json.loads(ANTIGRAVITY.format_lifecycle_output(
        "post-write", "an Error", False))
    assert list(out) == ["overwriteResult"]
    assert "an Error" in out["overwriteResult"]


def test_the_gate_allows_in_silence_and_refuses_with_its_reason():
    assert ANTIGRAVITY.format_lifecycle_output("pre-commit", "x", True) == ""
    out = json.loads(ANTIGRAVITY.format_lifecycle_output(
        "pre-commit", "walk `a-rule`", False))
    assert out["decision"] == "deny"
    assert "walk `a-rule`" in out["reason"]
    assert set(out) == {"decision", "reason"}  # protojson: no unknown keys


def test_the_runner_reads_antigravity_shell_calls_as_the_gate_does(tmp_path):
    def applies(stdin: str) -> bool:
        return lr.gate_applies(ANTIGRAVITY.normalize_hook_input(stdin))
    assert applies(_run_command(tmp_path, "git commit -m x"))
    assert applies(_run_command(tmp_path, "git add -A && git commit -qm x"))
    assert not applies(_run_command(tmp_path, "git status"))
    assert not applies(_run_command(tmp_path, "git log | grep commit"))
    assert not applies(_write_file(tmp_path, "things/a.md"))
    assert not applies("")


@pytest.mark.parametrize("carrier", _carriers())
def test_a_new_session_gets_the_digest(domain, carrier):
    out = _fire(domain, _command_for(domain, "session-start"),
                _payload("SessionStart", domain), carrier)
    message = json.loads(out)["injectSteps"][0]["systemMessage"]["systemMessage"]
    assert "[steps: estate-sync=" in message
    assert "session-start" in message


@pytest.mark.parametrize("carrier", _carriers())
def test_a_definition_change_is_refused_until_its_walk_is_recorded(
        domain, carrier):
    gate = _command_for(domain, "pre-commit")
    assert _fire(domain, gate, _run_command(domain, "git commit -m x"),
                 carrier) == ""
    write(domain, SURFACE_REL,
          _surface("Every handoff names its next seat and its deadline."))
    _git(domain, "add", "-A")
    assert _fire(domain, gate, _run_command(domain, "git status"),
                 carrier) == ""
    refused = json.loads(_fire(domain, gate, _run_command(
        domain, "git commit -m 'update: the rule'"), carrier))
    assert refused["decision"] == "deny"
    assert f"`{SURFACE_ID}`" in refused["reason"]
    raised = subprocess.run([sys.executable, str(MDLLM), "cues", str(domain),
                             "--staged", "--raise"], cwd=domain,
                            capture_output=True, text=True, timeout=300)
    assert raised.returncode == 0, raised.stdout + raised.stderr
    _git(domain, "add", "-A")
    assert _fire(domain, gate, _run_command(
        domain, "git commit -m 'update: the rule, cue raised'"), carrier) == ""


@pytest.mark.parametrize("carrier", _carriers())
def test_a_session_end_commit_is_refused_until_the_reckoning_closes(
        domain, carrier):
    meta = {"id": PLAN_ID, "type": "plan", "status": "in-progress",
            "created": "2026-12-01"}
    write(domain, f"things/{PLAN_ID}.md", thing_text(
        yaml.safe_dump(meta, sort_keys=False),
        body="# A finished plan\n\n- [x] one\n- [x] two\n"))
    _git(domain, "add", "-A")
    _commit(domain, "create: a plan, all boxes ticked")
    write(domain, NOTE_REL, _note("Seat A applies the rule, twice."))
    _git(domain, "add", "-A")
    gate = _command_for(domain, "pre-commit")
    assert _fire(domain, gate, _run_command(
        domain, "git commit -m 'update: the note'"), carrier) == ""
    refused = json.loads(_fire(domain, gate, _run_command(
        domain, "git commit -m 'session-end: 2026-12-20 x'"), carrier))
    assert refused["decision"] == "deny"
    assert PLAN_ID in refused["reason"]


@pytest.mark.parametrize("carrier", _carriers())
def test_a_write_that_breaks_the_floor_is_reported_after_the_write(
        domain, carrier):
    hook = _command_for(domain, "post-write")
    assert _fire(domain, hook, _write_file(domain, NOTE_REL), carrier) == ""
    write(domain, "things/broken.md",
          thing_text("type: note\nstatus: active\ncreated: 2026-12-01"))
    out = json.loads(_fire(domain, hook,
                           _write_file(domain, "things/broken.md"), carrier))
    assert "broken" in out["overwriteResult"]


@pytest.mark.parametrize("carrier", _carriers())
def test_a_gate_that_cannot_run_refuses_the_commit(domain, carrier):
    # The framework is not where the hook expects it: no runner, no floor.
    command = _handler(_hooks(hp.HarnessContext("no-such-framework")),
                       "pre-commit")["command"]
    refused = json.loads(_fire(domain, command,
                               _run_command(domain, "git commit -m x"),
                               carrier))
    assert refused["decision"] == "deny"
    assert "git pre-commit" in refused["reason"]
    # It still lets an ordinary shell call through.
    assert _fire(domain, command, _run_command(domain, "git status"),
                 carrier) == ""


# ====================================================== 4. the skills

def test_the_skills_go_where_antigravity_lists_them():
    assert ANTIGRAVITY.skill_destinations() == (".agents/skills",)


# ============================================= 5. honest about its limits

def test_doctor_says_the_in_session_gate_is_best_effort():
    presentation = ANTIGRAVITY.diagnostic_presentation()
    assert ".agents/hooks.json" in presentation.installed
    assert "best-effort" in presentation.installed
    assert "git pre-commit" in presentation.installed
    assert "adapter-install . --harness antigravity" in presentation.absent
    probe = ANTIGRAVITY.probe(Path("."), CTX)
    assert set(probe.definition_hashes) == set(MOMENTS)
    assert any("time" in line and "out" in line
               for line in (probe.trust_detail, *probe.remediations,
                            *probe.ownership))


def test_the_hash_baked_into_each_command_is_the_one_doctor_expects():
    hooks = _hooks()
    hashes = ANTIGRAVITY.probe(Path("."), CTX).definition_hashes
    for moment in MOMENTS:
        command = _handler(hooks, moment)["command"]
        assert hashes[moment] in command
        assert hashes[moment] in _decoded_windows(_parts(command)[1])
