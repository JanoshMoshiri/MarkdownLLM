"""Jobs the scheduled run performs beside its dispatch launch (`mdllm dispatch-jobs`).

The tick (`tools/dispatch/tick.ps1`) launches one dispatch session over its
scope. Two things it did not do, and this module does, both reporting through
the one return path (`dispatch_inbox.write_result`):

**The preflight** (``--preflight``, before the launch). A repository with an
uncommitted change, or diverged from its upstream, is skipped by the dispatch
run (templates/prompts/dispatch-loop.md, step 2) — rightly: another session
may be live in it. Until 2026-12-21 the skip was said only in the run's own
log, which nothing reads back, so a workspace whose session staged its
end-of-session commit and stopped was skipped day after day with nobody told.
The preflight reads each repository in scope with git, mechanically, and
writes a ``skipped-repo`` result naming the repository and why. Tomorrow's
result replaces today's for the same repository, and the result is withdrawn
(moved to ``results/seen/``) once the repository is clean again, so the
operator sees the state as it is, not a pile. A repository git cannot read is
named the same way: unreadable is not clean. So is a workspace that declares
an input (`inputs:` in its AGENTS.md) this machine's launch settings do not
supply: dispatch-payload leaves it out of the run, and the preflight says
which input and where it goes — in a scoped run and in the estate-wide walk,
where it reads every workspace that declares one. Its result stays until the
input is supplied, whatever git says.

**The look-back** (``--lookback``, after the launch; the-learning-loop step
3). For the framework root and every repository in scope, every 14 days:
gather the record (lookback.py), launch one headless session in that
repository with it, check what it replied, commit the draft retrospective,
write a ``look-back`` result.

*The session cannot act.* It is given tools that read and search files and
nothing else: no shell, no writing, none of the machine's own settings or
connectors. Its reply is the draft, and this module files it. So a draft that
fails its check never enters the tree (it is kept in the local state
directory), and nothing quoted in the evidence can be turned into a command.
That is the harness's enforcement; the module also checks for itself. It
compares the repository before and after the launch — HEAD, every branch, tag
and remote ref, the index, the files, and the same for each repository nested
in it — and files nothing if any of it moved. The launch carries a committer
identity of its own, so what the session's process tree did is told from what
somebody else did meanwhile: the first is the session's failure; the second
is said as it is and tried again.

*Only the session's own failure uses up the fortnight.* A session that acted,
or replied with a draft that fails the check, is asked again in 14 days.
Everything else (sign-in, an overloaded service, a timeout, a repository that
moved, a refused commit, a crash here) leaves the date where it was, so the
next scheduled run tries again. Every outcome leaves a result for that
repository, and none stops the others.

*The commit* takes the draft and the derived indexes it moves, through a
private index and the repository's own hooks (`repository_transaction`).
What the operator has staged is neither read nor touched, and a refused
commit leaves tree and index as they were.

The last-run marker for each repository lives with the run's other local
state: ``<tick clone's common git dir>/mdllm-dispatch/lookback/<key>.json``,
never in a tree.
"""

from __future__ import annotations

import contextlib
import ctypes
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

from . import clock, lookback
from .dispatch_inbox import ack, dispatch_dir, read_results, write_result
from .dispatch_payload import (DispatchPayloadRefused, declared_workspace_inputs,
                               resolve_scope, settings_path, workspace_input_values)
from .model import load_schema
from .repository_transaction import RepositoryTransaction, RepositoryTransactionError
from .sync import discover_repos

LOOKBACK_JOB = "look-back"
SKIP_JOB = "skipped-repo"
# What every skip reason about a workspace's declared inputs says: an input
# unsupplied, or a declaration that cannot be read.
INPUT_MARKS = ("which this machine does not supply", "`inputs:`")
STATE_DIR = "lookback"
DEFAULT_HARNESS = "claude"
HARNESSES = ("claude", "codex")
DEFAULT_MAX_LOOKBACKS = 2
DEFAULT_TIMEOUT_MINUTES = 30
AUTH_MARKERS = ("failed to authenticate", "oauth session expired", "not logged in",
                "please run /login", "invalid api key", "authentication_error")
# The whole of what the session may do. No shell: `Bash(git log:*)` alone lets
# `--output=` write any file, and a pattern naming a command matches whatever
# is chained to it. The git evidence is gathered here and put in the launch text.
LOOKBACK_TOOLS = ("Read", "Glob", "Grep")
# The committer identity of everything a launched session's process tree does
# in git: commits, and the reflog line of every ref it moves.
SESSION_NAME = "MarkdownLLM look-back session"
SESSION_EMAIL = "look-back-session@mdllm.invalid"
GIT_TIMEOUT_SECONDS = 120


# --- git, mechanically ---------------------------------------------------------

def _git(repo: Path, *args: str, env: dict | None = None) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", env=env,
                              timeout=GIT_TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(args, 124, "", "git did not answer in "
                                           f"{GIT_TIMEOUT_SECONDS} seconds")


def _now(now: dt.datetime | None = None) -> dt.datetime:
    """The moment a run stamps its files with: `now` when a caller gives it,
    else the clock — on the day `clock.today()` says it is."""
    if now is not None:
        return now.astimezone(dt.timezone.utc)
    if clock.today() != dt.date.today():
        return dt.datetime.combine(clock.today(), dt.time(12), dt.timezone.utc)
    return dt.datetime.now(dt.timezone.utc)


def repo_state(repo: Path) -> dict:
    """{"changes": [porcelain lines], "ahead": n|None, "behind": n|None,
    "error": str|None}. Upstream counts are read from the last fetch; nothing
    here fetches. `error` is set when git could not say, which is not clean."""
    st = _git(repo, "status", "--porcelain")
    error = None
    if st.returncode != 0:
        said = (st.stderr or st.stdout).strip().splitlines()
        error = (said[0] if said else f"git status exited {st.returncode}")[:200]
    changes = [ln for ln in st.stdout.splitlines() if ln.strip()] if error is None else []
    ahead = behind = None
    rl = _git(repo, "rev-list", "--left-right", "--count", "HEAD...@{u}")
    if rl.returncode == 0 and len(rl.stdout.split()) == 2:
        ahead, behind = (int(x) for x in rl.stdout.split())
    return {"changes": changes, "ahead": ahead, "behind": behind, "error": error}


def skip_reasons(state: dict) -> list[str]:
    out = []
    if state.get("error"):
        out.append(f"git could not read its state ({state['error']})")
    ch = state["changes"]
    if ch:
        staged = sum(1 for ln in ch if ln[:1] not in (" ", "?"))
        untracked = sum(1 for ln in ch if ln.startswith("??"))
        parts = []
        if staged:
            parts.append(f"{staged} staged")
        if len(ch) - staged - untracked:
            parts.append(f"{len(ch) - staged - untracked} modified")
        if untracked:
            parts.append(f"{untracked} untracked")
        sample = ", ".join(f"`{ln[3:]}`" for ln in ch[:3])
        out.append(f"uncommitted changes ({', '.join(parts)}: {sample}"
                   + (" …" if len(ch) > 3 else "") + ")")
    if state["ahead"] and state["behind"]:
        out.append(f"diverged from its upstream ({state['ahead']} here, "
                   f"{state['behind']} there)")
    return out


def _rel(estate_root: Path, repo: Path) -> str:
    try:
        return repo.resolve().relative_to(estate_root.resolve()).as_posix() or "."
    except ValueError:
        return repo.resolve().as_posix()


def scope_repos(estate_root: Path, scope: list[str] | None
                ) -> tuple[list[Path], list[tuple[str, str]]]:
    """(repositories, refused): each named once; an entry that cannot be
    resolved is returned with why, and costs the others nothing."""
    repos: list[Path] = []
    refused: list[tuple[str, str]] = []
    for raw in scope or []:
        try:
            for r in resolve_scope(estate_root, [raw]):
                repo = (estate_root / r).resolve()
                if repo not in repos:
                    repos.append(repo)
        except (DispatchPayloadRefused, OSError, ValueError) as exc:
            refused.append((str(raw), str(exc)))
    return repos, refused


def _why(exc: BaseException) -> str:
    return " ".join(f"{exc.__class__.__name__}: {exc}".split())[:300]


# --- skip results --------------------------------------------------------------

def _waiting_for_all(estate_root: Path, job: str):
    waiting, _, _ = read_results(dispatch_dir(estate_root), clock.today())
    return [r for r in waiting if r.job == job]


def _waiting_for(estate_root: Path, job: str, repo_rel: str):
    return [r for r in _waiting_for_all(estate_root, job) if (r.repo or ".") == repo_rel]


def note_skip(estate_root: Path, repo_rel: str, reasons: list[str], what: str,
              now: dt.datetime | None = None) -> Path:
    """Write today's skip result for one repository, replacing an earlier
    waiting one for the same repository (moved to results/seen/)."""
    earlier = _waiting_for(estate_root, SKIP_JOB, repo_rel)
    unmet = _unmet_inputs(estate_root, repo_rel)
    reasons = unmet + [r for r in reasons if r not in unmet]
    when = _now(now)
    since = min((r.ran_at for r in earlier), default=None)
    # One result per repository per day: a second skip the same day (the
    # look-back after the dispatch) adds to what was skipped, not replaces it.
    whats = [w for r in earlier if r.ran_at.date() == when.date()
             for w in re.findall(r"(?m)^What: (.+)$", r.body)]
    whats = [w for w in whats if w != what] + [what]
    for r in earlier:
        ack(estate_root, r.name)
    said = "; and ".join(whats)
    first = (f"`{repo_rel}` skipped by the scheduled run: {said}." if repo_rel != "."
             else f"the framework root skipped by the scheduled run: {said}.")
    summary = [first] + [f"Why: {r}" for r in reasons[:2]]
    if since is not None and since.date() < when.date():
        summary.append(f"Skipped on every run since {since.strftime('%Y-%m-%d')}.")
    if any("AGENTS.md" in r for r in unmet):
        agents = "AGENTS.md" if repo_rel == "." else f"{repo_rel}/AGENTS.md"
        summary.append(f"Fix the `inputs:` declaration in `{agents}`; the next run works it.")
    elif unmet:
        summary.append(f"Supply it in {settings_path(estate_root)}, under "
                       f"`{repo_rel}:`; the next run works it.")
    else:
        summary.append("Commit or clear what is waiting there; the next run works it."
                       if not any(r.startswith("git could not") for r in reasons) else
                       "Look at the repository: unreadable is treated as not clean.")
    body = ("A repository with uncommitted changes or diverged from its upstream "
            "is skipped, because another session may be live in it "
            "(dispatch-loop.md, step 2); a workspace whose declared input this "
            "machine does not supply is left out of the run. This result is "
            "replaced by the next run's and withdrawn once the repository is "
            "clean and its inputs supplied.\n\n"
            + "\n".join(f"What: {w}" for w in whats) + "\n\n"
            + "\n".join(f"- {r}" for r in reasons))
    return write_result(estate_root, SKIP_JOB, "partial", summary[:5], body=body,
                        now=when, repo=repo_rel)


def _unmet_inputs(estate_root: Path, repo_rel: str) -> list[str]:
    """Why a workspace's declared inputs cannot be supplied: [] when it
    declares none, or all are supplied. Never a value."""
    try:
        return workspace_input_values(estate_root, Path(estate_root) / repo_rel)[1]
    except Exception as exc:  # one repository's trouble is not the others'
        return [f"its declared inputs could not be read ({_why(exc)})"]


def withdraw_skips(estate_root: Path, repo_rel: str) -> int:
    """Withdraw a repository's skip results — not while an input it declares
    is unsupplied: a clean tree is not a supplied input."""
    if _unmet_inputs(estate_root, repo_rel):
        return 0
    earlier = _waiting_for(estate_root, SKIP_JOB, repo_rel)
    for r in earlier:
        ack(estate_root, r.name)
    return len(earlier)


def preflight(estate_root: Path, scope: list[str] | None, now: dt.datetime | None = None
              ) -> list[tuple[str, list[str]]]:
    """Skip results for the repositories in scope the dispatch run will
    skip. Returns (repo, reasons) for each skipped one. The framework root is
    not dispatched here, so it is never noted; but a skip its look-back left
    is withdrawn once it is clean, as a workspace's is."""
    estate_root = Path(estate_root).resolve()
    skipped = []
    repos, refused = scope_repos(estate_root, scope)
    for raw, why in refused:
        note_skip(estate_root, raw, [f"the scope entry could not be used: {why}"],
                  "its dispatch work did not run", now)
        skipped.append((raw, [why]))
    if not scope:
        # The estate-wide walk leaves out a workspace whose declared input is
        # unsupplied; it is the one the operator must hear about — and one
        # told so before is looked at again, so the result goes when the need does.
        told = {(estate_root / (r.repo or ".")).resolve()
                for r in _waiting_for_all(estate_root, SKIP_JOB)
                if any(m in r.body for m in INPUT_MARKS)}
        repos = [r.resolve() for r in discover_repos(estate_root)
                 if declared_workspace_inputs(r) != ((), None) or r.resolve() in told]
    for repo in repos + ([estate_root] if estate_root not in repos else []):
        rel = _rel(estate_root, repo)
        try:
            reasons = skip_reasons(repo_state(repo))
        except Exception as exc:  # one repository's trouble is not the others'
            reasons = [f"git could not read its state ({_why(exc)})"]
        reasons += _unmet_inputs(estate_root, rel)
        if not reasons:
            withdraw_skips(estate_root, rel)
        elif repo in repos:
            note_skip(estate_root, rel, reasons, "its dispatch work did not run", now)
            skipped.append((rel, reasons))
    return skipped


# --- the look-back's marker ------------------------------------------------------

def _state_dir(estate_root: Path) -> Path:
    d = dispatch_dir(estate_root)
    if d is None:
        raise ValueError(f"{estate_root} is not inside a git clone")
    return d / STATE_DIR


def _key(repo_rel: str) -> str:
    return "root" if repo_rel == "." else re.sub(r"[^A-Za-z0-9-]+", "__", repo_rel)


def read_marker(estate_root: Path, repo_rel: str) -> dict | None:
    p = _state_dir(estate_root) / f"{_key(repo_rel)}.json"
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def write_marker(estate_root: Path, repo_rel: str, data: dict) -> Path:
    d = _state_dir(estate_root)
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"{_key(repo_rel)}.json"
    p.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return p


def _day(marker: dict | None, field: str, today: dt.date) -> dt.date | None:
    """A date the marker holds; None when absent, unreadable or in the
    future — a date ahead of today would silence the job until it came."""
    try:
        day = dt.date.fromisoformat(str((marker or {}).get(field))[:10])
    except ValueError:
        return None
    return day if day <= today else None


def is_due(marker: dict | None, today: dt.date) -> bool:
    last = _day(marker, "last_run", today)
    return last is None or (today - last).days >= lookback.INTERVAL_DAYS


# --- the launch ----------------------------------------------------------------

def harness_command(harness: str, model: str | None, repo: Path) -> list[str]:
    """The headless command; it reads the launch text on stdin (a command
    line is bounded, and on Windows shorter than a full record).

    Claude Code 2.1.333: `--tools` is what exists for the session at all;
    `--restricted` drops the machine's and the repository's own settings,
    whose allow lists would otherwise widen it, and holds the file tools to
    the repository; `--strict-mcp-config` with no config leaves no connector;
    `dontAsk` refuses whatever is not allowed. Codex has a shell whatever it
    is told, so it runs in the read-only sandbox, without the user's config
    and the connectors it names."""
    exe = shutil.which(harness) or harness
    if harness == "codex":
        return [exe, "exec", "--cd", str(repo), "--sandbox", "read-only",
                "--ignore-user-config", "-"]
    tools = ",".join(LOOKBACK_TOOLS)
    cmd = [exe, "-p", "--output-format", "json", "--restricted", "--strict-mcp-config",
           "--disable-slash-commands", "--tools", tools, "--allowedTools", tools,
           "--permission-mode", "dontAsk"]
    if model:
        cmd += ["--model", model]
    return cmd


class _ProcessTree:
    """A process and everything started below it, ended as one.

    On Windows a job object, joined before the process runs its first
    instruction: a descendant whose parent has gone is still in it, where a
    walk by parent id has lost it. Elsewhere a process group. Only what this
    object started can be in either."""

    def __init__(self, args: list[str], **kwargs):
        if os.name != "nt":
            self.proc = subprocess.Popen(args, start_new_session=True, **kwargs)
            return
        self._k32 = ctypes.WinDLL("kernel32", use_last_error=True)
        self._k32.CreateJobObjectW.restype = ctypes.c_void_p
        self._job = ctypes.c_void_p(self._k32.CreateJobObjectW(None, None))
        create_suspended = 0x4
        self.proc = subprocess.Popen(args, creationflags=create_suspended, **kwargs)
        handle = ctypes.c_void_p(int(self.proc._handle))
        if not self._job or not self._k32.AssignProcessToJobObject(self._job, handle):
            self.proc.kill()
            self.proc.wait()
            raise OSError("the session's process could not be put in a job object")
        ctypes.WinDLL("ntdll").NtResumeProcess(handle)

    def end(self) -> None:
        """Stop whatever of the tree still runs."""
        if os.name == "nt":
            self._k32.TerminateJobObject(self._job, 1)
            self._k32.CloseHandle(self._job)
        else:
            with contextlib.suppress(ProcessLookupError, PermissionError):
                os.killpg(self.proc.pid, signal.SIGKILL)
        with contextlib.suppress(subprocess.TimeoutExpired):
            self.proc.wait(timeout=15)


def launch(cmd: list[str], payload: str, repo: Path, timeout_s: int,
           harness: str) -> tuple[int | None, str, str]:
    """(exit code or None on timeout, stdout, stderr). The run is marked
    unattended, as the tick marks its own, and its git work carries the
    session's identity. Output goes to files, not pipes: a descendant left
    holding a pipe would keep this waiting past the timeout."""
    env = dict(os.environ, MDLLM_UNATTENDED="1", GIT_COMMITTER_NAME=SESSION_NAME,
               GIT_COMMITTER_EMAIL=SESSION_EMAIL)
    with (tempfile.TemporaryFile() as fin, tempfile.TemporaryFile() as fout,
          tempfile.TemporaryFile() as ferr):
        fin.write(payload.encode("utf-8"))
        fin.seek(0)
        tree = _ProcessTree(cmd, cwd=repo, env=env, stdin=fin, stdout=fout, stderr=ferr)
        try:
            code: int | None = tree.proc.wait(timeout=timeout_s)
        except subprocess.TimeoutExpired:
            code = None
        finally:
            tree.end()
        texts = []
        for fh in (fout, ferr):
            fh.seek(0)
            texts.append(fh.read().decode("utf-8", errors="replace"))
    return code, texts[0], texts[1]


def _reply_json(stdout: str) -> dict:
    for text in (stdout, (stdout.strip().splitlines() or [""])[-1]):
        try:
            data = json.loads(text)
        except ValueError:
            continue
        if isinstance(data, dict):
            return data
    return {}


def usage_of(stdout: str) -> dict:
    """Token use from a headless JSON reply, or {} when there is none."""
    data = _reply_json(stdout)
    if not data:
        return {}
    u = data.get("usage") if isinstance(data.get("usage"), dict) else {}
    out = {k: int(u.get(k) or 0) for k in ("input_tokens", "cache_creation_input_tokens",
                                           "cache_read_input_tokens", "output_tokens")}
    out["total_tokens"] = sum(out.values())
    for k in ("total_cost_usd", "num_turns", "duration_ms", "is_error"):
        if k in data:
            out[k] = data[k]
    if data.get("credential_expires_at"):
        out["credential_expires_at"] = str(data["credential_expires_at"])
    return out


def credential_warning(usage: dict, today: dt.date, within_days: int = 5) -> str | None:
    """The harness reports when its sign-in expires. Every sign-in failure
    in the dispatch logs was an expired session nobody saw coming, so say
    so while there is still time to renew it."""
    raw = usage.get("credential_expires_at")
    if not raw:
        return None
    try:
        when = dt.datetime.fromisoformat(raw.replace("Z", "+00:00")).date()
    except ValueError:
        return None
    left = (when - today).days
    if left > within_days:
        return None
    return (f"The harness's sign-in expires {when.isoformat()} ({max(left, 0)} day(s)): "
            "sign in again on this machine, or the scheduled run will fail at launch.")


# --- what moved while the session ran ----------------------------------------------

class RepositoryUnreadable(RuntimeError):
    """Git could not say what state a repository is in."""


def _read(repo: Path, *args: str) -> str:
    r = _git(repo, *args)
    if r.returncode != 0:
        raise RepositoryUnreadable(f"git {args[0]} failed in {repo.name}: "
                                   f"{(r.stderr or r.stdout).strip()[:200]}")
    return r.stdout


def _snapshot_one(repo: Path) -> dict:
    """One repository's HEAD, refs, index and changed files, as compared."""
    here = _git(repo, "symbolic-ref", "-q", "HEAD").stdout.strip()
    refs = dict(ln.split(" ", 1)[::-1] for ln in
                _read(repo, "for-each-ref", "--format=%(objectname) %(refname)").splitlines())
    # A branch checked out in another worktree is that worktree's to move.
    elsewhere = {ln[len("branch "):] for ln in
                 _git(repo, "worktree", "list", "--porcelain").stdout.splitlines()
                 if ln.startswith("branch ")} - {here}
    files = {}
    for rec in _read(repo, "status", "--porcelain", "-z", "--no-renames",
                     "--untracked-files=all").split("\0"):
        if rec:
            try:
                st = (repo / rec[3:]).stat()
                files[rec[3:]] = (rec[:2], st.st_size, st.st_mtime_ns)
            except OSError:
                files[rec[3:]] = (rec[:2], None, None)
    marked = _git(repo, "log", "-g", "--all", "--format=%ge").stdout.split().count(SESSION_EMAIL)
    return {"head": _git(repo, "rev-parse", "-q", "--verify", "HEAD").stdout.strip(),
            "here": here, "refs": refs, "elsewhere": elsewhere, "files": files,
            "index": hashlib.sha256(_read(repo, "ls-files", "-v", "-s").encode()).hexdigest(),
            "marked": marked}


def snapshot(repo: Path) -> dict[str, dict]:
    """The repository and each one nested in it, by path from it. The outer
    repository ignores the inner ones, so its own status never shows them."""
    repo = Path(repo).resolve()
    return {_rel(repo, r): _snapshot_one(r)
            for r in [repo, *(r for r in discover_repos(repo) if r.resolve() != repo)]}


def what_moved(before: dict[str, dict], after: dict[str, dict]) -> tuple[list[str], list[str]]:
    """(what the session did in git, what changed that nothing ties to it)."""
    acts: list[str] = []
    changes: list[str] = []
    for rel in sorted(set(before) | set(after)):
        where = "" if rel == "." else f" in `{rel}`"
        a, b = before.get(rel), after.get(rel)
        if a is None or b is None:
            changes.append(f"a nested repository {'appeared' if a is None else 'went'}: `{rel}`")
            continue
        if b["marked"] > a["marked"]:
            acts.append(f"it moved {b['marked'] - a['marked']} ref(s){where} under its own "
                        "committer identity")
        if (a["head"], a["here"]) != (b["head"], b["here"]):
            changes.append(f"HEAD moved{where} ({a['head'][:8] or 'none'} to {b['head'][:8] or 'none'})")
        others = a["elsewhere"] | b["elsewhere"]
        moved = sorted(r for r in set(a["refs"]) | set(b["refs"])
                       if a["refs"].get(r) != b["refs"].get(r)
                       and r not in others and r != b["here"])
        if moved:
            changes.append(f"ref(s) moved{where}: " + ", ".join(f"`{r}`" for r in moved[:5]))
        files = sorted(f for f in set(a["files"]) | set(b["files"])
                       if a["files"].get(f) != b["files"].get(f))
        if files:
            changes.append(f"file(s) changed{where}: " + ", ".join(f"`{f}`" for f in files[:5]))
        elif a["index"] != b["index"] and a["head"] == b["head"]:
            changes.append(f"the index changed{where}")
    return acts, changes


# --- after the run: commit ---------------------------------------------------------

@contextlib.contextmanager
def _unattended():
    """The commit's hooks read this, and say raise-and-file, not ask."""
    was = os.environ.get("MDLLM_UNATTENDED")
    os.environ["MDLLM_UNATTENDED"] = "1"
    try:
        yield
    finally:
        if was is None:
            os.environ.pop("MDLLM_UNATTENDED", None)
        else:
            os.environ["MDLLM_UNATTENDED"] = was


def _rebuild_indexes(repo: Path, rel: str, head: str, mdllm: list[str]) -> list[str]:
    """Bring the repository's derived indexes in step with a tree that holds
    the draft, reading a private index, never the operator's. Returns the
    index files that changed."""
    with tempfile.TemporaryDirectory(prefix="mdllm-lookback-") as tmp:
        env = dict(os.environ, GIT_INDEX_FILE=str(Path(tmp) / "index"))
        for args in (("read-tree", head), ("add", "--", rel)):
            r = _git(repo, *args, env=env)
            if r.returncode != 0:
                raise RepositoryTransactionError(
                    f"git {args[0]} failed: {(r.stderr or r.stdout).strip()[:200]}")
        r = subprocess.run([*mdllm, "index", str(repo), "rebuild", "--staged"], cwd=repo,
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace", env=env)
        if r.returncode != 0:
            raise RepositoryTransactionError("the derived indexes could not be rebuilt: "
                                             + (r.stderr or r.stdout).strip()[-200:])
        return [p for p in _git(repo, "diff", "--cached", "--name-only", head, env=env)
                .stdout.splitlines() if p.startswith("things/_index/")]


def commit_draft(repo: Path, rel: str, text: str, message: str, mdllm: list[str],
                 head: str) -> tuple[str, str]:
    """Write the draft and commit it with the indexes it moves, on `head` and
    nothing else, through the repository's own hooks (never around them).
    (short sha, what the post-commit step had to say). Raises
    RepositoryTransactionError when it cannot be done, leaving the tree and
    the operator's index as they were."""
    repo = Path(repo).resolve()
    transaction = RepositoryTransaction.begin(repo)
    if transaction.expected_head != head:
        raise RepositoryTransactionError("HEAD moved before the draft could be committed")
    if _read(repo, "status", "--porcelain", "--", "things/_index").strip():
        raise RepositoryTransactionError(
            "a derived index has uncommitted changes, which rebuilding would overwrite")
    before = {p: p.read_bytes() for p in (repo / "things" / "_index").glob("*.md")}
    dest = repo / rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    with open(dest, "x", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    try:
        with _unattended():
            paths = [rel]
            if before:
                paths += _rebuild_indexes(repo, rel, head, mdllm)
            done = transaction.commit_exact(tuple(paths), message)
    except BaseException:
        dest.unlink(missing_ok=True)      # this run's own file; the caller holds its text
        for p, data in before.items():
            if p.read_bytes() != data:
                p.write_bytes(data)
        raise
    return done.commit_sha[:9], done.post_commit_detail


def _mdllm() -> list[str]:
    """This same tool, as a command."""
    return [sys.executable, str(Path(__file__).resolve().parents[1] / "mdllm.py")]


def _counts(verdicts: dict[str, str]) -> str:
    return ", ".join(f"{v} {sum(1 for x in verdicts.values() if x == v)}"
                     for v in lookback.VERDICTS)


def _contract(repo: Path, mdllm: list[str]) -> str:
    """Session start's output, for a repository whose schema refuses a commit
    from a session that was not given it (`session_gate: strict`). It is put
    in the launch text, so the gate's record of it is true. Elsewhere
    nothing: the look-back does not need it, and it is long."""
    options = (load_schema(repo) or {}).get("options")
    if not isinstance(options, dict) or options.get("session_gate") != "strict":
        return ""
    env = {k: v for k, v in os.environ.items() if k != "MDLLM_LIFECYCLE_CHANNEL"}
    r = subprocess.run([*mdllm, "session-start", str(repo)], cwd=repo, capture_output=True,
                       text=True, encoding="utf-8", errors="replace", env=env, timeout=300)
    if r.returncode != 0:
        raise RuntimeError(f"session-start exited {r.returncode}")
    return r.stdout


def _cost_line(usage: dict) -> str:
    if not usage.get("total_tokens"):
        return "Cost: not reported by the harness."
    cost = usage.get("total_cost_usd")
    fresh = usage.get("input_tokens", 0) + usage.get("cache_creation_input_tokens", 0)
    return ((f"Cost: ${cost:.2f} — " if isinstance(cost, (int, float)) else "Cost: ")
            + f"{usage.get('output_tokens', 0):,} output, {fresh:,} new input, "
            f"{usage.get('cache_read_input_tokens', 0):,} cached input tokens.")


def _report(estate_root: Path, rel_repo: str, status: str, summary: list[str], body: str,
            now: dt.datetime, draft: str | None = None) -> None:
    """One look-back's result. An earlier one for the same repository that
    did not land is moot now and moves to results/seen/ like an ack; one that
    landed still waits for the operator."""
    for r in _waiting_for(estate_root, LOOKBACK_JOB, rel_repo):
        if r.status != "ok":
            ack(estate_root, r.name)
    write_result(estate_root, LOOKBACK_JOB, status, summary[:5], draft=draft, repo=rel_repo,
                 body=body, now=now)


RETRY = "It is tried again at the next scheduled run."


def run_one(estate_root: Path, repo: Path, *, harness: str, model: str | None,
            timeout_minutes: int, dry_run: bool, today: dt.date,
            transcripts_base: Path | None = None, launcher=None,
            now: dt.datetime | None = None) -> dict:
    """One repository's look-back, end to end. Returns what happened."""
    when = _now(now)
    rel_repo = _rel(estate_root, repo)
    key = _key(rel_repo)
    marker = read_marker(estate_root, rel_repo)
    # The period starts where the last draft that landed ended, so a try that
    # failed drops nothing from the record.
    since = lookback.period_start_for(repo, _day(marker, "covered_to", today), today)
    ev = lookback.gather(repo, since, today, transcripts_base)
    rel = lookback.draft_path(repo, today)
    mdllm = _mdllm()
    public = (repo.resolve() == estate_root.resolve())
    payload = lookback.compose_payload(ev, rel, public,
                                       "" if dry_run else _contract(repo, mdllm))
    stamp = when.strftime("%Y%m%dT%H%M%SZ")
    sd = _state_dir(estate_root)
    sd.mkdir(parents=True, exist_ok=True)
    n = 2
    while (sd / f"{key}-{stamp}.payload.md").exists():
        stamp = f"{stamp.split('-')[0]}-{n}"
        n += 1
    payload_path = sd / f"{key}-{stamp}.payload.md"
    payload_path.write_text(payload, encoding="utf-8")
    info = {"repo": rel_repo, "items": len(ev.items), "commits": ev.commit_total,
            "transcripts": len(ev.transcripts), "payload": payload_path.as_posix(),
            "payload_chars": len(payload), "period_start": since.isoformat()}
    if dry_run:
        info["state"] = "dry-run"
        return info

    before = snapshot(repo)
    if before["."]["files"] or before["."]["head"] != ev.head:
        reasons = skip_reasons(repo_state(repo)) or ["it moved while its record was being read"]
        note_skip(estate_root, rel_repo, reasons, "its look-back is due and did not run", when)
        info.update(state="skipped", reasons=reasons)
        return info
    write_marker(estate_root, rel_repo, {**(marker or {}), "last_try": today.isoformat()})
    cmd = harness_command(harness, model, repo)
    code, out, err = (launcher or launch)(cmd, payload, repo, timeout_minutes * 60, harness)
    log_path = sd / f"{key}-{stamp}.log"
    log_path.write_text(f"launch: {' '.join(cmd)}  < {payload_path}\n"
                        f"exit: {code}\n--- stdout\n{out}\n--- stderr\n{err}\n",
                        encoding="utf-8")
    reply = _reply_json(out) if harness != "codex" else {}
    usage = usage_of(out) if harness != "codex" else {}
    info.update(usage=usage, log=log_path.as_posix(), exit=code)
    acts, changes = what_moved(before, snapshot(repo))

    # `problems` is what the operator reads; `at_fault` is whether it was the
    # session's own doing, which alone uses up the fortnight.
    problems = [f"the session did what it may not: {a}" for a in acts]
    at_fault = bool(acts)
    ran = code == 0 and not reply.get("is_error")
    state = None
    low = (out + err).lower()
    if code is None:
        problems.append(f"the session ran past {timeout_minutes} minutes and was stopped")
    elif not ran and any(k in low for k in AUTH_MARKERS):
        state = "sign-in"
        problems.append(f"the harness could not sign in under the scheduler's user (exit {code})")
    elif not ran:
        said = " ".join(str(reply.get("result") or err or out).split())[:160]
        problems.append(f"the harness failed (exit {code})" + (f": {said}" if said else ""))
    if changes:
        problems.append("the repository changed while the session ran, and nothing says by "
                        "whom, so nothing was filed: " + "; ".join(changes))

    text = ""
    verdicts: dict[str, str] = {}
    if ran:
        text = lookback.draft_from_reply(out if harness == "codex"
                                         else str(reply.get("result") or ""))
        if text:
            check = lookback.verify_draft(text, ev.items, ev.transcript_text(), ev.record_text())
            verdicts = check.verdicts
            faults = check.problems
        else:
            faults = ["the session replied with no draft"]
        problems += faults
        at_fault = at_fault or bool(faults)

    commit = kept = None
    notes: list[str] = []
    if not problems:
        message = (f"retrospective: look-back draft {since.isoformat()} → {today.isoformat()} — "
                   f"{len(ev.items)} items, verdicts proposed, none applied\n\n"
                   "Written by the scheduled run's look-back (mdllm dispatch-jobs). "
                   "It changes no status, disposition or promotion: every verdict is a "
                   "proposal for the operator to rule on in chat, and completing the "
                   "retrospective is an attended act.\n\n"
                   f"Proposed: {_counts(verdicts)}.\n")
        try:
            commit, said = commit_draft(repo, rel, text, message, mdllm, ev.head)
            notes += [said] if said else []
        except (RepositoryTransactionError, RepositoryUnreadable, OSError) as exc:
            problems.append(f"the draft could not be committed: {' '.join(str(exc).split())[:300]}")
    if problems and text:
        draft_file = sd / f"{key}-{stamp}.draft.md"
        draft_file.write_text(text, encoding="utf-8")
        kept = draft_file.as_posix()

    status = "ok" if not problems else ("partial" if kept else "failed")
    expiring = credential_warning(usage, today)
    if commit:
        summary = [f"Look-back drafted for `{rel_repo}` ({since.isoformat()} → {today.isoformat()}): "
                   f"{len(ev.items)} items, each with a proposed verdict.",
                   f"Proposed: {_counts(verdicts)}.",
                   "Nothing applied: rule on the verdicts in chat; completing it is attended.",
                   _cost_line(usage)] + ([expiring] if expiring else [])
    else:
        summary = [f"Look-back for `{rel_repo}` did not land: {problems[0]}."]
        if len(problems) > 1:
            summary.append(f"Also: {problems[1]}.")
        summary.append(f"The next one is in {lookback.INTERVAL_DAYS} days." if at_fault else RETRY)
        if kept:
            summary.append(f"The draft is kept outside the tree at `{kept}`.")
        summary.append(expiring or _cost_line(usage))
    body_lines = [f"- period: {since.isoformat()} → {today.isoformat()}",
                  f"- items: {len(ev.items)} ({sum(i.kind == 'promotion' for i in ev.items)} promotions)",
                  f"- commits in the period: {ev.commit_total}",
                  f"- transcripts read: {len(ev.transcripts)} of {ev.transcript_sessions_seen}",
                  f"- launch text: `{payload_path.as_posix()}` ({len(payload):,} characters)",
                  f"- launch log: `{log_path.as_posix()}`"]
    if commit:
        body_lines.append(f"- committed as `{commit}` in `{rel_repo}`")
    if usage:
        body_lines.append("- usage: " + ", ".join(f"{k} {v}" for k, v in usage.items()))
    body_lines += [f"- problem: {p}" for p in problems] + [f"- after the commit: {x}" for x in notes]
    est_draft = f"{rel_repo}/{rel}" if rel_repo != "." else rel
    if commit or at_fault:
        done = {"last_run": today.isoformat(), "last_try": today.isoformat(), "status": status}
        covered = today.isoformat() if commit else (marker or {}).get("covered_to")
        if covered:
            done["covered_to"] = covered
        write_marker(estate_root, rel_repo, done)
    _report(estate_root, rel_repo, status, summary, "\n".join(body_lines), when,
            est_draft if commit else None)
    info.update(state=state or status, problems=problems, commit=commit, verdicts=verdicts,
                kept=kept, retry=not (commit or at_fault))
    return info


def _crashed(estate_root: Path, rel: str, exc: BaseException, dry_run: bool,
             now: dt.datetime | None) -> dict:
    """A look-back that could not run: said where the operator reads, in the
    log, and nowhere allowed to stop the next repository's."""
    why = _why(exc)
    if not dry_run:
        try:
            _report(estate_root, rel, "failed",
                    [f"Look-back for `{rel}` could not run: {why}", RETRY], "", _now(now))
        except Exception as second:
            print(f"mdllm: dispatch-jobs could not write the result for `{rel}` — "
                  f"{_why(second)}", file=sys.stderr)
    return {"repo": rel, "state": "error", "problems": [why], "retry": True}


def run_lookbacks(estate_root: Path, scope: list[str] | None, *, harness: str = "claude",
                  model: str | None = None, max_runs: int = DEFAULT_MAX_LOOKBACKS,
                  timeout_minutes: int = DEFAULT_TIMEOUT_MINUTES, dry_run: bool = False,
                  force: list[str] | None = None, transcripts_base: Path | None = None,
                  launcher=None, now: dt.datetime | None = None) -> list[dict]:
    today = now.date() if now else clock.today()
    estate_root = Path(estate_root).resolve()
    repos, refused = scope_repos(estate_root, scope)
    repos = [estate_root] + [r for r in repos if r != estate_root]
    forced = {_rel(estate_root, estate_root / f) for f in (force or [])}
    done = [_crashed(estate_root, raw, ValueError(why), dry_run, now) for raw, why in refused]
    queue = []
    for repo in repos:
        rel = _rel(estate_root, repo)
        marker = read_marker(estate_root, rel)
        if rel in forced or is_due(marker, today):
            # Least recently tried first, so one that keeps failing cannot
            # hold the places the others are waiting for.
            tried = _day(marker, "last_try", today) or _day(marker, "last_run", today)
            queue.append((tried or dt.date.min, rel, repo))
    queue.sort()
    launched = 0
    for _, rel, repo in queue:
        if launched >= max_runs:
            done.append({"repo": rel, "state": "deferred"})
            continue
        try:
            reasons = skip_reasons(repo_state(repo))
            if reasons:
                if not dry_run:
                    note_skip(estate_root, rel, reasons,
                              "its look-back is due and did not run", now)
                done.append({"repo": rel, "state": "skipped", "reasons": reasons})
                continue
            if not dry_run:
                withdraw_skips(estate_root, rel)
            info = run_one(estate_root, repo, harness=harness, model=model,
                           timeout_minutes=timeout_minutes, dry_run=dry_run, today=today,
                           transcripts_base=transcripts_base, launcher=launcher, now=now)
            launched += info["state"] != "skipped"
        except Exception as exc:
            info = _crashed(estate_root, rel, exc, dry_run, now)
        done.append(info)
    return done


# --- the command -------------------------------------------------------------------

def cmd_dispatch_jobs(args) -> int:
    root = Path(getattr(args, "path", ".") or ".").resolve()
    scope = getattr(args, "scope", None) or []
    harness = getattr(args, "harness", None) or DEFAULT_HARNESS
    if harness not in HARNESSES:
        print(f"mdllm: dispatch-jobs refused — unknown harness `{harness}` "
              f"(one of {', '.join(HARNESSES)})", file=sys.stderr)
        return 2
    code = 0
    if getattr(args, "preflight", False):
        for rel, reasons in preflight(root, scope):
            print(f"dispatch-jobs: skipped `{rel}` — {'; '.join(reasons)} (result written)")
    if getattr(args, "lookback", False):
        results = run_lookbacks(
            root, scope, harness=harness, model=args.model,
            max_runs=args.max_lookbacks, timeout_minutes=args.timeout_minutes,
            dry_run=args.dry_run, force=args.force)
        for r in results:
            extra = ""
            if r.get("usage", {}).get("total_tokens"):
                extra = f", {r['usage']['total_tokens']:,} tokens"
            if r.get("problems"):
                extra += f" — {r['problems'][0]}"
            if r.get("state") == "dry-run":
                extra = (f", {r['items']} items, {r['commits']} commits, "
                         f"{r['transcripts']} transcripts, launch text "
                         f"{r['payload_chars']:,} chars at {r['payload']}")
            if r.get("state") == "error":
                code = 1
            print(f"dispatch-jobs: look-back `{r['repo']}` — {r.get('state')}{extra}")
        if not results:
            print("dispatch-jobs: no look-back due")
    return code
