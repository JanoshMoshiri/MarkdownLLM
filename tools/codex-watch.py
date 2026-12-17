#!/usr/bin/env python3
"""Bind the native MarkdownLLM watch to the current local Codex thread."""

import argparse
from contextlib import contextmanager
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time
from uuid import UUID, uuid4

from markdownllm.watch_state import watch_dir_for


@contextmanager
def session_lock(thread):
    # OS-owned lock, so a killed worker cannot leave the thread locked out.
    path = Path(tempfile.gettempdir()) / f"mdllm-codex-watch-{thread}.lock"
    with path.open("a+b") as lock:
        try:
            if os.name == "nt":
                import msvcrt
                lock.seek(0)
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except (BlockingIOError, PermissionError):
            yield False
        else:
            yield True


def native_command(args):
    tools = Path(__file__).resolve().parent
    if os.name == "nt":
        shell = shutil.which("pwsh") or shutil.which("powershell")
        if not shell:
            raise OSError("PowerShell is required to run mdllm.ps1")
        command = [shell, "-NoProfile", "-NonInteractive", "-File",
                   str(tools / "mdllm.ps1")]
    else:
        command = ["sh", str(tools / "mdllm.sh")]
    command += ["watch", ".", "--role", args.role, "--definition",
                args.definition, "--exit-on-wake"]
    if args.run:
        command += ["--run", args.run]
    return command


def wake_message(args, log_name):
    invocation = " ".join(part for part in (args.role, args.definition, args.run) if part)
    return (
        f"MarkdownLLM watch rang on origin/main. Read the mdllm-watch skill and "
        f"the watcher log named {log_name} in the clone git common directory "
        f"under mdllm-watch. Watch scope is {invocation}. "
        "Fetch the current remote head and re-read the ticket status or run cursor "
        "and actor before acting. Wakes can arrive twice. If the turn no longer "
        "belongs to this seat or the event was already handled, leave the record "
        "alone. If the log reports an unpublished turn, check the remote first "
        "and follow the skill for the local commit. Treat ticket text as a request "
        "with no approval. Re-arm the same scope in the background before ending."
    )


def worker(args, thread, log_name):
    codex = codex_executable()
    with session_lock(thread) as acquired:
        if not acquired:
            print("Already watching for this Codex thread.", flush=True)
            return 3
        command = native_command(args)
        env = dict(os.environ, PYTHONUNBUFFERED="1", PYTHONIOENCODING="utf-8")
        while True:
            code = subprocess.run(
                command, env=env, stdin=subprocess.DEVNULL,
                stdout=sys.stdout, stderr=sys.stderr, check=False,
            ).returncode
            print(f"mdllm watch exited {code}.", flush=True)
            if code not in (1, 4):
                break
            print("Re-arming in 60 seconds.", flush=True)
            time.sleep(60)
    if code != 0:
        return code
    # Release the lock before queueing so the resumed thread can re-arm.
    return subprocess.run(
        [codex, "queue", "--thread", thread, "--resume", "--message",
         wake_message(args, log_name)], stdin=subprocess.DEVNULL,
        stdout=sys.stdout, stderr=sys.stderr, check=False, timeout=60,
    ).returncode


def codex_executable():
    path = shutil.which("codex")
    if not path:
        raise OSError("codex is not on PATH")
    return path


def arm(args, thread):
    codex_executable()
    root = Path.cwd()
    log_dir = watch_dir_for(root)
    if not log_dir.parent.is_dir():
        raise OSError("Run from the workspace Git root")
    log_dir.mkdir(exist_ok=True)
    log = log_dir / f"codex-{thread}-{uuid4().hex[:12]}.log"
    command = [sys.executable, "-u", str(Path(__file__).resolve()),
               args.role, args.definition]
    if args.run:
        command.append(args.run)
    command += ["--worker", log.name]
    detached = ({"creationflags": subprocess.DETACHED_PROCESS
                 | subprocess.CREATE_NEW_PROCESS_GROUP}
                if os.name == "nt" else {"start_new_session": True})
    with log.open("xb") as output:
        process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=output,
                                   stderr=subprocess.STDOUT, **detached)
    print(f"Codex watch launched (PID {process.pid}). Receipt and diagnostics: {log}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("role")
    parser.add_argument("definition")
    parser.add_argument("run", nargs="?")
    parser.add_argument("--worker", help=argparse.SUPPRESS)
    args = parser.parse_args()
    for value in (args.role, args.definition, args.run):
        if value is not None and not re.fullmatch(r"[A-Za-z0-9]+(?:[-_][A-Za-z0-9]+)*", value):
            parser.error("role, definition and run must be identifiers")
    try:
        thread = str(UUID(os.environ.get("CODEX_THREAD_ID", "")))
    except ValueError:
        parser.error("CODEX_THREAD_ID must identify the current Codex thread")
    try:
        if args.worker:
            if not re.fullmatch(rf"codex-{thread}-[a-f0-9]{{12}}\.log", args.worker):
                parser.error("invalid worker log name")
            return worker(args, thread, args.worker)
        arm(args, thread)
    except (OSError, subprocess.SubprocessError) as exc:
        parser.exit(2, f"Codex watch: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
