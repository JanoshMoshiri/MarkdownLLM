---
name: capture-a-thing
description: >-
  Capture something from the user's life or work as a new thing (project,
  task, goal or recurring habit) with the right frontmatter and narrative
  body, linked to what it belongs to. Use when the user mentions a new
  obligation, idea, goal or habit that is not yet a record, or asks to break
  a project down into tasks. Not for updating the status of an existing thing.
id: capture-a-thing
type: skill
status: stable
version: 4.1
created: 2026-05-18
linked_things:
  - id: weekly-review
    relation: complements
  - id: a-date-someone-else-holds-is-a-guess-until-they-confirm
    relation: derived-from
    notes: "The task shape's date rule grew from this insight."
---

# Capture a Thing

Turn what the user just said into a well-formed thing. The shapes below are
the ones this workspace uses; statuses and relations come from `_schema.yaml`,
which `mdllm validate` enforces, so do not improvise a value that is not there
(extend the schema with the user first).

## Steps

1. Decide one thing or several. One thing if it can be finished without
   subtasks; several if there are clear phases or parts that could block
   independently. Prefer updating an existing thing to creating a near
   duplicate, unless the scope has changed so far it is a different thing.
2. Pick the type and copy its shape:

   - **project** — `status: not-started`, `priority`, optional `due_date`;
     body: Goal, Deliverables, Timeline and Phases, Current Status, Blockers.
     Link each subtask with `relation: subtask`.
   - **task** — `priority` is required here; `parent: <project-id>` for
     hierarchy, `dependencies: [<id>]` for sequencing; body: What to Do, Why
     It Matters, Success Criteria. If someone else holds the date (a
     contractor, a clinic, a venue), leave `due_date` off until they confirm
     it in writing; say in the body who holds it and what notice they need,
     and put what releases it on the record (`dependencies` plus a dependency
     trigger). Set `due_date` when they confirm
     (`a-date-someone-else-holds-is-a-guess-until-they-confirm`).
   - **goal** — `status: active`, optional `target_date`; body: Desired
     Outcome, Why This Matters, Progress So Far.
   - **recurring** — `cadence`, `review_date`, and a `review_date_reached`
     time trigger whose action says what to do and to advance `review_date`.
   - **decision** — framework-reserved; pin its inputs to commits with
     `informed_by`. See `decision-hire-howell-joinery`.

3. Write the narrative body so a future agent can tell what this is and why
   it matters, not only what its fields say.
4. Link it: `parent` / `dependencies` / `blocks` for hierarchy and sequencing,
   `linked_things` only for a relation the fields cannot carry (for example
   `supports` from a task to a goal).
5. Check capacity: if this pushes `in-progress` above five, say so.
6. Commit `create: <thing-id>` and record the skill with
   `skills_used: [capture-a-thing]` on the new thing.

## Done when

- The thing validates and its body explains itself.
- Everything it depends on or belongs to is linked.
- The user has been told what was created and what else it touches.
