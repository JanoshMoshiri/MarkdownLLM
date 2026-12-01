---
id: substrate-seats-named-2026-12-01
type: decision
status: made
version: 1.0
created: 2026-12-01
session: 2026-12-01
decided_by: Janosh Moshiri
confidence: high
origin: stated
exposed: false
tags: [seat, clone, identity, naming, a2a, ticket, substrate]
linked_things:
  - id: seats-are-named-for-the-clone-not-the-agent-2026-10-30
    relation: extends
    notes: "That ruling named seats for the clone; this one names the framework root's two clones for what they hold — the substrate — so the names say which repository the seat sits in."
  - id: the-seat
    relation: references
    notes: "The plan the seat identity belongs to; the declaration path (`mdllm seat --set`) is unchanged, only the names move."
  - id: ad-hoc-message-loop
    relation: references
    notes: "Its stages and actors are the root's seat names and were renamed with this ruling (1.6 -> 1.7)."
---

# The Root's Seats Are Named For The Substrate

## Context

Since 2026-11-03 the framework root's two clones have taken turns as
`workspace-1` and `workspace-2`. The names were agnostic of the agent, as
`seats-are-named-for-the-clone-not-the-agent-2026-10-30` required, but they
did not say what the clone holds: a private workspace's seats and the
framework root's seats read alike.

## Ruling (the operator's words, 2026-12-01)

> I think this should be substrate and workspace two should be substrate
> workspace two.

The clone that was `workspace-1` is seat `substrate`; the clone that was
`workspace-2` is seat `substrate-workspace-2`. The 2026-10-30 rule still
holds: the name belongs to the clone, and the agent is the declaration's
second field.

## What changed

- `_schema.yaml`: the `ticket` vocabulary is `substrate /
  substrate-workspace-2 / closed`.
- `ad-hoc-message-loop` 1.7: stages and actors renamed to match.
- Each clone's local declaration was redeclared through `mdllm seat --set`,
  which also moves the clone's local git identity to the new name.
- Nothing was armed on the old names when the rename landed: no running
  watch, and the root's one ticket is closed.

## What is deliberately not changed

Historical records keep the names that were true when they were written:
review ids and file names carrying `-workspace-1` / `-workspace-2`, cue
walks, dated plan observations, the CHANGELOG, and past commit authors.
The test suite's ticket fixtures declare their own schema and do not read
the root's seats.
