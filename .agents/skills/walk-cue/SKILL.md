---
name: walk-cue
description: >-
  Walk a reconciliation cue: check what depends on a changed rule or closed
  thing, fix restatements, ask the operator only the rest. Use when the commit
  gate refuses a commit for a walk, or the digest lists an open cue.
id: walk-cue
type: skill
status: draft
version: 1.0
created: 2026-12-17
---

# Walk a cue

The commit gate raises a cue when a claim moves in a definition surface or a
thing closes under live work. The agent walks it on detection; the operator
rules only on the residue. Full spec: `change-reconciliation.md` → The Walk
Runs On Detection. `mdllm` below means the launch route the workspace's
AGENTS.md names.

1. **Raise.** `mdllm cues . --staged --raise` writes the open `type: cue`
   thing with its dependants prefilled as a checklist. For an existing cue,
   `mdllm touchpoints <subject-id>` lists the same set.
2. **Walk each line**, within the four bounds:
   - **Scope** — only the dependants listed, one hop.
   - **Kind of edit** — revise on your own only a restatement: a name, path,
     count, reference or regenerated block. Mark the line `revised` and say
     what. A line that holds is `consistent`.
   - **Meaning** — a dependant whose meaning would change, or that
     contradicts the change, is the operator's: a `ruling` line.
   - **Rate and attendance** — one walk per subject per day; an unattended
     run files the checklist and proposed revisions and answers nothing.
3. **Ask for the residue** in one native choice prompt, the concrete
   alternatives as options and a deferral among them. Record their answer in
   their words. Where a decision already on record settles it, cite it in
   `informed_by` instead of asking.
4. **Answer.** Write the walk's reasoning under *The Answer*, set `verdict`
   (`inflection` when any line was revised or ruled, else `not-inflection`)
   and `verdict_reason`, and set `status: answered`.
5. **Commit** the cue together with the change and its revisions.

Pin `raised_at` with `git rev-parse`, never by hand.
