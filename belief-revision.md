---
id: belief-revision-specification
type: specification
status: stable
version: 1.6
created: 2026-05-27
linked_things:
  - id: thing-specification
    relation: extends
  - id: validate-thing-specification
    relation: complements
  - id: session-memory-specification
    relation: complements
  - id: orchestration-specification
    relation: complements
  - id: derived-index-specification
    relation: complements
  - id: divergence-is-an-unrouted-decision
    relation: implements
  - id: llm-driven-systems-manifesto
    relation: implements
---

# Belief Revision

## What This Specifies

As a domain matures, it accumulates things — specs, insights, decisions, plans — that may begin to conflict with each other. A new insight contradicts an earlier spec. Two approaches to the same problem point in opposite directions. A principle, held firmly in one session, gets challenged by evidence in a later one.

Without a formal mechanism to surface and hold these contradictions, they accumulate silently. The domain ends up holding two conflicting positions simultaneously, and the agent — lacking explicit guidance — synthesises a plausible but wrong answer from both.

This specification defines:
- `type: conflict` — a first-class thing for documented contradictions between two other things
- Two new relation types: `supersedes` and `contradicts`
- The three resolution outcomes and what each means
- How conflicts are detected, created, and resolved

---

## `type: conflict`

A conflict is a clash between two perspectives, positions, or pieces of content in the domain. It is not a sub-state of an insight. It is not a failed spec. It is its own thing — the documented fact that two things in the domain do not agree, and that this disagreement has not yet been resolved.

A conflict may or may not resolve. Holding a contradiction in explicit tension is a valid, meaningful state. The framework should make "we don't know which of these is right yet" first-class — not a gap to be papered over.

### Structure

```yaml
---
id: [descriptive-conflict-id]
type: conflict
status: open|resolved
created: [ISO-date]
session: [YYYY-MM-DD]
parties:
  - [thing-id-a]
  - [thing-id-b]
resolution: superseded|both-valid|dismissed    # populate when resolved
resolved_by: [thing-id]                        # the surviving position, if superseded
confidence: low|medium
origin: stated|inferred
linked_things:
  - id: [thing-id-a]
    relation: contradicts
  - id: [thing-id-b]
    relation: contradicts
---

# [Conflict Title — name the tension, not the things]

## The Clash
[One clear paragraph: what do these two things disagree about? State the contradiction plainly.]

## Position A — [thing-id-a]
[One paragraph: what does thing A assert? Quote or paraphrase directly.]

## Position B — [thing-id-b]
[One paragraph: what does thing B assert? Quote or paraphrase directly.]

## The Resolution Question
[What needs to be known, decided, or experienced to resolve this?
What kind of answer would close it?]

## Resolution
[Populated when status changes to resolved. What was decided, and why.]
```

**Notes on fields:**

- `parties` — the IDs of the two things in conflict. Usually two; can be more.
- `resolution` — only populated when `status: resolved`
- `resolved_by` — only populated when `resolution: superseded`; points to the thing whose position survived
- `confidence: low|medium` — conflicts are never `confidence: high`; if you're certain, the conflict is already resolved
- `origin: stated` — a human explicitly identified the contradiction; `origin: inferred` — the agent detected it during a session

**Location:** `things/conflicts/` within the domain.

---

## New Relation Types

Two new valid values are added to `linked_things.relation`:

### `supersedes`

This thing's content replaces the referenced thing's content. Most often the referenced position was held previously and is now considered incorrect or outdated — replacement by *correction*, which is this spec's concern. The same relation also marks replacement by *consolidation*: a thing whose content, while not wrong, has been absorbed into the referent because the two duplicated a single responsibility (`thing.md` → The Inverse: Composition). The relation is neutral as to which; the distinction is whether a `conflict` was involved.

```yaml
linked_things:
  - id: old-spec-id
    relation: supersedes
    notes: "Replaces the earlier position on X because Y"
```

When a thing declares `supersedes`, the referenced thing should be updated to reflect this — either marked `status: deprecated` or given a corresponding `linked_things` entry pointing back with relation `superseded-by`.

### `contradicts`

This thing is in active unresolved tension with the referenced thing. Both positions exist; neither has won. When `contradicts` is declared, a `type: conflict` thing **must** exist listing both parties. The `contradicts` relation without a conflict thing is a validation error.

```yaml
linked_things:
  - id: conflicting-spec-id
    relation: contradicts
```

---

## The Three Resolution Outcomes

Every conflict resolves — or doesn't — in one of three ways:

### 1. `superseded`
One position replaces the other. The conflict is closed. `resolved_by` points to the surviving thing. The other thing should be marked deprecated or updated with a `superseded-by` link.

**Use when:** New evidence, reasoning, or experience clearly invalidates one position. The old view was not wrong to hold — it was the best available understanding at the time — but the new view is better.

### 2. `both-valid`
Both positions are true, in different contexts or at different levels of abstraction. Neither is wrong. The conflict was a false binary. Both things survive; they may gain context notes explaining when each applies.

**Use when:** The contradiction was apparent rather than real — e.g., "always do X" and "never do X" are both true once you understand they apply to different scenarios.

### 3. `dismissed`
The question is moot, or the contradiction was discovered to be irrelevant. No position wins because the framing was wrong.

**Use when:** The domain moved on, the question no longer matters, or the contradiction was based on a misreading of one of the things.

---

## Conflict Detection

Conflicts can be surfaced in two ways:

### 1. Human-stated
The human identifies the contradiction directly: "X and Y seem to disagree." The agent creates a `type: conflict` thing, links both parties, and adds `relation: contradicts` entries to both things.

### 2. Agent-inferred
At session end (as part of the session-end belief revision step in `session-memory.md`), the agent scans for: did anything created or modified this session assert something that conflicts with an existing thing? If yes, create a conflict thing with `origin: inferred` and `confidence: low`, then surface it to the human for confirmation before committing.

The agent should be conservative with inferred conflicts — only flag genuine semantic contradictions, not differences in emphasis or scope. When uncertain, ask rather than assert.

---

## When To Scan For Conflicts

Human-stated and session-end detection both rely on a contradiction being *noticed* in the course of other work. That leaves a gap: contradictions that already exist in the corpus but that no single session happens to look at. As a domain grows, standing contradictions accumulate silently — exactly the failure this spec exists to prevent. Systematic scanning closes the gap by making conflict detection a scheduled reflexive behaviour, not only a reactive one.

Scanning is implemented by the `detect-conflicts` prompt in **scan mode** (the `retrospective` skill's `references/detect-conflicts.md`). It runs at two cadences, chosen so the cost is proportional to the value:

### Event-triggered — when claims gain authority (`on-status-change`)

When a `type: specification` thing moves to `status: stable`, or a `type: insight` is promoted, its assertions stop being provisional and start being load-bearing. That transition is the right moment to check them against what the domain already holds. The scan is scoped to *that thing and its immediate `linked_things` neighbours* — a small Level 2 load (~3–6k tokens), affordable on every such transition.

### Periodic — full sweep at retrospective

A retrospective is the natural place for the expensive, complete check: walk every relationship edge in the domain and test connected things for contradiction. This is where standing conflicts that no event surfaced finally get caught. To keep a full sweep affordable, the scan walks a `relationships` derived index (`things/_index/relationships.md`) where one exists — the edge list — loading full Level 2 context only for the endpoints of suspect edges, rather than loading the whole domain. Without an index, the full sweep falls back to a Level 2 load of all things, which is why it is reserved for retrospective cadence rather than run every session. See `derived-index.md`.

Whatever surfaces a conflict — human, session-end, or scan — the resolution machinery is identical: create a `type: conflict` thing, link both parties with `relation: contradicts`, surface for confirmation, and resolve into one of the three outcomes.

---

## Conflict Lifecycle

```
Detected (open)
    ↓
Held in tension — surfaces as an open loop (orient reads open conflicts)
    ↓
Read until ruled — the session-end brake (orphaned / aged) and the retrospective
triage force a disposition: rule, link from resolving work, or hold with a reason; since 2026-10-05 `mdllm reckon` names each open conflict's candidate first — resolvable mechanically when one party is superseded or every party is closed out, the agent's to rule or hold when nothing live links it, the operator's when it is still in circulation (`session-memory.md` → The Reckoning)
    ↓
Resolution reached (in-session or across sessions)
    ↓
Resolved — outcome declared (superseded / both-valid / dismissed)
    ↓
Referenced things updated accordingly
    ↓
Conflict thing status: resolved (kept as audit trail)
```

Resolved conflict things are **never deleted by hand**. They are part of the domain's intellectual history — the record of what was contested and how it was settled. Once resolved, a conflict is a finished thing like any other: when nothing live references it, the archive removes its file from the tree and git keeps it at the commit its register row pins (`thing.md` → Archiving). History is read from git (`git show <archived_from>:<path>`); a reference to it from a finished thing reads as Info. Two holds keep it in the tree: a live thing still citing it, and a party that still carries a `contradicts` link to the other — validate requires that conflict to exist, so the archive leaves it until the parties' edges are settled.

---

## Who Reads An Open Conflict

Creation has three entry points — a human stating the clash, the session-end
check, the retrospective's full-edge scan — and until v1.3 disposition had none.
`mdllm session-start` listed every open conflict, and a list that re-prints
unchanged each session is exactly what an operator learns to scroll past
(`a-check-that-always-fires-teaches-the-operator-to-ignore-it`). The
framework's higher-stakes object had the weaker lifecycle: insights were
captured *and* pruned at session cadence and triaged again at period cadence;
conflicts were captured at both cadences and ruled on at neither (external
review, 2026-09-08 — `review-external-conflict-lifecycle-2026-09-08`).

An open conflict is therefore read at the same two cadences an insight is, by
the same two rituals, on the same marker:

- **The session-end brake** (`session-memory.md` → Step 3, the close). The
  floor lists the conflicts that need a decision — `open` with no inbound edge
  from a live thing (*orphaned*), or untouched in the commit stream for 30+
  days (*aged*) — and `mdllm reckon --close` queues them oldest first with the
  rest of the backlog: one still in circulation is the operator's, in the
  close's one native prompt; the others are the agent's. Each the close owes
  gets a decision: **rule** (`superseded` / `both-valid` / `dismissed` →
  `status: resolved`, both parties updated), **link** it from the work that
  will resolve it, or **hold** it deliberately (`--keep`: `disposition:
  keep-active`, a `disposition_reason` naming what would resolve it, and the
  date to look again). A hold without a reason is nudged, as for insights.
- **The retrospective triage** (`retrospective.md` → What A Retrospective
  Produces, item 3). The whole open set, not only what the floor aged: every
  open conflict gets a disposition once per period, and the conditions-met pass
  (scan 6) re-reads every held conflict's stated reason and rules on the ones
  that have come true.

An inbound edge keeps a conflict *in circulation* — it returns next session. It
does not *rule* on it; only a disposition does. The two are different acts, and
the age check fires through a live edge precisely because the first had been
quietly standing in for the second (`circulation-is-not-disposition`).

## Reasoning While A Conflict Is Open

A conflict held in tension is a valid state — but it must be a *defined* one,
or the consumer's behaviour in the gap becomes whatever the model felt like,
which is the non-determinism this spec exists to prevent. While a conflict is
`open`, neither party is authoritative on the contested point. The framework
default is **proceed and flag**: reason on the position the conflict's body
marks as the working reading (a *Proposed Resolution*, where one is written) —
otherwise on the older, previously accepted position — and name the conflict
in any output that rests on it (a `decision` pins it through `informed_by`;
prose names its id), so the output is legible as provisional and regenerable
when the conflict resolves. Never synthesise a middle position from the two
parties; never pick silently.

A conflict thing may tighten this for its own contested point — *block: nothing
may rest on either party until ruled* — by saying so in its body, and a domain
may tighten it for a class of things in its AGENTS.md *Workspace Rules* (in a
workspace not yet converted, its specification skill). Where a party
is `origin: external` and unverified, the quarantine rule already blocks
(`provenance.md`): nothing may rest on it until a named human flips `verified`
in a separate commit. A contradiction arriving through the porch is therefore
not yet a conflict at all; it becomes one only once the import is trusted, and
from that moment it is read at both cadences above.

---

## Relationship To Other Specs

- **thing.md** — `conflict` joins `insight` and `continuity-brief` as a framework-reserved type. `supersedes` and `contradicts` are added as valid `linked_things.relation` values.
- **validate.thing.md** — A `relation: contradicts` without a corresponding conflict thing is a validation error. Open conflicts untouched in the commit stream for 30+ days are surfaced as Info (`conflict_age_findings` — promised here from v1.0, implemented 2026-09-08), as are open conflicts with no inbound edge from a live thing; `disposition: keep-active` with a `disposition_reason` exempts a conflict from both, and a hold without a reason is nudged.
- **session-memory.md** — The session-end ritual includes a belief revision step: scan for new contradictions, create conflict things where found — and its brake (Step 3, the close) rules on the open conflicts the floor flags, oldest first, as many as the close owes.
- **retrospective.md** — The period-cadence reader: item 3 of what a retrospective produces triages every open conflict, and the conditions-met pass (scan 6) re-reads the held ones' reasons.
- **orchestration.md** — The `session-end` bound prompts encompass belief revision alongside insight extraction. The `detect-conflicts` prompt (scan mode) is bound to `on-status-change` and `retrospective` for systematic detection.
- **derived-index.md** — The `relationships` derived index makes the full-domain conflict sweep affordable by providing the edge list to walk, so the scan loads full context only for suspect endpoints.
- **`divergence-is-an-unrouted-decision`** — this spec is the **route-2 face** of that primitive: revising the model with recorded rationale, and the valid *holding* state before resolution. Making "we don't know which is right yet" first-class — rather than synthesising a plausible-but-wrong answer from both — is the anti-blur law in practice.
