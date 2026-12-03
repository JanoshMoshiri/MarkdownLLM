---
id: conformance-phases-publish-themselves-2026-12-01
type: decision
status: superseded
version: 1.1
created: 2026-12-01
session: 2026-12-01
decided_by: Janosh Moshiri
confidence: high
origin: stated
exposed: false
tags: [publication, push, ci, conformance, autonomy, authority]
linked_things:
  - id: drop-what-was-not-felt-2026-12-03
    relation: superseded-by
    notes: "2026-12-03: the conformance roadmap was cancelled, so this grant ends. Pushing the framework root is the operator's word only again."
  - id: conformance-roadmap
    relation: informs
    notes: "Its rule 3 makes a phase done only when its check is green where the builder cannot reach it, in the root's CI. A phase that cannot publish cannot close, so this grant is what lets the roadmap run between the operator's approval points."
  - id: floor-tests-are-calendar-proof
    relation: references
    notes: "The first publication under this grant carries that plan's fix, which turns origin CI green again."
---

# Conformance Phases Publish Themselves

> **Superseded 2026-12-03** by `drop-what-was-not-felt-2026-12-03`. The
> conformance roadmap was cancelled and this grant ended with it. Pushing the
> framework root goes back to the operator's word only.

## Context

The framework root declares `git: autopush: false`. A push there has always
been the operator's deliberate release act, and agents commit and stop.

The conformance roadmap's own rules put the line for "done" on the remote:
a phase closes on a green run of the root's CI, which an agent cannot reach.
CI runs only on what has been pushed. Under the standing rule, then, every
phase close waits on the operator's hand, even when the operator has already
approved the phase's check and only the publish is left.

## Decision

The operator, 2026-12-01: *"for this work, each phase can push itself to run
the CI, and for us to get through it, and it can run autonomously."*

- **In scope:** commits that do conformance-roadmap phase work, and the
  record catch-up that feeds it. An agent working a phase may push them to
  `origin/main` so CI can run.
- **Out of scope:** releases, version bumps, changelog cuts and any other
  framework-root work. Those stay the operator's act, and
  `git: autopush` stays `false`. This is a scoped grant to agents doing
  this work, not a change to the declared policy.
- **The operator's gates stay.** Rule 1 (the operator approves each
  phase's acceptance-check commit before building) and rule 2 (the operator
  reads the check's diff at close) are unchanged. The grant removes only the
  wait for publication.

## Conditions on every push

- The floor and the full self-test suite pass locally first.
- No private workspace or people names, and no AI attribution, appear in the
  pushed commits.
- Fast-forward only: never force, never merge to get unstuck. A rejected
  push is divergence, surfaced to the operator as the publication rule
  requires.

## Revisit

When the roadmap completes, or as soon as a pushed phase turns CI red and
stays red past one fix attempt. Either ends the grant until the operator
renews it.
