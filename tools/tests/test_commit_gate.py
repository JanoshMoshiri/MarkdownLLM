"""The commit gate — the ask, where the change lands
(the-verdict-is-asked-where-the-change-lands-2026-10-05; cue-carrier Phase 7).

A third lifecycle moment, `pre-commit`, with delivery `gate`: the Claude Code
adapter binds it to a PreToolUse hook on the shell tools; the sh carrier and
the runner pay for the floor only on a `git commit`; a refusal becomes the
harness's deny envelope and opens by naming the native prompt; a gate that
cannot run opens; the two older moments render byte-identical to before; and
the pre-gate two-moment projection is recognised as legacy so every seat can
refresh into the gated shape with a reviewed diff.

Run: python -m pytest tools/tests/test_commit_gate.py -q
"""

from __future__ import annotations

import hashlib
import io
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from markdownllm import harness_ports as hp  # noqa: E402
from markdownllm import lifecycle_runner as lr  # noqa: E402
from markdownllm.adapter_install import (  # noqa: E402
    apply_install, preflight_install, target_for_adapter)
from markdownllm.adapters.claude_code import (  # noqa: E402
    CLAUDE_CODE, SETTINGS_PATH, _legacy_2200_bindings)
from markdownllm.adapters.codex import CODEX, HOOKS_PATH  # noqa: E402
from markdownllm.adapters.project_hook_emission import (  # noqa: E402
    LEGACY_SH_RESOLVE_V2)
from markdownllm.hook_contract import SH_RESOLVE  # noqa: E402

CTX = hp.HarnessContext("../..")
# The pre-gate seat: the two moments over the frozen 2,200-character
# bindings — not the live ones, whose session-start envelope grew on
# 2026-10-18.
TWO = hp.HarnessContext("../..", bindings=tuple(
    binding for binding in _legacy_2200_bindings()
    if binding.moment in ("session-start", "post-write")))
FW_ROOT = Path(__file__).resolve().parents[2]


# ------------------------------------------------------------- the binding

def test_binding_is_declared_as_a_gate_on_the_staged_cue_question():
    gate = CTX.binding("pre-commit")
    assert gate.delivery == "gate"
    assert gate.steps == (hp.LifecycleStep(
        "cues", (hp.DOMAIN_ROOT_ARG, "--staged"),
        protected_seconds=100, protected_characters=1900),)
    # The carrier with no floor surfaces and continues (loudly); a gate whose
    # step runs and fails refuses — the runner's fail-closed rule
    # (the-gate-is-git-the-harness-is-convenience-2026-12-02).
    assert gate.failure == "surface-and-continue"
    assert hp.LIFECYCLE_INTENTS["pre-commit"] == ("cues",)


# ------------------------------------------------------- the projection

def test_claude_renders_a_pretooluse_group_on_the_shell_tools():
    settings = json.loads(CLAUDE_CODE.render(CTX)[SETTINGS_PATH])
    groups = settings["hooks"]["PreToolUse"]
    # The commit gate's group first; the write gate (done-first-working-model)
    # is its own group on the file tools, after it.
    assert len(groups) == 2 and groups[0]["matcher"] == "Bash|PowerShell"
    assert groups[1]["matcher"] == "Write|Edit|MultiEdit"
    handlers = groups[0]["hooks"]
    assert len(handlers) == 1 and handlers[0]["timeout"] == 120
    cmd = handlers[0]["command"]
    assert "harness-event claude-code pre-commit " in cmd
    # The economy: read the hook input, exit 0 unless it looks like a commit,
    # pipe it on to the runner which decides for real.
    assert "MDLLM_HOOK_INPUT=$(cat)" in cmd
    assert 'case "$MDLLM_HOOK_INPUT" in *git*commit*) ;; *) exit 0 ;; esac' in cmd
    assert "printf '%s' \"$MDLLM_HOOK_INPUT\" | mdllm_python" in cmd
    # No floor: loud, never silent — a systemMessage naming the remedy, and
    # not a refusal (the carrier cannot tell a commit from a call that only
    # mentions one; the git pre-commit hook refuses behind it). Until
    # 2026-12-02 this was an empty line, which Claude reads as allow.
    assert "printf '%s\\n' ''" not in cmd
    assert '{"systemMessage":"MarkdownLLM pre-commit could not run' in cmd
    assert "the git pre-commit hook refuses the commit itself" in cmd
    assert "mdllm runtime-probe ." in cmd
    assert "permissionDecision" not in cmd
    assert "CLAUDE_PROJECT_DIR" in cmd


def test_the_two_older_moments_render_byte_identical_to_the_pre_gate_shape():
    # The gate's group is additive: the other two render as they would
    # without it — over the LIVE bindings, since the claim is about the
    # gate, not the envelope (the frozen TWO is the historical seat).
    two_live = hp.HarnessContext("../..", bindings=(
        CTX.binding("session-start"), CTX.binding("post-write")))
    gated = json.loads(CLAUDE_CODE.render(CTX)[SETTINGS_PATH])["hooks"]
    before = json.loads(CLAUDE_CODE.render(two_live)[SETTINGS_PATH])["hooks"]
    assert gated["SessionStart"] == before["SessionStart"]
    assert gated["PostToolUse"] == before["PostToolUse"]
    assert set(gated) == {"SessionStart", "PostToolUse", "PreToolUse"}
    assert set(before) == {"SessionStart", "PostToolUse"}


def test_capabilities_name_the_gate():
    assert CLAUDE_CODE.capabilities().lifecycle_moments == (
        "session-start", "post-write", "pre-commit", "pre-write")


# ------------------------------------------------------------ the envelope

def test_refusal_is_claudes_deny_envelope_and_names_the_native_prompt():
    out = CLAUDE_CODE.format_lifecycle_output("pre-commit", "the floor's text", False)
    hs = json.loads(out)["hookSpecificOutput"]
    assert hs["hookEventName"] == "PreToolUse"
    assert hs["permissionDecision"] == "deny"
    reason = hs["permissionDecisionReason"]
    assert reason.startswith("MarkdownLLM refused this commit")
    assert "walk is not on record" in reason
    assert "AskUserQuestion" in reason and "only for a touchpoint you may not settle" in reason
    assert reason.endswith("the floor's text")


def test_a_clean_gate_is_silence():
    assert CLAUDE_CODE.format_lifecycle_output("pre-commit", "clean", True) == ""


# -------------------------------------------------------------- the runner

def test_gate_applies_only_to_a_git_commit():
    def hook(command: str) -> str:
        return json.dumps({"tool_name": "Bash", "tool_input": {"command": command}})

    assert lr.gate_applies(hook("git commit -m x"))
    assert lr.gate_applies(hook("git add -A && git commit -F msg.txt"))
    assert lr.gate_applies(hook("git -C domain/x commit -q -m y"))
    assert not lr.gate_applies(hook("git status"))
    assert not lr.gate_applies(hook("git log --oneline | grep commit"))
    assert not lr.gate_applies(hook("python tools/mdllm.py validate ."))
    assert not lr.gate_applies("")
    # Documented JSON without a shell command is not a commit.
    assert not lr.gate_applies(json.dumps({"tool_name": "Write",
                                           "tool_input": {"file_path": "x"}}))
    # A harness sending the command plain is still gated.
    assert lr.gate_applies("git commit -m plain")


class _Port:
    name = "fake-harness"

    def __init__(self):
        self.calls: list[tuple[str, bool]] = []

    def format_lifecycle_output(self, moment, text, passed):
        self.calls.append((moment, passed))
        return f"env:{moment}:{passed}"


def _execution(rc: int) -> lr.LifecycleExecution:
    step = lr.StepExecution(operation="cues", argv=(".", "--staged"),
                            returncode=rc, stdout="owed" if rc == 1 else "")
    return lr.LifecycleExecution(moment="pre-commit", steps=(step,),
                                 text=f"[steps: cues={rc}]\nowed",
                                 passed=(rc == 0))


def _dispatch(tmp_path, monkeypatch, capsys, *, stdin: str, rc: int):
    port = _Port()
    recorded = []
    monkeypatch.setattr(sys, "stdin", io.StringIO(stdin))
    monkeypatch.setattr(lr, "execute_lifecycle",
                        lambda root, binding: _execution(rc))
    monkeypatch.setattr(lr, "record_execution_attestation",
                        lambda *a, **kw: recorded.append(kw))
    code = lr.dispatch_lifecycle_event(
        tmp_path, CTX.binding("pre-commit"), harness="fake-harness",
        definition_hash="sha256:pinned", output_port=port)
    return code, port.calls, recorded, capsys.readouterr().out


def _commit_input() -> str:
    return json.dumps({"tool_name": "Bash",
                       "tool_input": {"command": "git add -A && git commit -m x"}})


def test_dispatch_is_silent_and_runs_nothing_for_a_call_the_gate_does_not_guard(
        tmp_path, monkeypatch, capsys):
    ran = []
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(
        {"tool_name": "Bash", "tool_input": {"command": "git status"}})))
    monkeypatch.setattr(lr, "execute_lifecycle",
                        lambda root, binding: ran.append(binding.moment))
    monkeypatch.setattr(lr, "record_execution_attestation",
                        lambda *a, **kw: ran.append("attested"))
    port = _Port()
    assert lr.dispatch_lifecycle_event(
        tmp_path, CTX.binding("pre-commit"), harness="fake-harness",
        definition_hash="sha256:pinned", output_port=port) == 0
    assert ran == [] and port.calls == []
    assert capsys.readouterr().out == ""


def test_dispatch_refuses_when_the_floor_owes_the_question(tmp_path, monkeypatch, capsys):
    code, calls, recorded, out = _dispatch(
        tmp_path, monkeypatch, capsys, stdin=_commit_input(), rc=1)
    assert code == 0  # the hook command itself always exits 0; the envelope refuses
    assert calls == [("pre-commit", False)]
    assert out.strip() == "env:pre-commit:False"
    # The gate ran as designed: a refusal is a passed gate, not a failed hook.
    assert recorded[0]["outcome"] == "passed"
    assert recorded[0]["detail"] == "cues=1"


def test_dispatch_opens_when_the_commit_carries_its_cue(tmp_path, monkeypatch, capsys):
    code, calls, recorded, out = _dispatch(
        tmp_path, monkeypatch, capsys, stdin=_commit_input(), rc=0)
    assert code == 0 and calls == [("pre-commit", True)]
    assert out.strip() == "env:pre-commit:True"
    assert recorded[0]["outcome"] == "passed"


def test_dispatch_refuses_and_attests_failed_when_the_floor_cannot_run(
        tmp_path, monkeypatch, capsys):
    # A gate that cannot run fails closed
    # (the-gate-is-git-the-harness-is-convenience-2026-12-02, reversing "a
    # broken floor must not lock the repository"): exit 2 (scan failure),
    # 124 (timeout) or 127 (no launch) refuses the commit and still leaves a
    # failed attestation for doctor.
    for rc in (2, 124, 127):
        code, calls, recorded, out = _dispatch(
            tmp_path, monkeypatch, capsys, stdin=_commit_input(), rc=rc)
        assert code == 0 and calls == [("pre-commit", False)], rc
        assert out.strip() == "env:pre-commit:False", rc
        assert recorded[0]["outcome"] == "failed", rc


def test_a_gate_that_cannot_run_names_the_remedy(tmp_path, monkeypatch, capsys):
    texts = []

    class _TextPort(_Port):
        def format_lifecycle_output(self, moment, text, passed):
            texts.append(text)
            return super().format_lifecycle_output(moment, text, passed)

    monkeypatch.setattr(sys, "stdin", io.StringIO(_commit_input()))
    monkeypatch.setattr(lr, "execute_lifecycle",
                        lambda root, binding: _execution(2))
    monkeypatch.setattr(lr, "record_execution_attestation",
                        lambda *a, **kw: None)
    lr.dispatch_lifecycle_event(
        tmp_path, CTX.binding("pre-commit"), harness="fake-harness",
        definition_hash="sha256:pinned", output_port=_TextPort())
    assert "refused, not passed" in texts[0]
    assert "cues=2" in texts[0] and "mdllm doctor ." in texts[0]


# ------------------------------------------------- the other harnesses

def test_codex_binds_the_same_three_moments_and_inspects_the_gate(tmp_path):
    # Codex binds the three shared moments; the write gate is Claude Code's
    # alone so far (Codex's file edits are not hookable the same way), and
    # `mdllm done run` is the boundary behind it on every harness.
    assert CODEX.capabilities().lifecycle_moments == tuple(
        m for m in CLAUDE_CODE.capabilities().lifecycle_moments
        if m != "pre-write")
    rendered = CODEX.render(CTX)[HOOKS_PATH]
    dst = tmp_path / HOOKS_PATH
    dst.parent.mkdir(parents=True)
    dst.write_bytes(rendered)
    fragment = CODEX.inspect(tmp_path, CTX).fragments[0]
    assert fragment.current is True, fragment
    assert fragment.intents_realised["pre-commit"] == ("cues",)


def test_codex_gate_runs_the_staged_walk_on_the_platform_carrier(tmp_path):
    framework = Path(os.path.relpath(FW_ROOT, tmp_path)).as_posix()
    context = hp.HarnessContext(framework)
    handler = json.loads(CODEX.render(context)[HOOKS_PATH])["hooks"]["PreToolUse"][0]["hooks"][0]
    command = handler["commandWindows"] if os.name == "nt" else ["sh", "-c", handler["command"]]

    def run(args, **kwargs):
        return subprocess.run(args, cwd=tmp_path, check=True, capture_output=True,
                              encoding="utf-8", timeout=120, **kwargs).stdout

    def gate(shell_command):
        return run(command, input=json.dumps({
            "cwd": str(tmp_path), "tool_name": "Bash",
            "tool_input": {"command": shell_command},
        }))

    run(["git", "init", "-q"])
    (tmp_path / "AGENTS.md").write_text("---\nname: fixture\n---\n", encoding="utf-8")
    thing = tmp_path / "definition.md"
    frontmatter = "---\nid: fixture-definition\ntype: specification\nstatus: draft\ncreated: 2026-10-01\n---\n"
    thing.write_text(frontmatter + "\nOriginal definition.\n", encoding="utf-8")
    run(["git", "add", "."])
    run(["git", "-c", "user.name=Fixture", "-c", "user.email=fixture@example.com",
         "commit", "-qm", "seed"])
    assert gate("git commit -m test") == ""
    thing.write_text(frontmatter + "\nRevised definition.\n", encoding="utf-8")
    run(["git", "add", "definition.md"])
    assert gate("git status") == ""
    result = json.loads(gate("git commit -m test"))["hookSpecificOutput"]
    assert result["hookEventName"] == "PreToolUse"
    assert result["permissionDecision"] == "deny"
    assert "fixture-definition" in result["permissionDecisionReason"]
    assert "request_user_input_async" in result["permissionDecisionReason"]


# ------------------------------------------------ legacy recognition (v2)

def test_resolve_fragment_v2_is_frozen_data():
    frozen = FW_ROOT / "tools/markdownllm/adapters/legacy/sh-resolve-v2.txt"
    assert frozen.is_file() and LEGACY_SH_RESOLVE_V2 == frozen.read_text(encoding="utf-8")
    assert "mdllm_python()" in LEGACY_SH_RESOLVE_V2


def test_legacy_two_moment_v2_projection_is_frozen_migration_input():
    # Exact bytes, like legacy-output-tail-v1 — recognition data must not
    # drift with the live renderer. Frozen the day the gate landed.
    expected = {
        ".": (5085, "a8097b910ba332b5a87b2f5476ce5c8b529c96c564736ab1232a6411da27c685"),
        "../..": (5093, "c34bfd114562b70db4a10a8b66b0a45146cda9a3069ca8dba4431662f014367c"),
    }
    for framework_root_rel, frozen in expected.items():
        definitions = CLAUDE_CODE.legacy_definitions(
            hp.HarnessContext(framework_root_rel=framework_root_rel))
        projection = next(item.owned_fragment for item in definitions
                          if item.legacy_id == "legacy-two-moment-v2")
        assert b"PreToolUse" not in projection
        assert (len(projection), hashlib.sha256(projection).hexdigest()) == frozen


def test_legacy_two_moment_v1_projection_is_frozen_migration_input():
    # The generation between output-tail-v1 and the existence guards: the v1
    # fragment with the full hash — what this repository's own seat carried
    # into the day the gate landed.
    expected = {
        ".": (4549, "221905e9697ac002f483608a67b4b7ce5157e80c5e51432098e9630fbbbd6a03"),
        "../..": (4557, "1780d9acc86b986fe170be361401dabb72183bfa6e8a092ffafa8f90b24a24c6"),
    }
    for framework_root_rel, frozen in expected.items():
        definitions = CLAUDE_CODE.legacy_definitions(
            hp.HarnessContext(framework_root_rel=framework_root_rel))
        projection = next(item.owned_fragment for item in definitions
                          if item.legacy_id == "legacy-two-moment-v1")
        assert b"PreToolUse" not in projection
        assert b"&& mdllm_probe" in projection  # the v1 fragment: no existence guard before the probe
        assert (len(projection), hashlib.sha256(projection).hexdigest()) == frozen


def test_legacy_gated_v1_projection_is_frozen_migration_input():
    # The gated generation with the 2,200-character envelope: what every
    # seat carried from the gate (2026-10-05) to the startup-context
    # envelope (2026-10-18). Frozen the day the envelope moved.
    expected = {
        ".": (7589, "a54eab8a2dfb826d0c3b05bb3aa491d627f4057df45750fb76a387b5be4b5318"),
        "../..": (7601, "c464d1aee91a578bedbe85e8097aacf5099d9a4bd5bb1b529385138d3c3afdd5"),
    }
    for framework_root_rel, frozen in expected.items():
        definitions = CLAUDE_CODE.legacy_definitions(
            hp.HarnessContext(framework_root_rel=framework_root_rel))
        projection = next(item.owned_fragment for item in definitions
                          if item.legacy_id == "legacy-gated-v1")
        assert b"PreToolUse" in projection
        assert (len(projection), hashlib.sha256(projection).hexdigest()) == frozen


def test_gated_seat_with_the_old_envelope_is_recognised_and_refreshes(tmp_path):
    definitions = CLAUDE_CODE.legacy_definitions(CTX)
    fragment_bytes = next(item.owned_fragment for item in definitions
                          if item.legacy_id == "legacy-gated-v1")
    dst = tmp_path / SETTINGS_PATH
    dst.parent.mkdir(parents=True)
    installed = {"permissions": {"allow": ["Bash(git add *)"]}}
    installed.update(json.loads(fragment_bytes))
    dst.write_text(json.dumps(installed, indent=2) + "\n", encoding="utf-8")

    fragment = CLAUDE_CODE.inspect(tmp_path, CTX).fragments[0]
    assert fragment.present and fragment.current is False
    assert fragment.legacy_id == "legacy-gated-v1"

    target = target_for_adapter(CLAUDE_CODE, CTX)
    assert preflight_install(tmp_path, [target]).refused
    plan = preflight_install(tmp_path, [target], refresh_legacy=True)
    assert not plan.refused, plan.decisions
    assert [(d.path, d.action) for d in plan.decisions] == [(SETTINGS_PATH, "refresh")]
    apply_install(plan)
    after = json.loads(dst.read_text(encoding="utf-8"))
    assert after["permissions"] == {"allow": ["Bash(git add *)"]}  # untouched
    assert after["hooks"] == json.loads(CLAUDE_CODE.render(CTX)[SETTINGS_PATH])["hooks"]
    assert CLAUDE_CODE.inspect(tmp_path, CTX).fragments[0].current is True


def test_v1_generation_seat_is_recognised_and_refreshes_into_the_gated_shape(tmp_path):
    definitions = CLAUDE_CODE.legacy_definitions(CTX)
    fragment_bytes = next(item.owned_fragment for item in definitions
                          if item.legacy_id == "legacy-two-moment-v1")
    dst = tmp_path / SETTINGS_PATH
    dst.parent.mkdir(parents=True)
    # An operator-owned top-level member beside the managed hooks, as the
    # framework root's own settings carry.
    installed = {"permissions": {"allow": ["Bash(git add *)"]}}
    installed.update(json.loads(fragment_bytes))
    dst.write_text(json.dumps(installed, indent=2) + "\n", encoding="utf-8")

    report = CLAUDE_CODE.inspect(tmp_path, CTX)
    fragment = report.fragments[0]
    assert fragment.present and fragment.current is False
    assert fragment.legacy_id == "legacy-two-moment-v1"
    assert any("permissions" in item for item in report.operator_owned)

    plan = preflight_install(
        tmp_path, [target_for_adapter(CLAUDE_CODE, CTX)], refresh_legacy=True)
    assert not plan.refused, plan.decisions
    assert [(d.path, d.action) for d in plan.decisions] == [(SETTINGS_PATH, "refresh")]
    apply_install(plan)
    after = json.loads(dst.read_text(encoding="utf-8"))
    assert after["permissions"] == {"allow": ["Bash(git add *)"]}  # untouched
    assert after["hooks"] == json.loads(CLAUDE_CODE.render(CTX)[SETTINGS_PATH])["hooks"]
    assert CLAUDE_CODE.inspect(tmp_path, CTX).fragments[0].current is True


def test_pre_gate_seat_is_recognised_and_refreshes_into_the_gated_shape(tmp_path):
    # Today LEGACY_SH_RESOLVE_V2 is the live fragment, so a two-binding render
    # over the frozen 2,200-character bindings IS the projection every seat
    # carried until the gate.
    assert LEGACY_SH_RESOLVE_V2 == SH_RESOLVE
    dst = tmp_path / SETTINGS_PATH
    dst.parent.mkdir(parents=True)
    dst.write_bytes(CLAUDE_CODE.render(TWO)[SETTINGS_PATH])

    fragment = CLAUDE_CODE.inspect(tmp_path, CTX).fragments[0]
    assert fragment.present and fragment.current is False
    assert fragment.legacy_id == "legacy-two-moment-v2"

    target = target_for_adapter(CLAUDE_CODE, CTX)
    plain = preflight_install(tmp_path, [target])
    assert plain.refused, "a recognised legacy seat needs the explicit, reviewed refresh"
    plan = preflight_install(tmp_path, [target], refresh_legacy=True)
    assert not plan.refused
    assert [(d.path, d.action) for d in plan.decisions] == [(SETTINGS_PATH, "refresh")]
    apply_install(plan)
    assert dst.read_bytes() == CLAUDE_CODE.render(CTX)[SETTINGS_PATH]
    assert CLAUDE_CODE.inspect(tmp_path, CTX).fragments[0].current is True


# ---------------------------------------------------------------- the tick

def test_the_dispatch_tick_marks_its_launches_unattended():
    tick = (FW_ROOT / "tools/dispatch/tick.ps1").read_text(encoding="utf-8-sig")
    assert "$env:MDLLM_UNATTENDED = '1'" in tick


# ------------------------------------------------- the close's leg (Phase 3)
# The gate asks a `session-end:` commit a second question — has the close
# given the reckoning what it owes — without a second binding: the runner
# reads the subject where the command carries it and flags the step through
# the environment, so every seat's projection stays byte-identical.

_COMMIT = "git " + "commit"


def test_a_session_end_commit_is_recognised_where_its_subject_is_written(tmp_path):
    assert lr.is_session_end_commit(f'{_COMMIT} -m "session-end: 2026-10-08 — x"')
    assert lr.is_session_end_commit(f"git add -A && {_COMMIT} -qm 'session-end: x'")
    assert lr.is_session_end_commit(
        f"{_COMMIT} -m \"$(cat <<'EOF'\nsession-end: x\n\nbody\nEOF\n)\"")
    assert lr.is_session_end_commit(f"{_COMMIT} -m @'\nsession-end: x\n'@")
    (tmp_path / "msg.txt").write_text("\nsession-end: from a file\n", encoding="utf-8")
    assert lr.is_session_end_commit(f"{_COMMIT} -F msg.txt", tmp_path)
    assert lr.is_session_end_commit(f"git -C {tmp_path.name} commit -F msg.txt", tmp_path.parent)
    assert lr.is_session_end_commit(f'{_COMMIT} -F "{tmp_path / "msg.txt"}"')
    (tmp_path / "other.txt").write_text("floor: x\n", encoding="utf-8")
    assert not lr.is_session_end_commit(f"{_COMMIT} --file=other.txt", tmp_path)
    assert not lr.is_session_end_commit(f'{_COMMIT} -m "fix: the session-end: line"')
    assert not lr.is_session_end_commit(f"{_COMMIT} -F missing.txt", tmp_path)


def test_dispatch_flags_a_session_end_commit_for_the_step(tmp_path, monkeypatch, capsys):
    from markdownllm.reckon import SESSION_END_ENV
    seen = []

    def run(root, binding):
        seen.append(lr.os.environ.get(SESSION_END_ENV))
        return _execution(0)

    monkeypatch.setattr(lr, "execute_lifecycle", run)
    monkeypatch.setattr(lr, "record_execution_attestation", lambda *a, **kw: None)
    monkeypatch.delenv(SESSION_END_ENV, raising=False)
    for command in (f'{_COMMIT} -m "session-end: x"', f"{_COMMIT} -m x"):
        monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(
            {"tool_name": "Bash", "tool_input": {"command": command}})))
        lr.dispatch_lifecycle_event(
            tmp_path, CTX.binding("pre-commit"), harness="fake-harness",
            definition_hash="sha256:pinned", output_port=_Port())
    capsys.readouterr()
    assert seen == ["1", None]


# ------------------------------------- the gate runs where the commit lands
# (cue-carrier Phase 7(h), 2026-10-16). A framework session committing in a
# nested workspace met no gate: the step ran against the project repository,
# which was clean. The floor now runs in the repository the commit lands in
# when that is a workspace of its own; a domain session in its own clone is
# unchanged; a repository with no entry file is left alone.

def _init_repo(path: Path, entry: bool) -> Path:
    path.mkdir(parents=True, exist_ok=True)
    import subprocess as sp
    sp.run(["git", "init", "-q", str(path)], check=True)
    if entry:
        (path / "AGENTS.md").write_text("---\nid: x\n---\n# x\n", encoding="utf-8")
    return path


def test_gate_target_follows_cd_and_git_C(tmp_path):
    cwd = str(tmp_path)
    assert lr.gate_target(f"{_COMMIT} -m x", cwd) == tmp_path
    assert lr.gate_target(f"cd domain/x && git add -A && {_COMMIT} -m x", cwd) == tmp_path / "domain" / "x"
    assert lr.gate_target(f'cd "domain/x y" && {_COMMIT} -m x', cwd) == tmp_path / "domain" / "x y"
    assert lr.gate_target(f"git -C domain/x commit -m x", cwd) == tmp_path / "domain" / "x"
    assert lr.gate_target(f"cd domain && git -C x commit -m x", cwd) == tmp_path / "domain" / "x"
    assert lr.gate_target(f"{_COMMIT} -m x", "") is None
    if lr.os.name == "nt":
        assert lr._shell_path("/c/Users/x") == "C:/Users/x"


def test_gate_root_is_the_workspace_the_commit_lands_in(tmp_path):
    fw = _init_repo(tmp_path / "fw", entry=True)
    ws = _init_repo(fw / "domain" / "ws", entry=True)
    app = _init_repo(fw / "app", entry=False)
    fw, ws = fw.resolve(), ws.resolve()
    # The session's own repository: unchanged.
    assert lr.gate_root(f"{_COMMIT} -m x", str(fw), fw) == fw
    # A domain session in its own clone: unchanged — this is the case that
    # must never be compromised.
    assert lr.gate_root(f"{_COMMIT} -m x", str(ws), ws) == ws
    assert lr.gate_root(f"git add -A && {_COMMIT} -m x", str(ws), ws) == ws
    # The framework session stepping into a nested workspace: the floor runs there.
    assert lr.gate_root(f"cd domain/ws && {_COMMIT} -m x", str(fw), fw) == ws
    assert lr.gate_root(f"git -C domain/ws commit -m x", str(fw), fw) == ws
    # A repository with no entry file (an application repo): left alone.
    assert lr.gate_root(f"cd app && {_COMMIT} -m x", str(fw), fw) == fw
    # A path that does not exist: left alone.
    assert lr.gate_root(f"cd nowhere && {_COMMIT} -m x", str(fw), fw) == fw


def test_dispatch_runs_the_floor_where_the_commit_lands(tmp_path, monkeypatch, capsys):
    fw = _init_repo(tmp_path / "fw", entry=True).resolve()
    ws = _init_repo(fw / "domain" / "ws", entry=True).resolve()
    ran = []

    def run(root, binding):
        ran.append(Path(root).resolve())
        return _execution(1)

    monkeypatch.setattr(lr, "execute_lifecycle", run)
    monkeypatch.setattr(lr, "record_execution_attestation", lambda *a, **kw: None)
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(
        {"tool_name": "Bash", "cwd": str(fw),
         "tool_input": {"command": f"cd domain/ws && {_COMMIT} -m x"}})))
    port = _Port()
    assert lr.dispatch_lifecycle_event(
        fw, CTX.binding("pre-commit"), harness="fake-harness",
        definition_hash="sha256:pinned", output_port=port) == 0
    assert ran == [ws]
    assert port.calls == [("pre-commit", False)]  # the refusal still refuses
    capsys.readouterr()
    # And a domain session in its own clone runs where it always did.
    ran.clear()
    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps(
        {"tool_name": "Bash", "cwd": str(ws),
         "tool_input": {"command": f"{_COMMIT} -m x"}})))
    lr.dispatch_lifecycle_event(
        ws, CTX.binding("pre-commit"), harness="fake-harness",
        definition_hash="sha256:pinned", output_port=_Port())
    assert ran == [ws]
    capsys.readouterr()


def test_legacy_gated_v2_projection_is_frozen_migration_input():
    # The gated generation over the startup-context envelope: what every
    # seat carried from 2026-10-18 to the gate's move to git (2026-12-02),
    # its carrier printing an empty line (allow) when it found no floor.
    # Frozen the day that line became loud.
    expected = {
        ".": (7589, "e646f1f151eb968564e5605ea3e605d918739edad4cb8e3879a74d566c89c729"),
        "../..": (7601, "21bf6e0ed07255699a35e4edc75a8bd1bf21675ca24a9fb522b42d097d75f7cc"),
    }
    for framework_root_rel, frozen in expected.items():
        definitions = CLAUDE_CODE.legacy_definitions(
            hp.HarnessContext(framework_root_rel=framework_root_rel))
        projection = next(item.owned_fragment for item in definitions
                          if item.legacy_id == "legacy-gated-v2")
        assert b"printf '%s\\\\n' ''" in projection  # JSON-escaped
        assert (len(projection), hashlib.sha256(projection).hexdigest()) == frozen


def test_gated_v2_seat_is_recognised_and_refreshes_into_the_loud_shape(tmp_path):
    definitions = CLAUDE_CODE.legacy_definitions(CTX)
    fragment_bytes = next(item.owned_fragment for item in definitions
                          if item.legacy_id == "legacy-gated-v2")
    dst = tmp_path / SETTINGS_PATH
    dst.parent.mkdir(parents=True)
    dst.write_text(json.dumps(json.loads(fragment_bytes), indent=2) + "\n",
                   encoding="utf-8")
    fragment = CLAUDE_CODE.inspect(tmp_path, CTX).fragments[0]
    assert fragment.present and fragment.current is False
    assert fragment.legacy_id == "legacy-gated-v2"
    target = target_for_adapter(CLAUDE_CODE, CTX)
    plan = preflight_install(tmp_path, [target], refresh_legacy=True)
    assert not plan.refused, plan.decisions
    apply_install(plan)
    assert CLAUDE_CODE.inspect(tmp_path, CTX).fragments[0].current is True
