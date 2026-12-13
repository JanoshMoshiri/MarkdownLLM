"""The git gate's mode — blocking everywhere by default, report-only by declaration.

Conformance Phase 1 item 2 (`bce490b`) added two legs to git's hooks: the cue
question in `pre-commit` (`cues --staged --view index`, through `mdllm
precommit`) and the session-end close in `commit-msg` (`cues --message`). The
operator then ruled the rollout (conformance-roadmap, item 2, 2026-12-02):
report-only first in the workspaces — print what would be refused and let the
commit through — tune from the counts, and the framework root keeps blocking.

Every workspace hook runs the framework root's LIVE tool
(`MDLLM_ROUTE="../../tools/mdllm.py"`), so the legs reached every workspace
the moment they landed, blocking. The mode is therefore decided in the tool,
per repository: `options: {git_gate: report|block}` in the schema, read at
HEAD; undeclared, the framework root (the `.markdownllm` sentinel) blocked and
every other repository reported.

The operator ruled again on 2026-12-13 (`cue-at-creation-2026-12-12`,
answering the cue-at-creation plan's open question 1): *"Definitely blocking
now."* With the session-start sweep retired nothing lists a report-only miss
afterwards, so an undeclared repository blocks everywhere; a workspace may
still declare `options: {git_gate: report}`, and these tests pin that mode
through a workspace that declares it.

The cases here commit for real, through the hooks `mdllm install-hook`
writes, in scratch repositories with no harness settings. Where a real
commit cannot isolate the leg — a scratch *framework root* would also face
the root-only coherence checks — the coordinator runs with only the cue leg,
and the real framework root's mode is read directly.

Network is never touched.
"""

from __future__ import annotations

import os
import subprocess
import sys
from argparse import Namespace
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from markdownllm import precommit  # noqa: E402
from markdownllm.scaffold import install_hook  # noqa: E402
from markdownllm.touchpoints import (  # noqa: E402
    REPORT_ONLY_PREFIX, git_gate_mode)

from corpus_harness import (  # noqa: E402
    _git_supports_hook_run, _sync_git, thing_text, write)


FW_ROOT = Path(__file__).resolve().parents[2]
MDLLM = FW_ROOT / "tools" / "mdllm.py"

pytestmark = pytest.mark.skipif(
    not _git_supports_hook_run(),
    reason="git too old to run the installed hooks reliably")

SURFACE_ID = "a-rule"
SURFACE_REL = f"things/{SURFACE_ID}.md"
PLAN_ID = "finished-plan"
NOTE_REL = "things/a-note.md"


def _schema(git_gate: str | None) -> str:
    schema = {
        "schema_version": 1,
        "domain": "git-gate-scratch",
        "types": {
            "plan": {"statuses": ["not-started", "in-progress", "completed",
                                  "cancelled"],
                     "terminal_statuses": ["completed", "cancelled"]},
            "note": {"statuses": ["active", "archived"],
                     "terminal_statuses": ["archived"]},
        },
    }
    if git_gate is not None:
        schema["options"] = {"git_gate": git_gate}
    return yaml.safe_dump(schema, sort_keys=False)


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


def _commit(root: Path, message: str) -> subprocess.CompletedProcess:
    """A real `git commit`, hooks and all — never `--no-verify`."""
    return subprocess.run(
        ["git", "commit", "-q", "-m", message], cwd=root,
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        timeout=300)


def _out(result: subprocess.CompletedProcess) -> str:
    return (result.stdout or "") + (result.stderr or "")


def _workspace(tmp_path: Path, git_gate: str | None) -> Path:
    """A scratch workspace nested where a real one sits: its own repository
    (no `.markdownllm` sentinel), the mdllm git hooks installed, no harness
    settings, one definition surface, one note citing it, and a plan whose
    every box is ticked while it still says in-progress — the reckoning's
    mechanical band, which every close owes. `git_gate` is declared in the
    seed commit, so HEAD carries it from the second commit on."""
    root = tmp_path / "domain" / "scratch-workspace"
    root.mkdir(parents=True)
    _git(root, "init", "-q")
    _git(root, "config", "user.email", "fixture@example.com")
    _git(root, "config", "user.name", "fixture")
    write(root, "AGENTS.md", "---\nname: scratch\n---\n\n# Scratch workspace\n")
    write(root, "things/_schema.yaml", _schema(git_gate))
    write(root, SURFACE_REL, _surface("Every handoff names its next seat."))
    write(root, NOTE_REL, _note("Seat A applies the rule."))
    meta = {"id": PLAN_ID, "type": "plan", "status": "in-progress",
            "created": "2026-12-01"}
    write(root, f"things/{PLAN_ID}.md", thing_text(
        yaml.safe_dump(meta, sort_keys=False),
        body="# A finished plan\n\n- [x] one\n- [x] two\n"))
    install_hook(root)
    _git(root, "add", "-A")
    seeded = _commit(root, "create: the scratch workspace")
    assert seeded.returncode == 0, _out(seeded)
    return root


@pytest.fixture
def workspace(tmp_path: Path) -> Path:
    return _workspace(tmp_path, None)


@pytest.fixture
def blocking_workspace(tmp_path: Path) -> Path:
    return _workspace(tmp_path, "block")


@pytest.fixture
def reporting_workspace(tmp_path: Path) -> Path:
    return _workspace(tmp_path, "report")


def _restate_the_surface(root: Path) -> None:
    write(root, SURFACE_REL,
          _surface("Every handoff names its next seat and its deadline."))
    _git(root, "add", "-A")


def _touch_the_note(root: Path) -> None:
    write(root, NOTE_REL, _note("Seat A applies the rule, twice."))
    _git(root, "add", "-A")


# ------------------------------------------------------------- the mode

class TestTheModeIsDeclaredPerRepository:

    def test_an_undeclared_workspace_blocks(self, workspace):
        # Ruled 2026-12-13: blocking is the default in every repository.
        mode, why = git_gate_mode(workspace)
        assert mode == "block", why
        assert "undeclared" in why

    def test_a_declared_report_reports(self, reporting_workspace):
        mode, why = git_gate_mode(reporting_workspace)
        assert mode == "report", why
        assert "declared" in why

    def test_a_declared_block_blocks(self, blocking_workspace):
        mode, why = git_gate_mode(blocking_workspace)
        assert mode == "block", why
        assert "declared" in why

    def test_the_framework_root_blocks(self):
        # The real framework root: the `.markdownllm` sentinel, and its
        # schema declares `git_gate: block` (undeclared, it would block too).
        mode, why = git_gate_mode(FW_ROOT)
        assert mode == "block", why

    def test_an_undeclared_framework_root_blocks(self, tmp_path):
        root = tmp_path / "scratch-root"
        root.mkdir()
        _git(root, "init", "-q")
        _git(root, "config", "user.email", "fixture@example.com")
        _git(root, "config", "user.name", "fixture")
        write(root, ".markdownllm", "framework: scratch\nversion: 0.0.1\n")
        write(root, "_schema.yaml", _schema(None))
        _git(root, "add", "-A")
        _git(root, "commit", "-q", "-m", "seed")  # no hooks installed here
        mode, why = git_gate_mode(root)
        assert mode == "block", why
        assert "framework root" in why

    def test_a_malformed_declaration_fails_closed(self, tmp_path):
        root = _workspace(tmp_path, "sometimes")
        mode, why = git_gate_mode(root)
        assert mode == "block", why
        assert "fails closed" in why

    def test_the_declaration_is_read_at_head_not_from_the_candidate(
            self, blocking_workspace):
        # A commit cannot loosen its own gate: staging `report` over a HEAD
        # that declares `block` changes nothing until it is committed.
        write(blocking_workspace, "things/_schema.yaml", _schema("report"))
        _git(blocking_workspace, "add", "-A")
        assert git_gate_mode(blocking_workspace)[0] == "block"


# ------------------------------------------- the pre-commit cue leg, for real

class TestThePreCommitCueLeg:

    def test_an_undeclared_workspace_refuses(self, workspace):
        _restate_the_surface(workspace)
        before = _head(workspace)
        result = _commit(workspace, "update: the rule restated")
        out = _out(result)
        assert result.returncode != 0, out
        assert _head(workspace) == before
        assert "a claim moved or a thing closed with no cue on record" in out
        assert REPORT_ONLY_PREFIX not in out

    def test_a_workspace_declaring_report_lets_the_change_through_and_says_so(
            self, reporting_workspace):
        workspace = reporting_workspace
        _restate_the_surface(workspace)
        before = _head(workspace)
        result = _commit(workspace, "update: the rule restated")
        out = _out(result)
        assert result.returncode == 0, out
        assert _head(workspace) != before
        assert (f"{REPORT_ONLY_PREFIX} this commit would have been refused"
                in out), out
        assert "it was let through" in out
        assert "mdllm cues . --staged --raise" in out
        # The leg's own answer still names what owed the walk.
        assert SURFACE_ID in out
        assert "commit blocked" not in out

    def test_a_workspace_declaring_block_refuses(self, blocking_workspace):
        _restate_the_surface(blocking_workspace)
        before = _head(blocking_workspace)
        result = _commit(blocking_workspace, "update: the rule restated")
        out = _out(result)
        assert result.returncode != 0, out
        assert _head(blocking_workspace) == before
        assert "a claim moved or a thing closed with no cue on record" in out
        assert "commit blocked" in out
        assert REPORT_ONLY_PREFIX not in out

    def test_report_only_leaves_the_other_legs_blocking(self, reporting_workspace):
        workspace = reporting_workspace
        # The legs that blocked before item 2 still block in a workspace.
        write(workspace, "things/broken.md",
              thing_text("type: note\nstatus: active\ncreated: 2026-12-01"))
        _git(workspace, "add", "-A")
        before = _head(workspace)
        result = _commit(workspace, "create: a broken thing")
        assert result.returncode != 0, _out(result)
        assert _head(workspace) == before
        assert "validation Errors — commit blocked" in _out(result)

    def test_a_clean_commit_says_nothing_about_the_gate(self, workspace):
        _touch_the_note(workspace)
        result = _commit(workspace, "update: the note")
        assert result.returncode == 0, _out(result)
        assert REPORT_ONLY_PREFIX not in _out(result)


class TestTheCoordinatorAtAFrameworkRoot:
    """A real commit in a scratch framework root would also face the
    root-only coherence checks (catalog, kernel, docs), which a scratch tree
    cannot satisfy. So the real coordinator runs with only the cue leg, its
    child the real `cues --staged --view index`, against a scratch root that
    carries the sentinel and no declaration."""

    @staticmethod
    def _only_the_cue_leg(monkeypatch):
        monkeypatch.setattr(precommit, "_LEGS", tuple(
            leg for leg in precommit._LEGS if leg[0] == "cues"))
        # The children are spawned from this entry, not pytest's argv[0].
        monkeypatch.setattr(precommit, "_floor_entry", lambda: MDLLM)

    def test_the_framework_root_still_refuses(self, tmp_path, monkeypatch,
                                              capsys):
        root = tmp_path / "scratch-root"
        root.mkdir()
        _git(root, "init", "-q")
        _git(root, "config", "user.email", "fixture@example.com")
        _git(root, "config", "user.name", "fixture")
        write(root, ".markdownllm", "framework: scratch\nversion: 0.0.1\n")
        write(root, "_schema.yaml", _schema(None))
        write(root, SURFACE_REL, _surface("Every handoff names its next seat."))
        _git(root, "add", "-A")
        _git(root, "commit", "-q", "-m", "seed")  # no hooks installed here
        _restate_the_surface(root)
        self._only_the_cue_leg(monkeypatch)
        rc = precommit.cmd_precommit(Namespace(path=str(root)))
        out = capsys.readouterr().out
        assert rc == 1, out
        assert "a claim moved or a thing closed with no cue on record" in out
        assert "commit blocked" in out
        assert REPORT_ONLY_PREFIX not in out

    def test_a_workspace_reports_through_the_same_coordinator(
            self, reporting_workspace, monkeypatch, capsys):
        workspace = reporting_workspace
        _restate_the_surface(workspace)
        self._only_the_cue_leg(monkeypatch)
        rc = precommit.cmd_precommit(Namespace(path=str(workspace)))
        out = capsys.readouterr().out
        assert rc == 0, out
        assert f"{REPORT_ONLY_PREFIX} this commit would have been refused" in out

    def test_a_leg_that_cannot_ask_reports_loudly_in_a_workspace(
            self, reporting_workspace, monkeypatch, capsys):
        workspace = reporting_workspace
        # Fail-closed in report mode means: say so loudly, let it through.
        monkeypatch.setattr(precommit, "_run_leg",
                            lambda name, suffix, root, env, entry:
                            (name, 2, "## The cue question — could not look"))
        self._only_the_cue_leg(monkeypatch)
        rc = precommit.cmd_precommit(Namespace(path=str(workspace)))
        out = capsys.readouterr().out
        assert rc == 0, out
        assert "the cue question could not be asked (exit 2)" in out
        assert REPORT_ONLY_PREFIX in out

    def test_a_leg_that_cannot_ask_refuses_where_the_gate_blocks(
            self, blocking_workspace, monkeypatch, capsys):
        monkeypatch.setattr(precommit, "_run_leg",
                            lambda name, suffix, root, env, entry:
                            (name, 2, "## The cue question — could not look"))
        self._only_the_cue_leg(monkeypatch)
        rc = precommit.cmd_precommit(Namespace(path=str(blocking_workspace)))
        out = capsys.readouterr().out
        assert rc == 1, out
        assert "commit blocked" in out


# ----------------------------------------- the commit-msg close leg, for real

class TestTheCommitMsgCloseLeg:

    def test_a_workspace_lets_a_session_end_commit_through_and_says_so(
            self, reporting_workspace):
        workspace = reporting_workspace
        _touch_the_note(workspace)
        before = _head(workspace)
        result = _commit(workspace, "session-end: 2026-12-02, scratch session")
        out = _out(result)
        assert result.returncode == 0, out
        assert _head(workspace) != before
        assert (f"{REPORT_ONLY_PREFIX} this commit would have been refused"
                in out), out
        assert "reckoning's close unmet" in out
        assert "mdllm reckon . --close --apply" in out
        # The close's own answer still names what it owes.
        assert PLAN_ID in out

    def test_a_workspace_declaring_block_refuses_a_session_end_commit(
            self, blocking_workspace):
        _touch_the_note(blocking_workspace)
        before = _head(blocking_workspace)
        result = _commit(blocking_workspace,
                         "session-end: 2026-12-02, scratch session")
        out = _out(result)
        assert result.returncode != 0, out
        assert _head(blocking_workspace) == before
        assert "commit blocked" in out
        assert PLAN_ID in out
        assert REPORT_ONLY_PREFIX not in out

    def test_the_framework_root_still_refuses_a_session_end_message(
            self, tmp_path):
        # The commit-msg leg needs no coherence: run it as the hook does,
        # against a scratch root carrying the sentinel and no declaration.
        root = tmp_path / "scratch-root"
        root.mkdir()
        _git(root, "init", "-q")
        _git(root, "config", "user.email", "fixture@example.com")
        _git(root, "config", "user.name", "fixture")
        write(root, ".markdownllm", "framework: scratch\nversion: 0.0.1\n")
        write(root, "_schema.yaml", _schema(None))
        meta = {"id": PLAN_ID, "type": "plan", "status": "in-progress",
                "created": "2026-12-01"}
        write(root, f"things/{PLAN_ID}.md", thing_text(
            yaml.safe_dump(meta, sort_keys=False),
            body="# A finished plan\n\n- [x] one\n- [x] two\n"))
        _git(root, "add", "-A")
        _git(root, "commit", "-q", "-m", "seed")  # no hooks installed here
        message = tmp_path / "COMMIT_EDITMSG"
        message.write_text("session-end: 2026-12-02, scratch session\n",
                           encoding="utf-8")
        result = subprocess.run(
            [sys.executable, str(MDLLM), "cues", str(root), "--message",
             str(message)], cwd=root, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=300,
            env=dict(os.environ))
        out = _out(result)
        assert result.returncode == 1, out
        assert PLAN_ID in out
        assert REPORT_ONLY_PREFIX not in out

    def test_an_ordinary_subject_is_not_the_close_leg_s_question(
            self, workspace):
        _touch_the_note(workspace)
        result = _commit(workspace, "update: the note")
        assert result.returncode == 0, _out(result)
        assert REPORT_ONLY_PREFIX not in _out(result)
