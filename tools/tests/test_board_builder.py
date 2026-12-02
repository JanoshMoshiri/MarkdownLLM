"""The board builder (board-skill Phases 1-2): a derived view, scope as a
parameter, every input read from the records and the floor.

Run: python -m pytest tools/tests/test_board_builder.py -q
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pytest  # noqa: E402
from corpus_harness import _sync_git, thing_text, write  # noqa: E402

import importlib.util  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "board_build", Path(__file__).resolve().parents[1] / "board" / "build.py")
board = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(board)

TODAY = "2026-08-15"


def _commit(root: Path, msg: str, day: str = "2026-08-10") -> None:
    env = {**os.environ, "GIT_AUTHOR_DATE": f"{day}T12:00:00",
           "GIT_COMMITTER_DATE": f"{day}T12:00:00"}
    subprocess.run(["git", "add", "-A"], cwd=root, check=True)
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t",
                    "commit", "-q", "-m", msg], cwd=root, check=True, env=env)


def _plan(root: Path, i: str, status: str, extra: str = "", body: str = "") -> None:
    fm = (f"id: {i}\ntype: plan\nstatus: {status}\nversion: 1.0\n"
          f"created: 2026-08-01\n{extra}")
    write(root, f"things/plans/{i}.md",
          thing_text(fm, f"# Plan: {i}\n\n{body}"))


@pytest.fixture()
def repo(tmp_path, monkeypatch):
    monkeypatch.setenv("MDLLM_TODAY", TODAY)
    root = tmp_path / "scope"
    (root / "things").mkdir(parents=True)
    _sync_git(root, "init", "-q", "-b", "main")
    _plan(root, "p-doing", "in-progress",
          body="- [x] **Phase 1.** a\n- [ ] **Phase 2.** b\n")
    _plan(root, "p-paused", "paused")
    _plan(root, "p-backlog", "not-started")
    _plan(root, "p-blocked", "blocked")
    _plan(root, "p-ready", "not-started", "agent_ready: true\n")
    _plan(root, "p-fired", "in-progress",
          "triggers:\n  - type: time\n    condition: \"2026-08-01 reached\"\n"
          "    action: surface\n")
    write(root, "things/workflows/run-x.md", thing_text(
        "id: run-x\ntype: workflow-run\nstatus: active\nversion: 1.0\n"
        "created: 2026-08-01\ndefinition: dispatch\ncurrent_stage: route",
        "# Run x\n"))
    write(root, "things/tickets/t-1.md", thing_text(
        "id: t-1\ntype: ticket\nstatus: open\nversion: 1.0\ncreated: 2026-08-01",
        "# Ticket one\n"))
    write(root, "things/workflows/dispatch-loop.md", thing_text(
        "id: dispatch-loop\ntype: workflow-definition\nstatus: evolving\n"
        "version: 1.0\ncreated: 2026-08-01\ncarrier:\n  type: dispatch\n"
        "  map:\n    sent: routing\nstages:\n  - id: routing\n    to: [done]\n"
        "  - id: done", "# Dispatch loop\n"))
    write(root, "things/dispatches/d-1.md", thing_text(
        "id: d-1\ntype: dispatch\nstatus: sent\nversion: 1.0\ncreated: 2026-08-01",
        "# Dispatch one\n"))
    _plan(root, "p-old", "in-progress")
    _commit(root, "seed: records", day="2026-06-01")
    # p-old stays stale (touched 2026-06-01); the rest are touched recently.
    for i in ("p-doing", "p-paused", "p-backlog", "p-blocked", "p-ready",
              "p-fired"):
        p = root / f"things/plans/{i}.md"
        p.write_text(p.read_text(encoding="utf-8") + "\nnote\n", encoding="utf-8")
    for rel in ("things/workflows/run-x.md", "things/tickets/t-1.md"):
        p = root / rel
        p.write_text(p.read_text(encoding="utf-8") + "\nnote\n", encoding="utf-8")
    _commit(root, "update: touch", day="2026-08-10")
    origin = tmp_path / "origin.git"
    subprocess.run(["git", "init", "-q", "--bare", str(origin)], check=True)
    _sync_git(root, "remote", "add", "origin", str(origin))
    _sync_git(root, "push", "-q", "-u", "origin", "main")
    # One unpublished change: committed locally, not on the remote.
    p = root / "things/plans/p-backlog.md"
    p.write_text(p.read_text(encoding="utf-8") + "\nlocal\n", encoding="utf-8")
    _commit(root, "update: local only", day="2026-08-12")
    return root


def _cards(root: Path, tmp_path: Path, *extra: str):
    out = tmp_path / "board.html"
    rc = board.main(["--root", str(root), "--out", str(out), *extra])
    assert rc == 0
    page = out.read_text(encoding="utf-8")
    raw = re.search(r"const DATA = (\[.*?\]);\nconst LANES", page, re.S).group(1)
    return page, {c["id"]: c for c in json.loads(raw.replace("<\\/", "</"))}


def test_lanes_follow_status_triggers_and_age(repo, tmp_path):
    _, cards = _cards(repo, tmp_path)
    lanes = {i: c["c"] for i, c in cards.items()}
    assert lanes["p-doing"] == "doing"
    assert lanes["p-old"] == "stalled"
    assert lanes["p-paused"] == "paused"
    assert lanes["p-backlog"] == "backlog"
    assert lanes["p-blocked"] == "waiting"
    assert lanes["t-1"] == "waiting"
    assert lanes["p-fired"] == "review"
    assert cards["p-fired"]["fired"] == "2026-08-01"
    assert cards["p-doing"]["ph"] == "1/2"


def test_workflow_run_card_carries_its_stage(repo, tmp_path):
    _, cards = _cards(repo, tmp_path)
    assert cards["run-x"]["t"] == "workflow-run"
    assert cards["run-x"]["stage"] == "route"
    assert cards["run-x"]["c"] == "doing"


def test_carrier_bound_thing_is_a_run_at_its_mapped_stage(repo, tmp_path):
    _, cards = _cards(repo, tmp_path)
    assert cards["d-1"]["t"] == "dispatch"
    assert cards["d-1"]["stage"] == "routing"  # status `sent` through the map
    assert "dispatch-loop" not in cards  # the definition itself is no card


def test_agent_ready_is_read_from_the_record(repo, tmp_path):
    page, cards = _cards(repo, tmp_path)
    assert cards["p-ready"]["ready"] is True
    assert cards["p-doing"]["ready"] is False
    assert "agent-ready" in page


def test_unpublished_change_is_flagged_per_repo(repo, tmp_path):
    page, cards = _cards(repo, tmp_path)
    assert cards["p-backlog"]["local"] is True
    assert cards["p-doing"]["local"] is False
    assert "1 commit(s) ahead of origin/main" in page


def test_mdllm_today_pins_the_date_and_ages(repo, tmp_path):
    page, cards = _cards(repo, tmp_path)
    assert "on 2026-08-15" in page
    assert cards["p-old"]["age"] == 75  # 2026-06-01 -> 2026-08-15
    assert cards["p-doing"]["age"] == 5  # touched 2026-08-10


def test_include_adds_a_second_repo_and_labels_cards(repo, tmp_path):
    other = tmp_path / "other"
    (other / "things").mkdir(parents=True)
    _sync_git(other, "init", "-q", "-b", "main")
    _plan(other, "o-plan", "in-progress")
    _commit(other, "seed", day="2026-08-10")
    _, cards = _cards(repo, tmp_path, "--include", str(other))
    assert cards["o-plan"]["repo"] == "other"
    assert cards["p-doing"]["repo"] == "scope"


def test_builder_writes_only_the_out_file(repo, tmp_path):
    before = subprocess.run(["git", "status", "--porcelain"], cwd=repo,
                            capture_output=True, text=True).stdout
    _cards(repo, tmp_path)
    after = subprocess.run(["git", "status", "--porcelain"], cwd=repo,
                           capture_output=True, text=True).stdout
    assert before == after
