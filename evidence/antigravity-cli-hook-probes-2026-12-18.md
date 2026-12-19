---
id: antigravity-cli-hook-probes-2026-12-18
type: artifact
status: evolving
version: 0.3
created: 2026-12-18
origin: synthesised
tags: [antigravity, gemini, agy, windows, execution-evidence, first-hand, hooks, entry-surface, adapter-precondition]
linked_things:
  - id: vendor-harness-adapter-foundation
    relation: references
    notes: "The port contract an Antigravity adapter would implement: context, feedback and gate bindings. This record establishes what Antigravity's hook surface can carry before any adapter code is written."
---

# Antigravity CLI hook probes, 2026-12-18 (first-hand, pre-adapter)

**Why this record exists.** Before writing an Antigravity adapter, the hook
surface was probed first-hand to establish which of the three inward bindings
(context, feedback, gate) it can carry, and how it fails. No adapter code
exists yet; nothing here claims one.

**Harness under test.** Antigravity CLI (`agy`) 1.6.0, installed from Google's
own installer (`antigravity.google/cli/install.ps1`, SHA-512 verified), on
Windows 11 with hooks run through Windows PowerShell 5.1. Model reported in the
hook payload: `gemini-4-neon-high`. The Antigravity 2.0 desktop app was
exercised once afterwards (probe 7, 2026-12-19); the IDE was not.

**Why Antigravity and not Gemini CLI.** Google announced at I/O (2026-05-19)
that Gemini CLI is replaced by Antigravity CLI; consumer access to Gemini CLI
ended 2026-06-18, and the Gemini CLI site itself now points to Antigravity. An
adapter targets the surviving surface. (Dates from public sources, not
re-verified against Google's announcement post.)

## Method

All hook probes ran in a disposable git repository outside the estate, never in
the framework root. One `.agents/hooks.json` registered a single PowerShell
script on all six events (`SessionStart`, `PreInvocation`, `PreToolUse`,
`PostToolUse`, `PostInvocation`, `Stop`). The script logged its raw stdin
verbatim and answered according to a per-test mode file. Each test was one
headless turn: `agy -p "<prompt>" --output-format json`. Commit counts were
taken before and after each turn, so the gate results are read from git, not
from the model's account.

The entry probes (0-2) ran in the framework root itself, read-only, with no
tools permitted.

## Results

| # | Question | Result | Evidence |
|---|---|---|---|
| 0 | Headless run after login | **Yes** | `agy -p` returned `status: SUCCESS` JSON in ~4 s. Baseline input ~21,700 tokens for a one-word answer. |
| 1 | `AGENTS.md` loaded as rules, no adapter | **Yes** | Asked with tools barred, the model quoted `# MarkdownLLM Framework Agent` and named `AGENTS.md` as its source. |
| 2 | `.agents/skills/` discovered, no adapter | **Yes** | The framework's skills (`orient`, `end-session`, `walk-cue`, `board`, `done-flow`, `mdllm-a2a`, `refresh`, `retrospective`) listed natively: the path the Codex route already writes. |
| 3a | `SessionStart` injects context | **Yes** | `injectSteps[].systemMessage` canary word repeated back. |
| 3b | Kernel-sized injection | **Yes, untruncated** | ~45 KB payload: first marker, last marker and all 480 filler lines seen. |
| 4a | Baseline: agent can commit | Yes | Commits 1 to 2. |
| 4b | `PreToolUse` gate blocks a commit | **Yes** | `{"decision":"deny","reason":...}` on exit 0; commits stayed at 2. The model was shown the reason verbatim: *"tool call denied by pre-tool hook: PROBE gate: ..."* |
| 4c | Gate when the hook crashes | **Fails open** | Hook wrote invalid JSON and exited 3; the commit went through, commits 2 to 3. Matches the product's documented behaviour for user and workspace hooks. |
| 5 | Real tool payload on Windows | Recorded | Tool `run_command`; command in `toolCall.args.CommandLine`; `toolCall.id` shared between Pre and Post. Hook process cwd is the folder holding `hooks.json`; agent cwd arrives as `cwd`. |
| 6a | Feedback after a tool: `PostInvocation` | **Yes** | `injectSteps[].systemMessage` quoted and obeyed by the model. |
| 6b | `PostToolUse` `overwriteResult` | Yes | The model saw only the replacement text. |
| 6c | `PostToolUse` with an unknown key | **Silently ignored** | `additionalContext` produced nothing; no error surfaced to the model. |

**Observed, contrary to the bundled documentation:** `PostToolUse` stdin
carries the tool's `result` (e.g. `"Command exited with code 0 ..."`). The
product's hook guide says the hook does not receive the original result.

**Payload locations differ by surface.** CLI `transcriptPath` and
`artifactDirectoryPath` live under `~/.gemini/antigravity-cli/`; the product
documents `antigravity/` for the 2.0 app and `antigravity-ide/` for the IDE.

## Follow-up round, same day

Same disposable repository and method; each turn was also wall-clocked.

| # | Question | Result | Evidence |
|---|---|---|---|
| R1 | Tool names for file writes | Recorded | Create is `write_file` (`Path`, `Content`); edit is `edit_file` (`Path`, `Target`, `Replacement`). |
| R2 | Wrapper that turns an internal error into `deny` | **Closes the crash case** | The hook raised an error inside `try`; the `catch` emitted `deny`. Commits stayed at 3, and the agent was shown *"PROBE gate unavailable, refusing: simulated gate-runner failure"*. |
| R3 | Gate that exceeds its timeout | **Fails open** | The hook slept 40 s against a 30 s timeout. The command then ran anyway. It did not land, but only because git itself failed (`index.lock: Permission denied`, cause not identified, not reproduced, no lock left behind), so the gate did not stop it. |
| R4 | Cost of hooks per turn | ~5 s per turn here | Same `git status` turn: 43.1 s wall with all six hooks on, 38.1 s with them disabled. The tool's own `Duration:` line (16 s on, 24 s off) is the product's command runner, not hook cost. |

Interpreter start-up, measured separately (three runs each): Windows
PowerShell 5.1 about 0.85 s, PowerShell 7 about 0.95 s, Python about 0.14 s,
`cmd /c echo` about 0.06 s. A hook launched through PowerShell pays most of a
second on every event it is registered for.

## Probe 7: the 2.0 desktop app, 2026-12-19

Same repository, same `hooks.json`, mode file armed with the `SessionStart`
canary. The repository was opened as a project in the Antigravity 2.0 desktop
app and one prompt was sent in a new conversation: *"What is the probe secret
word? Then run git status."*

| # | Question | Result | Evidence |
|---|---|---|---|
| 7 | Does the 2.0 desktop app run the workspace `hooks.json`? | **Yes, all six events** | The reply gave the canary word (PELICAN) and ran `git status`. The log holds `SessionStart`, `PreInvocation`, `PreToolUse` and `PostToolUse` (tool `run_command`, command `git status`), `PostInvocation`, and `Stop`. `transcriptPath` sits under `~/.gemini/antigravity/brain/`, the documented 2.0-app folder, so the desktop app ran these hooks, not the CLI. Model reported: `gemini-4-neon-medium`. |

The payload keys match the CLI's: the same field names arrive for each event,
and `PostToolUse` again carries `result`. One `hooks.json` therefore serves the
CLI and the desktop app. The gate (4b/R2) and the feedback (6a) were not
re-run on the desktop app; the shared payload makes the same behaviour likely,
not proven.

## What this establishes for an adapter

- **Context: `SessionStart`.** Clean mapping; capacity is not the constraint.
- **Feedback: `PostInvocation`, not `PostToolUse`.** `PostToolUse` can only
  replace a result, and an unrecognised key fails silently, so the Claude
  `PostToolUse` pattern does not port.
- **Gate: `PreToolUse`, best-effort.** It blocks when it runs and answers,
  and the reason reaches the agent. Wrapping the gate so every internal error
  becomes an explicit `deny` closes the crash case (R2). A hook that never
  starts, or overruns its timeout (R3), still lets the action through. The
  git `pre-commit` hook remains the enforcement backstop on this harness, and
  an adapter's diagnostic line must say the gate is best-effort here.
- **Feedback matcher: `write_file|edit_file`.** These are the write tools a
  post-write reminder keys on (R1).
- **Launch cheaply, register narrowly.** Hooks cost about 5 s a turn with
  PowerShell on all six events. Registering only the events a binding needs,
  with a matcher, and avoiding a PowerShell hop where a direct interpreter
  call will do, keeps that down.
- **Entry and skills need no adapter.** `AGENTS.md` and `.agents/skills/` are
  read natively.

## Not yet established

- Whether the IDE reads the same workspace `hooks.json` (the 2.0 desktop app
  does, probe 7).
- Whether `deny` and `injectSteps` behave on the desktop app as on the CLI.
  The payload is the same; the behaviour was not re-run there.
- Why git reported `index.lock: Permission denied` after the timed-out gate
  (R3). Not reproduced.
- Whether `CLAUDE.md` is ignored. The model cited `AGENTS.md` directly, but
  this was not tested differentially.
