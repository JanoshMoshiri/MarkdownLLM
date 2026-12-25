"""Estate git sync — fetch + fast-forward across the machine axis.

Mechanises the `session-start:estate-sync` hard hook (orchestration.md) and
git-workflow.md -> The Machine Axis: orientation reads committed state, and in
a multi-machine estate committed state partly lives on the remote — so sync
runs BEFORE orientation, and `cmd_session_start` stays read-only.

Doctrine, by construction:
- **ff-only.** A fast-forward is transport of state already real elsewhere.
  Anything else is `divergence-is-an-unrouted-decision`: reported, never
  resolved. The sync walk itself never pushes, never merges, never resets —
  the push side is `autopush` below (post-commit hook), which is the same
  transport argument run in reverse and under the same doctrine: bounded,
  never forcing, divergence surfaced never resolved.
- **Bounded, degrading, never blocking.** GIT_TERMINAL_PROMPT=0 + per-repo
  timeout; offline/auth failure degrades to an advisory state and the session
  proceeds. A REQUIRED network call at session start is forbidden; this is a
  bounded attempt.
- **Discovery is legitimate here — estate-check's guardrail does not
  transfer.** estate-check refuses discovery because its objects are membrane
  reads and a registry would become a producer->consumer map. This walk's
  objects are repos and their own remotes: it reveals nothing `ls` doesn't
  and touches no membrane. Batching-never-an-index still binds: stdout-only,
  ephemeral, nothing persisted.
"""

from __future__ import annotations

import os
import re
import shutil
import time
from collections import Counter
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

import yaml

from .clone_depth import UNSHALLOW_REMEDY, clone_depth
from .dispatch_inbox import DIGEST_DATE_RE, DIGEST_GLOB, DIGEST_TYPE_RE
from .git_transport import git_command, redact
from .yaml_loader import load_yaml

DEFAULT_TIMEOUT = 20  # seconds per network call; a hook that can hang a session start is worse than none
ESTATE_GLOBAL_TIMEOUT = 75
# Startup has to leave time for local diagnostics and the digest even when
# every remote is slow. The standalone sync keeps its full network budget.
ESTATE_STARTUP_FETCH_TIMEOUT = 30


class SyncState(str, Enum):
    """Closed vocabulary for one repository's synchronization outcome."""

    SYNCED = "synced"
    UP_TO_DATE = "up-to-date"
    AHEAD = "ahead"
    DIVERGED = "diverged"
    DIRTY = "dirty"
    LOCAL_ONLY = "local-only"
    NO_UPSTREAM = "no-upstream"
    SHALLOW = "shallow"
    DETACHED = "detached"
    PINNED = "pinned"
    UNBORN = "unborn"
    IN_OPERATION = "in-operation"
    OFFLINE = "offline"
    AUTH_FAILED = "auth-failed"
    PERMISSION_DENIED = "permission-denied"
    FETCH_FAILED = "fetch-failed"
    PULL_FAILED = "pull-failed"
    BUDGET_EXHAUSTED = "budget-exhausted"

    def __str__(self) -> str:
        return self.value


@dataclass(frozen=True)
class SyncResult:
    """Immutable observation returned by :func:`sync_repo`."""

    repo: Path
    state: SyncState
    detail: str = ""
    moved: bool = False

    def __post_init__(self) -> None:
        if self.moved and self.state is not SyncState.SYNCED:
            raise ValueError("only a synced result may report repository movement")


_DEGRADED_SYNC_STATES = frozenset({
    SyncState.OFFLINE,
    SyncState.AUTH_FAILED,
    SyncState.PERMISSION_DENIED,
    SyncState.FETCH_FAILED,
    SyncState.BUDGET_EXHAUSTED,
})


def _git(repo: Path, *args: str, timeout: int = DEFAULT_TIMEOUT,
         token: str | None = None):
    """Run git non-interactively; None on timeout (caller treats as offline).

    ``_git`` remains the sync service's focused test seam.  Construction and
    credential handling belong to the neutral Git transport boundary.
    """
    return git_command(
        repo,
        *args,
        timeout=timeout,
        token=token,
        non_interactive=True,
    )


def discover_repos(root: Path) -> list[Path]:
    """Root repo + immediate children of domain/ and domains/ that are repos."""
    repos = []
    if (root / ".git").exists():
        repos.append(root)
    for holder in ("domain", "domains"):
        d = root / holder
        if d.is_dir():
            for child in sorted(d.iterdir()):
                if child.is_dir() and (child / ".git").exists():
                    repos.append(child)
    return repos


def _counts(repo: Path, ref: str = "@{upstream}") -> tuple[int, int] | None:
    """(ahead, behind) vs ``ref`` from cached tracking refs — no network."""
    r = _git(repo, "rev-list", "--left-right", "--count", f"HEAD...{ref}")
    if r is None or r.returncode != 0:
        return None
    try:
        a, b = r.stdout.split()
        return int(a), int(b)
    except ValueError:
        return None


def _same_name_tracking_ref(repo: Path) -> str | None:
    """The one remote-tracking ref named like the current branch, if exactly one.

    Harness-created branches arrive with no upstream configured even when the
    remote carries a branch of the same name (Claude Code cloud sessions,
    2026-09-24: `claude/<session>` checked out, `origin/claude/<session>`
    fetched, no `branch.*.merge`). Reporting `no-upstream` there made the sync
    walk a no-op in exactly the environment it exists for. Comparing against
    that ref — read-only, no config written — is the honest reading; two
    remotes carrying the name is ambiguous and stays `no-upstream`.
    """
    branch = _git(repo, "symbolic-ref", "-q", "--short", "HEAD")
    if branch is None or branch.returncode != 0 or not branch.stdout.strip():
        return None
    name = branch.stdout.strip()
    remotes = _git(repo, "remote")
    if remotes is None or remotes.returncode != 0:
        return None
    found = []
    for remote in remotes.stdout.split():
        ref = f"refs/remotes/{remote}/{name}"
        r = _git(repo, "rev-parse", "--verify", "-q", ref)
        if r is not None and r.returncode == 0:
            found.append(f"{remote}/{name}")
    return found[0] if len(found) == 1 else None


def _classify_fetch_failure(stderr: str) -> str:
    """Name the cause only where the evidence names it. The else branch used
    to return `offline` — a definite cause for a failure it never diagnosed —
    which read a proxy's 403 as a network outage (`a-403-is-not-an-outage`,
    QMS porch 2026-08-06; the null-result primitive: never return the shape
    of an answer to a question you could not answer). An undiagnosed failure
    now says so, and carries its evidence in the detail at the call sites."""
    s = stderr.lower()
    if ("could not resolve host" in s or "connection refused" in s
            or "failed to connect" in s or "could not connect to server" in s
            or "timed out" in s or "network is unreachable" in s
            or "no route to host" in s):
        return "offline"
    if ("terminal prompts disabled" in s or "authentication" in s
            or "permission denied (publickey)" in s
            or "403" in s or "401" in s):
        return "auth-failed"
    if "permission denied" in s or "access is denied" in s:
        return "permission-denied"
    return "fetch-failed"


def _is_not_found(stderr: str) -> bool:
    s = (stderr or "").lower()
    return "repository not found" in s or "returned error: 404" in s


def _https_host(url: str) -> str | None:
    m = re.match(r"^https://(?:[^@/]+@)?([^/:]+)", (url or "").strip(), re.I)
    return m.group(1).lower() if m else None


def _gh_hosts_file() -> Path:
    """gh's hosts.yml, located the way gh locates its config directory."""
    if os.environ.get("GH_CONFIG_DIR"):
        return Path(os.environ["GH_CONFIG_DIR"]) / "hosts.yml"
    if os.name == "nt" and os.environ.get("APPDATA"):
        return Path(os.environ["APPDATA"]) / "GitHub CLI" / "hosts.yml"
    if os.environ.get("XDG_CONFIG_HOME"):
        return Path(os.environ["XDG_CONFIG_HOME"]) / "gh" / "hosts.yml"
    return Path.home() / ".config" / "gh" / "hosts.yml"


def _gh_accounts(host: str) -> tuple[str | None, list[str]] | None:
    """(active login, other logins) for ``host`` from gh's own config file.

    Offline and bounded by construction: one local file read, no subprocess,
    no network (`gh auth status` validates tokens against the API and can
    hang on exactly the machine that is failing). Only the login keys are
    read — token fields are never touched or returned. ``None`` when gh is
    not installed or its config does not name ``host``.
    """
    if shutil.which("gh") is None:
        return None
    try:
        data = yaml.safe_load(_gh_hosts_file().read_text(encoding="utf-8"))
    except (OSError, UnicodeError, yaml.YAMLError):
        return None
    entry = data.get(host) if isinstance(data, dict) else None
    if not isinstance(entry, dict):
        return None
    active = entry.get("user") if isinstance(entry.get("user"), str) else None
    users = entry.get("users")
    names = [str(k) for k in users] if isinstance(users, dict) else []
    return active, [n for n in names if n != active]


def _not_visible_detail(repo: Path, remote: str | None,
                        stderr: str) -> str | None:
    """Diagnose GitHub's "Repository not found" on an https remote.

    The host answered, so it is reachable; for a private repository GitHub
    gives the same words for "does not exist" and "the presented account
    cannot see it" (`a-remote-fetched-before-and-not-found-now-is-a-
    credential-change`). On a machine with more than one account the second
    reading is the common one, and the hint names the switch. It never
    switches: choosing an account is the operator's act. SSH remotes and
    other hosts stay undiagnosed — the key, not the gh account, decides there.
    """
    if not remote or not _is_not_found(stderr):
        return None
    url = _git(repo, "remote", "get-url", remote)
    if url is None or url.returncode != 0:
        return None
    host = _https_host(url.stdout)
    accounts = _gh_accounts(host) if host else None
    if host is None or (host != "github.com" and accounts is None):
        return None
    seen = _git(repo, "for-each-ref", "--count=1", "--format=%(refname)",
                f"refs/remotes/{remote}/")
    before = ("; this clone has fetched it before"
              if seen is not None and seen.returncode == 0
              and seen.stdout.strip() else "")
    why = ('(GitHub answers "Repository not found" for a private repo the '
           f'active account cannot see{before})')
    if accounts is None or accounts[0] is None:
        return (f"not visible to the signed-in account {why} — switch "
                "account (e.g. `gh auth switch`) and retry")
    active, others = accounts
    if others:
        tries = " or ".join(f"`gh auth switch --user {o}`" for o in others)
        hint = f"try {tries}, then retry"
    else:
        hint = ("no other gh account is signed in — `gh auth login` with the "
                "account that can see it, then retry")
    return f"not visible to the signed-in account `{active}` {why} — {hint}"


def _fetch_remote(remotes_stdout: str) -> str | None:
    names = remotes_stdout.split()
    if not names:
        return None
    return "origin" if "origin" in names else names[0]


def _first_stderr_line(stderr: str, token: str | None = None) -> str:
    for line in (stderr or "").splitlines():
        if line.strip():
            return redact(line.strip(), token)[:120]
    return "no stderr"


def sync_repo(repo: Path, fetch: bool = True, timeout: int = DEFAULT_TIMEOUT,
              deadline: float | None = None,
              token: str | None = None) -> SyncResult:
    """Return one immutable, typed repository synchronization observation.

    ``token`` is optional command-scoped authentication. Callers serving
    ephemeral containers may pass the token they already hold; local callers
    leave it ``None`` and use ambient Git authentication.

    States: synced / up-to-date / ahead / diverged / dirty / local-only /
    no-upstream / detached / unborn / in-operation / offline / auth-failed /
    permission-denied / fetch-failed / pull-failed / budget-exhausted. Only
    'synced' moves the tree; everything else reports.
    """
    state = SyncState.UP_TO_DATE
    detail = ""
    moved = False

    def result() -> SyncResult:
        return SyncResult(repo=repo, state=state, detail=detail, moved=moved)

    remotes = _git(repo, "remote")
    if remotes is None or remotes.returncode != 0:
        # `git remote` failing to run is not evidence of "no remote
        # configured": rendering it LOCAL_ONLY diagnosed a broken or
        # timed-out environment as a deliberately unpublished repo — the
        # same empty value for two different questions
        # (substrate-totality-residue sibling).
        state = SyncState.FETCH_FAILED
        detail = "`git remote` could not run — remote configuration unknown"
        return result()
    if not remotes.stdout.strip():
        state = SyncState.LOCAL_ONLY
        return result()

    gitdir_r = _git(repo, "rev-parse", "--git-dir")
    gitdir = repo / (gitdir_r.stdout.strip() if gitdir_r and gitdir_r.returncode == 0 else ".git")
    if any((gitdir / f).exists() for f in ("MERGE_HEAD", "rebase-merge", "rebase-apply")):
        state = SyncState.IN_OPERATION
        detail = "merge/rebase in progress — skipped"
        return result()

    if (r := _git(repo, "rev-parse", "--verify", "-q", "HEAD")) is None or r.returncode != 0:
        state = SyncState.UNBORN
        return result()
    restraint = _git(repo, "config", "--local", "--get", "mdllm.sync")
    # A host-owned task checkout is not a branch follower. Fetch its history,
    # but never replace the host's selection with a newer upstream commit.
    preserve_head = restraint is not None and restraint.returncode != 1
    if ((r := _git(repo, "symbolic-ref", "-q", "--short", "HEAD")) is None or r.returncode != 0) and not preserve_head:
        state = SyncState.DETACHED
        detail = "detached HEAD — skipped"
        return result()

    if fetch:
        remaining = ((deadline - time.monotonic())
                     if deadline is not None else float(timeout))
        if remaining <= 0:
            f = None
            state = SyncState.BUDGET_EXHAUSTED
            detail = ("global estate deadline exhausted before fetch "
                      "— orienting from last-fetched state")
        else:
            f = _git(repo, "fetch", "--quiet",
                     timeout=min(float(timeout), remaining), token=token)
        if f is None and state is not SyncState.BUDGET_EXHAUSTED:
            if deadline is not None and time.monotonic() >= deadline:
                state = SyncState.BUDGET_EXHAUSTED
                detail = ("global estate deadline exhausted during "
                          "fetch — orienting from last-fetched state")
            else:
                state = SyncState.OFFLINE
                detail = ("fetch timed out — orienting from "
                          "last-fetched state")
        elif f is not None and f.returncode != 0:
            state = SyncState(_classify_fetch_failure(f.stderr))
            detail = "orienting from last-fetched state"
            if state is SyncState.FETCH_FAILED:
                named = _not_visible_detail(
                    repo, _fetch_remote(remotes.stdout), f.stderr)
                detail = (
                    f"{named}; orienting from last-fetched state" if named
                    else f"undiagnosed ({_first_stderr_line(f.stderr, token)}) — "
                    "orienting from last-fetched state")
            elif state is SyncState.PERMISSION_DENIED:
                detail = (
                    "permission denied "
                    f"({_first_stderr_line(f.stderr, token)}) — "
                    "orienting from last-fetched state")

    # History completeness before any comparison: a shallow clone answers
    # every later git read from a truncated stream (clone_depth.py). Completing
    # it is a fetch of state already real on the remote — the same transport
    # argument as a fast-forward — so the walk heals it when it can and says
    # so loudly when it cannot.
    history_note = ""
    unhealed_shallow = False
    depth = clone_depth(repo)
    if depth.truncated:
        remaining = ((deadline - time.monotonic())
                     if deadline is not None else float(timeout))
        if fetch and state not in _DEGRADED_SYNC_STATES and remaining > 0:
            u = _git(repo, "fetch", "--unshallow", "--quiet",
                     timeout=min(float(timeout), remaining), token=token)
            if u is not None and u.returncode == 0:
                history_note = "history completed — the clone was shallow"
            else:
                why = ("timed out" if u is None
                       else _first_stderr_line(u.stderr, token))
                unhealed_shallow = True
                history_note = (f"clone is SHALLOW, {depth.horizon()} — "
                                f"unshallow failed ({why}); run "
                                f"{UNSHALLOW_REMEDY}")
        else:
            unhealed_shallow = True
            history_note = (f"clone is SHALLOW, {depth.horizon()} — run "
                            f"{UNSHALLOW_REMEDY}")

    def with_history(res: SyncResult) -> SyncResult:
        if not history_note:
            return res
        new_state = res.state
        if unhealed_shallow and new_state in (SyncState.UP_TO_DATE, SyncState.PINNED,
                                              SyncState.AHEAD):
            new_state = SyncState.SHALLOW
        joined = "; ".join(x for x in (res.detail, history_note) if x)
        return SyncResult(repo=res.repo, state=new_state, detail=joined,
                          moved=res.moved)

    upstream_ref = "@{upstream}"
    tracking_note = ""
    counts = _counts(repo)
    if counts is None and state not in _DEGRADED_SYNC_STATES:
        fallback = _same_name_tracking_ref(repo)
        if fallback is not None:
            counts = _counts(repo, fallback)
            if counts is not None:
                upstream_ref = fallback
                tracking_note = (f"no upstream configured — compared with "
                                 f"`{fallback}`")
    if counts is None:
        if state in _DEGRADED_SYNC_STATES:
            return with_history(result())
        state = SyncState.NO_UPSTREAM
        return with_history(result())
    ahead, behind = counts
    cached = " (cached)" if state in _DEGRADED_SYNC_STATES else ""
    degraded = state if cached else None

    dirty = _git(repo, "status", "--porcelain")
    is_dirty = bool(dirty and dirty.stdout.strip())

    if preserve_head:
        if not degraded:
            state = SyncState.PINNED
        detail = (f"clone-local mdllm.sync restraint: HEAD preserved; "
                  f"+{ahead} local / +{behind} remote{cached}" +
                  ("; working tree not clean" if is_dirty else ""))
        return with_history(result())
    if ahead and behind:
        state = SyncState.DIVERGED
        detail = (f"+{ahead} local / +{behind} remote{cached} — "
                  "a decision is owed, not a merge")
    elif behind:
        if is_dirty:
            state = SyncState.DIRTY
            detail = (f"+{behind} remote{cached} — pull skipped, "
                      "working tree not clean")
        elif degraded:
            reason = ("global estate deadline exhausted"
                      if degraded is SyncState.BUDGET_EXHAUSTED
                      else "fetch failed")
            detail = (f"+{behind} remote (cached) — pull skipped, "
                      f"{reason}")
        else:
            remaining = ((deadline - time.monotonic())
                         if deadline is not None else float(timeout))
            if remaining <= 0:
                p = None
                state = SyncState.BUDGET_EXHAUSTED
                detail = (f"+{behind} remote (cached) — pull skipped, "
                          "global estate deadline exhausted")
            else:
                if upstream_ref == "@{upstream}":
                    p = _git(repo, "pull", "--ff-only", "--quiet",
                             timeout=min(float(timeout), remaining),
                             token=token)
                else:
                    # Already fetched above; ff-only against the same-name
                    # ref is the identical transport without config.
                    p = _git(repo, "merge", "--ff-only", "--quiet",
                             upstream_ref,
                             timeout=min(float(timeout), remaining))
            if p is not None and p.returncode == 0:
                state = SyncState.SYNCED
                detail = f"+{behind}"
                moved = True
            elif state is not SyncState.BUDGET_EXHAUSTED:
                state = SyncState.PULL_FAILED
                err = ((p.stderr.strip().splitlines() or ["?"])[-1]
                       if p else "timeout")
                detail = redact(err, token)
    elif ahead:
        if not degraded:
            state = SyncState.AHEAD
        detail = f"+{ahead} (unpushed){cached}"
    elif is_dirty:
        # Up to date with the remote but uncommitted work in the tree — not
        # sync's problem to fix, but worth a word at session start.
        if not degraded:
            state = SyncState.DIRTY
        detail = f"working tree not clean{cached}"
    if tracking_note:
        detail = "; ".join(x for x in (detail, tracking_note) if x)
    return with_history(result())


class PublicationPolicyState(str, Enum):
    """Why the post-commit publication leg is enabled or disabled."""

    LITERAL_TRUE = "literal-true"
    LITERAL_FALSE = "literal-false"
    ABSENT = "absent"
    MALFORMED = "malformed"
    UNREADABLE = "unreadable"
    LOCAL_RESTRAINT = "local-restraint"


@dataclass(frozen=True)
class PublicationPolicy:
    """One typed, inspectable reading of ``AGENTS.md`` publication authority."""

    enabled: bool
    state: PublicationPolicyState
    reason: str


def publication_policy(repo: Path) -> PublicationPolicy:
    """Read the fail-closed publication authority and preserve its reason.

    Only the YAML boolean ``true`` at ``git.autopush``, with no clone-local
    restraint, enables a send. The
    distinction between false, absent, malformed, and unreadable is retained
    for diagnostics; collapsing all four to ``False`` made a safe refusal
    operationally opaque.
    """
    # Definition diagnostics also operate on uninitialised domain directories.
    # There is no clone-local policy there, and querying Git would either fail
    # or accidentally read a containing repository's unrelated restraint.
    if (repo / ".git").exists():
        restraint = _git(repo, "config", "--local", "--get", "mdllm.publication")
        if restraint is None or restraint.returncode not in (0, 1):
            return PublicationPolicy(False, PublicationPolicyState.UNREADABLE,
                                     "clone-local publication restraint could not be read")
        if restraint.returncode == 0:
            value = restraint.stdout.strip()
            return PublicationPolicy(
                False, (PublicationPolicyState.LOCAL_RESTRAINT if value in {"pr", "manual"}
                        else PublicationPolicyState.MALFORMED),
                ("clone-local mdllm.publication=pr: use the host's PR workflow"
                 if value == "pr" else "clone-local mdllm.publication=manual: publication requires a separate human instruction"
                 if value == "manual" else "unknown clone-local mdllm.publication value; publication disabled"))
    agents = repo / "AGENTS.md"
    if not agents.is_file():
        return PublicationPolicy(
            False, PublicationPolicyState.ABSENT,
            "AGENTS.md is absent; no publication authority was declared")
    try:
        text = agents.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        return PublicationPolicy(
            False, PublicationPolicyState.UNREADABLE,
            f"AGENTS.md cannot be read as UTF-8 ({exc})")

    if not text.startswith("---"):
        return PublicationPolicy(
            False, PublicationPolicyState.ABSENT,
            "AGENTS.md has no YAML frontmatter; git.autopush is absent")
    m = re.match(r"^---\s*\r?\n(.*?)\r?\n---(?:\s*\r?\n|\s*$)", text, re.S)
    if not m:
        return PublicationPolicy(
            False, PublicationPolicyState.MALFORMED,
            "AGENTS.md opens YAML frontmatter but does not close it cleanly")
    try:
        fm = load_yaml(m.group(1), source=agents) or {}
    except yaml.YAMLError as exc:
        return PublicationPolicy(
            False, PublicationPolicyState.MALFORMED,
            f"AGENTS.md frontmatter is invalid YAML ({exc})")
    if not isinstance(fm, dict):
        return PublicationPolicy(
            False, PublicationPolicyState.MALFORMED,
            "AGENTS.md frontmatter must be a YAML mapping")
    if "git" not in fm:
        return PublicationPolicy(
            False, PublicationPolicyState.ABSENT,
            "AGENTS.md has no git mapping; git.autopush is absent")
    git_cfg = fm.get("git")
    if not isinstance(git_cfg, dict):
        return PublicationPolicy(
            False, PublicationPolicyState.MALFORMED,
            "AGENTS.md git must be a YAML mapping")
    if "autopush" not in git_cfg:
        return PublicationPolicy(
            False, PublicationPolicyState.ABSENT,
            "AGENTS.md git.autopush is absent")
    value = git_cfg.get("autopush")
    if value is True:
        return PublicationPolicy(
            True, PublicationPolicyState.LITERAL_TRUE,
            "AGENTS.md git.autopush is the YAML boolean true")
    if value is False:
        return PublicationPolicy(
            False, PublicationPolicyState.LITERAL_FALSE,
            "AGENTS.md git.autopush is the YAML boolean false")
    return PublicationPolicy(
        False, PublicationPolicyState.MALFORMED,
        "AGENTS.md git.autopush must be the YAML boolean true or false "
        f"(got {type(value).__name__})")


def _autopush_enabled(repo: Path) -> bool:
    """Compatibility query; new diagnostics consume ``publication_policy``."""
    return publication_policy(repo).enabled


def autopush_repo(repo: Path, timeout: int = DEFAULT_TIMEOUT) -> dict:
    """The post-commit publication leg: push the current branch to its
    upstream — transport of already-committed, floor-validated state.

    States: off / held / local-only / detached / unborn / no-upstream / published /
    rejected / offline / auth-failed. Never forces (structurally: --force is
    not in this function's vocabulary), never blocks (the caller exits 0
    regardless), never resolves a rejection — a rejected push is DIVERGED on
    the push side, an unrouted decision the operator routes."""
    out = {"repo": repo, "state": "published", "detail": ""}
    policy = publication_policy(repo)
    if not policy.enabled:
        out["state"] = "off"
        out["detail"] = policy.reason
        return out
    remotes = _git(repo, "remote")
    if remotes is None or remotes.returncode != 0:
        # Same distinction as sync_repo: a failed `git remote` is an unknown
        # publication surface, not a deliberately unpublished repo.
        out["state"] = "failed"
        out["detail"] = "`git remote` could not run — remote configuration unknown"
        return out
    if not remotes.stdout.strip():
        out["state"] = "local-only"  # legitimate standing state; estate-sync reports it
        return out
    if (r := _git(repo, "rev-parse", "--verify", "-q", "HEAD")) is None or r.returncode != 0:
        out["state"] = "unborn"
        return out
    br = _git(repo, "symbolic-ref", "-q", "--short", "HEAD")
    if br is None or br.returncode != 0:
        out["state"] = "detached"
        return out
    branch = br.stdout.strip()
    cloud_branch = _git(repo, "config", "--local", "--get", "mdllm.cloud.branch")
    if cloud_branch is None or cloud_branch.returncode not in (0, 1):
        out["state"] = "failed"
        out["detail"] = "clone-local cloud branch restraint could not be read"
        return out
    if cloud_branch.returncode == 0 and branch != cloud_branch.stdout.strip():
        out["state"] = "wrong-branch"
        out["detail"] = (f"checked out on {branch!r}; cloud manifest permits "
                         f"automatic publication only from {cloud_branch.stdout.strip()!r}")
        return out
    upstream = _git(repo, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{upstream}")
    if upstream is None or upstream.returncode != 0:
        out["state"] = "no-upstream"
        out["detail"] = (f"branch `{branch}` has no upstream — set one "
                         f"(`git push -u origin {branch}`) or declare `git: autopush: false`")
        return out
    # Never delegate publication scope to ambient ``push.default``.  In
    # particular, ``matching`` would publish every matching local branch even
    # though this post-commit hook was authorized by one current commit.  Pin
    # the configured upstream as an exact remote + destination refspec.
    remote = _git(repo, "config", "--get", f"branch.{branch}.remote")
    merge = _git(repo, "config", "--get", f"branch.{branch}.merge")
    if (remote is None or remote.returncode != 0 or not remote.stdout.strip()
            or merge is None or merge.returncode != 0
            or not merge.stdout.strip().startswith("refs/heads/")):
        out["state"] = "no-upstream"
        out["detail"] = (f"branch `{branch}` has no unambiguous branch upstream; "
                         "publication was not attempted")
        return out
    remote_name = remote.stdout.strip()
    merge_ref = merge.stdout.strip()
    from .public_tests import DECLARATION, declared_workflow
    from .git_transport import resolve_default_branch
    workflow, problem = declared_workflow(repo, "HEAD", "@{upstream}")
    default, _ = resolve_default_branch(repo)
    if (workflow or problem) and (default is None
                                  or merge_ref == f"refs/heads/{default}"):
        # Standing authority to send is not evidence that the tests passed.
        out["state"] = "held"
        out["detail"] = (problem or f"git.{DECLARATION} is declared: "
                         "`mdllm publish` sends the default branch once its "
                         "public tests pass")
        return out
    p = _git(repo, "push", "--porcelain", "--", remote_name,
             f"HEAD:{merge_ref}", timeout=timeout)
    if p is None:
        out["state"] = "offline"
        out["detail"] = "push timed out — commit stands as publication debt (`mdllm estate-sync --status`)"
        return out
    if p.returncode == 0:
        out["detail"] = f"{branch} -> {remote_name}/{merge_ref.removeprefix('refs/heads/')}"
        return out
    stderr = p.stderr.lower() + p.stdout.lower()
    if "non-fast-forward" in stderr or "rejected" in stderr or "fetch first" in stderr:
        out["state"] = "rejected"
        out["detail"] = ("remote moved — DIVERGED on the push side: a decision is owed, "
                         "not a merge. Commit stands as publication debt; never forced.")
    else:
        out["state"] = _classify_fetch_failure(p.stderr)
        out["detail"] = "could not publish — commit stands as publication debt (`mdllm estate-sync --status`)"
        if out["state"] == "fetch-failed":
            named = _not_visible_detail(repo, remote_name, p.stderr)
            out["detail"] = (
                f"{named}; commit stands as publication debt "
                "(`mdllm estate-sync --status`)" if named
                else f"undiagnosed ({_first_stderr_line(p.stderr)}) — "
                "commit stands as publication debt (`mdllm estate-sync --status`)")
    return out


def cmd_autopush(args) -> int:
    """Hook entry: one advisory line at most, exit 0 always — a post-commit
    surface must never fail the commit it follows."""
    repo = Path(args.path).resolve()
    res = autopush_repo(repo, timeout=args.timeout)
    state = res["state"]
    if state in ("off", "local-only", "unborn", "detached"):
        return 0  # silent: opted out or nothing to transport; estate-sync owns the standing report
    if state == "published":
        print(f"autopush: published {res['detail']}")
    else:
        print(f"autopush: {state.upper()} — {res['detail']}")
    return 0


_LABEL = {
    SyncState.SYNCED: "synced",
    SyncState.UP_TO_DATE: "up-to-date",
    SyncState.AHEAD: "ahead",
    SyncState.DIVERGED: "DIVERGED",
    SyncState.DIRTY: "dirty",
    SyncState.LOCAL_ONLY: "local-only",
    SyncState.NO_UPSTREAM: "no-upstream",
    SyncState.SHALLOW: "SHALLOW",
    SyncState.DETACHED: "detached",
    SyncState.PINNED: "pinned",
    SyncState.UNBORN: "unborn",
    SyncState.IN_OPERATION: "in-operation",
    SyncState.OFFLINE: "offline",
    SyncState.AUTH_FAILED: "auth-failed",
    SyncState.PERMISSION_DENIED: "permission-denied",
    SyncState.PULL_FAILED: "pull-failed",
    SyncState.FETCH_FAILED: "fetch-failed",
    SyncState.BUDGET_EXHAUSTED: "budget-exhausted",
}

# The states that ask nothing of the reader. A synced repo MOVED (the moved
# note names it), an ahead repo is publication debt, and everything else is
# a failure or a decision — all attention.
_QUIET_STATES = frozenset({
    SyncState.UP_TO_DATE, SyncState.LOCAL_ONLY, SyncState.PINNED})




def _digest_dates(repo: Path) -> list:
    """`created` dates of every `type: dispatch-digest` thing in the repo —
    read from the frontmatter of files whose NAME says digest, so a session
    start pays for a handful of reads, never a corpus walk."""
    import datetime as _dt
    dates = []
    for path in repo.glob(DIGEST_GLOB):
        try:
            head = path.read_text(encoding="utf-8", errors="replace")[:4000]
        except OSError:
            continue
        if not head.startswith("---"):
            continue
        front = head.split("\n---", 1)[0]
        is_digest = created = None
        for line in front.splitlines():
            if DIGEST_TYPE_RE.match(line):
                is_digest = True
            m = DIGEST_DATE_RE.match(line)
            if m:
                created = m.group(1)
        if is_digest and created:
            try:
                dates.append(_dt.date.fromisoformat(created))
            except ValueError:
                continue
    return sorted(dates)


def _estate_roots_for_digests(root: Path, repos: list) -> list:
    """The clones whose digests the silence read may see. From the framework
    root that is the walked estate; from inside a workspace it is the
    workspace's framework root's estate, found through `framework_root` in
    its entry file — a filesystem fact about this machine, the same read
    `estate-check` makes, never a registry."""
    if len(repos) > 1 or not (root / "AGENTS.md").is_file():
        return list(repos)
    try:
        text = (root / "AGENTS.md").read_text(encoding="utf-8", errors="replace")[:4000]
    except OSError:
        return list(repos)
    m = re.search(r"(?m)^framework_root:\s*['\"]?([^'\"\n]+)", text)
    if not m:
        return list(repos)
    fw = (root / m.group(1).strip()).resolve()
    if not (fw / ".markdownllm").is_file():
        return list(repos)
    return discover_repos(fw) or list(repos)


def dispatch_silence(repos: list, today=None) -> dict | None:
    """The newest dispatch digest across `repos`, judged against the cadence
    the digests themselves show (the-record-holds-unattended Phase 2a).

    Returns None when no clone holds a digest — an estate with no dispatcher
    has nothing to be silent about, and a line that is always there is a line
    the operator learns to skip. Otherwise a dict with `repo`, `last`, `age`
    (days), `cadence` (the median gap between the last digests, at least one
    day) and `silent` — true when the age exceeds twice the cadence, which is
    the grace a daily tick gets before its silence is a report. The dead-man
    on `closed-loop-operating-state` asks the same question as a dated chase
    read at the root; this read asks it at every session start in every
    clone, so silence is distinguishable from death within a day or two of
    it beginning, not when someone next opens the root.
    """
    import datetime as _dt
    import statistics
    today = today or _dt.date.today()
    newest = None
    for repo in repos:
        dates = _digest_dates(repo)
        if not dates:
            continue
        if newest is None or dates[-1] > newest[1][-1]:
            newest = (repo, dates)
    if newest is None:
        return None
    repo, dates = newest
    recent = dates[-6:]
    gaps = [(b - a).days for a, b in zip(recent, recent[1:]) if (b - a).days > 0]
    cadence = max(1, int(statistics.median(gaps))) if gaps else 1
    age = (today - dates[-1]).days
    return {"repo": repo.name, "last": dates[-1].isoformat(), "age": age,
            "cadence": cadence, "silent": age > 2 * cadence}


def dispatch_silence_line(info: dict | None, launch: dict | None = None) -> str | None:
    """The attention line, or None when there is nothing to say.

    `launch` is the second source the line owed (closed-loop-operating-state,
    Phase 4): the last launch's outcome as `dispatch_inbox.launch_outcome`
    reads it from this clone's local dispatch directory. With it, a tick that
    is failing at launch no longer reads as a tick that is dead."""
    if not info or not info["silent"]:
        return None
    line = (f"- dispatch: silent — last digest {info['age']}d ago "
            f"(`{info['repo']}`, {info['last']}; cadence observed {info['cadence']}d). "
            f"Silence is not health: the tick is dead, deregistered, or filing "
            f"elsewhere (closed-loop-operating-state -> dead-man)")
    if launch:
        line += f". Last launch in this clone {launch['stamp']}: {launch['text']}"
    return line


def _counts_line(results) -> str:
    """One line that still answers when the per-repo lines below it have
    given way: how many repos stand in each state, busiest state first."""
    counts = Counter(_LABEL[res.state] for res in results)
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return (f"{len(results)} repo(s): "
            + " · ".join(f"{n} {label}" for label, n in ranked)
            + " — attention first, quiet last")


def cmd_estate_sync(args) -> int:
    root = Path(args.paths[0] if args.paths else ".").resolve()
    if args.paths and len(args.paths) > 1:
        repos = [Path(p).resolve() for p in args.paths]
    else:
        repos = discover_repos(root)
    if not repos:
        print(f"estate-sync: no git repos under {root}")
        return 0

    status_only = getattr(args, "status", False)
    require_fresh = getattr(args, "require_fresh", False)
    fetch = not status_only
    title = "Publication Debt" if status_only else "Estate Sync"
    heading = f"## {title} — {root.name} ({len(repos)} repo(s))"
    # The runner channel — a hook's bounded startup context, marked by
    # MDLLM_LIFECYCLE_CHANNEL (lifecycle_runner.py). There the report is
    # one step of a budget the digest takes first, and the runner cuts a
    # step on whole trailing sections; so the channel form is ORDERED FOR
    # THAT CUT: heading and a counts line as one section, the attention
    # lines next, the quiet lines last. A manual run keeps the repo-order
    # list a human scans. Same lines, same vocabulary; only the order and
    # the counts line differ.
    runner_channel = (bool(os.environ.get("MDLLM_LIFECYCLE_CHANNEL"))
                      and not status_only)
    if not runner_channel:
        print(heading + "\n")
    fetch_budget = (ESTATE_STARTUP_FETCH_TIMEOUT if runner_channel
                    else ESTATE_GLOBAL_TIMEOUT)
    deadline = (time.monotonic() + fetch_budget) if fetch else None
    # Concurrent per-repo observation: each sync_repo is independent (its own
    # working directory, its own subprocesses, no shared mutable state) and
    # the wall time of a serial walk is the SUM of every repo's network round
    # trip — 14 repos took ~21s serially where the slowest single fetch is
    # ~2s. Results keep the repos' order; the shared deadline still bounds
    # the whole walk.
    from concurrent.futures import ThreadPoolExecutor
    workers = min(8, max(1, len(repos)))
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(
            lambda r: sync_repo(r, fetch=fetch, timeout=args.timeout,
                                deadline=deadline), repos))
    debt = 0
    attention: list[str] = []
    quiet: list[str] = []
    # The silence read: one line, only when the newest dispatch digest on
    # this machine is older than the cadence the digests show, in every
    # clone's session start — the-record-holds-unattended Phase 2a.
    silence = None
    if not status_only:
        silence = dispatch_silence(_estate_roots_for_digests(root, repos))
        launch = None
        if silence and silence["silent"]:
            try:
                from .dispatch_inbox import inbox_dir, launch_outcome
                launch = launch_outcome(inbox_dir(root))
            except Exception:
                launch = None
        sline = dispatch_silence_line(silence, launch)
        if sline:
            attention.append(sline)
            if not runner_channel:
                print(sline)
    # The stall ring (the-seat, the ring): in every walked workspace that
    # runs loops, a turn unpublished or an open ticket unanswered past the
    # window is attention, and with --silence-exit it rings like silence.
    # A workspace with no ticket type has no turns to stall; it costs no read.
    stalls: list[str] = []
    if not status_only:
        from .seat import declares_tickets, stall_lines, turn_stalls
        for repo in repos:
            if not declares_tickets(repo):
                continue
            info = turn_stalls(repo)
            if not info["stalled"]:
                continue
            for ln in stall_lines(info):
                stalls.append(f"- `{repo.name}`: {ln[2:]}")
        for ln in stalls:
            attention.append(ln)
            if not runner_channel:
                print(ln)
    for res in results:
        name = res.repo.name
        label = _LABEL[res.state]
        line = f"- `{name}`: {label}"
        if res.detail:
            line += (f" ({res.detail})" if res.state is SyncState.SYNCED
                     else f" — {res.detail}")
        if status_only and res.state not in {
                SyncState.AHEAD, SyncState.DIVERGED, SyncState.DIRTY}:
            continue  # debt view: only what the estate cannot see yet
        if runner_channel:
            (quiet if res.state in _QUIET_STATES else attention).append(line)
            continue
        print(line)
        if status_only:
            debt += 1
    if runner_channel:
        print(heading)
        print(_counts_line(results))
        if attention:
            print()
            print("\n".join(attention))
    if status_only:
        if debt == 0:
            print("- nothing unpublished — the estate sees everything committed here")
        print("\nAutopush is fail-closed: only an explicit `git: autopush: true` "
              "publishes after commit. Where it is false, absent, or malformed, "
              "publication stays yours: review `git log`, then push per repo "
              "when satisfied.")
        return 0

    if require_fresh:
        fresh_states = {
            SyncState.SYNCED,
            SyncState.UP_TO_DATE,
            SyncState.AHEAD,
            SyncState.LOCAL_ONLY,
            SyncState.PINNED,
        }
        incomplete = [res for res in results
                      if res.state not in fresh_states]
        if incomplete:
            summary = ", ".join(
                f"{res.repo.name}={_LABEL[res.state]}"
                for res in incomplete)
            print(f"\nFresh sync incomplete: {summary}.")
            print("Cached or unresolved state is not fresh state. In a "
                  "network-restricted harness task, rerun this exact command "
                  "with one-command network/filesystem approval.")
            return 1

    moved = [res.repo for res in results if res.moved]
    diverged = [res.repo.name for res in results
                if res.state is SyncState.DIVERGED]
    if moved:
        roots = " ".join(str(m) for m in moved)
        print(f"\n{len(moved)} repo(s) moved — consider `mdllm estate-check {roots}` "
              f"to re-check the membrane (pulled source commits can flip imports stale/diverged).")
    if diverged:
        print(f"\nDIVERGED: {', '.join(diverged)} — route each as a decision "
              f"(git-workflow.md -> The Machine Axis); never auto-merge.")
    if runner_channel and quiet:
        print()
        print("\n".join(quiet))
    print("\nThis is a batch of per-repo reads — ephemeral, never an index. Sync before orienting.")
    if getattr(args, "silence_exit", False) and (
            (silence and silence["silent"]) or stalls):
        # The ring (Phase 2b, and the-seat's stall ring): a scheduled task
        # or watch wrapper that runs this with --silence-exit can wake the
        # operator on the code alone — for a dead dispatcher or a stalled turn.
        return 5
    return 0
