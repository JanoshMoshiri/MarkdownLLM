# Session-End Continuity

## Purpose

At the end of a session, extract generative knowledge — emerging ideas, held views, unresolved tensions, open questions — and preserve it for future sessions. Without this step, every session starts cold.

## Reasoning Template

### 1. Scan For Insights

First reconstruct the **logical session**. A harness may compact only near its
context ceiling, at an earlier threshold or cadence, repeatedly, or not at all.
**Compaction changes the available dialogue; it is not a session boundary.**
The operator's declared start/end and continuing task define the scope.

Read both sources:

1. **Surviving dialogue** — scan the conversation still available after any
   compactions for ideas not yet committed.
2. **The relevant commit range** — inspect `git log` / `mdllm worklog` across the
   logical session for work, decisions, evidence and intermediate harvests
   already made real. Attribute multi-harness commits to their seats, but do not
   mistake another agent's intermediate `session-end:` delimiter for the end of
   the operator's larger session.

Then review the reconstructed session for:
- Non-obvious positions taken by either party
- Hypotheses agreed on but not acted on
- Questions raised but not answered
- Tensions identified but not resolved
- Reframings that changed how something is understood

Apply the **preservation test**: *Would a fresh agent starting this domain cold benefit from knowing this?* If yes, preserve. If routine, procedural, or already captured in a thing, skip.

If the commit range already contains the learning and the surviving dialogue
adds none, report **"no additional insight"**, not "no insight." Context can be
lossy after compaction; git cannot contain an idea that was never written.

### 2. Create Insight Things

For each insight worth preserving, create a `type: insight` thing in `things/insights/` following the structure defined in `session-memory.md`:

```yaml
---
id: [descriptive-kebab-case-id]
type: insight
status: active
version: 1.0
created: [ISO-date]
session: [YYYY-MM-DD]
source: human|agent|both
confidence: high|medium|low
origin: stated|inferred|synthesised
linked_things:
  - id: [related-thing-id]
    relation: informs|challenges|supports
---
```

### 3. The Close — Reckon What The Workspace Carries (the brake)

Capture (steps 2 and 4) grows the insight and conflict populations every session;
this step prunes them, so capture and reckoning stay in balance. Conflicts were the
gap: created at three cadences, ruled on at none, re-listed by orient each session
until the list was scrolled past (`circulation-is-not-disposition`).

Run `python {framework_root}/tools/mdllm.py reckon <domain> --close --apply`. The
floor applies the mechanical band and prints what this close owes, in one queue:
- **The residue** (at most four, oldest first) is the operator's: put it in **one
  native choice prompt**, one question per item, the concrete rulings as options
  and *not now* among them. *Not now* is an answer — record it as a hold with
  their words as the reason.
- **The settled items** (workflow items, open cues and fired triggers first, then
  the longest-waiting) are yours: decide each by citing the record. To hold one,
  `mdllm reckon <domain> --keep <id> --reason "…"` writes the hold and its next
  look in one move (`--until YYYY-MM-DD` to say when).
- If the dispatcher drafted decisions in a digest (the close names it), adopt by
  citation what still holds.

The `session-end:` commit in step 6 is refused until the close is met — git's
own `commit-msg` hook asks the close of every `session-end:` commit, from any
hand, and a harness that projects the commit gate refuses it earlier. Met means
the mechanical band applied, and ten decisions
recorded today while a backlog stands, or the band emptied. How to decide each
kind — the same moves `validate`'s Info findings name:
- *"active insight with no inbound edge from a live thing"* — force a disposition:
  **promote** (fold its claim into a workspace skill, an `AGENTS.md` Workspace Rules
  line, a spec, a decision or a domain thing; populate `promoted_to`; link the target
  back `derived-from` — `session-memory.md` → Where A Promotion Lands), **dismiss** (considered, set aside), **consolidate** (fold a
  genuine duplicate into a survivor), **link** it from live work (it has a real active
  dependant), or **mark `disposition: keep-active`** with a one-line `disposition_reason`
  (a standing razor or parked insight, deliberately kept).
- *"insight marked keep-active but has no `disposition_reason`"* — add the reason or
  re-disposition.
- *"open conflict with no inbound edge from a live thing"* or *"open conflict untouched
  for N days"* — force a disposition: **rule** (`resolution: superseded | both-valid |
  dismissed`, `status: resolved`, `resolved_by` where one position survived; update
  both parties), **link** it from the work that will resolve it (an inbound edge keeps
  it in circulation — it returns next session — but does not rule on it, which is why
  the age finding fires through the edge), or **hold** it with `disposition:
  keep-active` + a `disposition_reason` naming what would resolve it (the
  retrospective's conditions-met pass re-reads that reason).
- *"conflict marked keep-active but has no `disposition_reason`"* — add the reason or
  rule on it.
- **Reconciliation cues** — the session-start digest's line, or `mdllm cues <domain>`
  (`change-reconciliation.md` → The Cue Persists). For each: **answer** it if this
  session can (`verdict: inflection | not-inflection` + `verdict_reason`,
  `status: answered`; an inflection runs the four beats and seals them with a
  `reconcile:` commit) — and where a decision already on the record covers the
  change, answer **by citation**: pin it in `informed_by` and say so, since one
  ruling answers many cues (the framework agent holds standing authority for
  this; `framework-agent-closes-settled-cues-2026-09-13`); or **leave it open** — the
  digest re-lists it next session. Nothing is left to raise here: the commit gate is the
  single point a cue is made (`cue-at-creation-2026-12-12`). An unattended session files
  the cues the gate raised and never answers: the verdict is the operator's receipt.

- **Fired triggers** — act on it, re-date its condition, or disarm it. **Work** —
  start, unblock or pause it, or hold it saying what it waits on. **Workflows** —
  write the emerged one or bind the definition that already describes it
  (`mdllm workflows`).

This is a **forcing function, not a corpus sweep**: the floor already lists exactly the
items that need a decision, oldest first and never more than the close owes, so none
can quietly go dark and no close meets a wall. The deeper
period-scoped work (composition/consolidation, the full conflict scan and whole-set
triage, schema scans) stays the retrospective's.

### 4. Check For Contradictions

Scan for contradictions introduced this session:
- Did any new insight or modification assert something that conflicts with an existing thing?
- Do any two things now in view hold incompatible positions?

For each contradiction found:
- **If resolvable in-session** (one position clearly supersedes): update relevant things, declare `relation: supersedes`, mark old position deprecated if appropriate.
- **If not resolvable**: create a `type: conflict` thing in `things/conflicts/`, add `relation: contradicts` to both parties — an open conflict is an open loop, surfaced by orient.

Be conservative — only flag genuine semantic contradictions, not differences in emphasis or scope.

### 5. Update The Open Loops (Forward State Is Things, Not A Brief)

Forward state lives in the **thing graph**, not a hand-maintained brief
(`continuity.md` is retired — `orient-and-reconciliation-are-the-corpus-two-sides`).
The session-start orientation generates the forward view from it (`mdllm
session-start` → "Open loops"). So at session end:
- **New forward intent this session** → create or update an open-loop thing (a
  `plan` or domain work thing) at a non-terminal status. A loop worth carrying is a
  thing, so it is tracked, surfaced by orient, and *retired by status* when done.
- **Resolved this session** → move the relevant thing to a terminal status so orient
  stops surfacing it.
- **New contradictions** → the `conflict` things from step 4 are open loops already;
  step 3 is what rules on them in the sessions that follow.

Do **not** maintain a continuity brief, list insight IDs, or write a backward
"decisions made" log — insight liveness is graph-keyed (step 3) and history lives in
the commit stream.

### 6. Commit

Commit all new insight things, conflict things, and updated open-loop things
following `git-workflow.md` conventions — including a `session-end:` commit, which is
the delimiter `mdllm worklog` groups sessions on. **Write a rich commit message:** the
commit *is* the backward record now — there is no WORKLOG file to regenerate (retired
in v3.17; `mdllm worklog` prints an on-demand view of the commit stream when you want
it). History lives in git and nowhere else.

### 7. Report Publication Debt

The commit made the session's state real on this machine; publication makes it real
to the estate. Where the repo explicitly declares literal `git.autopush: true`,
publication normally already happened at each commit. Otherwise debt is expected
until a human-authorized push. This step reports the distinction; it grants no send
authority:

Run `python {framework_root}/tools/mdllm.py estate-sync . --status` (no network —
cached refs) and surface every line. Any `ahead +n (unpushed)` is something to
**route, not resolve**:
- an offline session → the debt clears at the next connected commit;
- a rejected push → divergence on the push side; surface it to the operator, never
  resolve by force;
- a repo with false, absent, or malformed autopush policy → no automatic send was
  authorized; holding work is correct until the operator chooses a push or adds
  literal true.

Never infer push authority from silence (git-workflow.md → The Outbound Rules;
`autopush-requires-explicit-authority`).

## Extraction Heuristic

**Preserve if:**
- It's a held view that will influence future decisions
- It's an unresolved tension that needs to return
- It was surprising or contradicted a prior assumption
- It's a hypothesis agreed on but not yet tested
- It's a question that blocks progress on something

**Do not preserve if:**
- It's a routine status update or procedural confirmation
- It's a decision already captured in a thing
- It's context that won't affect anything in the future
- It was raised and fully resolved in the same session
