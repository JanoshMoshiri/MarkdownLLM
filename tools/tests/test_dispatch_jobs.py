"""The scheduled run's jobs beside its dispatch launch (dispatch_jobs.py,
lookback.py): a repository the run skips is named through the return path,
and the fortnightly look-back drafts a retrospective with a proposed verdict
on every open insight and past promotion — and never completes itself.

Temporary repositories and a stand-in harness only; nothing is launched.

Run: python -m pytest tools/tests/test_dispatch_jobs.py tools/tests/test_architecture_fitness.py -q
"""

import datetime as dt
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import mdllm  # noqa: E402,F401
from markdownllm import dispatch_inbox as di  # noqa: E402
from markdownllm import dispatch_jobs as dj  # noqa: E402
from markdownllm import lookback  # noqa: E402
from markdownllm.done import claude_project_dir_name  # noqa: E402

TODAY = "2026-12-21"
DAY = dt.date(2026, 12, 21)
SPOKEN = ("please keep the verdicts plain enough that I can rule on them "
          "from my phone while walking to the station each morning")


def _git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True,
                          text=True).stdout


def _insight(repo, tid, status, extra="", body=""):
    p = repo / "things" / "insights" / f"{tid}.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(f"---\nid: {tid}\ntype: insight\nstatus: {status}\nversion: 1.0\n"
                 f"created: 2026-11-01\n{extra}---\n\n# {tid.replace('-', ' ')}\n\n{body}\n",
                 encoding="utf-8")


def _estate(tmp_path, monkeypatch):
    monkeypatch.setenv("MDLLM_TODAY", TODAY)
    root = tmp_path / "estate"
    root.mkdir()
    _git(root, "init", "-q")
    _git(root, "config", "user.email", "t@example.invalid")
    _git(root, "config", "user.name", "t")
    (root / ".gitignore").write_text("domain/\n", encoding="utf-8")
    (root / ".markdownllm").write_text("framework_version: test\n", encoding="utf-8")
    _insight(root, "checks-should-be-cheap", "active")
    _insight(root, "a-uniform-answer-is-dead", "active",
             body="Prediction: once the answer varies, holds should drop.")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "insight: two hypotheses")
    _insight(root, "a-uniform-answer-is-dead", "promoted",
             extra="promoted_to: session-memory-specification\n",
             body="Prediction: once the answer varies, holds should drop.")
    _git(root, "commit", "-q", "-am", "promote: a-uniform-answer-is-dead into the spec")
    (root / "notes.md").write_text("x\n", encoding="utf-8")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "fix: cheaper check, see checks-should-be-cheap")
    ws = root / "domain" / "ws"
    ws.mkdir(parents=True)
    _git(ws, "init", "-q")
    _git(ws, "config", "user.email", "t@example.invalid")
    _git(ws, "config", "user.name", "t")
    _insight(ws, "workspace-lesson", "active")
    (ws / "AGENTS.md").write_text("framework_root: ../..\n", encoding="utf-8")
    _git(ws, "add", "-A")
    _git(ws, "commit", "-q", "-m", "insight: workspace lesson")
    return root, ws


def _transcripts(tmp_path, repo, sessions):
    base = tmp_path / "projects"
    folder = base / claude_project_dir_name(repo)
    folder.mkdir(parents=True, exist_ok=True)
    for name, texts in sessions.items():
        lines = [json.dumps({"type": "user", "timestamp": "2026-12-15T09:00:00Z",
                             "message": {"role": "user", "content": t}}) for t in texts]
        (folder / f"{name}.jsonl").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return base


def _good_draft(text_for):
    """A stand-in harness: writes the draft the payload names, a verdict per item."""
    def launcher(cmd, payload, repo, timeout_s, harness):
        rel = payload.split("Write exactly one file: `", 1)[1].split("`", 1)[0]
        skel = payload.split("```markdown\n", 1)[1].split("```", 1)[0]
        ids = [ln.split("`")[1] for ln in payload.splitlines()
               if ln.startswith("- `") and " — " in ln]
        rows = "\n".join(f"| `{i}` | {text_for(i)} | commit abc1234 on 2026-12-15 |" for i in ids)
        draft = skel.replace("| `<id>` | <right / a little off / wrong / untested> | <commit shas, "
                             "dates, a paraphrase of what happened> |", rows)
        (Path(repo) / rel).parent.mkdir(parents=True, exist_ok=True)
        (Path(repo) / rel).write_text(draft, encoding="utf-8")
        return 0, json.dumps({"result": "done", "usage": {"input_tokens": 10,
                              "cache_read_input_tokens": 1000, "output_tokens": 50},
                              "total_cost_usd": 0.12}), ""
    return launcher


# --- due, marker, evidence ---------------------------------------------------------

def test_due_every_fourteen_days(tmp_path, monkeypatch):
    root, _ = _estate(tmp_path, monkeypatch)
    assert dj.is_due(None, DAY)
    dj.write_marker(root, ".", {"last_run": "2026-12-08"})
    assert not dj.is_due(dj.read_marker(root, "."), DAY)
    dj.write_marker(root, ".", {"last_run": "2026-12-07"})
    assert dj.is_due(dj.read_marker(root, "."), DAY)
    # the marker lives with the run's local state, never in a tree
    assert (root / ".git" / "mdllm-dispatch" / "lookback" / "root.json").is_file()
    assert _git(root, "status", "--porcelain") == ""


def test_gather_reads_insights_promotions_and_the_operators_words(tmp_path, monkeypatch):
    root, ws = _estate(tmp_path, monkeypatch)
    base = _transcripts(tmp_path, root, {
        "s1": [SPOKEN, "<system-reminder>noise</system-reminder>"],
        "own": ["# Dispatch launch (composed by `mdllm dispatch-payload`)", "x"]})
    _transcripts(tmp_path, ws, {"ws1": ["words said in the workspace"]})
    ev = lookback.gather(root, dt.date(2026, 11, 1), DAY, base)
    kinds = {i.id: i for i in ev.items}
    assert set(kinds) == {"checks-should-be-cheap", "a-uniform-answer-is-dead"}
    promo = kinds["a-uniform-answer-is-dead"]
    assert promo.kind == "promotion" and promo.promoted_to == "session-memory-specification"
    assert promo.promoted_on.startswith(DAY.isoformat()[:4])
    assert "holds should drop" in promo.expects
    assert kinds["checks-should-be-cheap"].cited_in   # named in a commit message
    texts = ev.transcript_text()
    assert SPOKEN in texts and "noise" not in texts
    assert "Dispatch launch" not in texts               # the run's own sessions are not evidence
    assert "workspace" not in texts                     # a nested repository's folder is not the root's
    payload = lookback.compose_payload(ev, lookback.draft_path(root, DAY), "mdllm", True)
    assert "never quote" in payload and "repository is public" in payload


# --- the check of the draft -----------------------------------------------------------

def _items():
    return [lookback.Item(id="a", kind="open insight", title="a", created="", rel=""),
            lookback.Item(id="b", kind="promotion", title="b", created="", rel="")]


def test_verify_refuses_missing_bad_complete_and_copied():
    good = ("---\nid: x\ntype: retrospective\nstatus: draft\n---\n\n"
            "| `a` | right | 1234567 |\n| `b` | a little off | 89abcde |\n")
    assert lookback.verify_draft(good, _items(), SPOKEN).ok
    missing = good.replace("| `b` | a little off | 89abcde |\n", "")
    assert "no proposed verdict" in lookback.verify_draft(missing, _items(), "").problems[0]
    bad = good.replace("a little off", "promote it")
    assert any("outside" in p for p in lookback.verify_draft(bad, _items(), "").problems)
    done = good.replace("status: draft", "status: complete")
    assert any("not `draft`" in p for p in lookback.verify_draft(done, _items(), "").problems)
    copied = good + "\nThe operator said: " + SPOKEN + "\n"
    assert any("copied" in p for p in lookback.verify_draft(copied, _items(), SPOKEN).problems)


# --- end to end with a stand-in harness ---------------------------------------------------

def test_lookback_drafts_commits_and_reports_and_applies_nothing(tmp_path, monkeypatch):
    root, ws = _estate(tmp_path, monkeypatch)
    before = {p.name: p.read_text(encoding="utf-8")
              for p in (root / "things" / "insights").glob("*.md")}
    out = dj.run_lookbacks(root, ["domain/ws"], launcher=_good_draft(lambda i: "untested"),
                           transcripts_base=tmp_path / "none")
    states = {r["repo"]: r["state"] for r in out}
    assert states == {".": "ok", "domain/ws": "ok"}
    # the draft is committed, at draft status, and nothing else moved
    rel = "things/retrospectives/look-back-2026-12-21.md"
    assert _git(root, "log", "-1", "--name-only", "--format=").split() == [rel]
    assert "status: draft" in (root / rel).read_text(encoding="utf-8")
    assert _git(root, "status", "--porcelain") == ""
    after = {p.name: p.read_text(encoding="utf-8")
             for p in (root / "things" / "insights").glob("*.md")}
    assert before == after
    # no attribution trailer of any kind on the run's commit
    assert not re.search(r"(?im)^[a-z-]+-by:", _git(root, "log", "-1", "--format=%B"))
    # the result reaches session start through the return path, per repository
    waiting, _, problems = di.read_results(di.dispatch_dir(root), DAY)
    assert not problems
    byrepo = {r.repo: r for r in waiting if r.job == "look-back"}
    assert byrepo["."].status == "ok" and byrepo["."].draft == rel
    assert byrepo["domain/ws"].draft == f"domain/ws/{rel}"
    assert any("proposed verdict" in s for s in byrepo["."].summary)
    assert any("$0.12 — 50 output, 10 new input, 1,000 cached" in s for s in byrepo["."].summary)
    root_lines = "\n".join(di.section_lines(root, DAY))
    ws_lines = "\n".join(di.section_lines(ws, DAY))
    assert "for `.`" in root_lines and "for `domain/ws`" in root_lines
    assert "for `domain/ws`" in ws_lines and "for `.`" not in ws_lines
    # and the marker moved, so tomorrow nothing is due
    assert dj.run_lookbacks(root, ["domain/ws"], launcher=_good_draft(lambda i: "right"),
                            transcripts_base=tmp_path / "none") == []


def test_a_session_that_changes_more_than_its_draft_is_not_committed(tmp_path, monkeypatch):
    root, _ = _estate(tmp_path, monkeypatch)
    good = _good_draft(lambda i: "right")

    def overreach(cmd, payload, repo, timeout_s, harness):
        r = good(cmd, payload, repo, timeout_s, harness)
        p = Path(repo) / "things" / "insights" / "checks-should-be-cheap.md"
        p.write_text(p.read_text(encoding="utf-8").replace("status: active", "status: dismissed"),
                     encoding="utf-8")
        return r

    head = _git(root, "rev-parse", "HEAD")
    [res] = dj.run_lookbacks(root, [], launcher=overreach, transcripts_base=tmp_path / "none")
    assert res["state"] == "failed"
    assert _git(root, "rev-parse", "HEAD") == head            # nothing committed
    waiting, _, _ = di.read_results(di.dispatch_dir(root), DAY)
    [r] = [w for w in waiting if w.job == "look-back"]
    assert r.status == "failed" and "more than its one file" in r.summary[0]


def test_a_draft_that_copies_the_transcripts_is_kept_out_of_the_tree(tmp_path, monkeypatch):
    root, _ = _estate(tmp_path, monkeypatch)
    base = _transcripts(tmp_path, root, {"s1": [SPOKEN]})
    good = _good_draft(lambda i: "right")

    def copies(cmd, payload, repo, timeout_s, harness):
        r = good(cmd, payload, repo, timeout_s, harness)
        p = next((Path(repo) / "things" / "retrospectives").glob("*.md"))
        p.write_text(p.read_text(encoding="utf-8") + "\n" + SPOKEN + "\n", encoding="utf-8")
        return r

    [res] = dj.run_lookbacks(root, [], launcher=copies, transcripts_base=base)
    assert res["state"] == "partial" and res["kept"]
    assert Path(res["kept"]).is_file()
    assert _git(root, "status", "--porcelain") == ""           # tree left clean


def test_a_sign_in_failure_is_reported_and_retried(tmp_path, monkeypatch):
    root, _ = _estate(tmp_path, monkeypatch)

    def no_auth(cmd, payload, repo, timeout_s, harness):
        return 1, "Failed to authenticate: OAuth session expired and could not be refreshed", ""

    [res] = dj.run_lookbacks(root, [], launcher=no_auth, transcripts_base=tmp_path / "none")
    assert res["state"] == "sign-in"
    assert dj.read_marker(root, ".") is None                   # due again tomorrow
    waiting, _, _ = di.read_results(di.dispatch_dir(root), DAY)
    assert any(w.job == "look-back" and w.status == "failed" for w in waiting)
    # the next run lands it, and the failed result gives way to the one that did
    [res] = dj.run_lookbacks(root, [], launcher=_good_draft(lambda i: "right"),
                             transcripts_base=tmp_path / "none")
    waiting, _, _ = di.read_results(di.dispatch_dir(root), DAY)
    assert [w.status for w in waiting if w.job == "look-back"] == ["ok"]


def test_dry_run_launches_nothing_and_writes_no_result(tmp_path, monkeypatch):
    root, _ = _estate(tmp_path, monkeypatch)

    def boom(*a):
        raise AssertionError("launched")

    [res] = dj.run_lookbacks(root, [], dry_run=True, launcher=boom,
                             transcripts_base=tmp_path / "none")
    assert res["state"] == "dry-run" and Path(res["payload"]).is_file()
    assert di.read_results(di.dispatch_dir(root), DAY)[0] == []
    assert dj.read_marker(root, ".") is None


def test_at_most_n_launches_per_run(tmp_path, monkeypatch):
    root, _ = _estate(tmp_path, monkeypatch)
    out = dj.run_lookbacks(root, ["domain/ws"], max_runs=1,
                           launcher=_good_draft(lambda i: "right"),
                           transcripts_base=tmp_path / "none")
    assert [r["state"] for r in out] == ["ok", "deferred"]


# --- the skipped repository is named, not skipped silently -----------------------------

def test_preflight_names_a_dirty_workspace_and_withdraws_when_clean(tmp_path, monkeypatch):
    root, ws = _estate(tmp_path, monkeypatch)
    (ws / "things" / "insights" / "workspace-lesson.md").write_text("changed\n", encoding="utf-8")
    _git(ws, "add", "-A")                                      # staged and left, as on 18 Dec
    assert dj.preflight(root, ["domain/ws"])[0][0] == "domain/ws"
    # the same day, the look-back is due there too: one result says both
    dj.run_lookbacks(root, ["domain/ws"], launcher=_good_draft(lambda i: "right"),
                     transcripts_base=tmp_path / "none")
    waiting, _, _ = di.read_results(di.dispatch_dir(root), DAY)
    [same_day] = [w for w in waiting if w.job == "skipped-repo"]
    assert "dispatch work did not run; and its look-back is due" in same_day.summary[0]
    assert not any("every run since" in s for s in same_day.summary)
    tomorrow = dt.datetime(2026, 12, 22, 7, 30, tzinfo=dt.timezone.utc)
    dj.preflight(root, ["domain/ws"], now=tomorrow)            # the next day: replaced, not piled
    waiting, _, _ = di.read_results(di.dispatch_dir(root), DAY)
    skips = [w for w in waiting if w.job == "skipped-repo"]
    assert len(skips) == 1 and skips[0].repo == "domain/ws"
    assert "1 staged" in " ".join(skips[0].summary)
    assert any("Skipped on every run since" in s for s in skips[0].summary)
    assert "skipped-repo" in "\n".join(di.section_lines(ws, DAY))
    _git(ws, "commit", "-q", "-m", "session-end: the commit that was waiting")
    dj.preflight(root, ["domain/ws"])
    waiting, _, _ = di.read_results(di.dispatch_dir(root), DAY)
    assert not [w for w in waiting if w.job == "skipped-repo"]


def test_a_dirty_repository_due_a_look_back_is_named(tmp_path, monkeypatch):
    root, _ = _estate(tmp_path, monkeypatch)
    (root / "error.log").write_text("x\n", encoding="utf-8")
    [res] = dj.run_lookbacks(root, [], launcher=_good_draft(lambda i: "right"),
                             transcripts_base=tmp_path / "none")
    assert res["state"] == "skipped"
    waiting, _, _ = di.read_results(di.dispatch_dir(root), DAY)
    [s] = [w for w in waiting if w.job == "skipped-repo"]
    assert "look-back is due" in s.summary[0] and "`error.log`" in " ".join(s.summary)


def test_a_draft_retrospective_does_not_quiet_the_cadence_net(tmp_path):
    from markdownllm.model import scan
    from markdownllm.validation import retrospective_findings
    repo = tmp_path / "r"
    (repo / "things" / "retrospectives").mkdir(parents=True)
    today = dt.date.today()
    (repo / "things" / "retrospectives" / "look-back.md").write_text(
        f"---\nid: look-back\ntype: retrospective\nstatus: draft\nversion: 0.1\n"
        f"created: {today.isoformat()}\n---\n\n# Look-back\n", encoding="utf-8")
    corpus, _ = scan(repo)
    dates = [today, today - dt.timedelta(days=200)]
    assert [f.thing for f in retrospective_findings(repo, corpus, dates)] == ["retrospective-cadence"]
    p = repo / "things" / "retrospectives" / "look-back.md"
    p.write_text(p.read_text(encoding="utf-8").replace("status: draft", "status: complete"),
                 encoding="utf-8")
    corpus, _ = scan(repo)
    assert retrospective_findings(repo, corpus, dates) == []


def test_a_scheduled_run_that_stopped_launching_is_named(tmp_path, monkeypatch):
    root, _ = _estate(tmp_path, monkeypatch)
    d = root / ".git" / "mdllm-dispatch"
    d.mkdir(parents=True)
    for day in ("2026-12-15", "2026-12-16", "2026-12-17"):
        (d / f"{day}T07-30-04.log").write_text(
            f"tick {day}\nlaunch: x\nout\ntick ended: claude exited 0\n", encoding="utf-8")
    assert "no launch since 2026-12-17" in "\n".join(di.section_lines(root, DAY))
    (d / "2026-12-20T07-30-04.log").write_text(
        "tick\nlaunch: x\nout\ntick ended: claude exited 0\n", encoding="utf-8")
    assert "no launch since" not in "\n".join(di.section_lines(root, DAY))


def test_a_sign_in_about_to_expire_is_said_ahead_of_time():
    soon = {"credential_expires_at": "2026-12-24T20:01:25.223Z"}
    later = {"credential_expires_at": "2027-01-30T20:01:25.223Z"}
    assert "expires 2026-12-24 (3 day(s))" in dj.credential_warning(soon, DAY)
    assert dj.credential_warning(later, DAY) is None
    assert dj.credential_warning({}, DAY) is None
