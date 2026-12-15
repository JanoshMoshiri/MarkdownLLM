---
name: weekly-review
description: >-
  Run the weekly review of the user's life and work: what completed, what is
  blocked, what is at risk, and what gets next week's focus, then advance the
  review date. Use when the weekly-review trigger fires, on a Monday or
  Sunday check-in, or when the user asks to review their week. Not for a
  single status update.
id: weekly-review
type: skill
status: stable
version: 1.0
created: 2026-12-15
linked_things:
  - id: recurring-weekly-review
    relation: implements
---

# Weekly Review

The review catches drift: the slow build-up of stale statuses and quietly
abandoned work that no single trigger fires on. It is the script behind
`recurring-weekly-review`.

## Steps

1. Run `mdllm triggers .` and read what fired (overdue, unblocked, stale).
2. Load every active project and task at metadata level; open the full file
   only for those that look wrong.
3. Walk five questions with the user:
   - What did you complete? Mark those `completed` and check what that
     unblocks.
   - What is blocked, and is the blocker real and still current?
   - What is at risk of missing its date?
   - Is anything `in-progress` for 14+ days without a change, or are more than
     five things in progress at once? Offer to pause or cancel; abandoning
     work is healthy.
   - What should next week's focus be?
4. Make the agreed updates, one logical change per commit, or one
   `batch: weekly-review` commit.
5. Advance `review_date` on `recurring-weekly-review` by a week. That update
   is what stops the trigger firing again.
6. Record the skill: `skills_used: [weekly-review]` on the recurring thing.

## Done when

- Statuses match reality, new blockers are named, next week's focus is set.
- `review_date` has moved on.
