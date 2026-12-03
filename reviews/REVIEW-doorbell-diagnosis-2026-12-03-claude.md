---
id: review-doorbell-diagnosis-2026-12-03-claude
type: artifact
status: stable
authorship: model-session
version: 1.0
created: 2026-12-03
origin: synthesised
exposed: false
tags: [review, a2a, doorbell, watch, orchestration, delegation]
linked_things:
  - id: peer-loops
    relation: informs
    notes: "Why a turn waited 14 hours in the engineering workspace on 2026-12-02/03, and why: the operator's workflow changed. No change ruled; the operator left it as it is."
---

# Doorbell Diagnosis (2026-12-03)

An investigation found that a turn waited 14 hours in the engineering workspace for one reason: the agent that dispatched the work did not tell the session carrying it out to arm the watch, so the watch was never armed.

This happened because the operator's way of working had changed. Before, the operator delegated a loop by hand and armed the watch themselves. Now they work from a single orchestration channel, with many workstreams running at once in sub-agent sessions, and the orchestrator does the delegating without arming anything.

The operator's direction, not ruled for a build: when a message is sent, the tool could check that the recipient's watch is on, which covers both sides of a conversation. A user other than the operator should never need to know what a watch is. Left as it is for now, 2026-12-03.
