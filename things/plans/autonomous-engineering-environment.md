---
id: autonomous-engineering-environment
type: plan
status: in-progress
version: 1.2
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

**Current stage · Define and prioritise.** Janosh opened the project on 22 December
2026 and delegated how to organise and start it. The agent owns the work
sequence, evidence and synthesis. Janosh supplies experience by voice and
decides what outcome merits trust. [Opening evidence and first experiment](../../evidence/autonomous-engineering-kickoff-2026-12-22.md).

**Latest result.** The [pioneer research and historical replay](../../evidence/architecture-ratchet-learning-study-2026-12-22.md)
found a check that learned to admit a good design while still catching the
earlier mistake. The later implementation needed an operator reminder.
Next, observe whether an independent worker discovers the improvement.

## Define need

Describe a product outcome once in conversation, leave agents to deliver it,
and return to a working demonstration with evidence a reviewer can repeat.
Each delivery should make the next one easier. Engineering is the first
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

### Opening work and owners

| Stream | First pass on 22 December | What closes the assessment |
|---|---|---|
| Pioneer research · agent | [Matched primary sources to local experiments, costs and reasons to reconsider](../../evidence/architecture-ratchet-learning-study-2026-12-22.md#what-the-pioneers-actually-do) | Revisit the choices after the first independent attempt. |
| Engineering operations · agent | Read an exploratory build, a guarded build and the existing cost baseline | Trace both from request through review. Identify who intervened, what was waiting and which checks actually ran. Record missing observations. |
| Experience · Janosh with agent | Separated [two overnight outcomes](../../evidence/autonomous-engineering-kickoff-2026-12-22.md#two-outcomes-from-the-same-evening) and traced when the operator stepped in | Establish what the reviewer could decide, what would collide at ten, and what the eleventh should inherit. |
| Substrate · agent | Traced agreement, workflow transitions, promotion and outcome evidence | For each observed obstacle name the existing mechanism, the missing behaviour and the cheapest way to test it. |
| Execution infrastructure · agent | Read the adapter, live evidence and local result reader | Document what a fresh and resumed cloud worker can receive, run and return. Mark anything still unobserved and give it a specific probe. |

## Define and prioritise

- [x] Open the five streams and record the first comparison.
- [x] Reconcile the operator's account with the delivery traces. Separate
      product decisions from setup, handoffs and reruns. Operator time
      remains unmeasured.
- [ ] Rank by repeated operator effort, consequence of a missed defect and
      the cost of getting an answer. Start with the weakest link that
      prevents one useful outcome. Reconsider the ranking after each trial.

**Working order.** First test whether a fresh worker finds an existing
solution on the intended branch. This costs one proposal and tests a repeated
operator intervention. In parallel, make one user journey reproducible with
fictional data. Before relying on automatic integration, establish which
checks the target requires and how a human exception is evidenced. Hold
increases in concurrency until two independent jobs can run and be checked
together. Revisit this order once operator time is measured.

## Set the minimum target

Identify the outcome from the conversation. For a defined behaviour,
demonstrate it against the brief and surface any differences before release.
For an open product question, name the choice a working example should help
someone make. Show the example with fictional data and record their response.
Keep release authority separate in both cases.

**First observation.** The [independent reuse test](../../evidence/architecture-ratchet-learning-study-2026-12-22.md#the-next-observation)
has a candidate and a separate evaluator brief with the engineering owner.
Preserve the first attempt. A human hint changes the result.

**First delivery candidate.** A fresh agent can run one agreed user journey with
fictional data, demonstrate a known failure and a success, and leave evidence
another reader can reproduce after the original session ends. Use the next
real feature request to choose the journey. The operator owns the acceptance
criterion. The [trial protocol](../../evidence/autonomous-engineering-kickoff-2026-12-22.md#first-trial)
is a proposal.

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
- [ ] **Learn.** Preserve one correction in the architecture, a check, a
      verification tool or a skill. State a prediction before changing it.
      Test it on a different job with a fresh agent and no reminder.
      [First candidate](../../evidence/autonomous-engineering-kickoff-2026-12-22.md#did-a-previous-decision-reach-the-next-build)
      tests whether an existing decision reaches the next build across branches.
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
