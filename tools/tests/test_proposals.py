"""Capture without session end, and the question at session start
(capture.py, proposals.py; the-learning-loop step 4): the scheduled run files
proposals whose figures come from dated evidence, an attended session start
carries one question until it is ruled, each ruling has its effect and is
scored by model, and an unattended session is asked nothing. A lesson goes as
high as it can and the words it replaces are deleted: a proposal says why it
is not higher, its quotes are checked against the committed file, and it is
made only when a commit names it and those words are gone.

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
from markdownllm import capture, dispatch_inbox as di, lookback, proposals as pr  # noqa: E402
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


def _say(root, tmp_path, said, name="abcdef0123"):
    """One session file holding [(date, message)], the operator's words."""
    folder = tmp_path / "projects" / claude_project_dir_name(root)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{name}.jsonl").write_text("".join(json.dumps(
        {"type": "user", "timestamp": f"{day}T09:00:{i:02d}Z", "message": {"content": text}}) + "\n"
        for i, (day, text) in enumerate(said)), encoding="utf-8")


def _check_file(root, pid):
    path = root / "checks" / pid / "check.py"
    path.parent.mkdir(parents=True)
    path.write_text('"""The rule."""\n', encoding="utf-8")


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
            "why_not_higher": "Nothing written down to compare against", "replaces": [],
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
    # the look-back's launch: these tools are all the session has, and no settings widen it
    assert cmd[cmd.index("--tools") + 1] == "Read,Glob,Grep" and "--restricted" in cmd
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
    [_, row, landed, gone] = pr.tally_lines(pr.load(di.dispatch_dir(root))[0])
    assert row == f"- {MODEL}: 3 ruled — agreed 1, changed 1, dropped 1; put off 1 time(s)"
    assert landed == ("Where the agreed ones landed: design 0, check 0, words 1, fix 0, watch 0; "
                      "1 not made yet.") and gone == "Words deleted: 0."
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


RULE = "Always look at the page on a phone before saying it is finished."


def _rule_file(root, text=RULE):
    """The rule as committed, wrapped over two lines, among other words."""
    (root / "AGENTS.md").write_text(
        "---\nid: a\ntype: agent\n---\n\n# A\n\nBe brief. Be brief.\n"
        + text.replace("before ", "before\n  ") + "\nThe end.\n", encoding="utf-8")
    return _commit(root, "rule.txt", "2026-12-01", "agents: the phone rule")


def test_a_proposal_below_design_says_why_it_is_not_higher(estate, tmp_path):
    root, _ = estate
    a = _commit(root, "a", "2026-12-01", "one")
    for low in ("check", "skill", "agents", "spec"):
        res = _run(root, tmp_path, _item(f"low-{low}", [a], destination=low, why_not_higher=" "))[0]
        assert res["filed"] == [] and "cannot go higher" in res["refused"][0], low
    for free in ("design", "fix", "watch"):
        res = _run(root, tmp_path, _item(f"free-{free}", [a], destination=free,
                                         why_not_higher=None))[0]
        assert res["filed"] == [f"free-{free}"], free
    assert list(pr.DESTINATIONS)[:5] == ["design", "check", "skill", "agents", "spec"]


def test_the_words_that_go_are_checked_and_counted_for_the_operator(estate, tmp_path):
    root, _ = estate
    a, b = _rule_file(root), _commit(root, "b", "2026-12-05", "two")
    (root / "loose.md").write_text("not committed anywhere\n", encoding="utf-8")
    words = [{"path": "AGENTS.md", "quote": RULE},                      # wrapped in the file
             {"path": "AGENTS.md", "quote": "Never said here."},
             {"path": "AGENTS.md", "quote": "Be brief."},                # there twice
             {"path": "loose.md", "quote": "not committed anywhere"},
             {"path": "../outside.md", "quote": "x"}, {"path": "AGENTS.md"}, "nonsense"]
    res = _run(root, tmp_path, _item("phone-check", [a, b], destination="check", replaces=words,
                                     place="checks/phone-check"))[0]
    assert res["filed"] == ["phone-check"] and len(res["refused"]) == 6
    assert "loose.md" in " ".join(res["refused"])
    p = _stored(root)["phone-check"]
    assert p.replaces == [{"path": "AGENTS.md", "quote": RULE}]
    asked = "\n".join(pr.session_lines(root))
    assert "a check that refuses it" in asked and "13 words go from `AGENTS.md`" in asked
    for field in ("why_not_higher", "replaces", "destination"):
        assert field not in asked
    (root / "loose.md").unlink()
    _run(root, tmp_path, _item("phone-form", [a, b], destination="design", replaces=words[1:2]))
    assert "no words to delete" in pr.question(_stored(root)["phone-form"])


def test_made_means_a_commit_names_it_and_the_words_are_gone(estate, tmp_path):
    root, _ = estate
    a, b = _rule_file(root), _commit(root, "b", "2026-12-05", "two")
    _run(root, tmp_path, _item("phone-check", [a, b], destination="check",
                               replaces=[{"path": "AGENTS.md", "quote": RULE}]))
    assert pr.rule(root, "phone-check", "do-it", "yes")[0]
    _commit(root, "other", None, "check: phone-check-two, another lesson")
    assert "not made yet" in "\n".join(pr.session_lines(root))     # a longer name is not this one
    _commit(root, "listed", None, "session-end: agreed phone-check, still to build")
    assert "no commit names it yet" in "\n".join(pr.session_lines(root))
    _commit(root, "check", None, "check: phone-check")             # named, and no check
    assert "`checks/phone-check/check.py` is not there" in "\n".join(pr.session_lines(root))
    assert "check 0" in pr.tally_lines(pr.load(di.dispatch_dir(root))[0])[-2]
    _check_file(root, "phone-check")
    _commit(root, "check2", None, "check: the file it needs")
    said = "agreed and made, but the words it replaces are still in `AGENTS.md`"
    text = "\n".join(pr.session_lines(root))
    assert said in text and "`phone-check`" in text and "not made yet" not in text
    report = "\n".join(pr.report_lines(root))
    assert said in report and RULE in report
    assert "check 0, words 0, fix 0, watch 0; 1 not made yet." in report
    assert "Words deleted: 0." in report

    (root / "AGENTS.md").write_text("---\nid: a\ntype: agent\n---\n\n# A\n", encoding="utf-8")
    assert said in "\n".join(pr.session_lines(root))               # deleted, not committed
    _commit(root, "gone", None, "agents: the rule is held now")
    assert pr.session_lines(root) == []
    tally = pr.tally_lines(pr.load(di.dispatch_dir(root))[0])
    assert tally[-2:] == ["Where the agreed ones landed: design 0, check 1, words 0, fix 0, "
                          "watch 0.", "Words deleted: 13."]


def test_a_change_the_operator_altered_is_not_held_open_by_words_they_kept(estate, tmp_path):
    root, _ = estate
    a, b = _rule_file(root), _commit(root, "b", "2026-12-05", "two")
    _run(root, tmp_path, _item("phone-check", [a, b], destination="check",
                               replaces=[{"path": "AGENTS.md", "quote": RULE}]))
    ok, said = pr.rule(root, "phone-check", "change-it", "yes, but keep the sentence")
    assert ok and "except any the operator kept" in said
    _commit(root, "check", None, "skill: phone-check, as words after all")   # no check, by choice
    assert pr.session_lines(root) == []
    assert "the words first named still stand in `AGENTS.md`" in "\n".join(pr.report_lines(root))


def test_the_next_step_is_printed_by_where_it_lands(estate, tmp_path):
    root, _ = estate
    a, b = _rule_file(root), _commit(root, "b", "2026-12-05", "two")
    words = [{"path": "AGENTS.md", "quote": RULE}]
    _run(root, tmp_path, _item("as-design", [a, b], destination="design", replaces=words),
         _item("as-check", [a, b], destination="check", replaces=words),
         _item("as-fix", [a, b], destination="fix"))
    said = {n: pr.rule(root, n, "do-it", "yes")[1] for n in ("as-design", "as-check", "as-fix")}
    for part in ("checks/as-check/", "check.py", "first line of its docstring being the rule",
                 "bad/<case>/", "good/<case>/", "hard_hooks",
                 "`{hook: pre-commit, run: checks/as-check}`", "mdllm checks . --prove"):
        assert part in said["as-check"] and part not in said["as-design"], part
    assert "leave a test" in said["as-design"]
    for n in ("as-design", "as-check"):
        assert f"`AGENTS.md`: \"{RULE}\"" in said[n] and "`promoted_to`" in said[n]
        assert "what should change" in said[n]
    assert "promoted" not in said["as-fix"]
    assert all(f"Name `{n}` in the commit" in t for n, t in said.items())


def test_the_launch_starts_from_corrections_and_names_what_it_left_out(estate, tmp_path,
                                                                     monkeypatch):
    root, _ = estate
    _rule_file(root)
    skill = root / "skills" / "board" / "SKILL.md"
    skill.parent.mkdir(parents=True)
    skill.write_text("---\nname: board\ndescription: Use when the board is stale.\n---\n\n# B\n",
                     encoding="utf-8")
    _commit(root, "s", "2026-12-02", "skill: board")
    seen = []
    res = _run(root, tmp_path, seen=seen)[0]
    text = seen[0][1]
    assert res["dropped"] == [] and "Left out below" not in text
    assert "The end." in text and "`skills/board/SKILL.md`: Use when the board is stale." in text
    order = ["had to say on more than one day", "already written that they had to say again",
             "what an agent concluded", "- `design`:", "- `check`:", "- Then words:",
             "list of exceptions"]
    at = [text.index(part) for part in order]
    assert at == sorted(at)
    monkeypatch.setattr(capture, "MAX_ENTRY_CHARS", 60)
    res = _run(root, tmp_path, seen=seen)[0]
    assert "The end." not in seen[1][1] and "Left out below" in seen[1][1]
    assert "characters of `AGENTS.md`" in res["dropped"][0]
    assert "characters of `AGENTS.md`" in Path(res["log"]).read_text(encoding="utf-8")


def test_older_messages_are_shown_again_and_cause_no_launch(estate, tmp_path, monkeypatch):
    root, _ = estate
    _commit(root, "first", "2026-12-01", "one")
    folder = tmp_path / "projects" / claude_project_dir_name(root)
    folder.mkdir(parents=True)
    (folder / "s.jsonl").write_text(json.dumps(
        {"type": "user", "timestamp": "2026-12-01T09:00:00Z",
         "message": {"content": SPOKEN}}) + "\n", encoding="utf-8")
    seen = []
    go = dict(launcher=_harness(seen=seen), transcripts_base=tmp_path / "projects")
    assert capture.run_captures(root, [], **go)[0]["state"] == "ok"
    monkeypatch.setenv("MDLLM_TODAY", "2026-12-27")
    assert capture.run_captures(root, [], **go)[0]["state"] == "nothing happened"
    monkeypatch.setenv("MDLLM_TODAY", "2026-12-29")
    _commit(root, "a", "2026-12-28", "one")
    assert capture.run_captures(root, [], force=["."], **go)[0]["state"] == "ok"
    assert len(seen) == 2 and SPOKEN in seen[1][1] and "before the last look" in seen[1][1]


def test_a_waiting_proposal_takes_evidence_alone(estate, tmp_path):
    root, _ = estate
    a, b = _commit(root, "a", "2026-12-01", "one"), _commit(root, "b", "2026-12-05", "two")
    _run(root, tmp_path, _item("again", [a]))
    res = _run(root, tmp_path, {"id": "again", "evidence": [{"ref": b, "what": "once more"}]})[0]
    assert res["filed"] == ["again"] and _stored(root)["again"].occasions == 2


def test_a_waiting_proposal_climbs_and_what_does_not_is_named(estate, tmp_path):
    root, _ = estate
    a, b = _rule_file(root), _commit(root, "b", "2026-12-05", "two")
    c = _commit(root, "c", "2026-12-06", "three")
    words = [{"path": "AGENTS.md", "quote": RULE}]
    res = _run(root, tmp_path, _item("phone", [a], destination="watch", replaces=words))[0]
    assert "`watch` changes nothing" in res["refused"][0]       # and nothing is owed for it
    assert _stored(root)["phone"].replaces == []
    up = dict(destination="check", place="checks/phone", replaces=words)
    res = _run(root, tmp_path, _item("phone", [b], why_not_higher="", **up))[0]
    assert "cannot go higher" in res["refused"][0]              # the same checks as a new one
    p = _stored(root)["phone"]
    assert p.data["destination"] == "watch" and p.occasions == 2
    res = _run(root, tmp_path, _item("phone", [b], pain="Climbed", **up))[0]
    p = _stored(root)["phone"]
    assert res["refused"] == [] and p.occasions == 2 and p.replaces == words
    assert (p.data["pain"], p.data["destination"]) == ("Climbed", "check")
    # down the ladder, only the evidence is taken, and the rest is named
    res = _run(root, tmp_path, _item("phone", [c], pain="Lower"))[0]
    p = _stored(root)["phone"]
    assert p.occasions == 3 and p.data["pain"] == "Climbed"
    assert "ignored pain, destination, place" in res["refused"][0]
    seen = []
    _run(root, tmp_path, seen=seen)
    assert "- `phone` (check, waiting): Climbed" in seen[0][1]


def test_what_was_agreed_may_come_up_again_and_what_was_dropped_may_not(estate, tmp_path,
                                                                        monkeypatch):
    root, _ = estate
    a, b = _commit(root, "a", "2026-12-01", "one"), _commit(root, "b", "2026-12-05", "two")
    c, d = _commit(root, "c", "2026-12-02", "three"), _commit(root, "d", "2026-12-06", "four")
    _run(root, tmp_path, _item("words", [a, b]), _item("dropped", [c, d]))
    assert pr.rule(root, "words", "do-it", "yes")[0]
    assert pr.rule(root, "dropped", "drop-it", "no")[0]
    monkeypatch.setenv("MDLLM_TODAY", "2026-12-28")
    x, y, z = (_commit(root, n, day, n) for n, day in (("x", "2026-12-22"), ("y", "2026-12-24"),
                                                       ("z", "2026-12-26")))
    up = dict(destination="check", place="checks/words-held")
    res = _run(root, tmp_path, _item("words", [a, b], **up),
               _item("dropped", [x, y], **up),
               _item("dropped-too", [x, y], again_after="dropped", **up),
               _item("words-held", [a, x], again_after="words", **up))[0]
    assert res["filed"] == ["words-held"] and len(res["refused"]) == 3
    p = _stored(root)["words-held"]
    assert p.data["again_after"] == "words" and p.dates == ["2026-12-22"]   # none from before
    # under the old id it strengthens the one that waits, and files no second
    assert _run(root, tmp_path, _item("words", [y], **up))[0]["filed"] == ["words-held"]
    asked = "\n".join(pr.session_lines(root))
    assert "You agreed to a change for this before (`words`), and it has come up again" in asked
    assert pr.rule(root, "words-held", "do-it", "yes")[0]
    monkeypatch.setenv("MDLLM_TODAY", "2026-12-31")
    e = _commit(root, "e", "2026-12-30", "again")
    assert _run(root, tmp_path, _item("words", [z, e]))[0]["filed"] == ["words-held-again"]
    assert _stored(root)["words-held-again"].dates == ["2026-12-30"]


def test_a_long_session_shows_its_newest_messages_and_counts_each_day(estate, tmp_path,
                                                                     monkeypatch):
    root, _ = estate
    _commit(root, "first", "2026-12-01", "one")
    monkeypatch.setattr(capture, "MESSAGES_BUDGET_CHARS", 1_400)
    go = dict(transcripts_base=tmp_path / "projects")
    old = [(f"2026-12-{1 + i // 9:02d}", f"older message number {i}") for i in range(45)]
    _say(root, tmp_path, old)
    assert capture.run_captures(root, [], launcher=_harness(), **go)[0]["state"] == "ok"
    monkeypatch.setenv("MDLLM_TODAY", "2026-12-29")
    _say(root, tmp_path, old + [("2026-12-28", SPOKEN)])
    _say(root, tmp_path, old, name="fedcba9876")              # a copy of it is not said again
    seen = []
    [res] = capture.run_captures(root, [], launcher=_harness(
        _item("long", ["s1", "s2"]), seen=seen), **go)
    assert res["state"] == "ok" and SPOKEN in seen[0][1]        # the session began before the look
    assert "6 of 46 of the operator's messages, the oldest" in res["dropped"]
    assert "older message number 44" in seen[0][1] and "number 5\n" not in seen[0][1]
    assert "### s1, 2026-12-28\n" in seen[0][1]
    p = _stored(root)["long"]
    assert p.dates == ["2026-12-05", "2026-12-28"] and p.occasions == 2   # one session, two days
    # the look-back still gets a session's first ten, under its first day
    next((tmp_path / "projects").glob("*/fedcba9876.jsonl")).unlink()
    [s], n = lookback.read_transcripts(root, dt.date(2026, 11, 29), go["transcripts_base"])
    assert n == 1 and s["date"] == "2026-12-01"
    assert s["messages"] == [text for _, text in old[:10]]


def test_only_what_a_person_wrote_counts_as_the_operators(tmp_path):
    def entry(text, **marks):
        return {"type": "user", "message": {"content": text}, **marks}
    human = {"origin": {"kind": "human"}, "promptSource": "sdk"}
    for kept in (entry("from before the marks"), entry("typed", **human)):
        assert lookback._user_texts(kept)
    for left in (entry("This session is being continued", isCompactSummary=True),
                 entry("a brief from the session that started this one", promptSource="sdk"),
                 entry("from another session", origin={"kind": "peer"}, promptSource="sdk"),
                 entry("a job ended", origin={"kind": "task-notification"}),
                 entry("<scheduled-task name=\"x\">", **human)):
        assert lookback._user_texts(left) == [], left


def test_a_committed_rule_the_operator_repeated_is_not_a_copy(estate, tmp_path):
    root, _ = estate
    a, b = _rule_file(root), _commit(root, "b", "2026-12-05", "two")
    (root / "guide.md").write_text(SPOKEN + "\n", encoding="utf-8")
    _commit(root, "g", "2026-12-06", "guide")
    _say(root, tmp_path, [("2026-12-19", RULE), ("2026-12-20", SPOKEN)])
    res = _run(root, tmp_path, _item("in-entry", [a, b], pain=RULE),
               _item("in-named", [a, b], pain=SPOKEN, replaces=[{"path": "guide.md",
                                                                 "quote": SPOKEN}]),
               _item("theirs", [a, b], pain=SPOKEN))[0]
    assert res["filed"] == ["in-entry", "in-named"]
    assert res["refused"] == ["`theirs`: copies the operator's messages"]


def test_a_check_retired_later_was_still_made(estate, tmp_path):
    root, _ = estate
    a, b = _commit(root, "a", "2026-12-01", "one"), _commit(root, "b", "2026-12-05", "two")
    _run(root, tmp_path, _item("old-check", [a, b], destination="check"))
    assert pr.rule(root, "old-check", "do-it", "yes")[0]
    _check_file(root, "old-check")
    _commit(root, "made", None, "check: old-check")
    _git(root, "rm", "-rq", "checks")
    _commit(root, "gone", None, "retire a check")
    assert pr.session_lines(root) == []


def test_a_quote_is_counted_the_way_it_will_be_looked_for(estate, tmp_path):
    root, _ = estate
    (root / "AGENTS.md").write_text("# A\n\nNever push to main.\n\nThe job must never push to "
                                    "main; it only commits.\n", encoding="utf-8")
    a, b = _commit(root, "a", "2026-12-01", "one"), _commit(root, "b", "2026-12-05", "two")
    res = _run(root, tmp_path, _item("no-push", [a, b], destination="check", replaces=[
        {"path": "AGENTS.md", "quote": "Never push to main."}]))[0]
    assert "the words are in it 2 times" in res["refused"][0]
    assert _stored(root)["no-push"].replaces == []


def test_coming_up_again_rests_on_what_happened_since(estate, tmp_path, monkeypatch):
    root, _ = estate
    a, b = _commit(root, "a", "2026-12-01", "one"), _commit(root, "b", "2026-12-05", "two")
    _run(root, tmp_path, _item("words", [a, b]))
    monkeypatch.setenv("MDLLM_TODAY", "2026-12-28")
    x, y = _commit(root, "x", "2026-12-22", "three"), _commit(root, "y", "2026-12-24", "four")
    _run(root, tmp_path, _item("dropped", [x, y]))
    assert pr.rule(root, "dropped", "drop-it", "no")[0]
    monkeypatch.setenv("MDLLM_TODAY", "2026-12-20")
    assert pr.rule(root, "words", "do-it", "yes")[0]
    monkeypatch.setenv("MDLLM_TODAY", "2026-12-28")
    # the dropped evidence, padded with days from before the ruling
    old = [_commit(root, f"o{n}", f"2026-12-0{n}", f"old {n}") for n in range(2, 7)]
    res = _run(root, tmp_path, _item("words-two", [x, y, *old], again_after="words"))[0]
    assert res["filed"] == [] and "`dropped`, already ruled" in res["refused"][0]
    # and the commits that carried the ruling out
    made = [_commit(root, f"m{n}", f"2026-12-2{n}", f"skill: words, part {n}") for n in (5, 6)]
    res = _run(root, tmp_path, _item("words", made))[0]
    assert res["filed"] == [] and "nothing cited shows it came up after that" in res["refused"][0]


def test_made_is_read_from_the_branch_checked_out_now(estate, tmp_path):
    root, _ = estate
    a, b = _rule_file(root), _commit(root, "b", "2026-12-05", "two")
    main = _git(root, "rev-parse", "--abbrev-ref", "HEAD")
    words = [{"path": "AGENTS.md", "quote": RULE}]
    _run(root, tmp_path, _item("made-aside", [a, b], destination="design", replaces=words),
         _item("ruled-aside", [a, b], destination="design", replaces=words))
    assert pr.rule(root, "made-aside", "do-it", "yes")[0]
    _git(root, "checkout", "-q", "-b", "side")
    (root / "AGENTS.md").write_text("---\nid: a\ntype: agent\n---\n\n# A\n", encoding="utf-8")
    _commit(root, "made", None, "design: made-aside")
    assert "made-aside" not in "\n".join(pr.session_lines(root))
    assert pr.rule(root, "ruled-aside", "do-it", "yes")[0]
    _git(root, "checkout", "-q", main)
    assert "`made-aside`" in "\n".join(pr.session_lines(root))
    _commit(root, "named", None, "design: ruled-aside")
    assert "still in `AGENTS.md`" in "\n".join(pr.session_lines(root))
    # the same rule with other punctuation is the same rule
    (root / "AGENTS.md").write_text("# A\n\n" + RULE.replace("phone ", "phone, ").upper(),
                                    encoding="utf-8")
    _commit(root, "comma", None, "agents: a comma")
    assert "still in `AGENTS.md`" in "\n".join(pr.session_lines(root))


def test_a_file_from_before_the_ladder_still_works(estate):
    root, _ = estate
    d = pr.store_dir(root)
    d.mkdir(parents=True)
    (d / "root--old.json").write_text(json.dumps({
        "id": "old", "repo": ".", "pain": "P", "suggestion": "S", "destination": "skill",
        "place": "skills/board", "model": MODEL, "evidence": [
            {"date": "2026-12-01", "ref": "a", "what": "x"},
            {"date": "2026-12-02", "ref": "b", "what": "y"}]}), encoding="utf-8")
    asked = "\n".join(pr.session_lines(root))
    assert "I suggest: S (words in a skill, `skills/board`)." in asked
    assert pr.rule(root, "old", "do-it", "yes")[0]
    _commit(root, "made", None, "skill: board (old)")
    assert pr.session_lines(root) == []


def test_the_longest_question_stays_within_its_cap(estate, tmp_path):
    root, _ = estate
    a, b = _commit(root, "a", "2026-12-01", "one"), _commit(root, "b", "2026-12-05", "two")
    long = "word " * 200
    pid = "a" + "-long" * 17
    _run(root, tmp_path, _item(pid, [a, b], pain=long, suggestion=long, place=long,
                               destination="check"))
    out = pr.session_lines(root)
    assert sum(len(x) + 1 for x in out) <= pr.QUESTION_CAP_CHARS + 1   # the blank line after
    assert "Do it, change it, not now, or drop it?" in "\n".join(out)
    p = _stored(root)[pid]
    p.data["again_after"] = pid          # and with the sentence that says it came up again
    p.save()
    assert sum(len(x) + 1 for x in pr.session_lines(root)) <= pr.QUESTION_CAP_CHARS + 1
