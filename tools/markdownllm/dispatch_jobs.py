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
operator sees the state as it is, not a pile.

**The look-back** (``--lookback``, after the launch; the-learning-loop step
3). For the framework root and every repository in scope, every 14 days:
gather the record (lookback.py), launch one headless session in that
repository with the look-back text, check what it wrote, commit the draft
retrospective, write a ``look-back`` result. It reuses the tick's launch
contract — the same harness, headless and marked unattended, its output kept
under the run's local dispatch directory — and never completes itself: the
session may write one file, the draft; the check refuses a draft that
changed anything else, missed an item, or copied the transcripts; nothing is
promoted, retired, held or closed. The operator rules in chat.

The last-run marker for each repository lives with the run's other local
state: ``<tick clone's common git dir>/mdllm-dispatch/lookback/<key>.json``,
never in a tree.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from . import clock, lookback
from .dispatch_inbox import ack, dispatch_dir, read_results, write_result
from .dispatch_payload import DispatchPayloadRefused, resolve_scope

LOOKBACK_JOB = "look-back"
SKIP_JOB = "skipped-repo"
STATE_DIR = "lookback"
DEFAULT_HARNESS = "claude"
HARNESSES = ("claude", "codex")
DEFAULT_MAX_LOOKBACKS = 2
DEFAULT_TIMEOUT_MINUTES = 30
AUTH_MARKERS = ("failed to authenticate", "oauth session expired", "not logged in",
                "please run /login", "invalid api key", "authentication_error")
LOOKBACK_TOOLS = ("Read", "Glob", "Grep", "Write", "Edit", "Bash(git log:*)",
                  "Bash(git show:*)", "Bash(git diff:*)", "Bash(git grep:*)",
                  "Bash(git status:*)", "Bash(*mdllm*)")


# --- git, mechanically ---------------------------------------------------------

def _git(repo: Path, *args: str, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", env=env)


def repo_state(repo: Path) -> dict:
    """{"changes": [porcelain lines], "ahead": n|None, "behind": n|None}.
    Upstream counts are read from the last fetch; nothing here fetches."""
    st = _git(repo, "status", "--porcelain")
    changes = [ln for ln in st.stdout.splitlines() if ln.strip()] if st.returncode == 0 else []
    ahead = behind = None
    rl = _git(repo, "rev-list", "--left-right", "--count", "HEAD...@{u}")
    if rl.returncode == 0 and len(rl.stdout.split()) == 2:
        ahead, behind = (int(x) for x in rl.stdout.split())
    return {"changes": changes, "ahead": ahead, "behind": behind}


def skip_reasons(state: dict) -> list[str]:
    out = []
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


def scope_repos(estate_root: Path, scope: list[str] | None) -> list[Path]:
    return [estate_root / r for r in resolve_scope(estate_root, scope)]


# --- skip results --------------------------------------------------------------

def _waiting_for(estate_root: Path, job: str, repo_rel: str):
    waiting, _, _ = read_results(dispatch_dir(estate_root), clock.today())
    return [r for r in waiting if r.job == job and (r.repo or ".") == repo_rel]


def note_skip(estate_root: Path, repo_rel: str, reasons: list[str], what: str,
              now: dt.datetime | None = None) -> Path:
    """Write today's skip result for one repository, replacing an earlier
    waiting one for the same repository (moved to results/seen/)."""
    earlier = _waiting_for(estate_root, SKIP_JOB, repo_rel)
    when = (now or dt.datetime.now(dt.timezone.utc)).astimezone(dt.timezone.utc)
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
    summary.append("Commit or clear what is waiting there; the next run works it.")
    body = ("A repository with uncommitted changes or diverged from its upstream "
            "is skipped, because another session may be live in it "
            "(dispatch-loop.md, step 2). This result is replaced by the next "
            "run's and withdrawn once the repository is clean.\n\n"
            + "\n".join(f"What: {w}" for w in whats) + "\n\n"
            + "\n".join(f"- {r}" for r in reasons))
    return write_result(estate_root, SKIP_JOB, "partial", summary[:5], body=body,
                        now=now, repo=repo_rel)


def withdraw_skips(estate_root: Path, repo_rel: str) -> int:
    earlier = _waiting_for(estate_root, SKIP_JOB, repo_rel)
    for r in earlier:
        ack(estate_root, r.name)
    return len(earlier)


def preflight(estate_root: Path, scope: list[str] | None, now: dt.datetime | None = None
              ) -> list[tuple[str, list[str]]]:
    """Skip results for the repositories in scope the dispatch run will
    skip. Returns (repo, reasons) for each skipped one."""
    estate_root = Path(estate_root).resolve()
    skipped = []
    for repo in scope_repos(estate_root, scope):
        rel = _rel(estate_root, repo)
        reasons = skip_reasons(repo_state(repo))
        if reasons:
            note_skip(estate_root, rel, reasons, "its dispatch work did not run", now)
            skipped.append((rel, reasons))
        else:
            withdraw_skips(estate_root, rel)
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
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def write_marker(estate_root: Path, repo_rel: str, data: dict) -> Path:
    d = _state_dir(estate_root)
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"{_key(repo_rel)}.json"
    p.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return p


def last_run(marker: dict | None) -> dt.date | None:
    try:
        return dt.date.fromisoformat(str((marker or {}).get("last_run"))[:10])
    except ValueError:
        return None


def is_due(marker: dict | None, today: dt.date) -> bool:
    lr = last_run(marker)
    return lr is None or (today - lr).days >= lookback.INTERVAL_DAYS


# --- the launch ----------------------------------------------------------------

def harness_command(harness: str, model: str | None, repo: Path, *,
                    tools: tuple[str, ...] = LOOKBACK_TOOLS,
                    read_only: bool = False) -> list[str]:
    exe = shutil.which(harness) or harness
    if harness == "codex":
        return [exe, "exec", "--cd", str(repo),
                *(("--sandbox", "read-only") if read_only else ("--full-auto",))]
    cmd = [exe, "-p", "--output-format", "json", "--permission-mode",
           "default" if read_only else "acceptEdits", "--allowedTools", *tools]
    if read_only:   # a machine's own settings may allow more than the list above
        cmd += ["--disallowedTools", "Write", "Edit", "NotebookEdit",
                "Bash(*--ou*)"]   # `git log --output=FILE` writes a file
    if model:
        cmd += ["--model", model]
    return cmd


def launch(cmd: list[str], payload: str, repo: Path, timeout_s: int,
           harness: str) -> tuple[int | None, str, str]:
    """(exit code or None on timeout, stdout, stderr). The run is marked
    unattended, as the tick marks its own."""
    env = dict(os.environ, MDLLM_UNATTENDED="1")
    args = cmd + ([payload] if harness == "codex" else [])
    proc = subprocess.Popen(args, cwd=repo, env=env, text=True, encoding="utf-8",
                            errors="replace", stdin=subprocess.PIPE,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        out, err = proc.communicate(None if harness == "codex" else payload,
                                    timeout=timeout_s)
        return proc.returncode, out or "", err or ""
    except subprocess.TimeoutExpired:
        if os.name == "nt":
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)],
                           capture_output=True)
        else:
            proc.kill()
        out, err = proc.communicate()
        return None, out or "", err or ""


def usage_of(stdout: str) -> dict:
    """Token use from a headless JSON reply, or {} when there is none."""
    try:
        data = json.loads(stdout.strip().splitlines()[-1]) if stdout.strip() else {}
    except (ValueError, IndexError):
        try:
            data = json.loads(stdout)
        except ValueError:
            return {}
    if not isinstance(data, dict):
        return {}
    u = data.get("usage") or {}
    out = {k: int(u.get(k) or 0) for k in ("input_tokens", "cache_creation_input_tokens",
                                           "cache_read_input_tokens", "output_tokens")}
    out["total_tokens"] = sum(out.values())
    for k in ("total_cost_usd", "num_turns", "duration_ms", "is_error"):
        if k in data:
            out[k] = data[k]
    out["reply"] = str(data.get("result") or "")[:400]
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


# --- after the run: check, commit, report -----------------------------------------

def _changed_since(repo: Path, pre_head: str) -> tuple[list[str], list[str]]:
    """(paths changed in the tree, paths changed by commits since pre_head)."""
    tree = []
    for ln in _git(repo, "status", "--porcelain", "--untracked-files=all").stdout.splitlines():
        if ln.strip():
            tree.append(ln[3:].strip().strip('"'))
    committed = []
    head = _git(repo, "rev-parse", "HEAD").stdout.strip()
    if head and head != pre_head:
        committed = [p for p in _git(repo, "diff", "--name-only", pre_head, head)
                     .stdout.splitlines() if p.strip()]
    return tree, committed


def _move_out(estate_root: Path, repo: Path, rel: str, stamp: str, key: str) -> str | None:
    src = repo / rel
    if not src.is_file():
        return None
    dest = _state_dir(estate_root) / f"{key}-{stamp}.draft.md"
    dest.parent.mkdir(parents=True, exist_ok=True)
    src.replace(dest)
    return dest.as_posix()


def commit_draft(repo: Path, rel: str, message: str, mdllm: list[str]) -> tuple[bool, str]:
    """Commit the one draft file through the repository's own hooks (never
    around them). One repair is allowed, the one the dispatch rules allow:
    rebuild a generated index the floor names as drifted, then retry."""
    env = dict(os.environ, MDLLM_UNATTENDED="1")
    msg_file = repo / ".git" / "MDLLM_LOOKBACK_MSG" if (repo / ".git").is_dir() else None
    if msg_file is None:
        gd = _git(repo, "rev-parse", "--git-dir").stdout.strip()
        msg_file = (repo / gd).resolve() / "MDLLM_LOOKBACK_MSG"
    msg_file.write_text(message, encoding="utf-8")
    try:
        _git(repo, "add", "--", rel, env=env)
        last = ""
        for attempt in range(2):
            r = _git(repo, "commit", "-F", str(msg_file), env=env)
            if r.returncode == 0:
                return True, _git(repo, "rev-parse", "--short", "HEAD").stdout.strip()
            last = (r.stdout + "\n" + r.stderr).strip()
            signals = sorted(set(re.findall(r"--signal[ =]([a-z-]+)", last)))
            if attempt or not signals:
                break
            for sig in signals:
                subprocess.run([*mdllm, "index", str(repo.resolve()), "rebuild", "--staged",
                                "--signal", sig], cwd=repo, capture_output=True, env=env)
            # `rebuild --staged` reads the staged view and writes the index
            # files; staging what it wrote is the commit's to do.
            _git(repo, "add", "-u", "--", "things/_index", env=env)
        _git(repo, "rm", "--cached", "-q", "--", rel)
        lines = [ln.strip() for ln in last.splitlines() if ln.strip()]
        named = [ln for ln in lines if ln.startswith("- **")] or lines
        return False, (named[0] if named else "commit refused")[:300]
    finally:
        try:
            msg_file.unlink()
        except OSError:
            pass


def _mdllm(estate_root: Path) -> list[str]:
    return [sys.executable, str((estate_root / "tools" / "mdllm.py").resolve())]


def _counts(verdicts: dict[str, str]) -> str:
    return ", ".join(f"{v} {sum(1 for x in verdicts.values() if x == v)}"
                     for v in lookback.VERDICTS)


def run_one(estate_root: Path, repo: Path, *, harness: str, model: str | None,
            timeout_minutes: int, dry_run: bool, today: dt.date,
            transcripts_base: Path | None = None, launcher=None) -> dict:
    """One repository's look-back, end to end. Returns what happened."""
    rel_repo = _rel(estate_root, repo)
    key = _key(rel_repo)
    marker = read_marker(estate_root, rel_repo)
    since = lookback.period_start_for(repo, last_run(marker), today)
    ev = lookback.gather(repo, since, today, transcripts_base)
    rel = lookback.draft_path(repo, today)
    mdllm = _mdllm(estate_root)
    mdllm_cmd = " ".join(f'"{Path(p).as_posix()}"' for p in mdllm)
    public = (repo.resolve() == estate_root.resolve())
    payload = lookback.compose_payload(ev, rel, mdllm_cmd, public)
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    sd = _state_dir(estate_root)
    sd.mkdir(parents=True, exist_ok=True)
    payload_path = sd / f"{key}-{stamp}.payload.md"
    payload_path.write_text(payload, encoding="utf-8")
    info = {"repo": rel_repo, "items": len(ev.items), "commits": ev.commit_total,
            "transcripts": len(ev.transcripts), "payload": payload_path.as_posix(),
            "payload_chars": len(payload), "period_start": since.isoformat()}
    if dry_run:
        info["state"] = "dry-run"
        return info

    pre_head = ev.head
    cmd = harness_command(harness, model, repo)
    run = launcher or launch
    code, out, err = run(cmd, payload, repo, timeout_minutes * 60, harness)
    log_path = sd / f"{key}-{stamp}.log"
    log_path.write_text(f"launch: {' '.join(cmd)}  < {payload_path}\n"
                        f"exit: {code}\n--- stdout\n{out}\n--- stderr\n{err}\n",
                        encoding="utf-8")
    usage = usage_of(out) if harness != "codex" else {}
    info.update(usage=usage, log=log_path.as_posix(), exit=code)
    low = (out + err).lower()
    if code is not None and code != 0 and any(k in low for k in AUTH_MARKERS):
        # Never ran: the marker is not moved, so tomorrow's tick tries again.
        info["state"] = "sign-in"
        moved = _move_out(estate_root, repo, rel, stamp, key)
        write_result(estate_root, LOOKBACK_JOB, "failed", [
            f"Look-back for `{rel_repo}` did not run: the harness could not sign in "
            f"under the scheduler's user (exit {code}).",
            "It is retried at the next scheduled run."], repo=rel_repo,
            body=f"Launch log: `{log_path.as_posix()}`" + (f"\nPartial draft kept at `{moved}`." if moved else ""))
        return info

    tree, committed = _changed_since(repo, pre_head)
    extra_tree = [p for p in tree if p != rel]
    extra_commits = [p for p in committed if p != rel]
    draft_file = repo / rel
    problems: list[str] = []
    verdicts: dict[str, str] = {}
    if code is None:
        problems.append(f"the session ran past {timeout_minutes} minutes and was stopped")
    elif code != 0:
        problems.append(f"the session exited {code}")
    if extra_commits:
        problems.append("the session committed beyond its one file: "
                        + ", ".join(f"`{p}`" for p in extra_commits[:5]))
    if extra_tree:
        problems.append("the session changed more than its one file: "
                        + ", ".join(f"`{p}`" for p in extra_tree[:5]))
    if not draft_file.is_file() and rel not in committed:
        problems.append(f"no draft was written at `{rel}`")
    if draft_file.is_file():
        check = lookback.verify_draft(draft_file.read_text(encoding="utf-8"),
                                      ev.items, ev.transcript_text())
        verdicts = check.verdicts
        problems += check.problems

    commit = None
    kept = None
    if not problems and rel in committed:
        commit = _git(repo, "rev-parse", "--short", "HEAD").stdout.strip()
    elif not problems:
        message = (f"retrospective: look-back draft {since.isoformat()} → {today.isoformat()} — "
                   f"{len(ev.items)} items, verdicts proposed, none applied\n\n"
                   "Written by the scheduled run's look-back (mdllm dispatch-jobs). "
                   "It changes no status, disposition or promotion: every verdict is a "
                   "proposal for the operator to rule on in chat, and completing the "
                   "retrospective is an attended act.\n\n"
                   f"Proposed: {_counts(verdicts)}.\n")
        ok, what = commit_draft(repo, rel, message, mdllm)
        if ok:
            commit = what
        else:
            problems.append(f"the commit was refused: {what}")
    if problems and not extra_tree and not extra_commits and rel not in committed:
        kept = _move_out(estate_root, repo, rel, stamp, key)

    status = "ok" if not problems else ("partial" if kept else "failed")
    est_draft = f"{rel_repo}/{rel}" if rel_repo != "." else rel
    tokens = usage.get("total_tokens")
    cost = usage.get("total_cost_usd")
    if tokens:
        fresh = usage.get("input_tokens", 0) + usage.get("cache_creation_input_tokens", 0)
        cost_line = ((f"Cost: ${cost:.2f} — " if isinstance(cost, (int, float)) else "Cost: ")
                     + f"{usage.get('output_tokens', 0):,} output, {fresh:,} new input, "
                     f"{usage.get('cache_read_input_tokens', 0):,} cached input tokens.")
    else:
        cost_line = "Cost: not reported by the harness."
    expiring = credential_warning(usage, today)
    if not problems:
        summary = [f"Look-back drafted for `{rel_repo}` ({since.isoformat()} → {today.isoformat()}): "
                   f"{len(ev.items)} items, each with a proposed verdict.",
                   f"Proposed: {_counts(verdicts)}.",
                   "Nothing applied: rule on the verdicts in chat; completing it is attended.",
                   cost_line]
        if expiring:
            summary.append(expiring)
    else:
        summary = [f"Look-back for `{rel_repo}` did not finish cleanly: {problems[0]}."]
        if len(problems) > 1:
            summary.append(f"Also: {problems[1]}.")
        summary.append(f"The draft is kept outside the tree at `{kept}`." if kept
                       else "Look at the repository before the next run works it.")
        summary.append(expiring or cost_line)
    body_lines = [f"- period: {since.isoformat()} → {today.isoformat()}",
                  f"- items: {len(ev.items)} ({sum(i.kind == 'promotion' for i in ev.items)} promotions)",
                  f"- commits in the period: {ev.commit_total}",
                  f"- transcripts read: {len(ev.transcripts)} of {ev.transcript_sessions_seen}",
                  f"- launch text: `{payload_path.as_posix()}` ({len(payload):,} characters)",
                  f"- launch log: `{log_path.as_posix()}`"]
    if commit:
        body_lines.append(f"- committed as `{commit}` in `{rel_repo}`")
    if usage:
        body_lines.append("- usage: " + ", ".join(f"{k} {v}" for k, v in usage.items() if k != "reply"))
    body_lines += [f"- problem: {p}" for p in problems]
    if status == "ok":
        # A look-back that landed makes an earlier one for the same repository
        # that did not land moot; it moves to results/seen/ like an ack.
        for r in _waiting_for(estate_root, LOOKBACK_JOB, rel_repo):
            ack(estate_root, r.name)
    write_result(estate_root, LOOKBACK_JOB, status, summary[:5],
                 draft=est_draft if commit else None, repo=rel_repo,
                 body="\n".join(body_lines))
    write_marker(estate_root, rel_repo, {"last_run": today.isoformat(), "status": status,
                                         "draft": rel if commit else None,
                                         "commit": commit, "period_start": since.isoformat()})
    info.update(state=status, problems=problems, commit=commit, verdicts=verdicts, kept=kept)
    return info


def run_lookbacks(estate_root: Path, scope: list[str] | None, *, harness: str = "claude",
                  model: str | None = None, max_runs: int = DEFAULT_MAX_LOOKBACKS,
                  timeout_minutes: int = DEFAULT_TIMEOUT_MINUTES, dry_run: bool = False,
                  force: list[str] | None = None, transcripts_base: Path | None = None,
                  launcher=None) -> list[dict]:
    today = clock.today()
    estate_root = Path(estate_root).resolve()
    repos = [estate_root] + scope_repos(estate_root, scope)
    forced = {_rel(estate_root, estate_root / f) for f in (force or [])}
    queue = []
    for repo in repos:
        rel = _rel(estate_root, repo)
        marker = read_marker(estate_root, rel)
        if rel in forced or is_due(marker, today):
            queue.append((last_run(marker) or dt.date.min, rel, repo))
    queue.sort()
    done: list[dict] = []
    for _, rel, repo in queue:
        if len([d for d in done if d.get("state") not in ("skipped",)]) >= max_runs:
            done.append({"repo": rel, "state": "deferred"})
            continue
        reasons = skip_reasons(repo_state(repo))
        if reasons:
            if not dry_run:
                note_skip(estate_root, rel, reasons, "its look-back is due and did not run")
            done.append({"repo": rel, "state": "skipped", "reasons": reasons})
            continue
        done.append(run_one(estate_root, repo, harness=harness, model=model,
                            timeout_minutes=timeout_minutes, dry_run=dry_run, today=today,
                            transcripts_base=transcripts_base, launcher=launcher))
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
    try:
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
                if r.get("state") == "dry-run":
                    extra = (f", {r['items']} items, {r['commits']} commits, "
                             f"{r['transcripts']} transcripts, launch text "
                             f"{r['payload_chars']:,} chars at {r['payload']}")
                print(f"dispatch-jobs: look-back `{r['repo']}` — {r.get('state')}{extra}")
            if not results:
                print("dispatch-jobs: no look-back due")
    except DispatchPayloadRefused as refusal:
        print(f"mdllm: dispatch-jobs refused — {refusal}", file=sys.stderr)
        return 2
    return 0
