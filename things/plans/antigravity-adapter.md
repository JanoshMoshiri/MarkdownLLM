---
id: antigravity-adapter
type: plan
status: not-started
version: 0.1
created: 2026-12-20
priority: high
tags: [antigravity, gemini, agy, adapter, hooks, done-file, lifecycle]
test_of_done:
  command: "python -m pytest tools/tests/test_antigravity_adapter.py tools/tests/test_adapter_contract.py -q"
  guards: [tools/tests/test_antigravity_adapter.py]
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

1. `mdllm adapter-install --harness antigravity` (and `scaffold --harness
   antigravity`) writes one managed fragment into `.agents/hooks.json`, and
   leaves any hooks the operator already has there untouched.
2. A new Antigravity session in that workspace gets the session-start digest
   (estate-sync, then session-start) as injected context, through the shared
   launcher, resolving the workspace from git.
3. After a turn that wrote a `.md` file, the agent gets the post-write
   reminder; a turn that wrote nothing gets nothing.
4. An agent `git commit` that the commit gate would refuse is denied through
   `PreToolUse`, with the gate's text as the reason. If the gate itself errors,
   the answer is `deny`, never silence.
5. `mdllm doctor` reports the Antigravity projection, and its line says the
   gate is best-effort on this harness: it fails open on a timeout, and git
   pre-commit is the backstop.
6. Re-running install is a no-op; an edited managed fragment is reported, not
   overwritten.
7. One live run on this machine, recorded as evidence: install into a
   disposable workspace, then one `agy -p` turn shows the digest arrived and a
   refused commit was denied.

## Test of done

`python -m pytest tools/tests/test_antigravity_adapter.py
tools/tests/test_adapter_contract.py -q`, exit 0. The Antigravity test file
covers items 1 to 6 hermetically: the rendered hook file and its shape, the
injection envelope, the after-write handler's write and no-write cases, the
gate's deny on a refusal and on its own error, the doctor line, and
idempotent install. The contract suite proves the new adapter honours the same
ports as the others. Item 7 is live and needs a signed-in `agy`, so it is
evidence under `evidence/`, not part of the command.

The test file is written to these items and agreed before any adapter code.

## Plan

- [ ] 1. Write `tools/tests/test_antigravity_adapter.py` to the Done looks
      like items; get the operator's yes; `mdllm done agree`.
- [ ] 2. Decide how the after-write handler knows the turn wrote: a
      `PostToolUse` marker on `write_file|edit_file` read by `PostInvocation`,
      or `PostInvocation` checking git for changed `.md` files. Record the
      choice here.
- [ ] 3. `tools/markdownllm/adapters/antigravity.py` on the Codex model:
      pure render, read-only inspect, install policy for `.agents/hooks.json`;
      register it.
- [ ] 4. Gate envelope: shared gate text inside a wrapper that turns any
      internal error into `deny`.
- [ ] 5. Doctor line and the toolbox and docs rows the coherence checks ask
      for.
- [ ] 6. `mdllm done run`; live run (item 7) recorded under `evidence/`.

## Fold-ins

None yet.

## Out of scope

- The Antigravity IDE until it is probed; claims name the CLI and the 2.0
  app only.
- Global hooks under `~/.gemini/config/`: the adapter is project-local, like
  the Codex one.
- Remote (cloud) Antigravity workspaces.
