---
id: the-scheduled-run-is-vendor-neutral-2026-12-07
type: decision
status: made
version: 1.0
created: 2026-12-07
session: 2026-12-07
decided_by: Janosh Moshiri
confidence: high
origin: stated
tags: [dispatcher, closed-loop, between-sessions, scheduled-run, vendor-neutral, sign-in]
informed_by:
  - id: closed-loop-operating-state
    commit: 0c783c7852229aeaf4fcde5c1647dae1c4731cdc
  - id: dispatch-design-2026-08
    commit: 0c783c7852229aeaf4fcde5c1647dae1c4731cdc
  - id: dispatcher-ticks-headless-on-the-substrate-machine-2026-09-23
    commit: 0c783c7852229aeaf4fcde5c1647dae1c4731cdc
  - id: between-sessions-surface-is-real-2026-09-21
    commit: 0c783c7852229aeaf4fcde5c1647dae1c4731cdc
  - id: standing-watch-specification
    commit: 0c783c7852229aeaf4fcde5c1647dae1c4731cdc
linked_things:
  - id: closed-loop-operating-state
    relation: informs
    notes: "Answers the sign-in question its 'What the scheduled run still owns' section left open, by refusing both vendor-locked options; the split and the next builds are recorded there."
  - id: dispatcher-ticks-headless-on-the-substrate-machine-2026-09-23
    relation: extends
    notes: "That ruling made the harness a one-line choice in the tick. This one moves the line further: the half of the run that needs no model runs with no harness at all."
  - id: dispatch-design-2026-08
    relation: extends
    notes: "Its decision 4 — the outside half is generated, minimal and dumb — is held; the dumbest outside half is a scheduler running the floor."
  - id: standing-watch-specification
    relation: references
    notes: "Its refusal of a scheduled task was paid for by a model run that hung and spent tokens to say nothing moved. The mechanical check spends none and is bounded by the floor's own run time; the judgement half stays behind the refusal's lessons."
---

# Decision: The Scheduled Run Is Vendor-Neutral

## Context

The between-sessions run (the dispatcher) was retired from the machine it
ran on. Its daily let-go half moved into session start in 3.52.0, where a
present human needs no unattended sign-in. What is left is narrow: evaluate
fired triggers in workspaces nobody opens, and in one workspace check an
external board. That remainder was waiting on how the run signs in. The two
options on the table were both one vendor's: a long-lived harness token
(`claude setup-token`) or that vendor's cloud scheduler (`/schedule`).

**Correction, 2026-12-20.** The scheduled task was not retired. It was still
registered on the substrate machine on 2026-12-20 and had launched at 07:30
that day, as it has daily since 2026-09-23
(`dispatcher-record-survey-2026-12-20`). What moved into session start in
3.52.0 was the let-go question, not the run. The decision below is
unaffected.

## Inputs Considered

The closed-loop plan's account of the failures (sign-in expiry twice, one
hang, one network failure, all in the model-launching tick); the headless
tick ruling of 2026-09-23, which already made the harness a parameter; the
standing-watch refusal of scheduled tasks; and the session-start digest,
which already evaluates triggers in every harness.

## Options

1. A long-lived token for one harness. Fixes the expiry; ties the run to
   that vendor's credential lifecycle and billing.
2. One vendor's cloud scheduler. Needs no machine; ties the run to that
   vendor's cloud and needs every private repo cloned into it.
3. **Split the run by what it needs.** Chosen — see below.

## Decision

The operator, 2026-12-07: the dispatcher "should use whatever we can use
across vendors".

So the run is split by what each half needs:

- **The mechanical half needs no model.** Trigger evaluation, estate
  status and due items are the floor: `mdllm estate-sync` then
  `mdllm triggers --estate`, on whatever scheduler the host has — Windows
  Task Scheduler, cron, or a CI cron. No harness, no model sign-in, no
  token spend. Its output is a file any harness's next session can read.
- **Only the judgement half needs a model.** It is specified as "any
  harness's headless mode", chosen through the adapter registry, never one
  vendor's path. The existing tick already takes the harness as a
  parameter; it is the model half and stays where it is.
- **External boards are not the framework's.** A check of an external
  board in one workspace is that workspace's adapter, run by that
  workspace's own schedule entry. The framework names the slot and ships
  nothing for any particular board.
- **By default the run writes nothing to any remote.** The mechanical check
  prints; the scheduler redirects that into the clone's own `.git/`
  (`.git/mdllm-dispatch/`, beside the tick's logs — per clone, never
  committed, never pushed).

## Consequences

- Built now: `mdllm triggers --json` (the same evaluation as one JSON
  object on stdout; the tool writes no file) and `--fired-exit` (exit 5
  when anything fired, the ring code `estate-sync --silence-exit` already
  uses). Tests in `tools/tests/test_scheduled_check.py`. Scheduler recipes
  are in `closed-loop-operating-state` → "The scheduled run is
  vendor-neutral".
- Next build, not this one: session start reads the newest local check
  file when one exists, so a fired trigger in a workspace nobody opened
  reaches the next session in any harness. That is new mechanism in the
  digest and is listed on the plan, not built here.
- **Owed to the operator:** whether a CI run may push to the repository
  (for example to commit a digest or file a ticket). Until that ruling, the
  CI recipe is read-only and its output stays in the job log or artifact.
- The seat item's option (i), an owned credential for the model half, is
  not answered by this. It narrows to: which harness's headless mode the
  judgement half uses, and how it signs in, when the judgement half is next
  wanted.
