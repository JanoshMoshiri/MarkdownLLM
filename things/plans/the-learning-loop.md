---
id: the-learning-loop
type: plan
status: not-started
version: 0.5
created: 2026-12-20
priority: high
tags: [learning-loop, self-improvement, insights, evidence, independence, mechanism, vision, estate, floor, gates, witness, generated-surfaces]
linked_things:
  - id: a-promise-holds-only-where-an-independent-check-sees-its-behaviour
    relation: implements
    notes: "The principle every stage and every gate must meet: a mechanism, observing behaviour, with a check whose errors are not the author's, grounded in outcomes, out of the author's reach."
  - id: learning-loop-substrate-survey-2026-12-20
    relation: derived-from
    notes: "The blast-radius survey of floor, harness, rituals, insights and surfaces. Since v0.5 it is the backlog the loop draws from, and the operator's view of the system's details, not a build list."
  - id: verification-and-the-learning-loop-2026-12-20
    relation: derived-from
    notes: "The literature test: supported with amendment. Supplies the rules every phase follows."
  - id: done-first-working-model
    relation: references
    notes: "The procedural face already built: a test agreed before the work and frozen at its bytes. Phase 2 applies it to lessons, Phase 3 to the floor itself; Phase 4 closes its own two holes."
  - id: execution-independence-is-not-judgement-independence
    relation: references
    notes: "Written 2026-08-30, never cited, kept active: a fresh session of the same model is independent in execution, not in judgement. Anticipated the literature test's main amendment. Bears on the fresh-reader ruling (Open Questions)."
  - id: a-uniform-answer-is-a-dead-judgment
    relation: references
    notes: "The first verify-stage pilot: promoted 2026-10-17 with a stated prediction; keep-active holds rose afterwards and nothing read the prediction."
  - id: a-generated-surface-collapses-its-walk
    relation: references
    notes: "The operator's generation insight; Phase 7 carries it."
  - id: llm-driven-systems-manifesto
    relation: references
    notes: "The vision this plan completes: an expert agent system that gets better with use. Phase 1 names the loop there."
  - id: session-memory-specification
    relation: references
    notes: "Owns the insight lifecycle, the reckoning and Where A Promotion Lands."
  - id: retrospective-specification
    relation: references
    notes: "The period-scale analyse and verify stage, 64 days overdue on 2026-12-20."
  - id: change-reconciliation-specification
    relation: references
    notes: "Owns the cue, the walk and its verdicts, the gate Phases 3 and 6 harden."
  - id: operating-model-specification
    relation: references
    notes: "The metabolism this loop is an instance of."
  - id: framework-upward-signal
    relation: references
    notes: "The estate leg: a workspace's learning reaching the framework."
---

# The Learning Loop

## The Problem, in the Operator's Terms

Specialist workspaces do real jobs for their operator: software shipped, a
tax return filed, a CV written. Through doing those jobs they should get
better at them. The record shows what happened without anyone's bias; the
session's insights are conclusions drawn from it; an accumulated conclusion
is a **hypothesis**, to be merged with the evidence of what actually happened
next and judged "right, a little off, or wrong". Without that look back,
lessons pile up as untested guesses, and "a bunch of hypotheses that are
stuck together" is not a solution.

The two parties bring different things. The agent focuses into the details
and surfaces what the operator was not looking at. The operator holds the
whole and judges. The loop exists to join them: the agent surfaces evidence
and proposes, the person rules.

Between agent and operator most things run on trust, in prose, and that
mostly works. Mechanism is for the places where the record shows trust was
not enough: drift, forgery, making the test pass to reach the end. And it
must stay usable. The done flow's terminal signature was unforgeable and
unusable from a phone, so it was relaxed on purpose. Strictness is something
a workspace opts into, never the only path.

## How This Plan Got Here (2026-12-20)

Four rounds in one day, each wider than the last: six small checks; the
learning loop; the loop amended by a literature test
(`verification-and-the-learning-loop-2026-12-20`); a ten-phase rebuild from a
survey of the whole substrate (`learning-loop-substrate-survey-2026-12-20`,
plan v0.4 at commit `fd90b3a`). The operator's review of v0.4:

- it read the system through the one frame it was given, and called
  deliberate, practical decisions holes;
- it treated learning as something that happens to the framework, when the
  point is learning from use;
- it stacked plans, each an untested hypothesis, without closing the loop
  once — the failure the literature itself warns of (pilot one change,
  measure, keep it only if it pays).

So v0.5 is one build, then use.

## The One Build: an Automatic Look-Back in Every Workspace

- [ ] **1. It runs on a cadence, without being asked.** When a workspace's
  look-back is due, the first session start launches it as a fresh reader,
  alongside the operator's request rather than in front of it, and shows the
  result when it is ready. A line in the digest is a reminder, and the
  reminder has failed for 64 days at the framework root. The cadence gives
  time for experience; the operator picks the first value and it is tuned by
  use.
- [ ] **2. It reads the workspace's own record and answers four questions.**
  What jobs were attempted? What got done? What failed or took too long?
  What did we change last time, and did it help? Evidence first, laid out
  plainly, then conclusions.
- [ ] **3. It checks old hypotheses before proposing new ones.** Each
  look-back ends with at most a few hypotheses, each naming what should
  improve and when to check. The next look-back reads them against the record
  and marks each right, a little off, or wrong. That is the hindsight step.
  Session insights feed in as candidate hypotheses.
- [ ] **4. The operator rules from a phone.** A short summary, answered in
  plain words in the chat. No terminal, no signature.
- [ ] **5. Run it for real.** Two or three working workspaces, a few weeks.
  Then the loop looks back at itself: did it produce learning worth having,
  and what did it cost in tokens and in the operator's attention?

What exists to build on: the retrospective spec and skill (its chase is
today "offered as the session's first item", and an unattended run may
already write a draft), `health.py`'s outcome series, the reckoning, the
session-start digest.

**Prediction for this build, to be checked at step 5:** each pilot workspace
produces a look-back on cadence with no operator prompt; by the second
look-back every earlier hypothesis carries a verdict; the operator can rule
on one from a phone in a few minutes; and at least one verdict changes what
a workspace does next.

## Parked: the Backlog the Loop Draws From

Nothing below is scheduled. The loop pulls an item when use shows it
matters; a workspace that needs it sooner opts into strict mode. The detail
is in the survey and in v0.4 (`git show fd90b3a:things/plans/the-learning-loop.md`).

- **Strict-mode options:** a pinned floor; rules read from the last commit;
  floor code owing a walk; merge and rewrite covered; fail-closed gates; the
  cue gate reading the walk; the operator's acts confirmed against the
  harness transcript; an operator-only signature.
- **Verdicts from outside:** sampled cue walks, a fresh reader per release,
  high-stakes verdicts to the other seat, probes re-run at release.
- **Generate what can be generated:** three copies wrong at HEAD, seven
  candidates ranked (`a-generated-surface-collapses-its-walk`).
- **The record made consistent:** the manifesto naming the loop; conflicts
  with the two decisions that let an author mark its own verdict; a dozen
  unlinked predecessor insights.

## Open Questions

- **The cadence.** The operator picks the first value.
- **What launches it.** Session start launching a fresh reader is the
  intent; what each harness can actually do needs checking before it is
  promised, and an unattended scheduled run is the alternative.
- **Which workspaces pilot it.**
- **A "job".** Workspaces record work differently; the look-back needs a
  plain way to find what was attempted and what got done.

## Done Looks Like

The test of done for the one build is agreed with the operator before it
starts (`work-set-on-trust-has-nothing-to-check-against`). The loop as a
whole is done when a lesson from one piece of real work provably changes how
a later one goes, and the record shows it.
