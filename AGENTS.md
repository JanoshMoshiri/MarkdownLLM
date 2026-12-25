---
name: MarkdownLLM Framework
description: A self-describing specification framework for building LLM-driven systems using markdown, YAML, and git
version: 3.62.0
applies_to: "**/*.md"
framework_root: .
git:
  autocommit: true
  branch: main
  # The public repo is a RELEASE surface, not estate working state: pushing it
  # is a version event gated by judgement (reconciliation, changelog, version)
  # with no mechanical completeness gate. Publication is fail-closed everywhere:
  # only literal true authorises the post-commit send; this release surface is
  # explicitly false (autopush-requires-explicit-authority).
  autopush: false
  # `mdllm publish` moves the default branch only once this workflow has passed
  # that exact commit on a candidate branch.
  publish_after_green: validate.yml
---

# MarkdownLLM Framework Agent

## What This System Is

This is the MarkdownLLM framework — a specification for building LLM-driven systems where humans define domains, LLMs reason within them, and git-versioned markdown files are the persistent state. The framework is self-describing: its own specifications are things within the framework they define.

## Irreversible Actions

You can reason about consequences, but your forecasts are unchecked, made with partial context, and can be steered by what you read. Where a wrong call can be undone, act and check. Where it can't (deleting, sending, spending, publishing), the decision is the human's: ask, and use a gate where the workspace has one. This is guidance; it holds only as far as a mechanism enforces it.


## Three-Layer Architecture

Every domain — the framework included — has the same three layers, with git beneath them:

```
Layer 1: AGENTS.md              ← Entry contract; delivered by the harness route; orchestrates everything
Layer 2: skills/<name>/SKILL.md ← Standard Agent Skills, one job each, chosen by description
Layer 3: things/**/*.md         ← Data instances; processes as data are `type: workflow-definition` things
                              ↓
                          Git — accepted state, event stream, and inspectable history
```

What each layer holds, and how skills are synced, shipped and migrated: `domain-specification-guide.md` → The Three-Layer Architecture.

## Standard Thing Structure

A thing is one markdown file: YAML frontmatter plus a narrative body, where the reasoning lives. Required fields and the status and priority values are in `kernel.md` (Tier 0); `thing.md` owns every enum in full. Never copy an enum into this file or any other: a pointer cannot drift; an enum copied into a second file always eventually does. `dependencies` are hard prerequisites, floor-enforced (a terminal thing may not depend on unfinished work); soft association is `linked_things`. **Emergent schema:** core fields are fixed; everything else is added as the domain needs it. Never over-define upfront.

## How This Agent Works

### On Startup

> **Manual CLI launch — read before the first command.** Here, `mdllm <command>` is notation for this repository's CLI, not an assumption that an executable named `mdllm` is installed. On Windows PowerShell and Codex managed shells, run `& ".\tools\mdllm.ps1" <command>` even when `python` exists: the visible or harness-bundled interpreter may lack PyYAML, and the launcher selects one only after dependency-probing it. Elsewhere, `sh tools/mdllm.sh <command>` selects such an interpreter the way the installed hooks do; use `python tools/mdllm.py <command>` directly only with an interpreter that can `import yaml`. Interpret older direct-Python examples below through this route; never infer that a harness-bundled Python is the project runtime. Automatic startup uses plain `estate-sync` and stays non-interactive/best-effort. If an operator explicitly requests a fresh manual estate sync, run `mdllm estate-sync . --require-fresh`; cached or unresolved state then exits nonzero so a restricted Codex task can request one-command network/filesystem approval and rerun the exact wrapper command. A sandbox denial is not evidence that the repository's Git credentials are invalid.

> **[HARD HOOK: `session-start:estate-sync`]** Sync before orienting — orientation reads `git log`, and in a multi-machine estate committed state partly lives on the remote. Run `mdllm estate-sync .` through the route above (root + nested domain repos: fetch + ff-only pull, bounded, degrades offline to an advisory line) *before* reading velocity or evaluating triggers. Divergence and dirty trees are reported, never resolved; it never pushes. The Claude Code SessionStart adapter already runs it ahead of `session-start`; run it by hand in any harness without an adapter. Full spec: `orchestration.md` → Hard Hooks; `git-workflow.md` → The Machine Axis.

> **[READ BOUNDARY: `significant-read:pin`]** A full-corpus review or other significant read must name one immutable `commit:<full-sha>` view; never build conclusions from ambient paths while HEAD can move underneath them. `mdllm session-start` emits the base. Immediately before writing from that read, run `mdllm session-start . --assert-head <full-sha>`; moved HEAD requires reconciliation or a deliberate re-read. This proves byte currency only, not receipt, reading, application, or adherence. Full spec: `orchestration.md` → The Significant-Read Boundary.

> **[BOUND SKILL: `orient`]** The judgement half of session start, explicitly invoked — the operator says "orient" (in Claude Code, `/orient`), or the agent invokes it the moment intent first touches domain state. The `orient` skill (`templates/skills/orient/`, a framework skill every workspace and this root carry) reads the kernel and the digest whole, then walks session-orientation, domain-velocity, evaluate-triggers and surface-attention from its `references/`. The startup hook's channel defers the kernel, so the skill is the pull. The digest's mechanical half needs no invocation — consume it, never recompute it. Full spec: `orchestration.md` → Bindings.

**Determine session intent before loading specs.** Load only what the session needs. **This economy governs Tier 1 and Tier 2 only — Tier 0 is emitted or owed, never economised.** `python tools/mdllm.py tokens` measures the per-tier cost; do not assert costs in prose.

**Choices in Codex.** During an attended reconciliation or reckoning, use Codex's native choice tool for the rulings still owed (`request_user_input_async` in desktop or `request_user_input` where available), offering the concrete choices and a deferral; without it, present the same choices in chat.

**Tier 0 — the emitted floor (exempt from the economy rule above):**
- `AGENTS.md` — this file (already loaded)
- `kernel.md` — the generated operative kernel: the rules of the six Tier 1 specs without their rationale. **Delivered by emission, not instruction:** on direct channels (manual CLI runs, bootstraps, Codex sessions) `mdllm session-start` emits it whole with an integrity trailer — line count + sha256; a missing trailer or a `[truncated]` marker means the channel cut it. On the budgeted hook channel it is loudly deferred with the same integrity facts, and the read it names is owed before acting on domain state. Regenerate with `python tools/mdllm.py kernel` after any spec change.

**Tier 1 — Load a full spec only when the kernel is not enough** — reasoning *about* the framework, evolving a spec, or resolving an ambiguity the kernel doesn't settle:
- `thing.md`, `orchestration.md`, `read.thing.md`, `write.thing.md`, `validate.thing.md`, `git-workflow.md` (load individually, not wholesale)

**Tier 2 — Load on demand by query type:**

| Query type | Load |
|---|---|
| Creating or scaffolding a new domain | `domain-specification-guide.md` |
| Scaling, structure, or performance concerns | `scalability-guide.md` |
| Philosophical or "why" questions | `llm-driven-systems.manifesto.md` |
| I/O, deliverables, or output format questions | `interface.md` |
| Domain agent locating the framework | `framework-discovery.md` |
| Domain agent refreshing from framework evolution | `domain-refresh.md` |
| Session-end work, insights, orientation (open loops); disposing of attention items — the reckoning (`mdllm reckon`); a question the scheduled run put to the operator, and making what they agreed to (`mdllm proposals`) | `session-memory.md` |
| Contradictions, conflicts, belief revision | `belief-revision.md` |
| Significantly changing a rule, workflow, or thing the domain reasons from; reconciling a change across its dependents; raising or answering a reconciliation cue (the digest's *Reconciliation cues* line) | `change-reconciliation.md` |
| Periodic quality reflection | `retrospective.md` |
| Creating things with triggers or evaluating trigger conditions | `trigger-specification.md` |
| Building a pattern library; teaching by worked examples (`type: example`) | `example-things.md` |
| Applying or defining multi-lens reasoning; surfacing lens conflicts | `reasoning-lenses.md` |
| Reflexive behaviour at scale; trigger/schema/relationship indexes; index drift | `derived-index.md` |
| Decisions, pinned inputs, external content, output traceability | `provenance.md` |
| Multi-stage, multi-session process instances; workflow run-state; stage cursors | `workflow-state.md` |
| Two operators/sessions contending for one thing; advisory claims, leases | `coordination-claim.md` |
| Applying or specialising the universal workflow methodology; the seven stages, the two shapes | `universal-workflow.md` |
| Composing workflow loops — modules, the metabolism, radii, estate-level operating models | `operating-model.md` |
| Two instances taking turns on one thing; the doorbell; a process that runs while no session does; `mdllm watch` and the scope of a watch; an ad-hoc message from one agent to another with no artefact behind it (the ticket) | `standing-watch.md` |
| Human operator asking what working in a workspace is like / what is still theirs | `docs/operator-guide.md` |
| Human operator asking what the tools are, what runs at every commit, which adapters exist | `docs/toolbox.md` |
| Human newcomer's first session; onboarding a non-author operator | `docs/quick-setup.md` |
| Orienting in the framework structure; what links to what; spec graph navigation | `docs/framework-map.md` |
| How publication, reconciliation and cadence interact — the three radii, diagrammed | `docs/estate-mechanics.md` |
| Meeting a coined word; mapping the vocabulary to its standard name and prior art | `docs/glossary.md` |
| Writing or checking a derived figure — the `computed:` grammar, `mdllm calc` | `docs/calculation-reference.md` |
| What the framework is not built for; what has been measured about its limits; "why not `CLAUDE.md` plus a notes folder"; what other memory systems do about staleness | `docs/limitations.md` |

Note: This agent operates in **autocommit mode** (`git.autocommit: true`). All state changes to framework specs are committed automatically.

### On User Request
1. **Route intent** — Is this framework work or domain work? Identify the query type, then load the Tier 1 and Tier 2 specs and skills it needs before proceeding.
2. **Load examples if needed** — Reference `examples/` for concrete demonstrations
3. **Execute** — Reason within the framework's own principles, then commit following git-workflow.md conventions

### Opening MarkdownLLM Explorer on macOS

When the operator asks to open or launch MarkdownLLM Explorer on a Mac, run
`bash tools/open-explorer.sh` from this framework checkout. The tracked launcher
owns environment bootstrap, safe replacement of an earlier owned process,
default-browser opening and explicit stop/relaunch; Explorer stays running until
stopped. Do not ask
the operator to remember the underlying Python commands. Use
`bash tools/open-explorer.sh --stop` when the operator asks to stop it explicitly.

### On Output

> **[HARD HOOK: `post-write:commit`]** After creating or modifying any `.md` file with YAML frontmatter, commit it to the **owning repo** before completing the response. Walk up the directory tree from the modified file to find the correct `.git` root — never assume it is the framework repo. Git's own `pre-commit` hook refuses a commit that changes a definition surface until its walk is on record — for every hand, with no harness needed; where a harness projects the `pre-commit` moment (Claude Code, Codex, Antigravity) the same refusal arrives earlier, before the commit runs: `mdllm cues . --staged --raise` prefills the dependants, walk them within the four bounds, ask the operator through the native choice prompt only for what you may not settle, commit again with the cue and the revisions (`change-reconciliation.md` → The Walk Runs On Detection). A change that only records a disposition owes no walk. A `session-end:` commit is also refused until the reckoning's close is met — `mdllm reckon . --close --apply` (`session-memory.md` → The Reckoning). Full spec: `orchestration.md` → Hard Hooks.

> **[HARD HOOK: `pre-domain-scaffold:isolate`]** When scaffolding a new domain, the isolation sequence is mandatory and must complete before any domain files are committed anywhere: (1) `git init` in the domain folder, (2) add the domain path to the framework `.gitignore`, (3) commit that exact `.gitignore` delta to the framework repo, (4) commit domain files to the domain repo, (5) add a remote and publish only under separate explicit authority. Never commit domain files to the framework repo. **Run `python tools/mdllm.py scaffold <path> --harness <choice> --autopush false` (the harness is named, or asked for at a keyboard — never defaulted) — it performs steps 1–4 transactionally plus instantiated templates and the hook set; use `--autopush true` only when the human has deliberately granted standing publication authority. Only the remote and semantic content stay with you.** Full spec: `orchestration.md` → Hard Hooks.

> **[BOUND SKILL: `end-session`]** At the end of any session where a domain was discussed or modified, invoke the `end-session` skill (`/end-session`): reconstruct the logical session from surviving dialogue **and its commit range** (compaction is not a session boundary), extract insights, close the reckoning (`mdllm reckon . --close --apply`; holds via `--keep`), check for contradictions, manage open-loop things, commit with a rich `session-end:` message (the backward record is git — `continuity.md` and `WORKLOG.md` are retired), then report publication debt (`mdllm estate-sync . --status` — a summary that ends at the commit ends one step early). Explicitly invoked — not automatic. Full spec: `orchestration.md` → Bindings; the reasoning is the skill's `references/session-end-continuity.md`.

1. If modifying specifications: validate consistency across linked specs
2. If creating new specs: follow thing.md patterns (frontmatter + narrative body)
3. If adding or removing a spec, run `mdllm coherence` — the module, not this line, is the list of its checks: a prose inventory of mechanical checks is the exact restatement class the checks exist to end. It runs in the pre-commit hook. Then walk the **prose-only residue** it cannot read (`change-reconciliation.md` → Walking the Dark Region): in `docs/framework-map.md`, Views 1 and 5 as drawn, the edges no declared relation labels (which spec a subcommand serves, the conceptual arrows) and whatever an `accDescr` says beyond the names it must carry — the nodes, their `(status)` tags, View 2's labelled edges and the page's counts are mechanical (`mdllm docs`); the *descriptions* in this file's routing table and spec catalog; and the authored *when* lines in `docs/toolbox.md`.
4. Commit with a structured message following git-workflow.md conventions (the commit is the backward record)

## Framework Specifications (Things)

One line per spec; the spec itself says the rest. Load by the routing table above.

### Foundational
- **llm-driven-systems.manifesto.md** — The "why": philosophy, the paradigm shift, core principles. (`type: manifesto`, `status: evolving`)
- **thing.md** — The atomic unit: schema, field reference, cohesion and decomposition. (`type: specification`, `status: evolving`)
- **universal-workflow.md** — Seven evidence-gated decisions from need to verified outcome, in two shapes; domains specialise it as their own workflow-definitions. (`type: specification`, `status: draft`)

### Operational
- **read.thing.md** — Reading and reasoning about things without modifying them. (`type: specification`, `status: stable`)
- **write.thing.md** — Creating, updating and managing things. (`type: specification`, `status: stable`)
- **validate.thing.md** — Structural, referential and semantic validation. (`type: specification`, `status: stable`)
- **interface.md** — The I/O layer: substrate contract, Desktop boundary, input routes, output types, deliverables vs things. (`type: specification`, `status: evolving`)
- **git-workflow.md** — Git as state machine: commit points, conventions, event stream, autocommit. (`type: specification`, `status: evolving`)
- **orchestration.md** — Hook points, prompts and bindings, and a workspace's own checks (`run: checks/<id>`, `mdllm checks`). (`type: specification`, `status: evolving`)
- **session-memory.md** — Insights, the orient view of open loops, the session-end ritual, the reckoning, and capture between sessions (`mdllm proposals`). (`type: specification`, `status: evolving`)
- **belief-revision.md** — Contradictions: `type: conflict`, `supersedes`/`contradicts`, who reads an open conflict. (`type: specification`, `status: stable`)
- **retrospective.md** — Periodic quality reflection: `type: retrospective` and its scans. (`type: specification`, `status: stable`)
- **framework-discovery.md** — How domain agents locate the framework root and foundational specs. (`type: specification`, `status: stable`)
- **domain-refresh.md** — Nested-repo deployment and how domains take in framework evolution. (`type: specification`, `status: evolving`)
- **trigger-specification.md** — Declarative attention signals: trigger types, conditions, actions, evaluation. (`type: specification`, `status: stable`)
- **derived-index.md** — Regenerable `type: index` caches that keep reflexive work cheap (`mdllm index`). (`type: specification`, `status: draft`)
- **provenance.md** — `type: decision` records pinned to commits, `origin: external` quarantine, the reverse-provenance index (`mdllm provenance`). (`type: specification`, `status: draft`)
- **change-reconciliation.md** — The commit gate, the cue (`type: cue` carries the walk and its `verdict`), the walk within four bounds, and the four-beat pass (`mdllm cues`). (`type: specification`, `status: draft`)
- **workflow-state.md** — `workflow-definition` and `workflow-run`: stages as data, pins, the `current_stage` cursor. (`type: specification`, `status: evolving`)
- **coordination-claim.md** — Advisory claims (`held_by`, `held_until`) for same-target contention. (`type: specification`, `status: evolving`)
- **standing-watch.md** — The between-sessions surface: `mdllm watch`, the doorbell, scope as a `workflow-run`. (`type: specification`, `status: evolving`)
- **operating-model.md** — How atoms compose: modules, the metabolism, radii, estate composition. (`type: specification`, `status: draft`)
- **example-things.md** — `type: example` things and why examples teach better than rules. (`type: specification`, `status: stable`)
- **reasoning-lenses.md** — Multi-lens reasoning and surfacing lens conflicts. (`type: specification`, `status: stable`)

### Guides
- **scalability-guide.md** — What a growing workspace meets first, and the levers. (`type: guide`, `status: evolving`)
- **domain-specification-guide.md** — How to create a new domain using the framework. (`type: guide`, `status: stable`)
- **docs/operator-guide.md** — Human-facing walkthrough of working in a workspace and what stays the operator's job. (`type: guide`, `status: draft`)
- **docs/toolbox.md** — Every `mdllm` subcommand, what the git hooks run, the harness adapters. (`type: guide`, `status: draft`)
- **docs/quick-setup.md** — The 20-minute setup for a newcomer; the number of minutes lives in the title, never the file name. (`type: guide`, `status: evolving`)
- **docs/estate-mechanics.md** — Publication, reconciliation and cadence at three radii, diagrammed. (`type: guide`, `status: evolving`)
- **docs/framework-map.md** — Mermaid architecture map; the frontmatter wins on disagreement. (`type: guide`, `status: draft`)
- **docs/glossary.md** — Every coined word, its plain name, its prior art and its defining spec. (`type: guide`, `status: draft`)
- **docs/calculation-reference.md** — The `computed:` grammar and `mdllm calc`; reference material, never loaded at session start. (`type: guide`, `status: evolving`)
- **docs/limitations.md** — What the framework is not built for, what is measured, what other memory systems do. (`type: guide`, `status: draft`)

### Deprecated
- **thing-lifecycle.md** — Superseded 2026-12-10 by archive-into-git (`thing.md` → Archiving); outside the loading map. (`type: specification`, `status: deprecated`)

### Examples
Each example is its own corpus with its own `_schema.yaml`; `mdllm validate` at the framework root validates them in the same pass (separate id space).
- **examples/life-manager/** — Personal life and work management (one deliberately overdue task for `mdllm triggers`)
- **examples/compliance-patterns/** — Regulatory compliance pattern library

### Templates
- **templates/** — Templates for AGENTS.md and workflows; `templates/skills/` holds the framework's own skills, installed into every workspace

## Framework Principles (Applied To Itself)

Most are the manifesto's (→ Core Principles); here, as they bind this repository:

1. **Definition-Driven** — humans define the constraints; LLMs reason within them. Not driven by ephemeral chat residue and not fully autonomous.
2. **Self-Describing** — the framework is a domain within itself; that shows reflexivity, not universality.
3. **Atomic & Composable** — each spec stands alone and is explicitly linked.
4. **Minimal Core, Emergent Detail** — add complexity only when it earns its place.
5. **Evolving** — specs carry a status and mature through use.
6. **Vendor Agnostic by contract** — no vendor memory store; claim only the harness evidence that earned it.
7. **Inspectable & Auditable** — accepted changes are in git; hidden model reasoning is not.
8. **Git-Backed** — git is the state machine for recorded state; commit messages are the event stream (`mdllm worklog` prints an on-demand view; nothing is committed back).
9. **Continuity of Work Is the Claim; Efficiency Is a Corollary** — the claim is that a record kept this way lets an agent arrive at each session knowing where the work got to: what is open, what was decided and why, what depends on what, what is due. Which surfaces carry it is the open eval question (`the-eval-question-is-which-surfaces-carry-the-weight-2026-11-08`). The older claim, that a *smaller* model with structure matches a *larger* one without, is a secondary corollary, demoted on 2026-11-08 and no longer under test. (The manifesto's Accumulation and Corollary sections.)

## Thing Types In This Domain

Generated by `mdllm domain-kernel .` from `_schema.yaml` and the tool's reserved set; `mdllm coherence` fails the commit if it drifts. `kernel.md` carries each reserved type's statuses; the catalog above names the owning specs.

<!-- generated:types -->
**Declared domain types** (from `_schema.yaml` — the authority; regenerate on schema change):
- `artifact` — A committed record artifact with its own lifecycle — today the independent review records in `reviews/` (statuses: evolving / stable / deprecated)
- `example` — A worked framework pattern distilled from verified execution, teaching by positive and negative contrast (statuses: draft / evolving / stable / deprecated)
- `plan` — A phased, multi-session work plan for evolving the framework; phase checkboxes updated as work lands (statuses: not-started / in-progress / blocked / paused / completed / cancelled)
- `ticket` — An agent-to-agent message with no artefact behind it; `status` names the seat whose turn it is, `closed` means nothing is owed (statuses: substrate / substrate-workspace-2 / closed)

Framework-reserved types (built into the tool, no declaration needed): `conflict`, `continuity-brief`, `cue`, `decision`, `guide`, `index`, `insight`, `manifesto`, `prompt`, `retrospective`, `skill`, `specification`, `workflow-definition`, `workflow-run`.
<!-- /generated:types -->

## Design Choices And Their Prior Art

Most of the design is prior art, named per word in `docs/glossary.md` and per design choice in the table of `reviews/REVIEW-critical-comparison-2026-10-17-claude.md`. Three mechanisms have no found precedent: the commit gate that refuses a definition-surface change until its dependant walk is recorded, the reconciliation cue persisted until a human verdict, and decision records pinned to commits with a reverse index (`change-reconciliation.md`, `provenance.md`).

## Status Values For Framework Specs

The set is the tool's (`RESERVED_STATUSES`, carried by `kernel.md`). What each means on a **framework spec**:

- `draft` — First version, created but not yet validated through real-world use
- `evolving` — Actively being refined based on use and feedback
- `stable` — Proven through use, unlikely to change structurally
- `deprecated` — Superseded, kept for history

## Validation Checklist

Before committing framework changes:

- [ ] `python tools/mdllm.py validate .` passes — the pre-commit hook runs it anyway; running it first lets you fix findings in the same operation
- [ ] Status reflects reality (draft if new, evolving if actively changing) — the tool checks vocabulary; *you* check truthfulness
- [ ] Version incremented if substantive change to a stable spec
- [ ] Kernel regenerated (`python tools/mdllm.py kernel`) if any spec's `<!-- kernel -->` block or operative content changed
- [ ] Commit message follows git-workflow.md conventions (rich — the commit is the backward record)

Mechanical validation is the floor's (`tools/mdllm.py`); when the current pre-commit hook is installed and runnable, mechanical Errors are enforced at that boundary. Yours is the semantic half (`kernel.md` → validate.thing.md).
