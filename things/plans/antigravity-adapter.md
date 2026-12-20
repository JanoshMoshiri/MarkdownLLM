---
id: antigravity-adapter
type: plan
status: completed
closed_as: finished
version: 0.3
created: 2026-12-20
priority: high
tags: [antigravity, gemini, agy, adapter, hooks, done-file, lifecycle]
test_of_done:
  command: "python -m pytest tools/tests/test_antigravity_adapter.py tools/tests/test_adapter_contract.py -q"
  guards: [tools/tests/test_antigravity_adapter.py]
  agreed: 6d7392b7b5ebedec6553d579af3a3cb7fafa9cab
  agreed_by: "Janosh"
linked_things:
  - id: vendor-harness-adapter-foundation
    relation: extends
    notes: "Uses the neutral lifecycle ports, the registry, the bounded runner and the shared project-hook emission."
  - id: orchestration-specification
    relation: implements
    notes: "Binds the three lifecycle moments (session-start, post-write, pre-commit) to Antigravity hook events."
  - id: the-gate-is-git-the-harness-is-convenience-2026-12-02
    relation: implements
    notes: "The Antigravity gate is best-effort (fails open on a crash or a timeout); git pre-commit stays the enforcement."
---

# Antigravity adapter

The done file for a MarkdownLLM harness adapter for Google Antigravity: the
`agy` CLI and the 2.0 desktop app, which read the same workspace hook file.
After a clear or a compact, a session on this work restarts from here.

Asked for by the operator on 2026-12-20, after the probe rounds of
2026-12-18/19. The evidence is `evidence/antigravity-cli-hook-probes-2026-12-18.md`;
nothing below is designed beyond what it measured.

## What the probes settled

- **Entry and skills need nothing.** `AGENTS.md` is read as rules and
  `.agents/skills/` is listed natively, the folder the Codex route already
  writes.
- **One file, two surfaces.** `.agents/hooks.json` is run by the CLI and by
  the 2.0 desktop app (probe 7), with the same payload. The IDE is untested.
- **Context: `SessionStart`.** `injectSteps[].systemMessage`; a ~45 KB
  injection arrived whole.
- **Feedback: not `PostToolUse`.** It can only replace a result, and an
  unknown key is dropped silently. `PostInvocation` injects context the model
  reads. `PreInvocation`, `PostInvocation` and `Stop` take flat handler
  arrays with no matcher, so the after-write handler must work out for itself
  whether the turn wrote anything (design choice in Plan step 2).
- **Gate: `PreToolUse` on `run_command`, best-effort.** `{"decision":"deny"}`
  on exit 0 blocks, and the reason reaches the agent. A crash or a timeout
  lets the action through; a wrapper that turns its own errors into `deny`
  closes the crash case, not the timeout.
- **Cost.** About 5 s a turn with PowerShell on all six events. Register only
  the three bindings' events, with matchers where the event takes one, and
  launch without a PowerShell hop where the shared launcher allows.

## Done looks like

In the operator's words (2026-12-20): the flow works as it is expected to
work. Every mechanism that makes MarkdownLLM what it is works in an
Antigravity session, and installing asks whether you will use Antigravity.

1. **Install asks.** Creating a workspace (`mdllm scaffold`) offers
   Antigravity among the harnesses it asks about, and adding it to an existing
   workspace (`mdllm adapter-install --harness antigravity`) works. Either way
   it adds MarkdownLLM's hooks to `.agents/hooks.json` and leaves the
   operator's own hooks there alone; doing it twice changes nothing.
2. **Session start and the digest.** A new session gets estate-sync and the
   session-start digest without anyone asking.
3. **The commit hooks.** After a turn that wrote a `.md` file, the agent is
   reminded to commit. An agent commit the gate would refuse is refused with
   the gate's text: a definition-surface change until its walk is recorded,
   and a `session-end:` commit until the reckoning is closed. If the gate
   itself errors, the commit is refused, not let through.
4. **The skills.** The framework's skills (orient, end-session, walk-cue,
   retrospective, refresh, board, done-flow, mdllm-a2a) are where Antigravity
   finds them, and the `mdllm` commands they call run from Antigravity's
   command tool.
5. **Honest about its limits.** `mdllm doctor` reports the adapter and says
   the in-session gate is best-effort here: a hook that times out lets the
   commit through, and git's own pre-commit hook is the backstop.
6. **Seen working once, for real.** One Antigravity session on a disposable
   workspace with the adapter installed: orient, a commit refused and walked,
   and end-session closing the reckoning. Recorded under `evidence/`.

No item names a commit, a branch or a PR. The test checks behaviour, so it
keeps passing as the repository moves on.

## Test of done

`python -m pytest tools/tests/test_antigravity_adapter.py
tools/tests/test_adapter_contract.py -q`, exit 0.

The Antigravity test file covers items 1 to 5 without a signed-in
Antigravity. It builds a throwaway workspace, installs the adapter, and feeds
the rendered hooks payloads in the shape Antigravity actually sends (taken
from the probe logs). Then it checks:

- the digest comes back as injected context;
- the reminder fires after a write and stays quiet otherwise;
- an unwalked definition change is refused and an unclosed `session-end:` is
  refused, while a clean commit passes;
- a gate that errors answers `deny`;
- install is repeatable and offered by scaffold;
- the skills are in `.agents/skills/`;
- the doctor line is honest.

The contract suite proves the adapter keeps the same ports as the others.

Item 6 needs a signed-in Antigravity and a model's judgement, so it is
evidence, not part of the command. The agreed commit only freezes the test
file's text so the agent cannot edit it to pass. It does not tie the test to
any position in history.

The test file is written to these items and agreed before any adapter code.

## Plan

- [x] 1. Write `tools/tests/test_antigravity_adapter.py` to the Done looks
      like items; get the operator's yes; `mdllm done agree`. (Agreed by
      Janosh 2026-12-20: "I'm happy with that. Let's get building.")
- [x] 2. Decide how the after-write handler knows the turn wrote. **Chosen:
      neither of the two drafted.** `PostToolUse` on `write_file|edit_file`
      runs the post-write validation, and a failure comes back as
      `overwriteResult`: the write's own result, replaced by "the write
      completed" plus the floor's findings. A pass prints nothing, so the
      result stands untouched. One event, a matcher, no marker file, and the
      model reads the finding on the very write that caused it. (The probes
      showed `overwriteResult` reaches the model, 6b; `additionalContext`
      does not, 6c.)
      **Carrier, settled live 2026-12-20:** Antigravity runs one `command`
      string through `cmd /c` on Windows and `sh -c` elsewhere. Each handler
      is `<sh half> #& <cmd half>`: sh reads `#` as a comment, cmd fails the
      sh half harmlessly and runs the half after `&`. The sh half carries no
      cmd metacharacter; the cmd half is an encoded PowerShell program. A
      disposable repo proved the shape with `agy` 1.6.0: injection arrived,
      the commit was denied.
- [x] 3. `tools/markdownllm/adapters/antigravity.py` on the Codex model:
      pure render, read-only inspect, install policy for `.agents/hooks.json`;
      register it. Landed in `69fc8c1`, with one new optional port,
      `HookInputPort`: the runner asks the adapter to map
      `toolCall.args.CommandLine` to the `tool_input.command` the neutral
      gate reads. Claude Code and Codex are untouched.
- [x] 4. Gate envelope: shared gate text inside a wrapper that turns any
      internal error into `deny`. Both halves do it: the cmd half catches
      and emits the deny; the sh half hands to `tools/antigravity-hook.sh`,
      which denies when the runner cannot start or exits with an error.
- [x] 5. Doctor line and the toolbox and docs rows the coherence checks ask
      for. README compat row and evidence line, a toolbox paragraph, the
      framework-map View 4 node (walk: `cue-framework-map-2026-12-20`).
- [x] 6. `mdllm done run`; live session (item 6) recorded under `evidence/`.
      PASS at `20261220T130346Z`; the live session is
      `evidence/antigravity-adapter-live-session-2026-12-20.md`.

**Closed 2026-12-20, finished.** All six done items hold. One honest wrinkle,
kept on record: the first `done run` (`20261220T125738Z`) failed its 5
sh-carrier cases when launched from PowerShell. The test found Git's `sh.exe`
by its install path while `sh` was not on PATH, so the hook's own `exec sh`
could not start. Launched from sh, where `sh` is on PATH (as it always is
where Antigravity runs the sh half), it passes. Making the test helper put
the found shell on PATH is a change to the agreed test, so it waits for the
operator.

## Fold-ins

None yet.

## Out of scope

- The Antigravity IDE until it is probed; claims name the CLI and the 2.0
  app only.
- Global hooks under `~/.gemini/config/`: the adapter is project-local, like
  the Codex one.
- Remote (cloud) Antigravity workspaces.
