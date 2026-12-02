---
id: board-skill
type: plan
status: in-progress
version: 1.0
created: 2026-12-02
priority: high
tags: [orchestration, board, seat, derived-view, skill]
linked_things:
  - id: derived-index-specification
    relation: references
    notes: "The board follows the same rule as a derived index: it is regenerated from the records and never stored as a second source of truth."
  - id: conformance-roadmap
    relation: references
    notes: "Each seat's board is how an orchestrating seat sees the work it routes, including this roadmap's phases."
---

# Board Skill

## Why this exists

On 2026-12-01 the operator began running orchestration from bridge sessions:
one per scope, each with a work board. The substrate bridge's board was built
by hand in a separate session and rebuilt whenever the bridge asked. The
operator asked for "every orchestration seat to have a Kanban board of tasks
that they've got to look at and to deal with". The substrate bridge proposed
the same day that the builder become something any bridge can run, given a
scope. On 2026-12-02 the operator asked for the skill to be built.

## What it must be

These constraints come from the operator and from a seat domain's own
decision record:

- **A derived view.** The board is regenerated from the records every time
  it is used. Moving a card means changing a record's status, never editing
  the board.
- **The seat stores only the address.** A seat domain records where its
  board lives (an artifact URL), never the board's content.
- **It reads the seat's own records too.** It reads not just the work owners'
  plans, tickets, cues and triggers, but also the seat's own routing records:
  `workflow-run` things and their `current_stage` (for example, a seat's
  dispatch runs).
- **Agent-ready flags live in owner records.** Whether an item is ready for
  an agent to pick up is a field on the owning record. The board reads it and
  never holds it.
- **Scope is a parameter.** The same builder serves a substrate-only board in
  a public repository and an estate-wide board in a private seat. Nothing
  private enters the public repository: the builder is generic, and each
  seat's board is published privately from that seat.
- **Publication status is visible.** A card whose change is committed but not
  yet on the remote shows that. This was learned on the substrate board on
  2026-12-01.

**Exposure:** no. The skill is framework tooling. Each seat's board stays
private to that seat.

## Phases

- [ ] **Phase 1, harvest.** Take the working substrate board builder (built
  2026-12-01 in the board session) as the starting point, rather than writing
  a new one. Record what it reads, how it sorts records into lanes, and what
  it outputs.
- [ ] **Phase 2, generalise.** Add scope as a parameter (which repositories to
  read, and which seat's own records). Add workflow-run stages as a source.
  Read agent-ready flags from owner records. Add the local-only/published
  badge. Keep the output a single self-contained page suitable for a private
  artifact.
- [ ] **Phase 3, the skill.** A command or skill that any seat can invoke to
  regenerate and republish its board from its records, and that stores only
  the board's address in the seat. Ship it the way `/orient` and `/watch` are
  shipped (templates projected into harness adapters).
- [ ] **Phase 4, proof.** The substrate bridge regenerates its board with the
  skill, and a private seat regenerates an estate-wide board with it. Both
  match their records, and no private content enters the public repository.

## Log

- 2026-12-02: created at the substrate bridge on the operator's request,
  relayed from a private seat. The build is delegated.
