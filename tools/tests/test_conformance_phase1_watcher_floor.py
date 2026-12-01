"""Conformance Phase 1, item 1 — the watcher validates at the remote ref.

The acceptance check, committed ahead of the build (conformance-roadmap,
rule 1). Nothing in `tools/markdownllm/` is changed by the commit that adds
this file; the builder does not touch it (rule 2).

The roadmap's check, as written:

    A test builds a remote holding a ticket turn that fails the floor,
    committed with hooks skipped. The watcher exits with a distinct refusal
    and no wake. The same turn made valid wakes the seat.

Today the watcher reads the remote ref and wakes the addressed seat without
running the floor on what it read (conformance-roadmap, What It Rests On).
So the refusal case is marked `xfail(strict=True)`: it fails now, and the
moment the behaviour exists it XPASSes, which strict mode turns into a
failure, forcing the builder to remove the marker.

The failing turn is the one the ticket fix of 2026-11-27 refuses at commit:
a ticket created on or after 2026-11-28 whose body keeps an earlier turn
under a level-2 heading. `ticket_body_findings` makes that an Error whatever
the schema's options say, so it is a floor failure the pre-commit hook would
have refused — and `--no-verify` is exactly how it reaches the remote anyway.

**The exit code this check expects does not exist yet.** standing-watch.md's
exit-code table has 0 (this role's turn, or a quiet `--once`), 1 (the poll
failed), 2 (refused to arm) and 3 (already watching). A record that fails the
floor at the remote head is none of those: 0 would rise a harness bound to
`--exit-on-wake`, and 1 reads as a blind poll to retry. The check expects
**4**, the next free code, meaning "the remote head fails the floor; nobody
was woken". When it is built, the spec's table gains that row.

Network is never touched: the remote is a bare repository on disk.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from markdownllm import watch as watch_mod  # noqa: E402
from markdownllm.model import SEV_ERROR  # noqa: E402
from markdownllm.repository_view import RepositoryView  # noqa: E402
from markdownllm.validation import validate_corpus  # noqa: E402

from corpus_harness import _sync_git, thing_text, write  # noqa: E402


# The exit code the refusal is expected to carry. Not yet in standing-watch.md.
FLOOR_REFUSED_EXIT = 4

TICKET_ID = "ticket-seat-a-seat-b"
TICKET_REL = f"things/{TICKET_ID}.md"

LOOP = {
    "id": "ad-hoc-message-loop",
    "type": "workflow-definition",
    "status": "draft",
    "created": "2026-12-01",
    "stages": [
        {"id": "seat-a", "to": ["seat-b", "closed"], "actor": "seat-a"},
        {"id": "seat-b", "to": ["seat-a", "closed"], "actor": "seat-b"},
        {"id": "closed", "to": []},
    ],
}

OPENING = "# Review the parser\n\nSeat A here. Please review the parser change.\n"

# The valid reply: one message under one title.
VALID_REPLY = "# Parser reviewed\n\nTwo findings; both are fixed in the branch.\n"

# The failing reply: the earlier turn kept under a level-2 heading, the shape
# the ticket fix refuses for any ticket created from 2026-11-28.
FAILING_REPLY = (
    "# Parser reviewed\n\n"
    "Two findings; both are fixed in the branch.\n\n"
    "## Earlier turn\n\n"
    "Seat A here. Please review the parser change.\n"
)


def _ticket(status: str, body: str) -> str:
    meta = {"id": TICKET_ID, "type": "ticket", "status": status,
            "created": "2026-12-01"}
    return thing_text(yaml.safe_dump(meta, sort_keys=False), body=body)


class _Args:
    def __init__(self, **kw):
        self.__dict__.update(kw)


def _watch(root: Path, role: str, **kw) -> int:
    base = dict(path=str(root), role=role, definition="ad-hoc-message-loop",
                field="status", remote="origin", branch="main",
                interval=0.0, exit_on_wake=False, once=True,
                state=str(root / f".watch-{role}.json"))
    base.update(kw)
    return watch_mod.cmd_watch(_Args(**base))


def _git(cwd: Path, *args: str) -> None:
    result = _sync_git(cwd, *args)
    assert result.returncode == 0, (args, result.stderr)


@pytest.fixture
def clones(tmp_path: Path):
    """A bare remote and two clones: seat A sends, seat B is addressed.

    The ticket opens addressed to seat A, so seat B's first watch baselines
    with nothing to do.
    """
    bare = tmp_path / "origin.git"
    _git(tmp_path, "init", "-q", "--bare", str(bare))
    _git(tmp_path, "--git-dir", str(bare), "symbolic-ref", "HEAD",
         "refs/heads/main")

    sender = tmp_path / "seat-a"
    _git(tmp_path, "clone", "-q", str(bare), str(sender))
    _sync_git(sender, "checkout", "-q", "-b", "main")  # may already be on main
    write(sender, "_schema.yaml", yaml.safe_dump({
        "schema_version": 1,
        "domain": "conformance-watch-fixture",
        "types": {"ticket": {
            "statuses": ["seat-a", "seat-b", "closed"],
            "terminal_statuses": ["closed"],
        }},
    }, sort_keys=False))
    write(sender, "things/ad-hoc-message-loop.md",
          thing_text(yaml.safe_dump(LOOP, sort_keys=False)))
    write(sender, TICKET_REL, _ticket("seat-a", OPENING))
    _git(sender, "add", "-A")
    _git(sender, "commit", "-q", "-m", "create: the loop and the ticket")
    _git(sender, "push", "-q", "-u", "origin", "main")

    addressee = tmp_path / "seat-b"
    _git(tmp_path, "clone", "-q", str(bare), str(addressee))
    _sync_git(addressee, "checkout", "-q", "-b", "main", "origin/main")  # likewise
    return sender, addressee


def _send(sender: Path, body: str, message: str) -> None:
    """Seat A hands the ticket to seat B, hooks skipped on commit and push."""
    write(sender, TICKET_REL, _ticket("seat-b", body))
    _git(sender, "commit", "--no-verify", "-qam", message)
    _git(sender, "push", "--no-verify", "-q", "origin", "main")


def _remote_ticket_errors(clone: Path) -> list:
    """The floor's Errors on the ticket, at the remote head as seat B sees it."""
    _git(clone, "fetch", "-q", "origin")
    head = _sync_git(clone, "rev-parse", "origin/main").stdout.strip()
    _, findings = validate_corpus(clone, RepositoryView.commit(clone, head))
    return [f for f in findings
            if f.severity == SEV_ERROR and f.thing == TICKET_ID]


class TestTheFixtureIsWhatItClaims:
    """Preconditions, so the expected failure below fails for its reason.

    If either of these broke, the xfail would hide it; they run as ordinary
    tests so a fixture that stopped failing the floor is seen.
    """

    def test_the_failing_turn_fails_the_floor_at_the_remote_ref(self, clones):
        sender, addressee = clones
        _send(sender, FAILING_REPLY, "turn: seat-b (hooks skipped)")
        errors = _remote_ticket_errors(addressee)
        assert errors, "the fixture turn must carry a floor Error"
        assert any("Earlier turn" in f.message for f in errors)

    def test_the_valid_turn_passes_the_floor_at_the_remote_ref(self, clones):
        sender, addressee = clones
        _send(sender, VALID_REPLY, "turn: seat-b")
        assert _remote_ticket_errors(addressee) == []


class TestTheWatcherValidatesAtTheRemoteRef:

    @pytest.mark.xfail(strict=True, reason=(
        "conformance Phase 1 item 1, check committed ahead of the build, "
        "operator approval pending"))
    def test_a_turn_that_fails_the_floor_wakes_nobody_and_is_refused(
            self, clones, capsys):
        sender, addressee = clones
        assert _watch(addressee, "seat-b") == 0
        assert "baseline: 1 thing(s)" in capsys.readouterr().out

        # Seat A hands over with a body the floor refuses, hooks skipped.
        _send(sender, FAILING_REPLY, "turn: seat-b (hooks skipped)")

        code = _watch(addressee, "seat-b", exit_on_wake=True)
        out = capsys.readouterr().out
        # No wake: no wake line and no message delivered.
        assert "SEAT-B UP" not in out
        assert "--- message:" not in out
        # A distinct refusal, reported: its own exit code, never 0 (which a
        # harness bound to --exit-on-wake would rise on) and never 1 (a blind
        # poll), and the output names the thing that failed.
        assert code == FLOOR_REFUSED_EXIT
        assert TICKET_ID in out

        # The same turn made valid wakes the seat.
        _send(sender, VALID_REPLY, "turn: seat-b (body fixed)")
        assert _watch(addressee, "seat-b", exit_on_wake=True) == 0
        out = capsys.readouterr().out
        assert "SEAT-B UP" in out
        assert "Two findings; both are fixed in the branch." in out

    def test_a_valid_turn_wakes_the_addressed_seat(self, clones, capsys):
        sender, addressee = clones
        assert _watch(addressee, "seat-b") == 0
        capsys.readouterr()

        _send(sender, VALID_REPLY, "turn: seat-b")

        assert _watch(addressee, "seat-b", exit_on_wake=True) == 0
        out = capsys.readouterr().out
        assert f"SEAT-B UP: {TICKET_ID} is at 'seat-b' (was seat-a)" in out
        assert "Two findings; both are fixed in the branch." in out
