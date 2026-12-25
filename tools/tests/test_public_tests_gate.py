"""A repository may say: do not publish a commit the public tests have not passed.

`git.publish_after_green: <workflow file>` in the committed AGENTS.md makes
`mdllm publish` send the commit to `candidate/<sha>` first, and move the
default branch only when that exact commit's run is green. A repository that
does not say it is untouched (tools/tests/test_publish.py covers that path).

Nothing here contacts GitHub. The clone's origin is spelled as a GitHub
address and rewritten by git's own `insteadOf` to a local bare repository;
the one function that would run `gh` is replaced.

Run: python -m pytest tools/tests/test_public_tests_gate.py -q
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from markdownllm import public_tests  # noqa: E402
from markdownllm.publish import publish  # noqa: E402
from markdownllm.sync import autopush_repo  # noqa: E402

pytestmark = pytest.mark.gitfs

ROOT = Path(__file__).resolve().parents[2]
WORKFLOW = "on:\n  push:\n    branches: [trunk, 'candidate/**']\n"
GATED = ("---\ngit:\n  autopush: false\n"
         "  publish_after_green: tests.yml\n---\n\n# Test\n")


def _run(cwd: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True,
                          text=True, encoding="utf-8", check=True).stdout.strip()


def _commit(repo: Path, files: dict[str, str]) -> str:
    for rel, text in files.items():
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        (repo / rel).write_text(text, encoding="utf-8")
        _run(repo, "add", rel)
    _run(repo, "commit", "-q", "-m", "change")
    return _run(repo, "rev-parse", "HEAD")


def _heads(origin: Path) -> dict[str, str]:
    return {line.split()[1].removeprefix("refs/heads/"): line.split()[0]
            for line in _run(origin, "show-ref", "--heads").splitlines()}


@pytest.fixture()
def gated(tmp_path):
    """A bare origin on 'trunk' and a clone whose commit declares the gate."""
    origin, clone = tmp_path / "origin.git", tmp_path / "clone"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "trunk",
                    str(origin)], check=True)
    subprocess.run(["git", "init", "-q", "-b", "trunk", str(clone)], check=True)
    _run(clone, "config", "user.email", "t@t")
    _run(clone, "config", "user.name", "t")
    url = "https://github.com/example/repo.git"
    _run(clone, "remote", "add", "origin", url)
    _run(clone, "config", f"url.{origin.as_posix()}.insteadOf", url)
    _commit(clone, {"AGENTS.md": GATED, ".github/workflows/tests.yml": WORKFLOW,
                    "CHANGELOG.md": "# Changelog\n\n## [1.0.0]\n\n- first\n"})
    _run(clone, "push", "-q", "-u", "origin", "trunk")
    _run(clone, "remote", "set-head", "origin", "trunk")
    return origin, clone


@pytest.fixture()
def github(monkeypatch):
    """What GitHub would say, by commit; a reason string means it cannot be asked."""
    said: dict = {"runs": {}, "asked": []}

    def ask(slug, workflow, sha, token):
        said["asked"].append((slug, workflow, sha))
        if said.get("unavailable"):
            return None, said["unavailable"]
        return said["runs"].get(sha, []), ""

    monkeypatch.setattr(public_tests, "ask_github", ask)
    return said


def _done(sha, conclusion, number=1):
    return {"id": number, "head_sha": sha, "event": "push",
            "status": "completed", "conclusion": conclusion,
            "html_url": f"https://example.test/run/{number}"}


# --------------------------------------------------------------- the two steps

def test_an_untested_commit_goes_to_the_candidate_branch_and_waits(
        gated, github, capsys):
    origin, clone = gated
    before = _heads(origin)["trunk"]
    sha = _commit(clone, {"a.txt": "a"})

    assert publish(clone, authorize_once=True) == public_tests.EXIT_WAITING

    out = capsys.readouterr().out
    assert _heads(origin) == {"trunk": before, f"candidate/{sha}": sha}
    assert "WAITING" in out
    assert "same publish command again" in out   # the way back
    assert github["asked"] == [("example/repo", "tests.yml", sha)]


def test_the_default_branch_moves_when_that_commit_is_green(
        gated, github, capsys):
    origin, clone = gated
    sha = _commit(clone, {"a.txt": "a"})
    publish(clone, authorize_once=True)
    github["runs"][sha] = [_done(sha, "success")]

    assert publish(clone, authorize_once=True) == 0

    assert _heads(origin) == {"trunk": sha}   # and the candidate is tidied away
    assert "verified" in capsys.readouterr().out


@pytest.mark.parametrize("conclusion", ["failure", "cancelled", "timed_out", None])
def test_a_commit_that_did_not_pass_is_refused_and_says_where_to_look(
        gated, github, capsys, conclusion):
    origin, clone = gated
    before = _heads(origin)["trunk"]
    sha = _commit(clone, {"a.txt": "a"})
    github["runs"][sha] = [_done(sha, conclusion)]

    assert publish(clone, authorize_once=True) == 3

    out = capsys.readouterr().out
    assert _heads(origin) == {"trunk": before}
    assert "https://example.test/run/1" in out
    assert "--accept-red" in out


def test_a_run_still_going_waits_even_after_an_earlier_green(
        gated, github, capsys):
    origin, clone = gated
    before = _heads(origin)["trunk"]
    sha = _commit(clone, {"a.txt": "a"})
    going = {**_done(sha, None, 2), "status": "in_progress"}
    github["runs"][sha] = [_done(sha, "success", 1), going]

    assert publish(clone, authorize_once=True) == public_tests.EXIT_WAITING
    assert _heads(origin)["trunk"] == before


def test_green_on_the_parent_does_not_carry_to_the_commit_on_top(
        gated, github):
    origin, clone = gated
    before = _heads(origin)["trunk"]
    parent = _commit(clone, {"a.txt": "a"})
    github["runs"][parent] = [_done(parent, "success")]
    sha = _commit(clone, {"b.txt": "b"})

    assert publish(clone, authorize_once=True) == public_tests.EXIT_WAITING
    assert _heads(origin)["trunk"] == before
    assert f"candidate/{sha}" in _heads(origin)


@pytest.mark.parametrize("wrong", [
    {"head_sha": "0" * 40}, {"event": "pull_request"}])
def test_a_run_of_something_else_is_not_this_commit_passing(
        gated, github, wrong):
    """A pull-request run tests a merge, not the commit it is filed under."""
    origin, clone = gated
    before = _heads(origin)["trunk"]
    sha = _commit(clone, {"a.txt": "a"})
    github["runs"][sha] = [{**_done(sha, "success"), **wrong}]

    assert publish(clone, authorize_once=True) == public_tests.EXIT_WAITING
    assert _heads(origin)["trunk"] == before


def test_a_repaired_candidate_leaves_no_litter_and_a_recut_one_is_named(
        gated, github, capsys):
    origin, clone = gated
    dropped = _commit(clone, {"a.txt": "bad"})
    publish(clone, authorize_once=True)
    _run(clone, "reset", "-q", "--hard", "HEAD~1")
    red = _commit(clone, {"a.txt": "red"})
    publish(clone, authorize_once=True)
    sha = _commit(clone, {"a.txt": "fixed"})
    github["runs"][sha] = [_done(sha, "success")]

    assert publish(clone, authorize_once=True) == 0

    heads = _heads(origin)
    assert f"candidate/{red}" not in heads        # its commit is published
    assert heads[f"candidate/{dropped}"] == dropped   # never deleted unasked
    assert f"candidate/{dropped}" in capsys.readouterr().out


# ------------------------------------------------------------------ authority

def test_a_candidate_needs_the_same_authority_as_publishing(
        gated, github, capsys):
    origin, clone = gated
    before = _heads(origin)
    _commit(clone, {"a.txt": "a"})
    assert publish(clone) == 3
    assert "No remote was contacted" in capsys.readouterr().out
    assert _heads(origin) == before
    assert github["asked"] == []


def test_a_standing_autopush_does_not_walk_round_the_gate(gated):
    origin, clone = gated
    before = _heads(origin)
    _commit(clone, {"AGENTS.md": GATED.replace("autopush: false",
                                               "autopush: true")})
    out = autopush_repo(clone)
    assert out["state"] == "held"
    assert "mdllm publish" in out["detail"]
    assert _heads(origin) == before


# ----------------------------------------------------- refusing with the reason

def test_when_github_cannot_be_asked_nothing_is_sent(gated, github, capsys):
    origin, clone = gated
    before = _heads(origin)
    _commit(clone, {"a.txt": "a"})
    github["unavailable"] = "the GitHub command line (gh) is not installed"
    assert publish(clone, authorize_once=True) == 3
    assert "gh) is not installed" in capsys.readouterr().out
    assert _heads(origin) == before


def test_an_origin_that_is_not_github_is_refused(gated, github, capsys):
    origin, clone = gated
    _commit(clone, {"a.txt": "a"})
    _run(clone, "remote", "set-url", "origin", str(origin))
    before = _heads(origin)
    assert publish(clone, authorize_once=True) == 3
    assert "not a GitHub address" in capsys.readouterr().out
    assert _heads(origin) == before


@pytest.mark.parametrize("files, says", [
    ({"AGENTS.md": GATED.replace("tests.yml", "true")}, "publish_after_green"),
    ({"AGENTS.md": GATED.replace("tests.yml", "../x.yml")}, "publish_after_green"),
    ({"AGENTS.md": GATED.replace("\n---\n\n", "\n  bad: [\n---\n\n")},
     "publish_after_green"),
    ({"AGENTS.md": GATED.replace("tests.yml", "gone.yml")}, "gone.yml"),
    ({".github/workflows/tests.yml": "on: {push: {branches: [trunk]}}\n"},
     "candidate/"),
])
def test_a_declaration_that_cannot_work_refuses_instead_of_waiting_forever(
        gated, github, capsys, files, says):
    origin, clone = gated
    _commit(clone, files)
    before = _heads(origin)
    assert publish(clone, authorize_once=True) == 3
    assert says in capsys.readouterr().out
    assert _heads(origin) == before


def test_the_declaration_is_read_from_the_commit_not_the_open_file(
        gated, github):
    origin, clone = gated
    before = _heads(origin)["trunk"]
    _commit(clone, {"a.txt": "a"})
    (clone / "AGENTS.md").write_text("---\ngit:\n  autopush: true\n---\n",
                                     encoding="utf-8")
    assert publish(clone) == public_tests.EXIT_WAITING
    assert _heads(origin)["trunk"] == before


def test_divergence_is_refused_before_a_candidate_is_sent(
        gated, github, capsys):
    origin, clone = gated
    _commit(clone, {"theirs.txt": "x"})
    _run(clone, "push", "-q", "origin", "trunk")
    _run(clone, "reset", "-q", "--hard", "HEAD~1")
    _commit(clone, {"ours.txt": "y"})
    before = _heads(origin)
    assert publish(clone, authorize_once=True) == 3
    assert "--force" in capsys.readouterr().out
    assert _heads(origin) == before


# ------------------------------------------------- a person accepts a red one

RECORD = "- Published without passing public tests: the outside service is down\n"


def test_accepting_needs_the_record_in_what_is_published(
        gated, github, capsys):
    origin, clone = gated
    before = _heads(origin)
    _commit(clone, {"a.txt": "a"})
    assert publish(clone, authorize_once=True, accept_red=True) == 3
    assert "Published without passing public tests:" in capsys.readouterr().out
    assert _heads(origin) == before


def test_an_accepted_red_release_goes_out_without_asking_github(
        gated, github, capsys):
    origin, clone = gated
    github["unavailable"] = "offline"
    sha = _commit(clone, {"CHANGELOG.md":
                          "# Changelog\n\n## [1.1.0]\n\n" + RECORD})
    assert publish(clone, authorize_once=True, accept_red=True) == 0
    assert _heads(origin) == {"trunk": sha}
    assert "the outside service is down" in capsys.readouterr().out


def test_the_record_alone_does_not_open_the_gate(gated, github):
    origin, clone = gated
    before = _heads(origin)["trunk"]
    _commit(clone, {"CHANGELOG.md": "# Changelog\n\n## [1.1.0]\n\n" + RECORD})
    assert publish(clone, authorize_once=True) == public_tests.EXIT_WAITING
    assert _heads(origin)["trunk"] == before


def test_an_acceptance_is_spent_once(gated, github, capsys):
    origin, clone = gated
    first = _commit(clone, {"CHANGELOG.md":
                            "# Changelog\n\n## [1.1.0]\n\n" + RECORD})
    assert publish(clone, authorize_once=True, accept_red=True) == 0
    _commit(clone, {"a.txt": "a"})
    assert publish(clone, authorize_once=True, accept_red=True) == 3
    assert _heads(origin)["trunk"] == first


def test_the_unfilled_example_line_is_not_a_reason(gated, github):
    origin, clone = gated
    before = _heads(origin)
    _commit(clone, {"CHANGELOG.md": "## [1.1.0]\n\n"
                    "- Published without passing public tests: <why>\n"})
    assert publish(clone, authorize_once=True, accept_red=True) == 3
    assert _heads(origin) == before


# ------------------------------------------------------------- asking GitHub

def _answer(monkeypatch, result):
    seen = {}

    def fake(command, **kwargs):
        seen.update(command=command, env=kwargs.get("env"))
        if isinstance(result, Exception):
            raise result
        return subprocess.CompletedProcess(command, *result)

    monkeypatch.setattr(public_tests.subprocess, "run", fake)
    return seen


def test_the_question_names_the_repository_the_workflow_and_the_commit(
        monkeypatch):
    seen = _answer(monkeypatch, (0, json.dumps({"workflow_runs": [{"id": 7}]}), ""))
    runs, why = public_tests.ask_github("o/r", "t.yml", "abc", "secret")
    assert (runs, why) == ([{"id": 7}], "")
    assert seen["command"][:2] == ["gh", "api"]
    assert "repos/o/r/actions/workflows/t.yml/runs?head_sha=abc" in seen["command"][4]
    assert seen["env"]["GH_TOKEN"] == "secret"
    assert "secret" not in " ".join(seen["command"])


@pytest.mark.parametrize("result, says", [
    (FileNotFoundError("gh"), "not installed"),
    (subprocess.TimeoutExpired("gh", 1), "did not answer"),
    ((1, "", "HTTP 404: Not Found\nmore"), "HTTP 404"),
    ((0, "not json", ""), "could not be read"),
    ((0, "[]", ""), "could not be read"),
])
def test_every_way_of_not_knowing_is_a_reason_never_a_pass(
        monkeypatch, result, says):
    _answer(monkeypatch, result)
    runs, why = public_tests.ask_github("o/r", "t.yml", "abc", None)
    assert runs is None
    assert says in why


@pytest.mark.parametrize("url, slug", [
    ("https://github.com/o/r.git", "o/r"),
    ("https://user@github.com/o/r", "o/r"),
    ("git@github.com:o/r.git", "o/r"),
    ("ssh://git@github.com/o/r.git", "o/r"),
    ("https://notgithub.com/o/r.git", None),
    ("https://example.test/github.com/o/r", None),
    ("C:/somewhere/origin.git", None),
])
def test_the_repository_is_read_from_the_origin_address(url, slug):
    assert public_tests.github_slug(url) == slug


# ------------------------------------------------ this repository's own wiring

def test_this_repository_declares_it_and_its_workflow_answers():
    """Green must mean both systems, on a candidate as on the default branch."""
    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    name = yaml.safe_load(agents.split("---")[1])["git"]["publish_after_green"]
    flow = yaml.safe_load((ROOT / ".github/workflows" / name)
                          .read_text(encoding="utf-8"))
    pushes = flow.get("on", flow.get(True))["push"]["branches"]
    assert {"main", "candidate/**"} <= set(pushes)
    job = flow["jobs"]["validate"]
    systems = [leg["os"] for leg in job["strategy"]["matrix"]["include"]]
    assert any(s.startswith("ubuntu") for s in systems)
    assert any(s.startswith("windows") for s in systems)
    assert "continue-on-error" not in json.dumps(job)


# ------------------------------------------- found by attacking the first cut

def test_a_commit_cannot_lift_the_gate_by_deleting_its_own_declaration(
        gated, github):
    origin, clone = gated
    before = _heads(origin)["trunk"]
    sha = _commit(clone, {"AGENTS.md": "---\ngit:\n  autopush: false\n---\n"})
    github["runs"][sha] = [_done(sha, "failure")]
    assert publish(clone, authorize_once=True) == 3
    assert _heads(origin)["trunk"] == before


def test_the_automatic_push_cannot_lift_it_that_way_either(gated):
    origin, clone = gated
    before = _heads(origin)
    _commit(clone, {"AGENTS.md": "---\ngit:\n  autopush: true\n---\n"})
    out = autopush_repo(clone)
    assert out["state"] == "held"
    assert _heads(origin) == before


def test_the_workflow_that_tests_it_is_the_one_already_published(
        gated, github, capsys):
    origin, clone = gated
    before = _heads(origin)["trunk"]
    sha = _commit(clone, {"AGENTS.md": GATED.replace("tests.yml", "noop.yml"),
                          ".github/workflows/noop.yml": WORKFLOW})
    github["runs"][sha] = [_done(sha, "success")]   # what noop.yml would say
    assert publish(clone, authorize_once=True) == 3
    assert "from tests.yml to noop.yml" in capsys.readouterr().out
    assert _heads(origin)["trunk"] == before


def test_a_deleted_workflow_can_still_go_out_as_an_accepted_red(
        gated, github):
    origin, clone = gated
    _run(clone, "rm", "-q", ".github/workflows/tests.yml")
    sha = _commit(clone, {"CHANGELOG.md": "## [1.1.0]\n\n" + RECORD})
    assert publish(clone, authorize_once=True) == 3
    assert publish(clone, authorize_once=True, accept_red=True) == 0
    assert _heads(origin)["trunk"] == sha


def test_tidying_never_deletes_a_branch_a_person_named(gated, github):
    origin, clone = gated
    old = _heads(origin)["trunk"]
    _run(clone, "push", "-q", "origin", f"{old}:refs/heads/candidate/mine")
    sha = _commit(clone, {"a.txt": "a"})
    github["runs"][sha] = [_done(sha, "success")]
    assert publish(clone, authorize_once=True) == 0
    assert _heads(origin)["candidate/mine"] == old


def test_a_feature_branch_still_pushes_itself_after_each_commit(gated):
    origin, clone = gated
    _commit(clone, {"AGENTS.md": GATED.replace("autopush: false",
                                               "autopush: true")})
    _run(clone, "push", "-q", "origin", "trunk:refs/heads/side")
    _run(clone, "checkout", "-q", "-b", "side", "--track", "origin/side")
    sha = _commit(clone, {"b.txt": "b"})
    assert autopush_repo(clone)["state"] == "published"
    assert _heads(origin)["side"] == sha


def test_the_commits_own_github_is_asked_where_it_is_pushed(
        gated, github):
    origin, clone = gated
    _run(clone, "config", "remote.origin.pushurl",
         "https://github.com/example/public.git")
    _run(clone, "config", "--add", f"url.{origin.as_posix()}.insteadOf",
         "https://github.com/example/public.git")
    _commit(clone, {"a.txt": "a"})
    publish(clone, authorize_once=True)
    assert github["asked"][0][0] == "example/public"


def test_the_question_goes_to_github_com_whatever_gh_is_pointed_at(
        monkeypatch):
    seen = _answer(monkeypatch, (0, json.dumps({"workflow_runs": []}), ""))
    monkeypatch.setenv("GH_HOST", "elsewhere.example")
    public_tests.ask_github("o/r", "t.yml", "abc", None)
    assert seen["command"][2:4] == ["--hostname", "github.com"]


@pytest.mark.parametrize("agents", [
    "---\ngit:\n  autopush: false\n  publish_after_green: false\n---\n",
    "---\ngit:\n  autopush: [true\n---\n\nThis file says publish_after_green.\n",
])
def test_a_repository_that_did_not_ask_publishes_as_before(
        tmp_path, github, agents):
    origin, clone = tmp_path / "o.git", tmp_path / "c"
    subprocess.run(["git", "init", "-q", "--bare", "-b", "trunk",
                    str(origin)], check=True)
    subprocess.run(["git", "init", "-q", "-b", "trunk", str(clone)], check=True)
    _run(clone, "config", "user.email", "t@t")
    _run(clone, "config", "user.name", "t")
    _run(clone, "remote", "add", "origin", str(origin))
    _commit(clone, {"AGENTS.md": agents})
    _run(clone, "push", "-q", "-u", "origin", "trunk")
    _run(clone, "remote", "set-head", "origin", "trunk")
    sha = _commit(clone, {"a.txt": "a"})
    assert publish(clone, authorize_once=True) == 0
    assert _heads(origin)["trunk"] == sha
    assert github["asked"] == []


def test_waiting_names_no_path_to_paste_into_a_shell(gated, github, capsys):
    origin, clone = gated
    _commit(clone, {"a.txt": "a"})
    publish(clone, authorize_once=True)
    assert str(clone) not in capsys.readouterr().out


def test_a_commit_that_rewrites_its_own_workflow_goes_out_only_accepted(
        gated, github, capsys):
    origin, clone = gated
    before = _heads(origin)["trunk"]
    sha = _commit(clone, {".github/workflows/tests.yml":
                          WORKFLOW + "jobs: {t: {runs-on: x, steps: []}}\n"})
    github["runs"][sha] = [_done(sha, "success")]
    assert publish(clone, authorize_once=True) == 3
    assert "changes .github/workflows/tests.yml" in capsys.readouterr().out
    assert _heads(origin)["trunk"] == before
    _commit(clone, {"CHANGELOG.md": "## [1.1.0]\n\n" + RECORD})
    assert publish(clone, authorize_once=True, accept_red=True) == 0
