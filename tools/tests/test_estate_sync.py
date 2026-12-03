"""estate-sync and autopush (sync.py) — the machine axis and its
publication leg. Lifted from test_mdllm.py along its banners (sprint 2, F6;
floor-structure-residue item 4)."""

import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import mdllm  # noqa: E402
from corpus_harness import _ns, _sync_git, thing_text, write  # noqa: E402


# ---------------------------------------------------------------------------
# estate-sync (sync.py) — the machine axis: ff-only transport, divergence
# reported never resolved, discovery of repos (not membranes), publication debt
# ---------------------------------------------------------------------------

def _seed_pair(tmp_path, name="d"):
    """A 'remote' repo and a clone of it — the two-machine estate in miniature."""
    src = tmp_path / f"{name}-src"
    src.mkdir()
    _sync_git(src, "init", "-q")
    (src / "a.txt").write_text("one\n", encoding="utf-8")
    _sync_git(src, "add", "-A")
    _sync_git(src, "commit", "-q", "-m", "c1")
    clone = tmp_path / name
    _sync_git(tmp_path, "clone", "-q", str(src), str(clone))
    return src, clone


def test_estate_sync_classifies_transport_without_inventing_authentication():
    from markdownllm.sync import _classify_fetch_failure
    cases = (
        ("fatal: Failed to connect to github.com port 443: "
         "Could not connect to server", "offline"),
        ("warning: unable to access 'C:/Users/example/.config/git/ignore': "
         "Permission denied\n"
         "fatal: Failed to connect to github.com port 443: "
         "Could not connect to server", "offline"),
        ("fatal: unable to access remote: Could not resolve host: github.com",
         "offline"),
        ("fatal: Authentication failed for "
         "'https://github.com/example/repo.git/'", "auth-failed"),
        ("error: cannot open .git/FETCH_HEAD: Permission denied",
         "permission-denied"),
        ("fatal: unexpected transport response", "fetch-failed"),
    )
    for stderr, expected in cases:
        assert _classify_fetch_failure(stderr) == expected


# ---------------------------------------------------------------------------
# "Repository not found" from GitHub on an https remote: the host answered, so
# it is reachable; for a private repo it means the presented account cannot
# see it. Named as such, with the active gh login when it is readable offline
# (2026-12-03: nine repos reported `undiagnosed` on a two-account machine).
# ---------------------------------------------------------------------------

_HOSTS_YML = (
    "github.com:\n"
    "    git_protocol: https\n"
    "    users:\n"
    "        owner-account:\n"
    "            oauth_token: gho_NEVER_PRINT_THIS\n"
    "        org-account:\n"
    "    user: owner-account\n"
)


def _not_found_git(url, stderr, tracked=True):
    import subprocess

    def completed(args, rc=0, stdout="", err=""):
        return subprocess.CompletedProcess(args, rc, stdout, err)

    def fake_git(_repo, *args, **kwargs):
        if args == ("remote",):
            return completed(args, stdout="origin\n")
        if args == ("remote", "get-url", "origin"):
            return completed(args, stdout=url + "\n")
        if args[:1] == ("for-each-ref",):
            return completed(args, stdout=(
                "refs/remotes/origin/main\n" if tracked else ""))
        if args == ("rev-parse", "--git-dir"):
            return completed(args, stdout=".git\n")
        if args == ("rev-parse", "--verify", "-q", "HEAD"):
            return completed(args, stdout="abc\n")
        if args == ("config", "--local", "--get", "mdllm.sync"):
            return completed(args, rc=1)
        if args == ("symbolic-ref", "-q", "--short", "HEAD"):
            return completed(args, stdout="main\n")
        if args == ("fetch", "--quiet"):
            return completed(args, rc=128, err=stderr)
        if args == ("rev-list", "--left-right", "--count",
                    "HEAD...@{upstream}"):
            return completed(args, stdout="0 0\n")
        if args == ("status", "--porcelain"):
            return completed(args)
        raise AssertionError(args)

    return fake_git


_NOT_FOUND = ("remote: Repository not found.\n"
              "fatal: repository 'https://github.com/an-org/private.git/' "
              "not found")


def _gh_present(monkeypatch, tmp_path, hosts=_HOSTS_YML):
    from markdownllm import sync as sync_mod
    cfg = tmp_path / "gh-config"
    cfg.mkdir()
    if hosts is not None:
        (cfg / "hosts.yml").write_text(hosts, encoding="utf-8")
    monkeypatch.setenv("GH_CONFIG_DIR", str(cfg))
    monkeypatch.setattr(sync_mod.shutil, "which",
                        lambda name: "/usr/bin/gh" if name == "gh" else None)


def test_estate_sync_names_repository_not_found_as_an_account_it_cannot_see(
        tmp_path, monkeypatch):
    from markdownllm import sync as sync_mod
    _gh_present(monkeypatch, tmp_path)
    monkeypatch.setattr(sync_mod, "_git", _not_found_git(
        "https://github.com/an-org/private.git", _NOT_FOUND))
    res = sync_mod.sync_repo(tmp_path)

    assert res.state is sync_mod.SyncState.FETCH_FAILED
    assert res.detail.startswith(
        "not visible to the signed-in account `owner-account`")
    assert "Repository not found" in res.detail
    assert "this clone has fetched it before" in res.detail
    assert "`gh auth switch --user org-account`" in res.detail
    assert "undiagnosed" not in res.detail
    assert "gho_" not in res.detail          # never a token


def test_estate_sync_not_visible_degrades_to_generic_hint_without_gh(
        tmp_path, monkeypatch):
    from markdownllm import sync as sync_mod
    monkeypatch.setattr(sync_mod.shutil, "which", lambda name: None)
    monkeypatch.setattr(sync_mod, "_git", _not_found_git(
        "https://github.com/an-org/private.git", _NOT_FOUND, tracked=False))
    res = sync_mod.sync_repo(tmp_path)

    assert res.state is sync_mod.SyncState.FETCH_FAILED
    assert res.detail.startswith("not visible to the signed-in account (")
    assert "switch account (e.g. `gh auth switch`) and retry" in res.detail
    assert "fetched it before" not in res.detail


def test_estate_sync_not_visible_with_one_gh_account_names_it_only(
        tmp_path, monkeypatch):
    from markdownllm import sync as sync_mod
    _gh_present(monkeypatch, tmp_path, hosts=(
        "github.com:\n    users:\n        solo:\n    user: solo\n"))
    monkeypatch.setattr(sync_mod, "_git", _not_found_git(
        "https://github.com/an-org/private.git",
        "fatal: unable to access 'https://github.com/an-org/private.git/': "
        "The requested URL returned error: 404"))
    res = sync_mod.sync_repo(tmp_path)

    assert res.detail.startswith("not visible to the signed-in account `solo`")
    assert "gh auth login" in res.detail     # nothing to switch to


def test_estate_sync_not_found_on_ssh_or_other_host_stays_undiagnosed(
        tmp_path, monkeypatch):
    from markdownllm import sync as sync_mod
    _gh_present(monkeypatch, tmp_path)
    for url in ("git@github.com:an-org/private.git",
                "https://gitlab.example/an-org/private.git"):
        monkeypatch.setattr(sync_mod, "_git", _not_found_git(url, _NOT_FOUND))
        res = sync_mod.sync_repo(tmp_path)
        assert res.state is sync_mod.SyncState.FETCH_FAILED
        assert res.detail.startswith("undiagnosed (remote: Repository not found.)")


def test_autopush_names_repository_not_found_as_an_account_it_cannot_see(
        tmp_path, monkeypatch):
    import subprocess
    from markdownllm import sync as sync_mod
    _bare, clone = _seed_bare_pair(tmp_path)
    _sync_git(clone, "remote", "set-url", "origin",
              "https://github.com/an-org/private.git")
    _gh_present(monkeypatch, tmp_path)
    original = sync_mod._git

    def fake(repo, *args, **kwargs):
        if args[:1] == ("push",):
            return subprocess.CompletedProcess(args, 128, "", _NOT_FOUND)
        return original(repo, *args, **kwargs)

    monkeypatch.setattr(sync_mod, "_git", fake)
    res = sync_mod.autopush_repo(clone)
    assert res["state"] == "fetch-failed"
    assert res["detail"].startswith(
        "not visible to the signed-in account `owner-account`")
    assert "publication debt" in res["detail"]


def test_estate_sync_discovery_walks_root_and_domain_children(tmp_path):
    from markdownllm.sync import discover_repos
    _sync_git(tmp_path, "init", "-q")
    (tmp_path / "domain").mkdir()
    (tmp_path / "outside").mkdir()
    src, _ = _seed_pair(tmp_path / "outside", "x")
    clone = tmp_path / "domain" / "x"
    _sync_git(tmp_path, "clone", "-q", str(src), str(clone))
    (tmp_path / "domain" / "not-a-repo").mkdir()
    repos = discover_repos(tmp_path)
    assert repos == [tmp_path, clone]


def test_estate_sync_fast_forwards_when_remote_ahead(tmp_path):
    from markdownllm.sync import SyncState, sync_repo
    src, clone = _seed_pair(tmp_path)
    (src / "a.txt").write_text("two\n", encoding="utf-8")
    _sync_git(src, "commit", "-q", "-am", "c2")
    res = sync_repo(clone)
    assert res.state is SyncState.SYNCED
    assert res.moved and "+1" in res.detail
    assert (clone / "a.txt").read_text(encoding="utf-8") == "two\n"


def test_estate_sync_reports_ahead_never_pushes(tmp_path):
    from markdownllm.sync import SyncState, sync_repo
    src, clone = _seed_pair(tmp_path)
    (clone / "b.txt").write_text("local\n", encoding="utf-8")
    _sync_git(clone, "add", "-A")
    _sync_git(clone, "commit", "-q", "-m", "local work")
    res = sync_repo(clone)
    assert res.state is SyncState.AHEAD
    assert "unpushed" in res.detail
    # the remote must NOT have received the commit
    log = _sync_git(src, "log", "--oneline")
    assert "local work" not in log.stdout


def test_estate_sync_divergence_reported_never_resolved(tmp_path):
    from markdownllm.sync import SyncState, sync_repo
    src, clone = _seed_pair(tmp_path)
    (src / "a.txt").write_text("remote2\n", encoding="utf-8")
    _sync_git(src, "commit", "-q", "-am", "remote c2")
    (clone / "b.txt").write_text("local\n", encoding="utf-8")
    _sync_git(clone, "add", "-A")
    _sync_git(clone, "commit", "-q", "-m", "local c2")
    res = sync_repo(clone)
    assert res.state is SyncState.DIVERGED and not res.moved
    assert "+1 local / +1 remote" in res.detail
    # no merge commit was created
    log = _sync_git(clone, "log", "--oneline")
    assert len(log.stdout.strip().splitlines()) == 2


def test_estate_sync_dirty_tree_skips_pull(tmp_path):
    from markdownllm.sync import SyncState, sync_repo
    src, clone = _seed_pair(tmp_path)
    (src / "a.txt").write_text("remote2\n", encoding="utf-8")
    _sync_git(src, "commit", "-q", "-am", "remote c2")
    (clone / "a.txt").write_text("uncommitted local edit\n", encoding="utf-8")
    res = sync_repo(clone)
    assert res.state is SyncState.DIRTY and not res.moved
    # the uncommitted edit survives untouched
    assert (clone / "a.txt").read_text(encoding="utf-8") == "uncommitted local edit\n"


def test_estate_sync_degraded_dirty_tree_keeps_cached_marker(
        tmp_path, monkeypatch):
    import subprocess
    from markdownllm import sync as sync_mod
    _src, clone = _seed_pair(tmp_path)
    (clone / "a.txt").write_text("uncommitted local edit\n", encoding="utf-8")
    original = sync_mod._git

    def offline_fetch(repo, *args, **kwargs):
        if args[:2] == ("fetch", "--quiet"):
            return subprocess.CompletedProcess(
                args, 1, "", "fatal: Failed to connect to github.com")
        return original(repo, *args, **kwargs)

    monkeypatch.setattr(sync_mod, "_git", offline_fetch)
    res = sync_mod.sync_repo(clone)

    assert res.state is sync_mod.SyncState.OFFLINE
    assert res.detail == "working tree not clean (cached)"


def test_estate_sync_local_only_repo_is_legitimate(tmp_path):
    from markdownllm.sync import SyncState, sync_repo
    solo = tmp_path / "solo"
    solo.mkdir()
    _sync_git(solo, "init", "-q")
    (solo / "a.txt").write_text("x\n", encoding="utf-8")
    _sync_git(solo, "add", "-A")
    _sync_git(solo, "commit", "-q", "-m", "c1")
    res = sync_repo(solo)
    assert res.state is SyncState.LOCAL_ONLY


def _digest(repo, day, n=1):
    """A filed dispatch digest dated `day`, where the pilot repo files them."""
    write(repo, f"things/dispatch/dispatch-digest-{day}-run-{n}.md",
          thing_text(f"id: dispatch-digest-{day}-run-{n}\ntype: dispatch-digest\n"
                     f"status: filed\ncreated: {day}",
                     "# Digest\n\nfiled.\n"))


def test_dispatch_silence_judges_age_against_the_digests_own_cadence(tmp_path):
    # the-record-holds-unattended Phase 2a: no declared cadence anywhere —
    # the digests show it. Three days apart, three days since: quiet. Seven
    # days since: silent, because twice the cadence has passed.
    import datetime as _dt
    from markdownllm.sync import dispatch_silence
    today = _dt.date(2026, 10, 27)
    repo = tmp_path / "pilot"
    for d in ("2026-10-15", "2026-10-18", "2026-10-21", "2026-10-24"):
        _digest(repo, d)
    info = dispatch_silence([repo], today=today)
    assert info["cadence"] == 3 and info["age"] == 3 and not info["silent"]
    _digest(tmp_path / "other", "2026-10-01")   # an older digest elsewhere does not win
    info = dispatch_silence([tmp_path / "other", repo], today=today)
    assert info["repo"] == "pilot" and info["last"] == "2026-10-24"
    info = dispatch_silence([repo], today=_dt.date(2026, 10, 31))
    assert info["age"] == 7 and info["silent"]


def test_dispatch_silence_is_quiet_when_healthy_and_absent_when_no_dispatcher(tmp_path):
    from markdownllm.sync import dispatch_silence, dispatch_silence_line
    assert dispatch_silence([tmp_path]) is None          # no digest: nothing to say
    assert dispatch_silence_line(None) is None
    import datetime as _dt
    _digest(tmp_path, "2026-10-26")
    info = dispatch_silence([tmp_path], today=_dt.date(2026, 10, 27))
    assert not info["silent"] and dispatch_silence_line(info) is None


def test_dispatch_silence_from_a_workspace_reads_its_framework_estate(tmp_path):
    # A session start inside a workspace walks only that clone; the silence
    # read follows `framework_root` to the estate the clone belongs to — a
    # filesystem fact about this machine, the estate-check precedent.
    from markdownllm.sync import _estate_roots_for_digests
    fw = tmp_path / "fw"
    write(fw, ".markdownllm", "framework: F\nversion: 3.50.0\nfoundational_specs: []\n")
    _sync_git(fw, "init", "-q")
    for name in ("pilot", "mine"):
        d = fw / "domain" / name
        write(d, "AGENTS.md", "---\nname: T\nframework_root: ../..\n---\n# T\n")
        _sync_git(d, "init", "-q")
    roots = _estate_roots_for_digests(fw / "domain" / "mine", [fw / "domain" / "mine"])
    assert [r.name for r in roots] == ["fw", "mine", "pilot"]


def test_estate_sync_prints_the_silence_line_and_rings_on_request(tmp_path, capsys):
    import mdllm
    src, clone = _seed_pair(tmp_path)
    _digest(clone, "2026-09-01")
    rc = mdllm.cmd_estate_sync(_ns(paths=[str(clone)], status=False, timeout=20))
    out = capsys.readouterr().out
    assert rc == 0 and "dispatch: silent" in out and "2026-09-01" in out
    rc = mdllm.cmd_estate_sync(_ns(paths=[str(clone)], status=False, timeout=20,
                                   silence_exit=True))
    assert rc == 5                                       # the ring
    capsys.readouterr()
    rc = mdllm.cmd_estate_sync(_ns(paths=[str(clone)], status=True, timeout=20))
    assert "dispatch:" not in capsys.readouterr().out    # not in the debt view


def test_estate_sync_status_mode_reports_debt_without_network(tmp_path, capsys):
    import mdllm
    src, clone = _seed_pair(tmp_path)
    (clone / "b.txt").write_text("local\n", encoding="utf-8")
    _sync_git(clone, "add", "-A")
    _sync_git(clone, "commit", "-q", "-m", "unpublished")
    rc = mdllm.cmd_estate_sync(_ns(paths=[str(clone)], status=True, timeout=20))
    out = capsys.readouterr().out
    assert rc == 0 and "Publication Debt" in out
    assert "ahead" in out and "+1 (unpushed)" in out


def test_estate_sync_require_fresh_splits_manual_gate_from_lifecycle_fallback(
        tmp_path, monkeypatch, capsys):
    from markdownllm import sync as sync_mod
    repo = tmp_path / "repo"
    repo.mkdir()
    current = [sync_mod.SyncResult(
        repo=repo,
        state=sync_mod.SyncState.PERMISSION_DENIED,
        detail="orienting from last-fetched state",
    )]
    monkeypatch.setattr(sync_mod, "discover_repos", lambda _root: [repo])
    monkeypatch.setattr(
        sync_mod, "sync_repo", lambda *_args, **_kw: current[0])

    lifecycle_rc = sync_mod.cmd_estate_sync(_ns(
        paths=[str(repo)], status=False, require_fresh=False, timeout=20))
    lifecycle_out = capsys.readouterr().out
    strict_rc = sync_mod.cmd_estate_sync(_ns(
        paths=[str(repo)], status=False, require_fresh=True, timeout=20))
    strict_out = capsys.readouterr().out
    current[0] = sync_mod.SyncResult(
        repo=repo,
        state=sync_mod.SyncState.UP_TO_DATE,
    )
    fresh_rc = sync_mod.cmd_estate_sync(_ns(
        paths=[str(repo)], status=False, require_fresh=True, timeout=20))
    fresh_out = capsys.readouterr().out

    assert lifecycle_rc == 0
    assert "permission-denied" in lifecycle_out
    assert strict_rc == 1
    assert "Fresh sync incomplete: repo=permission-denied" in strict_out
    assert "one-command network/filesystem approval" in strict_out
    assert fresh_rc == 0
    assert "up-to-date" in fresh_out
    assert "Fresh sync incomplete" not in fresh_out


def test_estate_sync_in_progress_merge_is_skipped(tmp_path):
    from markdownllm.sync import SyncState, sync_repo
    src, clone = _seed_pair(tmp_path)
    gitdir = clone / ".git"
    (gitdir / "MERGE_HEAD").write_text("0" * 40 + "\n", encoding="utf-8")
    res = sync_repo(clone)
    assert res.state is SyncState.IN_OPERATION and not res.moved


def test_estate_sync_global_deadline_skips_remote_and_reads_cached_state(
        tmp_path, monkeypatch):
    from markdownllm import sync as sync_mod
    src, clone = _seed_pair(tmp_path)
    calls = []
    original = sync_mod._git

    def observed(repo, *args, **kwargs):
        calls.append(args)
        return original(repo, *args, **kwargs)

    monkeypatch.setattr(sync_mod, "_git", observed)
    res = sync_mod.sync_repo(
        clone, deadline=sync_mod.time.monotonic() - 1)

    assert res.state is sync_mod.SyncState.BUDGET_EXHAUSTED
    assert "last-fetched state" in res.detail
    assert not any(args and args[0] in ("fetch", "pull") for args in calls)


def test_estate_sync_clamps_fetch_to_remaining_global_budget(
        tmp_path, monkeypatch):
    from markdownllm import sync as sync_mod
    _, clone = _seed_pair(tmp_path)
    observed = []
    original = sync_mod._git

    def timed(repo, *args, **kwargs):
        if args and args[0] == "fetch":
            observed.append(kwargs["timeout"])
        return original(repo, *args, **kwargs)

    monkeypatch.setattr(sync_mod, "_git", timed)
    # Check the transport timeout independently of how long Git takes to
    # inspect the fixture repository on a loaded machine.
    monkeypatch.setattr(sync_mod, "time", SimpleNamespace(monotonic=lambda: 100))
    sync_mod.sync_repo(clone, timeout=20, deadline=102)

    assert observed == [2]



# ---------------------------------------------------------------------------
# autopush (sync.py) — the publication leg: transport of committed state,
# explicit opt-in, no --force ever, rejection surfaced never resolved
# (estate-cadence-cluster Phase 1)
# ---------------------------------------------------------------------------

def _seed_bare_pair(tmp_path, name="d"):
    """A bare 'remote' and a working clone — the push-side estate in miniature."""
    bare = tmp_path / f"{name}-remote.git"
    _sync_git(tmp_path, "init", "-q", "--bare", str(bare))
    clone = tmp_path / name
    _sync_git(tmp_path, "clone", "-q", str(bare), str(clone))
    (clone / "AGENTS.md").write_text(
        "---\nname: X\ngit:\n  autopush: true\n---\n# X\n", encoding="utf-8")
    (clone / "a.txt").write_text("one\n", encoding="utf-8")
    _sync_git(clone, "add", "-A")
    _sync_git(clone, "commit", "-q", "-m", "c1")
    _sync_git(clone, "push", "-q", "-u", "origin", "HEAD")
    return bare, clone


def test_autopush_publishes_committed_state(tmp_path):
    from markdownllm.sync import autopush_repo
    bare, clone = _seed_bare_pair(tmp_path)
    (clone / "b.txt").write_text("two\n", encoding="utf-8")
    _sync_git(clone, "add", "-A")
    _sync_git(clone, "commit", "-q", "-m", "local work")
    res = autopush_repo(clone)
    assert res["state"] == "published"
    log = _sync_git(tmp_path, "--git-dir", str(bare), "log", "--oneline")
    assert "local work" in log.stdout


def test_autopush_absence_of_config_is_off(tmp_path):
    from markdownllm.sync import _autopush_enabled
    bare, clone = _seed_bare_pair(tmp_path)
    (clone / "AGENTS.md").unlink()
    assert _autopush_enabled(clone) is False  # no AGENTS.md at all
    (clone / "AGENTS.md").write_text(
        "---\nname: X\ngit:\n  autocommit: true\n---\n# X\n", encoding="utf-8")
    assert _autopush_enabled(clone) is False  # git block without the key


def test_autopush_explicit_false_opts_out_and_pushes_nothing(tmp_path):
    from markdownllm.sync import autopush_repo
    bare, clone = _seed_bare_pair(tmp_path)
    (clone / "AGENTS.md").write_text(
        "---\nname: X\ngit:\n  autopush: false\n---\n# X\n", encoding="utf-8")
    _sync_git(clone, "add", "-A")
    _sync_git(clone, "commit", "-q", "-m", "opted out")
    res = autopush_repo(clone)
    assert res["state"] == "off"
    log = _sync_git(tmp_path, "--git-dir", str(bare), "log", "--oneline")
    assert "opted out" not in log.stdout


def test_autopush_local_only_is_silent_state(tmp_path):
    from markdownllm.sync import autopush_repo
    repo = tmp_path / "solo"
    repo.mkdir()
    _sync_git(repo, "init", "-q")
    (repo / "AGENTS.md").write_text(
        "---\nname: X\ngit:\n  autopush: true\n---\n# X\n", encoding="utf-8")
    (repo / "a.txt").write_text("x\n", encoding="utf-8")
    _sync_git(repo, "add", "-A")
    _sync_git(repo, "commit", "-q", "-m", "c1")
    res = autopush_repo(repo)
    assert res["state"] == "local-only"


def test_autopush_rejection_is_surfaced_never_forced(tmp_path):
    from markdownllm.sync import autopush_repo
    bare, clone_a = _seed_bare_pair(tmp_path, "a")
    clone_b = tmp_path / "b"
    _sync_git(tmp_path, "clone", "-q", str(bare), str(clone_b))
    # A advances the remote past B
    (clone_a / "a.txt").write_text("from-a\n", encoding="utf-8")
    _sync_git(clone_a, "commit", "-q", "-am", "a moves")
    _sync_git(clone_a, "push", "-q")
    # B commits without fetching — push must be rejected, remote must keep A's move
    (clone_b / "a.txt").write_text("from-b\n", encoding="utf-8")
    _sync_git(clone_b, "commit", "-q", "-am", "b diverges")
    res = autopush_repo(clone_b)
    assert res["state"] == "rejected"
    assert "decision" in res["detail"]
    log = _sync_git(tmp_path, "--git-dir", str(bare), "log", "--oneline")
    assert "a moves" in log.stdout and "b diverges" not in log.stdout


def test_autopush_cmd_always_exits_zero(tmp_path, capsys):
    from markdownllm.sync import cmd_autopush
    import argparse
    bare, clone_a = _seed_bare_pair(tmp_path, "a")
    clone_b = tmp_path / "b"
    _sync_git(tmp_path, "clone", "-q", str(bare), str(clone_b))
    (clone_a / "a.txt").write_text("from-a\n", encoding="utf-8")
    _sync_git(clone_a, "commit", "-q", "-am", "a moves")
    _sync_git(clone_a, "push", "-q")
    (clone_b / "a.txt").write_text("from-b\n", encoding="utf-8")
    _sync_git(clone_b, "commit", "-q", "-am", "b diverges")
    args = argparse.Namespace(path=str(clone_b), timeout=20)
    assert cmd_autopush(args) == 0  # a post-commit surface never fails the commit
    out = capsys.readouterr().out
    assert "REJECTED" in out




def test_estate_sync_rings_on_a_stalled_turn(tmp_path, capsys):
    # the-seat, the ring: a walked workspace that runs loops and holds an
    # open ticket unanswered past the window is attention, and rings with
    # --silence-exit the way a dead dispatcher does.
    import datetime as _dt
    import os
    import subprocess
    import yaml
    import mdllm
    src, clone = _seed_pair(tmp_path)
    write(clone, "things/_schema.yaml", yaml.safe_dump({
        "schema_version": 1, "domain": "d",
        "types": {"ticket": {"statuses": ["claude", "codex", "closed"],
                             "terminal_statuses": ["closed"]}}}, sort_keys=False))
    write(clone, "things/tickets/ticket-x.md", thing_text(
        "id: ticket-x\ntype: ticket\nstatus: codex\ncreated: 2026-10-01",
        "# Ticket\n\nwaiting.\n"))
    when = (_dt.datetime.now(_dt.timezone.utc) - _dt.timedelta(hours=3)).strftime(
        "%Y-%m-%dT%H:%M:%S+0000")
    env = {**os.environ, "GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when}
    subprocess.run(["git", "add", "-A"], cwd=clone, check=True)
    subprocess.run(["git", "commit", "-q", "-m", "ticket: x -> codex"], cwd=clone,
                   check=True, env=env)
    rc = mdllm.cmd_estate_sync(_ns(paths=[str(clone)], status=False, timeout=20))
    out = capsys.readouterr().out
    assert rc == 0 and "turn stalled: `ticket-x` awaiting `codex` for 3h" in out
    rc = mdllm.cmd_estate_sync(_ns(paths=[str(clone)], status=False, timeout=20,
                                   silence_exit=True))
    assert rc == 5                                        # the ring
    capsys.readouterr()
    rc = mdllm.cmd_estate_sync(_ns(paths=[str(clone)], status=True, timeout=20))
    assert "turn stalled" not in capsys.readouterr().out  # not in the debt view
