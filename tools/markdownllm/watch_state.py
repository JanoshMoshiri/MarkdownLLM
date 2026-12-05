"""Where a watch keeps its state and lock, and whether one is running.

Split out of `watch.py` on 2026-12-05 so `ticket send`'s wake-up check can
read a watch's status without importing the watcher itself: `watch` imports
`validation`, which imports `ticket`, so a `ticket -> watch` edge closed an
import cycle. This module is a leaf — git transport only — and `watch`
re-exports every name here, so `from markdownllm.watch import ...` still
works.
"""

from __future__ import annotations

import os
from pathlib import Path

from .git_transport import git_command

LOCAL_TIMEOUT = 20.0   # rev-parse: a local read, never the network

WATCH_DIR = "mdllm-watch"


def _git_common_dir(root: Path) -> Path | None:
    """The clone's common git directory, as git itself reports it.

    `--git-common-dir`, not `--git-dir`. In a linked worktree `--git-dir` is
    that worktree's private folder (`.git/worktrees/<name>`); the common dir
    is the one folder every worktree of the clone shares. The watch's state
    and lock belong there for two reasons. Single-instance is a property of
    the clone, not of one checkout: two worktrees of one seat arming the same
    role would race on one ref exactly as two shells did. And the doorbell on
    `mdllm ticket send` must see a watch armed in *another* worktree of this
    clone — the orchestrator sends from one, the watch runs in another.

    None when git cannot say (not a repository, git missing): the caller
    falls back to `<root>/.git`, the pre-2026-12-05 path.

    A found answer is remembered for the process: a clone's common dir does
    not move under a running command, and the doorbell asks twice.
    """
    key = str(Path(root).resolve())
    if key in _COMMON_DIRS:
        return _COMMON_DIRS[key]
    try:
        r = git_command(root, "rev-parse", "--git-common-dir",
                        timeout=LOCAL_TIMEOUT)
    except OSError:
        return None
    if r is None or r.returncode != 0:
        return None
    out = (r.stdout or "").strip()
    if not out:
        return None
    path = Path(out)
    found = path if path.is_absolute() else (Path(root) / path).resolve()
    _COMMON_DIRS[key] = found
    return found


_COMMON_DIRS: dict[str, Path] = {}


def watch_dir_for(root: Path) -> Path:
    """`<common git dir>/mdllm-watch` — where every watch of this clone keeps
    its state and its lock, whichever worktree armed it."""
    common = _git_common_dir(root)
    return (common if common is not None else Path(root) / ".git") / WATCH_DIR


def watch_slug(definition_id: str, role: str, run_id: str | None) -> str:
    slug = f"{definition_id}.{role}"
    if run_id:
        # A third key. Two reviewers on two runs in one clone are two
        # watchers, and they must not share a state file any more than two
        # roles may — the same collision, one axis over.
        slug = f"{slug}.{run_id}"
    return slug.replace("/", "-")


def seat_dir_name(seat: str) -> str:
    return seat.strip().replace("/", "-").replace("\\", "-")


def process_alive(pid: int) -> bool:
    """Is this pid a live process?

    Deliberately not `os.kill(pid, 0)` on Windows. Python's `os.kill` there
    does not implement signal 0 as a liveness probe — it routes to
    TerminateProcess, so the "check" would kill the very process it was asking
    about. The Win32 path opens a query-only handle instead.
    """
    if pid <= 0:
        return False
    if os.name == "nt":
        import ctypes

        PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
        STILL_ACTIVE = 259
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.OpenProcess(
            PROCESS_QUERY_LIMITED_INFORMATION, False, pid)
        if not handle:
            return False
        try:
            code = ctypes.c_ulong()
            if kernel32.GetExitCodeProcess(handle, ctypes.byref(code)):
                return code.value == STILL_ACTIVE
            return True
        finally:
            kernel32.CloseHandle(handle)
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        # Alive, owned by someone else. Not ours to take.
        return True
    return True


class InstanceLock:
    """One watcher per (definition, role), per clone.

    The state file is keyed per role, which stops two *different* roles
    colliding. It does not stop two instances of the *same* role, and that is
    the failure the sibling loop actually hit: eight orphaned watchers racing
    on one state file, each absorbing the others' events, so the live one saw
    nothing change and stayed silent. State isolation and single-instance are
    two guarantees, not one.

    A lock whose process is gone is stale and is taken. A watcher killed
    without cleanup must not lock its own role out forever.
    """

    def __init__(self, path: Path):
        self.path = path
        self.held = False

    def holder(self) -> int | None:
        """The live pid holding this lock, or None if free or stale."""
        try:
            raw = self.path.read_text(encoding="utf-8").strip()
        except OSError:
            return None
        try:
            pid = int(raw)
        except ValueError:
            return None
        if pid == os.getpid():
            return None
        return pid if process_alive(pid) else None

    def acquire(self) -> int | None:
        """Take the lock, or return the live pid that already holds it."""
        other = self.holder()
        if other is not None:
            return other
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(str(os.getpid()), encoding="utf-8")
            self.held = True
        except OSError:
            # A clone whose .git is read-only still deserves a watcher; it
            # just cannot be guarded. Better an unguarded watch than none.
            pass
        return None

    def release(self) -> None:
        if not self.held:
            return
        try:
            if self.path.read_text(encoding="utf-8").strip() == str(os.getpid()):
                self.path.unlink()
        except OSError:
            pass
        self.held = False

    def __enter__(self) -> "InstanceLock":
        return self

    def __exit__(self, *exc) -> None:
        self.release()


def watch_status(root: Path, definition_id: str, role: str,
                 run_ids: tuple[str, ...] = ()) -> str | None:
    """Is a watch for (definition, role) running in this clone?

    "on" — a lock for it exists in this clone and its pid is alive.
    "off" — this clone shows the watch has run here (a lock or saved state
    for it, in any worktree, under any seat), and no live process holds it.
    None — nothing for it here: the role watches from another machine or
    harness, or has never watched, and this clone cannot tell which.

    Local reads only: one git spawn for the common dir, a directory listing
    and a pid probe — never the network. A watch scoped to a run counts
    only for the runs named; an unscoped one counts for every run.
    """
    stems = {watch_slug(definition_id, role, None)}
    stems.update(watch_slug(definition_id, role, r) for r in run_ids if r)
    folders = [watch_dir_for(root)]
    legacy = Path(root) / ".git" / WATCH_DIR
    if legacy not in folders:
        folders.append(legacy)
    seen = False
    for folder in folders:
        candidates = [folder]
        try:
            candidates += [d for d in folder.iterdir() if d.is_dir()]
        except OSError:
            continue
        for d in candidates:
            for stem in stems:
                if (d / f"{stem}.json").is_file():
                    seen = True
                lock = d / f"{stem}.pid"
                if not lock.is_file():
                    continue
                seen = True
                try:
                    pid = int(lock.read_text(encoding="utf-8").strip())
                except (OSError, ValueError):
                    continue
                if process_alive(pid):
                    return "on"
    return "off" if seen else None
