---
id: autonomous-engineering-environment
type: plan
status: in-progress
version: 1.11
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
  - id: agents-see-their-own-work-2026-12-23
    relation: derived-from
  - id: operator-interventions-2026-12-24
    relation: derived-from
  - id: a-worker-can-recover-while-its-owner-still-waits
    relation: references
  - id: one-intervention-can-contain-two-kinds-of-work
    relation: references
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

**Current stage · Test whether showing a start saves a question.** The
[intervention review](../../evidence/operator-interventions-2026-12-24.md)
found repeated status questions and a gap between requesting a job and
seeing it start. The [replay](../../evidence/operator-interventions-2026-12-24.md#replay-result)
recovered all three starts within a minute and six workers acting again.
It could have answered one disputed start. All three retries preceded the
start receipts. The [next experiment](#next-experiments) tests whether
the operator actually does less work. Independent product verification
remains the condition for accepting a delivery.

**Product baseline, 23 December.** Until 23 December an agent
could not start the product and look at its own work, and this plan had not
named that as the first constraint. One command now does it on the operator's
machine, and [the first trial](../../evidence/agents-see-their-own-work-2026-12-23.md)
passed once. A fresh agent used it and left a test behind for the next. It had
been told to read the product's entry file, which says how to run the app. Its
request mentioned neither tests nor the running app. There was no comparison
run. The branch that runs and tests the app was pushed on 23 December with its
repairs for Linux, and has no pull request. The two others are still local.

The product still needs a routine check. The owning workspace already requires a
separate reviewer on every change. That reviewer reads the change and is not
told to run the product, and recent merges mostly carry no recorded review on
the pull request.

**For a worker picking this up.** The original handoff
failed the [cold start test](../../evidence/autonomous-engineering-kickoff-2026-12-22.md).
A fresh reviewer could recover the method but could not locate the work.
On the operator's machine, find the owning checkout under `domain/` with
`git branch --list research/autonomous-engineering` in each repository.
There, read `git show research/autonomous-engineering:evidence/autonomous-engineering.md`.
It names the owner, pinned inputs, executable comparison and next action.
The branch is local. A worker without that ref lacks the brief.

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

Use [pstack's overnight guide](https://github.com/cursor/plugins/blob/main/pstack/docs/guide/07-overnight.md)
to judge readiness. The owner's existing brief should tell a fresh worker
the goal, how to prove it, what it can do and when to stop. Use the commits
to explain consequential choices. Keep the agreed check with the owner.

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
suggested several starting points. The first tests changed their order.

1. **Can the pieces run together?** Separate settings hid an incompatibility.
   With identical fictional inputs the initial revision admitted no common
   setting. The correction admitted only the intended case across the three
   tested entry points on two hosts. External effects were substituted.
   The whole setup and teardown has since run on one machine, including the
   product's longest journey.
2. **Does quiet mean stopped?** Quiet tickets sometimes had active checks.
   Keep the threshold. Distinguish work on the exact revision from unrelated
   activity using only what was visible at the time. Compare with later history.
   A local interruption experiment preserved a hold and accepted one of two
   competing results. A fresh clone recovered the committed result and had an
   empty dispatch inbox. Remote delivery still needs a return path.
3. **Where does the decision reach the worker?** The [architecture study](../../evidence/architecture-ratchet-learning-study-2026-12-22.md)
   found assisted reuse. The product entry contract carries the decision.
   Compare the first diff, diagnostic and repair to distinguish independent
   choice, automatic recovery and prompting. For repeated corrections apply
   [pstack's correction method](https://github.com/cursor/plugins/blob/main/pstack/skills/correct/SKILL.md).
   Remove the wrong path if possible. Challenge any check with a real failure,
   a legitimate alternative and a plausible imitation.
4. **Where do independent writes collide?** In the framework's merge fixture
   two separate notes conflicted in every derived index when the merge
   attribute was absent. Selecting the installed driver on the same commits
   let the hook rebuild them with both links intact. Verify that the receiving
   clone has the attribute, driver and rebuild hook together.

## Set the minimum target

Identify the outcome from the conversation. For a defined behaviour,
demonstrate it against the brief and surface any differences before release.
For an open product question, name the choice a working example should help
someone make. Show the example with fictional data and record their response.
Keep release authority separate in both cases.

**Assemble first.** Follow [pstack's verification guide](https://github.com/cursor/plugins/blob/main/pstack/docs/guide/06-verify-and-ship.md)
on one real journey. Start clean, observe the user's action and its effect,
try a broken case, reset and recover the proof after teardown. Several parts
can change together. Keep failures visible and leave cause open.
For a causal comparison, use the [evaluation cycle](../workflows/eval-cycle.md#stages)
inside the universal workflow. Predict what work will disappear, isolate one
surface, retain the adverse cases and decide what would reverse the change.
Use repeated clean trials for variable agent behaviour. Retire changes whose
upkeep cancels the saving. A single occurrence can stay in history.

## Where each part lives

*Proposed 2026-12-23. The operator has asked for this and not yet agreed it.*

One question places a thing: what breaks if it is missing? If the product
cannot be built or checked without it, it lives with the product's code. If it
explains why, or holds for several products, it lives in the owning workspace.
If it holds for any field, it belongs here.

| Part | Home | What the first product showed |
|---|---|---|
| Method: goal, agreed test, build, separate check | This framework | Exists. The link from a goal to a product's test is made by hand. |
| Rules for any codebase | The code standards workspace, pinned by each product | The rule travels as a check in the product. Its explanation sits in another private repository that a machine holding only the product cannot open. |
| Requirements, decisions, how products differ | The owning workspace | Exists. A remote worker sees only what its brief carries. |
| Code, kept tests, the run command, rule checks | The product's repository | All four exist on one product. |
| Designs | The design tool. The repository keeps the link and the pictures a check compares | Exists for 47 components and screens. |
| Proof | A small text record with the code. Pictures in short-lived storage. Anything that must last goes to a locked store the owning workspace points to | Almost nine tenths of the repository is design exports and pictures. |

**A new product gets the ability from a recipe, and keeps the result.** This is
[pstack's split](https://github.com/cursor/plugins/blob/main/pstack/skills/create-verification-skill/SKILL.md):
the generator is shared, and what it makes is committed to each project. Every
product answers the same four commands, start, open, test and stop, however it
does so inside. A second product [tried pstack's own generator](../../evidence/agents-see-their-own-work-2026-12-23.md#a-second-product-with-pstacks-generator)
and it was enough to start from, so ours is that generator and three additions:

1. Run the code that was just changed. Restart the product if it may still be
   answering with the old version.
2. Break each check on purpose and see it fail before trusting it.
3. Hand the result to an agent that has never seen it.

**A full store fails quietly.** The first product's shared checks went on
passing after their picture allowance filled, and no pictures have been kept
since 15 December. Cost was never the constraint. A check that cannot save its
proof should say so where someone will see it.

## Next experiments

Keep the [overnight brief](https://github.com/cursor/plugins/blob/main/pstack/docs/guide/07-overnight.md)
and the product check fixed. The existing job owns the goal, proof,
permissions and stop condition. Read its evidence where it lives. A second
status document someone has to keep current would add coordination.

1. **Show what happened.** Replay passed on 24 December. Now take the
   next three comparable cloud jobs already authorised in ordinary work,
   in order, including blocked attempts. Follow the
   [trial protocol](../../evidence/operator-interventions-2026-12-24.md#next-three-jobs).
   Change only the evidence shown in the existing response. Keep the
   host, permissions, dispatch and product checks fixed. If the actual
   barrier is having to open the right conversation, test that separately.
2. **Carry an existing decision once.** Change only what the next worker's
   brief retrieves from the owner. Try an unchanged execution constraint,
   a later replacement, a held job and a similar but unrelated job. Compare
   the first proposed action and how often the operator repeats an answer.
   A stale answer, wrong owner or widened authority stops the trial.
3. **Recover one interrupted job.** Change only the recovery step. Match
   the request to the worker and pinned revision before retry. Interrupt
   after a checkpoint, lose a receipt, deliver it twice and try a held job.
   Require one result back with the owner, a repeatable check and no
   duplicate launch. Missing identity or ambiguous state must stay visible.
4. **Prepare the actual decision.** Change only how an unresolved question
   is presented. Compare the original request with one showing the earlier
   answer, changed evidence, options and the person who can decide. Test a
   settled question, a changed acceptance check, a cost and a subjective
   choice. Measure search and relay separately from decisions. A missed
   choice or misrouted approval fails the change.

These are ordered trials, each conditional on the preceding evidence.
Use history first. For variable behaviour repeat on fresh comparable jobs
before attributing an effect. Remove a change whose maintenance outweighs
the work saved. Feed any surviving change into the two-job integration
trial below. Ten simultaneous conversations alone cannot pass it.

## Design, execute and verify

- [x] **Reproduce.** Start at a pinned revision with a clean environment.
      Show a working route to run and observe the journey, including reset.
      *Done 2026-12-23 on one machine, from fresh checkouts, on Windows and on
      Linux. A second product followed the same day, on Windows. The first then
      ran on a hosted cloud machine after three repairs.*
- [ ] **Deliver.** Take one spoken requirement through a reviewable change.
      Keep the agreed check fixed. Record intervention and rework.
- [ ] **Verify.** A non-author reruns the journey against the actual candidate,
      compares with the original intent and tries a counterexample.
      *Shown once, 2026-12-23. Open until every change passes through it.*
- [ ] **Operate remotely.** Interrupt a real worker after a checkpoint.
      Recover the right revision once, respect a hold and retrieve the evidence
      from the operator's session after worker exit. Repeat from a clean start.
- [ ] **Coordinate.** Start with two disjoint jobs, then a shared dependency.
      [Verify in dependency order](https://github.com/cursor/plugins/blob/main/pstack/skills/principle-sequence-verifiable-units/SKILL.md).
      Stop at the first unproved change. Check the combined result, including
      concurrent workspace edits and regenerated indexes. Count waiting and repair.
- [ ] **Learn.** On the next comparable job, test whether the correction
      removes a repeated intervention without a reminder or equivalent
      maintenance elsewhere. A one-off can stay in history.
      *First run passed, 2026-12-23. Repeat on requests nobody chose for the
      purpose.*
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
