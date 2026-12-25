"""Hold a publication until the public tests have passed that exact commit.

A commit that passes on the machine that made it can still fail on the public
runners, and a release is public before anyone sees that. Publishing first and
reading the run afterwards put several red releases in front of people.

A repository asks for the hold in its committed AGENTS.md:

    git:
      publish_after_green: validate.yml   # a file under .github/workflows

``mdllm publish`` then works in two visits. The first sends the commit to
``candidate/<commit>``, where the workflow runs, and says it is waiting. The
second moves the default branch if that commit's newest run is green, and
refuses if it is not. It asks and returns; it never sits and polls.

Each commit has its own candidate branch, so sending one never needs a force
and never disturbs another. The name comes from the commit, never from a
person, which is why creating it does not weaken the rule that publish never
creates a branch from a name somebody typed.

The way out is for a person who accepts a release the tests have not passed:
a line in the CHANGELOG being published, and ``--accept-red``. The line is the
record; the flag is the act. A line already published is spent.

The declaration counts where it is already published as well as in the
commit, so a commit cannot lift the hold, or pick its own tests, by editing its
AGENTS.md or the workflow file; such a change goes out only as an accepted
one.

This holds ``mdllm publish`` and the post-commit autopush to the default
branch; other branches push as before. It cannot hold a
bare ``git push``; only a branch rule on the server does that.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path

from .git_transport import git_command, redact
from .model import parse_frontmatter

DECLARATION = "publish_after_green"
CANDIDATE = "candidate/"
EXIT_REFUSED = 3
EXIT_WAITING = 4
RECORD = "Published without passing public tests:"

_WORKFLOW = re.compile(r"[A-Za-z0-9_][A-Za-z0-9._-]*\.ya?ml")
_GITHUB = re.compile(
    r"(?:https?://(?:[^/@]*@)?|ssh://(?:[^/@]*@)?|(?:[^/@:]*@)?)"
    r"github\.com[:/]([\w.-]+)/([\w.-]+?)(?:\.git)?/?")
_RECORD_LINE = re.compile(
    rf"^\s*[-*]\s+{re.escape(RECORD)}\s*([^<\s].*?)\s*$", re.MULTILINE)


def _committed(repo: Path, revision: str, path: str) -> str | None:
    """A file as that commit holds it, or None when it holds none."""
    shown = subprocess.run(
        ["git", "-C", str(repo), "show", f"{revision}:{path}"],
        capture_output=True, encoding="utf-8", errors="replace")
    return shown.stdout if shown.returncode == 0 else None


def _declared_name(repo: Path, revision: str) -> tuple[str | None, str]:
    """The workflow file one commit's AGENTS.md names, as declared_workflow."""
    text = _committed(repo, revision, "AGENTS.md") or ""
    head = text.split("\n---", 1)[0] if text.startswith("---") else ""
    if DECLARATION not in head:               # the words, not the declaration
        return None, ""
    meta, _, error = parse_frontmatter(text, source="AGENTS.md")
    if error:
        return None, (f"AGENTS.md declares git.{DECLARATION} but its "
                      f"frontmatter cannot be read ({error})")
    git = meta.get("git") if isinstance(meta, dict) else None
    name = git.get(DECLARATION) if isinstance(git, dict) else None
    if name is None or name is False:
        return None, ""
    if not isinstance(name, str) or not _WORKFLOW.fullmatch(name):
        return None, (f"git.{DECLARATION} must name one workflow file, such "
                      f"as validate.yml (got {name!r})")
    return name, ""


def declared_workflow(repo: Path, revision: str,
                      published: str | None = None) -> tuple[str | None, str]:
    """(workflow, "") when declared, (None, "") when not, (None, why) when
    the declaration is there but cannot be honoured.

    Read from commits, so an uncommitted edit neither opens nor closes the
    gate. What is already published declares it as well as the commit does:
    a commit cannot lift the gate, or choose the workflow that tests it, by
    editing its own AGENTS.md or that workflow."""
    found = [_declared_name(repo, rev) for rev in (published, revision) if rev]
    if any(why for _, why in found):
        return None, next(why for _, why in found if why)
    names = [n for n, _ in found if n]
    if not names:
        return None, ""
    if len(set(names)) > 1:
        return None, (f"this commit changes git.{DECLARATION} from "
                      f"{names[0]} to {names[1]}; the workflow that tests a "
                      "release changes only in an accepted one")
    name = names[0]
    path = f".github/workflows/{name}"
    workflow = _committed(repo, revision, path)
    if workflow is None:
        return None, (f"git.{DECLARATION} names {name}, and this commit has "
                      f"no .github/workflows/{name}")
    if CANDIDATE not in workflow:
        return None, (f"{name} does not run on {CANDIDATE}** branches, so a "
                      "candidate would wait for ever; add it to the "
                      "workflow's push branches")
    if published and found[0][0] and workflow != _committed(repo, published,
                                                             path):
        return None, (f"this commit changes {path}, which tests it; the "
                      "tests of a release change only in an accepted one")
    return name, ""


def github_slug(url: str) -> str | None:
    """owner/name from a GitHub remote address, or None for anything else."""
    match = _GITHUB.fullmatch(url.strip())
    return f"{match.group(1)}/{match.group(2)}" if match else None


def ask_github(slug: str, workflow: str, sha: str,
               token: str | None) -> tuple[list[dict] | None, str]:
    """The workflow's runs for one commit, or (None, why they are unknown)."""
    env = {**os.environ, "GH_TOKEN": token} if token else None
    try:
        answer = subprocess.run(
            ["gh", "api", "--hostname", "github.com",
             f"repos/{slug}/actions/workflows/{workflow}/runs"
             f"?head_sha={sha}&event=push&per_page=50"],
            capture_output=True, encoding="utf-8", errors="replace",
            timeout=30, env=env)
    except FileNotFoundError:
        return None, "the GitHub command line (gh) is not installed"
    except subprocess.TimeoutExpired:
        return None, "GitHub did not answer within 30 seconds"
    except OSError as exc:
        return None, f"the GitHub command line (gh) could not run ({exc})"
    if answer.returncode != 0:
        lines = (answer.stderr or answer.stdout or "").strip().splitlines()
        return None, ("GitHub could not be asked: "
                      + redact(lines[0] if lines else "gh gave no reason", token))
    try:
        runs = json.loads(answer.stdout)["workflow_runs"]
    except (ValueError, KeyError, TypeError):
        runs = None
    if not isinstance(runs, list):
        return None, "GitHub's answer could not be read"
    return runs, ""


def _newest_run(runs: list[dict], sha: str) -> dict | None:
    """The latest run OF this commit. A pull-request run is filed under a
    commit but tests a merge of it, so only pushes count."""
    own = [run for run in runs
           if run.get("head_sha") == sha and run.get("event") == "push"]
    return max(own, key=lambda run: run.get("id") or 0, default=None)


def _new_acceptance(repo: Path, sha: str, published: str) -> str | None:
    """The reason recorded in this CHANGELOG and not in the published one."""
    before = set(_RECORD_LINE.findall(
        _committed(repo, published, "CHANGELOG.md") or ""))
    now = _RECORD_LINE.findall(_committed(repo, sha, "CHANGELOG.md") or "")
    return next((reason for reason in now if reason not in before), None)


def hold(repo: Path, sha: str, published: str, workflow: str, *,
         token: str | None, accept_red: bool, say) -> int | None:
    """None when the default branch may move; otherwise the exit code."""
    ancestry = git_command(repo, "merge-base", "--is-ancestor", published, sha)
    if ancestry.returncode != 0:
        say(f"publish: ABORT — this commit does not contain the published one "
            f"({published[:8]}). That is divergence, and routing it is the "
            "operator's decision. Do not use --force. Nothing was sent.")
        return EXIT_REFUSED

    way_out = ("A person who accepts publishing without that adds this line to "
               "the release's CHANGELOG entry, commits it, and runs the "
               f"command again with --accept-red:\n  - {RECORD} <why>")
    if accept_red:
        reason = _new_acceptance(repo, sha, published)
        if reason is None:
            say("publish: ABORT — --accept-red needs its record in what is "
                "being published, and the CHANGELOG has no new one. "
                f"Nothing was sent. {way_out}")
            return EXIT_REFUSED
        say(f"publish: the public tests have not passed {sha[:8]}; accepted, "
            f"and recorded in the CHANGELOG: {reason}")
        return None

    # The repository asked is the one the push goes to.
    address = (git_command(repo, "config", "--get", "remote.origin.pushurl")
               .stdout.strip()
               or git_command(repo, "config", "--get", "remote.origin.url")
               .stdout)
    slug = github_slug(address)
    if slug is None:
        runs, why = None, "origin is not a GitHub address"
    else:
        runs, why = ask_github(slug, workflow, sha, token)
    if runs is None:
        say(f"publish: ABORT — this repository publishes only what {workflow} "
            f"has passed, and that cannot be known: {why}. Nothing was sent. "
            f"{way_out}")
        return EXIT_REFUSED

    run = _newest_run(runs, sha)
    if run is None:
        ref = f"refs/heads/{CANDIDATE}{sha}"
        sent = git_command(repo, "push", "origin", f"{sha}:{ref}", token=token)
        if sent.returncode != 0:
            say(sent.stderr.strip() or sent.stdout.strip())
            say("publish: FAILED — the candidate could not be sent. The "
                "default branch has not moved.")
            return EXIT_REFUSED
        say(f"publish: WAITING — {sha[:8]} is on {CANDIDATE}{sha[:8]}… for "
            f"{workflow} to test; the default branch has not moved. Run the "
            "same publish command again when the run has finished:\n"
            f"  https://github.com/{slug}/actions/workflows/{workflow}")
        return EXIT_WAITING
    if run.get("status") != "completed":
        say(f"publish: WAITING — {workflow} is still testing {sha[:8]}; the "
            f"default branch has not moved. Run the same publish command again "
            f"when it has finished:\n  {run.get('html_url', '')}")
        return EXIT_WAITING
    if run.get("conclusion") != "success":
        say(f"publish: ABORT — {workflow} did not pass {sha[:8]} "
            f"({run.get('conclusion') or 'no result'}); the default branch has "
            f"not moved.\n  {run.get('html_url', '')}\nFix it in a new commit "
            "and publish again, or re-run the failed jobs there if the fault "
            f"was not in the commit. {way_out}")
        return EXIT_REFUSED
    say(f"publish: {workflow} passed {sha[:8]}.")
    return None


def tidy_candidates(repo: Path, sha: str, *, token: str | None, say) -> None:
    """Remove the candidate branches this tool made for commits that are now
    published: named candidate/<full commit> and still holding that commit.
    Any other branch is a person's, and is left alone. Never fails the
    publication it follows."""
    listed = git_command(repo, "ls-remote", "origin",
                         f"refs/heads/{CANDIDATE}*", token=token)
    left = []
    for tip, ref in (line.split("\t", 1) for line in
                     listed.stdout.splitlines() if "\t" in line):
        if ref != f"refs/heads/{CANDIDATE}{tip}":
            continue
        contained = git_command(repo, "merge-base", "--is-ancestor", tip, sha)
        if contained.returncode == 0 and git_command(
                repo, "push", "origin", f":{ref}", token=token).returncode == 0:
            continue
        left.append(ref.removeprefix("refs/heads/"))
    if left:
        say("publish: candidate branches still on origin, to delete when "
            "nobody needs them: " + ", ".join(left))
