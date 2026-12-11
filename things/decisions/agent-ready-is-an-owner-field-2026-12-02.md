---
id: agent-ready-is-an-owner-field-2026-12-02
type: decision
status: made
version: 1.0
created: 2026-12-02
session: 2026-12-02
decided_by: Janosh Moshiri
confidence: high
origin: stated
exposed: false
tags: [orchestration, board, agent-ready, convention, seat]
linked_things:
  - id: board-skill
    relation: informs
    notes: "The board builder reads `agent_ready` and shows it as a badge. This decision turns the builder's proposal into the convention."
---

# Agent-Ready Is A Field On The Owning Record

## Context

An orchestrating seat needs to know which items an agent can pick up without
waiting for the operator. A seat domain's own decision record had already
ruled that this flag belongs on the owner's records, not on the board. While
building `board-skill` Phases 1–2, the builder found that the framework has
no such field. It proposed reading an optional boolean `agent_ready: true` on
the owning record and never storing it on the board.

## Decision

The operator, 2026-12-02: *"yes ratify agent_ready"*.

- **The field.** `agent_ready` is an optional boolean on any record that
  carries work: a plan, ticket, workflow-run or a domain's own work type.
  `true` means an agent may pick the item up within the operator's standing
  rulings, with nothing further asked. If it is absent or `false`, the item
  waits for the operator.
- **The owner sets it.** The record's owner sets the flag, in that record,
  by a commit. A board, a seat or a dispatcher reads it and never writes it on
  the owner's behalf.
- **It's a permission, not a schedule.** The flag says an item may be taken.
  It says nothing about when or by whom. Routing stays the seat's job.
- **It's an emergent field, not a reserved one.** Under thing.md's rule,
  core fields are fixed and everything else is added when a domain needs it.
  This decision fixes its name and meaning so every seat reads it the same
  way. It doesn't make it mandatory, and the floor doesn't check it.

## Revisit

If the gauges of conformance Phase 2 ("conventions become checks") pick it
up, or once a seat has routed work on it for a month and shown what the
boolean can't express, such as conditions or an expiry.
