---
id: thing-specification
type: specification
status: evolving
version: 2.32
created: 2026-05-13
linked_things:
  - id: llm-driven-systems-manifesto
    relation: implements
  - id: read-thing-specification
    relation: complements
  - id: write-thing-specification
    relation: complements
  - id: git-workflow-specification
    relation: complements
  - id: interface-specification
    relation: complements
---

# Thing Definition

<!-- kernel -->
**A thing** = one markdown file: YAML frontmatter + narrative body; one identity, one reason to change. Required: `id` (kebab-case, stable, unique), `type`, `status`, `created` (ISO 8601). The floor (`mdllm validate`) owns structure, references, schema and duplicate keys — never re-check them by reasoning.

**Status:** the workspace declares each type's vocabulary in `_schema.yaml`; undeclared: not-started/in-progress/blocked/paused/completed/cancelled. Reserved types are the tool's (`RESERVED_STATUSES`): specification/guide/manifesto/skill/prompt → draft/evolving/stable/deprecated · insight → active/promoted/dismissed · conflict → open/resolved · retrospective → draft/complete · continuity-brief → live · index → live/stale · decision → made/superseded · workflow-definition → draft/evolving/stable/deprecated · workflow-run → active/paused/completed/abandoned · cue → open/answered. A workspace type may declare `terminal_statuses` and `in_force` (Status, below).

**Fields you choose:** `priority` (low/medium/high/critical), `tags`, `due_date`, `confidence`, `origin` (stated/inferred/synthesised/external), structural references (`linked_things`, `dependencies` = must finish first; the tool's registry is the authority). Add a field only when it serves reasoning. Insight `promoted_to` names where the claim now lives (a thing or skill id, or `AGENTS.md#section`); the absorbing thing links back `derived-from`.

**Done files:** one finite piece of work is one thing with a `test_of_done: {command, guards?, agreed?, agreed_by?}` block and four sections — Done looks like, Test of done, Plan, Fold-ins. Fold in only what reaching done needs; anything else gets its own done file. The agent drafts the test; the operator agrees it — a yes in chat is enough — and the agent records it with `mdllm done agree --by <operator>`; from then the agent never edits it — the `pre-write` gate refuses, and `mdllm done run` records only the agreed test's result. Cannot pass it honestly → `mdllm done flag`. A parent's `dependencies` may list child done files; agreeing the parent agrees its proposed children in one yes, shown first with `--dry-run`. Closed = a terminal status + `closed_as: finished | handed-over`.

**External and cross-domain:** `origin: external` ⇒ `verified: false` until a named person flips it in a separate commit (`verified_by`); nothing rests on an unverified external thing. Imports carry `source_domain` + `source_id` + `source_commit` (full SHA); `exposed: true` opts a thing into the served face.

**Derived figures:** declare `computed: {field: expression}` and let `mdllm calc` work it out; never assert a total by reasoning.

**Cohesion:** split what serves another audience, changes at another rate or is reused alone; consolidate one responsibility spread over several things into one survivor (`superseded-by`). Merge duplication, never contradiction.

**Archiving:** never delete a thing file by hand — `mdllm archive --apply` moves finished, unreferenced things into git; a `deprecated` skill goes by name (`--apply --id <name>`), its whole folder.
<!-- /kernel -->

## What Is A Thing?

A thing is the atomic unit of this framework. Everything is a thing. A project is a thing. A task within a project is a thing. A subtask is a thing. A dependency is a thing. A concept, an article, a recipe, a design pattern—all things. Even a simple action is a thing.

What kind of things? That depends on your domain. This is the specification that applies to any domain.

A thing is:
- **Self-contained:** It has all the information needed to understand what it is
- **Linkable:** It can reference other things and be referenced by them
- **Mutable:** It can change status, gain detail, gain context, split into sub-things
- **Reasonably scoped:** Large enough to be meaningful, small enough to be actionable

## Structure Of A Thing

Every thing file follows this pattern. The YAML is strict: a mapping key may
appear only once at its level. Duplicate fields such as two `status` values are
an Error with both source locations, not an instruction to keep the latter.

```
---
[YAML METADATA]
---

# [Title]

[Markdown narrative body]
```

### YAML Metadata

The metadata is the structural layer. It provides the minimal information the agent needs to parse and understand relationships.

#### Required Core Fields

These fields must be present in every thing to do:

**id** (string, unique)
- A stable identifier for this thing
- Format: lowercase, hyphens, no spaces (e.g., `brush-teeth`, `qbr-2026-q2`, `fix-bike-derailleur`)
- Used for linking and referencing
- Never changes once set

**type** (string)
- What kind of thing this is
- Values are domain-specific. Examples: `thing` (generic catch-all), `task`, `project`, `subtask`, `goal`, `milestone`, `item`, `concept`, `resource`, or any other type that emerges as you use the system
- Helps the agent understand scope and context
- Eight types are **framework-reserved** and have fixed semantics regardless of domain:
  - `insight` — an emerging idea or held view from a session, preserved for future context
  - `continuity-brief` — **retired (v3.17), reserved-but-deprecated**: was the domain's forward-looking session brief, now superseded by the generated orient view (open-loop things); kept reserved only so domains mid-transition still validate
  - `conflict` — a documented contradiction between two other things, held as a first-class thing until resolved
  - `retrospective` — a periodic quality reflection on domain reasoning; one per period, not per session
  - `decision` — a judgement made from knowledge, with inputs pinned to git commits via `informed_by`
  - `workflow-definition` — a reusable process skeleton with its stages expressed as data and the transitions allowed between them
  - `workflow-run` — one live instance advancing through a `workflow-definition`: a `current_stage` cursor, an advisory `held_by` claim, and a resume narrative
  - `cue` — the change-reconciliation cue question, persisted: `subject` names the reasoned-from thing that was modified, `raised_at` pins the commit, and it stays `open` until a `verdict` (`inflection` / `not-inflection`) is recorded with a `verdict_reason` — the receipt — by the agent that walked it, citing in `informed_by` the ruling it rests on where one exists; only what the agent may not settle goes to the operator (`the-walk-runs-on-detection-the-ruling-is-the-residue-2026-10-05`). Any session may raise one; an unattended run never answers
  - See `session-memory.md`, `belief-revision.md`, `retrospective.md`, `provenance.md`, `workflow-state.md`, and `change-reconciliation.md` for full specifications.
- Two types are **framework-internal**: `guide` and `manifesto`. These are used by the framework's own files only. They carry lifecycle status semantics (`draft`, `evolving`, `stable`, `deprecated`) and should not be used for domain things.
- `specification` is framework-defined with the same lifecycle vocabulary and has exactly **two legitimate homes**: the framework's own spec files, and the *specification skill* of a domain scaffolded before 2026-12-13 — the file that stated why the domain exists. Any other domain use is misuse. A domain now states its purpose, persona and what its expert agent is for in AGENTS.md, which is always loaded; the operator's ruling of 2026-12-13 (`skills-as-skills-2026-12-13`) folds the specification skill there, and a domain that still has one converts it per `domain-refresh.md`. *(The tenth review caught v2.18's "framework-internal only" claim contradicting the scaffold's own delivery; the classification follows the delivery.)*
- Two types are **framework-defined and domain-usable with a fixed vocabulary**: `skill` and `prompt` (the reasoning prompts in `prompts/`). They carry the same lifecycle vocabulary, built into the tool; domains use them freely but cannot redeclare their statuses.
  - **A `skill` is a standard Agent Skill** (agentskills.io) — the unit Claude Code, Codex and GitHub Copilot already discover and load by themselves. It is a folder, `skills/<name>/SKILL.md`, which may also carry `references/`, `scripts/` and `assets/`. `name` (lowercase-hyphen, at most 64 characters) equals the folder and the `id`; `description` (at most 1024 characters) says *when* to use it — it is all a harness sees before it chooses. The framework fields (`id`, `type`, `status`, `version`, `linked_things`) are optional enrichment in the same frontmatter: a skill brought in unchanged from another vendor, carrying only `name` and `description`, is valid as it is. `mdllm skills sync` copies each folder byte for byte to every harness's own skill folder (`.claude/skills/`, `.agents/skills/`, `.github/skills/`), and the floor refuses a stale or missing copy. A skill with `status: deprecated` is not copied, and sync removes a copy it earlier made; it is left out of the AGENTS.md inventory too. A retired skill is then archived like any finished record: `mdllm archive --apply --id <name>` removes its whole folder into git (Archiving, below). A skill holds a procedure for one kind of task; a rule that must hold on every read or write is not a skill, it is the workspace's *Workspace rules* in AGENTS.md (a rule kept inside a file loaded on choice gates nothing — `a-prerequisite-declared-only-inside-its-target-cannot-gate-it`). A new workspace is born with the framework's own skills — the procedures it performs because it is a MarkdownLLM workspace (orient, end-session, retrospective, board, done-flow, walk-cue, refresh, mdllm-a2a) — which `mdllm refresh` keeps current while each copy is provably the framework's (ruling `the-framework-ships-skills-for-its-own-operations-2026-12-17`); its own skills come when the work needs them, and one that wants a framework skill done differently writes its own beside it. The older `skills/<file>.skill.md` layout and its four role skills (specification, read, write, workflow) convert through `mdllm skills migrate` (ruling `skills-as-skills-2026-12-13`).
  - **Skill use is recorded in git.** A thing a skill guided may carry `skills_used: [name, …]` (each resolved by name; an unknown one is a Warning); a commit that changes no thing carries a `Skill: <name>[, <name>]` line in its message. `mdllm skills used` reads both back. Nothing else stores it — it is the record workflow emergence reads.
- One type is **framework-generated**: `index`. An index thing is a regenerable cache that aggregates one signal (triggers, relationships, schema fields, provenance) across a domain's things, living in `things/_index/`. It is produced by the agent, not authored by hand, and uses status `live`/`stale`. The things are always the source of truth; the index is a derived copy. Full specification: `derived-index.md` (the signal set is the tool's — `mdllm index` — not this list).

**status** (string)
- Current state of this thing
- **The domain owns its status vocabulary.** Each domain declares the valid
  statuses per thing type in its normative schema (`things/_schema.yaml`, read by
  `tools/mdllm.py`). A compliance domain's return might move
  `open → figures-ready → submitted → paid → reconciled`; a task domain might use
  the universal defaults. Model the domain's real state machine — don't force it
  into a generic one. (Resolution of conflict `status-vocabulary-universal-vs-domain`, 2026-06-11.)
- The universal default vocabulary — used when no schema declares one for the
  type: `not-started`, `in-progress`, `blocked`, `paused`, `completed`, `cancelled`
- Framework-reserved types keep fixed vocabularies domains cannot redefine:
  `specification`/`guide`/`manifesto`/`skill`/`prompt` use `draft`, `evolving`,
  `stable`, `deprecated`; `insight` uses `active`, `promoted`, `dismissed`;
  `conflict` uses `open`, `resolved`; `retrospective` uses `draft`, `complete`;
  `continuity-brief` uses `live`; `index` uses `live`, `stale`;
  `workflow-definition` uses `draft`, `evolving`, `stable`, `deprecated`;
  `workflow-run` uses `active`, `paused`, `completed`, `abandoned`;
  `cue` uses `open`, `answered`
- **A type may declare which of its statuses mean *settled*** — the optional
  per-type `terminal_statuses` list in `_schema.yaml`, alongside `statuses`
  (v3.19.0). A domain whose lifecycle is mostly steady-state needs this so
  finished-or-in-force things (a signed document at `approved-current`, a
  pointer at `live`) stop counting as forward work. A declaration *replaces*
  the universal terminal set (`completed`, `cancelled`, `resolved`, …) for
  that type — explicit beats implicit; values outside the type's own
  vocabulary are ignored and reported at Warning, as is a declaration on a
  framework-reserved type (the tool owns the reserved types' settled sets).
  Every check that asks "is this still forward work?" — orientation's
  open-loop count, `triggers`' overdue and `subtasks_complete` scans,
  `cascade`'s unblock and roll-up passes — routes through one
  `is_terminal(schema, meta)`, so the domain declares its lifecycle once and
  all agree. A type that declares nothing behaves exactly as before.
- **A domain type may declare which settled statuses are *in force*** — the
  optional per-type `in_force` list, beside `terminal_statuses` (2026-12-11).
  "Settled" folds two things together: a record that is finished
  (`superseded`, `retired`) and one that still governs (`approved-current`,
  `active`). Orientation rightly treats both as no forward work; the archive
  must not, because an in-force record leaving the tree is a governing
  document gone from view. `in_force` names the governing ones and
  *replaces* the default; values outside the type's `statuses` or its
  settled set are ignored and reported at Warning. **Undeclared, the default
  is the type's terminal statuses minus the universal terminal set** — any
  settled status the domain added that the tool does not already know as
  closed-out is presumed in force, so the failure mode is over-holding, never
  loss. Not declarable on reserved types (Warning): the tool owns their
  in-force set, `RESERVED_IN_FORCE`, which today holds one entry — a
  `decision` at `made` is in force (operator ruling 2026-12-11: "made
  decisions should be kept, because it's a decision that's been made"). A
  made decision leaves the tree only once it is `superseded`; the operative
  reserved types are held by type instead (Archiving → What it will not
  archive). Read through one `is_in_force`; see Archiving → the hold rule.
- Updated by the agent as work progresses

**created** (ISO 8601 date)
- When this thing was created
- Format: `2026-05-17` or `2026-05-17T14:30:00Z`
- Never changes

#### Recommended Fields

These aren't required, but they unlock richer reasoning from the agent:

**due_date** (ISO 8601 date)
- When this thing should be done
- Helps the agent prioritize and understand urgency
- Can be in future or past (if overdue)

**priority** (string)
- Relative importance
- Values: `low`, `medium`, `high`, `critical`
- Can change as circumstances change

**tags** (array of strings)
- Categorical labels relevant to your domain
- Examples depend on domain: `urgent`, `research`, `reviewed`, `published`, `draft`, `[category]`
- Helps the agent search and filter contextually
- Can be as specific or general as needed

**parent** (string - id reference)
- If this is a subtask, the id of the parent thing
- Establishes hierarchy
- Can be null or omitted if no parent

**linked_things** (array of objects)
- Relationships to other things
- Structure: `{ id: "thing-id", relation: "[type]", notes: "optional context" }`
- Allows the agent to traverse the graph of your life
- Common relation values: `subtask`, `informs`, `implements`, `extends`, `references`, `complements`, `documents` (the domain's `_schema.yaml` declares its own set; `related` was pruned on 2026-06-12)
- Keep the vocabulary small: declare it in `_schema.yaml`, prefer the forward direction over inverse pairs (the link lives on the dependent thing), and don't duplicate the `dependencies`/`blocks` fields as relations
- Decomposition relation values — signal that two things should be structurally separate (see **Thing Cohesion and Decomposition**):
  - `instance-of` — this thing is a specific occurrence of the referenced methodology, pattern, or template
  - `derived-from` — this thing's content was produced by applying the referenced thing
  - `template-for` — this thing is a reusable skeleton; the referenced thing is a filled-in instance
  - `applies-to` — this thing is a methodology, rule, or pattern applied to the referenced subject
- Framework-reserved relation values (fixed semantics across all domains):
  - `supersedes` — this thing's content replaces the referenced thing's content
  - `contradicts` — this thing is in active unresolved tension with the referenced thing; a `type: conflict` thing must exist listing both parties
  - `superseded-by` — the inverse of `supersedes`; this thing's content has been replaced

**dependencies** (array of strings - ids)
- List of things that must be done before this — a **hard prerequisite**, not a
  soft association
- Helps the agent understand sequencing
- Can be empty
- The floor enforces the prerequisite reading: a thing in a terminal status may
  not depend on unfinished work (terminal dependencies — completed, cancelled,
  deprecated, … — count as resolved). If a relationship is "builds on" / "relates
  to" / "informs" rather than "must finish first", model it as `linked_things`,
  not `dependencies` — that is the correct fix when the gate fires, not a reason
  to weaken it (see
  [hard-invariants-encode-a-semantic-assumption](things/insights/hard-invariants-encode-a-semantic-assumption.md))

**blocks** (array of strings - ids)
- List of things this blocks from starting
- Inverse of dependencies
- Helps the agent understand impact

**confidence** (string)
- How certain the domain is that the content of this thing is correct
- Values: `high`, `medium`, `low`
- Defaults to `high` if omitted — so only add when there is genuine uncertainty
- Particularly important for `type: insight` and `type: specification` things where the LLM should calibrate how firmly to treat content as ground truth
- When `confidence: low`, the LLM should surface the uncertainty rather than reason from the thing as fact

**origin** (string)
- The provenance of this thing's content — who or what produced it
- Values: `stated` (explicitly said by the human), `inferred` (concluded by the agent from other things), `synthesised` (assembled by the agent from multiple sources), `external` (ingested from outside the human-agent pair — bank statements, emails, third-party documents; see `provenance.md`)
- Critical for LLM trust calibration: an `inferred` thing should be treated differently from a `stated` one
- Defaults to `stated` if omitted — only add when the content was not directly expressed by a human
- Works in tandem with `confidence`: a thing that is both `origin: inferred` and `confidence: low` should always be surfaced for human review before being acted on
- **`origin: external` triggers quarantine**: the thing carries `verified: false` until a human confirms its content, and no decision, calculation, or output may rest on it while unverified. Full rule: `provenance.md`

**verified** (boolean)
- Only meaningful on `origin: external` things: whether a human has confirmed the ingested content (reconciliation, review, spot-check)
- `false` on creation; flipped to `true` with a narrative note of how it was verified
- The flip is an auditable event with its own discipline (separate commit, `verified_by` naming the human) — full rule: `provenance.md`

**source_domain / source_id / source_commit** (strings — the cross-domain reference triple)
- Present only on `origin: external` things imported from *another domain's exposed face* (`provenance.md` → Cross-Domain Imports; design record: `docs/plans/mcp-domain-server.md`)
- `source_domain` — the producing domain, named as in the consumer's `.mcp.json` address book entry
- `source_id` — the thing's id in the producer's id-space (foreign to this domain; never resolved locally)
- `source_commit` — the producer-computed **full commit SHA** that last touched the exposed thing at import time: the pin `mdllm imports-check` compares against the source's current face. Older unambiguous abbreviated pins remain readable for migration, but every newly served or refreshed pin is full-length.
- All three are required for the import to be sync-checkable; an import missing any part reports `INCOMPLETE` and counts as unchecked coverage, never as fresh

**exposed** (boolean)
- Opt-in marker joining this thing to the domain's exposed face, served by `mdllm mcp-serve`
- Default false — nothing crosses the domain boundary unless its author opts it in (the semi-permeable membrane)
- Exposure is publication: an exposed thing's content and descriptive frontmatter cross to any consumer the operator wires; fields the structural-reference registry marks private never do — those ids live in this domain's id-space and are stripped on egress. This single registry, rather than a prose-maintained list, is the operative authority for the relational set; the floor additionally strips the `exposed` flag itself, because it marks membership of the *producer's* face — a consumer landing the render verbatim must make its own exposure call, never inherit one by copy (surfaced live by the first mirror re-sync, 2026-08-30).

**promoted_to** (list of strings — insight only)
- Where a promoted insight's claim now lives (`session-memory.md` → Where A Promotion Lands). Set in the same change that moves the insight to `status: promoted`; the insight is kept, never deleted.
- Each entry is one of:
  - **a thing id** — a specification, decision, plan, or any domain thing. **A skill is a thing**: its id is its folder name (`skills/<name>/SKILL.md`), so `weekly-review` names that skill. An optional `#section` (the heading's anchor, lower case, hyphens for spaces) points into it: `weekly-review#steps`.
  - **a file path from the workspace root**, for a target that is not a thing — above all a line in the entry file, typically under *Workspace Rules*: `AGENTS.md#workspace-rules`. In the framework root, whose only skills are the framework's own templates, a template is one too: `templates/skill/SKILL.md.template` or `templates/skills/<name>/SKILL.md`. Ids are kebab-case, so an entry with a `/` or ending in `.md` is read as a path.
- Write a YAML list. A single string, or entries joined by `;` (the form workspaces wrote before this was specified), reads the same way.
- **The floor checks it** (`validate`, Warning): a `promoted` insight with no `promoted_to`, or with an entry that names nothing the workspace holds — an id neither live nor archived, a file that is not there, or a file heading that is not there. A thing entry's `#section` is the reader's pointer and is not checked; a file's section is, because a rewrite of the entry file strands it silently. `mdllm reckon` treats an `active` insight whose every entry resolves as already promoted (mechanical band).
- **The other direction is a link.** The thing that absorbed the insight links back to it: `linked_things: [{id: <insight>, relation: derived-from}]` — "born from the target's work; the target is the evidence base". On a skill, this is what lets anyone reading the skill find the lessons it grew from, and it lists the skill under the insight in the reverse-provenance index where the workspace keeps one (`provenance.md`). A live skill citing a promoted insight also keeps it in the tree — only a finished thing nothing live references is archived (Archiving, below) — so the trail survives. `AGENTS.md` cannot carry a link; a rule promoted there is traced from the insight's side alone. `derived-from` is a domain relation: a workspace declares it in `_schema.yaml` (the template does).

#### Emergent Fields

These fields will emerge over time as your system evolves:

Examples that might emerge:
- `energy_cost`: `low|medium|high` - how much mental/physical energy this requires
- `time_estimate`: minutes or hours needed
- `assigned_to`: who is responsible (if shared system)
- `progress`: percentage, subtask counts, checkboxes
- `resources`: list of tools, documents, or people needed
- `decision_point`: if blocked on a decision, what decision
- `effort_estimate`: hours a piece of work is expected to cost
  *(`review_date` sat in this emergent list for ten releases while the floor
  mechanically evaluated `review_date_reached` — it is CORE vocabulary, not a
  might-emerge example; a review-loop finding moved it out)*
- `season`: quarterly/monthly/weekly context
- `context_switch_cost`: how disruptive is it to start/stop this

Don't predefined these. Let them emerge as you use the system and the agent suggests them.

#### Triggers (Optional)

Triggers are declarative attention signals — metadata telling the agent "when you're next active, check whether this condition is true, and surface it." They are not code; the LLM decides how to respond. The type and condition vocabulary is owned by `trigger-specification.md` — full specification including all types, condition values, action values, and evaluation semantics there, never restated here (this paragraph carried "four types" for three releases after `type: import` made it five; a count stated at the authority cannot lag).

### Markdown Body

Everything after the YAML frontmatter is narrative. This is where the semantic richness lives—the context, the reasoning, the details that make this thing meaningful.

The body should include:
- **What This Is:** A clear explanation of what the thing actually is
- **Why It Matters:** Context about why you're doing this thing
- **Current Situation:** Where you are now with it
- **Next Steps:** What comes next, what's in progress
- **Blockers:** What's preventing progress, if anything
- **Notes:** Context, learnings, considerations

The structure of the body is flexible. Use headers, lists, prose, whatever makes sense. The agent will understand it.

## How To Create A Thing

1. **Choose an ID:** Make it descriptive but short. `chocolate-chip-cookies`, not `comprehensive-chocolate-chip-cookie-baking-instructions`. You'll reference these often.

2. **Choose a Type:** What is this in your domain? Start simple; it can change.

3. **Set Initial Metadata:** At minimum: id, type, status, created. Add other fields if they're relevant now.

4. **Write the Body:** Explain what this is and why it matters. Keep it brief unless detail is needed.

5. **Link If Needed:** If this relates to other things or has sub-things, add those references now or later as they become clear.

Example minimal thing (recipe domain):
```
---
id: chocolate-chip-cookies
type: recipe
status: not-started
created: 2026-05-17
tags:
  - dessert
  - baking
---

# Chocolate Chip Cookies

Classic chocolate chip cookies. Good for gatherings or just a snack.
```

## Evolution And Growth

Start simple. As you work with a thing, it will naturally gain detail. The agent will suggest new metadata fields. The body will expand with learnings and context. This is expected and good.

A thing might start as:
```
id: learn-rust
type: goal
status: not-started
```

And evolve to include energy cost estimates, resource lists, progress metrics, decision points, and rich narrative context as you actually work on it.

The system grows with your needs, not ahead of them.

## Thing Cohesion and Decomposition

A well-formed thing is cohesive: everything within it belongs together, changes together, and serves the same audience. When a thing violates this, reasoning costs rise — the LLM must load irrelevant content, mentally filter before acting, and risk cross-contaminating stable knowledge with volatile data. Loose coupling between things and tight coherence within them is what keeps the system cheap to reason on.

### The Decomposition Principle

**A thing has a single identity and a single reason to change.**

If content within a thing:
- Serves a different audience than the rest of the thing
- Changes at a different rate
- Could be reused independently in another context

...it is a candidate for extraction into its own thing, linked back via `linked_things`.

This is the Single Responsibility Principle applied to knowledge units. It keeps things small enough to reason on cheaply, stable enough to link with confidence, and clean enough to reuse without copying.

### The Consumer Test

Before creating or expanding a thing, ask:

> *If I needed to reuse part of this in a different context, would I have to copy-paste and strip out irrelevant material?*

If yes — **decompose**. Extract the reusable content into its own thing and link from both consumers. The original thing stays coherent. The extracted thing becomes independently useful.

### Rate of Change Hierarchy

Content that changes at different rates belongs in different things. Mixing stability levels within a single thing makes every update a potential source of contamination.

| Content Type | Change Cadence | Should Not Contain |
|---|---|---|
| Methodology | Stable — changes when the *process* improves | Instance data from specific engagements |
| Environment baseline | Changes when *infrastructure* changes | The discovery process used to produce it |
| Derived output | Changes per engagement or run | The methodology that produced it |
| Template | Structural skeleton — rarely changes | Specific filled-in values or instances |

**Rule of thumb:** If updating one part of the thing should never require reading or modifying another part — they belong in separate things.

### Concrete Examples

#### Anti-Pattern: Coupled (Do Not Do This)

```yaml
---
id: production-env-assessment-org-alpha
type: methodology
status: stable
---
```

```markdown
# Production Environment Assessment

## Methodology
1. Interview infrastructure leads
2. Review IaC repositories
3. Map service dependencies
4. Assess compliance posture

## Org Alpha Baseline
- Cloud: AWS eu-west-1
- Services: 47 microservices
- Compliance: ISO 27001 certified
- Key constraint: No third-party egress without security review
```

**Problem:** The methodology is stable and reusable across any organisation. The Org Alpha baseline is specific and will change when their environment changes. When Org Alpha updates their cloud region, you must open the methodology thing to make that edit — risking accidental methodology drift and preventing clean reuse of the methodology elsewhere.

#### Decomposed (Do This)

**Thing 1 — The methodology:**
```yaml
---
id: production-env-assessment-methodology
type: methodology
status: stable
linked_things:
  - id: org-alpha-production-baseline
    relation: instance-of
---
```

```markdown
# Production Environment Assessment Methodology

A repeatable process for discovering production environment constraints and landscape for professional organisations.

1. Interview infrastructure leads
2. Review IaC repositories
3. Map service dependencies
4. Assess compliance posture
```

**Thing 2 — The derived instance:**
```yaml
---
id: org-alpha-production-baseline
type: environment-baseline
status: evolving
linked_things:
  - id: production-env-assessment-methodology
    relation: derived-from
---
```

```markdown
# Org Alpha Production Environment Baseline

Derived from the production environment assessment methodology.

- Cloud: AWS eu-west-1
- Services: 47 microservices
- Compliance: ISO 27001 certified
- Key constraint: No third-party egress without security review
```

Now each thing has a single reason to change. The methodology improves independently. The baseline updates when Org Alpha's environment changes. Either can be loaded independently without contamination from the other.

### Relationship Types as Decomposition Indicators

Certain relation values in `linked_things` are signals that two things should be — or already are — separate. When you find yourself wanting to express one of these relations, the framework is telling you that separation is the right structure.

| Relation | What It Signals |
|---|---|
| `instance-of` | A specific occurrence of a pattern, methodology, or template — always a separate thing |
| `derived-from` | Content was produced by applying another thing — the output belongs in its own thing |
| `template-for` | A reusable skeleton with a specific instantiation — template and instance are different things |
| `applies-to` | A methodology, rule, or pattern applied to a specific subject — separate the general from the specific |

**Rule:** If you are about to embed content that could honestly be described by one of these relations — stop. Create the second thing instead. Link them. The relation becomes the coupling mechanism, and loose coupling is the goal.

### The Inverse: Composition

Decomposition has a mirror image, and a domain that only ever splits will fragment. When a single responsibility is spread across several things — three insights circling one idea, two methodologies that have converged, a rule restated in four places — cohesion has been lost *between* things rather than *within* one. The fix is the inverse move: consolidate the fragments into the one thing that cohesively owns the responsibility, and redirect what pointed at them.

This is the same Single Responsibility Principle read backwards. Decomposition asks *"does this thing hold more than one reason to change?"* Composition asks *"do these things share a single reason to change that no one of them fully owns?"* If yes, they are one responsibility wearing several files, and the duplication costs exactly what the coupling rules warn about: an update must touch every copy in lockstep, and reasoning must reconcile near-duplicates before it can act.

#### The Duplication Test

Before keeping two things separate, ask:

> *If this idea changed, how many things would I have to edit in lockstep to keep them consistent?*

If the honest answer is more than one, those things are not loosely coupled — they are a single responsibility that has been copied. Consolidate.

#### How To Consolidate

The inverse of extraction, run with the same care:

1. **Choose the survivor** — the thing that most cohesively owns the responsibility, or write a new one that does.
2. **Fold in** the distinct content of the fragments; drop what was mere restatement.
3. **Redirect** every inbound reference to the survivor.
4. **Tombstone** each absorbed thing: the survivor `supersedes` them, each fragment is `superseded-by` the survivor and moves to its terminal status (`dismissed` for an insight, `superseded` for a decision). Do not delete it by hand — the tombstone keeps the merge walkable. Once nothing live references a tombstone, the archive removes its file in the ordinary way (Archiving, below) and git keeps the content at its register pin; the `supersedes` edge on the survivor then reads it as finished. This reuses the framework's existing replacement vocabulary; no new relation is needed.

Two boundaries keep composition honest. It is **not contradiction resolution** — it merges things that *agree* but duplicate; two things that genuinely disagree are a `conflict`, resolved through `belief-revision.md`, not folded together. And it is run **conservatively** — when two things look redundant but carry distinct provenance or context, link them rather than collapse them. Relate, don't merge.

Like the full conflict scan, composition is a sweep-class refactor: it reshapes the corpus and wants the whole field in view, so it belongs at retrospective cadence rather than mid-session (`retrospective.md`).

## Archiving — A Finished Record Leaves The Tree

Every outflow the framework had built changed a status or a date; none removed a file, so the working tree held every record ever finished — 78% of the corpus by December 2026 (`archive-into-git-evidence-2026-12-10`). Git already holds every version, so the tree need only hold what is live. The operator ruled the rule on 2026-12-10 (`archive-into-git`):

- **The hold rule.** A finished thing stays in the tree while something holds it: it is **in force** (its status is in its type's declared `in_force`, or — undeclared — a terminal status outside the universal set; for a reserved type, the tool's own set — a `decision` at `made`, ruled 2026-12-11, so a decision leaves only once `superseded`); a **live thing links to it** (live = non-terminal *or* in force, so a held procedure keeps the form it cites); or it **carries a trigger**. Working material — finished, held by nothing — leaves.
- **What leaves:** a thing in `things/` — never a root specification — that is finished (terminal by its type's vocabulary, the one `is_terminal` every forward-work check reads), not in force, and that no live thing references by any structural field. In-force records stay *because* they govern; records live work cites stay *because* they are cited.
- **It is automatic.** The reckoning's close applies it as part of its mechanical band (`session-memory.md` → The Reckoning), the way it applies a promotion; `mdllm archive` lists the candidates and `--apply` performs it by hand. A thing finished in the delta in hand — or whose last live referrer settled there — waits for the next close: the archive pins `HEAD`, which does not yet hold that state.
- **A link does not bring a record back.** History is read from git (`git show <archived_from>:<path>`). A record returns only when something genuinely relies on it being live, and that is a deliberate `mdllm archive --restore <id>` — the file from its pin, its register row removed — committed as `restore:`.

**The register is the staged half.** The pre-commit floor validates staged bytes and cannot read the commit message, so `archive:` cannot be the flag. Each archive stages one row per thing in `things/_archive.yaml` — `id`, `type`, last `status`, last `path`, `archived_from` (the last commit that held the file, read from `git rev-parse HEAD`, never typed) and the date. One flow-mapping row per line, sorted by id, so two branches archiving different things merge as lines (`merge=union`; a doubled id is an Error). YAML, not markdown, so the scan never reads it as a thing.

**What the floor does with it.** A structural reference to an archived id is Info, not an Error; an id in neither the tree nor the register is still an Error. Every row is checked: absent from the tree now, terminal for its type (and, under an explicit `in_force` declaration or at a reserved in-force status such as `decision`/`made`, not in force — a Warning naming `mdllm archive --restore <id>`; the domain default stays silent so existing registers are not flooded), `archived_from` resolving (the commit-pin check, a could-not-look Warning in a shallow clone) and the file present at that pin. Triggers, cascade (unblocking), provenance and the reckoning read an archived id as a thing finished at its last status; the watch reports an archived departure from its board without ringing.

**What it will not archive**, because removing the file would silence something still read: a reserved operative type (specification, guide, manifesto, skill, prompt, workflow-definition, index, continuity-brief — read by name, not by edge); a thing on the served face (`exposed: true`); a thing that declares `triggers` (a dated obligation on a settled carrier is surfaced, never dropped); a conflict whose parties carry a `contradicts` link (validate requires that conflict in the tree); and a file with changes not yet committed.

**A retired skill leaves the same way, by name.** A `skill` whose `status` is `deprecated` is archived with `mdllm archive --apply --id <name>`: its whole `skills/<name>/` folder (`references/`, `scripts/`, `assets/` too) is removed, and the register row names its `SKILL.md` and the pin; `--restore <name>` brings the folder back. A live skill is refused. A stage of a live `workflow-definition` that names it blocks the archive; history never does — a `skills_used` entry on any thing, or a stage of a workflow that is itself retired. Afterwards those references read as an Info pointing at git, as an archived link does, while a live workflow's stage naming it stays an Error. The bulk `--apply` and the reckoning's close never take a skill. `mdllm skills sync` removes the harness copies it wrote; archive says to run it.

**Guards against silence.** Removing the Error removes the loud signal a deletion used to make, so three replace it: only finished things are archived (the row check refuses any other status); an archive counts as a disposal in the reckoning's rate (`disposed N (M archived)`); and the session-start digest names what was archived since its baseline. This supersedes `thing-lifecycle.md`'s stub design: no stub stays in the tree.

## Done Files — One Goal, One Agreed Test

A **done file** holds one finite piece of work from its agreement to its end.
It is a shape, not a type: any thing that carries a `test_of_done` block is
one, so a workspace keeps it as a `plan`, a ticket or a type of its own. It is
terminal — the work is *finished* or *handed over* — and a specification is
never a done file: a specification is a standing definition and does not end.

```yaml
test_of_done:
  command: "pytest tests/test_export.py -q"   # one runnable command; exit 0 = done
  guards: [tests/test_export.py]               # the files the command reads
  agreed: <full commit id>                     # absent while the test is proposed
  agreed_by: <the person who agreed it>
closed_as: finished                            # or handed-over, once terminal
```

**When to use one.** When someone wants a guarded, multi-step piece of work: a
finish line fixed by a test they agree before the work starts. The workspace's
`done-flow` skill carries the procedure (drafting, showing the person, agreeing,
running, flagging, closing, splitting). Nothing makes a done file compulsory,
and work that does not call for one is simply done. A big piece may split into
smaller done files, each its own agreed test, listed as the parent's
`dependencies`; the floor already refuses to close the parent before its parts.

**One yes agrees the graph.** `mdllm done agree --by <operator>` on a parent
also agrees every proposed done file it reaches through `dependencies`,
transitively; a dependency that is not a done file is skipped, and an
already-agreed one is left as it is. All are recorded at the same commit with
the same `agreed_by`. `--dry-run` prints the tree — each id, the first lines
of its Done looks like, its test command — and agrees nothing, so the agent
shows it in chat before the yes. If any covered file fails what a single agree
refuses on, nothing is agreed. A child added later is not covered: a new part
means the plan changed, and it takes its own `agree`.

**Four sections, short.** `## Done looks like` — what the finished state is,
in the operator's terms. `## Test of done` — the command, and what passing it
means. `## Plan` — a few checkbox steps; the first unchecked one is the next
step. `## Fold-ins` — work found on the way that reaching done needed.

**Fold-ins are bounded.** Fold in only what reaching done needs. Anything
else gets its own done file, so the goal does not grow under the work.

**One thread per goal.** One session (or one agent) carries one done file
from agreement to its end; no staged requirements → design → test-spec
hand-offs, no agent-to-agent loops for one goal. A reviewer who did not write
the work may check it, scoped to correctness.

**The test is agreed before the build, then guarded.** The agent may draft
the test while it is proposed. The operator agrees it, and a yes in chat is
enough. The agent then records it with `mdllm done agree . --by <operator>`,
which names the operator and records the commit the test is held to; in an
agent session the command refuses without `--by`, and the commit shows who
agreed, so a false agreement is visible in git. From then the agreed test is
the bytes at that commit:

- `mdllm done run .` reads the command from the agreed commit, compares the
  guarded files with it, and refuses to record a pass on drift. Its output is
  kept under `evidence/done-runs/<id>/`; commit it with the work it judges.
- The `pre-write` gate (orchestration.md → Boundaries Become Mechanisms)
  refuses the agent's own edit of a guarded file, of the block, of the Test of
  done section, and of the agreement.
- `mdllm done check .` reports drift on demand.

Read-only tests alone do not stop an agent passing a test by special-casing
it (`evidence/agent-session-and-workflow-practice-2026-12-16.md`, §3), so the
guard is paired with a way out: when the test cannot be passed honestly, or
is wrong, the agent runs `mdllm done flag . --reason "…"`, commits the dated
record it writes under `## Stop-and-flag`, and stops for the operator.

**The active done file.** Session start — after a start, a `/clear` or a
compaction alike — carries the active done file first: its test, its state
and its next step (`mdllm done show .`). Active is `$MDLLM_DONE` if set, else
this worktree's choice (`mdllm done use . <id>`), else the one open done file.
Clear at a task boundary; compact only mid-task; either way the session
restarts from the file, not from memory.

**Closing.** A terminal status and `closed_as: finished` (the test passed and
the run is committed) or `closed_as: handed-over` (the work moved on; the
body names to whom). The floor checks the shape: a command, a full-commit
`agreed`, a named `agreed_by`, guards that exist, the four sections, and
`closed_as` on a closed one.

**Cost.** `mdllm done cost .` reports, per done file, the sessions, turns,
context per turn, tokens and cold-cache rewrites from the session
transcripts, and the share of handoff commits in its window — so an old way
of working and a new one can be compared on evidence, not on feel.

## Special Type: Example

For building pattern libraries and teaching LLMs domain-specific reasoning, create things with `type: example`. See `example-things.md` for the full specification, including the frontmatter template, when to use examples, and why examples work better than rules for inductive LLM learning.

## Multi-Level Context Windows

The same thing file can be loaded at three granularities: metadata only (broad landscape scan), metadata + relationships (graph traversal), or full context (deep work on a specific thing). See `read.thing.md` for the complete loading strategy, decision guidance, and examples.

## Why This Structure Works

- **Parseable:** The YAML is reliable for the agent to extract structure
- **Flexible:** New fields can be added without breaking anything
- **Composable:** Every thing relates the same way, enabling graphs and trees
- **Narrative:** The body keeps the human reasoning and context intact
- **Emergent:** The schema evolves as your life evolves
- **Scalable:** The same files work at multiple levels of granularity
