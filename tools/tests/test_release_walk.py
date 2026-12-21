"""The release walk is a gate: a release commit records its walked set.

Pinned here: a candidate CHANGELOG that cuts a version HEAD lacks must carry
`### Walked set` naming every perimeter file with a verdict; the perimeter is
derived from the tree (front-door files that are not things, top-level
docs/*.md, AGENTS.md and the manifesto), and a commit that cuts no version is
never asked. Pure functions — no git, no network — until the last section,
which asks a real repository what HEAD holds: nothing before this commit is
an empty previous CHANGELOG, and a git that cannot answer is an Error, never
a pass. The candidate side is closed too: a CHANGELOG in the tree that could
not be read, and a commit deleting the one HEAD has, are Errors.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from markdownllm.release_walk import (  # noqa: E402
    release_walk_findings, walk_perimeter, walked_set)

ROOT = Path("/scratch")
HEAD = "# Changelog\n\n## [Unreleased]\n\n## [1.0.0] - 2026-12-01\n\nOld.\n"
FILES = {
    "README.md": "# Readme\n",
    "CONTRIBUTING.md": "# Contributing\n",
    "AGENTS.md": "# Agent\n",
    "llm-driven-systems.manifesto.md": "---\nid: m\ntype: manifesto\n---\n",
    "thing.md": "---\nid: thing\ntype: specification\n---\n",
    "CHANGELOG.md": HEAD,
    "kernel.md": "---\nid: kernel\n---\n",
    "docs/guide.md": "---\nid: g\ntype: guide\n---\n",
    "docs/plans/old.md": "# a plan\n",
    "tools/x.py": "",
}
PERIMETER = ["AGENTS.md", "CONTRIBUTING.md", "README.md", "docs/guide.md",
             "llm-driven-systems.manifesto.md"]


def _findings(candidate: str):
    return release_walk_findings(ROOT, candidate, list(FILES),
                                 FILES.get, head_changelog=HEAD)


def _release(walked: str | None) -> str:
    body = "\n## [1.1.0] - 2026-12-19\n\nNew things.\n"
    if walked is not None:
        body += "\n### Walked set\n\n" + walked + "\n"
    return HEAD.replace("\n## [1.0.0]", body + "\n## [1.0.0]")


def test_the_perimeter_is_derived_from_the_tree():
    assert walk_perimeter(ROOT, list(FILES), FILES.get) == PERIMETER


def test_a_commit_that_cuts_no_version_is_never_asked():
    assert _findings(HEAD + "\nAn unreleased note.\n") == []


def test_a_release_with_no_walked_set_is_refused():
    out = _findings(_release(None))
    assert len(out) == 1 and "no `### Walked set`" in out[0].message
    assert "fails to mention" in out[0].message


def test_a_release_omitting_a_perimeter_file_is_refused():
    walked = "\n".join(f"- `{p}` — consistent" for p in PERIMETER[:-1])
    out = _findings(_release(walked))
    assert len(out) == 1 and "omits 1" in out[0].message
    assert "llm-driven-systems.manifesto.md" in out[0].message


def test_a_file_named_without_a_verdict_is_refused():
    walked = "\n".join(f"- `{p}` — consistent" for p in PERIMETER[1:])
    walked += f"\n- `{PERIMETER[0]}` — looked at it"
    out = _findings(_release(walked))
    assert len(out) == 1 and "no verdict" in out[0].message


def test_a_complete_walked_set_passes():
    walked = "\n".join(
        f"- `{p}` — {v}" for p, v in zip(
            PERIMETER, ["revised: the routing row", "consistent",
                        "consistent", "contradiction: raised a conflict",
                        "consistent"]))
    assert _findings(_release(walked)) == []


def test_the_first_verdict_on_a_line_is_taken():
    got = walked_set("### Walked set\n- `a.md` — revised, now consistent\n")
    assert got == {"a.md": "revised"}


# ------------------------------------------------- what HEAD holds, asked of git
# Until 2026-12-20 the gate passed whenever it could not read the previous
# CHANGELOG: no HEAD, no CHANGELOG at HEAD and a failed git all read as
# "nothing to compare". The first two are an empty previous CHANGELOG, so the
# candidate's version headings are cuts; the third is "could not look".

def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", *args],
                   cwd=root, check=True, capture_output=True)


def _asked_of_git(root: Path, candidate: str):
    """The gate as coherence calls it: no `head_changelog` handed in."""
    return release_walk_findings(root, candidate, list(FILES), FILES.get)


def _repo(tmp_path: Path) -> Path:
    root = tmp_path / "fw"
    root.mkdir()
    _git(root, "init", "-q")
    return root


def _complete(walked_for: str) -> str:
    """A CHANGELOG whose newest release, `walked_for`, records a complete
    walked set and whose older release records none — as every historical
    entry in the real CHANGELOG does."""
    walked = "\n".join(f"- `{p}` — consistent" for p in PERIMETER)
    assert walked_for == "1.1.0"
    return _release(walked)


def test_a_first_commit_counts_only_the_newest_version_as_cut(tmp_path):
    """With no previous CHANGELOG only the newest heading is a cut: it still
    must be walked, but the history the commit carries is not asked for
    walked sets it never had (86 of them, on the real tree)."""
    root = _repo(tmp_path)                       # no HEAD yet
    out = _asked_of_git(root, HEAD)
    assert len(out) == 1 and out[0].severity == "Error"
    assert "release 1.0.0 is being cut" in out[0].message
    out = _asked_of_git(root, _release(None))
    assert len(out) == 1 and "release 1.1.0 is being cut" in out[0].message
    assert _asked_of_git(root, _complete("1.1.0")) == []


def test_a_head_without_a_changelog_counts_only_the_newest_as_cut(tmp_path):
    root = _repo(tmp_path)
    (root / "README.md").write_text("# Readme\n", encoding="utf-8")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "seed")
    out = _asked_of_git(root, HEAD)
    assert len(out) == 1 and "release 1.0.0 is being cut" in out[0].message
    assert _asked_of_git(root, _complete("1.1.0")) == []


def test_an_orphan_branch_can_pass_the_gate(tmp_path):
    """A rewritten or squashed history starts on an orphan branch: no HEAD
    commit, the whole CHANGELOG at once. The newest release's walked set is
    all it is asked for."""
    root = _repo(tmp_path)
    (root / "CHANGELOG.md").write_text(HEAD, encoding="utf-8", newline="\n")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "seed")
    _git(root, "checkout", "-q", "--orphan", "rewritten")
    assert _asked_of_git(root, _complete("1.1.0")) == []
    assert len(_asked_of_git(root, _release(None))) == 1


def test_a_head_with_the_changelog_is_compared_as_before(tmp_path):
    root = _repo(tmp_path)
    (root / "CHANGELOG.md").write_text(HEAD, encoding="utf-8", newline="\n")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "seed")
    assert _asked_of_git(root, HEAD + "\nAn unreleased note.\n") == []
    out = _asked_of_git(root, _release(None))
    assert len(out) == 1 and "release 1.1.0 is being cut" in out[0].message


def _could_not_look(out) -> bool:
    return (len(out) == 1 and out[0].severity == "Error"
            and "previous CHANGELOG could not be read" in out[0].message
            and "cannot tell whether a release is being cut" in out[0].message)


def test_outside_a_repository_the_gate_says_it_could_not_look(tmp_path,
                                                              monkeypatch):
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    plain = tmp_path / "plain"
    plain.mkdir()
    assert _could_not_look(_asked_of_git(plain, _release(None)))
    # ... and a candidate that cuts nothing is refused too: it cannot tell.
    assert _could_not_look(_asked_of_git(plain, HEAD))


def test_a_git_that_cannot_run_or_times_out_is_an_error_not_a_pass(
        tmp_path, monkeypatch):
    from markdownllm import release_walk

    def no_git(*a, **kw):
        raise FileNotFoundError("git")

    def slow_git(*a, **kw):
        raise subprocess.TimeoutExpired(cmd="git", timeout=20)

    for broken in (no_git, slow_git):
        monkeypatch.setattr(release_walk.subprocess, "run", broken)
        assert _could_not_look(_asked_of_git(tmp_path, _release(None)))


def test_a_git_that_fails_any_other_way_is_an_error_not_a_pass(
        tmp_path, monkeypatch):
    """HEAD resolves and holds a CHANGELOG, yet `git show` fails: the gate
    must not read that as "no CHANGELOG at HEAD"."""
    from markdownllm import release_walk
    root = _repo(tmp_path)
    (root / "CHANGELOG.md").write_text(HEAD, encoding="utf-8", newline="\n")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "seed")
    real_run = subprocess.run

    def show_fails(argv, *a, **kw):
        if argv[:2] == ["git", "show"]:
            return subprocess.CompletedProcess(argv, 128, "", "fatal: broken")
        return real_run(argv, *a, **kw)

    monkeypatch.setattr(release_walk.subprocess, "run", show_fails)
    assert _could_not_look(_asked_of_git(root, _release(None)))

    def rev_parse_fails(argv, *a, **kw):
        if argv[:2] in (["git", "show"], ["git", "rev-parse"]):
            return subprocess.CompletedProcess(argv, 128, "", "fatal: broken")
        return real_run(argv, *a, **kw)

    monkeypatch.setattr(release_walk.subprocess, "run", rev_parse_fails)
    assert _could_not_look(_asked_of_git(root, _release(None)))


NO_CHANGELOG = [p for p in FILES if p != "CHANGELOG.md"]


def test_a_tree_that_never_had_a_changelog_is_never_asked(tmp_path):
    """Neither the candidate nor HEAD holds one: nothing to cut or delete."""
    root = _repo(tmp_path)
    (root / "README.md").write_text("# Readme\n", encoding="utf-8")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "seed")
    assert release_walk_findings(root, None, NO_CHANGELOG, FILES.get) == []
    (tmp_path / "unborn").mkdir()
    assert release_walk_findings(_repo(tmp_path / "unborn"), None,
                                 NO_CHANGELOG, FILES.get) == []
    # an empty CHANGELOG has no version heading, so it cuts nothing
    assert release_walk_findings(tmp_path, "", list(FILES), FILES.get) == []


# ------------------------------------------------- the candidate side, closed
# Until 2026-12-21 a candidate CHANGELOG that could not be read, or that the
# commit deleted, reached the gate as None, and None passed.

def test_a_candidate_changelog_that_cannot_be_read_is_refused():
    """The candidate's paths hold CHANGELOG.md, yet no text came back."""
    out = release_walk_findings(ROOT, None, list(FILES), FILES.get,
                                head_changelog=HEAD)
    assert len(out) == 1 and out[0].severity == "Error"
    assert "is in the tree but could not be read" in out[0].message


def test_a_commit_that_deletes_the_changelog_is_refused(tmp_path):
    root = _repo(tmp_path)
    (root / "CHANGELOG.md").write_text(HEAD, encoding="utf-8", newline="\n")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "seed")
    out = release_walk_findings(root, None, NO_CHANGELOG, FILES.get)
    assert len(out) == 1 and out[0].severity == "Error"
    assert "this commit deletes CHANGELOG.md, which HEAD has" in out[0].message
    # the pure form: HEAD's text handed in
    out = release_walk_findings(ROOT, None, NO_CHANGELOG, FILES.get,
                                head_changelog=HEAD)
    assert len(out) == 1 and "deletes CHANGELOG.md" in out[0].message


def test_a_missing_candidate_where_git_cannot_answer_is_refused(tmp_path,
                                                                monkeypatch):
    """No candidate CHANGELOG and no answer from git: it cannot tell
    "never had one" from "deleted it", so it does not pass."""
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path))
    out = release_walk_findings(tmp_path, None, NO_CHANGELOG, FILES.get)
    assert len(out) == 1 and "previous CHANGELOG could not be read" in (
        out[0].message)
    assert "whether this commit deletes it" in out[0].message


def _framework(tmp_path: Path) -> Path:
    """The smallest framework root coherence runs its framework checks on,
    with a CHANGELOG committed at HEAD."""
    root = _repo(tmp_path)
    (root / ".markdownllm").write_text(
        "framework: MarkdownLLM\nversion: 1.0.0\nfoundational_specs: []\n",
        encoding="utf-8")
    (root / "CHANGELOG.md").write_text(HEAD, encoding="utf-8", newline="\n")
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "-m", "seed")
    return root


def _changelog_errors(root: Path) -> list[str]:
    from markdownllm.coherence import coherence_findings
    from markdownllm.repository_view import RepositoryView
    return [f.message for f in coherence_findings(
                root, 15, RepositoryView.index(root))
            if f.thing == "CHANGELOG.md" and f.severity == "Error"]


def test_coherence_refuses_a_commit_that_deletes_the_changelog(tmp_path):
    root = _framework(tmp_path)
    assert _changelog_errors(root) == []
    _git(root, "rm", "-q", "--cached", "CHANGELOG.md")
    errors = _changelog_errors(root)
    assert len(errors) == 1 and "deletes CHANGELOG.md" in errors[0]
