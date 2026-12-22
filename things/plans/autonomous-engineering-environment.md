---
id: autonomous-engineering-environment
type: plan
status: in-progress
version: 1.3
created: 2026-12-22
priority: high
origin: synthesised
exposed: false
tags: [engineering, learning-loop, verification, autonomy, codex-cloud]
skills_used: [orient]
linked_things:
  - id: the-learning-loop
    relation: implements
    notes: "Test whether a lesson from one delivery changes the next. The look-back and promotion machinery stays with that plan."
  - id: autonomous-engineering-kickoff-2026-12-22
    relation: derived-from
  - id: architecture-ratchet-learning-study-2026-12-22
    relation: derived-from
  - id: universal-workflow-methodology
    relation: implements
  - id: trust-is-built-in-layers-and-ours-start-at-the-shape-of-a-thing
    relation: references
  - id: the-substrate-is-how-a-field-grows-its-own-compiler
    relation: references
  - id: done-first-working-model
    relation: references
  - id: eval-cycle
    relation: references
  - id: peer-loops
    relation: references
  - id: codex-cloud-workspace
    relation: complements
    notes: "Use its live acceptance work to test a real engineering task."
---

# The Autonomous Engineering Environment

**Current stage · Test the minimum target.** On 22 December 2026 Janosh
delegated the research and development sequence. Start with existing history.
The first [architecture replay](../../evidence/architecture-ratchet-learning-study-2026-12-22.md)
showed assisted reuse. Leave independent reuse for the next ordinary job
that needs that design. The first delivery experiment now has a known
failure we can reproduce offline.

## Define need

Describe a product outcome once in conversation, leave agents to deliver it,
and return to a working demonstration with evidence a reviewer can repeat.
Look for repeated work that a later delivery can shed. Engineering is the first
place to test this because the operator works there daily and the software
can answer many questions about its own behaviour.

Three questions govern the project.

1. What would let the operator go to bed after giving one requirement and
   confidently demonstrate the result in the morning?
2. What would let ten independent requirements progress at once without
   the operator spending the day coordinating them?
3. What would make the eleventh easier because the first ten happened?

## Execution graph

One thread owns the project. Each branch below can progress independently.
The agent joins the evidence, chooses the smallest informative experiment
and records the reasoning. Use a guarded done file for a finite build once
its runnable test can be agreed. Keep exploration conversational.

```mermaid
flowchart TD
    P[Pioneer practices] --> J[Rank observed constraints]
    O[Engineering operations] --> J
    H[Operator experience] --> J
    S[Substrate capabilities] --> J
    C[Cloud execution] --> J
    J --> M[Choose one outcome and agree its test]
    M --> R[Reproduce from a fresh checkout]
    R --> B[Deliver one change]
    B --> V[Independently verify the behaviour]
    V --> L[Improve the environment and test reuse]
    V --> D[Run remotely and recover the result]
    V --> T[Integrate two concurrent changes]
    D --> X[Increase concurrency towards ten]
    T --> X
    L --> X
    X --> E[Compare the eleventh job and review]
    E --> J
```

## What the history changes

The [opening comparison](../../evidence/autonomous-engineering-kickoff-2026-12-22.md)
and [pioneer research](../../evidence/architecture-ratchet-learning-study-2026-12-22.md#what-the-pioneers-actually-do)
suggested several starting points. Two replays on 22 December changed their
order. The owner retains the private evidence and executable comparisons.

1. **Can the pieces run together?** With code fixed, individual checks
   succeeded with separate settings. Sharing the deployment setting across
   the same entry points exposed an incompatibility already present in the
   first integrated candidate. This is cheap to test before handover and
   blocks the entire journey. Test this first.
2. **Does quiet mean stopped?** At the existing threshold, some quiet
   tickets had active checks. Often the link to that exact work appeared
   only in the next reply. Earlier work was also running during genuine
   chases. Keep the threshold. Test recovery against an interrupted worker,
   an active check, an unrelated check and a deliberate hold. Use only
   evidence available at the decision time. Score against later history.
3. **What can we leave alone?** The change in coordination practices also
   changed the mix of work. Commit labels and context sizes cannot tell us
   how much operator time it saved. Keep the existing choice of working
   method. No additional reminder or recording step follows from this read.

Use the [evaluation cycle](../workflows/eval-cycle.md#stages) inside the
universal workflow. Separate retrospective explanations from predictions.
Before a new trial, name the work expected to disappear, the one surface
to change, the adverse case to retain and what would reverse the decision.
Judge each prediction separately. Incomplete evidence leaves a question
open. If equivalent quality costs as much after upkeep, retire the experiment.

## Set the minimum target

Identify the outcome from the conversation. For a defined behaviour,
demonstrate it against the brief and surface any differences before release.
For an open product question, name the choice a working example should help
someone make. Show the example with fictional data and record their response.
Keep release authority separate in both cases.

**Next comparison.** Use the correction already under way when available.
Hold the same fictional inputs and agreed outcome fixed. A single supported
setup should admit all required entry points on the corrected candidate,
fail on the earlier candidate and continue to refuse an out-of-scope target.
If that holds, try the actual journey from a clean start. The offline
comparison used substitutes for external services. It established that
the settings conflicted. Keep the owner's acceptance check intact.

**Unattended trial.** Within an agreed, reversible scope, interrupt the
worker after a checkpoint. The next worker must recover the right revision,
finish once and return independently reproducible evidence without an
operator relay. A deliberate hold must survive the same interruption.

## Design, execute and verify

- [ ] **Reproduce.** Start at a pinned revision with a clean environment.
      Show a working route to run and observe the journey, including reset.
- [ ] **Deliver.** Take one spoken requirement through a reviewable change.
      Keep the agreed check fixed. Record intervention and rework.
- [ ] **Verify.** A non-author reruns the journey against the actual candidate,
      compares with the original intent and tries a counterexample.
- [ ] **Operate remotely.** Repeat on cold and resumed environments. Retrieve
      the evidence from the operator's usual session after the worker exits.
- [ ] **Coordinate.** Give two jobs disjoint ownership and fixtures. Run both
      checks against the combined result. Record collisions and waiting.
- [ ] **Learn.** On the next comparable job, test whether the correction
      removes a repeated intervention without a reminder or equivalent
      maintenance elsewhere. A one-off can stay in history.
- [ ] **Scale.** Increase concurrency only while useful throughput grows
      within the agreed quality and cost limits. Stop at the first regression,
      diagnose it and retest. Test ten independent jobs and a comparable
      eleventh when the smaller runs justify it.

Product changes, private evidence and release decisions belong in the owning
workspaces. Their approval rules apply. The framework owns the general method.

## Review and verify

Compare accepted outcomes per hour of operator attention for similar work.
Count setup, review, recovery and environment maintenance. Alongside that rate
show elapsed time, compute cost, first-pass acceptance, rework, escaped defects
and incorrect refusals. Keep blocked attempts in the record. Report missing
time or outcome data as unknown. Agree the observation window and quality
limits before comparing runs.

Close with evidence answering all three questions, including the highest
concurrency actually sustained, what still requires a person and where the
evidence fails. Feed the next assessment with the observed outcome. A result
in engineering earns a trial in a second domain before generalisation.
