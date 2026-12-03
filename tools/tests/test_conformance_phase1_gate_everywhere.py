"""Conformance Phase 1, item 2 — the gate rides in every repository.

The acceptance check, committed ahead of the build (conformance-roadmap,
rule 1). Nothing in `tools/markdownllm/` is changed by the commit that adds
this file; the builder does not touch it (rule 2).

The roadmap's check, as written:

    In a scratch domain with no harness settings, a commit that changes a
    definition surface with no cue on record is refused, and a
    `session-end:` commit with the reckoning open is refused.

and the known gap of 2026-12-01, closed by this item's check: a gate that
cannot run is refused or reported loudly, not passed.

Every case here commits for real, through the git hooks `mdllm install-hook`
writes, in a scratch domain with no `.claude/` and no `.codex/`. That is the
seat of a hand commit, or of any vendor's agent whose harness carries no
adapter. Today the cue question and the close ride only the harness's
`PreToolUse` adapter (`harness_ports.LIFECYCLE_BINDINGS`, moment
`pre-commit`, delivery `gate`), so in this seat both commits go through:
those two cases are `xfail(strict=True)`. The moment the behaviour exists
they XPASS, which strict mode turns into a failure, and the builder removes
the markers.

**What the check expects that does not exist yet:**

- The git `pre-commit` hook refusing a staged definition-surface change that
  no cue covers. Today `mdllm precommit` runs `candidates` as its one
  non-blocking leg (`precommit._LEGS`); the refusal is `cues --staged`,
  which only the harness adapter runs. No exit code is asserted beyond
  git's own: the commit fails, HEAD does not move, and the output names the
  subject.
- A git-side refusal of a `session-end:` commit while the reckoning's close
  is unmet. The pre-commit hook cannot see the message (git has not
  collected it), so the build has to ride the `commit-msg` hook or an
  equivalent; today `commit-msg` runs only the disclosure-boundary check.
  The harness learns the subject from the command line
  (`lifecycle_runner.is_session_end_commit`) and sets
  `MDLLM_GATE_SESSION_END`; nothing on the git side sets it.
- The Claude Code `PreToolUse` projection not passing silently when it finds
  no interpreter that can import `yaml`. Today it prints an empty line and
  exits 0 (`test_commit_gate.py::
  test_claude_renders_a_pretooluse_group_on_the_shell_tools` pins that
  shape: "No floor: an empty line (allow), never a refusal"). The check
  accepts either form a build may choose — a refusal (exit 2, or a deny or
  ask envelope) or a loud report the harness shows — and refuses only
  silence. Which form is the operator's ruling (see the roadmap, item 2).

What already holds, and is kept here as ordinary tests so the build cannot
lose it: the git pre-commit hook fails closed when no floor interpreter can
run ("validation floor unavailable … commit blocked", `hook_contract.
HOOK_BODY`), and a change that carries its cue commits.

"No yaml-capable interpreter" is simulated, not staged by uninstalling
anything: `PYTHONPATH` points at a directory whose `yaml.py` raises
`ImportError`, so every candidate's `-c "import yaml"` probe fails.

Network is never touched.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from markdownllm import harness_ports as hp  # noqa: E402
from markdownllm.adapters.claude_code import (  # noqa: E402
    CLAUDE_CODE, SETTINGS_PATH)
from markdownllm.scaffold import install_hook  # noqa: E402

from corpus_harness import (  # noqa: E402
    _git_supports_hook_run, _sync_git, thing_text, write)


FW_ROOT = Path(__file__).resolve().parents[2]
MDLLM = FW_ROOT / "tools" / "mdllm.py"

XFAIL = pytest.mark.xfail(
    strict=True,
    reason="conformance Phase 1 item 2, check committed ahead of the build, "
           "operator approval pending")

pytestmark = pytest.mark.skipif(
    not _git_supports_hook_run(),
    reason="git too old to run the installed hooks reliably")

SURFACE_ID = "a-rule"
SURFACE_REL = f"things/{SURFACE_ID}.md"
PLAN_ID = "finished-plan"
NOTE_REL = "things/a-note.md"

SCHEMA = {
    "schema_version": 1,
    "domain": "conformance-scratch",
    # The rollout ruled 2026-12-02 made the two new legs report-only by
    # default outside the framework root; this scratch domain declares the
    # blocking gate the check was written against. The report-only default
    # is pinned in test_git_gate_report_only.py.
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


def _git(root: Path, *args: str) -> subprocess.CompletedProcess:
    result = _sync_git(root, *args)
    assert result.returncode == 0, (args, result.stdout, result.stderr)
    return result


def _head(root: Path) -> str:
    return _git(root, "rev-parse", "HEAD").stdout.strip()


def _commit(root: Path, message: str,
            env: dict | None = None) -> subprocess.CompletedProcess:
    """A real `git commit`, hooks and all — never `--no-verify`."""
    return subprocess.run(
        ["git", "commit", "-q", "-m", message], cwd=root,
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        env=env, timeout=300)


def _out(result: subprocess.CompletedProcess) -> str:
    return (result.stdout or "") + (result.stderr or "")


def _mdllm(root: Path, *args: str,
           env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(MDLLM), *args], cwd=root,
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        env=env, timeout=300)


@pytest.fixture
def domain(tmp_path: Path) -> Path:
    """A scratch domain: its own repository, the mdllm git hooks installed,
    no harness settings, one definition surface and one note that cites it.
    The seed commit goes through the installed hooks."""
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
    seeded = _commit(root, "create: the scratch domain")
    assert seeded.returncode == 0, _out(seeded)
    return root


@pytest.fixture
def domain_with_open_close(domain: Path) -> Path:
    """The scratch domain carrying a plan whose every box is ticked while its
    status still says in-progress: the reckoning's mechanical band, which
    every close owes (session-memory.md → The Reckoning)."""
    meta = {"id": PLAN_ID, "type": "plan", "status": "in-progress",
            "created": "2026-12-01"}
    write(domain, f"things/{PLAN_ID}.md", thing_text(
        yaml.safe_dump(meta, sort_keys=False),
        body="# A finished plan\n\n- [x] one\n- [x] two\n"))
    _git(domain, "add", "-A")
    planted = _commit(domain, "create: a plan, all boxes ticked")
    assert planted.returncode == 0, _out(planted)
    return domain


def _restate_the_surface(root: Path) -> None:
    write(root, SURFACE_REL,
          _surface("Every handoff names its next seat and its deadline."))
    _git(root, "add", "-A")


def _touch_the_note(root: Path) -> None:
    write(root, NOTE_REL, _note("Seat A applies the rule, twice."))
    _git(root, "add", "-A")


def _no_yaml_env(tmp_path: Path) -> dict:
    """The environment of a machine with no interpreter that can import
    `yaml`: every candidate's probe imports this module first and fails."""
    poison = tmp_path / "no-pyyaml"
    poison.mkdir(exist_ok=True)
    (poison / "yaml.py").write_text(
        'raise ImportError("simulated: no PyYAML on this machine")\n',
        encoding="utf-8")
    env = dict(os.environ)
    env["PYTHONPATH"] = str(poison)
    return env


def _sh() -> str | None:
    """The POSIX shell the harness runs hook commands with."""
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


def _claude_gate_command(root: Path) -> str:
    """The Claude Code `PreToolUse` command as the adapter projects it for
    this scratch domain — the same bytes `.claude/settings.json` would hold,
    rendered without writing them, so the domain stays harness-free."""
    rel = Path(os.path.relpath(FW_ROOT, root)).as_posix()
    settings = json.loads(CLAUDE_CODE.render(hp.HarnessContext(rel))[SETTINGS_PATH])
    return settings["hooks"]["PreToolUse"][0]["hooks"][0]["command"]


# --------------------------------------------------------------- preconditions

class TestTheFixtureIsWhatItClaims:
    """Ordinary tests, so an expected failure below cannot hide a fixture that
    stopped failing for its reason."""

    def test_the_domain_has_no_harness_settings(self, domain):
        assert not (domain / ".claude").exists()
        assert not (domain / ".codex").exists()

    def test_the_installed_hook_is_live_and_refuses_a_floor_error(self, domain):
        # A thing with no id: a structural Error the pre-commit hook blocks.
        write(domain, "things/broken.md",
              thing_text("type: note\nstatus: active\ncreated: 2026-12-01"))
        _git(domain, "add", "-A")
        before = _head(domain)
        result = _commit(domain, "create: a broken thing")
        assert result.returncode != 0, _out(result)
        assert "commit blocked" in _out(result)
        assert _head(domain) == before

    def test_the_restated_surface_owes_its_walk(self, domain):
        _restate_the_surface(domain)
        result = _mdllm(domain, "cues", str(domain), "--staged")
        assert result.returncode == 1, _out(result)
        assert f"`{SURFACE_ID}`" in _out(result)

    def test_the_reckonings_close_is_open(self, domain_with_open_close):
        _touch_the_note(domain_with_open_close)
        # Nothing owes a walk here: the gate's first question passes.
        assert _mdllm(domain_with_open_close, "cues",
                      str(domain_with_open_close), "--staged").returncode == 0
        # Asked as a `session-end:` commit, the second question refuses.
        env = dict(os.environ, MDLLM_GATE_SESSION_END="1")
        result = _mdllm(domain_with_open_close, "cues",
                        str(domain_with_open_close), "--staged", env=env)
        assert result.returncode == 1, _out(result)
        assert PLAN_ID in _out(result)

    def test_the_simulation_leaves_no_interpreter_that_imports_yaml(
            self, tmp_path):
        env = _no_yaml_env(tmp_path)
        candidates = [sys.executable] + [
            p for p in (shutil.which("python3"), shutil.which("python"))
            if p]
        candidates += [str(p) for p in (FW_ROOT / ".venv" / "Scripts" / "python.exe",
                                        FW_ROOT / ".venv" / "bin" / "python")
                       if p.is_file()]
        for exe in candidates:
            probe = subprocess.run([exe, "-c", "import yaml"], env=env,
                                   capture_output=True, text=True)
            assert probe.returncode != 0, exe


# ------------------------------------------------- controls that hold today

class TestWhatMustStillCommit:
    """Pass today; the build must keep them passing. They pin that a refusal
    below is the gate's, not a hook that refuses everything."""

    def test_a_change_that_carries_its_cue_commits(self, domain):
        _restate_the_surface(domain)
        raised = _mdllm(domain, "cues", str(domain), "--staged", "--raise")
        assert raised.returncode == 0, _out(raised)
        _git(domain, "add", "-A")
        result = _commit(domain, "update: the rule restated, its cue raised")
        assert result.returncode == 0, _out(result)

    def test_the_same_change_under_an_ordinary_message_commits(
            self, domain_with_open_close):
        _touch_the_note(domain_with_open_close)
        result = _commit(domain_with_open_close, "update: the note")
        assert result.returncode == 0, _out(result)


# ------------------------------------------------------------ the check

class TestTheGateRidesInEveryRepository:

    def test_a_definition_surface_change_with_no_cue_is_refused(self, domain):
        _restate_the_surface(domain)
        before = _head(domain)
        result = _commit(domain, "update: the rule restated")
        assert result.returncode != 0, _out(result)
        assert _head(domain) == before
        # The refusal names what owes the walk, as the harness refusal does.
        assert SURFACE_ID in _out(result)

    def test_a_session_end_commit_with_the_reckoning_open_is_refused(
            self, domain_with_open_close):
        _touch_the_note(domain_with_open_close)
        before = _head(domain_with_open_close)
        result = _commit(domain_with_open_close,
                         "session-end: 2026-12-02, scratch session")
        assert result.returncode != 0, _out(result)
        assert _head(domain_with_open_close) == before
        # The refusal names the close it owes.
        assert PLAN_ID in _out(result)


class TestTheGateFailsClosed:

    def test_the_git_hook_refuses_loudly_when_no_floor_interpreter_runs(
            self, domain, tmp_path):
        # Already holds today: HOOK_BODY exits 1 when no candidate imports
        # yaml. Kept so the build cannot trade it away.
        _restate_the_surface(domain)
        before = _head(domain)
        result = _commit(domain, "update: the rule restated",
                         env=_no_yaml_env(tmp_path))
        assert result.returncode != 0, _out(result)
        assert _head(domain) == before
        assert "validation floor unavailable" in _out(result)
        assert "commit blocked" in _out(result)

    def test_the_harness_gate_is_not_silent_when_no_floor_interpreter_runs(
            self, domain, tmp_path):
        sh = _sh()
        if sh is None:
            pytest.skip("no POSIX shell to run the harness hook command")
        _restate_the_surface(domain)
        env = _no_yaml_env(tmp_path)
        env["CLAUDE_PROJECT_DIR"] = str(domain)
        hook_input = json.dumps({
            "cwd": str(domain), "hook_event_name": "PreToolUse",
            "tool_name": "Bash",
            "tool_input": {"command": "git commit -m 'update: the rule'"}})
        result = subprocess.run(
            [sh, "-c", _claude_gate_command(domain)], cwd=domain,
            input=hook_input, capture_output=True, text=True,
            encoding="utf-8", errors="replace", env=env, timeout=120)
        # Claude Code blocks a PreToolUse call on exit 2, or on a JSON
        # decision; anything it shows the session is a report. Silence — exit
        # 0 with nothing but whitespace on stdout — lets the commit through
        # unchecked, which is the gap.
        refused_by_exit = result.returncode == 2
        said_something = bool(result.stdout.strip())
        assert refused_by_exit or said_something, (
            result.returncode, result.stdout, result.stderr)
        if said_something and not refused_by_exit:
            payload = json.loads(result.stdout)
            hs = payload.get("hookSpecificOutput", {})
            loud = (hs.get("permissionDecision") in ("deny", "ask")
                    or payload.get("systemMessage")
                    or hs.get("additionalContext"))
            assert loud, payload
