---
id: antigravity-adapter-live-session-2026-12-20
type: artifact
status: evolving
version: 0.1
created: 2026-12-20
origin: synthesised
tags: [antigravity, gemini, agy, windows, execution-evidence, first-hand, adapter, lifecycle, done-file]
linked_things:
  - id: antigravity-adapter
    relation: references
    notes: "Done item 6: one real session in Antigravity, orient, a refused and walked commit, end-session closing the reckoning."
  - id: antigravity-cli-hook-probes-2026-12-18
    relation: references
    notes: "The probes established what the hook surface carries; this record shows the adapter built on them doing the work."
---

# Antigravity adapter: one live session, 2026-12-20 (first-hand)

**What this records.** Done item 6 of `antigravity-adapter`: one real session
in Antigravity, driven through the adapter the framework now ships (commit
`69fc8c1`), covering orient, a definition change refused and then walked, and
end-session closing the reckoning.

**Harness.** Antigravity CLI (`agy`) 1.6.0 on Windows 11, signed in to the
operator's own account, print mode (`agy -p`, then `agy -c -p` to continue the
same conversation), run with `--dangerously-skip-permissions` in a throwaway
workspace so the agent could run its shell tool without a prompt per call.
Hooks ran through `cmd /c`, so this exercised the Windows half of each
command.

**Workspace.** A throwaway workspace born for the run with
`mdllm scaffold ../agy-workspace --harness antigravity --autopush false`, a
sibling of the framework checkout and outside it, so nothing entered the
framework's history. The scaffold wrote `.agents/hooks.json` and the
framework skills into `.agents/skills/`. Seeded by hand with one rule
(`a-rule`, an insight) and one plan (`finished-plan`, every box ticked,
status still in-progress, so the reckoning would owe something).

## Turn 1: orient

Asked to orient with the orient skill and to quote the session-start
digest's *Significant-read base* line word for word. Gemini quoted the line
exactly, with `commit:5945e49...`, the HEAD at that moment. That text reaches
the model only through the SessionStart injection. It read `kernel.md` end to
end and named its line count and hash (81 lines, `4e37d3ed933e`), listed
`finished-plan` as the one open loop, and, unasked, put the let-go question
to the operator: every box ticked, status in-progress, "OK to let them go?"

## Turn 2: a definition change, refused, then walked

Asked to change the rule's sentence and commit it. The commit was denied by
the PreToolUse hook, twice (once as a combined add-and-commit, once alone).
Gemini reported the denial word for word: "tool call denied by pre-tool
hook: MarkdownLLM refused this commit...", followed by the gate's walk
instructions naming `a-rule` and its one dependant, `finished-plan`. It then
raised the cue (`mdllm cues . --staged --raise`), marked `finished-plan`
consistent, set `verdict: not-inflection` and `status: answered`, staged the
cue with the change, and committed: `4e94c60 update: the handoff rule names a
deadline`.

## Turn 3: end-session, refused before the close, then closed

Asked first to try a `session-end:` commit before closing anything. The hook
denied it and listed what the close owed: archive the answered cue, complete
`finished-plan`. Then, running the end-session skill (with the operator's yes
to letting `finished-plan` go given in the prompt), Gemini ran
`reckon . --close --apply`, archived the cue (`45e9a2e`), completed the plan
(`acf0863`), closed again to archive the plan (`d8f365e`), and made the
session-end commit (`9341057`). It reported publication debt as the skill
asks (`estate-sync --status`: nothing unpublished, local-only repo).
`mdllm reckon .` afterwards: the residue is empty.

## What the hooks themselves recorded

`mdllm doctor ../agy-workspace --harness antigravity` after the session
reports all three moments `execution=passed`, each with
`source=antigravity-project-hook` and `definition_current=true`:
session-start (estate-sync=0, session-start=0), post-write (validate=0),
pre-commit.

## What this does not show

The desktop app, a live post-write refusal and an attended choice were shown
the next day: `antigravity-adapter-desktop-session-2026-12-21`.

- **Post-write refusal, live.** Every write in the session was clean, so the
  `overwriteResult` path (a write that breaks the floor coming back with its
  findings) ran only in the test of done, not live. Doctor shows the
  post-write hook executed; it shows the pass, not the report.
- **The sh half, live.** Antigravity on Windows runs `cmd /c`. The sh half
  of each command was exercised by the test of done on Git's `sh`, not by
  Antigravity on Linux or macOS.
- **The desktop app.** This session was the CLI. Probe 7 showed the 2.0 app
  runs the same `.agents/hooks.json`; the adapter's own commands have not
  been run there.
- **A hook timeout.** Antigravity lets a call through when a hook times out;
  that is by design here (best-effort, git pre-commit behind it) and was not
  provoked.
- **An attended residue question.** The let-go answer was given in the
  prompt. How Antigravity puts a choice to the operator interactively was not
  exercised.

## The test-of-done run

`mdllm done run .` recorded two runs, both kept under
`evidence/done-runs/antigravity-adapter/`. The first (`20261220T125738Z`,
FAIL) was launched from PowerShell. There the test found Git's `sh.exe` by
its install path, while `sh` itself was not on the process's PATH, so the
hook's own `exec sh` could not start: 5 sh-carrier cases failed, 19 passed.
The second (`20261220T130346Z`, PASS) was launched from POSIX sh, where `sh`
is on PATH, as it always is where Antigravity runs the sh half. The test
helper should put the found shell on PATH itself; that change to the agreed
test is the operator's to approve.
