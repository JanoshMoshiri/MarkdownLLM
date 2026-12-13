---
id: workflow-state-specification
type: specification
status: evolving
version: 0.10
created: 2026-06-15
linked_things:
  - id: thing-specification
    relation: extends
  - id: coordination-claim-specification
    relation: complements
  - id: interface-specification
    relation: complements
  - id: git-workflow-specification
    relation: complements
  - id: provenance-specification
    relation: complements
  - id: orchestration-specification
    relation: complements
  - id: workflow-run-is-the-decomposition-principle-applied-to-processes
    relation: informs
  - id: workflows-emerge-from-use-2026-10-07
    relation: references
    notes: "The ruling behind Carrier Binding and Workflows Emerge From Use: the process is implicitly defined through usage, written organically, and the work is the run."
  - id: workflows-emerge-from-use
    relation: references
    notes: "The plan that builds the carrier binding and the emergence lifecycle."
---

# Workflow Run-State

## What This Specifies

The framework models **knowledge state** richly — insights, conflicts, decisions, provenance, orientation, belief revision. It barely modelled **workflow state**. Workflows existed only as *definitions* (prose in a `*-workflow.skill.md`, the role-skill layout of the time); there was no representation of a workflow *run* — the state of a multi-stage, multi-session process *instance* as it advances. Run-state had to be reconstructed by hand each session.

This spec adds run-state as two framework-reserved types:

- **`workflow-definition`** — the reusable process skeleton, with its stages expressed *as data* (not prose) and the transitions allowed between them.
- **`workflow-run`** — one live instance advancing through a definition: a cursor into the stage set, an advisory coordination claim, and a resume narrative.

It is a deliberately **narrow** primitive. Almost everything is inherited from `thing.md`; the proof it is genuine is how little it adds. If a draft of this grows large, it has smuggled in things that already exist.

## The Reframe: Decomposition Applied to Processes

Do not read this as a free-standing invention. It is the **decomposition principle of `thing.md` applied to processes.** A run is the *instance* of a workflow *definition* — exactly the `template-for` / `instance-of` pair the decomposition section already governs.

Today, a workflow definition living as prose inside a skill *violates* that principle: the skeleton and the (non-existent) instance are fused, so run-state smears across session notes and a pile of related things. Separating the definition from the run finishes the decomposition. The cursor, claim, and resume point are what the *instance side* legitimately needs that no prior instance-thing did.

**A note on the pointer.** Conceptually this is the `template-for`/`instance-of` relationship the decomposition section describes. *Mechanically*, the run carries the pointer as a singular structural field — `definition:` — not a `linked_things` relation. This follows the `parent` precedent: a singular, load-bearing pointer that the floor must resolve to exactly one target earns its own field rather than living as a relation the floor has to scan and filter. The decomposition principle still justifies the *separation* (definition and run are two things); the field is just how the instance names its template.

## Why It Is a Primitive (running the framework's own razor)

**Reducible — inherited, not reinvented:**

- It is a thing (`thing.md`): frontmatter + body, one identity, one reason to change.
- It accrues decisions with pinned inputs (`provenance.md`: `linked_things` → `type: decision`).
- It commits at stage transitions (`git-workflow.md` meaning boundaries).
- It names its definition with a structural `definition:` field, modelled on `parent` — the framework's existing pattern for a singular load-bearing pointer.

**Irreducibly new — what earns primitive status:**

1. **The cursor — `current_stage`.** A pointer into an externally-defined, possibly-looping sequence. `status` models a thing's *own* lifecycle and cannot also carry "position N in a process defined elsewhere" without meaning two different things across domains (a cohesion violation). The two are distinct fields.
2. **The per-instance resume point.** Session orientation does this at *domain* granularity (open-loop things, surfaced by the orient view); nothing did it per-run. It lives in the run's **body**, not a field.

(A third candidate — the **coordination claim** `held_by` — turned out *not* to be workflow-specific: it is a general advisory-claim convention that belongs to any contended singleton, so it has been decomposed out into its own micro-spec, `coordination-claim.md`. A `workflow-run` simply *uses* it.)

## `workflow-definition` — The Structured Skeleton

A definition is a thing whose stages are **enumerable as data**, because `current_stage` can only mean something mechanically if the stage set is machine-readable. A real pipeline is rarely linear — iteration loops and backward passes make it a graph with cycles — so the definition expresses *allowed transitions*, not a sequence.

```yaml
---
id: <process>-definition
type: workflow-definition
status: stable          # reserved vocab: draft | evolving | stable | deprecated
created: <ISO-date>
stages:
  - id: intake
    to: [triage]
  - id: triage
    to: [research, intake]      # may loop back
  - id: research
    to: [draft]
  - id: draft
    to: [review]
  - id: review
    to: [draft, done]           # rework loop, or finish
    actor: reviewer             # optional — who ACTS here (see below)
  - id: done
    to: []                      # terminal — see the convention below
---
```

The definition carries no link back to its runs: a definition has many runs, and each run points *up* to it via its `definition:` field, exactly as children point up to a `parent` rather than the parent enumerating children.

- **`stages[].id`** — the stage set. The cheap mechanical fact: `run.current_stage` must be one of these (floor-checked — see Division of Labour).
- **`stages[].to`** — the directed edges out of each stage. Whether an authored edge exists for an old→new cursor move is a mechanical fact; whether the work deserves that move remains semantic.
- **`to: []` means terminal — by definition.** An empty edge list is the explicit marker of a terminal stage, not "edges not written yet." A definition with a non-terminal stage whose edges are genuinely unfinished is simply a draft the author has not completed; there is no ambiguous third state. (If a future definition-completeness linter is built, this is the rule it enforces.)

The body holds what the stages *mean* — entry/exit criteria, what each stage produces, and who acts. **"Who acts" is two declarations, not one:** who or what *performs* the stage (a person, an agent, deterministic automation, or a hybrid sequence — execution responsibility) is declared separately from who may *authorise* its transition or accept its output (gate authority). A hybrid stage may be machine-executed but human-authorised; an agent may prepare a decision it is forbidden to accept; the same definition may be executed by different modalities over time without its business meaning changing. Gate authority stays proportionate prose in the body; the execution half became data on 2026-09-19, when this paragraph's own condition was met (see `stages[].actor`). That prose is the definition's reason to change; the run never edits it.

### `stages[].actor` — execution responsibility, as data

A stage may name the role that acts at it:

```yaml
stages:
  - id: drafting
    to: [reviewing]
    actor: writer
  - id: reviewing
    to: [drafting, cleared]
    actor: reviewer
  - id: triage
    to: [done]
    actor: [writer, reviewer]   # a stage two roles may act on
  - id: approved
    to: []                      # terminal; nobody acts *at* it, so no actor
```

**Optional, and silent when unused.** A definition that declares no actor is
untouched by this field and always will be — the field is a promotion of an
existing fact, not a migration. The floor shape-checks a declaration only
where one exists: an actor is a role name, or a list of role names, and an
empty or non-name declaration is an Error because it is a table nothing can
consume. Membership of a *role argument* against these names belongs to the
consumer, not here; a definition is not wrong for declaring an actor nothing
currently watches for.

**Why it earned the promotion.** The condition above is not a formality. It
was met by two live workflow definitions running a two-instance turn-taking
loop, where three shell watchers had the role → stage table hardcoded in
`case` statements. The role was already machine-consumed; it was consumed
from bash, outside the definition that owns it, on one operating system's
shell. Naming it here changes nothing an agent must *do* — it moves a table
that already existed into the thing that already governed it.

**What an actor is not.** It is **not gate authority.** The distinction above
is the whole reason this field covers only half of "who acts": a stage may be
executed by an agent and authorised by a human, and collapsing the two would
let a declaration read as permission. `actor` says who acts; it never says
who may accept the result. The standing boundary is unchanged — an
irreversible act stays with the human, and no frontmatter field relocates it.

### `stages[].skill` — the procedure a stage wants, by name

A stage may name the workspace skill whose steps it follows (operator ruling
`skills-as-skills-2026-12-13`, Q2):

```yaml
stages:
  - id: triage
    to: [fix, closed]
    skill: triage-a-bug          # one name
  - id: fix
    to: [review]
    skill: [write-a-fix, log-a-bug]   # or a list, as with actor
```

**What it is.** A pointer from a step of a process to the small, standard
Agent Skill (`skills/<name>/SKILL.md`, `thing.md` → skill) that holds that
step's procedure. The definition keeps the *process* — stages, edges, gates;
the skill keeps the *how* of one step. Neither restates the other.

**What the floor checks.** The shape (a name or a list of names, as `actor`)
and that every name **resolves** to a skill of the workspace — an unresolved
name is an Error, because a stage that points at nothing is a step nobody
can follow. Optional and silent when unused: a definition with no `skill:`
is untouched.

**What it does.** The session-start digest names the current stage's skill
beside each open run (for example "— at `triage`, skill `triage-a-bug`"), so the
session that resumes the run loads the right procedure without being told
twice; a harness also offers the skill by its own description when the task
matches. A skill used while doing a stage's work is recorded as any other
use is — `skills_used` on the thing written, or a `Skill:` line in the commit
(`write.thing.md`) — and `mdllm skills used` reads it back.

**What it is not.** Not gate authority and not an actor: it names *how*, never
*who* or *who may accept*.

## `workflow-run` — The Live Instance

```yaml
---
id: run-<instance>
type: workflow-run
status: active          # reserved vocab: active | paused | completed | abandoned
created: <ISO-date>
definition: <process>-definition        # the structural pointer to the definition
definition_commit: <full-sha>           # optional: the committed revision governing this run (see Revision Binding)
current_stage: research                 # MUST be a stage id in the definition
held_by: <operator-or-agent-id>         # advisory claim (coordination-claim.md); omit when unheld
linked_things:
  - id: decision-<some-call>
    relation: informs                   # accrued decisions (provenance)
---

# Run: <human title>

## Where This Is
One paragraph: the current stage, why it is there, and what the last
transition was. This is the resume point — written so the next session
reads its state rather than reconstructing it.

## Next
The immediate next move and what it is blocked on, if anything.
```

Field discipline:

- **`definition`** — the structural pointer to the `workflow-definition` this run instances. Singular and required; the floor resolves it to read the stage set.
- **`definition_commit`** — optional but recommended: the full SHA of the committed revision whose definition governs this run (see Revision Binding). Transcribed from the log, never recalled.
- **`current_stage`** — the cursor. Changing it *is* a stage transition; commit it at that boundary.
- **`held_by`** — the advisory coordination claim defined in `coordination-claim.md`; not a lock. Omit (or clear) when the instance is unheld.
- **`status`** — the run's *own* lifecycle, orthogonal to `current_stage`: `active`, `paused`, `completed` (only once a terminal stage is reached), or `abandoned`.

**Blocked-ness lives on the work, not the cursor.** There is deliberately no `blocked` run-status. A run is a *pointer* into a process; it is `active` whenever it is live, even while the underlying work is stuck. Blockage is a property of the *work things* the run coordinates — its members, the things that declare they realise it (see Activation and Fulfilment → Membership) — a `task` blocked on a dependency, a deadline overdue. Read it there, not from the cursor. This keeps the run tiny and stops two things from claiming the same fact.

## Revision Binding

A definition is a mutable thing; a run is an execution of **one committed
version** of it. `definition: <id>` proves identity; it cannot prove which
procedure version was actually followed, and a repeatable process is not
provably repeatable without that. So a run may pin it:

- **Set at creation** to a commit whose tree carries the governing
  definition — transcribed from the log, never recalled (field evidence,
  2026-08-26: a pin written from memory shipped with a wrong tail the
  same day this section was designed).
- **Stay-pinned is the default.** A definition change never moves a live
  run. New runs bind to the revision approved at their creation — which
  is exactly the controlled-change shape a repeatable loop needs:
  completed records stay bound to the revision they followed; the next
  demand's run starts on the approved one.
- **Migration is deliberate:** a commit that changes `definition_commit`
  and nothing else on the run — its own meaning boundary, with its
  reasoning in the message. Restart and abandonment are not migrations;
  they use the existing statuses.
- **The self-authorization guard.** One commit changing both
  `definition_commit` and `current_stage` on the same run is rejected
  outright: a run must never authorize its own move by choosing a
  friendlier revision. This mirrors the standing rule that a definition
  migration and a cursor advance are separate commits — the binding
  mechanism must not become the bypass of the check it strengthens.
- **Resolution is rename-proof.** The floor reads the definition at the
  pinned commit by its current path, falling back to locating the id in
  the pinned tree — a definition file that has moved since (the
  methodology's own promotion to the spec layer is the live precedent)
  does not break its runs' pins.
- **Unpinned runs are legal** and keep the prior-committed-definition
  semantics. A *live* unpinned run draws an Info advisory naming the
  adoption remedy; a terminal one does not, because a finished run cannot
  adopt — retro-pinning it would assert a reconstruction, and an
  advisory whose remedy is unperformable only teaches the operator to
  ignore advisories. Nothing here is retroactive.
- **Cross-domain:** a run instancing an imported definition pins its
  local mirror's commit; the source content is already pinned by the
  reference triple, and the floor still skips what it cannot see.

## Activation and Fulfilment

The operating model says each demand is instanced as a run. These are the
semantics that make that chain checkable end to end — on existing
references only, no new artefact type:

- **Initiating evidence.** The demand that instanced a run is pinned in
  the run's `informed_by` at creation (id + full SHA). A self-initiated
  run — routine maintenance, a sensor's own cadence — may carry none;
  that is legal and stated, not a gap.
- **Produced evidence.** Durable outputs a run creates carry
  `informed_by` naming the run (id + commit). The chain
  demand → run → output is then walkable in both directions through the
  existing reverse-provenance index.
- **Fulfilment.** Whether the terminal output satisfies the initiating
  demand is judged at the definition's terminal stage and recorded in
  the run's closing narrative. The floor checks link *presence* at most
  (advisory); adequacy is judgement and stays so.
- **Membership.** A thing that is this run's realisation declares it with
  `linked_things: {id: <run>, relation: implements}` — *I am this run's
  realisation.* That edge, and no other, is what the floor reads when it
  needs a run's members (`mdllm watch --run`; `standing-watch.md` → Scope).
  It is distinct from `informed_by` naming the run, which is provenance —
  where the thing came from — and the two can diverge: a thing produced
  under one run can be the realisation of another. Membership is function,
  not origin (`run-membership-is-realisation-2026-09-22`). A thing may
  realise more than one run; the edge is a relation, not a singular pointer,
  for that reason.

## Carrier Binding — When the Work Is the Run

A `workflow-run` is a pointer the work does not carry: someone has to create
it and advance it beside the work itself. The estate measured what that
costs. Of 25 explicit runs that moved more than once, 16 made every move on
one day, as bookkeeping after the fact; the busiest loops in the estate ran
through the statuses of the documents and tickets being worked, and their
definitions had no run at all; three definitions written from observed
practice got no run the next time that work happened. When the work already
travels through one type of thing, that thing is the run.

A definition may bind to that type:

```yaml
---
id: specification-loop
type: workflow-definition
status: evolving
carrier:
  type: design-spec          # the thing type the work travels through — or a list,
                             # when one loop runs through several types
  map:                       # optional: carrier status -> stage id, where they differ
    draft: drafting
stages:
  - id: drafting
    to: [review]
  - id: review
    to: [drafting, cleared]
  - id: cleared
    to: [ruling]
  - id: ruling
    to: [approved, drafting]
  - id: approved
    to: []
---
```

- **Every thing of the carrier type is a run of this definition**, its stage
  read from its `status` through the map (identity where the map is silent).
  A status that maps to no stage is outside the workflow for now — paused,
  blocked, parked — not a departure. Mirrors (`origin: external`) are their
  source's runs, not this workspace's.
- **One type, one binding.** Two live definitions binding the same carrier
  type make a thing two runs of two processes at once; the floor refuses it.
  That refusal is also what keeps an inferred workflow from displacing an
  authored one (see *Workflows Emerge From Use*).
- **The history is the commit log, as for any run.** A carrier thing's
  status moves are its stage moves; nothing is duplicated into a run thing.
- **A departure is information, not an error.** A status move the
  definition's edges do not declare is read from history and reported — the
  practice moved, or the work slipped — and the reckoning routes it. The
  carrier's own status vocabulary is the domain schema's and is already
  validated; the binding describes the path, it does not gate the work.
  Explicit `workflow-run` things keep their edge check unchanged.
- **Explicit runs and a carrier do not mix.** A run thing pointing at a
  carrier-bound definition counts its work twice; the floor warns.

## Workflows Emerge From Use

A workspace's process exists before anyone writes it down, and in most
workspaces nobody does. The operator's ruling
(`workflows-emerge-from-use-2026-10-07`): the process is implicitly defined
through usage; turning it into a workflow is worth doing because an agent
following written steps repeats the work with less interpretation and less
variance, possibly on a smaller model; and it should happen organically, so
the person working never has to notice. Five beats, with the split the walk
and the reckoning use.

1. **Emerge — the floor finds, the agent writes.** `mdllm workflows
   --emergent` reads the commit stream once: per domain type, the status
   transitions things have actually made, the dominant paths and how many
   things travelled each. A candidate is a path of three or more stages
   travelled by enough things, each across more than one day — moves made
   all on one day are bookkeeping and do not count — on a type no definition
   binds. Generic lifecycles (not-started, in-progress, completed, and the
   like) are not workflows and are not proposed. Where nothing repeats, the
   answer is none, and that is the expected answer in a quiet workspace. The
   agent writes the candidate as a `workflow-definition` marked `origin:
   inferred`, bound to its carrier, its stages and edges from what was
   observed, and per stage what to do, what to produce and what to check,
   drawn from what the record shows was done. Nobody is prompted; the digest
   carries one line.
2. **Bind** — as above: the work is the run, from the moment it is written.
3. **Follow.** The workspace's entry file carries a generated block naming,
   per bound type, the workflow to follow and its stages. An agent about to
   move a carrier thing reads the definition's steps first. This is the
   repeatability the workflow exists for, and it does not depend on the agent
   remembering to look.
4. **Evolve.** A departure from an inferred workflow is the agent's to judge:
   the practice moved, so revise the workflow within the walk's bounds; or
   the work slipped, so say so. A departure from an authored workflow is the
   operator's.
5. **Dissolve.** An inferred workflow nothing has moved through within its
   interval is let go by the reckoning (`session-memory.md` → The
   Reckoning). Workflows come from use and go with disuse.

**Authored and inferred.** A workflow the operator crafts deliberately is
authored (`origin: stated`, the default): the agent follows it and never
rewrites it, and nothing dissolves it unasked. An inferred workflow is the
agent's to keep current. Two lines hold for both:

- **The agent never invents a human gate and never removes one.** A stage at
  which the operator approves or rules is marked as theirs in the body, as
  gate authority always is (see *`stages[].actor`*). If practice skipped it,
  the inferred workflow keeps the stage and the skip shows as a departure.
- **An inferred workflow never replaces an authored one.** One type, one
  binding: the floor refuses the second.

**Skills are what emergence reads next.** The commit stream shows how
things moved; the record of skill use (`skills_used`, `Skill:` lines — read
by `mdllm skills used`) shows which procedure moved them. A step that keeps
being done with the same skill is the evidence for writing that skill into
the stage (`stages[].skill`) when the workflow is written or revised; a skill
nothing uses is a candidate to let go. Emergence itself does not yet read
this record mechanically — the record is kept first, so that there is
something to read when it does.

Built by `workflows-emerge-from-use`; the phases record what is live.

## What Not to Duplicate

- **No `stage_history` array.** The history of `current_stage` changes *is* the commit log — git is the event stream (`git-workflow.md`). Frontmatter holds the present cursor; git holds the path.
- **No reverse link from the definition.** Runs point up via `definition:`; the definition does not enumerate its runs.
- **No resume field.** The resume narrative is the body.
- **No run thing for a carrier-bound workflow.** The carrier thing is the run; a run thing beside it says the same thing twice.

Keep that discipline and the run thing stays tiny — the tell that the primitive is clean.

## Division of Labour: Floor vs Agent

This follows the framework's standard split (`validate.thing.md`):

| Check | Owner | What |
|---|---|---|
| `definition` resolves, and `current_stage` ∈ its stage set | **floor** (mechanical) | Pure referential integrity — the same class as "`linked_things` targets must exist." Enforced now: `mdllm validate` errors on a missing `definition`, an unresolved one, a `definition` that is not a `workflow-definition`, or a `current_stage` the definition does not declare. |
| `stages[].actor`, where declared, is a role name or list of them | **floor** (mechanical) | Shape only, and only where the optional field is present. A declaration that cannot be consumed is an Error; a definition that declares no actor draws nothing. Whether the named role is the *right* one to act is the definition author's judgement. |
| Which things are a run's members | **floor** (read) | The things declaring `linked_things: {id: <run>, relation: implements}`. No new check — the edge is ordinary `linked_things`, already validated for shape and resolution. Consumers read it (`mdllm watch --run`); whether a thing *should* realise a run is the author's judgement. |
| Does the prior definition declare this old→new edge? | **floor** (mechanical) | At pre-commit, compares the frozen index candidate with `HEAD`. For an unpinned run the governing edge list comes from the prior committed definition; for a pinned run it comes from the **pinned revision's** definition. Either way the candidate cannot authorize its own move by rewriting the graph. A definition migration and cursor advance must be separate meaning-boundary commits. New runs have no prior transition and are allowed. |
| `definition_commit` resolves, and its tree carries the definition | **floor** (mechanical) | The pin names a real commit in this repository whose tree contains the governing definition (current path first, id-scan fallback). For a pinned run, `current_stage` membership is read from the pinned revision. |
| One commit changes both `definition_commit` and `current_stage` | **floor** (mechanical, Error) | The self-authorization guard: rejected outright, regardless of whether the move would be legal under either revision. |
| `carrier` shape; its map's values are stages; one live definition per carrier type | **floor** (mechanical) | Error on a malformed binding or a second live binding of one type; Warning on explicit runs of a carrier-bound definition. |
| A carrier thing's stage, and its departures | **floor** (read) | `mdllm workflows`: the stage read from status through the map; a status move the edges do not declare, read from history and reported, never refused. |
| Which paths the record supports as a workflow | **floor** (read) | `mdllm workflows --emergent`: observed transitions, dominant paths, support across days, candidates with evidence, an honest none. |
| Writing an inferred workflow; its steps; revising it on a departure | **agent** | Organic, no prompt; within the walk's bounds; never inventing or removing a human gate. |
| A departure from an authored workflow | **operator** | The residue: the agent follows and never rewrites what the operator crafted. |
| Should the run advance now? Should it migrate? | **agent** (semantic, Layer 2) | Judges stage exit criteria, evidence, authorization, and whether the work deserves the mechanically-permitted move — and whether a definition change warrants migrating a live run at all (stay-pinned is the default). |

Both membership and edge existence earn their place because each is a finite lookup over declared data, not judgement. A typo'd `current_stage` and an undeclared transition are the same honour-system hole at adjacent moments. The floor therefore compares the exact candidate tree to the prior commit and rejects an edge the prior definition does not declare. It does **not** infer entry/exit criteria, decide whether evidence is adequate, or advance a run; those remain Layer 2. (Cross-domain case: when the `definition` lives in another corpus the floor cannot see, membership remains unresolvable and is skipped rather than fabricated.)

## Concurrency and Coordination

Run-state decomposition is most of the concurrency answer, not a separate workstream:

- **Different instances → different files.** Two operators working two different runs touch two different files; git merges them without thought. The old hazard — a single-writer domain-level singleton (the retired `continuity.md` was one) — is decomposed away.
- **Same-instance contention** is rare and small. A `workflow-run` carries the advisory `held_by` claim defined in `coordination-claim.md` — a committed, visible "who holds this," read and respected by convention, not a distributed lock. The claim convention is general (it applies to any contended singleton), which is why it lives in its own spec rather than here; this spec only declares that a run *uses* it.
- **Git stays the system of record.** It is the audit trail. If a separate coordination layer is ever introduced for true runtime concurrency, treat it strictly as coordination and checkpoint its state back into the committed run-state thing at every meaning boundary. The durable schema is the contract — designed once, shared by a purely-local domain and any future coordinated deployment.

## Hand-off (interface.md)

A run produces deliverables, and those deliverables become another domain's inputs — a cross-domain hand-off. This is the case that argues for *reserving* the type rather than leaving it a domain pattern: any consumer that must read `current_stage` from outside the domain needs fixed semantics. (See the cross-domain hand-off gap in the review; the run is its first concrete use-case.)

## Maturity Path

Mature this on the framework's **reserve-but-draft** ladder — now one rung up, at **reserved-and-evolving**:

1. The originating idea is captured as `workflow-run-is-the-decomposition-principle-applied-to-processes` (`type: insight`).
2. The types are *reserved* (fixed status vocabularies, built into the floor) so cross-domain consumers can rely on the semantics — held since they were first reserved.
3. Exercised on a real domain. Beyond the `examples/life-manager/` demonstration pair (a renovation process + a live run), the primitive is now in active use in a live domain — which is what promotes this spec from `draft` to `evolving`. Remaining hardening (for example, a definition-completeness linter) lands as that use reveals the need.
4. The floor's referential and transition-shape checks are **enforced**: `definition` resolves; `definition_commit` resolves when present; `current_stage` belongs to the governing revision's stage set; and an existing run's candidate move follows an edge declared by that revision (the pinned revision, or the prior committed definition for a legacy run). What stays with the agent is transition *merit*: whether exit criteria and authorization justify using that edge.

A type being reserved but undeployed in most domains is expected: it is exactly how the framework treats `conflict`, `retrospective`, and `index`. "Spec when foreseeable, deploy when felt" means primitives are *available*, not mandatory. A recipe domain never minting a workflow run is no different from its never minting a conflict.

## Relationship to Other Specifications

- **thing.md** — This extends the decomposition principle to processes (definition and run are separate things); the run names its definition with a structural `definition:` field modelled on `parent`.
- **coordination-claim.md** — Defines the advisory `held_by`/`held_until` convention a run uses for same-instance contention; general, not workflow-specific.
- **git-workflow.md** — Stage transition = checkpoint boundary; the commit log is the run's `stage_history`.
- **provenance.md** — A run's accrued decisions are `type: decision` things linked from it, inputs pinned to commits.
- **interface.md** — A run produces deliverables on hand-off; the cross-domain consumer reads `current_stage`.
- **orchestration.md** — A domain may bind reasoning to stage transitions (a domain hook point), but the run-state thing works without orchestration.
- **session-memory.md** — The reckoning dissolves an inferred workflow nothing moves through and routes departures; emergence and dissolution are the two halves of the workspace learning its own process.
