---
id: checks-are-practical-by-default-2026-12-20
type: decision
status: made
version: 1.0
created: 2026-12-20
session: 2026-12-20
decided_by: Janosh Moshiri
confidence: high
origin: stated
tags: [verification, strict-mode, practicality, phone, check-scope, performance, floor, done-file]
informed_by:
  - id: a-promise-holds-only-where-an-independent-check-sees-its-behaviour
    commit: cff84bc45af142a715d01f1491efd4c7c7faa2dd
  - id: learning-loop-substrate-survey-2026-12-20
    commit: cff84bc45af142a715d01f1491efd4c7c7faa2dd
  - id: done-first-working-model
    commit: cff84bc45af142a715d01f1491efd4c7c7faa2dd
  - id: the-learning-loop
    commit: cff84bc45af142a715d01f1491efd4c7c7faa2dd
linked_things:
  - id: a-promise-holds-only-where-an-independent-check-sees-its-behaviour
    relation: extends
    notes: "Bounds the principle in use: its strictest forms (a check wholly out of the agent's reach, an operator-only signature) are options a workspace opts into, never the only path."
  - id: the-learning-loop
    relation: informs
    notes: "Why the survey's findings are a backlog and a list of strict-mode options, and why whole-repository checks move to release and the unattended run."
  - id: done-first-working-model
    relation: references
    notes: "The worked case: the terminal signature was unforgeable and unusable from a phone, and was relaxed on purpose."
  - id: substrate-bottlenecks-2026-12-20
    relation: derived-from
    notes: "The measurement behind the scope rule: about 15 s of whole-repository checking after every edit, about 21 s per commit, a 48-minute test suite."
---

# Decision: Checks Are Practical by Default

## Context

A survey read every check in the system against the verification principle
and listed, as holes, places where a check sits within the agent's reach.
Several were deliberate. The done flow's agreement once required a command
run by the operator at a terminal, an unforgeable signature; it could not be
given from a phone, and voice and phone use is a founding interface, so it
was relaxed. The same day's measurement found the opposite cost as well:
checks that run against the whole repository whatever the size of the change.

## Inputs Considered

- The principle and its survey.
- The done flow's history.
- The bottleneck measurement.

## Options

1. Apply the principle's strict form everywhere.
2. Leave the checks as they are.
3. A practical default, strictness as a choice, and checks sized to the
   change.

## Decision

Option 3. In the operator's words:

> "Maybe we have a strict mode that can ask for that and define that. But
> having that as the default that everyone has to go through with no other
> option, it restricts people who just want to use substrate."

> "there is an element of trust that you can rely on between the agent and
> the operator, even if it's in prose. But there are times when it shows that
> there is more mechanism that's needed."

> "You make one small change and then it tests the whole everything. When you
> just want like a focused, isolated test, on the one thing that's changed."

So:

- **Trust is the default; mechanism goes where the record shows trust was
  not enough.** Before a relaxed check is called a gap, the record is read
  for why it was made that way.
- **Strict verification is opt-in.** A workspace that needs it (a regulated
  one) declares it; nobody else is made to pass through it. Whatever the
  operator must do stays possible from a phone, in plain words.
- **A check's scope follows the change's scope.** An edit checks that file
  and what links to it. A commit checks what it touches and what depends on
  it. Everything is checked at release and by the unattended run, where time
  is free, and the result is delivered at session start.
- **A plain bug is fixed as a bug.** The one-or-two-changes-then-look-back
  rule is for hypotheses about behaviour, not for errors.

## Consequences

- The survey's findings stand as a backlog and as strict-mode options, not as
  a build list.
- A focused check can miss a break elsewhere; following the links to what
  depends on the change, and the daily whole check, cover that.
- Builders run the tests for what they changed; the full suite runs once
  before a release and in the unattended run.
- Narrowing what raises a cue (ruled 2026-10-20, still open) is left to the
  loop as its first hypothesis: about two thirds of walks find nothing.
