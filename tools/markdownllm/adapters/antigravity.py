"""Project-local Google Antigravity lifecycle adapter.

Antigravity (the `agy` CLI and the 2.0 desktop app) reads one workspace
hook file, `.agents/hooks.json`, keyed by hook NAME; each name maps events to
handlers. This adapter owns exactly one name, `markdownllm`, and leaves every
other name to the operator. Entry (`AGENTS.md`) and skills (`.agents/skills/`)
are read natively and need nothing here beyond the skill destination.

Evidence for every choice below is first-hand:
`evidence/antigravity-cli-hook-probes-2026-12-18.md` (probes 0-7, R1-R4) and
the carrier proof recorded in `things/plans/antigravity-adapter.md`.

- **Context: `SessionStart`**, a flat handler list; output
  `injectSteps[].systemMessage.systemMessage`. A ~45 KB injection arrived
  whole.
- **Feedback: `PostToolUse` on `write_file|edit_file`.** Antigravity has no
  additional-context channel after a tool (an unknown key is dropped
  silently); `overwriteResult` reaches the model. A pass prints nothing and
  the write's own result stands.
- **Gate: `PreToolUse` on `run_command`**, reading
  `toolCall.args.CommandLine`; `{"decision": "deny", "reason": ...}` blocks.
  Antigravity fails open on a hook that crashes or times out, so both
  carriers turn their own failures into an explicit deny; a timeout still
  lets the command through, and the git pre-commit hook is the backstop
  (the-gate-is-git-the-harness-is-convenience-2026-12-02).

**The carrier.** A handler is one `command` string, run by `cmd /c` on
Windows and `sh -c` elsewhere, with the `.agents` folder as its working
directory. Each command is ``<sh half> #& <cmd half>``: sh reads ``#`` as the
start of a comment; cmd fails the sh half harmlessly (``exec`` is not a cmd
command) and runs the half after ``&``. The sh half therefore carries no cmd
metacharacter and hands over to `tools/antigravity-hook.sh`, which may pipe;
the cmd half is an encoded PowerShell program. Proved live with `agy` 1.6.0
on 2026-12-20.
"""

from __future__ import annotations

import base64
import json
from pathlib import Path
from typing import Any

from ..adapter_install import TopLevelJsonFragmentPolicy, load_unique_json
from ..harness_diagnostics import AdapterProbe, managed_definition_hash
from ..harness_ports import (
    HANDLER_TIMEOUT_SECONDS, AdapterCapabilities, DiagnosticPresentation,
    HarnessContext, InspectionReport, ManagedFragment,
)
from .project_hook_emission import (
    HASH_PLACEHOLDER, binding_hash_payload, ps_quote,
)

HOOKS_PATH = ".agents/hooks.json"
MEMBER = "markdownllm"

_MOMENTS = ("session-start", "post-write", "pre-commit")
_EVENT = {"session-start": "SessionStart", "post-write": "PostToolUse",
          "pre-commit": "PreToolUse"}
_MATCHER = {"post-write": "write_file|edit_file", "pre-commit": "run_command"}
_CMD_LIMIT = 8191

# Bytes that would change the meaning of either half if a framework path
# carried them: cmd's operators and expansion, sh's quoting and expansion.
_UNSAFE_PATH_CHARS = set("\"'`$%&|<>^!\n\r")

_GATE_PREAMBLE = (
    "MarkdownLLM refused this commit. Follow the gate's instructions below: "
    "walk the dependants it names, then commit again with the cue and the "
    "revisions. Ask the operator only for a touchpoint you may not settle (a "
    "change of meaning, a contradiction), in Antigravity's own way of asking "
    "or in chat, with the concrete alternatives as options. For a "
    "session-end commit, close the reckoning first (mdllm reckon . --close "
    "--apply). In an unattended run, record the open question and file it; "
    "apply nothing.")

_FAIL_REASON = (
    "MarkdownLLM could not run its commit gate here ({why}), so the commit "
    "is refused, not passed: a gate that cannot run fails closed. Run mdllm "
    "doctor . and mdllm runtime-probe . to find the cause, fix it, and commit "
    "again. The git pre-commit hook asks the same question behind this one.")


def _session_message(text: str) -> str:
    return json.dumps({"injectSteps": [
        {"systemMessage": {"systemMessage": text}}]}, separators=(",", ":"))


def _write_result(text: str) -> str:
    return json.dumps({"overwriteResult": (
        "The write completed. MarkdownLLM checked the workspace after it:\n\n"
        + text)}, separators=(",", ":"))


def _deny(text: str) -> str:
    return json.dumps({"decision": "deny", "reason": text},
                      separators=(",", ":"))


class AntigravityAdapter:
    """Pure renderer and read-only inspector for Antigravity's hook file."""

    name = "antigravity"

    # ------------------------------------------------------------ the ports

    def capabilities(self) -> AdapterCapabilities:
        return AdapterCapabilities(
            harness=self.name,
            lifecycle_moments=_MOMENTS,
            notes=("project-local .agents/hooks.json, one named hook; "
                   "SessionStart injects, PostToolUse reports after a write, "
                   "PreToolUse gates commits best-effort (fails open on a "
                   "hook timeout; git pre-commit is the backstop)"),
        )

    def install_policies(self) -> dict[str, TopLevelJsonFragmentPolicy]:
        return {HOOKS_PATH: TopLevelJsonFragmentPolicy(MEMBER)}

    def skill_destinations(self) -> tuple[str, ...]:
        """Antigravity lists workspace skills from `.agents/skills/` (probe 2,
        agy 1.6.0) — the folder the Codex route already writes."""
        return (".agents/skills",)

    def scaffold_guidance(self) -> str:
        return ("  - Antigravity lifecycle installed: .agents/hooks.json "
                "(hook name `markdownllm`) injects session-start, reports "
                "floor findings after a write, and gates commits best-effort; "
                "the git pre-commit hook stays the enforcement. AGENTS.md and "
                ".agents/skills/ are read natively.")

    def diagnostic_presentation(self) -> DiagnosticPresentation:
        return DiagnosticPresentation(
            installed=("Antigravity hooks installed (.agents/hooks.json); the "
                       "in-session commit gate is best-effort (a hook that "
                       "times out lets the commit through) and the git "
                       "pre-commit hook is the backstop"),
            absent=("no Antigravity hooks — session-start runs by "
                    "interpretation (opt-in: mdllm adapter-install . "
                    "--harness antigravity)"))

    def normalize_hook_input(self, raw: str) -> str:
        """Antigravity's shell call, in the shape the neutral gate reads.

        The runner reads ``tool_input.command`` and ``cwd``; Antigravity sends
        ``toolCall.args.CommandLine``. Any other tool becomes an input the
        gate does not guard."""
        try:
            data = json.loads(raw) if raw.strip() else None
        except ValueError:
            return raw
        if not isinstance(data, dict):
            return "{}"
        call = data.get("toolCall")
        args = call.get("args") if isinstance(call, dict) else None
        if (isinstance(call, dict) and call.get("name") == "run_command"
                and isinstance(args, dict)
                and isinstance(args.get("CommandLine"), str)):
            return json.dumps({"tool_input": {"command": args["CommandLine"]},
                               "cwd": str(data.get("cwd") or "")})
        return "{}"

    def format_lifecycle_output(self, moment: str, text: str,
                                passed: bool) -> str:
        if moment == "session-start":
            return _session_message(text)
        if moment == "post-write":
            return "" if passed else _write_result(text)
        if moment == "pre-commit":
            return "" if passed else _deny(_GATE_PREAMBLE + "\n\n" + text)
        raise ValueError(f"unsupported Antigravity lifecycle moment: {moment}")

    # ------------------------------------------------------------ rendering

    @staticmethod
    def _framework_rel(context: HarnessContext) -> str:
        rel = context.framework_root_rel.rstrip("/") or "."
        if set(rel) & _UNSAFE_PATH_CHARS:
            raise ValueError(
                "the framework path carries a character the Antigravity hook "
                f"command cannot hold safely: {rel!r}")
        return rel

    def _sh_half(self, context: HarnessContext, moment: str,
                 definition_hash: str) -> str:
        rel = self._framework_rel(context)
        fallback = ""
        if moment == "pre-commit":
            reason = _FAIL_REASON.format(why="no framework hook script")
            fallback = ('case "$I" in *git*commit*) echo "'
                        + _deny(reason).replace('"', '\\"') + '";; esac')
        elif moment == "session-start":
            fallback = ('echo "' + _session_message(
                "MarkdownLLM session-start could not run (no framework hook "
                "script). Run mdllm doctor . to find the cause; until then "
                "read AGENTS.md and kernel.md yourself.").replace('"', '\\"')
                + '"')
        script = (
            f'F="$(git rev-parse --show-toplevel)/{rel}/tools/'
            'antigravity-hook.sh"; if [ -f "$F" ]; then exec sh "$F" "$0" '
            '"$1"; fi; I=$(cat); ' + fallback)
        return f"exec sh -c '{script}' {moment} {definition_hash}"

    def _windows_half(self, context: HarnessContext, moment: str,
                      definition_hash: str) -> str:
        rel = self._framework_rel(context).replace("/", "\\")
        gate = moment == "pre-commit"
        if gate:
            failure = ("@{ decision = 'deny'; reason = (" + ps_quote(
                _FAIL_REASON) + " -replace '\\{why\\}', $why) }")
        elif moment == "session-start":
            failure = ("@{ injectSteps = @(@{ systemMessage = @{ "
                       "systemMessage = ('MarkdownLLM session-start could not "
                       "run (' + $why + '). Run mdllm doctor . to find the "
                       "cause; until then read AGENTS.md and kernel.md "
                       "yourself.') } }) }")
        else:
            failure = ("@{ overwriteResult = ('The write completed. "
                       "MarkdownLLM could not check it afterwards (' + $why "
                       "+ '); run mdllm validate . yourself.') }")
        script = (
            "$ErrorActionPreference = 'Stop'; "
            "$u = [Text.UTF8Encoding]::new($false); "
            "[Console]::InputEncoding = $u; [Console]::OutputEncoding = $u; "
            "$OutputEncoding = $u; $env:PYTHONIOENCODING = 'utf-8'; "
            "$hookInput = [Console]::In.ReadToEnd(); "
            "function Out-Fail([string]$why) { [Console]::Out.Write(("
            f"{failure} | ConvertTo-Json -Compress -Depth 6)) }}; "
            + ("if ($hookInput -cnotlike '*git*commit*') { exit 0 }; "
               if gate else "")
            + "try { "
            "$root = (& git rev-parse --show-toplevel); "
            "if ($LASTEXITCODE -ne 0 -or -not $root) { throw 'no git "
            "repository' }; "
            f"$fw = Join-Path $root {ps_quote(rel)}; "
            "$entry = Join-Path $fw 'tools\\mdllm.py'; "
            "$runner = Join-Path $fw 'tools\\mdllm.ps1'; "
            "$resolver = Join-Path $fw 'tools\\resolve-runtime.ps1'; "
            "$launch = $null; "
            "if (Test-Path -LiteralPath $resolver) { . $resolver; "
            "$launch = Resolve-MdllmPython -Root $root -FrameworkRoot $fw "
            "-TimeoutSeconds 10 }; "
            "if ($launch -and (Test-Path -LiteralPath $entry)) { "
            "$exe = $launch.Executable; "
            "$pre = @($launch.PrefixArguments) + @($entry) } "
            "elseif (Test-Path -LiteralPath $runner) { "
            "$exe = Join-Path $PSHOME 'powershell.exe'; "
            "$pre = @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', "
            "$runner) } "
            "else { throw 'no framework runner' }; "
            f"$out = $hookInput | & $exe @pre harness-event antigravity "
            f"{moment} $root {ps_quote(definition_hash)}; "
            "if ($LASTEXITCODE -ne 0) { throw ('runner exit ' + "
            "$LASTEXITCODE) }; "
            "$text = ($out | Out-String).Trim(); "
            "if ($text) { [Console]::Out.Write($text) } "
            "} catch { Out-Fail $_.Exception.Message } finally { exit 0 }"
        )
        encoded = base64.b64encode(script.encode("utf-16-le")).decode("ascii")
        return ("powershell.exe -NoLogo -NoProfile -NonInteractive "
                f"-ExecutionPolicy Bypass -EncodedCommand {encoded}")

    def _command(self, context: HarnessContext, moment: str,
                 definition_hash: str) -> str:
        sh_half = self._sh_half(context, moment, definition_hash)
        if sh_half.count('"') % 2:
            raise ValueError("the sh half must balance its quotes for cmd")
        command = (sh_half + " #& "
                   + self._windows_half(context, moment, definition_hash))
        if len(command) >= _CMD_LIMIT:
            raise ValueError(
                f"Antigravity {moment} hook command is {len(command)} "
                f"characters; cmd.exe accepts fewer than {_CMD_LIMIT}")
        return command

    def _handler(self, context: HarnessContext, moment: str,
                 definition_hash: str) -> dict:
        return {"type": "command",
                "command": self._command(context, moment, definition_hash),
                "timeout": HANDLER_TIMEOUT_SECONDS}

    @staticmethod
    def _entry(moment: str, handler: dict) -> Any:
        if moment == "session-start":
            return [handler]
        return [{"matcher": _MATCHER[moment], "hooks": [handler]}]

    def _definition_hash(self, context: HarnessContext, moment: str) -> str:
        """Hash the complete owned definition, the literal hash replaced by a
        stable placeholder, so an old install cannot mint current evidence."""
        entry = self._entry(moment, self._handler(
            context, moment, HASH_PLACEHOLDER))
        return managed_definition_hash({
            "artifact": HOOKS_PATH,
            "binding": binding_hash_payload(context.binding(moment)),
            "event": _EVENT[moment],
            "member": MEMBER,
            "entry": json.dumps(entry, sort_keys=True, separators=(",", ":")),
        })

    def _member(self, context: HarnessContext) -> dict:
        return {
            _EVENT[moment]: self._entry(moment, self._handler(
                context, moment, self._definition_hash(context, moment)))
            for moment in _MOMENTS
        }

    def render(self, context: HarnessContext) -> dict[str, bytes]:
        payload = {MEMBER: self._member(context)}
        return {HOOKS_PATH: (json.dumps(payload, indent=2) + "\n").encode(
            "utf-8")}

    def probe(self, domain_root: Path,
              context: HarnessContext) -> AdapterProbe:
        del domain_root
        return AdapterProbe(
            trust="not-applicable",
            trust_detail=("Antigravity ran workspace hooks with no review step "
                          "in the probes (agy 1.6.0 and the 2.0 app)"),
            definition_hashes={moment: self._definition_hash(context, moment)
                               for moment in _MOMENTS},
            remediations=(
                "the in-session gate is best-effort: Antigravity lets a tool "
                "call through when a hook times out; the git pre-commit hook "
                "refuses behind it",
            ),
            ownership=(
                "MarkdownLLM owns only the `markdownllm` hook name in "
                ".agents/hooks.json; every other hook name is operator-owned",
            ),
        )

    # ----------------------------------------------------------- inspection

    def inspect(self, domain_root: Path,
                context: HarnessContext) -> InspectionReport:
        path = domain_root / HOOKS_PATH
        try:
            if not path.exists():
                return self._report(ManagedFragment(
                    path=HOOKS_PATH, present=False, artifact_present=False))
            raw = path.read_bytes()
        except OSError as exc:
            return self._report(ManagedFragment(
                path=HOOKS_PATH, present=False, readable=False,
                issues=(type(exc).__name__,)))
        try:
            config = load_unique_json(raw)
            if not isinstance(config, dict):
                raise ValueError("top level is not an object")
        except ValueError as exc:
            return self._report(ManagedFragment(
                path=HOOKS_PATH, present=False, readable=True, valid=False,
                issues=(str(exc),)))
        operator = tuple(f"hook name {key!r} is operator-owned"
                         for key in sorted(config) if key != MEMBER)
        if MEMBER not in config:
            return self._report(ManagedFragment(
                path=HOOKS_PATH, present=False, readable=True, valid=True),
                operator_owned=operator)
        actual = config[MEMBER]
        wanted = self._member(context)
        issues: list[str] = []
        realised: dict[str, tuple[str, ...]] = {}
        if not isinstance(actual, dict):
            issues.append(f"{MEMBER!r} is not an object")
        else:
            for moment in _MOMENTS:
                event = _EVENT[moment]
                if actual.get(event) == wanted[event]:
                    realised[moment] = tuple(
                        step.operation
                        for step in context.binding(moment).steps)
                else:
                    issues.append(f"{event} diverges from the managed form")
            for key in sorted(set(actual) - set(wanted)):
                issues.append(f"unmanaged field {key!r} inside {MEMBER!r}")
        return self._report(ManagedFragment(
            path=HOOKS_PATH, present=True, readable=True, valid=True,
            current=not issues, intents_realised=realised,
            issues=tuple(issues)), operator_owned=operator)

    def _report(self, fragment: ManagedFragment,
                operator_owned: tuple[str, ...] = ()) -> InspectionReport:
        return InspectionReport(harness=self.name, fragments=(fragment,),
                                operator_owned=operator_owned)


ANTIGRAVITY = AntigravityAdapter()
