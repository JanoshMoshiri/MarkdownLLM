---
id: a-worker-can-recover-while-its-owner-still-waits
type: insight
status: active
version: 1.0
created: 2026-12-24
session: 2026-12-24
source: agent
confidence: medium
origin: inferred
exposed: false
skills_used: [orient]
tags: [autonomy, coordination, verification, recovery]
linked_things:
  - id: operator-interventions-2026-12-24
    relation: derived-from
  - id: a-promise-holds-only-where-an-independent-check-sees-its-behaviour
    relation: extends
---

# A worker can recover while its owner still waits

## The insight

Ask two questions after a break. Did the same worker act again? Did the
owner receive and use the result? A single status for both can prompt a
second launch or leave the next step unattended.

## Why it matters

Show the last event each party can prove, with its time and scope.
The operator can then see the missing step. A request, a start, a saved
result and an independent check answer four different questions. None
grants permission to act.

## Context and test

In the [parallel run](../../evidence/operator-interventions-2026-12-24.md)
workers resumed before a person asked their parents to continue. Elsewhere
a start was visible to the host while another conversation still doubted it.
Test the split against missing receipts and parents that never pick up a
result. Retire this distinction from the operator's view if the owner
already proves both consistently or if showing it saves no follow-up work.
