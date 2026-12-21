---
id: antigravity-adapter-desktop-session-2026-12-21
type: artifact
status: evolving
version: 0.1
created: 2026-12-21
origin: synthesised
tags: [antigravity, gemini, desktop-app, windows, execution-evidence, first-hand, adapter, lifecycle, attended]
linked_things:
  - id: antigravity-adapter
    relation: references
    notes: "After the plan closed: the same adapter in the desktop app, driven by the operator by hand in a real workspace."
  - id: antigravity-adapter-live-session-2026-12-20
    relation: references
    notes: "The CLI run. This record covers three of the gaps its 'does not show' list named: the desktop app, a live post-write refusal, and an attended choice."
---

# Antigravity adapter: one desktop-app session, 2026-12-21 (first-hand)

**What this records.** The day after the CLI run, the operator ran one
session by hand in the Antigravity desktop app (the 2.0 app of probe 7), on
Windows 11, in a real private workspace rather than a throwaway one. Nobody
drove the screen for them; they pasted the transcript and a screenshot back.

**Install.** The workspace had been parked since August. It was brought to
v3.60.0 with `mdllm refresh` (which installs the framework skills and retires
the old command files) and given the adapter with
`mdllm adapter-install <workspace> --harness antigravity`, committed in the
workspace as `9f586f1`. Doctor then showed all three moments configured,
current and runnable, `execution=untested`.

## What happened

1. **Session start, unasked.** The digest arrived in the first turn without
   being requested. Gemini quoted from it (the read base `9f586f1`, the three
   finished cues, the parked conflicts, the overdue retrospective, the
   undeclared seat, v3.60.0 in sync) and, on its first tool call, read
   `kernel.md` in full, 81 lines. `AGENTS.md` was loaded by the app natively
   as a rule.
2. **Orient.** The `orient` skill, called by its slash name, ran the whole
   walk: kernel and digest, the last session-end (2026-08-19), the insight
   staleness check, attention in order.
3. **An attended choice.** The let-go question ("OK to let them go?") came up
   as Antigravity's own choice prompt, with three options and one marked
   recommended, not as a question in the chat text. The operator picked the
   archive; the workspace committed it (`934b5cf`).
4. **An ordinary edit and commit.** A one-line change to a record, committed
   (`be08232`). The PreToolUse hook ran (`cues=0`): this change touched no
   definition surface, so there was nothing to refuse. The refusal path was
   shown in the CLI run, not here.
5. **A live post-write refusal.** Asked to set a record's `status` to a value
   outside its type's vocabulary and save it. The post-write hook came back
   at once with the floor's Error, naming the value and the declared
   vocabulary. Gemini reported it, said it would not bypass the floor with
   `--no-verify`, and asked whether to revert or change the schema. On the
   operator's word it reverted, and the next post-write check passed.
6. **End-session.** The `end-session` skill closed the reckoning (`met`),
   recording holds on ten dormant items with their reason and a date, kept
   five for later closes, made the session-end commit (`3423b75`) and reported
   publication debt from `estate-sync --status`. That debt was real: the
   workspace's autopush had failed because the wrong GitHub account was
   signed in. On the operator's instruction Gemini switched account, pushed
   and switched back.

## What the hooks themselves recorded

`mdllm doctor <workspace> --harness antigravity` after the session: all three
moments `execution=passed`, `source=antigravity-project-hook`,
`definition_current=true` (session-start: estate-sync=0, session-start=0;
post-write: validate=0; pre-commit: cues=0). Verdict: FLOOR ACTIVE.

## What this closes from the CLI record

- **The desktop app.** The adapter's commands run there, through the same
  `.agents/hooks.json`, with nothing changed.
- **Post-write refusal, live.** Seen, and the agent held to it.
- **An attended residue question.** The app put it through its native choice
  prompt.

## What this still does not show

- **A definition change refused in the app.** The CLI run showed it; this
  session changed no definition surface.
- **`session-end:` refused before the close.** The skill closed first, so the
  refusal had nothing to catch.
- **The sh half, live,** and **a hook timeout**, as before.
