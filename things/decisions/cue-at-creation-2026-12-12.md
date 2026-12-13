---
id: cue-at-creation-2026-12-12
type: decision
status: made
version: 1.0
created: 2026-12-12
session: 2026-12-12
decided_by: Janosh Moshiri
confidence: high
origin: stated
exposed: false
tags: [change-reconciliation, cue, commit-gate, session-start, git-gate, simplification]
linked_things:
  - id: cue-at-creation
    relation: informs
    notes: "The plan this decision rules: retire the sweep, the gate is the single point a cue is made, the archive register gains no fields, workspaces block, no pointer."
  - id: unattended-cue-carrier-2026-09-12
    relation: references
    notes: "Retires its listing half (the floor reads the commit stream and lists every change no cue covers). The rest stands: any session may raise, an unattended run files and never answers, the verdict is a receipt. A reference, not `supersedes`, because most of that decision is not replaced."
  - id: the-gate-is-git-the-harness-is-convenience-2026-12-02
    relation: references
    notes: "Why one point of creation is enough: the gate is git's, for every hand and every vendor's agent, and it fails closed. Its rollout clause (report-only first in the workspaces) is ended by the second ruling here."
  - id: change-reconciliation-specification
    relation: informs
    notes: "The Cue Persists, The Walk Where The Change Lands, Retrospective Reconciliation, the Enforcement table and The Nets are rewritten to match."
---

# Cue At Creation

## Context

Two mechanisms looked for changes nobody had checked. The commit gate
refused a commit that changed a definition surface until a cue was on
record. The session-start sweep read the commit stream back to the last
retrospective and listed every reasoned-from change it could not match to
a cue. The sweep read cover only from the working tree, so when 352
answered cues were archived into git on 2026-12-10, about 90 changes that
had already been walked came back as "modified and unraised". The
investigation of 2026-12-12 (`cue-at-creation`, *The evidence this rests
on*) found that of 93 listed changes 90 were already walked, and that the
real catches across 352 answered cues came from two kinds of edit: a line
lost or replaced in a definition surface, and a thing closed while live work
still pointed at it.

## Decision

**2026-12-12 — retire the sweep.** The operator, in his words: *"I don't
want to fix a problem that is rooted in the creation of a thing by adding in
functionality to dispel it."* And: *"So it seems we have to retire the
sweep."*

1. Session start, `mdllm cues` and the board list only **open** cues. The
   commit-stream walk, its baseline and the bare `--raise` go.
2. The gate is the **single point a cue is created**. It asks when a
   definition surface loses or replaces a body line (or adds one inside a
   kernel block), and when any thing closes or withdraws while live work
   still points at it.
3. The archive register (`things/_archive.yaml`) **gains no fields**. A
   finished cue needs nothing kept, so archiving it needs nothing either.
4. **No pointer.** No commit trailer and no backstop that reads one: the
   commit that changes a subject and adds its cue already links the two in
   git.

**2026-12-13 — workspaces block on the gate** (answering the plan's open
question 1). The operator: *"Definitely blocking now. I think it's the only
way that makes sense."* An undeclared repository's git gate is `block`
everywhere, not only at the framework root. A workspace may still declare
`options: {git_gate: report}`. This ends the report-only rollout clause of
`the-gate-is-git-the-harness-is-convenience-2026-12-02`: the narrowing in
this plan is the tuning that phase was waiting for, and with the sweep gone
nothing would list a report-only miss afterwards.

## Consequences

- A change made around the gate (`--no-verify`, a clone without hooks, a
  workspace that declares `report`) is no longer listed later. Session
  start already names a clone without hooks on every run; the retrospective's
  backward pass stays the operator's judgement.
- Open cues already raised stay listed until walked, in every repository.
- Every workspace hook runs the framework root's live tool, so the new rules
  and the blocking default reach every workspace at once.
