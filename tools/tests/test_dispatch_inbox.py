"""The one reader of a clone's local dispatch directory (dispatch_inbox.py):
what an unattended run left for the operator reaches the next session start,
stays there until acknowledged, is bounded, and never breaks startup.

Synthetic files in temporary repositories only.

Run: python -m pytest tools/tests/test_dispatch_inbox.py -q
"""

import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import mdllm  # noqa: E402,F401
from markdownllm import dispatch_inbox as di  # noqa: E402
from markdownllm.session import cmd_session_start  # noqa: E402

TODAY = "2026-12-20"
HEAD = "From the last unattended run"


def _repo(tmp_path: Path, monkeypatch) -> Path:
    root = tmp_path / "ws"
    root.mkdir()
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    monkeypatch.setenv("MDLLM_TODAY", TODAY)
    return root


def _start(root: Path, capsys) -> str:
    capsys.readouterr()
    rc = cmd_session_start(argparse.Namespace(path=str(root), contract=False))
    assert rc == 0
    return capsys.readouterr().out


def _now(h=7, m=42):
    return dt.datetime(2026, 12, 20, h, m, tzinfo=dt.timezone.utc)


def _section(out: str) -> list[str]:
    lines = out.splitlines()
    if not any(HEAD in ln for ln in lines):
        return []
    i = next(i for i, ln in enumerate(lines) if HEAD in ln)
    sec = [lines[i]]
    for ln in lines[i + 1:]:
        if not ln.startswith("    "):
            break
        sec.append(ln)
    return sec


def test_nothing_in_the_directory_means_no_section(tmp_path, monkeypatch, capsys):
    root = _repo(tmp_path, monkeypatch)
    assert HEAD not in _start(root, capsys)
    (root / ".git" / "mdllm-dispatch" / "results").mkdir(parents=True)
    assert HEAD not in _start(root, capsys)


def test_a_result_is_shown_and_shown_again_until_acknowledged(tmp_path, monkeypatch, capsys):
    root = _repo(tmp_path, monkeypatch)
    path = di.write_result(root, "retrospective-14d", "partial",
                           ["Drafted the look-back.", "Three items want a ruling."],
                           draft="things/retrospectives/retro-2026-12-20.md",
                           now=_now())
    assert path.name == "retrospective-14d-20261220T074200Z.md"
    for _ in range(2):  # (ii) a second session start lists it again
        sec = "\n".join(_section(_start(root, capsys)))
        assert "result `retrospective-14d` (partial, ran 2026-12-20 07:42 UTC)" in sec
        assert "Drafted the look-back." in sec and "Three items want a ruling." in sec
        assert "things/retrospectives/retro-2026-12-20.md" in sec
        assert "--ack retrospective-14d-20261220T074200Z" in sec

    # (iii) acknowledged: moved to seen/, gone from session start
    rc = di.cmd_dispatch_inbox(argparse.Namespace(
        path=str(root), ack="retrospective-14d-20261220T074200Z"))
    assert rc == 0
    assert (root / ".git" / "mdllm-dispatch" / "results" / "seen" / path.name).is_file()
    assert HEAD not in _start(root, capsys)
    assert di.cmd_dispatch_inbox(argparse.Namespace(path=str(root), ack="no-such-1")) == 1


def test_a_result_older_than_thirty_days_is_not_emitted(tmp_path, monkeypatch, capsys):
    root = _repo(tmp_path, monkeypatch)
    di.write_result(root, "old-job", "ok", ["stale"],
                    now=dt.datetime(2026, 11, 1, tzinfo=dt.timezone.utc))
    assert HEAD not in _start(root, capsys)


def test_the_newest_check_names_its_fired_lines(tmp_path, monkeypatch, capsys):
    root = _repo(tmp_path, monkeypatch)
    d = root / ".git" / "mdllm-dispatch"
    d.mkdir(parents=True)
    old = {"schema": "mdllm-triggers/1", "date": "2026-12-18", "repos": [
        {"name": "other-ws", "path": str(tmp_path / "other-ws"), "fired": ["old-line"]}]}
    (d / "check-old.json").write_text(json.dumps(old), encoding="utf-8")
    os.utime(d / "check-old.json", (time.time() - 86400, time.time() - 86400))
    new = {"schema": "mdllm-triggers/1", "date": TODAY, "fired_total": 3, "repos": [
        {"name": "other-ws", "path": str(tmp_path / "other-ws"),
         "fired": ["register-check: due 2026-12-19 -> review the register"]},
        {"name": "ws", "path": str(root), "fired": ["own-line: shown by Triggers fired"]}]}
    # PowerShell's Set-Content -Encoding utf8 writes a BOM; read it anyway.
    (d / "check-latest.json").write_bytes(b"\xef\xbb\xbf" + json.dumps(new).encode())
    sec = "\n".join(_section(_start(root, capsys)))
    assert f"scheduled check {TODAY}: 1 trigger(s) fired elsewhere" in sec
    assert "`other-ws`: register-check: due 2026-12-19" in sec
    assert "old-line" not in sec and "own-line" not in sec


def test_malformed_check_and_result_each_give_one_plain_line(tmp_path, monkeypatch, capsys):
    root = _repo(tmp_path, monkeypatch)
    d = root / ".git" / "mdllm-dispatch"
    (d / "results").mkdir(parents=True)
    (d / "check-latest.json").write_text("{not json", encoding="utf-8")
    (d / "results" / "broken-20261220T070000Z.md").write_text(
        "---\njob: [unclosed\n---\nbody\n", encoding="utf-8")
    sec = _section(_start(root, capsys))   # exit 0 asserted inside
    bad = [ln for ln in sec if "could not read" in ln]
    assert len(bad) == 2
    assert any("check-latest.json" in ln and "not readable JSON" in ln for ln in bad)
    assert any("broken-20261220T070000Z.md" in ln and "not valid YAML" in ln for ln in bad)
    # a missing `status` is malformed too, and says which field
    (d / "results" / "broken-20261220T070000Z.md").write_text(
        "---\njob: x\nran_at: 2026-12-20T07:00:00Z\n---\n", encoding="utf-8")
    assert any("`status`" in ln for ln in _section(_start(root, capsys)))


def test_forty_results_stay_under_the_cap_and_end_with_a_pointer(tmp_path, monkeypatch, capsys):
    root = _repo(tmp_path, monkeypatch)
    for i in range(40):
        di.write_result(root, f"job-{i:02d}", "ok",
                        [f"line {n} " + "x" * 120 for n in range(5)],
                        draft=f"things/drafts/d-{i}.md",
                        now=_now(h=i // 60, m=i % 60))
    sec = _section(_start(root, capsys))
    assert sum(len(ln) + 1 for ln in sec) <= di.SECTION_CAP_CHARS
    assert sum(1 for ln in sec if "result `job-" in ln) <= di.MAX_RESULTS_SHOWN
    assert "more result(s)" in sec[-1] and "mdllm dispatch-inbox ." in sec[-1]
    assert "result `job-39`" in "\n".join(sec)   # newest first


def test_write_result_round_trips_through_the_reader(tmp_path, monkeypatch):
    root = _repo(tmp_path, monkeypatch)
    path = di.write_result(root, "look-back", "failed", ["could not reach the register"],
                           draft="things\\drafts\\x.md", body="Full notes.\n", now=_now())
    waiting, expired, problems = di.read_results(di.dispatch_dir(root),
                                                 dt.date(2026, 12, 20))
    assert (expired, problems) == (0, [])
    (r,) = waiting
    assert (r.name, r.job, r.status, r.summary, r.draft) == (
        path.name, "look-back", "failed", ["could not reach the register"],
        "things/drafts/x.md")
    assert r.ran_at == _now() and r.body.strip() == "Full notes."
    # a second write in the same second does not overwrite the first
    assert di.write_result(root, "look-back", "ok", [], now=_now()) != path


def test_write_result_refuses_what_the_contract_does_not_carry(tmp_path, monkeypatch):
    import pytest
    root = _repo(tmp_path, monkeypatch)
    with pytest.raises(ValueError):
        di.write_result(root, "Bad Job", "ok", [])
    with pytest.raises(ValueError):
        di.write_result(root, "job", "done", [])
    with pytest.raises(ValueError):
        di.write_result(root, "job", "ok", ["l"] * 6)


def _log(d: Path, name: str, lines: list[str], *, utf16=True, age=7200):
    d.mkdir(parents=True, exist_ok=True)
    text = "\r\n".join(lines) + "\r\n"
    (d / name).write_bytes(b"\xff\xfe" + text.encode("utf-16-le") if utf16
                           else text.encode("utf-8"))
    t = time.time() - age
    os.utime(d / name, (t, t))


def test_launch_outcomes_are_classified(tmp_path, monkeypatch):
    root = _repo(tmp_path, monkeypatch)
    d = root / ".git" / "mdllm-dispatch"
    head = ["tick 2026-12-20T07-30-00  context=x  scope=y", "launch: claude -p"]
    cases = [
        (head + ["Failed to authenticate: OAuth session expired",
                 "tick ended: claude exited 1"], "sign-in"),
        (head + ["report", "tick ended: claude exited 0"], "returned"),
        (head + ["oops", "tick ended: claude exited 2"], "error"),
        (head, "never-closed"),
        (head + ["1. did a thing", "2. did another"], "died"),
    ]
    for i, (lines, state) in enumerate(cases):
        name = f"2026-12-{10 + i:02d}T07-30-00.log"
        _log(d, name, lines, utf16=bool(i % 2))
        assert di.launch_outcome(d, dt.date(2026, 12, 20))["state"] == state, name
    _log(d, "2026-12-19T07-30-00.log", head, age=60)   # newest, still young
    assert di.launch_outcome(d, dt.date(2026, 12, 20))["state"] == "running"


def test_a_failed_launch_is_one_line_in_the_section(tmp_path, monkeypatch, capsys):
    root = _repo(tmp_path, monkeypatch)
    _log(root / ".git" / "mdllm-dispatch", "2026-12-20T07-30-00.log",
         ["tick x", "launch: y", "Failed to authenticate: OAuth session expired",
          "tick ended: claude exited 1"])
    sec = _section(_start(root, capsys))
    assert len(sec) == 2 and "last launch 2026-12-20 07:30: failed sign-in" in sec[1]


def test_the_newest_digest_names_its_seat_items(tmp_path, monkeypatch, capsys):
    root = _repo(tmp_path, monkeypatch)
    dd = root / "things" / "dispatch"
    dd.mkdir(parents=True)
    for created, items in (("2026-12-18", ["old item"]),
                           ("2026-12-19", ["ruling on A", "ruling on B",
                                           "ruling on C", "ruling on D"])):
        body = "\n".join(f"- {it}\n  detail" for it in items)
        (dd / f"dispatch-digest-{created}.md").write_text(
            f"---\nid: dispatch-digest-{created}\ntype: dispatch-digest\n"
            f"status: filed\ncreated: {created}\n---\n# D\n\n## Seat items (operator)\n\n"
            f"{body}\n\n## Reckoning\n\n- not a seat item\n", encoding="utf-8")
    sec = "\n".join(_section(_start(root, capsys)))
    assert "ruling on A" in sec and "ruling on D" not in sec
    assert "digest items not shown: `ws` 1 " in sec
    assert "`ws` (2026-12-19): ruling on A detail" in sec      # a wrapped line belongs to its item
    assert "old item" not in sec and "not a seat item" not in sec


# ------------------------------------ the digests of the repositories a run covered
# On 2026-12-24 the framework root said nothing was waiting while a workspace's
# digest named obligations past their date.

def _estate(tmp_path, monkeypatch, *names: str, day="2026-12-20") -> Path:
    root = _repo(tmp_path, monkeypatch)
    for name in names:
        (root / "domain" / name / ".git").mkdir(parents=True)
    _log(root / ".git" / "mdllm-dispatch", f"{day}T07-30-00.log",
         ["tick x  context=c  scope=" + ",".join(f"domain/{n}" for n in names),
          "launch: y", "report", "tick ended: claude exited 0"])
    return root


def _digest(repo: Path, created: str, body: str, *, status="filed") -> None:
    dd = repo / "things" / "dispatch"
    dd.mkdir(parents=True, exist_ok=True)
    (dd / f"dispatch-digest-{created}.md").write_text(
        f"---\nid: dispatch-digest-{created}\ntype: dispatch-digest\n"
        f"status: {status}\ncreated: {created}\n---\n# D\n\n{body}", encoding="utf-8")


def _inbox(root: Path, capsys) -> str:
    capsys.readouterr()
    assert di.cmd_dispatch_inbox(argparse.Namespace(path=str(root), ack=None)) == 0
    return capsys.readouterr().out


SEATS = """## Seat items (the operator)

- **Options (seat 1):**
  1. Pick a colour for the cover.
  2. The panel review, 12 days past its
     date.
- **Ambiguity (seat 2):** approve the licence by 27/12.
- **Irreversibles (seat 3):** none.
- **Breakage (seat 4):** none in this repo.
"""


def test_the_root_lists_what_each_covered_workspace_needs_overdue_first(
        tmp_path, monkeypatch, capsys):
    root = _estate(tmp_path, monkeypatch, "alpha", "beta")
    _digest(root / "domain" / "alpha", TODAY, SEATS)
    _digest(root / "domain" / "beta", TODAY, """## Overdue, for a director

| Obligation | Due | Days over |
|---|---|---|
| Annual return | 1 Dec 2026 | 19 |

- The deposit is not in the table, due 2 Dec.
- A remark on the table.

## Seat items

- Choose a supplier.
""")
    sec = "\n".join(_section(_start(root, capsys)))
    order = ["`beta`: Annual return; Due 1 Dec 2026",
             "`alpha`: The panel review, 12 days past its date.",
             "`beta`: The deposit is not in the table",
             "`alpha`: Ambiguity: approve the licence by 27/12.",
             "`alpha`: Pick a colour"]
    at = [sec.index(s) for s in order]
    assert at == sorted(at)
    assert "none" not in sec and "Options" not in sec and "not shown: `beta` 1 " in sec
    out = _inbox(root, capsys)
    assert "No result waiting" not in out and "Annual return" in out and "Pick a colour" in out

    # a workspace sees its own digest only
    mine = "\n".join(di.section_lines(root / "domain" / "alpha"))
    assert "Pick a colour" in mine and "Annual return" not in mine


def test_urgent_items_survive_the_cap_and_the_command_lists_the_rest(
        tmp_path, monkeypatch, capsys):
    names = [f"ws-{i}" for i in range(8)]
    root = _estate(tmp_path, monkeypatch, *names)
    for n in names:
        _digest(root / "domain" / n, TODAY, "## Seat items\n\n" + "".join(
            f"- plain {n} {k} {'x' * 120}\n" for k in range(6))
            + (f"- overdue filing {'y' * 120}\n" if n == "ws-7" else ""))
    di.write_result(root, "job", "ok", ["line " + "x" * 150] * 5, now=_now())
    sec = _section(_start(root, capsys))
    assert sum(len(ln) + 1 for ln in sec) <= di.SECTION_CAP_CHARS
    assert "overdue filing" in "\n".join(sec[:4])
    assert sec[-1].endswith("`mdllm dispatch-inbox .`")
    assert all(re.search(rf"`{n}` \d", sec[-1]) for n in names)   # each named, with a count
    assert _inbox(root, capsys).count("- plain ws-") == 48


def test_a_failed_result_is_not_pushed_out_by_items_without_a_date(
        tmp_path, monkeypatch, capsys):
    names = [f"ws-{i}" for i in range(4)]
    root = _estate(tmp_path, monkeypatch, *names)
    plain = "".join(f"- plain {k} {'x' * 120}\n" for k in range(3))
    for n in names:
        _digest(root / "domain" / n, TODAY, "## Seat items\n\n" + plain)
    di.write_result(root, "look-back", "failed", ["it broke " + "x" * 90] * 4, now=_now())
    sec = _section(_start(root, capsys))
    at = [next(i for i, ln in enumerate(sec) if k in ln)
          for k in ("result `look-back` (failed", "it broke", "plain 0")]
    assert at == sorted(at)

    # overdue items may take its room, but never its one line
    late = "".join(f"- overdue filing {k} {'y' * 120}\n" for k in range(3))
    for n in names:
        _digest(root / "domain" / n, TODAY, "## Seat items\n\n" + late)
    sec = _section(_start(root, capsys))
    assert sum(len(ln) + 1 for ln in sec) <= di.SECTION_CAP_CHARS
    (line,) = [ln for ln in sec if "look-back" in ln]
    assert "(failed)" in line and "--ack look-back-20261220T074200Z" in line
    assert "it broke" not in "\n".join(sec) and "overdue filing" in sec[2]


def test_one_place_is_kept_for_the_nearest_date_ahead(tmp_path, monkeypatch, capsys):
    names = ["alpha", "beta", "gamma"]
    root = _estate(tmp_path, monkeypatch, *names)
    late = "".join(f"- Review {k} is {k + 3} days past. {'z' * 90}\n" for k in range(5))
    for n in names:
        _digest(root / "domain" / n, TODAY, "## Seat items\n\n" + late + (
            "- Renew the cover by 30/12.\n- Approve the licence by 21/12.\n"
            if n == "gamma" else ""))
    sec = "\n".join(_section(_start(root, capsys)))
    assert "`gamma`: Approve the licence by 21/12." in sec and "Renew the cover" not in sec

    # what a digest itself calls overdue never gives up its place for that date
    _digest(root / "domain" / "gamma", TODAY, "## Overdue\n\n- Filing one\n- Filing two\n"
            "- Filing three\n\n## Seat items\n\n- Approve the licence by 21/12.\n")
    sec = "\n".join(_section(_start(root, capsys)))
    assert all(f"Filing {n}" in sec for n in ("one", "two", "three", )) and "licence" in sec


def test_text_that_gives_no_item_is_said(tmp_path, monkeypatch, capsys):
    root = _estate(tmp_path, monkeypatch, "alpha", "beta", "gamma")
    _digest(root / "domain" / "alpha", TODAY,
            "## Overdue\n\nThe annual return, due 1 Dec.\n\n"
            "## Seat items\n\n- Choose a supplier.\n\nExposure: no.\n")
    _digest(root / "domain" / "beta", TODAY,
            "## Seat items\n\nSign the lease by Friday.\n")
    _digest(root / "domain" / "gamma", TODAY,
            "## Seat items\n\n- **Options (seat 1):** none.\n\nExposure: no. An\n"
            "internal record.\n")
    for out in ("\n".join(_section(_start(root, capsys))), _inbox(root, capsys)):
        (line,) = [ln for ln in out.splitlines() if "ext but no list in these" in ln]
        assert "`alpha`: `## Overdue`" in line and "`beta`: `## Seat items`" in line
        assert "gamma" not in out and "Choose a supplier." in out


def test_no_item_is_lost_from_a_list_or_a_table():
    def items(*lines):
        return di._entries(list(lines))[1]
    # `none` is dropped only as the whole of an item or of what a seat has
    for kept in ("A retrospective is owed: none since 26/08 (120 days).",
                 "Annual return overdue: nothing filed yet.", "Annual return filed: none",
                 "None of the three drafts is signed."):
        assert items(f"- {kept}") == [kept]
    for gone in ("none", "None.", "nothing", "none in this repo.",
                 "**Breakage (seat 4):** none in this repo.", "**Breakage (seat 4):** none"):
        assert di._entries([f"- {gone}"]) == ([], [], False), gone
    assert items("- Rule on these two conflicts", "  - Conflict A", "    - its detail",
                 "  - Conflict B") == [
        "Rule on these two conflicts: Conflict A; its detail; Conflict B"]
    assert items("- Sign by 25/12:", "  - lease", "  - policy") == [
        "Sign by 25/12: lease; policy"]
    assert items("- Sign the lease", "by Friday.", "", "  It is in the folder.") == [
        "Sign the lease by Friday. It is in the folder."]
    rows, listed, _ = di._entries(["| What | Due |", "|---|---|", "| Lease | 2 Dec |", "",
                                   "- And the policy."])
    assert (rows, listed) == (["Lease; Due 2 Dec"], ["And the policy."])
    got, _ = di._items_of("## Seat items\n\n| What | Due |\n|---|---|\n| Lease | 2 Dec |\n",
                          dt.date(2026, 12, 20), dt.date(2026, 12, 20))
    assert [(i.text, i.rank) for i in got] == [("Lease; Due 2 Dec", di.OVERDUE)]


def test_a_missing_stale_or_malformed_digest_is_one_plain_line(
        tmp_path, monkeypatch, capsys):
    root = _estate(tmp_path, monkeypatch, "bare", "old", "odd", "gone")
    (root / "domain" / "gone" / ".git").rmdir()
    (root / "domain" / "gone").rmdir()
    _digest(root / "domain" / "old", "2026-12-10", "## Seat items\n\n- stale news\n")
    _digest(root / "domain" / "odd", TODAY, "no sections here\n")
    sec = _section(_start(root, capsys))
    (line,) = [ln for ln in sec if "no current digest from" in ln]
    assert "`bare`: no digest" in line and "`gone`: not found" in line
    assert "`old`: newest digest is from 2026-12-10" in line
    assert "`odd`: `dispatch-digest-2026-12-20` has no" in line
    assert "stale news" not in "\n".join(sec)
    # the run working now has opened its digest: the last closed one still speaks
    _digest(root / "domain" / "bare", "2026-12-19", "## Seat items\n\n- still owed\n")
    _digest(root / "domain" / "bare", TODAY, "", status="in-flight")
    assert "still owed" in "\n".join(_section(_start(root, capsys)))


def test_urgency_is_read_from_the_items_own_words():
    created, today = dt.date(2026, 12, 20), dt.date(2026, 12, 20)
    for text, rank in (
            ("The return was due 7 Nov 2026.", di.OVERDUE),
            ("Its look-again date, 2026-11-15, has passed.", di.OVERDUE),
            ("Send it before 02/01.", di.DATED),            # next year's
            ("Sign it by the end of 12/12.", di.OVERDUE),
            ("File it before Monday, 14/12.", di.OVERDUE),
            ("Return it by noon on 18/12.", di.OVERDUE),
            ("File by Friday 18 December 2026.", di.OVERDUE),
            ("Approved by the board on 12/12, now needs filing.", di.UNDATED),
            ("The draft sent by Ann on 03/12 wants your comments.", di.UNDATED),
            ("Nothing is overdue here.", di.UNDATED),
            ("No review since 17/09. Held to 2027-01-15.", di.UNDATED),
            ("Rule on `deadline-2026-11-09`.", di.UNDATED)):   # an id is a name
        assert di._urgency(text, created, today)[0] == rank, text


def test_a_worktree_reads_the_clones_common_dispatch_directory(tmp_path, monkeypatch):
    root = _repo(tmp_path, monkeypatch)
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "commit",
                    "-q", "--allow-empty", "-m", "init"], cwd=root, check=True)
    wt = tmp_path / "wt"
    subprocess.run(["git", "worktree", "add", "-q", str(wt)], cwd=root, check=True)
    assert di.dispatch_dir(wt) == (root / ".git" / "mdllm-dispatch").resolve()


def test_the_silence_line_carries_the_last_launch(tmp_path):
    from markdownllm.sync import dispatch_silence_line
    info = {"silent": True, "age": 9, "repo": "ws", "last": "2026-12-11", "cadence": 1}
    plain = dispatch_silence_line(info)
    joined = dispatch_silence_line(info, {"stamp": "2026-12-20 07:30",
                                          "text": "failed sign-in (exit 1)"})
    assert joined.startswith(plain)
    assert "Last launch in this clone 2026-12-20 07:30: failed sign-in" in joined
    assert dispatch_silence_line({**info, "silent": False}, {"stamp": "x", "text": "y"}) is None


# ------------------------------------------- MDLLM_TODAY outside a test run
# Session start's sections catch broadly so startup never fails. The clock's
# refusal of a pin set outside a test run then read as "could not read the
# dispatch directory (ValueError)", and the let-go and archived sections
# vanished without a word. Each now names the cause.

def _outside_a_test_run(monkeypatch) -> None:
    monkeypatch.setenv("MDLLM_TODAY", "2020-01-01")
    monkeypatch.delenv("PYTEST_CURRENT_TEST", raising=False)


def test_a_refused_pin_is_named_not_reported_as_a_dispatch_read_failure(
        tmp_path, monkeypatch, capsys):
    root = _repo(tmp_path, monkeypatch)
    _outside_a_test_run(monkeypatch)
    sec = "\n".join(_section(_start(root, capsys)))
    assert "MDLLM_TODAY='2020-01-01' is set, but this is not a test run" in sec
    assert "could not read the dispatch directory" not in sec
    assert len(sec.splitlines()) == 1


def test_the_archived_section_names_a_refused_pin(monkeypatch):
    from types import SimpleNamespace
    from markdownllm.session import _archive_lines
    _outside_a_test_run(monkeypatch)
    lines = _archive_lines(SimpleNamespace(archived=[object()], things=[]))
    assert len(lines) == 1 and lines[0].startswith("- **Archived:** not computed")
    assert "MDLLM_TODAY" in lines[0]


def test_the_let_go_section_names_a_refused_pin(tmp_path, monkeypatch, capsys):
    root = _repo(tmp_path, monkeypatch)
    (root / "things").mkdir()
    (root / "things" / "a.md").write_text(
        "---\nid: a\ntype: insight\nstatus: active\ncreated: 2026-08-01\n---\n"
        "# A\n", encoding="utf-8")
    _outside_a_test_run(monkeypatch)
    out = _start(root, capsys)
    assert "- **Let go?:** not computed — MDLLM_TODAY='2020-01-01'" in out
