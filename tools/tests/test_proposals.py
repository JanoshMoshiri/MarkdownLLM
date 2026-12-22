"""Capture without session end, and the question at session start
(capture.py, proposals.py; the-learning-loop step 4): the scheduled run files
proposals whose figures come from dated evidence, an attended session start
carries one question until it is ruled, each ruling has its effect and is
scored by model, and an unattended session is asked nothing.

Temporary repositories and a stand-in harness only; nothing is launched.

Run: python -m pytest tools/tests/test_proposals.py tools/tests/test_architecture_fitness.py -q
"""

import datetime as dt
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import mdllm  # noqa: E402,F401
from markdownllm import capture, dispatch_inbox as di, proposals as pr  # noqa: E402
from markdownllm.done import claude_project_dir_name  # noqa: E402

MODEL = "model-under-test-1"
SPOKEN = ("every time I open this on my phone the table is too wide to read "
          "and I end up walking back to the desk")


def _git(repo, *args, date=None):
    env = dict(os.environ)
    if date:
        env.update(GIT_AUTHOR_DATE=f"{date}T10:00:00", GIT_COMMITTER_DATE=f"{date}T10:00:00")
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True,
                          text=True, env=env).stdout.strip()


def _commit(repo, name, date, subject):
    (repo / name).write_text(subject, encoding="utf-8")
    _git(repo, "add", "-A")
    _git(repo, "commit", "-q", "-m", subject, date=date)
    return _git(repo, "rev-parse", "--short", "HEAD")


def _new(path):
    path.mkdir(parents=True)
    _git(path, "init", "-q")
    _git(path, "config", "user.email", "t@example.invalid")
    _git(path, "config", "user.name", "t")
    return path


@pytest.fixture
def estate(tmp_path, monkeypatch):
    monkeypatch.setenv("MDLLM_TODAY", "2026-12-20")
    monkeypatch.delenv("MDLLM_UNATTENDED", raising=False)
    monkeypatch.delenv("MDLLM_LIFECYCLE_CHANNEL", raising=False)
    root = _new(tmp_path / "estate")
    (root / ".gitignore").write_text("domain/\n", encoding="utf-8")
    (root / ".markdownllm").write_text("version: 1.0.0\n", encoding="utf-8")
    (root / "AGENTS.md").write_text("---\nid: a\ntype: agent\n---\n\n# A\n", encoding="utf-8")
    ins = root / "things" / "insights"
    ins.mkdir(parents=True)
    (ins / "wide-tables-do-not-travel.md").write_text(
        "---\nid: wide-tables-do-not-travel\ntype: insight\nstatus: active\nversion: 1.0\n"
        "created: 2026-11-28\n---\n\n# Wide tables do not travel\n", encoding="utf-8")
    ws = _new(root / "domain" / "ws")
    (ws / "AGENTS.md").write_text("---\nframework_root: ../..\n---\n\n# W\n", encoding="utf-8")
    _commit(ws, "w.md", "2026-12-10", "workspace work")
    return root, ws


def _harness(*items, seen=None, code=0):
    def launcher(cmd, payload, repo, timeout_s, harness):
        if seen is not None:
            seen.append((cmd, payload, repo))
        body = "Here it is.\n" + json.dumps({"proposals": list(items)})
        return code, json.dumps({"result": body, "total_cost_usd": 0.5,
                                 "usage": {"input_tokens": 10, "output_tokens": 5},
                                 "modelUsage": {"small": {"outputTokens": 1},
                                                MODEL: {"outputTokens": 9}}}), ""
    return launcher


def _item(pid, refs, **kw):
    return {"id": pid, "insight": None, "pain": f"The pain called {pid}",
            "suggestion": "Say so in the skill", "destination": "skill", "place": "skills/board",
            "evidence": [{"ref": r, "what": "it happened"} for r in refs], **kw}


def _run(root, tmp_path, *items, scope=(), **kw):
    # a second look on the same day reads only that day; these read the month
    (di.dispatch_dir(root) / "lookback" / "capture-root.json").unlink(missing_ok=True)
    return capture.run_captures(root, list(scope), launcher=_harness(*items, **kw), force=["."],
                                transcripts_base=tmp_path / "projects")


def _stored(root):
    return {p.id: p for p in pr.load(di.dispatch_dir(root))[0]}


def _start(root, **env):
    full = {k: v for k, v in os.environ.items() if k != "MDLLM_UNATTENDED"}
    full.update(env)
    return subprocess.run([sys.executable, str(Path(mdllm.__file__)), "session-start", str(root),
                           "--digest"], capture_output=True, text=True, encoding="utf-8",
                          env=full, check=True).stdout


def test_figures_come_from_dated_evidence_and_nothing_enters_the_tree(estate, tmp_path):
    root, _ = estate
    a = _commit(root, "a", "2026-11-28", "fix: table")
    b = _commit(root, "b", "2026-12-05", "fix: table again")
    b2 = _commit(root, "b2", "2026-12-05", "fix: same day")
    folder = tmp_path / "projects" / claude_project_dir_name(root)
    folder.mkdir(parents=True)
    (folder / "abcdef0123.jsonl").write_text(json.dumps(
        {"type": "user", "timestamp": "2026-12-20T09:00:00Z",
         "message": {"content": SPOKEN}}) + "\n", encoding="utf-8")
    seen = []
    # the model's own claim about dates and counts is not a field anyone reads
    [res] = _run(root, tmp_path, _item("phone-tables", [a, b, b2, "s1", "0000000", "s9"],
                                       days=400, occasions=99), seen=seen)[:1]
    assert res["state"] == "ok" and res["filed"] == ["phone-tables"]
    p = _stored(root)["phone-tables"]
    assert (p.span_days, p.occasions) == (23, 3)      # the two same-day commits are one occasion
    assert len(p.evidence) == 4 and p.data["model"] == MODEL
    assert _git(root, "status", "--porcelain") == ""
    cmd, payload, _ = seen[0]
    assert "Write" not in cmd[:cmd.index("--disallowedTools")]
    assert SPOKEN in payload and "wide-tables-do-not-travel" in payload


def test_what_is_refused(estate, tmp_path):
    root, _ = estate
    a = _commit(root, "a", "2026-12-01", "one")
    folder = tmp_path / "projects" / claude_project_dir_name(root)
    folder.mkdir(parents=True)
    (folder / "s.jsonl").write_text(json.dumps(
        {"type": "user", "timestamp": "2026-12-20T09:00:00Z",
         "message": {"content": SPOKEN}}) + "\n", encoding="utf-8")
    res = _run(root, tmp_path, _item("no-evidence", ["0000000"]),
               _item("quotes-them", [a], pain=SPOKEN), _item("nowhere", [a], destination="poem"),
               _item("ghost", [a], insight="not-an-insight"), _item("one-day", [a]))[0]
    assert res["filed"] == ["one-day"] and len(res["refused"]) == 4
    assert pr.session_lines(root) == []               # one day only: kept, not asked
    # seen again, it gains the day and is asked; its words stand
    b = _commit(root, "b", "2026-12-08", "two")
    _run(root, tmp_path, _item("one-day", [a, b], pain="Reworded"))
    p = _stored(root)["one-day"]
    assert p.occasions == 2 and "Reworded" not in p.data["pain"]
    assert "one-day" in "\n".join(pr.session_lines(root))


def test_a_known_insight_is_evidence_for_itself(estate, tmp_path):
    root, _ = estate
    a = _commit(root, "a", "2026-12-01", "one")
    _run(root, tmp_path, _item("another-name", ["wide-tables-do-not-travel", a],
                               insight="wide-tables-do-not-travel"))
    [p] = _stored(root).values()
    assert p.id == "wide-tables-do-not-travel" and p.span_days == 4


def test_the_look_backs_verdicts_reach_the_launch_until_it_is_completed(estate, tmp_path):
    root, _ = estate
    _commit(root, "a", "2026-12-01", "one")
    draft = root / "things" / "retrospectives" / "look-back-2026-12-14.md"
    draft.parent.mkdir()
    text = ("---\nid: look-back-2026-12-14\ntype: retrospective\nstatus: draft\n---\n\n"
            "| `wide-tables-do-not-travel` | right | borne out twice |\n"
            "| `other` | untested | nothing |\n")
    seen = []
    for status in ("draft", "complete"):
        draft.write_text(text.replace("status: draft", f"status: {status}"), encoding="utf-8")
        _run(root, tmp_path, seen=seen)
    assert "`wide-tables-do-not-travel` — right: borne out twice" in seen[0][1]
    assert "`other` — untested" not in seen[0][1]
    assert "Verdicts the look-back proposed" not in seen[1][1]


def test_session_start_asks_one_strongest_first_and_an_unattended_one_does_not(estate, tmp_path):
    root, ws = estate
    refs = [_commit(root, f"f{i}", f"2026-12-0{i}", f"c{i}") for i in range(1, 5)]
    _run(root, tmp_path, _item("weaker", refs[:2]), _item("stronger", refs))
    text = _start(root)
    assert text.count("QUESTION FOR THE OPERATOR") == 1
    assert ('Over 4 days (2026-12-01 to 2026-12-04) this came up on 4 separate days: '
            'The pain called stronger.') in text
    assert "1 more waiting" in text and "weaker" not in text
    assert text.index("QUESTION FOR THE OPERATOR") < text.index("**Version:**")
    assert _stored(root)["stronger"].data["shown"] == 1
    quiet = _start(root, MDLLM_UNATTENDED="1")
    assert "QUESTION" not in quiet and "stronger" not in quiet
    assert _stored(root)["stronger"].data["shown"] == 1
    assert "stronger" not in "\n".join(pr.session_lines(ws))   # another workspace's session


def test_the_root_is_asked_about_a_workspace_and_the_workspace_about_itself(estate, tmp_path):
    root, ws = estate
    a, b = (_commit(ws, n, d, n) for n, d in (("x", "2026-12-11"), ("y", "2026-12-13")))
    capture.run_captures(root, ["domain/ws"], force=["domain/ws"], max_runs=2,
                         launcher=_harness(_item("ws-pain", [a, b])),
                         transcripts_base=tmp_path / "none")
    assert "In `domain/ws`: Over 3 days" in "\n".join(pr.session_lines(root))
    assert "ws-pain" in "\n".join(pr.session_lines(ws))


def test_each_ruling_has_its_effect_and_is_scored(estate, tmp_path, monkeypatch):
    root, _ = estate
    days = [_commit(root, f"f{i}", f"2026-12-{i:02d}", f"c{i}") for i in range(1, 9)]
    ids = ["agreed", "altered", "putoff", "dropped"]
    items = [_item(n, days[2 * i:2 * i + 2]) for i, n in enumerate(ids)]
    _run(root, tmp_path, *items[:3])
    _run(root, tmp_path, items[3])
    monkeypatch.setenv("MDLLM_UNATTENDED", "1")
    assert not pr.rule(root, "agreed", "do-it", "yes")[0]
    monkeypatch.delenv("MDLLM_UNATTENDED")
    assert not pr.rule(root, "agreed", "do-it", " ")[0]        # their words are required
    assert not pr.rule(root, "agreed", "maybe", "x")[0]

    ok, said = pr.rule(root, "agreed", "do-it", "yes, go")
    assert ok and "skills/board" in said and "status: promoted" in said
    ok, said = pr.rule(root, "altered", "change-it", "only for tables")
    assert ok and "as the operator put it" in said
    ok, said = pr.rule(root, "putoff", "not-now", "ask me later")
    assert ok and "2027-01-03" in said
    ok, said = pr.rule(root, "dropped", "drop-it", "not a real problem")
    assert ok and not pr.rule(root, "dropped", "do-it", "changed my mind")[0]

    text = "\n".join(pr.session_lines(root))
    assert "QUESTION" not in text and "not made yet" in text and "`agreed`" in text
    _commit(root, "made", None, "skill: board, narrower (agreed)")
    assert "`agreed`" not in "\n".join(pr.session_lines(root))
    # put off comes back on its day; dropped never does, reworded or renamed
    monkeypatch.setenv("MDLLM_TODAY", "2027-01-03")
    assert "`putoff`" in "\n".join(pr.session_lines(root))
    res = _run(root, tmp_path, items[3], _item("dropped-renamed", days[6:8]))[0]
    assert res["filed"] == [] and len(res["refused"]) == 2
    [_, row] = pr.tally_lines(pr.load(di.dispatch_dir(root))[0])
    assert row == f"- {MODEL}: 3 ruled — agreed 1, changed 1, dropped 1; put off 1 time(s)"
    r = _stored(root)["altered"].rulings[0]
    assert (r["words"], r["on"], r["model"]) == ("only for tables", "2026-12-20", MODEL)


def test_no_launch_when_nothing_happened_or_the_queue_is_full(estate, tmp_path, monkeypatch):
    root, _ = estate
    seen = []
    _commit(root, "old", "2026-10-01", "long ago")
    assert _run(root, tmp_path, seen=seen)[0]["state"] == "nothing happened"
    d = [_commit(root, f"f{i}", f"2026-12-{i:02d}", f"c{i}") for i in range(1, 11)]
    for i in range(5):
        _run(root, tmp_path, _item(f"waiting-{i}", d[2 * i:2 * i + 2]))
    monkeypatch.setenv("MDLLM_TODAY", "2026-12-26")    # six days on: not due
    assert capture.run_captures(root, [], launcher=_harness(seen=seen)) == []
    monkeypatch.setenv("MDLLM_TODAY", "2026-12-27")    # due, and five already wait
    [res] = capture.run_captures(root, [], launcher=_harness(seen=seen))
    assert res["state"].startswith("not run") and seen == []


def test_a_failed_look_says_so_and_is_tried_again(estate, tmp_path):
    root, _ = estate
    _commit(root, "a", "2026-12-01", "one")
    assert _run(root, tmp_path, code=1)[0]["state"] == "failed"
    waiting, _, _ = di.read_results(di.dispatch_dir(root), dt.date(2026, 12, 20))
    assert [r.job for r in waiting] == ["capture"] and waiting[0].status == "failed"
    out = capture.run_captures(root, [], launcher=_harness(), transcripts_base=tmp_path)
    assert out[0]["state"] == "ok"                       # still due, and the notice is withdrawn
    assert di.read_results(di.dispatch_dir(root), dt.date(2026, 12, 20))[0] == []


def test_an_unreadable_file_is_named_and_never_stops_a_session_start(estate):
    root, _ = estate
    d = pr.store_dir(root)
    d.mkdir(parents=True)
    (d / "bad.json").write_text("{", encoding="utf-8")
    assert "could not read `bad.json`" in _start(root)
