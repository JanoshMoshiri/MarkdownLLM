---
id: the-learning-loop
type: plan
status: not-started
version: 0.3
created: 2026-12-20
priority: high
tags: [learning-loop, self-improvement, insights, evidence, independence, mechanism, vision, estate]
linked_things:
  - id: a-promise-holds-only-where-an-independent-check-sees-its-behaviour
    relation: implements
    notes: "The principle every stage of the loop must meet: a mechanism, checking behaviour, judged from outside the author."
  - id: verification-and-the-learning-loop-2026-12-20
    relation: derived-from
    notes: "The literature test of the loop (2026-12-20). Verdict: supported with amendment. v0.3 carries the amendments into the stages and phases."
  - id: done-first-working-model
    relation: references
    notes: "The procedural face already built: a test agreed before the work and frozen at its bytes. Phase 3 applies the same pattern to promotions."
  - id: llm-driven-systems-manifesto
    relation: references
    notes: "The vision this plan completes: an expert agent system that gets better with use. The manifesto will name the loop."
  - id: session-memory-specification
    relation: references
    notes: "Owns the insight lifecycle and Where A Promotion Lands, the stage the record shows stalling."
  - id: retrospective-specification
    relation: references
    notes: "The period-cadence analysis stage, 64 days overdue on 2026-12-20."
  - id: operating-model-specification
    relation: references
    notes: "The metabolism, i.e. repeatable loops over operating state, is the doctrine this loop is an instance of."
  - id: framework-upward-signal
    relation: references
    notes: "The estate leg: a domain's learning reaching the framework."
---

# The Learning Loop

## Why This Exists

The operator's vision from the start was an **expert agent system that gets
smarter and better with use**. It tracks everything it does, analyses that
record, and uses the evidence to improve itself. Insights were one of the
first thing types he designed, for exactly this.

On 2026-12-19 a review of seven months of history found that promises held
only where a mechanism checked them. On 2026-12-20 that was sharpened into
`a-promise-holds-only-where-an-independent-check-sees-its-behaviour`: a
mechanism, checking behaviour, judged from outside the author.

The first draft of this plan (`independent-verdicts`, the same day) applied
that truth to six small places. The operator ruled it short-sighted:

> "we've found a truth about the nature of AI, the nature of building
> systems with AI, and then we're trying to apply it to a sort of small
> little piece of the system … This is about making the expert agent system
> that gets smarter and better with use, because it tracks everything it does
> and it analyzes and it uses evidence to improve. … This is the whole
> system."

He also ruled the independence question settled. A fresh agent in a fresh
session judges well enough. The evidence includes Anthropic's own practice of
building software with Claude agents. Fresh-context judgement is the default
independent judge, and a different seat or vendor is not required.

The literature test the same day (`verification-and-the-learning-loop-2026-12-20`)
upheld the ruling with one condition, which this plan adopts: the fresh
reader judges **against an artefact** (the agreed test, the spec, the record
the item cites), never on taste alone. A fresh session removes anchoring on
the author; it keeps the model's own blind spots, and Anthropic's practice
pairs its fresh reviewers with tests, CI and a spec for that reason. Where
the stakes are high, a different model family or the operator is the
stronger check.

So this plan's subject is the **whole learning loop**: what pieces exist,
which ones a mechanism actually drives, and which are missing.

## The Loop, and Where It Stands Today

A self-improving system needs every stage below to be driven by a mechanism
and judged independently. This is a first reading from the record on
2026-12-20; Phase 0 replaces it with a measured map.

| Stage | What exists | Driven by | The gap |
|---|---|---|---|
| **1. Record** what was done and why | Commits as the event stream, things, insights captured at session end, cues, decisions pinned to commits | Mechanism: hooks, the gate, autocommit | Strong. This is the framework's best stage. |
| **2. Analyse** the record | `reckon` (surfaces stale and unpromoted items), `workflows --emergent` (mines paths from the commits), triggers, the retrospective, evals | Partly a mechanism (surfacing). The period analysis is a reminder only. | The retrospective has been 64 days overdue with its reminder firing. Evals are aimed at surfaces, not at learning. |
| **3. Decide** what the evidence means | The reckoning close forces up to ten dispositions per session end. The operator rules the residue. | A presence mechanism with self-judgement | 161 insights in the tree: 123 active, 36 promoted, 2 dismissed. 70 of the active ones carry `disposition: keep-active`. The close forces *a* disposition, and "keep" is the cheapest one. That is a presence check satisfied with nothing behind it, the insight's own failure mode. |
| **4. Change** the system | Promotion into a skill, a Workspace Rule, a spec or a decision (session-memory.md → Where A Promotion Lands). `refresh` carries framework change to workspaces. The upward signal carries workspace change to the framework. | Judgement, when someone does it | No mechanism turns a decided promotion into the change. Promotion is hand work, and it competes with every other task. |
| **5. Verify** the change helped | Almost nothing. Probes and evals exist for a few surfaces. | Missing | Nothing asks, after a promotion: did behaviour change, did the failure stop recurring? Without this stage the loop is open. The system changes, but it does not learn whether the change was an improvement. The literature finds the same gap field-wide: no published agent memory checks a stored lesson's later effect, and verify is the stage most often *declared done without being done*. |
| **6. Back into the record** | The verification result would be recorded like any other evidence | Missing (depends on 5) | |

The reading: **record is strong, analyse and decide are half-driven, change
is manual, and verify is missing.** The loop is open at exactly the point
where learning happens.

The literature adds a warning: a loop whose verify stage is missing or
self-judged does not merely stall, it degrades. Storing every lesson did
worse than a fixed memory in all four agents tested (Xiong 2025);
self-evolution cut one agent's refusal of harmful requests from 99.4% to
54.4% (Shao 2025). Gating what is written helps; checking what was written
after use is the piece nobody has built.

## Rules Every Phase Follows (from the literature test)

- **Judge against an artefact.** A fresh reader checks a verdict against the
  agreed test, the spec or the cited record.
- **State the prediction before the change.** Deming's "Study" step compares
  an outcome with a prediction made in advance; without one, verify becomes
  a presence check. The done file already does this for procedural work.
- **Keep the outside check out of reach.** A check the author can run while
  working becomes the author's target. The commit gates are a validation
  set, not a test set: something less consulted (a sampled fresh read, the
  operator, an observed outcome) must sit outside them.
- **Prefer behaviour to presence.** A gate that proves a walk is on record is
  a presence check until something samples whether the walk was right.
- **One change at a time, kept only if it pays.** Over a third of feedback
  interventions lowered performance (Kluger & DeNisi 1996). Each phase
  pilots, measures, and keeps its mechanism only on evidence.
- **Rigour scaled to the stakes,** with the token cost stated.

## Phases (candidates, to scope with the operator)

- [ ] **Phase 0: measure the loop.** A pinned, full read of the record. Per
  stage: what runs, what drives it (mechanism, reminder or nothing), who
  judges (author, fresh reader or operator), and what the record shows it
  achieving (for example: how long promoted insights took to promote, how
  many `keep-active` holds were ever revisited, how many retrospectives ran
  on time). Cover the substrate and, read-only, a sample of workspaces,
  because the loop must work in every workspace and not only here. Output: a
  measured map replacing the table above, and the ranked missing pieces.
  Estimated cost: about 150–250k tokens, mostly delegated reading.
- [ ] **Phase 1: the vision names the loop.** The manifesto states the
  learning loop and the principle every stage must meet. This is the
  recorded step from evidence back into vision. A decision records it.
- [ ] **Phase 2: decide on evidence, from outside.** Insight dispositions
  are made by a fresh-context reader against the evidence each insight cites
  and the record since, on outcome, not on age or the writing agent's own
  vote. A `keep-active` hold must name what would settle it
  and when, and an unsettled hold comes back with its evidence rather than
  renewing silently. Burn down the current backlog (123 active, 70 held) as
  the first run.
- [ ] **Phase 3: close the loop — verify the change.** Every promotion
  states its prediction: the behaviour or failure it should change, and how
  to observe it, recorded before the change (the done file's pattern, applied
  to lessons). Each insight keeps a log of where it was applied and what
  followed; git already holds most of it. A later pass checks the prediction
  against the record, and a promotion that changed nothing is reopened. This is the missing piece that
  turns "the system changes" into "the system learns".
- [ ] **Phase 4: analysis that runs.** The period analysis (the
  retrospective, and a periodic read-back of history against intent, which
  is how the operator caught the skills gap) is driven by a mechanism, not a
  reminder, and walked by a fresh reader. Its outputs feed Phase 2.
- [ ] **Phase 5: verdicts from outside, everywhere a verdict matters.** The
  first draft's items now sit inside the loop:
  - a fresh reader walks each release (about 70k tokens, accepted 2026-12-19);
  - cue verdicts are sampled by a fresh reader against the dependants they
    name, so the gate's presence check gains a behaviour check outside it;
  - surfaces that can be generated are generated;
  - behaviour claims re-run their probes at release.
- [ ] **Phase 6: the estate learns.** Each workspace runs the same loop on
  its own record. A pattern several workspaces learn independently travels
  up (the upward signal), and framework change travels down (refresh),
  verified at both ends.

## Open Questions

- Does Phase 0 change the order? It should. The phases above are a first
  reading, and the measured map ranks the real gaps.
- What does "verified" mean for an insight that is a way of seeing rather
  than a procedure? Most insights are razors (session-memory.md). Their
  prediction may be about the quality of later decisions, not a countable
  failure.
- Which check sits outside the gates? The agent can run every gate while it
  works, so the gates are consulted checks. The candidates are a sampled
  fresh read, the operator's residue, and observed outcomes. Phase 0 should
  say which already exists in practice.
- Cost: a loop that runs on every session end and every period has a
  standing token cost. Phase 0 should estimate it, and the operator sets the
  budget. He accepted full walks over squashed ones on 2026-12-19.

## Done Looks Like

To be agreed with the operator after Phase 0. Each phase gets a test of done
agreed before its build (`work-set-on-trust-has-nothing-to-check-against`).
The loop as a whole is done when a lesson recorded in one session provably
changes behaviour in a later one, and the system itself can show that.
