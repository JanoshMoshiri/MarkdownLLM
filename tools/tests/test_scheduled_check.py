"""The vendor-neutral scheduled check (the-scheduled-run-is-vendor-neutral-2026-12-07).

The mechanical half of the between-sessions run needs no model: it is
`mdllm triggers` on an OS or CI schedule. Two things make that usable by any
scheduler and readable by any harness, and these tests pin both:

- `--json` — the same evaluation as the human report, as one JSON object on
  stdout (a scheduler redirects it into a local file; nothing is written by
  the tool, and nothing reaches any remote).
- `--fired-exit` — exit 5 when anything fired, the same "ring" code
  `estate-sync --silence-exit` returns, so a scheduler can notify on it.
  Without the flag the exit stays 0: existing callers are unchanged.
"""

import json
import subprocess as sp
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import mdllm  # noqa: E402
from corpus_harness import _ns, thing_text, write  # noqa: E402


def _fired_domain(root: Path) -> None:
    write(root, "things/a.md", thing_text(
        "id: a\ntype: task\nstatus: in-progress\ncreated: 2026-06-01\n"
        "due_date: 2026-06-10\n"
        "triggers:\n"
        "  - type: time\n    condition: due_date_passed\n    action: escalate\n"))


def _quiet_domain(root: Path) -> None:
    write(root, "things/q.md", thing_text(
        "id: q\ntype: task\nstatus: in-progress\ncreated: 2026-06-01"))


def test_json_single_repo_names_the_fired_trigger(tmp_path, capsys):
    _fired_domain(tmp_path)
    rc = mdllm.cmd_triggers(_ns(path=str(tmp_path), json=True))
    out = capsys.readouterr().out
    data = json.loads(out)                     # the whole stdout is one object
    assert rc == 0                              # no --fired-exit: unchanged
    assert data["schema"] == "mdllm-triggers/1"
    assert data["estate"] is False
    (repo,) = data["repos"]
    # The fired list is exactly the human report's hits — the trigger and
    # the overdue deadline beside it — and the total counts them.
    assert any("escalate" in line for line in repo["fired"])
    assert data["fired_total"] == len(repo["fired"]) >= 1
    assert set(repo) >= {"name", "path", "fired", "upcoming", "horizon",
                         "not_evaluable", "self_answering"}


def test_fired_exit_rings_5_only_when_something_fired(tmp_path, capsys):
    fired, quiet = tmp_path / "fired", tmp_path / "quiet"
    _fired_domain(fired)
    _quiet_domain(quiet)
    assert mdllm.cmd_triggers(_ns(path=str(fired), fired_exit=True)) == 5
    assert mdllm.cmd_triggers(_ns(path=str(quiet), fired_exit=True)) == 0
    # The human report is unchanged by the flag.
    assert "escalate" in capsys.readouterr().out


def test_json_estate_rolls_up_every_clone(tmp_path, capsys, monkeypatch):
    monkeypatch.chdir(tmp_path)
    sp.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    for name, seed in (("alpha", _fired_domain), ("beta", _quiet_domain)):
        dom = tmp_path / "domain" / name
        seed(dom)
        sp.run(["git", "init", "-q"], cwd=dom, check=True)
    rc = mdllm.cmd_triggers(_ns(path=".", estate=True, json=True,
                                fired_exit=True))
    data = json.loads(capsys.readouterr().out)
    assert rc == 5
    assert data["estate"] is True
    by_name = {r["name"]: r for r in data["repos"]}
    assert {"alpha", "beta"} <= set(by_name)
    assert by_name["alpha"]["fired"]
    assert by_name["beta"]["fired"] == []
    assert data["fired_total"] == sum(len(r["fired"]) for r in data["repos"])
    # Retrospective state is carried, never silently dropped: "" = computed
    # and quiet, a string = debt, null = could not compute.
    assert "retrospective" in by_name["beta"]


def test_json_estate_with_no_clones_is_still_json(tmp_path, capsys):
    rc = mdllm.cmd_triggers(_ns(path=str(tmp_path), estate=True, json=True))
    data = json.loads(capsys.readouterr().out)
    assert rc == 0 and data["repos"] == [] and data["fired_total"] == 0


def test_cli_parser_accepts_the_flags():
    from markdownllm.cli import build_cli
    args = build_cli().parse_args(["triggers", ".", "--estate", "--json",
                                   "--fired-exit"])
    assert args.json and args.fired_exit and args.estate
