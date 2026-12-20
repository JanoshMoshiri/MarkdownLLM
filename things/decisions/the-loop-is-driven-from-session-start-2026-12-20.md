---
id: the-loop-is-driven-from-session-start-2026-12-20
type: decision
status: made
version: 1.0
created: 2026-12-20
session: 2026-12-20
decided_by: Janosh Moshiri
confidence: high
origin: stated
tags: [learning-loop, session-start, look-back, retrospective, unattended-run, transcripts, cadence, dispatcher]
informed_by:
  - id: the-learning-loop
    commit: cff84bc45af142a715d01f1491efd4c7c7faa2dd
  - id: retrospective-cadence-is-a-dated-chase-2026-09-13
    commit: cff84bc45af142a715d01f1491efd4c7c7faa2dd
  - id: closed-loop-operating-state
    commit: cff84bc45af142a715d01f1491efd4c7c7faa2dd
  - id: learning-loop-substrate-survey-2026-12-20
    commit: cff84bc45af142a715d01f1491efd4c7c7faa2dd
  - id: a-promise-holds-only-where-an-independent-check-sees-its-behaviour
    commit: cff84bc45af142a715d01f1491efd4c7c7faa2dd
linked_things:
  - id: the-learning-loop
    relation: informs
    notes: "The ruling the plan's build order rests on: session start is the trigger and the delivery point; the look-back runs unbidden beside the session."
  - id: retrospective-cadence-is-a-dated-chase-2026-09-13
    relation: extends
    notes: "Keeps the dated chase. Changes one line of it: 'No silent auto-run at t=0 of an attended session' no longer covers a look-back run by a separate reader beside the session and returned as a draft."
  - id: dispatcher-record-survey-2026-12-20
    relation: derived-from
    notes: "The record of the unattended tick this ruling builds on: its launch contract is reused, its missing return path is built first."
  - id: substrate-bottlenecks-2026-12-20
    relation: derived-from
    notes: "The backlog sits in workspaces that rarely get a session, which is why the scheduled run stays beside session start."
  - id: retrospective-specification
    relation: informs
    notes: "Its 'offered as the session's first item — never silently run before the operator's first request' wording changes when the look-back job lands."
---

# Decision: The Loop Is Driven From Session Start

## Context

Every stage of the learning loop hung on a step people skip or a line they
learn to skip. Insight capture, the reckoning and the contradiction check run
only at session end; in the 60 days to 2026-12-20 this repository had commits
on 42 days and a session-end commit on at most 9. The retrospective was a
dated chase surfaced as a line in the session-start digest, and it had been
firing for 64 days with nothing run. The survey of unattended work
(`dispatcher-record-survey-2026-12-20`) found the daily scheduled run still
launching, with no route for its output back to the operator.

## Inputs Considered

- The learning-loop plan and the two surveys behind it.
- The 2026-09-13 ruling, which set the chase and forbade a silent auto-run at
  the start of an attended session. Its reason: judgement instructed to the
  session's own agent at its first moment does not happen, and must not stand
  in front of the operator's first request.
- The bottleneck measurement: the waiting queues are concentrated in
  workspaces that rarely get a session.

## Options

1. Keep the reminder and ask harder.
2. Put a line in the digest telling the live agent to launch the look-back
   (trust).
3. Run the look-back by mechanism, beside the session, and deliver its result
   at session start.

## Decision

Option 3. In the operator's words:

> "the only place that is the trigger point that will work every time is
> session start. And actually, it means we're going to have to just trigger
> everything from session start. Everything that has to be mechanically
> driven by the system. And it has to be done in parallel. I want someone to
> be able to ask a request and they get an answer. But after those 14 days,
> as well as their answer, they get a sub-agent has just come back with the
> retrospective."

So:

- **Session start is the trigger point and the delivery point** for
  everything the system drives mechanically. Session end stays as the richer
  route for those who run it; nothing depends on it.
- **A due look-back runs without being asked**, in a reader of its own,
  beside the operator's request and never in front of it. It returns a draft
  the operator rules on in plain words. It never completes itself.
- **The cadence starts at 14 days**, long enough for experience to gather,
  and is tuned by use.
- **The reader may read the transcripts of past sessions, not only the
  commits** ("with the rule that transcripts can be read not just commits").
  Conclusions that were spoken and never written are part of the record it
  reads.
- **The scheduled run stays.** Session start cannot fire in a workspace
  nobody opens, so the daily run covers dormant workspaces and session start
  covers active ones, with one job contract and one return path.

## Consequences

- The return path (session start shows what a background run left) is built
  first; every route needs it.
- The look-back job is given to the existing scheduled run before a
  session-start launcher exists, because that run is tested and a line asking
  the agent to act is the form the record shows failing.
- Launching from a session-start hook is untested on every harness and is
  probed before it is promised.
- `retrospective.md`'s "never silently run before the operator's first
  request" wording, and each workspace's "attended only" trigger text, change
  when the job lands. Until then they stand.
- Transcripts are private conversations kept on the operator's machine. A
  reader's output that enters a repository follows that repository's
  disclosure rules; nothing from a transcript is copied into a public tree
  verbatim.
