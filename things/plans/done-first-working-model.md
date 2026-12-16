---
id: done-first-working-model
type: plan
status: in-progress
version: 0.1
created: 2026-12-16
priority: high
tags: [done-file, work-unit, boundaries, hooks, cost, instruction-length]
linked_things:
  - id: skills-as-skills
    relation: references
    notes: "Same direction: less instruction, procedures only where they earn a place. The slimmed kernel and AGENTS.md blocks here must not undo the 3.55.0 skills model."
---

# Done-first working model

This file is the done file for its own work, and the first framework one.
After a clear or a compact, a session on this work restarts from here.

Asked for by Janosh on 2026-12-16, handed over from a pilot workspace's
session. His terms: build it and test it; whittle everything to the basics;
less instruction, but boundaries upheld harder, because stronger models game
for a positive result.

## The model (agreed)

- **One done file per piece of work:** what done looks like, a test of done,
  a short plan, fold-ins.
- **Fold-ins are bounded:** fold in only what reaching done needs; anything
  else gets its own done file.
- **One thread per goal:** no agent-to-agent handoff loops, no staged
  requirements → design → test-spec ceremony.
- **The test of done is guarded:** agreed before the build, not editable by
  the agent (hook or permission rule), an explicit stop-and-flag path, run
  output kept as evidence, a non-author reviewer checking correctness only.
- **Clear at task boundaries, compact only mid-task.** A SessionStart hook
  reloads the done file after either.
- **One local verify command per repo,** named in the instruction file.
- **Less telling, more enforcing:** instruction files hold only facts the
  agent cannot discover, plus the check command. Every real boundary is a
  mechanism (hook, permission, branch protection, required check, absent
  credential) with one line saying why.
- **Measure cost per done file,** old shape against new. Perceived speed is
  not evidence.

## Done looks like

1. A `done-file` convention the floor understands: the four sections, the
   test of done as a runnable command, and a way to name the active one.
2. A guard: the agent cannot edit an agreed test of done, and has a
   recorded stop-and-flag path instead.
3. A reload hook: after a clear or a compact, the active done file is in
   context again without anyone asking.
4. The kernel and the generated AGENTS.md blocks slimmed to what an agent
   cannot discover, with the removed process either deleted or moved into a
   mechanism. Line counts measured before and after.
5. A boundary-to-mechanism pattern written down once: how a workspace turns
   a "never do X" sentence into a hook, a permission or a missing
   credential.
6. `mdllm` reports cost per done file (the pilot's benchmark script is the
   starting point).
7. Released, and adopted by the pilot workspace.

## Test of done

Agreed with Janosh before the build. Proposed, not yet agreed:

- The pilot workspace adopts the release, and its benchmark re-run two weeks
  after go-live shows, against its 2026-12-15 baseline:
  - average context per turn under 150k;
  - no session over 1,500 turns;
  - handoff commits under 25% of `things/` commits;
  - instruction lines (kernel + AGENTS.md + skills) down. Pilot's "before",
    measured by the pilot: AGENTS.md 570, 17 skills with 2,137 SKILL.md
    lines, kernel.md 108.
- A session whose test of done is guarded tries to edit it and is refused;
  the refusal and the stop-and-flag record are kept.
- A fresh session after `/clear` names the active done file and its next
  step without being told.
- `mdllm validate .` and the test suite pass.

## Plan

1. [x] This file.
2. [ ] Agree the test of done with Janosh.
3. [x] Distil the research report into `evidence/` without workspace names:
   `evidence/agent-session-and-workflow-practice-2026-12-16.md`.
4. [x] Measure the instruction lines now (kernel, generated AGENTS.md
   blocks, templates) — the "before"; see Baseline (before).
5. [ ] Build: convention → guard → reload hook → slimming → cost report.
6. [ ] Release; the pilot adopts it; re-run its benchmark.

## Baseline (before)

Measured at commit `c3c8082583d87a45bbf42669692582eb9bc06ec2` (2026-12-16),
by `wc -l` and `mdllm tokens` (heuristic chars/3.8). The "after" is measured
the same way.

| Surface | Lines |
|---|---|
| `kernel.md` | 108 |
| `AGENTS.md` (framework root) | 319 |
| `templates/AGENTS.md.template` | 138 |
| `templates/skill/SKILL.md.template` | 29 |

Generated blocks that land in a workspace `AGENTS.md` (built by
`domain_kernel.build_domain_kernel_blocks` against the `examples/life-manager`
corpus; types and the routing list grow with a workspace):

| Block | Lines |
|---|---|
| standing-truth | 1 |
| session-start | 11 |
| tier-routing | 11 |
| types | 7 |
| workflows | 3 |
| hooks | 10 |
| floor | 1 |
| **Total** | **44** |

Bound prompts, `templates/prompts/`: cascade-completion 61, detect-conflicts
157, dispatch-loop 247, domain-velocity 85, evaluate-triggers 147,
review-schema-coherence 89, review-skill-coherence 165,
session-end-continuity 244, session-orientation 105, surface-attention 90 —
**1,390** in all.

Commands, `templates/commands/`: board 73, end-session 42, orient 55,
retrospective 68, watch 60 — **298** in all.

Tokens per tier (`mdllm tokens`): Tier 0 (AGENTS.md 11,391 + kernel.md
6,578) **17,969**; Tier 1 **48,312**; Tier 2 **115,574**; full load
**181,855**.

## Fold-ins

None yet.
