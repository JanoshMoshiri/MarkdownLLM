---
id: retrospective-specification
type: specification
status: stable
version: 1.12
created: 2026-05-27
linked_things:
  - id: thing-specification
    relation: extends
  - id: session-memory-specification
    relation: complements
  - id: belief-revision-specification
    relation: complements
  - id: git-workflow-specification
    relation: complements
  - id: derived-index-specification
    relation: complements
  - id: change-reconciliation-specification
    relation: complements
  - id: llm-driven-systems-manifesto
    relation: implements
---

# Retrospective

## What This Specifies

A retrospective is a periodic quality reflection on a domain's reasoning. It is not a session log (that's the commit stream, viewable via `mdllm worklog`), not a list of what's still live (that's the orient view — open-loop things), and not an individual idea (that's an insight).

A retrospective asks a different set of questions: *Is our reasoning in this domain working? Where are we consistently uncertain or wrong? What patterns have we not anticipated? What should change about how we operate?*

It exists because the other primitives — things, insights, conflicts — capture individual knowledge events well but don't naturally surface aggregate patterns. A domain can accumulate many low-confidence insights, many unresolved conflicts, and many stale things without any single session making that pattern visible. The retrospective is the mechanism that steps back and looks at the shape of the domain's knowledge over time.

---

## `type: retrospective`

A retrospective is written periodically — typically monthly, or after a significant domain milestone. It is not written every session. It is written when there is enough accumulated experience to reflect on.

**One per period.** Don't reuse or update old retrospectives — each period gets its own file. Old retrospectives are part of the domain's intellectual history.

### Structure

```yaml
---
id: [domain]-retrospective-[YYYY-MM]
type: retrospective
status: draft|complete
created: [ISO-date]
period_start: [ISO-date]
period_end: [ISO-date]
domain: [domain-id]
linked_things:
  - id: [open-loop-or-insight-id]
    relation: informs
---

# [Domain] Retrospective — [Month Year]

## What We Were Trying To Do
[One paragraph: what were the domain's main objectives during this period?]

## What Worked
[Where did reasoning hold up? What decisions proved sound in retrospect?
What approaches produced good outcomes?]

## What Didn't Work
[Where were we wrong, uncertain, or inconsistent?
What decisions turned out to be poorly reasoned?
What did we have to revisit or reverse?]

## Patterns We Noticed
[Are there recurring themes — types of questions we consistently struggle with?
Types of things that keep going stale? A tendency toward over-confidence in
a particular area? Blind spots that keep appearing?]

## What Should Change
[Concrete adjustments: to how things are structured, to how the domain
operates, to which specs need updating, to which beliefs need revisiting.
These often produce insights or surface latent conflicts for resolution.]

## Open Questions Going Forward
[Questions this retrospective raised that don't yet have answers — candidates
to carry forward as open-loop things (a `plan` or work thing), which the orient
view then surfaces each session.]
```

**Location:** `things/retrospectives/` within the domain.

---

## When To Write One

**Triggered by time:** A `type: retrospective` should be written when the domain crosses a monthly boundary with meaningful activity. If a domain is inactive for two months, no retrospective is needed for that gap. **The monthly boundary is a dated chase the latest retrospective carries** — a `type: time` trigger thirty days from its `period_end`, `action: surface` — so the floor evaluates it at every session start and a dispatch run finds it fired (`retrospective-cadence-is-a-dated-chase-2026-09-13`; the same form the estate retrospective below has used since August, one radius in). The gate on *running* it is activity, not the date: a fired chase with no `things/` movement since `period_end` is re-dated by the session that reads it. When it has fired at an attended session start, the mechanical scans (3, 4, and the enumerable halves of 5 and 6) run first and the judgement half is offered as the session's first item — never silently run before the operator's first request, because un-pulled judgement at t=0 does not happen (`emitted-content-is-read-instructed-content-is-economised`). An unattended run may perform the ritual: it writes the retrospective as `status: draft`, files the cues the gate raised, and files every ruling to the seat; completing it is an attended act. Each retrospective arms the next chase and disarms the one it answered. The floor's sixty-day cadence check remains the late net beneath this.

**Triggered by the fortnight: the look-back** (the-learning-loop step 3, 2026-12-21). The scheduled run performs that unattended half on a clock of its own: every fourteen days, for the framework root and each repository in its scope, `mdllm dispatch-jobs --lookback` reads the record since the last look-back — commits, the open insights, the past promotions and the change each said it would cause, and the operator's own words from the session transcripts — and has one headless session, which can read files and do nothing else, draft a retrospective with a proposed verdict on each (right, a little off, wrong, or untested). The run commits the draft only after checking it: `status: draft`, a verdict on every item, the repository unmoved while the session ran, no recognisable copying from a transcript. The verdicts reach the next session start as a result; the operator rules on them in chat, and the attended session that applies the rulings completes the retrospective. A draft does not count for the sixty-day check: it is not yet a reflection anyone has ruled on.

**Triggered by volume:** If the domain has accumulated more than ~10 new conflicts or more than ~20 new insights since the last retrospective, that volume itself is a signal — something is changing faster than the domain can absorb.

**Triggered by an untouched operating layer:** If a skill has gone untouched while `things/` moved more than ~25 commits, write one. This is the volume trigger's sibling, and it reads the *other* direction: the two above count what the domain produced, this counts what the domain's definitions failed to absorb. It exists because the operating layer degrades by standing still — practice moves around a skill, and practice is not a thing with edges, so no change-time walk ever reaches it (`the-operating-layer-has-no-quality-loop`).

*Where ~25 comes from, and why it is a reading rather than a constant.* The estate's sharpest instance — a specification skill contradicting its own schema on four status vocabularies, one of them with zero overlap — stood for two and a half months and **44 `things/` commits** before a human caught it by hand (2026-08-28). Across the estate's 58 skills on the same date, a threshold of 25 selected 12 of them and left 46 quiet, so it puts roughly the top fifth of an operating layer in view and would have raised the archetype about halfway through its life. Judge it against your own domain's rate: a domain committing several times a session crosses 25 in a fortnight; one committing weekly takes half a year. Move the number when the evidence moves it.

Note that this trigger deliberately lives *here*, at judgement cadence, and not in the floor. A commit-time Info carrying the same signal would fire on a fifth of every domain's skills at every commit, permanently, with no way for a skill that is correct-and-rarely-edited to say "walked, still current" — the condition that ends a check's usefulness (`a-check-that-always-fires-teaches-the-operator-to-ignore-it`). At retrospective cadence the recurrence is the agenda rather than the noise, and scan 7 below is where it is answered. The floor's half of this loop is a *fact*, not an age proxy: `mdllm coherence` raises a Warning for any type, status, or field a skill instructs that the schema never declared.

**Triggered by a milestone:** After a significant domain event (a major thing completes, a long-running conflict resolves, a domain is restructured), write a retrospective to capture what was learned.

There is no obligation to write one on a fixed schedule. The purpose is reflection, not compliance — which is why the chase is dated and the *run* is gated on activity: the date makes the question impossible to forget; the activity makes the answer honest.

---

## What A Retrospective Produces

A retrospective session is not passive. After completing the reflection, the agent should:

1. **Create insights** for any new patterns or reframings identified in "Patterns We Noticed"
2. **Triage the standing insights** — walk the `active` insight backlog and force a disposition on each: *promote* (its claim belongs in a workspace skill, an `AGENTS.md` *Workspace Rules* line, a spec or a decision — fold it there, populate `promoted_to`, and link the target back with `derived-from`; `session-memory.md` → Where A Promotion Lands), *dismiss* (considered and deliberately set aside), *consolidate* (fold genuine duplicates into one cohesive survivor per `thing.md` → The Inverse: Composition), or *keep active with a stated reason*. An insight that re-enters every session as live context (via an inbound edge from live work) without ever being reckoned with is the backlog rotting; the retrospective is where the population is pruned, not only grown. Full mechanics: `session-memory.md` → Insight Lifecycle Management.
3. **Triage the open conflicts** — walk every `status: open` conflict, the whole set and not only what the floor aged, and force a disposition on each: *rule* (`superseded` / `both-valid` / `dismissed` → `status: resolved`, both parties updated), *link* it from the work that will resolve it, or *hold* it with `disposition: keep-active` + a `disposition_reason` naming what would resolve it. The same shape as item 2, for the same reason: an open conflict is created here (item 4) and at session end, and until 2026-09-08 was read at neither — the framework's higher-stakes object had the weaker lifecycle (`belief-revision.md` → Who Reads An Open Conflict; `circulation-is-not-disposition`).
4. **Surface latent conflicts** — if "What Didn't Work" reveals two positions the domain has been holding simultaneously without acknowledging it, create a `type: conflict` thing
5. **Update specs** if "What Should Change" identifies a concrete improvement to an existing spec or skill
6. **Carry forward open questions as open-loop things** (a `plan` or work thing at a non-terminal status) — the orient view surfaces them next session; there is no continuity brief to update
7. **Commit everything** per the standard `post-write:commit` hard hook

---

## Reflexive Scans At Retrospective

The retrospective is the natural home for the framework's *expensive* reflexive behaviours — the full-domain sweeps too costly to run every session. The `retrospective` hook point (`orchestration.md`) binds these prompts and full-domain passes:

1. **Full conflict scan** (`detect-conflicts`, scan mode) — walk the domain's relationship edges and test connected things for standing contradictions no session happened to notice. Surfaced conflicts become `type: conflict` things, feeding "What Didn't Work" and "Patterns We Noticed." See `belief-revision.md`.
2. **Schema coherence review** (`review-schema-coherence`) — audit the domain's emergent frontmatter vocabulary via the schema registry for fields that have drifted apart in name but converged in meaning. Proposals feed "What Should Change." See `derived-index.md`.
3. **Index rebuild** — regenerate the domain's derived indexes from the things and reset their provenance, so the period closes with indexes provably in sync with reality (`validate.thing.md` → Index Integrity). The floor refuses a drifted deployed index at every commit (`mdllm coherence`), so this beat resets the provenance anchors to the period's end rather than restoring parity — parity never depended on it.
4. **Change-driven reconciliation** (`change-reconciliation.md` → Retrospective Reconciliation) — for any change the period made *without* reconciling it at the time, run the full-corpus pass: freeze the period end as a baseline, reconstruct the delta from git, walk the affected set, and seal contradictions via `belief-revision.md`. This is the scan that catches the *twisted* domain — changes that landed with no change-time pass. Surfaced contradictions feed "What Didn't Work"; the realignment feeds "What Should Change." It is what makes running a retrospective *initiate* reconciliation, not merely reflect on it. Its computed work list is explicit: `mdllm cues` names every cue still `open`; this scan walks each — a recorded `verdict` and `verdict_reason` on the cue thing — so the period closes with no question outstanding (`change-reconciliation.md` → The Cue Persists). A change that never met the gate — a clone without hooks, `--no-verify`, a declared `report` gate — is not listed for it; looking back over those commits is this scan's judgement, with no computed list (`cue-at-creation-2026-12-12`).
5. **Insight triage & consolidation — a read of the reckoning** (`session-memory.md` → The Reckoning; `thing.md` → The Inverse: Composition) — the mechanical half of the triage beat above is `mdllm reckon`'s. Its settled band names every active insight the floor can see has earned a disposition: orphaned past its interval (*dismiss or consolidate*), cited for two intervals and never promoted (*promote into a skill, an AGENTS.md rule or a spec, or state why it stays*), a `promoted_to` whose every entry resolves (mechanical — `--apply` promotes it). **Procedures in disguise** are this beat's own read, which the floor cannot make: among the active insights, look for the ones whose body mostly tells the reader what to do — a *How to apply*, *The rule* or *The check* section, numbered steps, a test to run before trusting a result. Each is a promotion candidate whatever its age or citations: a procedure for one task goes into the skill that does that task (or a small new one), a rule for every read and write goes into `AGENTS.md`'s Workspace Rules. Several insights that are steps of one task are a skill's worth together — promote them into it in one change, each insight `promoted_to` the skill and the skill linking back to each. A razor with a one-line rule attached stays an insight, or promotes its rule alone. `mdllm reckon --composition` adds the *composition pre-filter*: pairs of active insights sharing two or more `linked_things` targets, a shared specification, manifesto or guide counting for nothing — two insights citing the manifesto is shared authority, not duplication — so a pair sharing only specs is admitted once it shares three, listed as merge candidates for the Walk to judge: consolidate into one survivor, or relate and leave. It is opt-in because it is a quality read, not a correctness one, and never on the digest's path. The judgement stays the agent's; the floor never merges. Until 2026-10-20 this scan read `validate`'s orphan Info and a clustering scripted by hand — two retrospectives running scripted the same filter and found the same spec-dominated noise, which was the condition for building it (`the-reckoning` Phase 4). The retrospective is the framework's sanctioned home for sweeps — it already runs the conflict and schema scans here — so composition joins them as a *quality* pass; this does not violate `consistency-is-maintained-at-change-not-by-sweeping`, which governs *correctness*, maintained at change.
6. **Conditions-met pass — a read of the reckoning.** A hold states its own exit: `disposition: keep-active` + a `disposition_reason`, and since the reckoning a `settles_when` next look — one field set whether the hold is on an insight, a conflict or work (`mdllm reckon --keep` writes it). `mdllm reckon` lists every held insight and held conflict whose next look has come, with its stated reason, in the settled band: *read the stated condition: met → dispose; not → re-date*. The retrospective reads that list whole, and also the holds not yet due whose condition the period's events plainly met — the floor reads dates, not events, so the event-keyed conditions are this beat's. Rule on each met condition (promote, dismiss, revise; for a conflict, rule); a condition that names a date belongs in `settles_when`, not in the prose. The keep-active marker exempts an item from the orphan check, and the exemption is granted once; this pass is what keeps it honest — a stated condition is a trigger in everything but syntax, and the retrospective is its reader. Promoted here from `a-stated-dismissal-condition-needs-a-reader` after the first census (2026-08-27) found most conditions key on events rather than dates, making this beat — not dated triggers — the right reader for the bulk.
7. **Skill coherence review** (`review-skill-coherence`) — read the domain's skills and the authored sections of its entry file against the commit stream since the last retrospective, and force a per-skill disposition: confirm-current / update / park / retire. The commit stream is the input that matters, because it is the record of *enacted* practice — the thing the skills claim to describe — and reading it first is what stops the review from taking the written process as its own yardstick. The workflow skill gets the question asked both ways: is it dead vocabulary, and separately, has a de facto process emerged that deserves codifying (`derivation-shape-settled-2026-08` settles where each half lands — both homes stay, doing different jobs). This is scan 2's sibling one layer up: schema coherence audits Layer 3's vocabulary; this audits Layers 1 and 2, which nothing else in the framework ever reads. The mechanical half runs at every commit and is taken as given here — `mdllm coherence` already names any type, status, or frontmatter field a skill instructs that the schema does not declare. See `the-operating-layer-has-no-quality-loop`. Its promotion half reads the reckoning and scan 5's procedures in disguise: an insight to promote is folded into the skill, `AGENTS.md` Workspace Rules line or spec that carries its claim, with `promoted_to` set and the target linking back `derived-from`; a skill, the entry file and a spec are definition surfaces, so the walk gate takes it from there (`session-memory.md` → Where A Promotion Lands). A skill that cites no insight is not thereby wrong, but one this review updates on a lesson should name the lesson. The first such promotion through the gate was the 2026-10 retrospective's — `change-safety-is-defense-in-depth` written into change-reconciliation.md tripped the walk on the spec it entered, which is the loop closing on primitives that already exist.

These scans are *why* the retrospective produces more than a written reflection: they mechanically surface aggregate problems the period accumulated, which the reflection then reasons about.

## Relationship To Other Primitives

| Primitive | Cadence | Direction | Asks |
|---|---|---|---|
| Commit stream (`mdllm worklog`) | Per session | Retrospective (what happened) | What did we do? |
| Orient view (open-loop things) | Per session | Prospective (what's live) | What still needs to return? |
| Insight | Per session (on demand) | Additive (what emerged) | What's worth keeping from this session? |
| Conflict | On detection | Holding (tension) | What are we not resolving? |
| **Retrospective** | **Periodic** | **Evaluative (quality)** | **Is our reasoning working?** |

The retrospective is the only primitive that explicitly evaluates quality rather than capturing state. It is the framework's mechanism for self-correction at the domain level.

---

## The Estate Retrospective

Where several domains form an estate around a vantage domain, the same
primitive runs one radius further out — same type, same beats, wider subject
(`estate-cadence-cluster` Phase 3; discovered in practice before it was
named here, as a vantage domain's membrane assessment that had every property
of a retrospective except the type declaration).

- **It is a `type: retrospective` thing authored in the vantage domain**,
  with the estate as its subject: the membrane's health, cross-domain
  sequencing, drift between the domains' definitions and the estate's
  practice. No new type, no new mechanism.
- **The direct-read licence.** An estate retrospective may read sibling
  local clones directly — commit hashes, dated tool output, frontmatter —
  rather than through their porches, because *the membrane cannot be audited
  through the membrane it is auditing*, and several of its proper subjects
  (interior work, absent routes, absent config) are not importable at all.
  This is the one standing exception to the vantage domain's
  claims-rest-on-imported-triples rule, and it is scoped: every claim still
  anchors to a commit hash, a dated tool output, or a dated attributed
  statement, and the document declares itself a direct-read audit, not a
  derived view.
- **Cadence is a dated trigger in the vantage domain** — 30 days, against
  the domain-level 60: the estate's coherence decays faster than any single
  domain's because every inter-domain edge is a place definitions can drift
  apart unwitnessed. The floor chases the date (`mdllm triggers`); the
  operator judges whether the moment has earned the ritual. Human-gated
  waits: date the chase.
- **It consumes the layer below.** Domain retrospectives feed the estate
  retrospective as session-end insights feed domain retrospectives — each
  layer aggregates the layer beneath, completing the cadence symmetry
  (session → domain epoch → estate epoch).
- **It observes everywhere but rules only on what is genuinely
  cross-domain.** Per-domain findings travel home through the porch as
  imports or briefs; the calls it makes itself are the ones no single
  domain could make. The vantage never becomes everyone's editor.

---

## The Metacognitive Principle

The framework can record indefinitely without improving. A commit log that grows forever is a log; a domain that learns from its own patterns is something more. The retrospective is what turns accumulated experience into improved reasoning — the difference between a domain that has *run for a year* and one that has *learned for a year*.

This mirrors how high-performing teams operate: they ship work, they capture what happened, and they periodically step back to ask whether they're getting better. The retrospective is that third step.

---

## Relationship To Other Specs

- **session-memory.md** — Insights and the session-end extraction ritual operate at session granularity. The retrospective operates at period granularity. They are complementary, not redundant.
- **belief-revision.md** — Retrospectives frequently surface latent conflicts that weren't visible at the session level. The retrospective process is a natural entry point for conflict creation — and, since v1.6, the period-cadence reader of the open set: item 3 above triages every open conflict, and scan 6 re-reads the held ones' reasons.
- **validate.thing.md** — A domain with no retrospective in over 60 days of active sessions may be flagged as an Info observation during validation ("no retrospective written since [date]").
