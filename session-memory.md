---
id: session-memory-specification
type: specification
status: evolving
version: 1.20
created: 2026-05-27
linked_things:
  - id: thing-specification
    relation: extends
  - id: orchestration-specification
    relation: complements
  - id: write-thing-specification
    relation: complements
  - id: git-workflow-specification
    relation: complements
  - id: llm-driven-systems-manifesto
    relation: implements
  - id: belief-revision-specification
    relation: complements
---

# Session Memory

## What This Specifies

This document defines how the framework preserves **generative knowledge** — the ideas, views, hypotheses, and unresolved threads that surface during a session but are not yet ready to become specs, decisions, or domain things.

The framework already handles **resolved knowledge** well: a decision becomes a thing, a spec gets committed, a task gets status-tracked. But generative knowledge — the reasoning behind a decision, competing perspectives, open questions raised but deferred — disappears when a session ends. Without explicit preservation, every session starts cold.

This specification defines two primitives and one deliberate ritual to close
that gap — deliberate meaning *explicitly invoked* at session close, by the
operator or by the agent recognising the session is ending; it is a bound
prompt, never an automatic hook ("the session is ending" is not an
observable, agent-caused event).

---

## The Two Primitives

### `type: insight`

An insight is an emerging idea, held view, working hypothesis, or captured perspective that surfaced during a session and is worth carrying forward.

**What it is:**
- An emerging idea that isn't yet fully formed into a spec or decision
- A held view or position that will influence how future decisions should be made
- A hypothesis that was agreed on but not yet tested or acted on
- A tension that was identified but not resolved
- A question that was raised but not answered in the session

**What it is not:**
- A decision (update the relevant thing directly)
- A specification (create a `type: specification` thing)
- A routine status update or procedural confirmation

**Structure:**

```yaml
---
id: [descriptive-kebab-case-id]
type: insight
status: active|promoted|dismissed
version: 1.0
created: [ISO-date]
session: [YYYY-MM-DD]
source: human|agent|both
confidence: high|medium|low
origin: stated|inferred|synthesised
promoted_to: [thing-id]        # when promoted: thing ids (a skill's id = its folder), optional #section, or AGENTS.md#section
disposition: keep-active       # optional; marks a standing/parked insight deliberately kept live
disposition_reason: [one line] # required when disposition is keep-active — why it stays live with no live dependant
linked_things:
  - id: [related-thing-id]
    relation: informs|challenges|supports
---

# [Insight Title]

## The Insight
[One to three sentences: the actual idea, view, or hypothesis]

## Why It Matters
[Why this is worth carrying forward — what decisions or threads it affects]

## Context
[What triggered this in the session — the question, tension, or observation that surfaced it]
```

**Lifecycle:**

| Status | Meaning |
|--------|---------|
| `active` | Still live — needs to return in a future session |
| `promoted` | Its claim now lives elsewhere — a workspace skill, an `AGENTS.md` *Workspace Rules* line, a spec, a decision or another domain thing — and `promoted_to` names where (Where A Promotion Lands, below). Kept, never deleted |
| `dismissed` | Considered and deliberately set aside — kept for audit trail, never deleted by hand; archived into git once nothing live cites it (`thing.md` → Archiving) |

**Location:** `things/insights/` within the domain.

---

### `type: continuity-brief` — RETIRED (superseded by orient)

The continuity brief — a single per-domain `continuity.md`, updated at session end
and loaded at session start — has been **retired**
(`dissolve-continuity-into-reconciliation`). It conflated the corpus's two sides in
one hand-maintained file, and both halves had better homes
(`orient-and-reconciliation-are-the-corpus-two-sides`):

- Its **backward** content (what was done) was always the **commit stream**'s (the
  WORKLOG was only ever an on-demand view of it, also retired in v3.17).
- Its **forward** content (what's still live) is now the **thing graph**, surfaced by
  the generated **orient** view (`mdllm session-start` → "Open loops": non-terminal
  work things + open conflicts). An open thread worth carrying is a thing, tracked and
  retired by status — not a prose line that never gets pruned.
- Its **live-insight registry** is gone: insight liveness is a graph property (an
  inbound edge from a live thing, or a `disposition: keep-active` marker), not
  brief presence.

The `continuity-brief` type remains reserved-but-**deprecated** so domains mid-
transition validate while they still carry a `continuity.md`; removing the type from
the floor (`thing.md`, `_schema`, the reserved-status machinery) is a tracked
follow-on. New domains should not create one.

---

## The Session-Start Staleness Check

Insights re-enter each session as trusted context — but the domain keeps moving after
they're written. Without a check, a session can reason confidently from an insight
whose factual basis changed three sessions ago.

The check is **scoped, not a sweep**:

1. Take the **live insights** — `active`, with a live inbound edge or a
   `disposition: keep-active` marker (a small, bounded set; liveness is graph-keyed)
2. Identify things modified recently (git provides this for free: commits or diff
   since you were last active, scoped to `things/`)
3. Re-read only the live insights whose subject matter overlaps the changed
   things; surface any that no longer hold rather than silently reasoning from them

Cost: near-zero when nothing relevant changed; a few targeted reads when it did.
The full-corpus contradiction sweep remains a retrospective-cadence behaviour
(`belief-revision.md` → When To Scan For Conflicts) — this check exists precisely
so that gap doesn't leak into every session. Implemented as Step 0 of the
`session-orientation` prompt.

---

## The Session-End Extraction Ritual

This ritual is implemented as the framework's **`end-session` skill** bound to the `session-end` hook point; its reasoning is the skill's `references/session-end-continuity.md` (`templates/skills/end-session/`), and `orchestration.md` → Bindings says how it is invoked.

The prompt is explicitly invoked at session end — either by the user requesting it, or by the agent recognising the session is closing. It is not automatic; it requires a deliberate trigger.

### Step 1: Scan For Insights

First reconstruct the **logical session**, because the dialogue still visible to
the agent is not guaranteed to be the whole session. A harness may compact only
near its context ceiling, at an earlier threshold or cadence, repeatedly, or not
at all during the session. **Compaction changes the available context; it does
not create a session boundary.** The operator's declared start/end and task
continuity define the session.

Use two evidence sources together:

1. **Surviving dialogue** — scan the conversation still present after any
   compactions for uncommitted positions, questions, tensions, and reframings.
2. **The relevant commit range** — inspect `git log` / `mdllm worklog` across the
   logical session for work, decisions, evidence, and intermediate harvests
   already made real. In multi-harness work, attribute those commits to their
   seats; do not treat another agent's intermediate `session-end:` delimiter as
   the end of the operator's larger session.

Then review the reconstructed session for:
- Non-obvious positions taken by either party
- Hypotheses that were agreed on but not acted on
- Questions raised but not answered
- Tensions identified but not resolved
- Reframings that changed how something is understood

Apply the **preservation test**: *Would a fresh agent starting this domain cold benefit from knowing this?* If yes, preserve. If routine, procedural, or already captured in a thing, skip.

Report already-captured learning honestly. If the commit range contains the
session's insights and the surviving dialogue adds none, say **"no additional
insight"**, never "no insight." Neither source substitutes for the other:
context alone can be lossy after compaction; git cannot contain an idea that was
discussed but never written.

### Step 2: Create Insight Things

For each insight worth preserving, create a `type: insight` thing in `things/insights/`.

If what you are writing down is a procedure — steps the next session should
follow for a kind of task — capture it as an insight first all the same: the
insight keeps the *why*, and one session is thin evidence for changing a
skill. Promote it in the close (Step 3) or at a retrospective once it has held,
or at once when the session already proved it — the operator asked for the
change, or the same lesson was captured before. Where it lands and how it is
recorded: Insight Lifecycle Management → Where A Promotion Lands.

### Step 3: The Close — Reckon What The Workspace Carries (the brake)

Steps 2 and 4 grow the insight and conflict populations every session; this step
prunes them, so the two stay in balance — capture is paired with reckoning, and
neither population can outrun the rate it is triaged. This is the session-cadence
counterpart to the retrospective's deeper triage beats (`Insight Lifecycle Management`
below; `retrospective.md` → What A Retrospective Produces, items 2 and 3).

Run `mdllm reckon . --close --apply`. The floor applies the mechanical band — a
status a field or a git fact already derives — and prints what this close owes, in
one queue, never a wall (*The Reckoning* → The Close, below):
- **The residue**, oldest first, at most four: the operator's. Put them in one
  native choice prompt, one question each, the concrete rulings as options and
  *not now* among them. *Not now* is an answer: record it as a hold, in their words.
- **The settled items**: workflow items, open cues and fired triggers first, then
  the longest-waiting. Decide each by citing the record:
  - *insight* — **promote** (`promoted_to`; Where A Promotion Lands), **dismiss**, **consolidate** a genuine
    duplicate into a survivor, **link** it from live work, or **hold** it;
  - *conflict* — **rule** (`resolution: superseded | both-valid | dismissed`,
    `status: resolved`, both parties updated), **link** it from the work that will
    resolve it, or **hold** it naming what would resolve it. An inbound edge keeps a
    conflict in circulation; it does not rule on it (`belief-revision.md` → Who Reads
    An Open Conflict);
  - *cue* — walk it, or answer **by citation** where a recorded decision covers the
    change (`informed_by` pins it; one ruling answers many cues);
  - *fired trigger* — act, re-date its condition, or disarm it;
  - *work* — start, unblock or pause, or hold it saying what it waits on;
  - *workflow* — write or bind it (`mdllm workflows`; `workflow-state.md` → Workflows
    Emerge From Use).

  A hold is one move: `mdllm reckon . --keep <id> --reason "…"` writes
  `disposition: keep-active` (insight, conflict), the reason, and the next look —
  one interval out, or `--until YYYY-MM-DD`.
- **File** the cues the commit gate raised this session: walk each, or leave it
  open with its checklist — the gate is the single point a cue is made
  (`cue-at-creation-2026-12-12`), so there is nothing left for the close to raise.

The git `commit-msg` hook refuses a `session-end:` commit until the close is
met (`mdllm cues --message`, since 2026-12-02 — for every hand, with no harness
settings; a harness that projects the commit gate refuses it earlier, reading
the subject off the command line). A close the floor cannot read refuses too:
the gate fails closed (`the-gate-is-git-the-harness-is-convenience-2026-12-02`).
The git hook's refusal follows the repository's git gate
(`options: {git_gate: report|block}`, `orchestration.md` → `pre-commit:gate`):
undeclared, every repository blocks; a repository declaring `report` prints
what it would refuse as a marked report-only line and lets the commit through.
Met means: the mechanical band applied, and ten decisions recorded
today while a backlog stands, or the band emptied. `validate`'s disposition Info
findings name the same items; the close orders them. An unattended session applies
the mechanical band and drafts the rest; it never answers.

This is a forcing function, not a corpus sweep: the deeper composition/consolidation,
the full conflict scan and whole-set triage, and the schema scans stay the
retrospective's (`retrospective.md`).

### Step 4: Belief Revision — Check For Contradictions

Before closing out, scan for contradictions introduced this session:

- Did any new insight or modification assert something that conflicts with an existing thing?
- Do any two things now in view hold incompatible positions?

For each contradiction found:
1. If it can be resolved in-session (one position clearly supersedes the other): update the relevant things, declare `relation: supersedes` / `relation: superseded-by`, and mark the old position deprecated if appropriate.
2. If it cannot be resolved in-session: create a `type: conflict` thing in `things/conflicts/`, add `relation: contradicts` to both parties' `linked_things`. The open conflict *is* the open loop — orient surfaces it (`mdllm session-start` → "Open loops"); no separate brief entry is needed.

Be conservative — only flag genuine semantic contradictions, not differences in emphasis or scope. When uncertain, surface for human confirmation rather than silently creating a conflict thing. Full spec: `belief-revision.md`.

### Step 5: Manage Open-Loop Things

There is no brief to update — forward state lives in the thing graph, and the
generated **orient** view (`mdllm session-start` → "Open loops") reads it. So instead
of editing a singleton, reconcile the graph:
- New forward intent from this session → create or update a `plan` or work thing.
- Work that resolved this session → move it to a terminal status, so orient stops
  surfacing it.
- Open conflicts (from Step 4) are already open loops — orient surfaces them, and
  Step 3 rules on them in the sessions that follow; nothing else to record.
- Insight liveness is graph-keyed, not brief-keyed: an `active` insight stays in
  circulation via an inbound edge from a live thing (or a `disposition: keep-active`
  marker), per *Insight Lifecycle Management* below — not by being listed anywhere.

### Step 6: Commit

Commit all new insight things, new conflict things, and the open-loop updates with a
rich `session-end:` message following `git-workflow.md` conventions. The commit **is**
the backward record — there is no `continuity.md` or `WORKLOG.md` to update; `mdllm
worklog` prints an on-demand, uncommitted view of the commit stream when wanted.

### Step 7: Report Publication Debt

Run `mdllm estate-sync . --status` and surface the result. Where a repo
declares literal `git.autopush: true`, every `ahead +n (unpushed)` line is an
anomaly — an offline session or a rejected push owed a routing decision. Where
it does not (false, absent, malformed — autopush is fail-closed,
`autopush-requires-explicit-authority`), the line is expected publication debt
awaiting the operator's deliberate push. *(This paragraph said "under autopush
(the default)" for a month after the default was withdrawn — caught by a cold
full-corpus read, 2026-09-24.)* Route each line; never resolve a rejection by force,
and never push an opted-out repo yourself (`git-workflow.md` → The Outbound
Rules). This step reads git, not the session — it runs even when nothing was
harvested. *(A review-loop finding: every other session-end surface — the
git-workflow kernel, orchestration's hook 4, the bound prompt's declared
outputs, the command template — carried this step while the owning spec's
ritual stopped one step early.)*

---

## Capture Without Session End

The ritual above is the richer route and nothing depends on it: it ran on at
most 9 of 42 working days. So the scheduled run captures too
(the-learning-loop step 4). Every seven days, for the framework root and each
repository in its scope, `mdllm proposals --capture` reads the commits, the
operator's own messages from the session transcripts, the insights already
written and the newest look-back's verdicts, and one headless session drafts
at most three **proposals**. None is a good answer.

A proposal is a pain in plain words, its evidence, and one suggested change.
It starts from what the operator had to say again, before what an agent
concluded; a written rule that had to be repeated is a repeat, because the
words did not hold it.

**A lesson goes as high as it can, and the words it replaces are deleted.**
The change is tried in this order: `design` (the mistake cannot be made),
`check` (a kept test refuses it), then words: `skill`, `agents`, `spec`.
Beside them stand `fix` and `watch`. One below `design` says why it is not
higher, or is refused. It quotes the words that would go, and each quote must
be in its committed file exactly once. One still waiting is replaced when it
comes back higher on the ladder; otherwise it only gains evidence.

A match with a known insight is evidence for that insight, never a
second one. The floor computes how many days the evidence spans and on how
many separate days it came up, from the dates of the commits, sessions and
insight files cited; what was seen on one day only waits until it is seen
again.

**A proposal is not an insight.** It waits in the clone's local dispatch
folder, not in the tree, because it is unruled and drawn partly from private
transcripts. It enters the record only as the change the operator agrees to.

**The operator rules on every one, for now**
(`the-operator-rules-on-every-proposal-for-now-2026-12-22`). An attended
session start carries one question, strongest first, until it is ruled. The
agent answers the operator's own request first, then asks through the
harness's choice prompt, and records the answer in the operator's words:
`mdllm proposals . --rule <id> --as <ruling> --words "…"`.

| Ruling | Effect |
|---|---|
| `do-it` | the live session makes the change through the normal gates, which the ruling prints, step by step. It is made when a commit names the proposal (a `session-end:` commit does not count), the quoted words are gone and, for a check, `checks/<id>/check.py` is there; until then session start says what is missing. If it comes up again after the ruling, it is asked again as a new proposal that names this one |
| `change-it` | the same, as the operator put it; words they kept do not hold it open |
| `not-now` | it returns after 14 days, or on `--until` |
| `drop-it` | final: neither the id nor half the same evidence is proposed again |

An unattended session is shown no question, and the command refuses its
ruling. Asking is the agent's to do: a hook can put the line in front of it
and cannot open a prompt, so the line counts the session starts that carried
it unruled. `--tally` prints agreed, changed and dropped by the exact model
that proposed, which is the evidence for automating or not, then where the
agreed ones landed and how many words were deleted.

---

## Insight Lifecycle Management

The lifecycle table above defines the *states* (`active` / `promoted` / `dismissed`); this section defines how an insight *moves* between them, because states without a driver silently accumulate. An insight is a thing, so its management is the thing-level cohesion discipline applied — not a mechanism special to insights.

**Promotion and dismissal are driven, not incidental.** Left alone, an `active` insight is never reckoned with. The driver is twofold: the **retrospective**'s insight-triage beat at period cadence (`retrospective.md` → What A Retrospective Produces), and the **end-session** disposition pass at session cadence (so per-session capture does not outrun retirement). Each walks the standing backlog and forces each `active` insight to a disposition — promote (populate `promoted_to`), dismiss, consolidate, or keep-active-with-a-stated-reason. Promotion is also a belief-revision trigger: a promoted insight's assertions stop being provisional, so they are scanned against their neighbours (`belief-revision.md`).

**An active insight must stay in circulation, and circulation is a graph property.** "Live" is defined by **an inbound edge from a non-terminal thing** — something still in play points back to the insight. An `active` insight that nothing live points to is *orphaned*: it returns to no future session and is invisible to the session-start staleness check. The floor surfaces this as a `validate` Info finding ("active insight with no inbound edge from a live thing", the twin of the open-conflict check); triage is where it is reckoned with — linked from live work, or moved to a terminal status. An insight with only **outbound** edges has discharged itself into the things it informed — that is a promotion signal, not a defect (see the worked case: `agents-drop-mechanical-birth-steps-not-semantic-ones` → `orchestration.md`). This replaces the prior "presence in `continuity.md`" definition: file-presence liveness was brittle — a backward-log cleanup could orphan a standing insight — and is being dissolved (`dissolve-continuity-into-reconciliation`).

**The keep-active marker.** Some insights are genuinely live with no active dependant — *standing razors* the framework reasons by, and *parked* insights awaiting a trigger. These are kept live not by a prose mention but by a stated disposition the floor reads: `disposition: keep-active` + a one-line `disposition_reason`. The orphan check honours it (the insight is no longer flagged); a `keep-active` with no reason is itself nudged, because the reason is the reckoning. This is the deliberate counterpart to letting an insight go terminal — "I have considered this and it stays live, and here is why" — and it is what stops the orphan check from nagging about insights that have already been triaged.

**The conflict twin.** Everything above holds for an `open` conflict with one change of verb: the disposition is a *ruling* (`belief-revision.md`'s three outcomes) rather than a promotion. The same inbound-edge test defines circulation, the same `disposition: keep-active` + `disposition_reason` marks a deliberate hold, the same two rituals read it — and one further reader exists because circulation had been standing in for disposition: an open conflict untouched in the commit stream for 30+ days is surfaced as Info whether or not something live points at it (`circulation-is-not-disposition`). Full mechanics: `belief-revision.md` → Who Reads An Open Conflict.

**Consolidation is composition, not a bespoke merge.** As a domain accumulates, several insights commonly fragment a single idea — they are one responsibility wearing several files. Consolidate them per `thing.md` → The Inverse: Composition: fold into the cohesive survivor, redirect inbound links, and tombstone the rest as `dismissed` with `superseded-by` pointing at the survivor. Mechanical candidate detection — insights sharing two or more `linked_things` targets — runs at retrospective cadence; the merge judgement is the agent's, applied conservatively (relate, don't merge). This is *not* contradiction resolution: insights that genuinely disagree are a `conflict` (`belief-revision.md`), not folded together.

### Where A Promotion Lands

Promotion is the move an insight makes when its claim stops being a held view
and becomes something the workspace *does*. Where it goes depends on what kind
of claim it is, and the first question is whether it is a procedure.

**Spotting a procedure in disguise.** An insight is a procedure when its body
mostly tells the reader what to do: a section headed *How to apply*, *The
rule*, *The check* or *What to do with it*; numbered steps; imperatives
("before deleting, enumerate the consumers"); a test to run before trusting a
result. About three in ten insights across the estate carried such a section
on 2026-12-16; most of the rest are razors — ways of seeing with nothing to
execute — and stay insights or land in a spec. A one-sentence rule under a
long argument is a razor with a rule attached: promote the rule, not the
argument.

**The four places it can land.**

| The claim is… | It lands in… | `promoted_to` names |
|---|---|---|
| a procedure for one kind of task | a **workspace skill** — extend the skill that already does that task, or write a small new one (`skills/<name>/SKILL.md`, `domain-specification-guide.md`) | the skill's id, optionally `#section` |
| a rule that must hold on every read or write | a line in `AGENTS.md`'s **Workspace Rules** — contract, not a skill (a skill is chosen by description and may not load) | `AGENTS.md#workspace-rules` |
| a change to how the domain is defined or reasons | the **specification**, `_schema.yaml`'s owning thing, or a **decision** | that thing's id |
| a fact about the domain's subject | the **domain thing** it is about | that thing's id |

Extend before you add. A lesson about a task the workspace already has a
skill for goes into that skill as a step, a check or a failure mode; a new
skill is for a task none of them covers, and is small. When one lesson
sharpens *when* a skill should be used, the edit is to its `description`. In
the framework root, whose only skills are the framework's own
(`templates/skills/`, `the-framework-ships-skills-for-its-own-operations-2026-12-17`), the targets are the specifications, decisions,
the templates — those skills included, named by path, as `AGENTS.md` is — and
the examples.

**Recording it — both ways, in one change.**

1. Fold the claim into its target, in the target's own words — a skill step
   is an instruction, not a pasted insight.
2. On the insight: `status: promoted` and `promoted_to` naming the target
   (`thing.md` → promoted_to for the forms). Keep the body: it carries the
   *why* the target's terse instruction does not.
3. On the target, when it is a thing (a skill included): a `linked_things`
   entry to the insight with `relation: derived-from`. This is the half that
   was missing when three workspaces harvested ten to thirty insights each
   into skills in August 2026 and the trail had to be rebuilt by hand; a skill
   that names none of the insights it absorbed makes the promotion invisible
   to the reckoning, the walk and the next reader. An `AGENTS.md` line has no
   frontmatter to carry the link, so the insight's `promoted_to` is the whole
   trail.
4. Commit. A skill, the entry file and a spec are definition surfaces, so the
   commit gate owes a walk of their dependants (`change-reconciliation.md` →
   The Walk Runs On Detection); the insight's status move is a disposition and
   owes none.

**The insight is kept, not deleted.** `promoted` is terminal, so the insight
leaves circulation, but the file stays: a live skill citing it holds it in the
tree, and when nothing live cites it any more, archiving moves it into git,
never a hand deletion (`thing.md` → Archiving). The floor warns on a promoted
insight with no `promoted_to`, or one whose target is gone — a skill retired,
an `AGENTS.md` section renamed (`validate`; `thing.md` → promoted_to). When a
target is dissolved, re-point `promoted_to` at where the claim went.

---

## The Reckoning

The brake above is where capture and reckoning stay in balance — and until
2026-10-05 it ran only at the end of a session, where it is the step most
economised, or at a retrospective cadence that had not run in six weeks. The
estate read of that day found the intake side of the loop mechanised and the
release side missing: 307 active insights against 34 ever promoted across the
workspaces, 44 open conflicts aged to 78 days, fired triggers queued as
backlog (`circulation-is-not-disposition`). The operator ruled the release
half (`the-reckoning-is-the-digestion-beat-2026-10-05`), with the split the
walk uses: the floor detects and assembles, the agent decides within bounds,
the operator rules on the residue, at a boundary the harness owns.

**Nothing enters without its exit.** Every attention item has an exit rule
the floor can evaluate — a default per kind, overridable per thing with
`settles_when: YYYY-MM-DD`, the date after which its default disposition is
proposed:

| Kind | Default exit |
|---|---|
| `insight` (active) | promotable the moment every `promoted_to` entry resolves — a thing that exists (a skill included), or an `AGENTS.md` heading that is there; dismiss-or-consolidate candidate after 60 days with nothing live citing it; promote-or-say-why candidate after 120 days cited and never promoted; a `keep-active` hold whose next look has come has its stated condition read — met, dispose; not, re-date |
| `conflict` (open) | resolvable the moment one party is superseded (the other survives) or every party is closed out (dismissed); rule-link-or-hold after 30 days untouched with nothing live linking it; **a ruling for the operator when still in circulation**; a hold whose next look has come has what-would-resolve-it read |
| `cue` (open) | answer by citation, or walk — always listed |
| fired trigger | disarm the moment its action text already answers its condition; otherwise act, re-date or disarm, with the thing's movement since the condition as evidence |
| imported mirror | re-pin when stale, retire when withdrawn, **re-read when diverged in meaning (the operator's)**; unreachable is not reckoned; a mirrored insight or conflict is its source workspace's to reckon |
| workflow (`workflow-state.md` → Workflows Emerge From Use) | a path the record supports and no definition binds: the agent writes it (`mdllm workflows --emergent --draft`), or binds the unbound definition that already describes it — carrier and map only; a departure from an inferred workflow: the agent revises it or names the slip; **a departure from an authored workflow: the operator's**; an inferred workflow nothing has moved through for 60 days dissolves (mechanical) |
| non-terminal work | complete the moment every box is ticked; start, unblock or pause after 21 days untouched, saying what it waits on; past its own `settles_when`, looked at again — continue or re-date; **cancel or re-parent when its parent is cancelled, and any cancelling — the operator's** |

**The floor reckons.** `mdllm reckon` names every item's candidate with its
evidence in three bands. *Mechanical*: derivable from a field or a git fact —
the floor may apply it (`--apply`). *Settled*: the agent decides by reading
the record and says why, as it answers a cue by citation. *Residue*: the
operator, through the harness's own prompt. A clean reckoning is an empty
residue: green is reachable, which is what keeps the line read
(`a-check-that-always-fires-teaches-the-operator-to-ignore-it`). The floor
proposes and applies only the derivable; it never marks a verdict of meaning —
dismissing an insight live work still cites, choosing a side, cancelling work.

**A hold carries its next look.** A held item leaves the band until its
`settles_when` date, or — with none — until one interval after it was last
changed; a hold made today is not asked again tomorrow. Without that, the
first use by hand (2026-10-08) showed the band never drains: two insights held
at one session end were back in the next morning's list. `mdllm reckon --keep`
writes the hold and its date in one move.

**The close: two actors, no new ritual** (the-reckoning Phase 3, shape agreed
with the operator 2026-10-08). `mdllm reckon --close` is what a session end
owes. The mechanical band, every close. Then the backlog, chased rather than
cleared: ten decisions a day while one stands, or the band emptied — so a
workspace's first close is ten decisions, never its whole history (the first
live read found one workspace carrying 49 fired triggers and 67 other items).
One queue, oldest first: the residue leads, at most four of it, so the
operator meets one native prompt per close; then the time-bound kinds — a
workflow the work keeps travelling, an open cue, a fired trigger; then the
longest-waiting of the rest. A decision is any disposition moved today,
committed since midnight or in the delta in hand. *Attended*, the git
`commit-msg` hook (and, earlier, the harness's commit gate) refuses a
`session-end:` commit until the close is met, where the git gate blocks, and
reports it elsewhere (`orchestration.md` → `pre-commit:gate`). *Unattended*, the dispatcher's tick
applies the mechanical band, drafts a decision for each owed item under
`## Reckoning` in its digest and files the residue as seat items; the next
attended close adopts what still holds, by citation. Retrospective scans 5
and 6 are reads of the same command.

**Let go is asked at session start** (2026-12-05, on the operator's
approval; `closed-loop-operating-state` records why). The session-start
digest carries a *Let go?* list, not just a count. It names the mechanical
and settled candidates by id with a few-word reason: the mechanical ones
first, then the longest-waiting. It shows eight, then "and M more —
`mdllm reckon .`". The residue is counted, not listed. The live agent reads
each candidate against the record and puts one plain question to the
operator: "these were found finished — OK to let them go?" (`/orient` carries
the step). A yes is recorded as its disposition and closed with `--close`;
a no or a not-yet becomes a hold with `--keep`. Earlier, let-go waited on the
unattended run's drafts, and that run needed a sign-in nobody was present to
renew. Now it needs no unattended identity, works in every harness and every
workspace, and the dispatcher's drafts are adopted when they exist but are
not required.

**The close archives what it finished** (archive-into-git, ruled
2026-12-10). The mechanical band carries one more item: the finished things
in `things/` that no live thing references. `--apply` removes them, stages
their register rows and the rebuilt indexes, and names the commit —
`archive:` first, alone, then the rest as `reckon:`. It is part of the band,
not a decision: it adds nothing to the ten a day. A thing finished in the
delta in hand — or whose last live referrer settled there — waits for the
next close, because the archive pins `HEAD` and a `session-end:` commit must
never be refused for an archive its own disposition made possible. The rate
counts an archive as a disposal (`disposed N (M archived)`), and the
session-start digest names what was archived since its baseline, so the
outflow stays loud without the dangling-reference Error it used to make
(`thing.md` → Archiving).

**A disposition is not a walk.** A change that only records a disposition — a
status the reckoning moved, a hold and its reason, a look-again date, a
trigger re-dated, the version bumped alongside — moves no claim anything
reasons from, so neither the commit gate nor the cue listing owes a walk for
it. Withdrawing a claim (dismissed, superseded, deprecated, cancelled) still
does: its dependants now reason from something no longer held. Without the
exemption the reckoning would mint the churn the walk's bounds exist to
prevent — every disposition owing a walk of everything that cites it.

**Retention is promotion.** An insight that survives the reckoning is folded
into where its claim belongs — a workspace skill, an `AGENTS.md` rule, a spec or
a decision (Where A Promotion Lands) — with `promoted_to` set and the target
linking back `derived-from`; a skill, the entry file and a spec are definition
surfaces; the walk gate takes it from there (`change-reconciliation.md` → The Walk Runs On
Detection). Intake, reckoning, promotion, walk: the loop closes on primitives
that already exist. Built in phases by `the-reckoning`.

## Extraction Heuristic

**Preserve if:**
- It's a held view that will influence future decisions
- It's an unresolved tension that needs to return
- It was surprising or contradicted a prior assumption
- It's a hypothesis agreed on but not yet tested or acted on
- It's a question that blocks progress on something

**Do not preserve if:**
- It's a routine status update or procedural confirmation
- It's a decision already captured in a thing
- It's context that won't affect anything in the future
- It was raised and fully resolved in the same session

Capture stays lean — preserve only what a cold agent would thank you for. Git history has everything else.

---

## Initialising Session Memory In A Domain

Session memory needs **no special files** — `continuity.md` and `WORKLOG.md` are both
retired (v3.17). A new domain has session memory from its first commit:
- **Backward** (what was done) = the commit stream (`mdllm worklog` views it on demand).
- **Forward** (what's still live) = open-loop things + open conflicts, surfaced by the
  generated orient view (`mdllm session-start`).
- **Insights** = `type: insight` things, kept live by the graph (an inbound edge or a
  `disposition: keep-active` marker).

A domain still carrying a legacy `continuity.md` should dissolve it on refresh — the
same way the framework did (`dissolve-continuity-into-reconciliation`): backward → git,
forward → things, insights → graph.

---

## Relationship To Other Specs

- **thing.md** — `insight` and `continuity-brief` are framework-reserved types defined here. All other type mechanics (frontmatter, linking, triggers) are inherited from `thing.md` — including the cohesion discipline (decompose / compose) that governs insight consolidation (`thing.md` → The Inverse: Composition).
- **orchestration.md** — The `session-end-continuity` prompt is bound to the `session-end` hook point; it closes with a rich `session-end:` commit (the backward record is git — no WORKLOG file). It is an explicitly invoked prompt, not an automatic hook — the user or agent triggers it at session close.
- **write.thing.md** — Creating and updating insight things follows standard write operations. The session-end ritual is an extension of the write workflow.
- **git-workflow.md** — Insight things are committed following standard conventions. The session-end commit is the natural pairing of the `post-write:commit` hard hook.
