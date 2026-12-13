---
id: git-workflow-specification
type: specification
status: evolving
version: "1.19"
created: 2026-05-19
linked_things:
  - id: llm-driven-systems-manifesto
    relation: implements
  - id: estate-git-sync
    relation: informs
    notes: "The Machine Axis section — sync-before-orient, ff-only inbound, publication debt — landed from this plan"
  - id: divergence-is-an-unrouted-decision
    relation: references
    notes: "The inbound rule: a non-fast-forward state is a decision owed, never a mechanism's merge"
  - id: thing-specification
    relation: complements
  - id: interface-specification
    relation: complements
  - id: write-thing-specification
    relation: complements
  - id: validate-thing-specification
    relation: complements
  - id: derived-index-specification
    relation: complements
  - id: autopush-requires-explicit-authority
    relation: implements
    notes: "Supersedes the default-on publication rule: only literal true authorizes a send; absent, malformed, and false are off."
---

# Git Workflow

<!-- kernel -->
**The commit is the moment state becomes real** — on this machine; publication (push/fetch) makes it real to the estate. Working directory = draft; commit = local truth. Triggers, orientation, and audit are *defined over* committed state — the evaluators read the tree as it stands, and the `post-write:commit` invariant is what makes tree and HEAD coincide; a fired trigger on a dirty tree evidences a discipline breach, not committed state.

**Multi-machine sync:** sync before orienting — automatic `mdllm estate-sync` is fetch + `pull --ff-only`, bounded, never prompting, and degrades offline to "orienting from last-fetched state" so lifecycle startup does not block. When the operator explicitly asks for fresh manual state, `mdllm estate-sync --require-fresh` turns any cached or unresolved outcome into a nonzero approval/routing signal. Divergence is reported (`DIVERGED (+a/+b)`), never resolved — routing it is the operator's decision. The sync walk never pushes, never auto-merges, never resets. A host-selected task checkout may set clone-local `mdllm.sync=observe`: the walk fetches and reports its state, but does not move the host's HEAD; the task's selected revision is the reference for that session.

**Publication:** the autopush leg (post-commit hook) publishes a floor-validated commit **only** when the owning repo declares literal `git: autopush: true`. False, absent, malformed, or unknown policy is off; publication authority never comes from silence. Clone-local `mdllm.publication=pr` (host PR) or `manual` (separate human publication) restrains automatic sends without changing that declaration; no clone-local value grants authority. A cloud secondary clone may also record `mdllm.cloud.branch` from its manifest: automatic publication refuses a different checked-out branch even if the owning declaration is true. Bounded, never forcing; a rejected push is divergence on the push side — surfaced, never resolved. Release surfaces (the framework root's public repo) declare false, so a release publish stays the human's deliberate act. Session end reports publication debt (`estate-sync --status`) — under explicitly enabled autopush, an anomaly report.

**Turn-taking is publication, not commit.** Where two instances take turns through the repository, a turn has not passed until its new state is visible on the remote — confirm from the ref, never from the local clone. A commit can succeed while its push is rejected, and the committing side then holds every local indication that it handed over while the other side sees nothing; neither is wrong and nothing reports an error. That is silence indistinguishable from *nothing moved*. An instance that cannot publish its turn is blocked and says so; it never resolves the divergence to get unstuck. The watch says so on the side that can see it: `mdllm watch` reads its own clone's branch against the ref and wakes that role for a turn that never left — pull, merge, push again — while the floor itself never merges (`loop-turns-self-heal-2026-09-23`).

**Commit at meaning boundaries:** thing created · status transition · write-session unit · validation fixes · session end (nothing left uncommitted across sessions).

**Message format:** `action: description` of the *domain state change* — `create: vat-return-2026-q1`, `complete: data-collection → unblocks quarterly-review`, never "modified 3 files". Git log is the domain's event stream and telemetry (velocity reads it directly; no index needed).

**Autocommit:** per `git.autocommit` in AGENTS.md frontmatter. Always commit to the owning repo — walk up to the nearest `.git`.
<!-- /kernel -->

## What This Specifies

This document defines how git is used within the LLM-driven systems framework — not just as backup or version control, but as the **state machine** that makes things persistent, auditable, and reactive.

The manifesto establishes *why* git (versioned, portable, transparent). This document establishes *how* git operates within a domain: when to commit, what commit messages mean, who commits, and how git history becomes the event stream that drives triggers and session orientation.

## Git As The State Machine

In a traditional application, writing to the database is the moment state becomes real. A user clicks "save," the database updates, and the new state is persisted.

In this framework, the **commit** is that moment.

Everything before the commit is working state — files on disk, modifications in progress, things the agent has created or changed but not yet persisted. Everything after the commit is truth — versioned, diffable, auditable, rollbackable.

This distinction matters because:

- **Triggers are defined over committed state** — the evaluator reads the working tree as it stands; the `post-write:commit` invariant is what makes tree and HEAD coincide (see §With trigger-specification.md — the tool does not consult HEAD, and a fired trigger on a dirty tree evidences a breach, not committed state)
- **Session orientation reads committed history** — When the agent loads at session start, it looks at what commits have happened since last session to understand what changed
- **Audit trails require commits** — A change that was never committed never happened, from the system's perspective
- **Rollback operates on commits** — If the agent makes a bad change, you can revert the specific commit that introduced it

The working directory is draft. The commit is publication.

## When To Commit

Commits should happen at the boundary where domain state changes meaning. Not after every keystroke (noise), not once a day (lost granularity). Each commit should answer: **"What changed in my domain and why?"**

### Natural Commit Points

**After a thing is created**

A new thing exists in the domain. That's a discrete, meaningful state change. Commit it.

```
create: quarterly-review-prep (task, high, due 2026-06-15)
```

**After a status transition**

Status changes are the most significant events in the system. They're what triggers watch for. They represent real progress, real blockers, real decisions. Commit each one.

```
complete: data-collection → unblocks quarterly-review-prep, stakeholder-feedback
```

```
block: design-review — waiting on stakeholder availability
```

**After a write session**

The user asked the agent to do something that modified multiple things — reorganise priorities, break down a project, batch-update statuses. Those changes form a logical unit of work. Commit them together.

```
reprioritize: 3 tasks elevated to high, 2 deferred to next quarter
```

```
split: project-redesign → 4 subtasks created
```

**After validation and fixes**

The agent ran validation, found issues, and fixed them. Commit the fixes as a unit.

```
validate: fixed 2 broken links, added missing status field to task-budget
```

**At session end**

Two distinct things happen here, and for ten releases this section described only the second:

1. **The session-end ritual's closing commit** — the routine act. A harvested
   session closes with a `session-end:` commit carrying the harvest,
   dispositions, and open-loop updates (session-memory.md Step 6). This is the
   delimiter `mdllm worklog` groups sessions on and the window
   `session-start`'s flip-surfacing reads from — it is *expected*, not an
   anomaly.
2. **The uncommitted-changes sweep** — the safety net inside that commit. The
   `post-write:commit` hard hook is the invariant, so a compliant session has
   nothing stray left; anything found anyway (a hook that couldn't fire, an
   interrupted session, a missed write) is swept into the closing commit and
   *named* — finding stray changes is the breach signal worth noting, never
   the definition of `session-end:`.

```
session-end: 2026-08-09 — harvest sealed; swept one stray edit to X (post-write breach, noted)
```

### The Rule

**One commit per meaningful state change.** If you can describe what changed in a single sentence that makes domain sense, that's one commit. If you need two sentences about unrelated changes, that's two commits.

## Commit Message Conventions

Commit messages in this framework are not about files — they're about domain state. They should be readable by a human scanning `git log` and by an agent evaluating what happened since last session.

### Format

```
<action>: <description>
```

### Actions

| Action | When | Example |
|--------|------|---------|
| `create` | New thing created | `create: quarterly-review-prep (task, high, due 2026-06-15)` |
| `complete` | Thing marked completed | `complete: data-collection → unblocks 2 things` |
| `update` | Thing metadata or narrative changed | `update: project-redesign — revised scope and timeline` |
| `block` | Thing became blocked | `block: design-review — waiting on stakeholder input` |
| `unblock` | Thing unblocked | `unblock: quarterly-review-prep — dependencies resolved` |
| `reprioritize` | Priority changes across things | `reprioritize: 3 tasks elevated to high` |
| `split` | Thing broken into sub-things | `split: project-redesign → 4 subtasks` |
| `merge` | Things combined | `merge: task-a + task-b → combined-task` |
| `cancel` | Thing cancelled | `cancel: legacy-migration — no longer needed` |
| `archive` | Finished things removed from the tree into git — the files `git rm`'d, one row each staged in `things/_archive.yaml` (pinning `archived_from`), the deployed indexes rebuilt; `mdllm archive --apply` or the reckoning's close stages it, and it commits alone, ahead of the close's other receipts (`thing.md` → Archiving) | `archive: 12 finished things into git` |
| `restore` | An archived thing checked back out from its pin because live work relies on it again — `mdllm archive --restore <id>`; the file returns and its register row goes. A link never restores; this is the deliberate act | `restore: retire-the-old-hook — the migration plan depends on it again` |
| `validate` | Validation fixes applied | `validate: fixed 3 broken links` |
| `session-end` | The session-end ritual's closing commit — harvest, dispositions, open-loop updates; the delimiter `mdllm worklog` groups sessions on and the window `session-start`'s flip-surfacing reads from. Stray uncommitted changes found at close are swept into it and named — finding them is a `post-write:commit` breach worth noting, not the row's definition (this row defined session-end as the anomaly case for ten releases while every other surface and the tool treated it as the routine closer — a review-loop finding) | `session-end: 2026-08-09 — the substrate reconciliation sealed and rolled out` |
| `framework` | Changes to skills, agent, or framework files | `framework: update write.thing.md — add trigger evaluation` |
| `decide` | A `type: decision` recorded — a ruling, in the operator's words where given | `decide: the framework agent closes settled cues — …` |
| `plan` | A `type: plan` opened, advanced, or closed; phase checkboxes moved | `plan: cue-carrier — Phases 1–5 ticked, Phase 6 open` |
| `reconcile` | A change-reconciliation pass sealed — the walk's edits, the cues answered | `reconcile: the dark-region walk — six prose enumerations …` |
| `fix` | A defect corrected in the floor, a test, or a surface it generates | `fix: the hook's block message stops advertising --no-verify` |
| `build` | A mechanism landed in the floor — new subcommand, type, or check | `build: the cue carrier — type: cue, mdllm cues, …` |
| `review` | An independent or external review recorded and dispositioned | `review: external conflict-lifecycle review — F1–F4 fixed, F5 open` |
| `record` | A fact set down that no other row fits — a postscript, a census, evidence | `record: the ratification's "not ratified" list is no longer current` |
| `harvest` | Insights extracted mid-session, outside the session-end ritual | `harvest: the insight promotes, and the half of its remedy that was declined says why` |
| `retrospective` | The retrospective ritual's commit — the thing, the scans, the dispositions | `retrospective: the floor's floor (2026-08-04 → 2026-08-27) — …` |
| `release` | The version bump — sentinel, CHANGELOG, re-pinned examples; the push is a separate human act | `release: 3.39.0 — a floor that could not see itself …` |
| `floor` | A floor change short of a new mechanism — a subcommand's new flag, a check's new case, a budget; `floor+spec` when the spec moves in the same commit | `floor: mdllm reckon --close — the mechanical band, then ten decisions a day` |
| `spec` | A specification revised with no floor change — a section added, a version bumped, the walk done on itself | `spec: change-reconciliation 1.6 → 1.7 — The Walk Runs On Detection` |
| `harness` | An adapter or lifecycle-hook change — one harness's projection of a floor contract | `harness: the commit gate runs where the commit lands` |
| `reckon` | The reckoning's mechanical band applied — the `--apply` receipt, committed alone; the dispatcher's tick writes this | `reckon: a plan with every box ticked → completed` |
| `cue` | A cue raised and answered outside a `reconcile:` pass — one subject, one verdict, cited | `cue: framework-map 2026-10-01 — not-inflection; the spec-edges block regenerated` |
| `advance` | A plan's phase moved without closing — the half-step `plan:` is too final for | `advance: public-docs-face-build Phase 2 — the switch is thrown` |
| `close` | A plan, sprint or hold closed on its stated condition | `close: 3.41.0 published — the vendor plan ends` |
| `correct` | A record amended to say what was true — a decision's wording, a wrong attribution | `correct: the three questions are the operator's and open; his leanings in his words` |

The set is a vocabulary, not a gate: `mdllm worklog` groups by whatever prefix
the stream uses, and the pre-commit hook does not read it. Rows are added when
a prefix has earned its place in practice — this table lagged the live stream
by ten prefixes for weeks (the 2026-09 retrospective's skill-coherence scan
caught it), and by eight more at the 2026-10 retrospective, which is the drift
`review-skill-coherence` exists to read and the rate at which it recurs. The
2026-10 stream also carried commits from a second seat — a contributor's
harness — with no `action:` prefix at all (`"feat:add-…"`, `Fix-domain-…`): a
convention anchored in interpretation reaches the seat that read it and no
other, which is one more reason the seat is declared (`mdllm seat`) rather
than inferred from a commit's style.

### Multi-Thing Commits

When a single action affects multiple things (a write session, a reprioritisation), list the key changes in the commit body:

```
reprioritize: Q2 realignment — 5 things updated

- quarterly-review-prep: medium → high
- budget-analysis: low → medium  
- legacy-docs: high → low (deferred to Q3)
- team-onboarding: medium → high
- office-move: paused → cancelled
```

### What Makes A Good Commit Message

- **Domain-level language** — "complete: data-collection" not "modify data-collection.md"
- **Consequence-aware** — "complete: data-collection → unblocks 2 things" tells you the impact
- **Scannable** — The first line tells the whole story; details go in the body
- **Consistent action verbs** — Use the standard actions so `git log` is parseable

## Who Commits

### The Pattern: Agent Commits Locally, the Declaration Decides Publication

The agent commits freely to the local repository after each meaningful state
change. The pre-commit floor validates every commit on the way in; the
post-commit **autopush leg** then publishes a floor-validated commit only when
the repo declares literal `git: autopush: true` in its AGENTS.md frontmatter.
False, absence, malformed YAML, or any other value means no send (full rules in
*The Outbound Rules: Autopush* below).

**Why this works:**

- **Granular history** — Each state change is a separate commit with a meaningful message
- **No friction** — The agent doesn't pause for human approval on every change
- **The floor gates, not diligence** — the pre-commit hook validates what
  enters history; autopush transports only what the floor passed
- **Rollback capability** — Individual commits can be reverted without affecting others
- **The deliberate act lives in an affirmative declaration** — literal
  `autopush: true` is the per-repo standing human instruction, made once and
  owned in config; silence carries no authority;
  what stays per-event is *routing non-clean outcomes* (a rejected push, an
  offline session), which surface as publication debt and are never resolved
  by force (`autopush-requires-explicit-authority`, which narrows
  `autopush-moves-the-deliberate-act`: declaration-level authority remains,
  but it must be affirmative)

**In practice:**

1. You ask the agent to update things
2. The agent modifies files and commits with structured messages; the floor
   validates at the commit boundary; explicitly enabled autopush publishes each validated commit
3. If something is wrong, revert the specific commit: `git revert <hash>` —
   history is append-only in both directions, so the correction is itself a
   published commit
4. On any repo without literal `autopush: true` (including release surfaces
   declaring false), you review
   and push deliberately: `git log --oneline -10`, then `git push`

### Alternative: Agent Stages, Human Commits

For users who want more control:

1. The agent modifies files and stages them (`git add`)
2. The agent suggests a commit message
3. The human reviews the staged diff, approves or adjusts the message, and commits

This adds friction but gives the human approval over every commit. Useful for sensitive domains (compliance, financial) where every committed change should be deliberately approved.

### What The Agent Should Not Do

- **Never push outside the declared publication mechanism** — publication is
  either the autopush leg acting on floor-validated commits after literal
  `git: autopush: true`, or an explicit human instruction for that push. False,
  absent, malformed, and unknown policies authorize nothing. Never push a repo
  that has not granted one of those two authorities; never push to *make*
  something true that reconciliation has not finished making true.
- **Never force-push** — History is sacred in this framework, and `--force`
  is structurally outside the autopush mechanism's vocabulary
- **Never amend published commits** — Once pushed, commits are immutable
- **Never commit credentials, secrets, or sensitive data** — Things may contain personal or regulated information; the agent should be aware of what's being committed

## The Machine Axis: One Corpus, Several Clones

The commit is the moment state becomes real — **on the machine that made it**.
The moment it becomes real *to the estate* is publication: the push that puts it
on the remote, and the fetch that brings it into every other clone. A domain
worked from two machines (local and cloud), or by two people, is one corpus
whose event stream is only whole on the remote. This section extends
commit-is-real across that axis; it invents nothing — git already solved
distributed state, and the framework only has to decide *when* to read it and
*who* resolves the one case git refuses to.

### Sync Is Orientation, Not Transport Convenience

Orientation reads committed state: velocity, triggers, verified flips, and the
audit all read `git log`. If the local clone is behind the remote, orientation
reads a stale event stream — silently. So a session in a multi-machine estate
**syncs before it orients**: fetch, then fast-forward, then load the kernel and
read velocity. This is what `mdllm estate-sync` mechanises and the
`session-start:estate-sync` hard hook (orchestration.md) schedules.

### The Inbound Rules

- **Fast-forward only** (`git pull --ff-only`). A fast-forward is pure
  transport of state that is already real elsewhere — safe to take silently.
- **Divergence is reported, never resolved.** If both clones committed since
  the last sync, the merge is a decision, not a mechanism
  (`divergence-is-an-unrouted-decision`): the tool reports `DIVERGED (+a/+b)`
  and the operator routes the resolution. Never auto-merge, never rebase
  automatically, never reset — a force-pushed remote surfaces as divergence
  too, and history stays sacred in both directions.
- **Bounded and degrading.** Sync attempts are time-boxed and never prompt
  (`GIT_TERMINAL_PROMPT=0`); offline or auth failure degrades to one advisory
  line — "orienting from last-fetched state" — and the session proceeds. A
  session start must never *require* the network (orchestration.md, the
  upward version check's doctrine, which this sharpens rather than violates).
  The advisory names the cause only where the evidence names it, and says
  `undiagnosed` otherwise. One case is named that the host itself blurs:
  GitHub answers "Repository not found" both for a repository that does not
  exist and for a private one the presented account cannot see, so on an
  https remote the line reads *not visible to the signed-in account* — with
  the active `gh` login and the other signed-in logins when gh's own config
  file names them offline — and suggests the switch. It never switches; the
  account is the operator's choice
  (`a-remote-fetched-before-and-not-found-now-is-a-credential-change`).
- **Lifecycle fallback and manual freshness are distinct.** Plain
  `estate-sync` is the non-blocking lifecycle form. When the operator
  explicitly requests fresh state, `estate-sync --require-fresh` returns
  nonzero for cached or unresolved outcomes so a restricted harness can route
  one-command network/filesystem approval. The flag grants no authority by
  itself; it makes the missing consequence visible to the authority layer.
- **History is part of the state.** Every reader of the event stream —
  velocity, stall lines, pin resolution, flip surfacing, conflict age —
  assumes the clone holds it. A shallow clone does not, and it fails by
  answering wrongly rather than not at all (148 false Errors and eleven hidden
  stalls in the first cloud session). The sync walk therefore completes a
  shallow clone's history as part of its fetch — transport of state already
  real, exactly the fast-forward argument — and reports `SHALLOW` when it
  cannot; `doctor` fails the floor and session-start says so before the
  figures it corrupts. A harness branch that arrives with no upstream is
  compared with its single same-name remote ref, read-only.
- **A dirty working tree is never touched.** Fetch is always safe; the
  fast-forward is skipped and reported. Session-end discipline (nothing left
  uncommitted) makes this rare; the guard makes it harmless.

### The Outbound Rules: Autopush

The mirror of the inbound rules, with an additional authority boundary: a push
of a floor-validated commit is mechanically simple transport, but it is still
a send. The mechanism may automate it only after the owning repo grants
affirmative standing authority. This preserves declaration-level automation
without treating missing or malformed policy as consent
(`autopush-requires-explicit-authority`).

- **Fail closed; opt in explicitly.** Only literal `git: autopush: true` in the
  owning repo's AGENTS.md enables the post-commit send. False, absence,
  malformed YAML, a non-boolean value, or an unreadable entry is off and
  `doctor` explains why. The deliberate act may move up a level — from each
  push to a standing declaration — but the declaration must exist and be
  affirmative.
- **Post-commit, post-floor.** The leg runs after the pre-commit floor has
  validated the commit; it transports what the floor passed. It never
  initiates a commit and never blocks one — a post-commit surface must not
  fail the commit it follows.
- **A clone may narrow authority.** A hosted PR workspace sets local Git config
  `mdllm.publication=pr`; an additional repository may use `manual`. The shared publication reader reports automatic sends
  as off without rewriting the domain's committed policy. Any unknown value
  also disables sends; no value can enable them. Removing the local setting
  restores the ordinary AGENTS.md decision. A deliberate one-shot publication
  still requires its own explicit human instruction and all branch guards.
  Cloud secondary clones also record their configured branch locally; the
  post-commit leg reports `wrong-branch` and refuses any other checkout.
- **Rejection is divergence on the push side.** A rejected push means the
  remote moved: an unrouted decision. Surfaced, never pull-rebase-retried,
  never forced — `--force` is structurally outside the mechanism's
  vocabulary. The commit stands as publication debt until the operator
  routes it.
- **Bounded and degrading.** Time-boxed, `GIT_TERMINAL_PROMPT=0`; offline or
  auth failure degrades to one advisory line and the debt shows in
  `estate-sync --status`.
- **Release surfaces keep the human.** A repo whose push is a *release* —
  consumed by outsiders, gated by judgement with no mechanical completeness
  check (the framework root's public repo) — declares `autopush: false`:
  an explicit statement that only a per-event human instruction may publish
  (`premature-publish-manufactures-discipline-eroding-urgency` stands
  unrevised).
- **The guarded one-shot path names the event authority.** `mdllm publish`
  observes the same fail-closed policy before contacting a remote. When
  standing authority is off, only the human's explicit instruction for that
  individual send licenses `mdllm publish --authorize-once`; an agent must not
  infer or self-grant the flag. The command then applies its real-default-branch,
  existing-remote-ref, fast-forward-only, and post-push verification guards.
  The one-shot flag does not mutate `AGENTS.md` or create standing authority.

### The Release Walk

A framework release is the one publication that stays fully human — and it
is also an **inflection by construction**: it changes definition surfaces
that the whole estate reasons from. The release ritual therefore runs the
four beats (change-reconciliation.md) on itself before the version is cut:

1. **Assimilate.** For each spec, tool surface, or generator string the
   release changes: `mdllm touchpoints <id>` for the declared edges, then
   the textual tier **estate-wide over the local clones** — grep the
   changed truth's phrasings across root and `domain(s)/*` (the
   repos-not-membranes precedent licenses the read; the results are
   ephemeral, never an index). Authored restatements in domain surfaces
   are part of the walk-set; they are exactly the touchpoints the refresh
   channel cannot reconcile mechanically.
2. **Walk.** Each touchpoint: consistent / revise / contradiction. Derived
   restatements (kernel blocks, generated sections) reconcile by
   regeneration — one generator edit collapses its whole class
   (`a-generated-surface-collapses-its-walk`). Authored restatements are
   judged one by one.
3. **Seal.** A doctrine change gets a `type: decision` that names what it
   supersedes; the CHANGELOG entry **records the walked set** — surfaces
   changed, touchpoints found, outcomes — so the next release inherits an
   auditable trail instead of an organic habit.
4. **Then publish.** The push to the public remote remains the deliberate
   act (`autopush: false` on release surfaces); the walk is what earns it.

When a walk keeps revisiting the same class of authored touchpoint, promote
that restatement into derivation — the corpus should get cheaper to
reconcile as it ages.

### Publication Debt

An unpushed commit is real locally and **invisible to the estate**, and the
other machine's next sync cannot find it. The session-end ritual reports
publication debt — `mdllm estate-sync --status` lists `ahead +n (unpushed)`
per repo from cached tracking refs, no network. Under autopush the report
inverts from a to-do list into an **anomaly detector**: any line means
something went wrong (offline session, rejected push, an opted-out repo with
work awaiting its deliberate release) — route it, don't just push it.

When collaborators arrive, the same rules hold — a colleague's push appears at
your next session start as `synced (+n)`, divergence stays a routed decision —
with PR flow on shared repos per Multi-User Domains below.

## Git Log As Event Stream

When commits happen at meaningful state boundaries with structured messages, `git log` becomes a parseable event stream.

### Session Start Orientation

When the agent loads at session start, it can check recent commits to understand what happened since the last session:

```
git log --oneline --since="2026-05-18"
```

Output:
```
a1b2c3d complete: data-collection → unblocks 2 things
e4f5g6h create: stakeholder-feedback (task, high, due 2026-06-01)
i7j8k9l reprioritize: 3 tasks elevated to high
m0n1o2p session-end: changes from session 1 (18 May)
```

The agent immediately knows: data-collection was completed, a new task was created, priorities shifted. This is richer context than just reading the current state of things — it's the *narrative of what happened*.

### Trigger Evaluation Against History

Triggers watch for state changes. Git history records state changes. The connection:

1. Agent loads at session start
2. Scans recent commits for status transitions (`complete:`, `block:`, `unblock:`)
3. Checks: "Do any active triggers watch the things that changed?"
4. If a dependency trigger was watching `data-collection` for completion, and the commit log shows `complete: data-collection`, the trigger fires

Git history is the event log. Triggers are the listeners. The agent is the evaluator.

### Git Log As Domain Telemetry

Session orientation reads the log to answer "what changed since I was last here?" But the
same log answers a sharper, reflexive question: **"what should have changed and didn't?"**
This is *velocity* — the movement of the domain over time — and it is visible only in the
history, never in the current state. A thing parked at `status: in-progress` for six weeks
looks identical to one updated this morning until you consult its commit recency.

Two reads expose it:

```
git log --format="%ad %s" --date=short -- things/      # full cadence of state changes
git log --diff-filter=M --name-only --since="30 days ago" -- things/   # what actually moved recently
```

From these the agent reads velocity signals — stalled in-progress work, untouched
high-priority commitments, churn without completion, unblocks that led nowhere, and the
overall commit cadence (accelerating, steady, gone quiet). This is the reflexive
counterpart to current-state orientation, performed by the `domain-velocity` prompt
(`templates/prompts/domain-velocity.md`) at `session-start`.

**Velocity needs no derived index.** Unlike the signals that *are* aggregated into derived
indexes to avoid re-scanning every thing (`derived-index.md` — the set is the tool's) — the
velocity signal already lives in the git log, which is itself the authoritative event
stream. Caching it would only add a surface that can drift from the history it summarises.
Read the log directly.

### Diff As Truth

When the agent needs to verify what actually changed (not just what the commit message says), `git diff` provides byte-level truth:

```
git diff HEAD~1 -- things/quarterly-review-prep.md
```

This shows exactly what fields changed, what narrative was updated, what relationships were added. Useful for:

- Verifying that a "complete" commit actually set `status: completed`
- Understanding the scope of a "reprioritize" batch change
- Auditing what the agent did during a write session

## Two Layers Of Auditability

The framework has two complementary audit layers — both **git**:

| Layer | What It Captures | Granularity | Created By |
|-------|-----------------|-------------|------------|
| **Git log** | The backward record — what changed, in what order, and *why* (the commit message is the narrative) | Commit-level | Agent (commits) |
| **Git diff** | Exact modifications — what bytes changed in which files | Byte-level | Automatic |

These serve different purposes:

- **Git log** answers: "What happened, in what order, and why?" (events, sequence, intent)
- **Git diff** answers: "What exactly changed?" (forensic detail)

Together they provide complete traceability from intent through action to detail. The
**commit message carries the narrative**, so write rich ones — there is no separate
log to hold it.

## Branching (Future Consideration)

For single-user domains, working on `main` is sufficient. But branching has potential for two scenarios that may emerge as the framework matures:

### Speculative Exploration

"What if I reprioritise everything around this new goal?"

1. Create a branch: `git checkout -b explore/q3-reprioritize`
2. Let the agent reorganise things on the branch
3. Review the diff against `main`: `git diff main`
4. If you like it, merge. If not, delete the branch.
5. No risk to your current state.

### Multi-User Domains

When two or more people work within the same domain:

1. Each person works on their own branch (or the agent creates per-session branches)
2. Changes are reviewed via pull request before merging to `main`
3. Conflicts are resolved at merge time — git handles file-level conflicts; the agent can help reason about semantic conflicts (two people updated the same thing's priority differently)
4. `main` is always the agreed-upon truth

This follows the standard git-flow pattern that development teams already know. The framework doesn't need to invent a new collaboration model — git already solved this.

**This is noted for future development. Start with `main` only.**

## Integration With Other Framework Components

### With write.thing.md

The write gate (write.thing.md's *Before writing* — the workspace's *Workspace Rules*) should be aware of commit points. After modifying things, the agent should commit with a structured message. The write workflow becomes: reason → modify → validate → commit.

### With validate.thing.md

Validation **is** the pre-commit boundary: the git pre-commit hook
(`mdllm install-hook`) runs full mechanical validation and blocks any commit
carrying Errors — the floor is the hook, not the agent's diligence. The same
hook refuses a staged change that owes a cue — a claim moved in a
definition surface, or a thing closed under live work — with no staged cue,
and the
`commit-msg` hook refuses a `session-end:` commit while the reckoning's close
is unmet; both fail closed
(`the-gate-is-git-the-harness-is-convenience-2026-12-02`). Those two refuse
per the repository's git gate (`options: {git_gate: report|block}`, read at
HEAD): undeclared, every repository blocks; a repository declaring
`report` reports what it would refuse and lets the commit through. The agent
also runs `mdllm validate` after writes so findings are fixed in the same
operation rather than discovered at the commit boundary. Warnings are noted
in the commit message body.

### With Triggers (thing.md)

Triggers are *defined over* committed state — but the evaluator (`mdllm triggers`) reads frontmatter from the working tree as it stands, uncommitted included; it is the `post-write:commit` invariant, not the tool, that makes tree and HEAD coincide. A dependency trigger watching for `status: completed` therefore *can* fire on an uncommitted status change if the invariant was breached — treat a fired trigger on a dirty tree as evidence of the breach, never as proof of committed state. Commit discipline directly affects trigger reliability; the guarantee is the discipline's, and stating it as the tool's mechanics was a ten-release misclaim (review-loop finding).

### With interface.md

Publication is not an interface decision — the autopush leg runs the same way
under every harness, keyed to the repo's declaration, not to the route you
happen to be working through. What the interface still carries is the
*deliberate* push on opted-out repos (release surfaces): VS Code's source
control panel, `git push` in a terminal — whichever route you're in.

### With `mdllm worklog`

`mdllm worklog` prints an on-demand, session-grouped *view* of the commit stream
(sessions delimited by `session-end:` commits). It is **not** committed — a committed
WORKLOG was generated *from* git and committed *back into* it (circular duplication,
retired in v3.17; `orient-and-reconciliation-are-the-corpus-two-sides`). The backward
record is git itself, and the narrative lives in the commit messages.

## Summary

| Concern | Answer |
|---------|--------|
| When is state "real"? | At commit time — on this machine; publication makes it real to the estate |
| When to commit? | After each meaningful state change (creation, status transition, write session, session end) |
| What do commit messages say? | Domain state changes, not file modifications |
| Who commits? | Agent commits locally; the floor validates at the boundary |
| Who pushes? | The autopush leg only under literal `git: autopush: true`; otherwise a human gives a per-push instruction. False, absent, or malformed policy is off, and release surfaces keep the deliberate human push. |
| How does history help? | Git log is the event stream; triggers evaluate against it; session orientation reads it |
| What about branching? | `main` only for now; branching for exploration and collaboration later |
| What about rollback? | Revert specific commits; granular commits make this surgical, not destructive |

---

## Autocommit Mode

### The Problem With Manual Commit Prompting

The workflow above describes *when* to commit, but relies on the user explicitly asking the agent to commit. In practice, this creates a gap: the agent modifies things, the user continues working, and uncommitted state accumulates. The git-as-state-machine model breaks down when commits don't happen at state boundaries.

### The Solution: Autocommit Directive

A domain or framework agent can declare **autocommit mode** in its AGENTS.md. When autocommit is active, the agent commits automatically after every meaningful state change — without waiting for user prompting.

#### Declaring Autocommit

In AGENTS.md frontmatter:

```yaml
---
name: My Domain
version: 1.0
applies_to: "**/*.md"
git:
  autocommit: true
  branch: main
---
```

Or in the agent's behavioural rules:

```markdown
## Git Behaviour

This agent operates in **autocommit mode**. After every state change to a thing
(creation, status transition, update, deletion), the agent:

1. Validates the changed things
2. Stages the modified files
3. Commits with a structured message following git-workflow.md conventions
4. Continues with the next operation

No user prompting is required. The commit happens as part of the write operation itself.
```

#### When Autocommit Fires

Autocommit triggers at the same natural commit points defined earlier in this spec:

| Event | Autocommit Action |
|-------|-------------------|
| Thing created | `git add` + `git commit -m "create: {id} ({type}, {status})"` |
| Status transition | `git add` + `git commit -m "complete/block/unblock: {id} → {consequence}"` |
| Thing updated | `git add` + `git commit -m "update: {id} — {what changed}"` |
| Batch operation | `git add` + `git commit -m "{action}: {summary}"` |
| Validation fixes | `git add` + `git commit -m "validate: {summary}"` |
| Session end | `git add` + `git commit -m "session-end: {summary}"` |

#### The Autocommit Sequence

```
Agent modifies thing(s)
    ↓
Validate changed things (structural, referential)
    ↓ (pass)
git add <changed files>
    ↓
git commit -m "<structured message>"
    ↓
Continue to next operation or report to user
```

#### Terminal Execution Note

When executing git commands via tool-based terminals (VS Code Copilot, Cursor, etc.), **run `git add` and `git commit` as separate sequential commands** — not chained with semicolons or `&&`. Some terminal tool implementations simplify or collapse chained commands, causing only the first command to execute. This results in files being staged but never committed (or neither staged nor committed), silently breaking autocommit.

```
# DO — separate commands
git add <files>
git commit -m "<message>"

# DON'T — chained (may be collapsed by terminal tools)
git add <files>; git commit -m "<message>"
git add <files> && git commit -m "<message>"
```

If validation fails:
```
Agent modifies thing(s)
    ↓
Validate changed things
    ↓ (fail)
Fix validation errors
    ↓
Re-validate
    ↓ (pass)
git add + git commit
```

#### Autocommit and the Publication Leg

**Autocommit itself never pushes** — it ends at the commit. Publication is a
separate, post-commit concern: the **autopush leg** (see *The Outbound Rules*)
publishes each floor-validated commit only when the repo declares literal
`git: autopush: true`. The two compose but stay distinct:

- Autocommit decides *when state becomes real locally* (at meaning boundaries)
- Autopush decides *when real state reaches the estate* (each validated
  commit, per the repo's standing declaration)
- An opted-out repo (release surfaces) keeps the human gate: autocommit runs,
  publication waits for the deliberate push
- Rejection, offline, and divergence are surfaced as publication debt — never
  forced, never silently retried

#### Framework-Level Autocommit

The **framework-level agent** (the AGENTS.md at the repository root) can declare autocommit to ensure that all framework specification changes are persisted immediately:

```yaml
git:
  autocommit: true
  branch: main
```

This means: when working at the framework level, any modification to specifications, guides, skills, or framework configuration is automatically committed. The framework agent acts as the steward of persistent state.

#### Domain-Level Autocommit

Individual domains can independently choose their commit mode:

- **autocommit: true** — Every thing change is automatically committed. Best for domains where state persistence is critical (compliance, audit trails, production analysis).
- **autocommit: false** — Manual commit mode. The agent stages changes but waits for user instruction to commit. Best for exploratory or draft-heavy work.

A domain inherits no commit behaviour from the framework. Each domain declares its own `git` configuration.

#### Batch Awareness

Autocommit is **operation-aware**, not file-aware. If a single user request results in modifications to 5 things (e.g., "reprioritise my Q3 tasks"), the agent:

1. Makes all 5 modifications
2. Validates all 5
3. Commits once with a batch message: `reprioritize: 5 tasks updated for Q3 alignment`

It does NOT commit after each individual file change. The commit boundary is the **logical operation**, not the file save.

#### Scope Boundary: Current Operation Only

Autocommit commits **only the files modified in the current operation**. It does not commit:

- Files left uncommitted from previous sessions (they remain in the working directory)
- Files staged but not modified in this operation
- Files in `.gitignore` or otherwise excluded

This ensures that:
- Stale changes from previous sessions aren't accidentally bundled into new commits
- Each commit reflects exactly what the agent did in the current operation
- You maintain explicit control over leftover uncommitted changes (review or discard them intentionally)

#### Interaction With Triggers

Autocommit strengthens the trigger system. Because commits happen immediately after state changes, triggers that watch for committed state (dependency triggers, threshold triggers) evaluate promptly rather than waiting for the user to remember to commit.

```
Thing A completed → autocommit fires → commit recorded →
    trigger evaluates → Thing B unblocked → autocommit fires → commit recorded
```

This creates a reactive chain where state changes propagate through the system automatically.
