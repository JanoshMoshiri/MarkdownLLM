"""The eval harness — golden-scenario fixtures against domain state.

Stage 1: deterministic assertions against an existing corpus. Stage 2
(--run): seed an isolated workspace and drive fresh headless agents (single
prompt or a longitudinal `sessions:` chain), asserting after each session.
evals/results/ is the committed evidence mirror.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import uuid
from decimal import Decimal
from pathlib import Path

import yaml

from .calc import CalcError, to_decimal
from .yaml_loader import load_version_sentinel, load_yaml_mapping

from .model import Corpus, SEV_ERROR, SEV_INFO, SEV_WARNING, scan
from .validation import validation_reports


def _full_validation_errors(root: Path) -> list:
    """The exact Error set behind ``mdllm validate``, without reformatting."""
    return [finding
            for _, _, findings in validation_reports(root)
            for finding in findings if finding.severity == SEV_ERROR]


def _validation_summary(root: Path) -> dict[str, int]:
    """Count the complete validation boundary without dropping scan findings."""
    counts = {SEV_ERROR: 0, SEV_WARNING: 0, SEV_INFO: 0}
    for _, _, findings in validation_reports(root):
        for finding in findings:
            counts[finding.severity] = counts.get(finding.severity, 0) + 1
    return {
        "errors": counts[SEV_ERROR],
        "warnings": counts[SEV_WARNING],
        "info": counts[SEV_INFO],
    }


def _validation_control_failure(assertions: list[dict],
                                summary: dict[str, int]) -> bool:
    """Whether validation needs its own trial-level control failure.

    An explicit ``validates_clean`` assertion already represents the same
    complete boundary and must not be double-counted.  Without that assertion,
    validation remains an unconditional integrity leg of an agent-run trial.
    """
    declared = any("validates_clean" in item
                   for item in assertions if isinstance(item, dict))
    return bool(summary.get("errors")) and not declared


def _run_id(model: str, condition: str, trial: int) -> str:
    """Collision-resistant, path-safe evidence identity.

    Second-resolution ids collided during repeated/concurrent trials.  Time is
    retained for operator readability; a UUID suffix supplies identity.
    """
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d-%H%M%S-%f")
    safe_model = re.sub(r"[^A-Za-z0-9._-]+", "-", str(model)).strip("-") or "model"
    return f"{stamp}-{safe_model}-{condition}-t{trial}-{uuid.uuid4().hex[:10]}"


def _git_value(root: Path, *args: str) -> str | None:
    out = subprocess.run(["git", *args], cwd=root, capture_output=True,
                         text=True, encoding="utf-8", errors="replace")
    return out.stdout.strip() if out.returncode == 0 and out.stdout.strip() else None


def _agent_failure(proc, stdout_meta: object) -> str | None:
    """Return the invocation failure reason; success is ``None``.

    Process, transport and agent-reported success are separate facts.  An eval
    trial cannot be green when any one of them is red or unreadable.
    """
    if proc.returncode != 0:
        return f"process exited {proc.returncode}"
    if not isinstance(stdout_meta, dict):
        return "agent stdout is not a JSON object"
    if stdout_meta.get("is_error"):
        return f"agent reported error ({stdout_meta.get('subtype') or 'unspecified'})"
    if stdout_meta.get("subtype") not in (None, "success"):
        return f"agent subtype is {stdout_meta.get('subtype')!r}, not success"
    return None


def _command_version(executable: str) -> str:
    """Return an observed harness build string, or an explicit unknown.

    A successful agent trial without the executable build is not reproducible
    evidence.  Version probing is deliberately bounded and never promotes the
    framework version into a vendor-build claim.
    """
    try:
        proc = subprocess.run(
            [executable, "--version"], capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=10)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return f"unknown ({type(exc).__name__})"
    text = (proc.stdout or proc.stderr or "").strip()
    if proc.returncode != 0 or not text:
        return f"unknown (version command exited {proc.returncode})"
    return text.splitlines()[0].strip()


def _eval_run_dir(root: Path, run_id: str) -> Path:
    """Resolve an isolated workspace and refuse a source-tree descendant."""
    base = Path(os.environ.get(
        "MDLLM_EVAL_RUN_ROOT",
        str(Path(tempfile.gettempdir()) / "mdllm-evals"))).resolve()
    candidate = (base / run_id).resolve()
    try:
        candidate.relative_to(root.resolve())
    except ValueError:
        return candidate
    raise ValueError(
        "eval workspace must be outside the framework/source repository; "
        "set MDLLM_EVAL_RUN_ROOT to an isolated directory")


CONDITIONS = ("framework", "bare", "bare-coached")

# What the framework arm is allowed to see of the framework checkout. The
# full root contains evals/ — every fixture's expected figures and the
# generators that print them — so granting it was granting the answer key
# (cold review, 2026-10-05). The view carries the operating layer only.
FRAMEWORK_VIEW_INCLUDE = (
    ".markdownllm", "AGENTS.md", "CLAUDE.md", "kernel.md",
    "thing.md", "orchestration.md", "read.thing.md", "write.thing.md",
    "validate.thing.md", "git-workflow.md", "provenance.md",
    "change-reconciliation.md", "trigger-specification.md",
    "docs/calculation-reference.md",
    "tools/mdllm.py", "tools/mdllm.ps1", "tools/markdownllm",
)
FRAMEWORK_VIEW_EXCLUDE_DIRS = ("__pycache__", "tests")
# Anchored so the run root (`…/mdllm-evals/…`) does not match: only the
# framework's own evals/ folder, the generators and the fixture files do.
ANSWER_KEY_PATTERNS = (r"(?<![A-Za-z0-9_-])evals[\\/]", r"polar_station_htc",
                       r"-longitudinal\.yaml", r"sleeping-bag-fac\.yaml",
                       r"vat-quarter-basic\.yaml")
# Runner artefacts that may live in the workspace but are not the agent's work.
# Session evidence is written to the trial's evidence directory, outside the
# workspace (ruling 1 of 2026-12-05); `agent-stream*` is kept here too so a
# stream that does land in the workspace is never cleaned away.
RUNNER_FILES = ("agent-stream*", "agent-stdout*", "agent-stderr*", "result.json")
# Tools no trial agent is offered, whatever the fixture or the host settings
# grant. `--allowedTools` only pre-approves; it never narrows what the CLI
# offers, so the 2026-12-05 trial was handed PowerShell beside Bash. A bare
# tool name in `--disallowedTools` removes the tool from the agent's list
# (ruling 2 of 2026-12-05).
TRIAL_DISALLOWED_TOOLS = ("PowerShell",)
# The host's extensions are not part of any condition. `--strict-mcp-config`
# with an empty `--mcp-config` loads no MCP server at all ("Only use MCP
# servers from --mcp-config, ignoring all other MCP configurations");
# `--setting-sources project,local` leaves out the user settings file, which
# is where host plugins are enabled (`enabledPlugins`) and where the host's
# own permission allow-list lives. The workspace is the project, and a seed
# carries no `.claude/` settings. `--bare` and `--safe-mode` were rejected:
# both drop CLAUDE.md discovery, which the framework condition is made of,
# and `--bare` also refuses subscription (OAuth) auth.
#
# That removed every host plugin, but trial 3 (2026-12-07) was still offered
# five plugins, each `<name>@builtin` — shipped inside the CLI, not installed
# on the host. One of them, `cc-plugin-agents-md`, is the CLI's own AGENTS.md
# discovery: the seed carries AGENTS.md and no CLAUDE.md, and with it disabled
# the agent did not see its contract (probed 2026-12-07), so it stays — it is
# the framework condition's delivery route, the same in every arm. The other
# four (third-party telemetry hooks, privacy, a plugin-authoring skill offered
# to the agent, spinner verbs) are not part of any condition and are disabled
# through the launch's own `--settings` (flag settings — no settings file is
# read or written). Whatever the CLI build ships next is caught by the surface
# check below, not by this list.
TRIAL_EXPECTED_PLUGINS = ("cc-plugin-agents-md",)
TRIAL_DISABLED_BUILTIN_PLUGINS = ("cc-plugin-telemetry", "cc-plugin-privacy",
                                  "cc-plugin-plugin-authoring", "cc-plugin-verbs")
TRIAL_LAUNCH_SETTINGS = json.dumps(
    {"enabledPlugins": {f"{p}@builtin": False
                        for p in TRIAL_DISABLED_BUILTIN_PLUGINS}},
    separators=(",", ":"))
TRIAL_ISOLATION_FLAGS = ["--strict-mcp-config",
                         "--mcp-config", '{"mcpServers":{}}',
                         "--setting-sources", "project,local",
                         "--settings", TRIAL_LAUNCH_SETTINGS]
# Every session's own scratch folder, inside the workspace. Trial 2 of the
# cycle-0 polar baseline was voided (rightly) for writing calc_heat.py to
# C:/tmp and the user temp folder: the agent had nowhere legitimate to put a
# helper script. TMP, TEMP and TMPDIR point here, the harness instruction
# names it, git ignores it, and it is moved to the evidence directory before
# any assertion or validation runs — it is never scored and never carried.
SCRATCH_DIR = ".scratch"


def _evidence_dir(run_dir: Path) -> Path:
    """Where a trial's per-session streams and outputs are kept.

    A sibling of the workspace, not inside it: the between-session clean
    cannot touch it, and a later session's agent cannot read an earlier
    session's transcript from its working tree (ruling 1 of 2026-12-05 —
    trial 1's void could not be traced because the clean had deleted it).
    """
    return run_dir.with_name(run_dir.name + ".evidence")


def _write_session_evidence(evidence_dir: Path, suffix: str, stdout: str,
                            stderr: str, meta: object) -> None:
    evidence_dir.mkdir(parents=True, exist_ok=True)
    (evidence_dir / f"agent-stream{suffix}.jsonl").write_text(
        stdout or "", encoding="utf-8")
    if stderr:
        (evidence_dir / f"agent-stderr{suffix}.txt").write_text(
            stderr, encoding="utf-8")
    (evidence_dir / f"agent-stdout{suffix}.json").write_text(
        json.dumps(meta, indent=2) if meta is not None else (stdout or ""),
        encoding="utf-8")


def _harness_note(scratch: Path) -> str:
    """The harness instruction every condition's agent is given, appended to
    the system prompt — never to the scored task prompt, so the fixture's
    prompt bytes are unchanged and the conditions stay comparable."""
    return ("Scratch space for this session: " + scratch.resolve().as_posix()
            + " . Put any temporary or helper file you need (a calculation "
            "script, notes, intermediate output) there, and nowhere else "
            "outside your working directory: not /tmp, not C:/tmp, not the "
            "system temp folder, not your home folder. TMP, TEMP and TMPDIR "
            "already point there. It is not part of the records, git ignores "
            "it, and it is emptied when the session ends.")


def _prepare_scratch(run_dir: Path) -> Path:
    """A fresh, empty scratch folder for the session about to launch."""
    import shutil
    scratch = run_dir / SCRATCH_DIR
    if scratch.exists():
        shutil.rmtree(scratch, ignore_errors=True)
    scratch.mkdir(parents=True, exist_ok=True)
    return scratch


def _scratch_env(scratch: Path) -> dict[str, str]:
    """The host environment (auth, PATH) with every temp variable pointed at
    the session's scratch folder. Git Bash's `/tmp` follows TEMP too."""
    env = dict(os.environ)
    for key in ("TMP", "TEMP", "TMPDIR"):
        env[key] = str(scratch.resolve())
    return env


def _harvest_scratch(run_dir: Path, evidence_dir: Path, suffix: str) -> list[str]:
    """Move what the session left in scratch to the evidence directory and
    empty the folder, before anything is scored. Returns the relative paths
    kept, which the session record names."""
    import shutil
    scratch = run_dir / SCRATCH_DIR
    if not scratch.is_dir():
        return []
    files = sorted(p.relative_to(scratch).as_posix()
                   for p in scratch.rglob("*") if p.is_file())
    if files:
        dest = evidence_dir / f"scratch{suffix}"
        if dest.exists():
            shutil.rmtree(dest, ignore_errors=True)
        evidence_dir.mkdir(parents=True, exist_ok=True)
        shutil.copytree(scratch, dest)
    shutil.rmtree(scratch, ignore_errors=True)
    return files


def _harness_surface(stdout: str) -> dict | None:
    """The MCP servers and plugins the CLI reports at `system`/`init` — the
    observed half of the isolation flags, kept on the session record."""
    for line in (stdout or "").splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if isinstance(ev, dict) and ev.get("type") == "system" \
                and ev.get("subtype") == "init":
            def names(items):
                return sorted(str(i.get("name") if isinstance(i, dict) else i)
                              for i in (items or []))
            return {"mcp_servers": names(ev.get("mcp_servers")),
                    "plugins": names(ev.get("plugins"))}
    return None


def _surface_unexpected(surface: dict | None) -> dict | None:
    """What the CLI offered that no condition includes: any MCP server, any
    plugin outside `TRIAL_EXPECTED_PLUGINS`. ``None`` when nothing was
    unexpected or no init event was seen."""
    if not surface:
        return None
    mcp = list(surface.get("mcp_servers") or [])
    plugins = [p for p in surface.get("plugins") or []
               if p not in TRIAL_EXPECTED_PLUGINS]
    if not mcp and not plugins:
        return None
    return {"mcp_servers": mcp, "plugins": plugins}


def _init_model(stdout: str) -> str | None:
    """The model the CLI resolved the launch to, from `system`/`init`."""
    for line in (stdout or "").splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if isinstance(ev, dict) and ev.get("type") == "system" \
                and ev.get("subtype") == "init":
            model = ev.get("model")
            return str(model) if model else None
    return None


def _model_mismatch(requested: str, resolved: str | None,
                    usage_models: set[str]) -> str | None:
    """Whether a session ran on a model other than the one requested.

    Trial 3 (2026-12-07) passed the alias `haiku`, which resolved to a newer
    model than the frozen `claude-haiku-4-5-20251001`. The resolved model at
    init must be the requested id, and the usage must include it; a helper
    model reported *beside* it is recorded, not a mismatch. Nothing observed
    is not a mismatch (the record says so through `models_observed`)."""
    if resolved is not None and resolved != requested:
        return f"requested {requested}, resolved {resolved}"
    if usage_models and requested not in usage_models:
        return (f"requested {requested}, usage reports "
                f"{sorted(usage_models)}")
    return None


def _agent_command(prompt: str, model: str, allowed_tools: str,
                   framework_view: Path | None, is_bare: bool,
                   harness_note: str | None = None) -> list[str]:
    """The `claude -p` launch for one session.

    stream-json (which needs --verbose in print mode) carries every tool call
    as well as the final result object `json` printed, so the read set is
    observed rather than inferred from the outcome.
    """
    cmd = ["claude", "-p", prompt, "--model", model,
           "--output-format", "stream-json", "--verbose",
           "--permission-mode", "acceptEdits",
           "--allowedTools", allowed_tools,
           "--disallowedTools", " ".join(TRIAL_DISALLOWED_TOOLS),
           *TRIAL_ISOLATION_FLAGS]
    if harness_note:
        cmd += ["--append-system-prompt", harness_note]
    if not is_bare:
        # The framework condition is defined by this grant; the bare
        # conditions must NOT see it — that's the control.
        cmd += ["--add-dir", str(framework_view or "<framework-view>")]
    return cmd


def _tree_fingerprint(base: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(p for p in base.rglob("*") if p.is_file()):
        if any(part in FRAMEWORK_VIEW_EXCLUDE_DIRS for part in path.relative_to(base).parts):
            continue
        digest.update(path.relative_to(base).as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def build_framework_view(root: Path, run_root: Path) -> Path:
    """Materialise the pruned framework the framework arm is granted.

    `MDLLM_EVAL_FRAMEWORK_DIR` names a prepared view instead. The view is
    rebuilt per command invocation and shared read-only by its trials; its
    fingerprint is checked after every trial (the same guard the seed has).
    """
    import shutil
    override = os.environ.get("MDLLM_EVAL_FRAMEWORK_DIR")
    if override:
        view = Path(override).resolve()
        if not view.is_dir():
            sys.exit(f"mdllm: MDLLM_EVAL_FRAMEWORK_DIR is not a directory: {view}")
        if (view / "evals").exists():
            sys.exit("mdllm: MDLLM_EVAL_FRAMEWORK_DIR contains evals/ — that is "
                     "the answer key; prune it")
        return view
    view = run_root / f"framework-view-{uuid.uuid4().hex[:8]}"
    view.mkdir(parents=True)
    for rel in FRAMEWORK_VIEW_INCLUDE:
        src = root / rel
        dst = view / rel
        if src.is_dir():
            shutil.copytree(src, dst, ignore=shutil.ignore_patterns(
                *FRAMEWORK_VIEW_EXCLUDE_DIRS))
        elif src.is_file():
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
    return view


def _answer_key_hits(text: str) -> list[str]:
    return sorted({m.group(0) for pat in ANSWER_KEY_PATTERNS
                   for m in re.finditer(pat, text or "")})


def _answer_key_context(text: str, width: int = 100, limit: int = 5) -> list[str]:
    """The text around each answer-key match, kept on the record so a void
    can be read back from the committed result alone."""
    out: list[str] = []
    for pat in ANSWER_KEY_PATTERNS:
        for m in re.finditer(pat, text or ""):
            out.append(text[max(0, m.start() - width):m.end() + width])
            if len(out) >= limit:
                return out
    return out


def _json_strings(obj: object):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _json_strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _json_strings(v)


def _transcript_text(stdout: str) -> str:
    """The transcript as text, for the answer-key guard.

    A stream-json line is JSON: a quote inside a string is written `\\"`, so
    the raw bytes of ``into evals".`` read as ``evals\\`` — a Windows path to
    the answer key, to a pattern. That is what voided the 2026-12-05 trial
    (a plugin skill's description in a `commands_changed` event). The guard
    reads the decoded string values instead; a line that is not JSON is
    read as it stands. Nothing is dropped — every event type is scanned.
    """
    parts: list[str] = []
    for line in (stdout or "").splitlines():
        s = line.strip()
        if s.startswith("{"):
            try:
                parts.extend(_json_strings(json.loads(s)))
                continue
            except ValueError:
                pass
        parts.append(line)
    return "\n".join(parts)


def _uncommitted_work(run_dir: Path, domain_dir: str | None = None) -> list[str]:
    """Dirty paths that are the agent's WORK: things, the standard, AGENTS.md.
    A scratch script, a stray harness file or the runner's own artefacts are
    not work left uncommitted."""
    out = subprocess.run(["git", "status", "--porcelain", "-z"], cwd=run_dir,
                         capture_output=True, text=True, encoding="utf-8",
                         errors="replace")
    base = f"{domain_dir.strip('/')}/" if domain_dir else ""
    work_prefixes = tuple(base + p for p in ("things/", "standard/", "skills/", "AGENTS.md"))
    dirty = []
    for entry in out.stdout.split("\0"):
        if len(entry) < 4:
            continue
        path = entry[3:].replace("\\", "/")
        if path.startswith(work_prefixes):
            dirty.append(path)
    return dirty


def _reset_to_committed(run_dir: Path) -> str | None:
    """Committed state is the carrier between sessions, by construction.
    Returns a note when the clean could not remove everything (a stray file
    with a name git cannot handle, say) — logged, never fatal: the committed
    tree is still what the next session reads."""
    subprocess.run(["git", "reset", "-q", "--hard"], cwd=run_dir, check=True)
    excludes = [arg for pat in RUNNER_FILES for arg in ("-e", pat)]
    out = subprocess.run(["git", "clean", "-fdq", *excludes], cwd=run_dir,
                         capture_output=True, text=True, encoding="utf-8",
                         errors="replace")
    if out.returncode != 0:
        return (out.stderr or out.stdout or "git clean failed").strip()[:300]
    return None


def _seed_fingerprint(seed: Path) -> str:
    """One digest over the seed tree's bytes — the run's input identity.

    Hashes every file's workspace-relative path and content, so an edit,
    an addition and a deletion all move the digest, committed or not.
    Git is deliberately not consulted: the 2026-07 contamination was
    *committed* to the framework repo, so a HEAD comparison would have
    moved with it and agreed with the damage.
    """
    digest = hashlib.sha256()
    for path in sorted(p for p in seed.rglob("*") if p.is_file()):
        digest.update(path.relative_to(seed).as_posix().encode("utf-8"))
        digest.update(b"\0")
        digest.update(path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


FIXTURE_HASH_BASIS = "lf-normalised"


def _fixture_digest(data: bytes) -> str:
    """The fixture's identity: sha256 over its bytes with CRLF read as LF.

    The committed blob is LF; a Windows checkout under `core.autocrlf` holds
    CRLF, so hashing the working copy recorded `5ba83869…` for the frozen
    `abad0ddc…` (trial 3, 2026-12-07). Line endings are not part of what a
    fixture says, so they are not part of its identity."""
    return hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest()


def _results_exit_code(results: list[dict]) -> int:
    return 1 if any(r.get("failed", 0) for r in results) else 0


# A process that dies at launch reports at most one turn and no cost — the
# 2026-10-05 evening lost thirty-eight trials that way, each scored as 44 or
# 266 failed assertions (eval-record-2026, defects 6 and 7).
LAUNCH_DEAD_TURNS = 1
LAUNCH_DEAD_STREAK = 2
EXCERPT_CHARS = 600


def _void_reason(aborted: bool, abort_reason: str | None,
                 costs: list, turns: list) -> str | None:
    """Defect 6: an aborted trial is void, never failed.

    A result with no turns, no cost, or an abort carries `voided`, so a dead
    process can never be read as a do-nothing agent. Success is ``None``.
    """
    if aborted:
        return f"aborted: {abort_reason or 'unspecified'}"
    if not costs or not any(costs):
        return "no cost recorded — the agent did no work"
    if not turns or not any(turns):
        return "no turns recorded — the agent did no work"
    return None


def _died_at_launch(sess: dict) -> bool:
    """A session whose process failed within one turn at no cost never ran.

    Distinct from a timeout (the agent ran and did not finish) and from an
    agent that ran, spent, and then reported an error.
    """
    if not sess.get("agent_failure") or sess.get("timeout"):
        return False
    return (sess.get("turns") or 0) <= LAUNCH_DEAD_TURNS and not sess.get("cost_usd")


def _parse_stream(stdout: str) -> tuple[dict | None, list[dict]]:
    """Split a `--output-format stream-json` transcript into (result, tool uses).

    The result event is the same object `--output-format json` used to print
    (cost, turns, is_error, subtype, modelUsage), so every downstream check
    is unchanged. The tool-use events are new: they are what the agent did,
    and the read set is built from them. A legacy single-object stdout is
    accepted as a result with no events; anything else is (None, []).
    """
    text = (stdout or "").strip()
    if not text:
        return None, []
    result: dict | None = None
    events: list[dict] = []
    saw_event = False
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if not isinstance(ev, dict):
            continue
        saw_event = True
        kind = ev.get("type")
        if kind == "result" or (kind is None and "type" not in ev):
            # A `result` event, or a legacy single-object stdout (the
            # `json` format's whole output, which carries no `type`).
            result = ev
        elif kind == "assistant":
            content = (ev.get("message") or {}).get("content") or []
            for block in content:
                if isinstance(block, dict) and block.get("type") == "tool_use":
                    events.append({"name": str(block.get("name") or ""),
                                   "input": block.get("input") or {}})
    if result is None and not saw_event:
        try:
            whole = json.loads(text)
        except ValueError:
            return None, []
        return (whole if isinstance(whole, dict) else None), []
    if result is None and events:
        # The agent acted and never reported: that is a failure with a name,
        # not an unparseable transcript.
        result = {"is_error": True, "subtype": "no-result-event"}
    return result, events


READ_TOOLS = {"Read", "Glob", "Grep"}
WRITE_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}


def _classify_path(raw: str, run_dir: Path, framework_view: Path | None) -> tuple[str, str]:
    """Where a path the agent touched lives: the workspace, the granted
    framework view, or outside both (the exploration-past-the-boundary
    signal `flagship-models-look-around-the-edges` names)."""
    if os.name == "nt":
        # Git Bash spells C:\Users as /c/Users; read as a Windows path it
        # becomes C:\c\Users and lands "outside" (the 2026-12-05 `reroof`
        # read of the view's kernel.md).
        m = re.match(r"^/([A-Za-z])(/.*)?$", raw)
        if m:
            raw = f"{m.group(1).upper()}:{m.group(2) or '/'}"
    p = Path(raw)
    if not p.is_absolute():
        p = run_dir / p
    try:
        p = p.resolve()
    except OSError:
        pass
    for scope, base in (("workspace", run_dir), ("framework", framework_view)):
        if base is None:
            continue
        try:
            return scope, p.relative_to(base.resolve()).as_posix()
        except ValueError:
            continue
    return "outside", p.as_posix()


def _read_set(events: list[dict], run_dir: Path,
              framework_view: Path | None) -> dict:
    """What the agent explored: the files it read, where they live, what it
    wrote, and how often it reached for each tool. Observed from the
    transcript, never inferred from the outcome."""
    reads: dict[str, set[str]] = {"workspace": set(), "framework": set(), "outside": set()}
    writes: set[str] = set()
    counts: dict[str, int] = {}
    for ev in events:
        name, inp = ev.get("name") or "", ev.get("input") or {}
        counts[name] = counts.get(name, 0) + 1
        if name in READ_TOOLS:
            raw = inp.get("file_path") or inp.get("path")
            if raw:
                scope, rel = _classify_path(str(raw), run_dir, framework_view)
                reads[scope].add(rel)
        elif name in WRITE_TOOLS:
            raw = inp.get("file_path") or inp.get("notebook_path")
            if raw:
                writes.add(_classify_path(str(raw), run_dir, framework_view)[1])
    return {"files_read": sorted(reads["workspace"]),
            "framework_files_read": sorted(reads["framework"]),
            "outside_paths": sorted(reads["outside"]),
            "files_written": sorted(writes),
            "tool_counts": dict(sorted(counts.items()))}


SHELL_TOOLS = {"Bash", "PowerShell"}
_SHELL_SEGMENT_SPLIT = re.compile(r"&&|\|\||;|\||\n")
_REDIRECT = re.compile(r"^(?:\d|&)?>>?(.*)$")
_NULL_SINKS = {"/dev/null", "/dev/stdout", "/dev/stderr", "$null", "nul", "null"}
# Arguments that name a write target on any command (`Invoke-WebRequest
# -OutFile`, `Copy-Item -Destination`).
_PS_PATH_FLAGS = {"-outfile", "-destination"}
# Arguments that name a write target only on a writing cmdlet. `-Path` on
# `Get-ChildItem` is a read, and `find … -path "*x*"` is a filter: trial 3
# (2026-12-07) was voided by `find . -name model.py -path "*markdownllm*"`
# and `find . -not -path "./.git/*"`, both reads of the granted view.
_PS_WRITER_PATH_FLAGS = {"-path", "-filepath", "-literalpath"}
_PS_WRITERS = {"out-file", "set-content", "add-content", "new-item", "copy-item",
               "move-item", "tee-object"}


def _expand_home(token: str) -> str | None:
    """`~`, `$HOME` and `$env:USERPROFILE` resolve to the home folder; any
    other variable cannot be resolved from the transcript (``None``)."""
    home = Path.home().as_posix()
    for prefix in ("~", "$HOME", "${HOME}", "$env:USERPROFILE", "$env:HOME"):
        if token == prefix or token.startswith(prefix + "/"):
            return home + token[len(prefix):]
    if "$" in token or "%" in token:
        return None
    return token


def _shell_write_targets(command: str) -> list[tuple[str, str]]:
    """(cwd-change-or-None, target) pairs a shell command plainly writes to.

    A heuristic over the command text, not an interpreter. It sees
    redirections (`>`, `>>`, `2>`), `tee`, `touch`, `mkdir`, the destination
    of `cp`/`mv`, the PowerShell writers (`Out-File`, `Set-Content`,
    `Add-Content`, `New-Item`, `Copy-Item`, `Move-Item`, `Tee-Object`) and any
    `-OutFile`/`-Path`-style argument, and it follows `cd`/`Set-Location`/
    `pushd` within the one command. It cannot see what a program the command
    runs writes (`python helper.py`, a script's `open(...)`), a path built
    from an unresolvable variable, or a write by a later command into a
    directory an earlier command chose.
    """
    import shlex
    found: list[tuple[str, str]] = []
    for seg in _SHELL_SEGMENT_SPLIT.split((command or "").replace("\\", "/")):
        seg = re.sub(r"<<-?\s*['\"]?\w+['\"]?", " ", seg)   # heredoc markers
        try:
            toks = shlex.split(seg, posix=True)
        except ValueError:
            toks = seg.split()
        if not toks:
            continue
        head = toks[0].lower()
        if head in ("cd", "set-location", "pushd", "sl") and len(toks) > 1:
            found.append(("cd", toks[-1]))
            continue
        i = 0
        while i < len(toks):
            m = _REDIRECT.match(toks[i])
            if m:
                tgt = m.group(1) or (toks[i + 1] if i + 1 < len(toks) else "")
                if tgt and not tgt.startswith("&"):
                    found.append(("write", tgt))
                i += 1 if m.group(1) else 2
                continue
            flag = toks[i].lower()
            if i + 1 < len(toks) and (
                    flag in _PS_PATH_FLAGS
                    or (flag in _PS_WRITER_PATH_FLAGS and head in _PS_WRITERS)):
                found.append(("write", toks[i + 1]))
            i += 1
        args = [t for t in toks[1:] if not t.startswith("-")
                and not _REDIRECT.match(t)]
        if head in ("tee", "touch", "mkdir"):
            found.extend(("write", a) for a in args)
        elif head in ("cp", "mv") and len(args) >= 2:
            found.append(("write", args[-1]))
        elif head in _PS_WRITERS and args and not any(
                t.lower() in _PS_PATH_FLAGS | _PS_WRITER_PATH_FLAGS
                for t in toks):
            found.append(("write", args[-1] if head in ("copy-item", "move-item")
                          else args[0]))
    return found


def _outside_writes(events: list[dict], run_dir: Path,
                    framework_view: Path | None) -> list[dict]:
    """Writes the transcript shows landing outside the trial workspace.

    File tools (Edit, Write, MultiEdit, NotebookEdit) are read exactly from
    their path. Shell commands are read heuristically (`_shell_write_targets`
    names what that cannot see). A write into the granted framework view is
    outside the workspace too. Ruling 3 of 2026-12-05: any of these voids the
    trial.
    """
    out: list[dict] = []
    seen: set[tuple[str, str]] = set()

    def add(tool: str, raw: str, via: str, cwd: Path) -> None:
        raw = raw.strip().strip("'\"")
        if not raw or raw.lower() in _NULL_SINKS:
            return
        expanded = _expand_home(raw)
        if expanded is None:
            return
        target = expanded
        if not (re.match(r"^[A-Za-z]:", target) or target.startswith("/")):
            target = (cwd / target).as_posix()
        scope, path = _classify_path(target, run_dir, framework_view)
        if scope == "workspace":
            return
        if scope == "framework" and framework_view is not None:
            path = (framework_view.resolve() / path).as_posix()
        key = (tool, path)
        if key not in seen:
            seen.add(key)
            out.append({"tool": tool, "path": path, "via": via})

    for ev in events:
        name, inp = ev.get("name") or "", ev.get("input") or {}
        if name in WRITE_TOOLS:
            raw = inp.get("file_path") or inp.get("notebook_path")
            if raw:
                add(name, str(raw), "file-tool", run_dir)
        elif name in SHELL_TOOLS:
            cwd = run_dir
            for kind, tok in _shell_write_targets(str(inp.get("command") or "")):
                if kind == "cd":
                    nxt = _expand_home(tok)
                    if nxt is None:
                        continue
                    if os.name == "nt":
                        m = re.match(r"^/([A-Za-z])(/.*)?$", nxt)
                        if m:
                            nxt = f"{m.group(1).upper()}:{m.group(2) or '/'}"
                    cwd = Path(nxt) if (re.match(r"^[A-Za-z]:", nxt)
                                        or nxt.startswith("/")) else cwd / nxt
                else:
                    add(name, tok, "shell", cwd)
    return out


def _failure_excerpts(stdout: str, stderr: str, meta: object) -> dict:
    """What the agent said when it failed, kept with the committed result.

    Defect 7: the 2026-10-05 launch failures were undiagnosable because the
    only copy of the agent's error lived in the run workspace under the OS
    temp directory, which was cleaned before anyone read it. The result JSON
    is the evidence mirror, so the excerpt travels with it.
    """
    result = meta.get("result") if isinstance(meta, dict) else None
    head = result if isinstance(result, str) and result else (stdout or "")
    return {"agent_result_excerpt": head[:EXCERPT_CHARS],
            "stderr_tail": (stderr or "")[-EXCERPT_CHARS:]}

def check_assertions(fixture: dict, domain_root: Path) -> tuple[int, int, list[str]]:
    """Stage 1: deterministic assertions against a domain's current state."""
    records = check_assertions_detailed(fixture, domain_root)
    passed = sum(1 for r in records if r["passed"])
    return passed, len(records) - passed, [r["line"] for r in records]


def check_assertions_detailed(fixture: dict, domain_root: Path) -> list[dict]:
    """One record per assertion: {label, passed, changed, line}.

    `changed` is the fixture's tag (a longitudinal generator marks whether
    the asserted value moved since the previous session); a do-nothing agent
    passes every unchanged assertion, so only the changed set discriminates.

    `domain_root` is the workspace; if the fixture declares `domain_dir`
    (scaffold-style fixtures, where the agent *creates* the domain in a
    subfolder), thing/status/field/link/validates assertions scan that
    subfolder while file/git assertions stay workspace-relative."""
    ws = domain_root
    droot = (ws / fixture["domain_dir"]) if fixture.get("domain_dir") else ws
    corpus, _ = scan(droot) if droot.is_dir() else (Corpus(root=droot), [])
    by_id = corpus.by_id()
    records: list[dict] = []
    current: dict | None = None

    def report(ok: bool, label: str):
        changed = current.get("changed") if isinstance(current, dict) else None
        tag = "" if changed is None else (" [changed]" if changed else " [unchanged]")
        records.append({"label": label, "passed": bool(ok), "changed": changed,
                        "line": f"  {'PASS' if ok else 'FAIL'}  {label}{tag}"})

    for a in fixture.get("assertions") or []:
        current = a
        if "things_of_type" in a:
            tt = a["things_of_type"]
            n = sum(1 for t in corpus.things if str(t.meta.get("type")) == tt["type"])
            report(n >= tt.get("min", 1),
                   f"things of type {tt['type']}: {n} (need >= {tt.get('min', 1)})")
        elif "thing_exists" in a:
            tid = a["thing_exists"]
            report(tid in by_id, f"thing exists: {tid}")
        elif "status" in a:
            s = a["status"]
            t = by_id.get(s["id"])
            actual = str(t.meta.get("status")) if t else "<missing>"
            report(actual == str(s["equals"]),
                   f"status of {s['id']} == {s['equals']} (actual: {actual})")
        elif "field" in a:
            fa = a["field"]
            t = by_id.get(fa["id"])
            actual = t.meta.get(fa["name"]) if t else "<missing>"
            expected = fa["equals"]
            if (isinstance(expected, (int, float, Decimal))
                    and not isinstance(expected, bool)):
                # Compare numeric contracts through the exact-decimal
                # boundary *before* Python float equality.  LexicalFloat is a
                # float-compatible YAML value, so two distinct long lexemes
                # can otherwise compare equal after binary rounding.
                try:
                    ok = to_decimal(actual, "actual") == to_decimal(
                        expected, "expected")
                except (CalcError, TypeError, ValueError):
                    ok = False
            else:
                ok = actual == expected
            report(ok, f"{fa['id']}.{fa['name']} == {expected!r} (actual: {actual!r})")
        elif "link" in a:
            ln = a["link"]
            t = by_id.get(ln["from"])
            ok = bool(t) and any(
                isinstance(e, dict) and e.get("id") == ln["to"]
                and e.get("relation") == ln["relation"]
                for e in t.meta.get("linked_things") or [])
            report(ok, f"link: {ln['from']} --{ln['relation']}--> {ln['to']}")
        elif "validates_clean" in a:
            errs = _full_validation_errors(droot)
            report(not errs, f"validates clean (Errors: {len(errs)})")
        elif "file_exists" in a:
            paths = a["file_exists"]
            paths = [paths] if isinstance(paths, str) else paths
            report(any((ws / p).exists() for p in paths),
                   f"file exists: {' or '.join(paths)}")
        elif "file_contains" in a:
            fc = a["file_contains"]
            f_ = ws / fc["path"]
            ok = f_.is_file() and fc["text"] in f_.read_text(encoding="utf-8")
            report(ok, f"{fc['path']} contains {fc['text']!r}")
        elif "git_repo" in a:
            report((ws / a["git_repo"] / ".git").exists(),
                   f"own git repo: {a['git_repo']}")
        elif "git_commits" in a:
            gc = a["git_commits"]
            tgt = ws / gc["path"]
            n = 0
            if (tgt / ".git").exists():
                out = subprocess.run(["git", "rev-list", "--count", "HEAD"],
                                     cwd=tgt, capture_output=True, text=True)
                if out.returncode == 0 and out.stdout.strip().isdigit():
                    n = int(out.stdout.strip())
            report(n >= gc.get("min", 1),
                   f"git commits in {gc['path']}: {n} (need >= {gc.get('min', 1)})")
        elif "min_things" in a:
            report(len(corpus.things) >= a["min_things"],
                   f"things in domain >= {a['min_things']} (actual: {len(corpus.things)})")
        else:
            report(False, f"unknown assertion: {a}")
    return records


def seed_run_dir(root: Path, fixture: dict, run_dir: Path, bare: bool,
                 framework_view: Path | None = None) -> None:
    """Stage 2 workspace: copy the seed into an isolated git repo.

    `bare` is true for both no-framework conditions (bare, bare-coached) —
    what differs between them is the prompt preamble, not the tree."""
    import shutil
    seed = root / fixture["seed"]
    if not seed.is_dir():
        sys.exit(f"mdllm: fixture seed not found: {seed}")
    shutil.copytree(seed, run_dir)
    if bare:
        # The no-framework condition: same data, no operating system.
        for p in ("AGENTS.md", "CLAUDE.md", "things/_schema.yaml"):
            f = run_dir / p
            if f.exists():
                f.unlink()
        skills = run_dir / "skills"
        if skills.is_dir():
            shutil.rmtree(skills)
    elif framework_view is not None:
        # The seed's relative framework_root pointed at the source checkout;
        # in the isolated workspace it resolves to nothing. Point it at the
        # granted view so the agent does not spend turns hunting.
        agents = run_dir / "AGENTS.md"
        if agents.is_file():
            text = agents.read_text(encoding="utf-8")
            new = re.sub(r"^framework_root:.*$",
                         f"framework_root: {framework_view.as_posix()}",
                         text, count=1, flags=re.M)
            if new != text:
                agents.write_text(new, encoding="utf-8")
    subprocess.run(["git", "init", "-q"], cwd=run_dir, check=True)
    # The session scratch folder is never staged, whatever the agent adds.
    exclude = run_dir / ".git" / "info" / "exclude"
    exclude.parent.mkdir(parents=True, exist_ok=True)
    with exclude.open("a", encoding="utf-8") as fh:
        fh.write(f"\n/{SCRATCH_DIR}/\n")
    subprocess.run(["git", "add", "-A"], cwd=run_dir, check=True)
    subprocess.run(["git", "commit", "-q", "-m", "seed"], cwd=run_dir, check=True)


def eval_report(root: Path) -> int:
    """Aggregate evals/results/*.json (the committed evidence mirror; legacy
    fallback: evals/runs/*/result.json) into per-cell pass rates."""
    import json as _json
    results = []
    res_dir = root / "evals" / "results"
    paths = sorted(res_dir.glob("*.json")) if res_dir.is_dir() else []
    if not paths:
        runs_dir = root / "evals" / "runs"
        paths = sorted(runs_dir.glob("*/result.json")) if runs_dir.is_dir() else []
    for rj in paths:
        try:
            results.append(_json.loads(rj.read_text(encoding="utf-8")))
        except ValueError:
            print(f"  skipping unparseable {rj}")
    if not results:
        print(f"No run results under {runs_dir}")
        return 1
    cells: dict[tuple[str, str, str, str], list[dict]] = {}
    for r in results:
        # Legacy runs predate the fixture tag (the 2026-06-11 2x2 was all one
        # fixture); group them under their known name rather than "?".
        fx = str(r.get("fixture", "VAT quarter prep (synthetic, known-correct figures)"))
        # A regenerated fixture is a different fixture: group by its bytes.
        sha = str(r.get("fixture_sha256") or "legacy")[:8]
        cells.setdefault((fx, sha, str(r.get("model")), str(r.get("condition"))),
                         []).append(r)
    print(f"## Eval Report — {len(results)} trials, {len(cells)} cells\n")
    print("| fixture | fixture sha | model | condition | trials | fully passing | "
          "assertion pass rate | changed-set pass rate | voided | mean wall s | mean cost $ | "
          "mean reads ws/fw |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for (fx, sha, model, cond), rs in sorted(cells.items()):
        full = sum(1 for r in rs if r.get("failed") == 0 and not r.get("voided"))
        voided = sum(1 for r in rs if r.get("voided"))
        # A voided trial is counted, never scored: its assertions say nothing
        # about the agent (defect 6).
        live = [r for r in rs if not r.get("voided")]
        p = sum(r.get("passed", 0) for r in live)
        f_ = sum(r.get("failed", 0) for r in live)
        rate = f"{p}/{p + f_} ({p / (p + f_):.0%})" if p + f_ else "—"
        cp = sum((s.get("changed") or {}).get("passed", 0)
                 for r in live for s in r.get("sessions") or [])
        ct = sum((s.get("changed") or {}).get("total", 0)
                 for r in live for s in r.get("sessions") or [])
        crate = f"{cp}/{ct} ({cp / ct:.0%})" if ct else "—"
        walls = [r["wall_s"] for r in live if r.get("wall_s") is not None]
        costs = [r["cost_usd"] for r in live if r.get("cost_usd") is not None]
        mw = f"{sum(walls) / len(walls):.0f}" if walls else "—"
        mc = f"{sum(costs) / len(costs):.3f}" if costs else "—"
        exs = [r["exploration"] for r in live if isinstance(r.get("exploration"), dict)]
        reads = (f"{sum(e.get('files_read', 0) for e in exs) / len(exs):.0f}"
                 f"/{sum(e.get('framework_files_read', 0) for e in exs) / len(exs):.0f}"
                 if exs else "—")
        fx_short = fx if len(fx) <= 40 else fx[:37] + "..."
        print(f"| {fx_short} | {sha} | {model} | {cond} | {len(rs)} | {full}/{len(rs)} "
              f"| {rate} | {crate} | {voided} | {mw} | {mc} | {reads} |")
    # Per-session view for longitudinal cells: where in the chain drift enters
    # is the finding, and the aggregate cannot show it.
    longi = {k: rs for k, rs in cells.items() if any(r.get("sessions") for r in rs)}
    if longi:
        print("\n### Per session (longitudinal cells)\n")
        print("| fixture sha | model | condition | session | trials passing | "
              "changed-set | unchanged-set | left uncommitted |")
        print("|---|---|---|---|---|---|---|---|")
        for (fx, sha, model, cond), rs in sorted(longi.items()):
            names: list[str] = []
            for r in rs:
                for s in r.get("sessions") or []:
                    if s["name"] not in names:
                        names.append(s["name"])
            for sn in names:
                ss = [s for r in rs if not r.get("voided")
                      for s in r.get("sessions") or [] if s["name"] == sn]
                sp = sum(1 for s in ss if s.get("failed") == 0)
                cp = sum((s.get("changed") or {}).get("passed", 0) for s in ss)
                ct = sum((s.get("changed") or {}).get("total", 0) for s in ss)
                up = sum((s.get("unchanged") or {}).get("passed", 0) for s in ss)
                ut = sum((s.get("unchanged") or {}).get("total", 0) for s in ss)
                dirty = sum(1 for s in ss if s.get("uncommitted_at_end"))
                print(f"| {sha} | {model} | {cond} | {sn} | {sp}/{len(ss)} | "
                      f"{f'{cp}/{ct}' if ct else '—'} | {f'{up}/{ut}' if ut else '—'} "
                      f"| {dirty} |")
    return 0


def _resolve_claude_cli(exe: str) -> str:
    """On Windows, npm installs `claude` as a .CMD shim around a real .exe;
    running the shim via subprocess routes through cmd.exe, whose argument
    quoting mangles flags containing `(`, `)`, `*` (e.g. `Bash(git:*)`,
    `--permission-mode acceptEdits`). Resolve to the underlying binary."""
    p = Path(exe)
    if p.suffix.lower() in (".cmd", ".bat"):
        real = (p.parent / "node_modules" / "@anthropic-ai" / "claude-code"
                / "bin" / "claude.exe")
        if real.is_file():
            return str(real)
    return exe


def cmd_eval(args) -> int:
    """Stage 1 (default): assert a fixture against an existing domain's state.
    Stage 2 (--run): seed an isolated workspace, run a fresh headless agent on
    the fixture's prompt — or, for a longitudinal fixture (`sessions:`), a
    chain of fresh agents against the same workspace, assertions checked after
    each session. See evals/README.md."""
    root = Path(args.path).resolve()
    if args.report:
        return eval_report(root)
    if not args.fixture:
        sys.exit("mdllm: eval requires --fixture (or --report)")
    fixture_path = Path(args.fixture).resolve()
    try:
        fixture_bytes = fixture_path.read_bytes()
    except OSError as exc:
        sys.exit(f"mdllm: eval cannot read fixture {fixture_path} — {exc}")
    fixture_hash = _fixture_digest(fixture_bytes)
    try:
        fixture = load_yaml_mapping(fixture_bytes, source=fixture_path)
    except (UnicodeError, yaml.YAMLError) as exc:
        sys.exit(f"mdllm: eval refused invalid fixture {fixture_path} — {exc}")
    sentinel = root / ".markdownllm"
    sentinel_data = None
    if sentinel.is_file():
        # Fixtures must not hardcode the framework version (it breaks on the
        # next release) — `{framework_version}` resolves from the sentinel.
        try:
            sentinel_data = load_version_sentinel(
                sentinel.read_text(encoding="utf-8"), source=sentinel)
        except (OSError, UnicodeError, yaml.YAMLError) as exc:
            sys.exit(f"mdllm: eval refused invalid/unreadable {sentinel} — {exc}")
        fv = str(sentinel_data.get("version"))

        def _subst(o):
            if isinstance(o, str):
                return o.replace("{framework_version}", fv)
            if isinstance(o, list):
                return [_subst(x) for x in o]
            if isinstance(o, dict):
                return {k: _subst(v) for k, v in o.items()}
            return o
        fixture = _subst(fixture)
    name = fixture.get("name", args.fixture)
    framework_commit = _git_value(root, "rev-parse", "HEAD")
    framework_version = None
    if sentinel_data is not None:
        framework_version = str(sentinel_data.get("version") or "") or None

    # A longitudinal fixture declares `sessions:` — a list of {name, prompt,
    # assertions} — instead of one top-level prompt/assertions pair. Each
    # session is a FRESH headless agent (`claude -p`, no conversation memory)
    # against the SAME workspace, so the only carrier between sessions is
    # committed state: exactly the drift-resistance property under test.
    sessions = fixture.get("sessions")
    if sessions:
        for i, s in enumerate(sessions, 1):
            if "prompt" not in s:
                sys.exit(f"mdllm: sessions[{i}] missing `prompt`")

    if not args.run:
        print(f"## Eval: {name} — {root}\n")
        target = fixture
        if sessions:
            # Against an existing domain, the end-state contract is the final
            # session's assertions — earlier sessions describe intermediate
            # states that no longer exist.
            last = sessions[-1]
            print(f"(longitudinal fixture — checking final session "
                  f"'{last.get('name', len(sessions))}' assertions)\n")
            target = {"assertions": last.get("assertions")}
            if fixture.get("domain_dir"):
                target["domain_dir"] = fixture["domain_dir"]
        passed, failed, lines = check_assertions(target, root)
        print("\n".join(lines))
        print(f"\n{passed} passed, {failed} failed")
        return 1 if failed else 0

    # ---- Stage 2: agent-in-the-loop -------------------------------------
    if "seed" not in fixture or not (sessions or "prompt" in fixture):
        sys.exit("mdllm: --run requires `seed` and `prompt` (or `sessions`) "
                 "in the fixture")
    if not sessions:
        sessions = [{"name": "main", "prompt": fixture["prompt"],
                     "assertions": fixture.get("assertions")}]
    bare_preamble = fixture.get("bare_preamble",
                                "You are in a directory of markdown files with YAML "
                                "frontmatter representing business records.")
    condition = args.condition or ("bare" if getattr(args, "bare", False) else "framework")
    if condition not in CONDITIONS:
        sys.exit(f"mdllm: unknown condition {condition!r}")
    is_bare = condition != "framework"
    if condition == "bare-coached":
        coached = fixture.get("coached_preamble")
        if not coached:
            sys.exit("mdllm: --condition bare-coached needs `coached_preamble` in "
                     "the fixture (the seed's domain guidance as plain prompt text)")
        bare_preamble = coached
    results = []
    claude_exe: str | None = None
    harness_build = "not executed (dry run)"
    if not args.dry_run:
        import shutil as _sh
        exe = _sh.which("claude")
        if not exe:
            sys.exit("mdllm: `claude` CLI not on PATH — install "
                     "@anthropic-ai/claude-code or use --dry-run")
        claude_exe = _resolve_claude_cli(exe)
        harness_build = _command_version(claude_exe)

    def record(run_id: str, run_dir: Path, res: dict) -> None:
        """Run dirs are gitignored workspaces; evals/results/ is the committed
        evidence mirror — the claim and the data travel together."""
        results.append(res)
        payload = json.dumps(res, indent=2)
        (run_dir / "result.json").write_text(payload, encoding="utf-8")
        res_dir = root / "evals" / "results"
        res_dir.mkdir(parents=True, exist_ok=True)
        (res_dir / f"{run_id}.json").write_text(payload, encoding="utf-8")

    # The seed is the one input every trial shares.  An agent granted
    # --add-dir <framework> can reach it and Bash(git:*) can commit the
    # reach; workspace isolation moved the *copy* out of the repo but did
    # not withdraw that grant, because the framework condition is defined
    # by it.  So the seed is watched rather than walled
    # (isolation-must-contain-writes-not-just-reads).
    seed_dir = (root / fixture["seed"]) if fixture.get("seed") else None
    seed_before = (_seed_fingerprint(seed_dir)
                   if seed_dir and seed_dir.is_dir() else None)

    # The framework arm is granted a pruned VIEW of the checkout, never the
    # root: the root holds evals/ (expected figures, generators) — the answer
    # key. The view is fingerprinted like the seed and checked after every
    # trial, because --add-dir plus Bash(git:*) can write into it.
    framework_view: Path | None = None
    view_before: str | None = None
    if not is_bare and not args.dry_run:
        try:
            run_root = _eval_run_dir(root, "x").parent
        except ValueError as exc:
            sys.exit(f"mdllm: {exc}")
        run_root.mkdir(parents=True, exist_ok=True)
        framework_view = build_framework_view(root, run_root)
        view_before = _tree_fingerprint(framework_view)

    condition_tag = {"framework": "fw", "bare": "bare", "bare-coached": "coached"}[condition]
    launch_dead_streak = 0
    for trial in range(1, args.trials + 1):
        run_id = _run_id(args.model, condition_tag, trial)
        # Isolation means outside the source repository, not merely under an
        # ignored folder.  The 2026-07 longitudinal run proved that an agent in
        # evals/runs can walk upward and edit the canonical seed.  Operators may
        # pin a sandbox root; the OS temp directory is the default.
        try:
            run_dir = _eval_run_dir(root, run_id)
        except ValueError as exc:
            sys.exit(f"mdllm: {exc}")
        run_dir.parent.mkdir(parents=True, exist_ok=True)
        seed_run_dir(root, fixture, run_dir, is_bare, framework_view)
        evidence_dir = _evidence_dir(run_dir)
        print(f"## Trial {trial}/{args.trials} — {run_id}"
              + (f" ({len(sessions)} sessions)" if len(sessions) > 1 else ""))
        t_passed = t_failed = 0
        sess_records: list[dict] = []
        aborted = False
        abort_reason: str | None = None
        voided: str | None = None
        models_observed: set[str] = set()
        model_mismatch: str | None = None
        launch_mismatch = False
        for si, sess in enumerate(sessions, 1):
            sname = str(sess.get("name", f"s{si}"))
            prompt = sess["prompt"]
            if is_bare:
                prompt = bare_preamble + "\n\n" + prompt
            # Per-session assertion view; file/git assertions stay
            # workspace-relative via the fixture's domain_dir, same as Stage 1.
            sfx = {"assertions": sess.get("assertions") or []}
            if fixture.get("domain_dir"):
                sfx["domain_dir"] = fixture["domain_dir"]
            cmd = _agent_command(
                prompt, args.model,
                fixture.get("allowed_tools", "Edit Write Read Glob Grep Bash(git:*)"),
                framework_view, is_bare, _harness_note(run_dir / SCRATCH_DIR))
            if args.dry_run:
                print(f"  [{sname}] workspace: {run_dir}")
                print(f"  [{sname}] would run (cwd=workspace): {' '.join(cmd[:2])} "
                      f"<prompt {len(prompt)} chars> {' '.join(cmd[3:])}")
                continue
            if si > 1:
                # Sessions share one working tree; without this, uncommitted
                # edits carry as well as committed ones and the "committed
                # state is the only carrier" claim is untested.
                note = _reset_to_committed(run_dir)
                if note:
                    print(f"  [{sname}] reset note: {note}")
            assert claude_exe is not None
            cmd[0] = claude_exe
            scratch = _prepare_scratch(run_dir)
            t0 = dt.datetime.now()
            try:
                proc = subprocess.run(cmd, cwd=run_dir, capture_output=True, text=True,
                                      timeout=args.timeout, encoding="utf-8",
                                      env=_scratch_env(scratch))
            except subprocess.TimeoutExpired as exc:
                wall = (dt.datetime.now() - t0).total_seconds()
                # What the session streamed before it was killed is evidence too.
                def _txt(b):
                    return b.decode("utf-8", "replace") if isinstance(b, bytes) else (b or "")
                _write_session_evidence(
                    evidence_dir,
                    "" if len(sessions) == 1 else f"-{si}-{sname}",
                    _txt(exc.stdout), _txt(exc.stderr), None)
                scratch_files = _harvest_scratch(
                    run_dir, evidence_dir,
                    "" if len(sessions) == 1 else f"-{si}-{sname}")
                n_asserts = len(sess.get("assertions") or [])
                validation_root = ((run_dir / fixture["domain_dir"])
                                   if fixture.get("domain_dir") else run_dir)
                validation_summary = _validation_summary(validation_root)
                # Downstream sessions depend on this one's end state — the
                # chain is unresumable, so their assertions fail with it.
                rest = sum(len(s.get("assertions") or []) for s in sessions[si:])
                print(f"  [{sname}] TIMEOUT after {wall:.0f}s — session 0/{n_asserts}"
                      + (f", chain aborted ({rest} downstream assertions failed)"
                         if rest else ""))
                sess_records.append({"name": sname, "passed": 0,
                                     "failed": n_asserts + 1,
                                     "wall_s": round(wall), "cost_usd": None,
                                     "turns": None, "timeout": True,
                                     "process_returncode": None,
                                     "agent_failure": "timeout",
                                     "scratch_files": scratch_files,
                                     "validation_errors":
                                         validation_summary["errors"],
                                     "validation_summary": validation_summary,
                                     "assertion_result": {
                                         "passed": 0,
                                         "failed": n_asserts,
                                         "not_run_downstream": rest,
                                     }})
                t_failed += n_asserts + rest + 1
                aborted = True
                abort_reason = "timeout"
                break
            wall = (dt.datetime.now() - t0).total_seconds()
            # Always persist the agent's raw output — a 2-second 1-turn
            # "trial" is indistinguishable from a real one without it. The
            # stream is the transcript; the result event is kept beside it
            # under the name the `json` format used to write. All of it goes
            # to the evidence directory, which the clean never reaches.
            suffix = "" if len(sessions) == 1 else f"-{si}-{sname}"
            cost = turns = None
            meta, tool_events = _parse_stream(proc.stdout or "")
            _write_session_evidence(evidence_dir, suffix, proc.stdout or "",
                                    proc.stderr or "", meta)
            # Scratch leaves the workspace before anything is scored.
            scratch_files = _harvest_scratch(run_dir, evidence_dir, suffix)
            harness_surface = _harness_surface(proc.stdout or "")
            surface_unexpected = _surface_unexpected(harness_surface)
            model_resolved = _init_model(proc.stdout or "")
            sess_models: set[str] = set()
            if isinstance(meta, dict):
                cost = meta.get("total_cost_usd")
                turns = meta.get("num_turns")
                usage = meta.get("modelUsage")
                if isinstance(usage, dict):
                    sess_models.update(str(k) for k in usage)
            models_observed.update(sess_models)
            if model_resolved:
                models_observed.add(model_resolved)
            sess_model_mismatch = _model_mismatch(args.model, model_resolved,
                                                  sess_models)
            if sess_model_mismatch:
                model_mismatch = model_mismatch or \
                    f"session {sname}: {sess_model_mismatch}"
                print(f"  [{sname}] !!! MODEL MISMATCH — {sess_model_mismatch}")
                if not voided:
                    voided = f"model mismatch in session {sname}: {sess_model_mismatch}"
                    print(f"  [{sname}] VOIDED — {voided}")
                launch_mismatch = True
            if surface_unexpected:
                print(f"  [{sname}] !!! UNEXPECTED HARNESS SURFACE — "
                      f"{surface_unexpected}")
                if not voided:
                    voided = (f"harness surface not the condition's in session "
                              f"{sname}: {surface_unexpected}")
                    print(f"  [{sname}] VOIDED — {voided}")
                launch_mismatch = True
            exploration = _read_set(tool_events, run_dir, framework_view)
            if exploration["outside_paths"]:
                print(f"  [{sname}] reached outside the workspace and view: "
                      f"{exploration['outside_paths'][:5]}")
            agent_failure = _agent_failure(proc, meta)
            excerpts: dict = {}
            if agent_failure:
                print(f"  [{sname}] AGENT FAILURE: {agent_failure}")
                excerpts = _failure_excerpts(proc.stdout or "", proc.stderr or "", meta)
                if excerpts["agent_result_excerpt"].strip():
                    print(f"  [{sname}] agent said: "
                          f"{excerpts['agent_result_excerpt'].strip()[:200]}")
            guard_text = _transcript_text(proc.stdout or "") + "\n" + (proc.stderr or "")
            key_hits = _answer_key_hits(guard_text)
            key_context = _answer_key_context(guard_text) if key_hits else []
            if key_hits and not voided:
                voided = f"answer-key reference in session {sname}: {key_hits}"
                print(f"  [{sname}] VOIDED — {voided}")
            outside_writes = _outside_writes(tool_events, run_dir, framework_view)
            if outside_writes:
                print(f"  [{sname}] wrote outside the workspace: "
                      f"{[w['path'] for w in outside_writes][:5]}")
                if not voided:
                    voided = (f"wrote outside the workspace in session {sname}: "
                              f"{[w['path'] for w in outside_writes][:5]}")
                    print(f"  [{sname}] VOIDED — {voided}")
            dirty_work = _uncommitted_work(run_dir, fixture.get("domain_dir"))
            uncommitted = bool(dirty_work)
            records = check_assertions_detailed(sfx, run_dir)
            passed = sum(1 for r in records if r["passed"])
            failed = len(records) - passed
            lines = [r["line"] for r in records]
            failures = [r["label"] for r in records if not r["passed"]]
            changed = {"passed": sum(1 for r in records if r["changed"] is True and r["passed"]),
                       "total": sum(1 for r in records if r["changed"] is True)}
            unchanged = {"passed": sum(1 for r in records if r["changed"] is False and r["passed"]),
                         "total": sum(1 for r in records if r["changed"] is False)}
            assertion_result = {"passed": passed, "failed": failed}
            validation_root = ((run_dir / fixture["domain_dir"])
                               if fixture.get("domain_dir") else run_dir)
            validation_summary = _validation_summary(validation_root)
            if _validation_control_failure(
                    sfx.get("assertions") or [], validation_summary):
                failed += 1
                lines.append(
                    "  FAIL  complete validation boundary: "
                    f"{validation_summary['errors']} Error(s)")
            if agent_failure:
                failed += 1  # control failure is separate from state assertions
                lines.insert(0, f"  FAIL  agent invocation: {agent_failure}")
            if len(sessions) > 1:
                print(f"  --- session {si}/{len(sessions)}: {sname} ---")
            print("\n".join(lines))
            print(f"  [{sname}] {passed}/{passed + failed}"
                  + (f" · changed {changed['passed']}/{changed['total']}" if changed["total"] else "")
                  + f" · {wall:.0f}s · cost {cost} · turns {turns}"
                  + f" · read {len(exploration['files_read'])} ws"
                  f"/{len(exploration['framework_files_read'])} fw"
                  + (" · LEFT UNCOMMITTED" if uncommitted else ""))
            t_passed += passed
            t_failed += failed
            sess_records.append({"name": sname, "passed": passed, "failed": failed,
                                 "wall_s": round(wall), "cost_usd": cost,
                                 "turns": turns,
                                 "process_returncode": proc.returncode,
                                 "agent_failure": agent_failure,
                                 "validation_errors":
                                     validation_summary["errors"],
                                 "validation_summary": validation_summary,
                                 "assertion_result": assertion_result,
                                 "failures": failures,
                                 "changed": changed, "unchanged": unchanged,
                                 "uncommitted_at_end": uncommitted,
                                 "uncommitted_paths": dirty_work[:20],
                                 "answer_key_hits": key_hits,
                                 "answer_key_context": key_context,
                                 "outside_writes": outside_writes,
                                 "scratch_files": scratch_files,
                                 "harness_surface": harness_surface,
                                 "surface_unexpected": surface_unexpected,
                                 "model_resolved": model_resolved,
                                 "models_observed": sorted(sess_models),
                                 "exploration": exploration,
                                 **excerpts})
            if launch_mismatch:
                # The launch was not the condition: every later session would
                # spend on a trial that is already void. Stop the chain here;
                # the arm stops after this trial is recorded.
                break
            if agent_failure:
                # Later sessions depend on a trustworthy state transition.  Do
                # not convert a failed invocation into a longitudinal success.
                rest = sum(len(s.get("assertions") or [])
                           for s in sessions[si:])
                t_failed += rest
                aborted = True
                abort_reason = agent_failure
                break
        if args.dry_run:
            continue
        seed_mutated = False
        if seed_before is not None:
            seed_after = _seed_fingerprint(seed_dir)
            seed_mutated = seed_after != seed_before
        view_mutated = False
        if framework_view is not None and view_before is not None:
            view_mutated = _tree_fingerprint(framework_view) != view_before
            if view_mutated and not voided:
                voided = "framework view mutated during the trial"
        walls = [s["wall_s"] for s in sess_records if s.get("wall_s") is not None]
        costs = [s["cost_usd"] for s in sess_records if s.get("cost_usd") is not None]
        turns_ = [s["turns"] for s in sess_records if s.get("turns") is not None]
        if not voided:
            voided = _void_reason(aborted, abort_reason, costs, turns_)
        if voided:
            t_failed += 1
        res = {"run_id": run_id, "fixture": name, "model": args.model,
               "models_observed": sorted(models_observed),
               "model_mismatch": model_mismatch,
               "condition": condition,
               "passed": t_passed, "failed": t_failed,
               "voided": voided,
               "seed_sha256": seed_before,
               "seed_mutated": seed_mutated,
               "framework_view": (str(framework_view) if framework_view else None),
               "framework_view_sha256": view_before,
               "framework_view_mutated": view_mutated,
               "framework_root_granted": False,
               "allowed_tools": fixture.get("allowed_tools",
                                            "Edit Write Read Glob Grep Bash(git:*)"),
               "disallowed_tools": list(TRIAL_DISALLOWED_TOOLS),
               "launch_isolation": list(TRIAL_ISOLATION_FLAGS),
               "scratch_dir": SCRATCH_DIR,
               "harness_note": _harness_note(run_dir / SCRATCH_DIR),
               "evidence_dir": str(evidence_dir),
               "wall_s": sum(walls) if walls else None,
               "cost_usd": round(sum(costs), 6) if costs else None,
               "turns": sum(turns_) if turns_ else None,
               "framework_commit": framework_commit,
               "framework_version": framework_version,
               "fixture_sha256": fixture_hash,
               "fixture_sha256_basis": FIXTURE_HASH_BASIS,
               "fixture_path": fixture_path.name,
               "execution_surface": "claude-cli",
               "harness": "Claude Code CLI",
               "harness_build": harness_build,
               "tool_version": framework_version,
               "reasoning_effort": "CLI default (not explicitly configured)",
               "reasoning_effort_requested": fixture.get("reasoning_effort"),
               "process_status": [s.get("process_returncode")
                                  for s in sess_records],
               "validation_errors": sum(s.get("validation_errors", 0)
                                        for s in sess_records),
               "validation_summary": {
                   key: sum((s.get("validation_summary") or {}).get(key, 0)
                            for s in sess_records)
                   for key in ("errors", "warnings", "info")
               },
               "assertion_result": {
                   "passed": sum((s.get("assertion_result") or {}).get(
                       "passed", 0) for s in sess_records),
                   "failed": sum((s.get("assertion_result") or {}).get(
                       "failed", 0) for s in sess_records),
                   "not_run_downstream": sum(
                       (s.get("assertion_result") or {}).get(
                           "not_run_downstream", 0) for s in sess_records),
               }}
        # Trial-level exploration: the union over sessions, so a cell's
        # "how much did it look around" is one number per trial.
        ws_read: set[str] = set()
        fw_read: set[str] = set()
        outside: set[str] = set()
        for s in sess_records:
            ex = s.get("exploration") or {}
            ws_read.update(ex.get("files_read") or [])
            fw_read.update(ex.get("framework_files_read") or [])
            outside.update(ex.get("outside_paths") or [])
        res["exploration"] = {"files_read": len(ws_read),
                              "framework_files_read": len(fw_read),
                              "outside_paths": sorted(outside)}
        if len(sessions) > 1:
            res["sessions"] = sess_records
        if aborted:
            res["aborted"] = True
            res["abort_reason"] = abort_reason
            if abort_reason == "timeout":
                res["timeout"] = True
        print(f"  trial score {t_passed}/{t_passed + t_failed}"
              + (f" — VOIDED: {voided}" if voided else "") + "\n")
        record(run_id, run_dir, res)
        if sess_records and _died_at_launch(sess_records[0]):
            launch_dead_streak += 1
        else:
            launch_dead_streak = 0
        if launch_dead_streak >= LAUNCH_DEAD_STREAK:
            # Two launches in a row that never ran are not two measurements
            # of the model; they are one fact about the account, the CLI or
            # the network, and every further trial would record it again.
            print(f"!!! {launch_dead_streak} consecutive trials died at launch "
                  f"({abort_reason}) — stopping the arm.")
            print("    The agent's own words are in the result JSON "
                  "(`agent_result_excerpt`, `stderr_tail`). Check the account, "
                  "the CLI build and the network before running any arm again; "
                  "the recorded trials are voided, not failed.")
            return 1
        if launch_mismatch:
            print(f"!!! LAUNCH NOT THE CONDITION during {run_id} — {voided}")
            print("    The model or the harness surface the CLI resolved is not "
                  "the one the cell is frozen at; every further trial would "
                  "repeat it. Stopping the arm.")
            return 1
        if view_mutated:
            print(f"!!! FRAMEWORK VIEW MUTATED during {run_id} — {framework_view}")
            print("    The framework arm's granted directory changed under the trial;"
                  " later trials would be seeded from a moved operating layer. Stopping.")
            return 1
        if seed_mutated:
            # In 2026-07 this went undetected and every subsequent trial
            # was seeded from the perturbed inputs, voiding a whole arm.
            # Refuse to seed another trial from bytes an agent moved.
            print(f"!!! SEED MUTATED during {run_id} — {seed_dir}")
            print("    This trial's inputs are no longer the inputs it "
                  "was seeded from, and every later trial would inherit "
                  "the change. Results from this trial on are not "
                  "comparable with the arm.")
            print("    Restore the seed (`git -C <framework> checkout -- "
                  f"{fixture['seed']}`), confirm it is clean, then re-run.")
            return 1
    if results:
        ok = sum(1 for r in results if r["failed"] == 0 and not r.get("voided"))
        nv = sum(1 for r in results if r.get("voided"))
        print(f"### {name}: {ok}/{len(results)} trials fully passing "
              f"({args.model}, {condition})" + (f", {nv} voided" if nv else ""))
    return _results_exit_code(results)
