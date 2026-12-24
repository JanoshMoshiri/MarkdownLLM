"""A check a workspace keeps for itself (the-learning-loop.md → The Climb).

A lesson whose words did not hold becomes a small program that refuses the
mistake, and the words leave the always-loaded file. It is declared where the
rule already was, in AGENTS.md's `hard_hooks`:

    - {hook: pre-commit, run: checks/<id>, from: <id>}

The rule itself is the first line of check.py's docstring, because AGENTS.md
is loaded every session (an entry's own `rule:` serves where there is none).

`checks/<id>/check.py` is called with one argument, a folder, and nothing
else is promised to it. At `pre-commit` the folder holds the staged version of
every added or changed file at its repository path, and `.deleted` lists the
deleted ones; at `commit-msg` it holds the one file COMMIT_MSG, as git will
record it. Exit 0 lets the commit through; any other exit refuses it and its
output is shown as it is, so the guidance arrives when the rule is broken and
not before. A check that is missing, crashes or runs past the limit refuses
too, and is named as one that could not run: a crash must never read as a
caught mistake.

`checks/<id>/bad/<case>/` and `good/<case>/` are folders of the same shape:
past mistakes it must refuse and work it must let through. They are what
makes a check trustworthy, so a new or changed one is proved over them
before the commit that carries it. Nothing under checks/ is put in front of a
check at `pre-commit`: a kept mistake, or a script naming the word it forbids,
would refuse its own commit.

A merge git completes by itself runs no pre-commit hook, so the message route
asks the pre-commit checks too while a merge is in progress.

**This module runs code a workspace carries, so who may call it is the
boundary.** A workspace can come from anywhere. A check is executed only from
the git hooks a person installed (`precommit`, and `boundary --message` for
the commit message) and by `mdllm checks` typed by hand. Never from validate,
session start, coherence or any other read of a workspace; where doctor and
install-hook execute the hook to test it, `precommit` leaves this leg out.
test_checks.py pins both the importers and the behaviour.
"""

from __future__ import annotations

import ast
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace
from pathlib import Path, PurePosixPath

from .model import CHECKS_DIR, parse_frontmatter
from .repository_view import (RepositoryView, RepositoryViewError,
                              RepositoryViewMode)

HOOKS = ("pre-commit", "commit-msg")
SCRIPT = "check.py"
CASES = ("bad", "good")
DELETED = ".deleted"
MESSAGE = "COMMIT_MSG"
TIME_LIMIT = 20     # seconds, each check
_WORKERS = 4

_RUN = re.compile(rf"^{CHECKS_DIR}/([A-Za-z0-9][A-Za-z0-9._-]*)$")
# A declaration standing where it is not read as one.
_KEY = re.compile(r"""^\s*['"]?hard_hooks['"]?\s*:""", re.MULTILINE)
_LOST = re.compile(rf"""\brun['"]?\s*:\s*['"]?{CHECKS_DIR}\b""", re.IGNORECASE)
_SCISSORS = re.compile(rb"^(\S+) -{24} >8 -{24}\r?$", re.MULTILINE)
_COMMENT_CHARS = b"#;@!$%^&|:"   # what core.commentChar=auto picks from

# The check runs under this shim so an uncaught exception (Python's own exit
# for one is 1, the same as a refusal) comes back as a code of its own, and
# every refusal as 1 (Windows would hand back -1 as 4294967295). The
# standard modules are imported before the script's folder joins the path,
# and the repository root never does.
_CRASHED = 97
_SHIM = f"""
import sys
if sys.path and sys.path[0] == "":
    sys.path.pop(0)
import os, runpy, traceback
sys.argv = sys.argv[1:]
sys.path.insert(0, os.path.dirname(sys.argv[0]))
try:
    runpy.run_path(sys.argv[0], run_name="__main__")
except SystemExit as exc:
    if exc.code is not None and not isinstance(exc.code, int):
        print(exc.code, file=sys.stderr)
    sys.exit(0 if exc.code is None or exc.code == 0 else 1)
except BaseException:
    sys.stdout.flush()
    traceback.print_exc()
    sys.stderr.flush()
    os._exit({_CRASHED})
"""


@dataclass(frozen=True)
class Check:
    """One `hard_hooks` entry that carries `run:`."""
    id: str
    hook: str
    rule: str            # the entry's own, until `_with_rules` reads the script
    source: str = ""     # the entry's `from:`


@dataclass(frozen=True)
class Outcome:
    refused: bool
    output: str = ""
    could_not_run: str = ""   # why, when it did not give an answer

    @property
    def passed(self) -> bool:
        return not self.refused and not self.could_not_run


# ------------------------------------------------------------ the declaration


def declared_checks(agents_text: str) -> tuple[list[Check], list[str]]:
    """(checks, problems) from an AGENTS.md text. An entry without `run:` is
    not this module's. A `run:` entry that cannot be honoured is a problem,
    never skipped: a rule its words have left must not go quietly unheld."""
    # Some editors save a byte-order mark; one saved as UTF-16 is all NULs.
    agents_text = agents_text.removeprefix("\ufeff")
    meta, _, err = parse_frontmatter(agents_text, source="AGENTS.md")
    if meta is None:
        opening = agents_text.replace("\0", "").split("```", 1)[0]
        if _KEY.search(opening) and _LOST.search(opening):
            return [], [f"AGENTS.md cannot be read ("
                        f"{err or 'it must be UTF-8 and open with ---'})"]
        return [], []
    entries = meta.get("hard_hooks")
    if not isinstance(entries, list):
        return [], (["`hard_hooks` in AGENTS.md must be a list"]
                    if _LOST.search(str(entries)) else [])
    checks: list[Check] = []
    problems: list[str] = []
    for entry in entries:
        if not isinstance(entry, dict) or "run" not in entry:
            if _LOST.search(str(entry)):
                problems.append(f"a `hard_hooks` entry hides its `run:`: {entry}")
            continue
        run = str(entry["run"])
        rule = " ".join(str(entry.get("rule") or "").split())
        match = _RUN.match(run)
        if not match:
            problems.append(f"`run: {run}` must be {CHECKS_DIR}/<id>")
        elif entry.get("hook") not in HOOKS:
            problems.append(f"`run: {run}` needs `hook:` "
                            f"{' or '.join(HOOKS)}, not {entry.get('hook')!r}")
        else:
            checks.append(Check(match.group(1), entry["hook"], rule,
                                str(entry.get("from") or "")))
    return checks, problems


def _git(root: Path, *args: str) -> bytes | None:
    out = subprocess.run(["git", *args], cwd=root, capture_output=True)
    return out.stdout if out.returncode == 0 else None


def _agents_at(root: Path, treeish: str) -> str:
    """AGENTS.md at a tree or commit, or in the index when `treeish` is ''."""
    raw = _git(root, "cat-file", "blob", f"{treeish}:AGENTS.md")
    return (raw or b"").decode("utf-8", errors="replace")


def declares_checks(root: Path, treeish: str = "") -> bool:
    """Has this candidate any `run:` entry? One git read, so a repository
    without one never pays for an interpreter."""
    checks, problems = declared_checks(_agents_at(root, treeish))
    return bool(checks or problems)


# ------------------------------------------------------------ the files


def _check_files(view: RepositoryView) -> dict[str, PurePosixPath]:
    """{path under checks/: its logical path}. The worktree is walked here
    rather than by the view, which prunes folder names a case may hold."""
    prefix = CHECKS_DIR + "/"
    if view.mode is RepositoryViewMode.WORKTREE:
        base = view.root / CHECKS_DIR
        found = (p.relative_to(view.root) for p in base.rglob("*")
                 if p.is_file() and "__pycache__" not in p.parts)
        paths = [PurePosixPath(p.as_posix()) for p in found]
    else:
        paths = [p for p in view.list_paths() if p.as_posix().startswith(prefix)]
    return {p.as_posix()[len(prefix):]: p for p in sorted(paths)}


def _with_rules(view: RepositoryView, checks: list[Check]
                ) -> tuple[list[Check], list[str]]:
    """Each check with the rule its script states, read and never imported.
    One with no script, or no rule anywhere, is a problem."""
    files = _check_files(view)
    named: list[Check] = []
    problems: list[str] = []
    for check in checks:
        place = f"{check.id}/{SCRIPT}"
        if place not in files:
            problems.append(f"{CHECKS_DIR}/{place} is not in the repository "
                            "(is it staged?)")
            continue
        said, why = None, "states no rule: make it the first line of its docstring"
        try:
            said = ast.get_docstring(ast.parse(view.read_bytes(files[place])))
        except (SyntaxError, ValueError) as exc:
            why = f"cannot be read ({exc})"
        rule = (said or "").strip().split("\n", 1)[0].strip() or check.rule
        if rule:
            named.append(replace(check, rule=rule))
        else:
            problems.append(f"{CHECKS_DIR}/{place} {why}")
    return named, problems


def _is_case(under: str) -> bool:
    parts = under.split("/")
    return len(parts) > 2 and parts[1] in CASES


def _write_out(view: RepositoryView, wanted: dict[str, PurePosixPath],
               folder: Path) -> None:
    """Write each logical file's exact bytes at its place under `folder`."""
    folder.mkdir(parents=True, exist_ok=True)
    view.prefetch(wanted.values())
    for place, logical in wanted.items():
        target = folder.joinpath(*place.split("/"))
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(view.read_bytes(logical))


def _write_scripts(view: RepositoryView, folder: Path) -> None:
    """The checks as the candidate holds them, not as the worktree does: what
    is staged is what is proved, run and committed."""
    _write_out(view, {place: p for place, p in _check_files(view).items()
                      if not _is_case(place)}, folder)


def _staged_changes(root: Path, view: RepositoryView) -> dict[str, str]:
    """{path: status letter} between HEAD and the candidate. A rename is a
    deletion and an addition."""
    if _git(root, "rev-parse", "--verify", "-q", "HEAD") is None:
        return {p.as_posix(): "A" for p in view.list_paths()}
    raw = _git(root, "diff-tree", "-r", "-z", "--no-renames", "--name-status",
               "HEAD", str(view.tree_sha))
    if raw is None:
        raise RepositoryViewError("git could not compare the candidate with HEAD")
    fields = raw.decode("utf-8", errors="surrogateescape").split("\0")
    return dict(zip(fields[1::2], fields[0::2]))


def _write_staged(view: RepositoryView, changes: dict[str, str],
                  folder: Path) -> None:
    kept = {path: status for path, status in changes.items()
            if not path.startswith(CHECKS_DIR + "/")}
    present = {p.as_posix() for p in view.list_paths()}   # no submodules
    _write_out(view, {path: PurePosixPath(path)
                      for path, status in kept.items()
                      if status != "D" and path in present and path != DELETED},
               folder)
    deleted = sorted(path for path, status in kept.items() if status == "D")
    if deleted:
        (folder / DELETED).write_bytes(
            "".join(f"{p}\n" for p in deleted)
            .encode("utf-8", errors="surrogateescape"))


# ------------------------------------------------------------ running one


def _as_recorded(root: Path, raw: bytes) -> bytes:
    """The message git will record from this file: `git commit -v` leaves the
    whole diff in it, and an editor leaves git's comment lines."""
    edited = os.environ.get("GIT_EDITOR") != ":"   # git's own sign of no editor
    if edited and (cut := _SCISSORS.search(raw)):
        mark, raw = cut.group(1), raw[:cut.start()]
    else:
        mark = raw.rstrip().rpartition(b"\n")[2][:1]   # git's template is last
    mode = (_git(root, "config", "commit.cleanup") or b"").decode().strip()
    if mode == "verbatim":
        return raw
    command = ["stripspace"]
    if mode == "strip" or edited and mode in ("", "default"):
        command.append("--strip-comments")
        char = _git(root, "config", "core.commentChar") or b""
        if char.strip() == b"auto":
            mark = mark if mark and mark in _COMMENT_CHARS else b"#"
            command[:0] = ["-c", f"core.commentChar={mark.decode()}"]
    done = subprocess.run(["git", *command], cwd=root, input=raw,
                          capture_output=True)
    if done.returncode:
        raise RepositoryViewError("git could not clean the commit message")
    return done.stdout


def _run(root: Path, scripts: Path, check_id: str, folder: Path) -> Outcome:
    script = scripts / check_id / SCRIPT
    if not script.is_file():
        return Outcome(False, could_not_run=f"{CHECKS_DIR}/{check_id}/{SCRIPT} "
                       "is not in the repository (is it staged?)")
    env = dict(os.environ, PYTHONUTF8="1", PYTHONIOENCODING="utf-8:replace",
               PYTHONDONTWRITEBYTECODE="1")
    # A file, not a pipe: something the check started could hold a pipe open
    # past the limit and hang the commit.
    with tempfile.TemporaryFile() as said:
        try:
            code = subprocess.run(
                [sys.executable, "-c", _SHIM, str(script), str(folder)],
                cwd=root, env=env, stdin=subprocess.DEVNULL, stdout=said,
                stderr=subprocess.STDOUT, timeout=TIME_LIMIT).returncode
            why = ("" if 0 <= code <= 255 and code != _CRASHED
                   else "it crashed")
        except subprocess.TimeoutExpired:
            code, why = 1, f"it ran past {TIME_LIMIT} seconds"
        except OSError as exc:
            code, why = 1, str(exc)
        said.seek(0)
        output = said.read().decode("utf-8", errors="replace")
    output = output.replace("\r\n", "\n").rstrip()
    return Outcome(code != 0 and not why, output, why)


def _scratch():
    return tempfile.TemporaryDirectory(prefix="mdc-", ignore_cleanup_errors=True)


def _report(check: Check, outcome: Outcome) -> None:
    if outcome.could_not_run:
        print(f"{CHECKS_DIR}/{check.id} could not run: {outcome.could_not_run}. "
              f"It holds: {check.rule}")
        if outcome.output:
            print(outcome.output)
    else:
        print(outcome.output or f"Refused by {CHECKS_DIR}/{check.id}: {check.rule}")


def _run_all(root: Path, scripts: Path, checks: list[Check],
             folder: Path) -> bool:
    """Run each check over one folder; print what did not pass."""
    with ThreadPoolExecutor(max_workers=_WORKERS) as pool:
        outcomes = list(pool.map(
            lambda c: _run(root, scripts, c.id, folder), checks))
    for check, outcome in zip(checks, outcomes):
        if not outcome.passed:
            _report(check, outcome)
    return all(o.passed for o in outcomes)


# ------------------------------------------------------------ the proof


def prove(root: Path, view: RepositoryView, check_id: str,
          scripts: Path, work: Path) -> tuple[list[str], int, int]:
    """(faults, bad cases, good cases): every bad case refused, every good
    one let through, at least one bad one. No faults is proved."""
    files = _check_files(view)
    cases: dict[tuple[str, str], dict[str, PurePosixPath]] = {}
    faults: list[str] = []
    for under, logical in files.items():
        parts = under.split("/")
        if parts[0] != check_id or not _is_case(under):
            continue
        if len(parts) < 4:
            faults.append(f"{under} is not inside a case folder")
            continue
        cases.setdefault((parts[1], parts[2]), {})["/".join(parts[3:])] = logical
    count = {kind: sum(1 for k, _ in cases if k == kind) for kind in CASES}
    if not count["bad"]:
        faults.append(f"no case in {CHECKS_DIR}/{check_id}/bad/: keep the "
                      "mistake it must refuse")

    def one(item) -> str | None:
        number, ((kind, name), wanted) = item
        folder = work / check_id / str(number)   # short: Windows path length
        _write_out(view, wanted, folder)
        outcome = _run(root, scripts, check_id, folder)
        if outcome.could_not_run:
            return (f"{kind}/{name}: could not run, {outcome.could_not_run}"
                    + (f"\n{outcome.output}" if outcome.output else ""))
        if outcome.refused == (kind == "bad"):
            return None
        return (f"bad/{name} was let through" if kind == "bad"
                else f"good/{name} was refused"
                + (f":\n{outcome.output}" if outcome.output else ""))

    with ThreadPoolExecutor(max_workers=_WORKERS) as pool:
        faults.extend(f for f in pool.map(one, enumerate(cases.items())) if f)
    return faults, count["bad"], count["good"]


def _prove_and_say(root: Path, view: RepositoryView, ids: list[str],
                   scripts: Path, work: Path, quiet: bool = False) -> set[str]:
    """The ids that did not prove, each printed with why."""
    failed: set[str] = set()
    for check_id in ids:
        faults, bad, good = prove(root, view, check_id, scripts, work)
        if faults:
            failed.add(check_id)
            print(f"{CHECKS_DIR}/{check_id} is NOT proved "
                  f"(`mdllm checks . --prove {check_id}`):")
            for fault in faults:
                print(f"- {fault}")
        elif not quiet:
            print(f"{CHECKS_DIR}/{check_id} is proved: {bad} bad refused, "
                  f"{good} good let through")
    return failed


def _to_prove(root: Path, checks: list[Check],
              changes: dict[str, str]) -> list[str]:
    """The declared checks this commit adds or changes: their own files, a
    file they may share under checks/, or the entry that puts them to work."""
    ids = list(dict.fromkeys(c.id for c in checks))
    touched: set[str] = set()
    for path in changes:
        if not path.startswith(CHECKS_DIR + "/"):
            continue
        owner = path.split("/")[1]
        touched |= {owner} if owner in ids else set(ids)
    if "AGENTS.md" in changes:
        before, _ = declared_checks(_agents_at(root, "HEAD"))
        known = {(c.id, c.hook) for c in before}
        touched |= {c.id for c in checks if (c.id, c.hook) not in known}
    return [i for i in ids if i in touched]


# ------------------------------------------------------------ the two hooks


def _say_problems(problems: list[str]) -> None:
    for problem in problems:
        print(f"A check of this workspace could not run: {problem}")


def refuse_staged(root: Path) -> int:
    """The pre-commit leg: prove what is new, then ask every check."""
    view = RepositoryView.index(root)
    checks, problems = declared_checks(_agents_at(root, str(view.tree_sha)))
    checks, unnamed = _with_rules(view, checks)
    problems += unnamed
    _say_problems(problems)
    if not checks:
        return 1 if problems else 0
    changes = _staged_changes(root, view)
    with _scratch() as tmp:
        scripts, work, staged = (Path(tmp) / n for n in ("c", "w", "s"))
        _write_scripts(view, scripts)
        unproved = _prove_and_say(root, view, _to_prove(root, checks, changes),
                                  scripts, work, quiet=True)
        asked = [c for c in checks
                 if c.hook == "pre-commit" and c.id not in unproved]
        clean = True
        if asked:
            _write_staged(view, changes, staged)
            clean = _run_all(root, scripts, asked, staged)
    return 0 if clean and not unproved and not problems else 1


def refuse_message(root: Path, message: Path) -> int:
    """The commit-msg half, reached through `boundary --message` because the
    installed hook already calls that and its bytes do not change."""
    checks, problems = declared_checks(_agents_at(root, ""))
    if not checks and not problems:
        return 0
    try:
        if _git(root, "rev-parse", "-q", "--verify", "MERGE_HEAD") is not None:
            if refuse_staged(root):
                return 1
        view = RepositoryView.index(root)
        asked, unnamed = _with_rules(
            view, [c for c in checks if c.hook == "commit-msg"])
        problems += unnamed
        _say_problems(problems)
        clean = True
        if asked:
            with _scratch() as tmp:
                scripts, folder = Path(tmp) / "c", Path(tmp) / "m"
                _write_scripts(view, scripts)
                folder.mkdir()
                (folder / MESSAGE).write_bytes(
                    _as_recorded(root, message.read_bytes()))
                clean = _run_all(root, scripts, asked, folder)
    except (OSError, RepositoryViewError) as exc:
        print(f"This workspace's checks could not run: {exc}")
        return 1
    return 0 if clean and not problems else 1


# ------------------------------------------------------------ by hand


def _cell(text: str) -> str:
    return text.replace("|", "\\|") or "-"


def _table(root: Path, checks: list[Check], problems: list[str],
           declared: set[str]) -> int:
    """Rule and holder side by side. Runs nothing."""
    if checks:
        print("| Rule | Runs at | Held by | From |\n|---|---|---|---|")
        for c in checks:
            print(f"| {_cell(c.rule)} | {c.hook} | {CHECKS_DIR}/{c.id} | "
                  f"{_cell(c.source)} |")
    elif not problems:
        print("No rule here is held by a check of its own.")
    for problem in problems:
        print(f"Not held: {problem}")
    for script in sorted((root / CHECKS_DIR).glob(f"*/{SCRIPT}")):
        if script.parent.name not in declared:
            print(f"Not run: {CHECKS_DIR}/{script.parent.name} has no "
                  "`hard_hooks` entry in AGENTS.md")
    return 1 if problems else 0


def _prove_by_hand(root: Path, asked: str, checks: list[Check],
                   problems: list[str]) -> int:
    """Prove the worktree's checks: the draft, before it is staged."""
    ids = ([asked.replace("\\", "/").rstrip("/").removeprefix(CHECKS_DIR + "/")]
           if asked else list(dict.fromkeys(c.id for c in checks)))
    if asked and not _RUN.match(f"{CHECKS_DIR}/{ids[0]}"):
        print(f"`{asked}` is not the name of a check")
        return 2
    _say_problems(problems)
    if not ids:
        print("No check to prove.")
        return 1 if problems else 0
    view = RepositoryView.worktree(root)
    with _scratch() as tmp:
        scripts, work = Path(tmp) / "c", Path(tmp) / "w"
        _write_scripts(view, scripts)
        failed = _prove_and_say(root, view, ids, scripts, work)
    return 1 if failed or problems else 0


def cmd_checks(args) -> int:
    root = Path(args.path).resolve()
    try:
        if getattr(args, "staged", False):
            return refuse_staged(root)
        if getattr(args, "message", None):
            return refuse_message(root, Path(args.message))
        agents = root / "AGENTS.md"
        text = (agents.read_text(encoding="utf-8", errors="replace")
                if agents.is_file() else "")
        checks, problems = declared_checks(text)
        declared = {c.id for c in checks}
        checks, unnamed = _with_rules(RepositoryView.worktree(root), checks)
        problems += unnamed
        if getattr(args, "prove", None) is not None:
            return _prove_by_hand(root, args.prove, checks, problems)
        return _table(root, checks, problems, declared)
    except (OSError, ValueError, RepositoryViewError) as exc:
        print(f"This workspace's checks could not run: {exc}")
        return 1
