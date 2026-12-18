---
id: antigravity-cli-hook-probes-2026-12-18
type: artifact
status: evolving
version: 0.1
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
hook payload: `gemini-4-neon-high`. The Antigravity desktop app was also
installed; it was not exercised in this run (see *Not yet established*).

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

## What this establishes for an adapter

- **Context: `SessionStart`.** Clean mapping; capacity is not the constraint.
- **Feedback: `PostInvocation`, not `PostToolUse`.** `PostToolUse` can only
  replace a result, and an unrecognised key fails silently, so the Claude
  `PostToolUse` pattern does not port.
- **Gate: `PreToolUse`, advisory only.** It blocks when it runs and answers,
  and the reason reaches the agent. Any hook failure lets the action through.
  The git `pre-commit` hook remains the enforcement backstop on this harness,
  and an adapter's diagnostic line must say the gate is best-effort here.
- **Entry and skills need no adapter.** `AGENTS.md` and `.agents/skills/` are
  read natively.

## Not yet established

- Whether the IDE and the 2.0 desktop app read the same workspace
  `hooks.json` as the CLI.
- The tool names for file writes and edits (only `run_command` was observed),
  which the feedback matcher needs.
- Whether a wrapper that turns every internal error into an explicit `deny`
  closes the crash case. The launcher failing to start at all would still
  fail open.
- Per-hook cost. One `git status` call reported `Duration: 18s` and each probe
  turn took one to two minutes; PowerShell 5.1 start-up on each of up to six
  events is the suspect, not measured.
- Whether `CLAUDE.md` is ignored. The model cited `AGENTS.md` directly, but
  this was not tested differentially.
