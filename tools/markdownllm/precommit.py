"""One pre-commit application boundary: the hook's legs, run concurrently.

The generated pre-commit hook freezes one candidate tree, then used to launch
boundary, validation, coherence, and the reconciliation-cue advisory as four
sequential interpreter processes. Every leg reads the same frozen tree, none
mutates anything, and each pays its own interpreter start — so the wall time
was the SUM of four legs when their independence makes it the MAX (the
consolidated remedy's 3C: one transaction implemented as several programs).

Since 2026-12-02 a fifth leg rides with them: the cue gate (`cues --staged
--view index`) — the git hook, not the harness, is where the cue question is
asked (`the-gate-is-git-the-harness-is-convenience-2026-12-02`). Whether its
answer refuses is the repository's git gate (`touchpoints.git_gate_mode`):
undeclared, every repository blocks (ruled 2026-12-13,
`cue-at-creation-2026-12-12`; the workspaces reported from 2026-12-02 until
then); a repository declaring `options: {git_gate: report}` reports what it
would refuse and lets the commit through.

``mdllm precommit`` composes the existing legs without reimplementing them:
each child is the same CLI command with the same arguments and inherits the
same frozen-index environment, so per-leg output and semantics are
byte-identical to the sequential hook. The coordinator only decides
scheduling (concurrent), presentation (canonical order: boundary → validate
→ coherence → cues → checks → candidates), and the combined exit.

When invoked outside an already-frozen hook environment (a direct operator
run), the coordinator freezes the index itself and performs the same final
compare-and-swap the hook script performs, so one candidate is still one
candidate. It adds no semantic rule and owns no findings.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

from .checks import declares_checks
from .hook_contract import HOOK_BODIES, HOOK_TEST_ENV, MDLLM_ENTRY
from .repository_view import (
    FROZEN_INDEX_ROOT_ENV,
    FROZEN_INDEX_TREE_ENV,
)

# (name, argv-suffix, blocking, failure message) — the exact wrapper messages
# the sequential hook printed, so a blocked commit reads identically.
_LEGS: tuple[tuple[str, tuple[str, ...], bool, str], ...] = (
    ("boundary", ("--quiet",), True,
     "mdllm: staged content crosses the disclosure boundary — commit blocked."),
    # The block messages name the remedy and nothing else. Until 2026-09-12
    # both offered `--no-verify (discouraged)` — the one surface a blocked
    # author reads, contradicting every spec's "never bypass the hook" at
    # the exact moment the contract matters (external review, finding 6).
    ("validate", ("--quiet", "--view", "index"), True,
     "mdllm: validation Errors — commit blocked. Fix the cause; the floor "
     "is not bypassed."),
    ("coherence", ("--quiet", "--view", "index"), True,
     "mdllm: coherence Errors — a generated artifact (kernel/index) or the "
     "spec catalog is stale, or a release is cut with no walked set. "
     "Regenerate or walk, and re-commit; the floor is not bypassed."),
    # The cue gate (the-gate-is-git-the-harness-is-convenience-2026-12-02):
    # a definition surface staged with no staged cue refuses here, for every
    # hand and every vendor's agent. Exit 1 is the refusal; exit 2 is a gate
    # that could not ask, and refuses too (fail closed). Both are governed by
    # the repository's git gate (_GATE_GOVERNED below): under `report` they
    # print a marked line and let the commit through. The harness's
    # PreToolUse gate asks the same question earlier, as convenience.
    ("cues", ("--staged", "--view", "index"), True,
     "mdllm: a claim moved or a thing closed with no cue on record — commit "
     "blocked. Walk it: `mdllm cues . --staged --raise`, judge each line, "
     "stage the cue with the change, and commit again; the floor is not "
     "bypassed."),
    # The workspace's own checks (checks.py), whose output is the rule and the
    # way out. Not started at all where AGENTS.md declares none (`_instead`).
    ("checks", ("--staged",), True,
     "mdllm: this workspace's own check refused, or could not run — commit "
     "blocked. What it printed is above; the floor is not bypassed."),
    ("candidates", ("--view", "index"), False, ""),
)

# The legs conformance Phase 1 item 2 added, whose refusal the repository's
# declared git gate governs — every other blocking leg blocked before item 2
# and blocks regardless. Name → (what it would have refused, its remedy).
_GATE_GOVERNED: dict[str, tuple[str, str]] = {
    "cues": ("a claim moved or a thing closed with no cue on record",
             "Walk it with `mdllm cues . --staged --raise`."),
}
_CANNOT_ASK = ("the cue question could not be asked (exit {code})",
               "Run `mdllm doctor .` for the floor's health and fix the cause.")


# ------------------------------------------------ the legs, as data for the docs
# What runs at every commit was told by hand in seven places and drifted the
# day the git gate changed (4d8da05; public-docs-face-build D1). The operator
# guide's generated block and the estate-mechanics diagram check read it here
# instead: pre-commit from `_LEGS` and `_GATE_GOVERNED` above, commit-msg and
# post-commit from the hook bodies git actually runs (`hook_contract`).

GIT_HOOK_ORDER = ("pre-commit", "commit-msg", "post-commit")
REFUSES_ALWAYS, REFUSES_PER_GATE, REFUSES_NEVER = "always", "gate", "never"


@dataclass(frozen=True)
class HookLeg:
    """One leg of the floor's git hooks, as the hook runs it."""
    hook: str        # the git hook: pre-commit | commit-msg | post-commit
    command: str     # the mdllm subcommand the leg runs
    args: str        # its arguments as the hook passes them; FILE = the message
    refuses: str     # always | gate (the repository's git gate decides) | never
    when: str        # what it refuses on, in the words a blocked commit prints


# A leg that runs inside the one named, because the installed hook bodies are
# fixed: `boundary --message` asks the workspace's commit-msg checks too.
_CARRIED = {("commit-msg", "boundary"): HookLeg(
    "commit-msg", "checks", "--message FILE", REFUSES_ALWAYS,
    "this workspace's own check refused, or could not run")}


@dataclass(frozen=True)
class GitHook:
    name: str
    refuses_without_floor: bool   # no interpreter with PyYAML, or no tool
    legs: tuple[HookLeg, ...]


def _refusal_head(message: str) -> str:
    """The reason a refusal prints, without its prefix and remedy:
    'mdllm: X — commit blocked. Fix …' → 'X'."""
    text = " ".join(message.split())
    text = text.removeprefix("mdllm: ")
    for stop in (" — commit blocked", ". "):
        at = text.find(stop)
        if at >= 0:
            return text[:at]
    return text.rstrip(".")


def _refusal_for(command: str, blocking: bool) -> str:
    if not blocking:
        return REFUSES_NEVER
    # The commit-msg `cues --message` leg applies the same gate inside the
    # command (`touchpoints._message_gate`), because the installed hook bytes
    # turn any non-zero exit into a block; the governed set is one.
    return REFUSES_PER_GATE if command in _GATE_GOVERNED else REFUSES_ALWAYS


_BODY_LEG = re.compile(
    r'^mdllm_python "\$MDLLM" ([a-z0-9-]+) "\$ROOT"(.*?) \|\| (.*)$')
_UNAVAILABLE = re.compile(
    r'^if \[ -z "\$PY" \] \|\| \[ ! -f "\$MDLLM" \]; then$(.*?)^fi$',
    re.MULTILINE | re.DOTALL)


def _body_legs(hook: str, body: str) -> list[HookLeg]:
    lines = body.splitlines()
    legs: list[HookLeg] = []
    for i, line in enumerate(lines):
        m = _BODY_LEG.match(line.strip())
        if not m:
            continue
        command, raw_args, tail = m.group(1), m.group(2), m.group(3).strip()
        if command == "precommit":
            legs.extend(
                HookLeg(hook, name, " ".join(suffix),
                        _refusal_for(name, blocking),
                        _refusal_head(message) if blocking else "")
                for name, suffix, blocking, message in _LEGS)
            continue
        args = " ".join(raw_args.replace('"$1"', "FILE").split())
        message, blocking = "", tail.startswith("exit 1")
        if tail == "{":
            block = []
            for nxt in lines[i + 1:]:
                if nxt.strip() == "}":
                    break
                block.append(nxt.strip())
            blocking = "exit 1" in block
            echoed = [b[len('echo "'):-1] for b in block
                      if b.startswith('echo "mdllm: ')]
            message = echoed[0] if echoed else ""
        legs.append(HookLeg(hook, command, args,
                            _refusal_for(command, blocking),
                            _refusal_head(message) if blocking else ""))
        if (hook, command) in _CARRIED:
            legs.append(_CARRIED[hook, command])
    return legs


def git_hooks() -> tuple[GitHook, ...]:
    """Every leg the floor's three git hooks run, in the order they run it —
    read from `_LEGS` and the hook bodies `mdllm install-hook` writes. Public
    for the generated docs; the hooks themselves never call it."""
    out = []
    for hook in GIT_HOOK_ORDER:
        body = HOOK_BODIES[hook].format(rel="tools/mdllm.py")
        guard = _UNAVAILABLE.search(body)
        out.append(GitHook(
            name=hook,
            refuses_without_floor=bool(guard and "exit 1" in guard.group(1)),
            legs=tuple(_body_legs(hook, body))))
    return tuple(out)


def _gate_mode(root: Path) -> tuple[str, str]:
    """The repository's git gate, read only when a governed leg refused.
    A mode that cannot be read blocks (fail closed)."""
    try:
        from .touchpoints import git_gate_mode
        return git_gate_mode(root)
    except Exception as exc:
        return "block", f"the gate's mode could not be read ({exc})"


def _git_write_tree(root: Path) -> str | None:
    out = subprocess.run(["git", "write-tree"], cwd=root,
                         capture_output=True, text=True)
    tree = (out.stdout or "").strip()
    return tree if out.returncode == 0 and tree else None


def _floor_entry() -> Path:
    """The entry the children must run: the one THIS process was launched
    from. In a nested estate the hook's ``$MDLLM`` may name a different
    framework checkout than the one this module was imported from — the
    coordinator must not silently substitute its own. Falls back to this
    checkout's entry when argv[0] is not a real file (embedded callers)."""
    candidate = Path(sys.argv[0]).resolve() if sys.argv and sys.argv[0] else None
    if (candidate is not None and candidate.name == "mdllm.py"
            and candidate.is_file()):
        return candidate
    return MDLLM_ENTRY


def _run_leg(name: str, suffix: tuple[str, ...], root: Path,
             env: dict, entry: Path) -> tuple[str, int, str]:
    proc = subprocess.run(
        [sys.executable, str(entry), name, str(root), *suffix],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        env=env, cwd=root)
    text = (proc.stdout or "")
    if proc.stderr:
        text += proc.stderr
    return name, proc.returncode, text


def _instead(name: str, root: Path, env: dict) -> str | None:
    """What to print in place of starting this leg; None starts it. Only the
    workspace's own checks can be absent, and one git read of the candidate's
    AGENTS.md says so; a test of the hook leaves them out and says so."""
    if name != "checks":
        return None
    if not declares_checks(root, env[FROZEN_INDEX_TREE_ENV]):
        return ""
    if env.get(HOOK_TEST_ENV):
        return ("mdllm: this workspace's own checks were not run: this is a "
                "test of the hook, not a commit.")
    return None


def cmd_precommit(args) -> int:
    root = Path(args.path).resolve()

    env = dict(os.environ)
    owns_freeze = FROZEN_INDEX_TREE_ENV not in env
    if owns_freeze:
        tree = _git_write_tree(root)
        if tree is None:
            print("mdllm: could not freeze the staged candidate — commit "
                  "blocked.")
            return 1
        env[FROZEN_INDEX_TREE_ENV] = tree
        env[FROZEN_INDEX_ROOT_ENV] = str(root)

    entry = _floor_entry()

    def leg_result(leg) -> tuple[str, int, str]:
        said = _instead(leg[0], root, env)
        return (_run_leg(leg[0], leg[1], root, env, entry) if said is None
                else (leg[0], 0, said))

    with ThreadPoolExecutor(max_workers=len(_LEGS)) as pool:
        results = list(pool.map(leg_result, _LEGS))

    by_name = {name: (code, text) for name, code, text in results}
    blocked = False
    for name, suffix, blocking, message in _LEGS:
        code, text = by_name[name]
        if text.strip():
            print(text.rstrip("\n"))
        if blocking and code != 0:
            if name in _GATE_GOVERNED:
                mode, why = _gate_mode(root)
                if mode == "report":
                    from .touchpoints import report_only_lines
                    would, remedy = (_GATE_GOVERNED[name] if code == 1 else
                                     (_CANNOT_ASK[0].format(code=code),
                                      _CANNOT_ASK[1]))
                    for ln in report_only_lines(would, remedy, why):
                        print(ln)
                    continue
            print("")
            print(message)
            blocked = True
    if blocked:
        return 1

    if owns_freeze:
        current = _git_write_tree(root)
        if current is None:
            print("mdllm: could not re-read the staged candidate — commit "
                  "blocked.")
            return 1
        if current != env[FROZEN_INDEX_TREE_ENV]:
            print("")
            print("mdllm: the staged index changed while the floor was "
                  "running — commit blocked; retry against one candidate.")
            return 1
    return 0
