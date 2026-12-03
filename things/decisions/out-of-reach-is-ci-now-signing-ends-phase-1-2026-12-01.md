---
id: out-of-reach-is-ci-now-signing-ends-phase-1-2026-12-01
type: decision
status: superseded
version: 1.1
created: 2026-12-01
session: 2026-12-01
decided_by: Janosh Moshiri
confidence: high
origin: stated
exposed: false
tags: [conformance, out-of-reach, ci, signing, operator-seat, protected-paths, authority]
linked_things:
  - id: drop-what-was-not-felt-2026-12-03
    relation: superseded-by
    notes: "2026-12-03: the phase this ruling ordered was cancelled with the conformance roadmap, and the push grant it reasoned from ended. The signed seat is back in peer-loops Phase 5, unscheduled."
  - id: conformance-roadmap
    relation: informs
    notes: "Answers Phase 1's open question, what \"out of reach\" is anchored to, and reorders the phase: the three items that need no signing start now on CI, and the operator's signed seat becomes the phase's last item, ahead of protected paths."
  - id: peer-loops
    relation: references
    notes: "Its Phase 5, the operator's signed seat, is carried into conformance Phase 1 by this decision. The item stays in that plan, marked as carried."
---

# Out Of Reach Is CI Now; The Operator's Signed Seat Ends Phase 1

> **Superseded 2026-12-03** by `drop-what-was-not-felt-2026-12-03`. The
> operator, in chat: "let's just change the ruling straight away because we can see that things have moved on."

## Context

Conformance-roadmap Phase 1 builds gauges the worker cannot reach. Its
*Yours* note left open what "out of reach" is anchored to: branch protection
with a required check, or the operator's signed seat from `peer-loops`
Phase 5 moved ahead. The cold review of 2026-11-26 named this the riskiest
part of the plan (its point 1): hooks can be skipped, the floor and the
watcher run from the local clone, and CI reports after a push rather than
preventing it. A commit's identity does not tell a person from an agent, so
"the operator approved" had no mechanical meaning.

Branch protection is not available to the operator, which leaves CI and
signing.

## Options weighed

- **A. CI only.** The root's CI, which already runs the floor and the tests
  on every push, is the anchor, and signing stays where it is, in
  `peer-loops` Phase 5 behind the star lane. Starts at once, but protected
  paths has nothing to stand on: an approval is still a name an agent can
  type, and the gap the cold review named stays open for weeks.
- **B. Signing first.** The signed seat is built before any other Phase 1
  item. Closes the approval gap first, but holds the three items that do
  not need it behind the operator's own act.
- **C. Both, signing as Phase 1's last item.** CI is the anchor now. The
  three items that need no signing start immediately. The signed seat is
  pulled forward from `peer-loops` Phase 5 to the end of Phase 1, and
  protected paths, built on it, follows it there.

## Decision

The operator, 2026-12-01: *"Yeah, let's go with option C."*

- **CI is the out-of-reach anchor now.** A phase closes on a green run of
  the root's CI (roadmap rule 3), and the publication grant of the same day
  (`conformance-phases-publish-themselves-2026-12-01`) lets phase work reach
  it.
- **Start now, in this order:** the watcher validates at the remote ref; the
  gate rides in every repository; a remote backstop for every domain.
- **Then the operator's signed seat,** carried from `peer-loops` Phase 5:
  the operator declares a seat and creates a signing key agents cannot use;
  git's allowed-signers mechanism is read at source before the check is
  designed; the floor checks a signature on an approval that names a
  commit.
- **Protected paths last,** built on the signed seat.
- **Until the signed seat exists,** rule 2 (the operator reads each check's
  diff when its phase closes) stands in for approval.

## Why C

Signing is small. The estimate is about 15 minutes of the operator's act
(declaring the seat and creating the key) and roughly half a day to a day
of agent build. That is an estimate, not a measurement. For that cost it
closes the protected-paths gap the cold review's point 1 named, which under
A would stay open for weeks behind the star lane. Under B the three items
that do not need signing would wait on it for no gain. C starts the work
that can start, and still ends Phase 1 with an approval that has a
mechanical meaning.

## Revisit

If the signed seat's build runs well past the estimate, or if branch
protection becomes available to the operator, the anchor is ruled again.
