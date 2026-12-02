"""Conformance Phase 1, item 3 — a remote backstop for every domain.

The acceptance check, committed ahead of the build (conformance-roadmap,
rule 1). Nothing in `tools/markdownllm/` is changed by the commit that adds
this file; the builder does not touch it (rule 2).

The roadmap's item, as written:

    The framework root's CI runs the floor on push. Each live domain gets the
    same, or the watcher's check from the first item stands in where a remote
    has no CI.
    *Check:* for each domain remote, a commit made with hooks skipped that
    breaks the floor is reported within one watch interval.

The first sentence holds today and is kept below as an ordinary test. The
rest does not. The watcher of item 1 does run the floor at the remote head
(exit 4, `FLOOR REFUSED`), but only as a doorbell: arming needs a
`workflow-definition` with declared actors and a role (`--definition` is
required; `_resolve_definition` refuses a domain with none). A domain with
no loop cannot arm it at all, and an armed one validates only to decide
whether to wake a seat. So nothing watches a domain remote for the floor's
own sake, and a commit pushed with `--no-verify` to a domain with no CI is
reported by nobody.

**The smallest contract this check asks for** (the build may add to it, not
subtract):

- `mdllm watch <path> --floor` — a watch with no definition, no role and no
  seat. Each poll reads the remote head (the remote ref, never the
  worktree, as standing-watch.md requires), runs the floor on the tree
  there, and reports a head with Errors with the `FLOOR REFUSED` line item 1
  prints: the head's short sha and what failed. Under `--once` a refused
  head exits **4** (item 1's code, already in the spec's table) and a clean
  head exits 0. Running without `--once`, it reports each refused head once
  and keeps watching: a backstop that stops at its first report watches
  nothing after it.
- **It reports; it never blocks.** It does not revert, push, write a file in
  the domain or move the clone's branch. That is the same posture as item
  2's ruled rollout to the workspaces (report-only first), and it is all a
  backstop can do: the commit is already on the remote.
- `--estate` — one invocation covers the root and every nested domain the
  estate-sync walk finds (`sync.discover_repos`), and names each repo it
  reports on. A domain with no remote is named, not skipped: "for each
  domain remote" is only true if the domains without one are visible.
- **"Within one watch interval" is one poll.** Under `--once` the first poll
  after the push reports it. One test also runs the loop for real, with a
  one-second interval, and allows a generous margin for the fetch and the
  floor's scan; it pins that the report arrives while the watch is running
  and that the watch is still running after it.

**Carried from item 2.** Item 2's roadmap entry deferred its remote half to
this check, twice: a missing cue is not a floor Error, so CI and the watcher
"catch only what they check", and "the remote half (the cue question asked
of a pushed commit) goes in the next item's check". So one class below asks
that a definition-surface change pushed with hooks skipped and no cue in its
commits is reported too, and that the same change carrying its cue is not.
No exit code is asserted for it: whether an owed walk at the remote shares
exit 4 or takes its own is the build's to record in the spec's table. If
the operator strikes the remote cue question from this item, that class is
removed before the check is approved, not by the builder.

Every test that needs the build is `xfail(strict=True)`: it fails now, and
the moment the behaviour exists it XPASSes, which strict mode turns into a
failure, so the builder removes the markers and nothing else.

Network is never touched: each remote is a bare repository on disk. The
date is pinned with `MDLLM_TODAY`. No harness settings, no seat and no CI
exist in any scratch domain.
"""

from __future__ import annotations

import os
import queue
import subprocess
import sys
import threading
import time
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from markdownllm.model import SEV_ERROR  # noqa: E402
from markdownllm.repository_view import RepositoryView  # noqa: E402
from markdownllm.validation import validate_corpus  # noqa: E402

from corpus_harness import _sync_git, thing_text, write  # noqa: E402


FW_ROOT = Path(__file__).resolve().parents[2]
MDLLM = FW_ROOT / "tools" / "mdllm.py"
CI_WORKFLOW = FW_ROOT / ".github" / "workflows" / "validate.yml"

# Item 1's code, already in standing-watch.md's table: the remote head fails
# the floor; nobody was woken.
FLOOR_REFUSED_EXIT = 4
TODAY = "2026-12-02"

XFAIL = pytest.mark.xfail(
    strict=True,
    reason="conformance Phase 1 item 3, check committed ahead of the build, "
           "operator approval pending")

SCHEMA = {
    "schema_version": 1,
    "domain": "conformance-backstop-fixture",
    "types": {
        "note": {"statuses": ["active", "archived"],
                 "terminal_statuses": ["archived"]},
    },
}

SURFACE_ID = "a-rule"
SURFACE_REL = f"things/{SURFACE_ID}.md"
NOTE_REL = "things/a-note.md"
BROKEN_REL = "things/broken.md"


def _surface(body: str) -> str:
    meta = {"id": SURFACE_ID, "type": "insight", "status": "active",
            "created": "2026-12-01"}
    return thing_text(yaml.safe_dump(meta, sort_keys=False),
                      body=f"# A rule\n\n{body}\n")


def _note(body: str) -> str:
    meta = {"id": "a-note", "type": "note", "status": "active",
            "created": "2026-12-01",
            "linked_things": [{"id": SURFACE_ID, "relation": "references"}]}
    return thing_text(yaml.safe_dump(meta, sort_keys=False),
                      body=f"# A note\n\n{body}\n")


# A thing with no id: a structural Error the pre-commit hook would block,
# and exactly what `--no-verify` lets through.
BROKEN = thing_text("type: note\nstatus: active\ncreated: 2026-12-01")


def _env() -> dict:
    return dict(os.environ, MDLLM_TODAY=TODAY, PYTHONUNBUFFERED="1")


def _git(cwd: Path, *args: str) -> subprocess.CompletedProcess:
    result = _sync_git(cwd, *args)
    assert result.returncode == 0, (args, result.stdout, result.stderr)
    return result


def _rev(cwd: Path, ref: str) -> str:
    return _git(cwd, "rev-parse", ref).stdout.strip()


def _out(result: subprocess.CompletedProcess) -> str:
    return (result.stdout or "") + (result.stderr or "")


def _mdllm(cwd: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(MDLLM), *args], cwd=cwd,
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        env=_env(), timeout=300)


def _watch_floor(clone: Path, *extra: str) -> subprocess.CompletedProcess:
    return _mdllm(clone, "watch", str(clone), "--floor", "--once", *extra)


class _Domain:
    """One domain's remote, the hand that pushes to it with hooks skipped,
    and the operator's clone the backstop watches."""

    def __init__(self, bare: Path, writer: Path, clone: Path):
        self.bare, self.writer, self.clone = bare, writer, clone

    def push(self, message: str) -> str:
        """Commit everything in the writer and push it, hooks skipped."""
        _git(self.writer, "add", "-A")
        _git(self.writer, "commit", "--no-verify", "-qm", message)
        _git(self.writer, "push", "--no-verify", "-q", "origin", "main")
        return _rev(self.writer, "HEAD")

    def break_the_floor(self) -> str:
        write(self.writer, BROKEN_REL, BROKEN)
        return self.push("create: a thing with no id (hooks skipped)")

    def repair_the_floor(self) -> str:
        (self.writer / BROKEN_REL).unlink()
        return self.push("delete: the thing with no id")

    def remote_errors(self) -> list:
        """The floor's Errors at the remote head, as the clone sees it."""
        _git(self.clone, "fetch", "-q", "origin")
        head = _rev(self.clone, "origin/main")
        _, findings = validate_corpus(self.clone,
                                      RepositoryView.commit(self.clone, head))
        return [f for f in findings if f.severity == SEV_ERROR]


def _make_domain(base: Path, name: str, clone_at: Path | None = None,
                 remote: bool = True) -> _Domain:
    """A domain with no CI, no harness settings, no seat and no
    workflow-definition: nothing the turn-watcher could arm on."""
    base.mkdir(parents=True, exist_ok=True)
    bare = base / f"{name}.git"
    writer = base / f"{name}-writer"
    clone = clone_at or (base / f"{name}-clone")

    if not remote:
        clone.mkdir(parents=True)
        _git(clone, "init", "-q", "-b", "main")
        _seed(clone)
        _git(clone, "add", "-A")
        _git(clone, "commit", "--no-verify", "-qm", "create: a local domain")
        return _Domain(bare, writer, clone)

    _git(base, "init", "-q", "--bare", str(bare))
    _git(base, "--git-dir", str(bare), "symbolic-ref", "HEAD",
         "refs/heads/main")
    _git(base, "clone", "-q", str(bare), str(writer))
    _sync_git(writer, "checkout", "-q", "-b", "main")  # may already be on main
    _seed(writer)
    _git(writer, "add", "-A")
    _git(writer, "commit", "--no-verify", "-qm", f"create: the {name} domain")
    _git(writer, "push", "--no-verify", "-q", "-u", "origin", "main")

    clone.parent.mkdir(parents=True, exist_ok=True)
    _git(clone.parent, "clone", "-q", str(bare), str(clone))
    _sync_git(clone, "checkout", "-q", "-b", "main", "origin/main")  # likewise
    return _Domain(bare, writer, clone)


def _seed(root: Path) -> None:
    write(root, "AGENTS.md", "---\nname: fixture\n---\n\n# Fixture domain\n")
    write(root, "_schema.yaml", yaml.safe_dump(SCHEMA, sort_keys=False))
    write(root, SURFACE_REL, _surface("Every handoff names its next seat."))
    write(root, NOTE_REL, _note("Seat A applies the rule."))


@pytest.fixture
def domain(tmp_path: Path) -> _Domain:
    return _make_domain(tmp_path, "solo")


@pytest.fixture
def estate(tmp_path: Path):
    """An estate as the operator's machine holds it: the root clone with its
    own remote, two nested domains under `domain/` each cloned from its own
    remote, and a third nested domain that has no remote at all."""
    remotes = tmp_path / "remotes"
    root = _make_domain(remotes, "root", clone_at=tmp_path / "estate")
    write(root.writer, ".gitignore", "domain/\n")
    root.push("update: ignore the nested domains")
    _git(root.clone, "pull", "-q", "--ff-only", "origin", "main")
    alpha = _make_domain(remotes, "alpha",
                         clone_at=root.clone / "domain" / "alpha")
    beta = _make_domain(remotes, "beta",
                        clone_at=root.clone / "domain" / "beta")
    gamma = _make_domain(remotes, "gamma",
                         clone_at=root.clone / "domain" / "gamma",
                         remote=False)
    return root, alpha, beta, gamma


def _status(clone: Path) -> str:
    return _git(clone, "status", "--porcelain").stdout


# --------------------------------------------------------------- preconditions

class TestTheFixtureIsWhatItClaims:
    """Ordinary tests, so an expected failure below cannot hide a fixture
    that stopped failing for its reason."""

    def test_the_framework_roots_ci_runs_the_floor_on_push(self):
        # The item's first sentence, which holds today and must keep holding.
        workflow = yaml.safe_load(CI_WORKFLOW.read_text(encoding="utf-8"))
        triggers = workflow.get("on", workflow.get(True))  # YAML 1.1: on -> True
        assert "push" in triggers
        runs = [step.get("run", "")
                for job in workflow["jobs"].values()
                for step in job["steps"]]
        assert any("mdllm.py validate" in run for run in runs)

    def test_the_domain_has_no_ci_and_nothing_to_arm_a_turn_watch_on(
            self, domain):
        tree = _git(domain.clone, "ls-tree", "-r", "--name-only",
                    "origin/main").stdout.split()
        assert not any(p.startswith(".github/") for p in tree)
        assert not (domain.clone / ".claude").exists()
        assert "workflow-definition" not in "".join(
            (domain.clone / p).read_text(encoding="utf-8")
            for p in tree if p.endswith(".md"))

    def test_the_seed_passes_the_floor_at_the_remote_ref(self, domain):
        assert domain.remote_errors() == []

    def test_the_hooks_skipped_commit_breaks_the_floor_at_the_remote_ref(
            self, domain):
        domain.break_the_floor()
        assert domain.remote_errors(), "the fixture push must carry an Error"

    def test_the_restated_surface_owes_its_walk(self, domain):
        write(domain.writer, SURFACE_REL,
              _surface("Every handoff names its next seat and its deadline."))
        _git(domain.writer, "add", "-A")
        result = _mdllm(domain.writer, "cues", str(domain.writer), "--staged")
        assert result.returncode == 1, _out(result)
        assert f"`{SURFACE_ID}`" in _out(result)


# ------------------------------------------------------------ the check

class TestTheBackstopReportsAFloorBreakingPush:

    @XFAIL
    def test_a_hooks_skipped_push_is_reported_on_the_next_poll(self, domain):
        # Arms with no definition, no role and no seat; a clean head is quiet.
        first = _watch_floor(domain.clone)
        assert first.returncode == 0, _out(first)
        assert "FLOOR REFUSED" not in _out(first)

        head = domain.break_the_floor()
        reported = _watch_floor(domain.clone)
        out = _out(reported)
        assert reported.returncode == FLOOR_REFUSED_EXIT, out
        assert "FLOOR REFUSED" in out
        assert head[:8] in out

        # The push that repairs it is quiet again.
        domain.repair_the_floor()
        repaired = _watch_floor(domain.clone)
        assert repaired.returncode == 0, _out(repaired)
        assert "FLOOR REFUSED" not in _out(repaired)

    @XFAIL
    def test_it_reports_and_never_blocks_or_writes(self, domain):
        _watch_floor(domain.clone)
        local_head = _rev(domain.clone, "HEAD")
        head = domain.break_the_floor()

        reported = _watch_floor(domain.clone)
        assert reported.returncode == FLOOR_REFUSED_EXIT, _out(reported)
        # Nothing reverted, nothing pushed: the remote still holds the push.
        assert _rev(domain.writer, "origin/main") == head
        assert _git(domain.bare, "rev-parse", "main").stdout.strip() == head
        # Nothing written in the clone and its branch not moved.
        assert _rev(domain.clone, "HEAD") == local_head
        assert _status(domain.clone) == ""

    @XFAIL
    def test_the_running_watch_reports_within_one_interval_and_keeps_watching(
            self, domain):
        interval = 1.0
        proc = subprocess.Popen(
            [sys.executable, str(MDLLM), "watch", str(domain.clone),
             "--floor", "--interval", str(interval)],
            cwd=domain.clone, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, encoding="utf-8", errors="replace", env=_env())
        lines: queue.Queue = queue.Queue()
        reader = threading.Thread(
            target=lambda: [lines.put(line) for line in proc.stdout],
            daemon=True)
        reader.start()
        seen: list[str] = []

        def drain_until(predicate, deadline: float) -> bool:
            while time.monotonic() < deadline:
                try:
                    seen.append(lines.get(timeout=0.2))
                except queue.Empty:
                    if proc.poll() is not None:
                        return predicate()
                    continue
                if predicate():
                    return True
            return predicate()

        try:
            # Let the watch arm and read the clean head first.
            drain_until(lambda: False, time.monotonic() + 3 * interval)
            assert proc.poll() is None, "".join(seen)
            assert not any("FLOOR REFUSED" in s for s in seen), "".join(seen)

            head = domain.break_the_floor()
            # One interval, plus a generous margin for the fetch and the
            # floor's scan of the tree at the head.
            reported = drain_until(
                lambda: any("FLOOR REFUSED" in s for s in seen),
                time.monotonic() + interval + 30)
            assert reported, "".join(seen)
            assert any(head[:8] in s for s in seen), "".join(seen)

            # Reported once for that head, and still watching afterwards.
            drain_until(lambda: False, time.monotonic() + 3 * interval)
            assert proc.poll() is None, "".join(seen)
            assert sum("FLOOR REFUSED" in s for s in seen) == 1, "".join(seen)
        finally:
            proc.kill()
            proc.wait(timeout=30)


class TestEveryDomainRemoteIsCovered:

    @XFAIL
    def test_one_estate_watch_names_the_domain_whose_remote_broke(
            self, estate):
        root, alpha, beta, gamma = estate
        quiet = _mdllm(root.clone, "watch", str(root.clone), "--floor",
                       "--estate", "--once")
        assert quiet.returncode == 0, _out(quiet)
        assert "FLOOR REFUSED" not in _out(quiet)

        beta_head = beta.break_the_floor()
        one = _mdllm(root.clone, "watch", str(root.clone), "--floor",
                     "--estate", "--once")
        out = _out(one)
        assert one.returncode == FLOOR_REFUSED_EXIT, out
        assert out.count("FLOOR REFUSED") == 1, out
        refused = [line for line in out.splitlines() if "FLOOR REFUSED" in line]
        assert "beta" in refused[0] and beta_head[:8] in refused[0], out

        alpha_head = alpha.break_the_floor()
        two = _mdllm(root.clone, "watch", str(root.clone), "--floor",
                     "--estate", "--once")
        out = _out(two)
        assert two.returncode == FLOOR_REFUSED_EXIT, out
        assert out.count("FLOOR REFUSED") == 2, out
        assert alpha_head[:8] in out and beta_head[:8] in out

    @XFAIL
    def test_a_domain_with_no_remote_is_named_not_skipped(self, estate):
        root, alpha, beta, gamma = estate
        result = _mdllm(root.clone, "watch", str(root.clone), "--floor",
                        "--estate", "--once")
        assert result.returncode == 0, _out(result)
        assert "gamma" in _out(result)


class TestTheRemoteHalfOfTheCueQuestion:
    """Carried from item 2: a pushed commit that changes a definition surface
    with no cue in its commits is reported. Not a floor Error, so no exit
    code is asserted; only that it is reported, and that the same change
    carrying its cue is not."""

    def _state(self, domain: _Domain) -> str:
        return str(domain.clone.parent / "backstop-state.json")

    @XFAIL
    def test_a_surface_change_pushed_with_no_cue_is_reported(self, domain):
        state = self._state(domain)
        baseline = _watch_floor(domain.clone, "--state", state)
        assert baseline.returncode == 0, _out(baseline)
        assert SURFACE_ID not in _out(baseline)

        write(domain.writer, SURFACE_REL,
              _surface("Every handoff names its next seat and its deadline."))
        head = domain.push("update: the rule restated (hooks skipped)")

        out = _out(_watch_floor(domain.clone, "--state", state))
        assert SURFACE_ID in out, out
        assert head[:8] in out, out

    @XFAIL
    def test_the_same_change_carrying_its_cue_is_not_reported(self, domain):
        state = self._state(domain)
        baseline = _watch_floor(domain.clone, "--state", state)
        assert baseline.returncode == 0, _out(baseline)

        write(domain.writer, SURFACE_REL,
              _surface("Every handoff names its next seat and its deadline."))
        _git(domain.writer, "add", "-A")
        raised = _mdllm(domain.writer, "cues", str(domain.writer), "--staged",
                        "--raise")
        assert raised.returncode == 0, _out(raised)
        domain.push("update: the rule restated, its cue raised")

        carried = _watch_floor(domain.clone, "--state", state)
        # The control must run the same contract the case above does: a
        # watch that does not exist yet cannot pass by staying silent.
        assert carried.returncode == 0, _out(carried)
        assert SURFACE_ID not in _out(carried), _out(carried)
