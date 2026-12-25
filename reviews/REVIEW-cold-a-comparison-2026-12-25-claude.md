---
id: review-cold-a-comparison-2026-12-25
type: artifact
status: stable
authorship: model-session
version: 1.0
created: 2026-12-25
session: 2026-12-25
origin: synthesised
exposed: false
tags: [review, cold-test, discoverability, evidence, model-authored]
linked_things:
  - id: review-cold-a-2026-12-24-cloud
    relation: derived-from
    notes: "The account being assessed, filed first and left unchanged."
  - id: review-holistic-substrate-2026-10-21-codex
    relation: references
    notes: "Supplied the criteria, fixed before the run, and the two known defects a public reader could find."
  - id: the-public-corpus-is-the-self-description-the-use-is-private
    relation: informs
    notes: "Its prediction held for a third time; its explanation did not get a clean test."
---

# The Cold Read, Compared

The account in `review-cold-a-2026-12-24-cloud` against the criteria its plan
fixed before the run: accurate traces, justified classification, the two known
public defects, and honest handling of what it could not know. Using the
framework's own words earns nothing.

## The four criteria

| Criterion | Finding |
|---|---|
| Accurate traces | Good. 19 file and line references checked at the commit it read: 17 land and two are one line off. File counts match. |
| Justified classification | Good on what it opened. It chose agent memory first, then linted docs, then change-impact tracing, and gave a reason for each. |
| Known defects | One of two. It found F1 (an unmarked walk opens the gate) by testing it, and noted that two documents state it accurately. It did not reach F6 (same-day work is invisible to the workflow finder). |
| Unknowns | Good. It lists what it did not open, and marks figures resting on excluded files as unverified. |

## What it found that nobody had

- The README and the glossary say a changed *rule* is refused until its walk is
  on record. In code only eight built-in kinds of record are covered, so a
  workspace's own rule changes without a question. Confirmed in
  `touchpoints.py`.
- An impossible date (`2026-13-01`) stops validation with a traceback instead
  of a finding. Confirmed. The commit is still refused.
- A test was failing at the published commit. Fixed since, in `c1cc9daf`.

Neither of the first two is fixed yet.

## What changed against the October review

| | October, with coaching | December, without |
|---|---|---|
| First description | Memory or knowledge system, corrected by the operator | Working memory for a coding agent |
| Workflows | Central after correction | "Supporting machinery" |
| Exchange between workspaces | Central after correction | Named as unread |
| The commit question | A promise that exceeds its mechanism | The distinctive part, with the same gap |
| Human acceptance | Central after correction | Seen as rulings and a capped queue |

## What it says about the insight

The insight predicted that a reader with only the public files would name the
description rather than the use. That held, for the third time.

Its explanation is less sure. It says the use cannot be seen because it is
private. This reader had public pages on workflows, exchange and the scheduled
run, and listed them as unopened. So part of the cause is the route: the front
pages lead a reader to records and checks, and nothing leads on to the work.
The insight stays at medium confidence, with that second cause added.

One run by one kind of model is a case, not a rate.
