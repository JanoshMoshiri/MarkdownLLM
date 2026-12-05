"""The doorbell line on `mdllm ticket send`.

On 2026-12-02/03 a turn waited 14 hours because the session that sent it
never armed its own watch (reviews/REVIEW-doorbell-diagnosis-2026-12-03-claude.md).
After a send addressed to another seat, the command now prints one advisory
line: the sender's own watch first, then the recipient's — "on" or "off" only
when this clone can see the recipient's watch, otherwise "can't tell".

What is pinned here: the wording an operator reads, the five cases the
operator asked for (sender armed / unarmed; recipient on / off / unknown), a
recipient armed in another worktree of the clone, and that the line can
never fail or block the send.
"""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import mdllm  # noqa: E402
from markdownllm import ticket as ticket_mod  # noqa: E402
from markdownllm import watch as watch_mod  # noqa: E402
from markdownllm.watch import WatchConfig  # noqa: E402

from corpus_harness import _sync_git, thing_text, write  # noqa: E402

LOOP = {
    "id": "pair-loop",
    "type": "workflow-definition",
    "status": "draft",
    "created": "2026-12-05",
    "stages": [
        {"id": "alpha", "to": ["beta", "closed"], "actor": "alpha"},
        {"id": "beta", "to": ["alpha", "closed"], "actor": "beta"},
        {"id": "closed", "to": ["alpha", "beta"]},
    ],
}

BODY = "# Over to you\n\nPlease look at the draft.\n\n## Standing\n\n- open: the draft\n"
DEAD_PID = "999999999"


@pytest.fixture
def desk(tmp_path: Path) -> Path:
    root = tmp_path / "desk"
    root.mkdir()
    _sync_git(root, "init", "-q")
    write(root, "_schema.yaml", yaml.safe_dump({
        "schema_version": 1,
        "domain": "doorbell-fixture",
        "types": {"ticket": {"statuses": ["alpha", "beta", "closed"],
                             "terminal_statuses": ["closed"]}},
    }, sort_keys=False))
    write(root, "things/pair-loop.md",
          thing_text(yaml.safe_dump(LOOP, sort_keys=False)))
    write(root, "things/tickets/ticket-draft.md", thing_text(
        "id: ticket-draft\ntype: ticket\nstatus: alpha\nversion: 1.0\n"
        "created: 2026-12-05\ntags: [ticket]\n", body=BODY))
    _sync_git(root, "add", "-A")
    _sync_git(root, "commit", "-q", "-m", "create: the desk")
    _sync_git(root, "config", "--local", "mdllm.seat.name", "alpha")
    return root


def _send(root: Path, to: str = "beta") -> int:
    args = mdllm.build_cli().parse_args([
        "ticket", "send", str(root / "things" / "tickets" / "ticket-draft.md"),
        "--to", to, "--title", "Reviewed", "--message", "Two findings."])
    return args.fn(args)


def _lock(root: Path, role: str, pid: str, seat: str | None = None) -> Path:
    path = watch_mod.lock_path_for(WatchConfig(
        root=root.resolve(), role=role, definition_id="pair-loop",
        seat=seat if seat is not None else role))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(pid, encoding="utf-8")
    return path


def _bell(out: str) -> str:
    lines = [ln for ln in out.splitlines() if "wake-up check:" in ln]
    assert len(lines) == 1, out
    return lines[0]


class TestSenderSide:
    def test_unarmed_sender_is_told_the_exact_command(self, desk, capsys,
                                                      monkeypatch):
        monkeypatch.chdir(desk)
        assert _send(desk) == 0
        line = _bell(capsys.readouterr().out)
        assert ("you will not be woken when they reply — arm "
                "`mdllm watch . --definition pair-loop --exit-on-wake` "
                "in the background") in line

    def test_armed_sender_is_told_they_will_be_woken(self, desk, capsys):
        _lock(desk, "alpha", str(os.getpid()))
        assert _send(desk) == 0
        line = _bell(capsys.readouterr().out)
        assert "your watch is on, so you will be woken when they reply" in line
        assert "you will not be woken" not in line

    def test_a_dead_senders_lock_is_not_armed(self, desk, capsys):
        _lock(desk, "alpha", DEAD_PID)
        assert _send(desk) == 0
        assert "you will not be woken when they reply" in _bell(
            capsys.readouterr().out)


class TestRecipientSide:
    def test_recipient_on_in_this_clone(self, desk, capsys):
        _lock(desk, "beta", str(os.getpid()))
        assert _send(desk) == 0
        assert "beta's watch: on, so they will be woken." in _bell(
            capsys.readouterr().out)

    def test_recipient_off_in_this_clone(self, desk, capsys):
        """Their lock is here but nobody holds it: the watch ran here and
        stopped."""
        _lock(desk, "beta", DEAD_PID)
        assert _send(desk) == 0
        assert ("beta's watch: off, so nothing will wake them until it is "
                "started.") in _bell(capsys.readouterr().out)

    def test_recipient_unknown(self, desk, capsys):
        assert _send(desk) == 0
        assert ("beta's watch: can't tell (another machine or harness)."
                in _bell(capsys.readouterr().out))

    def test_recipient_armed_in_another_worktree_of_the_clone(
            self, desk, tmp_path, capsys):
        linked = tmp_path / "beta-linked"
        r = _sync_git(desk, "worktree", "add", "-q", "-b", "beta-wt",
                      str(linked))
        assert r.returncode == 0, r.stderr
        _lock(linked, "beta", str(os.getpid()))
        assert _send(desk) == 0
        assert "beta's watch: on" in _bell(capsys.readouterr().out)


class TestNeverInTheWay:
    def test_closing_a_ticket_prints_no_line(self, desk, capsys):
        assert _send(desk, to="closed") == 0
        assert "wake-up check" not in capsys.readouterr().out

    def test_a_broken_check_never_fails_the_send(self, desk, capsys,
                                                 monkeypatch):
        def boom(*a, **k):
            raise RuntimeError("anything at all")
        monkeypatch.setattr(ticket_mod, "doorbell_line", boom)
        assert _send(desk) == 0
        out = capsys.readouterr().out
        assert "mdllm ticket: wrote" in out and "wake-up check" not in out

    def test_a_corpus_with_no_loop_prints_no_line(self, tmp_path, capsys):
        write(tmp_path, "_schema.yaml", yaml.safe_dump({
            "schema_version": 1, "domain": "x",
            "types": {"ticket": {"statuses": ["alpha", "beta", "closed"]}},
        }, sort_keys=False))
        path = write(tmp_path, "things/t.md", thing_text(
            "id: t\ntype: ticket\nstatus: alpha\nversion: 1.0\n"
            "created: 2026-12-05\n", body=BODY))
        args = mdllm.build_cli().parse_args([
            "ticket", "send", str(path), "--to", "beta", "--title", "T",
            "--message", "M"])
        assert args.fn(args) == 0
        assert "wake-up check" not in capsys.readouterr().out

    def test_the_check_takes_milliseconds_not_seconds(self, desk):
        meta = {"linked_things": []}
        path = desk / "things" / "tickets" / "ticket-draft.md"
        start = time.perf_counter()
        line = ticket_mod.doorbell_line(path, meta, "beta")
        elapsed = time.perf_counter() - start
        assert line is not None
        # A handful of local git calls; generous for a loaded Windows box.
        assert elapsed < 2.0, elapsed
