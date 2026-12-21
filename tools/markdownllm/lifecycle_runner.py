"""Execute inward lifecycle bindings for project harness adapters.

One handler owns one binding, so ordering is deterministic even in harnesses
that launch multiple matching handlers concurrently.  The runner is neutral:
it knows lifecycle moments, commands, and evidence, while the selected adapter
serializes the event's stdout through ``LifecycleOutputPort``.

Every invocation is advisory.  Failures are surfaced to the harness and
attested, but the command exits zero; the Git pre-commit hook remains the
complete enforcement boundary.  The one exception is ``gate`` delivery
(the-verdict-is-asked-where-the-change-lands-2026-10-05): the runner reads
the harness's hook input, runs the binding only for the tool call the gate
guards (a ``git commit``), and hands the adapter a refusal when the gate's
step exits 1 — the adapter turns that into the harness's deny envelope.  A
gate whose step cannot run refuses too, names the remedy, and is attested
failed: the gate fails closed (the-gate-is-git-the-harness-is-convenience-
2026-12-02). The gate is convenience; git's own pre-commit and commit-msg
hooks are the mechanism and ask the same questions at the commit.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

from .harness_diagnostics import record_execution_attestation
from .harness_ports import (
    DOMAIN_ROOT_ARG,
    HarnessContext,
    HookInputPort,
    LifecycleAdmission,
    LifecycleAdmissionPort,
    LifecycleBinding,
    LifecycleOutputPort,
)
from .hook_contract import MDLLM_ENTRY


@dataclass(frozen=True)
class StepExecution:
    operation: str
    argv: tuple[str, ...]
    returncode: int
    stdout: str = ""
    stderr: str = ""


@dataclass(frozen=True)
class LifecycleExecution:
    moment: str
    steps: tuple[StepExecution, ...]
    text: str
    passed: bool


_TRUNCATION_MARKER = "\n[truncated]\n"


def _bounded(text: str, limit: int) -> str:
    """Bound one indivisible section while retaining both of its edges."""
    if limit < 0:
        raise ValueError("output limit must be non-negative")
    if len(text) <= limit:
        return text
    if limit <= len(_TRUNCATION_MARKER):
        return _TRUNCATION_MARKER[:limit]
    retained = limit - len(_TRUNCATION_MARKER)
    head = (retained + 1) // 2
    tail = retained - head
    return text[:head] + _TRUNCATION_MARKER + (text[-tail:] if tail else "")


def _structural_sections(text: str) -> tuple[str, ...]:
    """Split Markdown-like command output without understanding its meaning.

    Headings, blank-delimited paragraphs, labelled runner blocks, and
    top-level emphasized list headings are structural boundaries.  Nested list
    items remain attached to their heading.  Plain consecutive list items
    remain one section, so an estate listing is represented as a list rather
    than fourteen unrelated semantic priorities.
    """
    sections: list[str] = []
    current: list[str] = []

    def flush() -> None:
        if current:
            sections.append("\n".join(current))
            current.clear()

    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            flush()
            continue
        top_level = line == line.lstrip()
        structural_start = top_level and (
            line.startswith("#")
            or line.startswith("[")
            or bool(re.match(r"^[-*+] \*\*[^*]+\*\*", line))
        )
        if structural_start:
            flush()
        current.append(line)
    flush()
    return tuple(sections) or ((text,) if text else ())


def _fair_limits(lengths: tuple[int, ...], available: int) -> tuple[int, ...]:
    """Share a strict character budget without assigning semantic priority."""
    if available <= 0 or not lengths:
        return tuple(0 for _ in lengths)
    limits = [0] * len(lengths)
    active = set(range(len(lengths)))
    remaining = available
    while active and remaining:
        share, extra = divmod(remaining, len(active))
        if share == 0:
            for index in sorted(active)[:extra]:
                limits[index] += 1
            break
        consumed = 0
        completed: list[int] = []
        for position, index in enumerate(sorted(active)):
            grant = share + (1 if position < extra else 0)
            need = lengths[index] - limits[index]
            used = min(grant, need)
            limits[index] += used
            consumed += used
            if limits[index] >= lengths[index]:
                completed.append(index)
        remaining -= consumed
        active.difference_update(completed)
        if consumed == 0:
            break
    return tuple(limits)


def _bounded_structurally(text: str, limit: int) -> str:
    """Keep every structural section represented inside one strict bound."""
    if limit < 0:
        raise ValueError("output limit must be non-negative")
    if len(text) <= limit:
        return text
    sections = _structural_sections(text)
    if len(sections) <= 1:
        return _bounded(text, limit)
    separator_size = 2 * (len(sections) - 1)
    if separator_size >= limit:
        return _bounded(text, limit)
    limits = _fair_limits(
        tuple(len(section) for section in sections), limit - separator_size)
    return "\n\n".join(
        _bounded(section, section_limit)
        for section, section_limit in zip(sections, limits))


_TAIL_MARKER = _TRUNCATION_MARKER.rstrip("\n")


def _bounded_tail(text: str, limit: int) -> str:
    """Bound one step's body by cutting its tail on whole lines.

    Keeps the longest leading run of whole lines that fits with one marker
    after it — the bytes of the body as emitted, then the marker; everything
    past the cut is dropped whole, trailing sections first. Nothing is cut
    mid-line: a bullet the model reads is a bullet that was emitted, and the
    one marker is the token `_bounded` writes, so a reader checking for it
    checks once. The policy for a body emitted in attention order (the
    session-start digest: the read base, version, seat, velocity, stalls,
    loops, cues, the reckoning, fired triggers, then what is upcoming; the
    runner-channel sync report: counts, attention lines, quiet lines). When
    not even the first line fits, the edge-retaining bound takes over — the
    degenerate budget, not the policy.
    """
    if limit < 0:
        raise ValueError("output limit must be non-negative")
    if len(text) <= limit:
        return text
    budget = limit - len(_TAIL_MARKER)
    cut = 0  # the end of the last whole line that fits before the marker
    for line in text.splitlines(keepends=True):
        if cut + len(line.rstrip("\r\n")) > budget:
            break
        cut += len(line)
    kept = text[:cut].rstrip("\r\n")
    if not kept:
        return _bounded(text, limit)
    return kept + _TAIL_MARKER


def _scaled_protections(protections: tuple[int, ...], available: int) \
        -> tuple[int, ...]:
    total = sum(protections)
    if total <= available:
        return protections
    if available <= 0:
        return tuple(0 for _ in protections)
    raw = [available * value / total for value in protections]
    scaled = [int(value) for value in raw]
    for index in sorted(
            range(len(raw)), key=lambda item: raw[item] - scaled[item],
            reverse=True)[:available - sum(scaled)]:
        scaled[index] += 1
    return tuple(scaled)


def _labelled(steps, bodies: tuple[str, ...] | str, limit: int,
              binding: LifecycleBinding | None = None) -> str:
    """Render bounded labelled output, reserving every declared share.

    Two allocation policies, chosen by the binding's delivery.

    A ``context`` delivery is what the model reads at session start, in the
    order the steps ran — the prerequisite (estate-sync), then the step the
    model acts on (session-start's digest). Its output is allocated
    READER-FIRST: the last step takes what it needs, each earlier step then
    takes what is left, and no step takes below the protected share of the
    steps still waiting — so a busy digest lands whole and the sync report
    is what gives way, down to its heading, its counts line and its first
    attention lines (sync.py orders the runner-channel report so that is
    what a tail cut keeps). Inside a step the cut falls on the tail, on
    whole lines (`_bounded_tail`), because a digest is emitted in attention
    order and a bullet cut in the middle is read as a bullet. Until
    2026-10-18 this channel ran the policy below on a 2,200-character
    envelope and cut the digest mid-bullet on every line
    (session-start-hardening Phase 6).

    Every other delivery (feedback, gate) is a findings list with no order of
    importance: allocation follows the declared order, earlier steps inherit
    unused capacity, and every structural section keeps a fair share
    (`_bounded_structurally`).
    """
    if limit < 0:
        raise ValueError("output limit must be non-negative")
    summary = "[steps: " + ", ".join(
        f"{item.operation}={item.returncode}" for item in steps) + "]\n"
    if len(summary) >= limit:
        return summary[:limit]
    if isinstance(bodies, str) or binding is None:
        return summary + _bounded_structurally(
            bodies if isinstance(bodies, str) else "\n\n".join(bodies),
            limit - len(summary))

    separator_size = 2 * max(0, len(bodies) - 1)
    available = max(0, limit - len(summary) - separator_size)
    declared_application = (binding.output_limit_characters
                            - binding.output_reserve_characters)
    # A diagnostic/test override scales the declared application share rather
    # than deleting the runner's label reserve. Production uses the exact
    # binding limit, leaving the declared reserve for summary, labels, and
    # truncation markers.
    scaled_application = (
        declared_application * limit // binding.output_limit_characters)
    available = min(available, scaled_application)
    protections = _scaled_protections(
        tuple(step.protected_characters for step in binding.steps), available)
    reader_first = binding.delivery == "context"
    bound = _bounded_tail if reader_first else _bounded_structurally
    order = (range(len(bodies) - 1, -1, -1) if reader_first
             else range(len(bodies)))
    rendered: list[str] = [""] * len(bodies)
    waiting = set(range(len(bodies)))
    remaining = available
    for index in order:
        waiting.discard(index)
        result, body = steps[index], bodies[index]
        step_limit = max(0, remaining - sum(protections[i] for i in waiting))
        label = f"[{result.operation}: exit {result.returncode}]"
        if step_limit <= len(label):
            block = label[:step_limit]
        elif body:
            block = label + "\n" + bound(body, step_limit - len(label) - 1)
        else:
            block = label
        rendered[index] = block
        remaining -= len(block)
    return summary + "\n\n".join(rendered)


def execute_lifecycle(
        root: Path, binding: LifecycleBinding, *,
        mdllm_entry: Path = MDLLM_ENTRY,
        interpreter: str | None = None,
        timeout_per_step: int | None = None,
        total_timeout: int | None = None,
        output_limit: int | None = None,
        stdin_text: str | None = None) -> LifecycleExecution:
    """Run every step in declared order and retain bounded, labelled output.
    ``stdin_text`` reaches each step's stdin — the write gate's step reads the
    harness's hook input there; every other binding passes None and its steps
    inherit stdin exactly as before."""

    output_limit = (binding.output_limit_characters
                    if output_limit is None else output_limit)
    if output_limit < 0:
        raise ValueError("output limit must be non-negative")
    if timeout_per_step is not None and timeout_per_step <= 0:
        raise ValueError("step timeout must be positive")
    total = (binding.total_timeout_seconds if total_timeout is None
             else total_timeout)
    if total <= 0:
        raise ValueError("total timeout must be positive")
    if binding.runner_reserve_seconds < 0:
        raise ValueError("runner reserve must be non-negative")
    application_budget = total - binding.runner_reserve_seconds
    if application_budget <= 0:
        raise ValueError("runner reserve must leave application time")
    root = Path(root).resolve()
    python = interpreter or sys.executable
    results: list[StepExecution] = []
    chunks: list[str] = []
    deadline = time.monotonic() + application_budget
    for index, step in enumerate(binding.steps):
        argv = tuple(str(root) if item == DOMAIN_ROOT_ARG else item
                     for item in step.argv)
        command = [python, str(mdllm_entry), step.operation, *argv]
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            result = StepExecution(
                operation=step.operation, argv=argv, returncode=124,
                stderr=f"lifecycle application budget of "
                       f"{application_budget}s exhausted")
            results.append(result)
            chunks.append(result.stderr)
            continue
        later_required = sum(
            float(timeout_per_step or later.protected_seconds)
            for later in binding.steps[index + 1:])
        available = remaining - later_required
        if available <= 0:
            result = StepExecution(
                operation=step.operation, argv=argv, returncode=124,
                stderr="lifecycle budget reserved for later required steps")
            results.append(result)
            chunks.append(result.stderr)
            continue
        # Default execution lets the current step inherit budget unused by
        # earlier steps.  Only later steps' protected allocations are held
        # back.  ``timeout_per_step`` remains an explicit diagnostic/test cap,
        # not the production allocation policy.
        step_timeout = (min(float(timeout_per_step), available)
                        if timeout_per_step is not None else available)
        try:
            # The channel marker: steps invoked through the runner emit into
            # a bounded hook channel, and channel-aware emitters (session-
            # start's kernel emission) must defer loudly rather than let the
            # structural bound cut their content — a partial kernel with
            # elision marked still recreates the believed-loaded failure
            # (session-start-hardening Phase 2). Environment, not argv: the
            # rendered hook configs and their definition hashes stay
            # byte-identical across the estate.
            run = subprocess.run(
                command, cwd=root, capture_output=True, text=True,
                encoding="utf-8", errors="replace",
                timeout=step_timeout,
                **({"input": stdin_text} if stdin_text is not None else {}),
                env={**os.environ,
                     "MDLLM_LIFECYCLE_CHANNEL": binding.moment})
            result = StepExecution(
                operation=step.operation, argv=argv,
                returncode=run.returncode,
                stdout=run.stdout or "", stderr=run.stderr or "")
        except subprocess.TimeoutExpired as exc:
            result = StepExecution(
                operation=step.operation, argv=argv, returncode=124,
                stdout=(exc.stdout.decode("utf-8", "replace")
                        if isinstance(exc.stdout, bytes) else (exc.stdout or "")),
                stderr=(exc.stderr.decode("utf-8", "replace")
                        if isinstance(exc.stderr, bytes) else (exc.stderr or ""))
                       + f"\nstep timed out after {step_timeout:.1f}s")
        except OSError as exc:
            result = StepExecution(
                operation=step.operation, argv=argv, returncode=127,
                stderr=f"{type(exc).__name__}: {exc}")
        results.append(result)
        body = "\n".join(part.rstrip() for part in
                         (result.stdout, result.stderr) if part.rstrip())
        chunks.append(body)

    text = _labelled(
        results, tuple(chunks), output_limit, binding=binding)
    return LifecycleExecution(
        moment=binding.moment, steps=tuple(results), text=text,
        passed=all(step.returncode == 0 for step in results))


# The gate guards one tool call: a git commit, in any of its spellings, in
# the same shell segment — `git commit`, `git -C x commit`, `git add -A &&
# git commit`. A pipe or separator ends the segment, so `git log | grep
# commit` is not one.
GATE_COMMAND_RE = re.compile(r"\bgit\b[^\n;&|]*\bcommit\b")


def read_hook_input() -> str:
    """The harness's hook input on stdin, or "" when there is none (a
    terminal, a closed stream)."""
    try:
        if sys.stdin is None or sys.stdin.isatty():
            return ""
        return sys.stdin.read() or ""
    except (OSError, ValueError):
        return ""


def _guarded_command(hook_input: str) -> tuple[str, str] | None:
    """(command, cwd) when this hook input describes the tool call the gate
    guards, else None. Reads the shell hook's ``tool_input.command``; falls back
    to the raw text when the input is not the documented JSON, so a harness
    that sends the command plain is still gated."""
    if not hook_input:
        return None
    command, cwd = hook_input, ""
    try:
        data = json.loads(hook_input)
    except ValueError:
        data = None
    if isinstance(data, dict):
        tool_input = data.get("tool_input")
        if isinstance(tool_input, dict) and isinstance(
                tool_input.get("command"), str):
            command = tool_input["command"]
            cwd = str(tool_input.get("workdir") or data.get("cwd") or "")
        else:
            return None
    return (command, cwd) if GATE_COMMAND_RE.search(command) else None


# The write gate guards one kind of tool call: a file write (Write, Edit,
# MultiEdit). It reads `tool_input.file_path`; anything else is not its call.
WRITE_GATE_MOMENT = "pre-write"


def write_gate_applies(hook_input: str) -> bool:
    try:
        data = json.loads(hook_input) if hook_input else None
    except ValueError:
        return False
    if not isinstance(data, dict):
        return False
    tool_input = data.get("tool_input")
    return isinstance(tool_input, dict) and isinstance(
        tool_input.get("file_path"), str)


# The post-write check's scope follows the write's scope: when the harness's
# hook input names the written file, the check runs on that file and the
# links into and out of it (`validate --file`); the commit keeps every
# whole-repository check. The binding — and so every projected hook byte and
# definition hash — is unchanged: the narrowing happens here, at run time.
POST_WRITE_MOMENT = "post-write"
NOT_A_THING = "not-a-thing"


def written_file(hook_input: str, root: Path) -> Path | str | None:
    """What a post-write hook input asks the check to cover.

    None — the input is unreadable or names no file: check the whole
    repository, as before (never silently skip). ``NOT_A_THING`` — the
    written file is code, plain text, or outside the repository: no check,
    nothing said. A Path — a markdown file with frontmatter inside the
    repository: check that file."""
    try:
        data = json.loads(hook_input) if hook_input.strip() else None
    except ValueError:
        return None
    if not isinstance(data, dict):
        return None
    tool_input = data.get("tool_input")
    if not isinstance(tool_input, dict):
        return None
    raw = tool_input.get("file_path") or tool_input.get("notebook_path")
    if not isinstance(raw, str) or not raw:
        return None
    target = Path(raw)
    if not target.is_absolute():
        target = Path(str(data.get("cwd") or root)) / target
    try:
        target = target.resolve()
        target.relative_to(Path(root).resolve())
    except (OSError, ValueError):
        return NOT_A_THING
    if target.suffix.lower() != ".md":
        return NOT_A_THING
    if not target.is_file():
        return None  # written and gone (or unreadable): the whole check decides
    try:
        with target.open(encoding="utf-8", errors="replace") as fh:
            head = fh.read(8)
    except OSError:
        return None
    if not head.lstrip("\ufeff").startswith("---"):
        return NOT_A_THING
    return target


def focused_binding(binding: LifecycleBinding, target: Path) -> LifecycleBinding:
    """The post-write binding narrowed to one written file, for this run
    only — never projected, never hashed."""
    from dataclasses import replace as _replace
    steps = tuple(
        _replace(step, argv=(*step.argv, "--file", str(target)))
        if step.operation == "validate" else step
        for step in binding.steps)
    return _replace(binding, steps=steps)


def gate_applies(hook_input: str) -> bool:
    """Does this hook input describe the tool call the gate guards?"""
    return _guarded_command(hook_input) is not None


# A `session-end:` commit is the close (the-reckoning Phase 3): the gate asks
# its second question of it. The subject is read where the command carries it
# — an inline `-m` (quoted, a shell here-string, or `$(cat <<EOF`) or the
# file a `-F` names — and nowhere else; a commit whose message the gate cannot
# read is an ordinary commit.
_SESSION_END_INLINE = re.compile(
    r"""(?:\s-[A-Za-z]*m|\s--message)(?:\s+|=)["']?"""
    r"""(?:@["']\s*|\$\(\s*cat\s*<<-?\s*['"]?\w+['"]?\s*)?\s*session-end:""")
_MESSAGE_FILE = re.compile(
    r"""(?:\s-[A-Za-z]*F|\s--file)(?:\s+|=)(?:"([^"]+)"|'([^']+)'|([^\s;&|]+))""")


def is_session_end_commit(command: str, cwd: str | Path = "") -> bool:
    if _SESSION_END_INLINE.search(command):
        return True
    m = _MESSAGE_FILE.search(command)
    named = next((g for g in m.groups() if g), "") if m else ""
    if not named or named == "-":
        return False
    path = Path(named)
    if not path.is_absolute() and cwd:
        path = (gate_target(command, str(cwd)) or Path(cwd)) / path
    try:
        with path.open(encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if line.strip():
                    return line.strip().startswith("session-end:")
    except OSError:
        return False
    return False


# Where the gate's floor runs. The hook fires for the session's project
# repository, but the guarded command may commit elsewhere — a framework
# session stepping into a nested workspace (`cd domain/x && git commit`,
# `git -C domain/x commit`). Read on 2026-10-15: such a commit met no gate,
# because the step ran against the project root, which was clean. The floor
# now runs in the repository the commit lands in, when that repository is a
# workspace of its own (it carries an entry file); a domain session in its
# own clone resolves to its own root and nothing changes; a commit into a
# repository with no entry file (an application repository) stays with the
# project root, as before.
_SEGMENT_SPLIT = re.compile(r"&&|\|\||;|\||\n")
_CD_RE = re.compile(
    r"^\s*(?:cd|pushd|Set-Location|Push-Location)\s+"
    r"(?:(?:-LiteralPath|-Path)\s+)?(\"[^\"]+\"|'[^']+'|\S+)", re.IGNORECASE)
_GIT_C_RE = re.compile(r"\bgit\b(?:\s+-c\s+\S+)*\s+-C\s+(\"[^\"]+\"|'[^']+'|\S+)")


def _shell_path(token: str) -> str:
    """A path as the shell wrote it: quotes off; a Git Bash drive path
    (`/c/Users/...`) read as the Windows path it names."""
    p = token.strip().strip("\"'")
    m = re.fullmatch(r"/([A-Za-z])/(.*)", p)
    if m and os.name == "nt":
        p = f"{m.group(1).upper()}:/{m.group(2)}"
    return p


def gate_target(command: str, cwd: str) -> Path | None:
    """The directory the guarded commit runs in: the hook's cwd, moved by
    any `cd` before the commit's own segment, then by that segment's
    `git -C`. None when the hook gave no cwd to start from."""
    if not cwd:
        return None
    here = Path(cwd)
    for seg in _SEGMENT_SPLIT.split(command):
        if GATE_COMMAND_RE.search(seg):
            m = _GIT_C_RE.search(seg)
            if m:
                here = here / _shell_path(m.group(1))
            break
        m = _CD_RE.match(seg)
        if m:
            here = here / _shell_path(m.group(1))
    return here


def gate_root(command: str, cwd: str, project_root: Path) -> Path:
    """The repository the gate's floor runs in. The project root, unless the
    commit lands in another repository that is itself a workspace."""
    target = gate_target(command, cwd)
    if target is None:
        return project_root
    try:
        r = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=target,
                           capture_output=True, text=True, timeout=20)
    except Exception:
        return project_root
    if r.returncode != 0 or not r.stdout.strip():
        return project_root
    top = Path(r.stdout.strip()).resolve()
    if top == project_root or not (top / "AGENTS.md").is_file():
        return project_root
    return top


GATE_COULD_NOT_RUN = (
    "[gate: the floor could not ask its question ({codes}) — the commit is "
    "refused, not passed: a gate that cannot run fails closed. Run "
    "`mdllm doctor .` (and `mdllm runtime-probe .` for the interpreter), fix "
    "the cause, and commit again. The git pre-commit hook asks the same "
    "question at the commit and refuses behind this one.]")


def dispatch_lifecycle_event(root: Path, binding: LifecycleBinding, *,
                             harness: str, definition_hash: str,
                             output_port: LifecycleOutputPort) -> int:
    """Application service: execute, format, and attest one selected event."""
    root = Path(root).resolve()
    adapter = output_port
    if not isinstance(adapter, LifecycleOutputPort):
        print(f"mdllm: harness {harness!r} has no lifecycle output port")
        return 2

    exec_root = root
    hook_input: str | None = None
    write_gate = (binding.delivery == "gate"
                  and binding.moment == WRITE_GATE_MOMENT)
    if write_gate:
        hook_input = read_hook_input()
        if not write_gate_applies(hook_input):
            return 0  # not a file write: silence is allow, no event ran
    elif binding.delivery == "gate":
        raw = read_hook_input()
        if isinstance(adapter, HookInputPort):
            raw = adapter.normalize_hook_input(raw)
        guarded = _guarded_command(raw)
        if guarded is None:
            return 0  # not the call the gate guards: silence is allow, no event ran
        from .reckon import SESSION_END_ENV
        if is_session_end_commit(*guarded):
            os.environ[SESSION_END_ENV] = "1"  # the step inherits it
        else:
            os.environ.pop(SESSION_END_ENV, None)
        exec_root = gate_root(guarded[0], guarded[1], root)
    elif binding.moment == POST_WRITE_MOMENT:
        target = written_file(read_hook_input(), root)
        if target == NOT_A_THING:
            return 0  # not a thing: no check, nothing said, no event ran
        if isinstance(target, Path):
            binding = focused_binding(binding, target)

    admission: LifecycleAdmission | None = None
    if isinstance(adapter, LifecycleAdmissionPort):
        try:
            admission = adapter.admit_lifecycle(
                root, HarnessContext("."), binding.moment)
        except Exception as exc:  # admission bugs fail closed but stay advisory
            admission = LifecycleAdmission(
                allowed=False,
                text=(
                    "MarkdownLLM lifecycle admission failed: "
                    f"{type(exc).__name__}."
                ),
            )

    if admission is not None and not admission.allowed:
        execution = LifecycleExecution(
            moment=binding.moment, steps=(), text=admission.text, passed=False)
    else:
        execution = (execute_lifecycle(exec_root, binding,
                                       stdin_text=hook_input)
                     if write_gate else execute_lifecycle(exec_root, binding))
        if exec_root != root:
            execution = LifecycleExecution(
                moment=execution.moment, steps=execution.steps,
                text=_bounded_structurally(
                    f"[gate: the commit lands in {exec_root} — a workspace of its "
                    "own; the floor ran there, and the walk is done there]\n\n"
                    + execution.text, binding.output_limit_characters),
                passed=execution.passed)
        if admission is not None and admission.text:
            execution = LifecycleExecution(
                moment=execution.moment,
                steps=execution.steps,
                text=_bounded_structurally(
                    admission.text + "\n\n" + execution.text,
                    binding.output_limit_characters),
                passed=execution.passed,
            )

    outcome_ok = execution.passed
    if binding.delivery == "gate":
        # The gate's step speaks in exit codes: 1 refuses, 0 opens, anything
        # else is a floor or runner error — which refuses too, loudly, with
        # the remedy named, and is attested failed. A gate that cannot run
        # fails closed (the-gate-is-git-the-harness-is-convenience-2026-12-02
        # reversed "a broken floor opens"); a gate that ran no step at all
        # (admission refused) is a gate that could not run.
        denied = any(step.returncode == 1 for step in execution.steps)
        outcome_ok = bool(execution.steps) and all(
            step.returncode in (0, 1) for step in execution.steps)
        text = execution.text
        if write_gate and not outcome_ok:
            # The write gate opens when it cannot run, loudly attested: the
            # boundary behind it is `mdllm done run`, which refuses to record
            # a pass on a drifted test from any hand — as git's pre-commit
            # hook stands behind the commit gate. A write gate that failed
            # closed would lock every edit out on a broken interpreter.
            denied = False
        elif not outcome_ok:
            codes = ", ".join(f"{step.operation}={step.returncode}"
                              for step in execution.steps) or "no step ran"
            text = _bounded_structurally(
                GATE_COULD_NOT_RUN.format(codes=codes) + "\n\n" + text,
                binding.output_limit_characters)
        execution = LifecycleExecution(
            moment=execution.moment, steps=execution.steps,
            text=text, passed=not denied and outcome_ok)

    details = [
        f"{step.operation}={step.returncode}" for step in execution.steps]
    if admission is not None:
        details.insert(
            0, "admission=" + ("passed" if admission.allowed else "refused"))
    detail = ", ".join(details)

    # Successful lifecycle commands are not a successful harness event until
    # their output can be serialized into that harness's documented channel.
    # Format before writing evidence so a broken envelope can never leave a
    # ``passed`` attestation behind.
    format_error: Exception | None = None
    try:
        rendered = adapter.format_lifecycle_output(
            binding.moment, execution.text, execution.passed)
    except Exception as exc:  # adapter output bugs surface without enforcement
        format_error = exc
        rendered = ("MarkdownLLM lifecycle output translation failed: "
                    f"{type(exc).__name__}: {exc}")
        detail += f", output-format={type(exc).__name__}"
    try:
        record_execution_attestation(
            root, harness, binding.moment, definition_hash,
            outcome=("passed" if outcome_ok and format_error is None
                     else "failed"),
            source=f"{harness}-project-hook", detail=detail)
    except (OSError, ValueError) as exc:
        # Evidence failure is itself surfaced, but never turns an advisory
        # harness hook into a second enforcement boundary.
        existing_body = (execution.text.split("\n", 1)[1]
                         if execution.text.startswith("[steps: ")
                         and "\n" in execution.text else execution.text)
        execution = LifecycleExecution(
            moment=execution.moment, steps=execution.steps,
            text=_labelled(
                execution.steps, existing_body + "\n\n"
                + f"[attestation unavailable: {exc}]",
                binding.output_limit_characters),
            passed=execution.passed if binding.delivery == "gate" else False)
        try:
            rendered = adapter.format_lifecycle_output(
                binding.moment, execution.text, execution.passed)
        except Exception as exc:  # preserve both advisory failures
            rendered = ("MarkdownLLM lifecycle output translation failed: "
                        f"{type(exc).__name__}: {exc}; {execution.text}")
    if rendered:
        print(rendered)
    return 0


def cmd_harness_event(args) -> int:
    """CLI composition root for the advisory lifecycle application service."""
    from .adapters import get as get_adapter

    adapter = get_adapter(args.harness)
    if not isinstance(adapter, LifecycleOutputPort):
        print(f"mdllm: harness {args.harness!r} has no lifecycle output port")
        return 2
    try:
        binding = HarnessContext(".").binding(args.moment)
    except KeyError:
        print(f"mdllm: unknown lifecycle moment {args.moment!r}")
        return 2
    return dispatch_lifecycle_event(
        Path(args.path), binding, harness=args.harness,
        definition_hash=args.definition_hash, output_port=adapter)
