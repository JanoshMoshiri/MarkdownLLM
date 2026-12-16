---
id: a-date-someone-else-holds-is-a-guess-until-they-confirm
type: insight
status: promoted
version: 1.1
created: 2026-06-10
session: 2026-06-10
source: both
confidence: high
origin: stated
promoted_to: [capture-a-thing#steps]
tags: [planning, dates, contractors]
linked_things:
  - id: task-book-fitter
    relation: references
    notes: "Where the lesson was learned: the fitting week was first written in as a due date before the fitter had agreed it."
---

# A Date Someone Else Holds Is a Guess Until They Confirm

## The Insight

When a task's date depends on another person agreeing to it, writing that
date into `due_date` before they confirm turns a hope into what looks like a
commitment. Every check that reads the date then reasons from a guess.

## Why It Matters

The fitting week for the kitchen was first captured with a `due_date` the
fitter had never agreed. The weekly review read it as a firm date, planned the
worktop order around it, and only found out it was wrong when the fitter
replied with a different week. Nothing in the record said the date was
unconfirmed, so nothing flagged it.

## How to Apply

When capturing a task whose date someone else controls:

1. Leave `due_date` off until that person has confirmed the date in writing.
2. Say in the body who holds the date and what notice they need.
3. Put what releases the date on the record — a `dependencies` entry and a
   dependency trigger, as on `task-book-fitter` — so the next session asks
   for it at the right moment.
4. When they confirm, set `due_date` and note where the confirmation is.

## Promotion

This is a procedure for one kind of task — capturing a thing — so it was
promoted into the skill that does that task, `capture-a-thing`, as a step
under the **task** shape, rather than kept here for a future session to
rediscover. The skill links back to this insight with `relation:
derived-from`; this insight is `promoted` with `promoted_to` naming the
skill's *Steps* section, and stays in the tree as the reason the step exists
(`session-memory.md` → Where A Promotion Lands).
