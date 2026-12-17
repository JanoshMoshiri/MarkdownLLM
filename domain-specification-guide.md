---
id: domain-specification-guide
type: guide
status: stable
version: 3.2
created: 2026-05-13
linked_things:
  - id: llm-driven-systems-manifesto
    relation: implements
  - id: thing-specification
    relation: references
  - id: read-thing-specification
    relation: references
  - id: write-thing-specification
    relation: references
  - id: validate-thing-specification
    relation: references
  - id: git-workflow-specification
    relation: references
  - id: interface-specification
    relation: references
  - id: session-memory-specification
    relation: references
  - id: belief-revision-specification
    relation: references
  - id: retrospective-specification
    relation: references
  - id: trigger-specification
    relation: references
  - id: reasoning-lenses-specification
    relation: references
  - id: validate-thing-specification
    relation: complements
    notes: "Conflict status-vocabulary-universal-vs-domain resolved 2026-06-11: domains declare their own status vocabularies in things/_schema.yaml; the guide's position survived"
---

# Domain Specification Guide

This guide explains how to create a complete domain specification using the MarkdownLLM framework. The framework uses a **three-layer architecture**: Agent (orchestration) → Skills (reusable capabilities) → Things (data instances).

## Prerequisites

Creating a domain requires an **LLM tool that can traverse file directories, read and write files**, plus either an automatic entry route or an explicit bootstrap that delivers the entry contract. Each domain is an **agent app** — a self-contained, LLM-driven application — and **the LLM agent is your primary tool for creating it**.

**Compatibility is evidence-qualified, not conferred by a name.** Claude Code's scaffolded entry-pointer route and named Codex surfaces have execution records. GitHub Copilot, Cursor, Windsurf, Gemini CLI, and other file-aware harnesses remain designed-for where the framework has not recorded their own discovery/lifecycle execution. See README's compatibility table for the current boundary.

In commands below, `mdllm <command>` is route-neutral notation. On Windows
PowerShell use `./tools/mdllm.ps1 <command>`; elsewhere use
`python tools/mdllm.py <command>` only with an interpreter that can import
PyYAML.

**Not compatible:** Web-based chat interfaces without file access (a plain ChatGPT or claude.ai chat) or raw API calls without a file-access harness. A web-hosted *coding harness* with a container — Claude Code on the web is the recorded case — is compatible; see `interface.md` for what its fresh clone lacks. The LLM must be able to navigate directories, read markdown files, and create/modify files.

> **The agent builds the domain with you.** You describe the problem space, make design decisions about workflows and structure, and provide feedback as things take shape. The agent applies the framework patterns, creates the files, and maintains structural integrity. You iterate together — and that iteration doesn't end at creation. You continue to direct, refine, and evolve the domain through use.

## The Framework Is a Domain — And So Is Yours

The framework itself is a domain. It uses the same building blocks it defines — `AGENTS.md`, skills, things with YAML frontmatter, git-backed state. The framework's agent manages the framework: maintaining specs, evolving the system, and scaffolding new domains when you ask.

When you create a domain, you're creating another instance of the same pattern. Your domain gets its own `AGENTS.md`, its own skills, its own things, its own git history — and its own agent. The domain agent knows your domain, operates within it, and evolves it through use.

The key distinction: **the framework agent scaffolds domains; the domain agent operates within them.** You use the framework workspace to create a domain, then you open the domain as its own workspace and work from there. From that point forward, the domain agent is your partner — it discovers the domain's `AGENTS.md` and reasons within the domain's boundaries.

## The Three-Layer Architecture

### Layer 1: Agent (Orchestration & Discovery)
The **agent file** (`AGENTS.md` or `agent.md`) sits at the root of your domain and serves as the entry point for the LLM. It:
- Is delivered by the harness's entry route: direct `AGENTS.md`, a scaffolded core entry pointer such as `CLAUDE.md`, or an explicit bootstrap where the product has no project-file discovery
- Orchestrates how skills should be loaded and used
- Defines the behavioral rules and protocols for your domain
- Loads once per session and bootstraps all context

**Key insight:** The domain has one canonical entry contract, but its arrival is
a harness capability. A verified auto-load or pointer route removes the manual
step; an unverified route must be tested, and an explicit-bootstrap harness
must emit the contract before work begins. Do not turn portability by design
into an automatic-discovery claim for every product.

### Layer 2: Skills (Reusable Capabilities)
**Skills** are small, standard Agent Skills — the same unit Claude Code, Codex and GitHub Copilot already find and load by themselves. Each is a folder, `skills/<name>/SKILL.md`, holding the procedure for **one kind of task**:
- **YAML frontmatter** — `name` (lowercase-hyphen, equal to the folder) and a `description` that says *when* to use it, because the description is all a harness sees before it chooses. The framework fields (`id`, `type: skill`, `status`, `version`, `linked_things`) are optional enrichment; a skill brought in unchanged from another vendor works as it is.
- **Markdown body** — the steps, and the files, fields or commands they touch. The folder may also carry `references/`, `scripts/` and `assets/`.

`mdllm skills sync` copies each skill folder to every harness's own skill folder (`.claude/skills/`, `.agents/skills/`, `.github/skills/`); the floor refuses a commit while a copy is stale.

**A new workspace is born with the framework's own skills** — orient, end-session, retrospective, board, done-flow, walk-cue, refresh and mdllm-a2a, the procedures it performs because it is a MarkdownLLM workspace — managed by `mdllm refresh`, which updates only a copy it can prove it wrote (operator ruling `the-framework-ships-skills-for-its-own-operations-2026-12-17`). The workspace's own skills come when the work needs them, and most grow out of what the workspace learns: an insight that turns out to be a procedure is promoted into a skill, new or extended, and the skill links back to it (`session-memory.md` → Where A Promotion Lands). What a skill is *not* for: a rule that must hold on every read or write. That is contract, and it lives in AGENTS.md's *Workspace Rules*, which every session loads — a rule kept in a file loaded on choice gates nothing. The workspace's purpose, persona and what its expert agent is for live in AGENTS.md too (*Purpose, Persona and Expertise*). Processes live in `workflow-definition` things, whose stages may name their skill (`stages[].skill`). A workspace born before 2026-12-13 with the four role skills (`[domain]-specification`, `-read.thing`, `-write.thing`, `-workflow`) converts through `mdllm skills migrate` and its own agent's dissolution of the four (`domain-refresh.md`).

> **Note:** The foundational specification `thing.md` lives in the framework root, not in your domain. Your domain discovers it automatically via the `framework_root` mechanism (see framework-discovery.md).

Skills are agnostic to the tool or LLM—they use standard markdown + YAML, making them portable across Copilot, Claude, Codex, Gemini, etc.

### Layer 3: Things (Data Instances)
**Things** are the actual data your domain works with. Each thing is a markdown file with:
- **YAML frontmatter** — Metadata (id, type, status, created, relationships, etc.)
- **Markdown body** — Narrative content

Things follow the structure defined in `thing.md`. Your domain instantiates this spec for domain-specific thing types (projects, tasks, requirements, analyses, etc.).

---

## How These Three Layers Interact

```
┌─────────────────────────────────────────────────────────────┐
│ AGENTS.md (Root)                                             │
│ ├─ Discovered automatically by tool/harness                  │
│ ├─ Purpose, persona, Workspace Rules (every read and write)  │
│ ├─ Generated skill list (names; the harness shows each one)   │
│ └─ Sets the vision and protocol for this session              │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ SKILLS/ (Standard Agent Skills, one job each)                │
│ ├─ log-a-bug/SKILL.md (e.g. — name + "use when" description) │
│ ├─ record-a-decision/SKILL.md                                │
│ └─ ... (none at birth; added when the work needs one)        │
│     ↑ Foundational specs (thing.md, etc.) resolved via       │
│       framework_root — not copied into your domain           │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│ THINGS/ (Data Instances)                                     │
│ ├─ thing-1.md (e.g., project)                                │
│ ├─ thing-2.md (e.g., task)                                   │
│ ├─ thing-3.md (e.g., requirement)                            │
│ └─ ... (atomic units following thing.md)               │
└─────────────────────────────────────────────────────────────┘
```

**How it works in practice:**

1. **Tool launches** → Finds and loads `AGENTS.md` at root
2. **Agent reads the contract** → Purpose, persona and *Workspace Rules* hold on every read and write; the generated list names each skill (the harness shows its description)
3. **Agent loads a skill when the task matches it** → offered by its description, or named by a workflow stage or a ticket
4. **User makes request** → Agent interprets it under the Workspace Rules and any skill the task called for
5. **Agent loads relevant things** → Reads thing files from `things/` directory
6. **LLM executes** → Using skills to guide reasoning + things to provide context
7. **Updates made** → Things in `things/` are modified/created; changes committed to git

---

## Framework Discovery

Domains locate framework specs at startup by resolving the `framework_root` relative path declared in their AGENTS.md frontmatter. As a fallback, the agent walks up the directory tree looking for a `.markdownllm` marker file. Standalone domains set `framework_root: .` and co-locate or submodule the framework specs.

See `framework-discovery.md` for the full specification, including the startup sequence, marker file format, nested repository model, and all standalone deployment options.

---

## Domain Structure: What You Need to Create

Every domain requires these essential components in this structure:

```
my-domain/                        ← Root of your domain (its own git repo)
├── AGENTS.md                     ← Discovered at startup (orchestration)
├── skills/                       ← none at birth; one folder per skill
│   └── log-a-bug/SKILL.md        ← e.g. — one job, a "when to use" description
├── .claude/skills/, .agents/skills/, .github/skills/
│                                 ← generated copies (`mdllm skills sync`)
├── things/
│   ├── _schema.yaml              ← Normative schema: thing types, status vocabularies,
│   │                                required fields, relation vocabulary (read by mdllm)
│   ├── insights/                 ← type: insight things
│   ├── conflicts/                ← type: conflict things
│   ├── retrospectives/           ← type: retrospective things
│   ├── run-1/                    ← Subfolder per workflow run or flow
│   │   ├── thing-1.md
│   │   └── thing-2.md
│   ├── run-2/
│   │   └── thing-3.md
│   └── ...
└── docs/ (optional)
    └── Extended documentation
```

> **You do NOT need `thing.md` in your domain.** It's a foundational framework specification discovered via `framework_root` — see Framework Discovery above.

**The normative schema (`things/_schema.yaml`):** declare your thing types and —
critically — **your own status vocabularies**. The domain owns its state machines:
a tax return that moves `open → figures-ready → submitted → paid → reconciled`
should say so, not squeeze into generic workflow statuses. The deterministic
validator (`{framework_root}/tools/mdllm.py validate`) enforces whatever you
declare; the six universal workflow values apply only as an advisory default when
a type declares nothing. Install the validation floor in every new domain repo:
`python {framework_root}/tools/mdllm.py install-hook <domain-path>` — after that,
things with structural or referential Errors cannot be committed.

**Things subfolders:** In practice, each time you execute a workflow (e.g., analysing a product, processing a batch, running an assessment), the things generated are organised into subfolders within `things/`. This keeps runs separate, traceable, and avoids a flat directory of hundreds of files.

---

## Deployment Model: The Nested Repository Pattern

The recommended way to work with the framework uses a **nested repository architecture** where your domain lives inside the framework's `domains/` folder but maintains its own independent git history.

### How It Works

```
MarkdownLLM/                        ← Framework git repo (cloned from GitHub)
├── .gitignore                       ← Contains: domains/
├── thing.md                         ← Foundational specs (shared, read-only)
├── git-workflow.md
├── validate.thing.md
├── interface.md
├── ...other framework specs...
├── templates/                       ← Starting-point templates
├── examples/                        ← Reference implementations
└── domains/
    └── my-domain/                   ← Your domain git repo (independent)
        ├── .git/                    ← Your own git history
        ├── AGENTS.md               ← framework_root: ../..
        ├── skills/
        ├── things/
        └── docs/
```

### Setup Steps

1. **Acquire a pinned framework release:** follow README's *Getting Started*
   flow: fetch the named full release commit, verify the installer hash, and
   run it from that detached checkout. A moving branch is development state,
   not installation authority.
2. **Scaffold the mechanical shell:** `mdllm scaffold domains/my-domain --harness <selection> --autopush false` — this performs the entire birth sequence deterministically: instantiated templates (AGENTS.md with `framework_root` and `framework_version_seen` filled in, `things/_schema.yaml`, the reasoning prompts that are not a ritual's steps, and the framework's own skills), `git init`, the framework-side `.gitignore` isolation *committed before any domain commit*, the pre-commit hook, the explicit publication choice, the selected adapter projection where one exists, and the domain's first commit. Choose `claude`, `codex`, `cowork`, `all`, or `none`; omitted, `scaffold` asks at a keyboard and refuses with the list otherwise — there is no default. Publication defaults to false; pass `--autopush true` only when automatic sends are the deliberate standing instruction. It satisfies the `pre-domain-scaffold:isolate` hard hook by construction.
3. **Tell the agent to fill the semantic half** — describe what you want; the agent declares your thing types and vocabularies in `_schema.yaml`, completes AGENTS.md (purpose, persona, *Workspace Rules*), creates seed things, and writes a first skill only when a task needs one

### Why This Model

| Property | Mechanism | Purpose |
|----------|-----------|---------|
| **Isolation** | Framework `.gitignore` excludes `domains/` | Your domain files never appear in framework commits |
| **Independence** | Each domain has its own `.git` | Domains version independently with their own branches, tags, remotes |
| **Shared foundation** | `framework_root: ../..` in domain AGENTS.md | Domain agent discovers framework specs via relative path |
| **Read-only relationship** | Domains read framework specs; never write to them | Framework evolves independently |
| **Multiple domains** | Many domains can live under `domains/` | All share one framework installation |

### The `.gitignore` Contract

The framework's `.gitignore` **must** contain `domains/`. Without this, your domain files would appear as untracked files in the framework repo, breaking the isolation model. This is already configured in the framework repository.

See [domain-refresh.md](domain-refresh.md) for the full deployment architecture and refresh process.

---

## Creating Your Agent File (AGENTS.md)

Your `AGENTS.md` is where you design how the agent behaves within your domain. This is not a template to fill in mechanically — it's a design document where you make deliberate decisions about:

- **What this domain is** — The vision, the problem space, what it accomplishes
- **How the agent should reason** — Its purpose and persona, the *Workspace Rules* every read and write keeps, what lenses to apply
- **What workflows to orchestrate** — The processes your domain follows, in what order, with what checkpoints
- **What constraints apply** — Behavioral rules, validation requirements, when to ask for human input
- **How to handle conflicts** — When reasoning lenses disagree, when tradeoffs arise, what gets surfaced to you

These are *your* design decisions. The agent operates within whatever you define here. As you use the domain and learn what works, you'll refine these decisions — tightening constraints that are too loose, relaxing ones that are too rigid, adding workflows you didn't anticipate.

**The canonical file shape is [`templates/AGENTS.md.template`](templates/AGENTS.md.template)** —
a slim *domain kernel* whose operative sections are **generated managed
blocks**, not authored prose. `mdllm scaffold` instantiates it at birth;
`mdllm domain-kernel .` (re)generates the blocks after any framework refresh;
the pre-commit coherence check fails on drift, so the operative sections
cannot silently disagree with the framework. *(An earlier revision of this
guide carried a full hand-written AGENTS.md template here — a fifth competing
startup sequence, which drifted twice on the hard-hook enumeration alone. It
was retired in the 2026-08-09 substrate reconciliation: the operative
sequence has exactly one source, the generator.)*

What you **author** is the identity around the blocks:

```markdown
---
name: [Domain Name]
description: What this domain does
version: 1.0
applies_to: "**/*.md"
framework_root: ../..
framework_version_seen: [copy from {framework_root}/.markdownllm]
git:
  autocommit: true
  branch: main
  autopush: false  # safe birth default; set true only as an explicit publication choice
---

# [Domain Name] Agent

## What This System Does
[1-2 sentences — the vision and primary capability. Yours.]

<!-- generated:standing-truth --> … <!-- /generated:standing-truth -->

## Session Start
<!-- generated:session-start --> … <!-- /generated:session-start -->

## Loading — Tiers
<!-- generated:tier-routing --> … <!-- /generated:tier-routing -->

## Hooks
<!-- generated:hooks --> … <!-- /generated:hooks -->

## Purpose, Persona and Expertise
[Why the workspace exists; who the agent is here; what the expert agent is
for — the specification, authored]

## Workspace Rules
[What must hold on every read and write here — authored, short]

## Thing Types in This Domain
[What the types mean and why — authored narrative; the list itself is
generated from things/_schema.yaml, the authority]
<!-- generated:types --> … <!-- /generated:types -->

## Skills
[None at birth; the shape and the record of use — see the template]

## Triggers (Domain-Specific)
[Declarative attention conditions — authored]

## The Deterministic Floor
<!-- generated:floor --> … <!-- /generated:floor -->
```

The generated blocks carry the operative machinery, slimmed on 2026-12-16 to
what the agent cannot discover (`orchestration.md` → Boundaries Become
Mechanisms): the **Session Start** route (the startup digest, the active
done file first, then `/orient` for the judgement walk), the **loading
tiers**, the **boundaries** and the mechanism holding each (enumerated in
`orchestration.md` and carried by the kernel — do not restate their count in
authored prose; restated counts have drifted twice in this guide's own
history), the schema-derived **type list**, and the **floor**
statement. The session-end ritual (`session-end-continuity`) is a *bound
prompt you invoke deliberately* — never a hard hook, because "the session is
ending" is not an observable, agent-caused event. Full spec:
`session-memory.md` and `belief-revision.md`.

---

## Creating Skills

A workspace is born with **the framework's own skills**, copied from
`templates/skills/` and kept current by `mdllm refresh` (operator ruling
`the-framework-ships-skills-for-its-own-operations-2026-12-17`); to change one, write the workspace's own skill beside it rather than
editing the copy, which refresh would then report as a clash. Add a skill of
the workspace's own when a kind of task keeps coming back
and needs the same steps each time — not before. Three questions sort what
you want to write down:

| If it… | It goes in | Why |
|---|---|---|
| must hold on **every** read or write (what `verified` means here, the audience boundary, when to ask first) | AGENTS.md → *Workspace Rules* | Loaded every session; a rule kept in a file loaded on choice gates nothing (`a-prerequisite-declared-only-inside-its-target-cannot-gate-it`) |
| says why the workspace exists, who the agent is here, what good work looks like | AGENTS.md → *Purpose, Persona and Expertise* | The specification, where it is always read |
| is the procedure for **one kind of task** | a skill, `skills/<name>/SKILL.md` | A harness offers it by its description exactly when that task arrives |
| is a multi-step process with stages and hand-offs | a `workflow-definition` thing | Processes are data; a stage may name its skill (`stages[].skill`) |

**The shape** — copy `templates/skill/SKILL.md.template`:

```yaml
---
name: log-a-bug                 # lowercase-hyphen, ≤64 chars, == the folder name
description: >-                 # ≤1024 chars; the only thing a harness sees before it chooses
  Log a defect found in the software as a bug record with reproduction
  steps, severity and the evidence. Use when a test, a user report or a
  failed check shows the system doing something it should not. Not for
  feature requests.
id: log-a-bug                   # optional; == name
type: skill                     # optional; implied by the location
status: draft                   # optional
created: 2026-12-13             # optional
---
```

**A good description** names one job, the words a person or task would use
for it, and where it stops (the boundary with its nearest neighbour). The
floor checks only that a description is present, within the limit, and not a
copy of another skill's; whether it is *good* is shown by use — a harness that
does not pick the skill when it should is the signal to sharpen it.

**Then:** `mdllm skills sync` copies the folder to `.claude/skills/`,
`.agents/skills/` and `.github/skills/`; commit the source and the copies
together. AGENTS.md's *Loading — Tiers* block lists every skill by name and
description, generated. A skill imported unchanged from another vendor
(`name` and `description` only) is valid as it is.

**Record what guided a change:** `skills_used: [log-a-bug]` on the thing you
wrote, or a `Skill: log-a-bug` line in a commit that changes no thing.
`mdllm skills used` reads both back; this is the record workflow emergence
reads.

**A workspace born before 2026-12-13** has four role skills in the older
`skills/<file>.skill.md` layout. `mdllm skills migrate <path>` moves them into
folders with their history (dry run first, then `--apply`) and reports the
semantic half for the workspace's own agent: fold the specification into
AGENTS.md, lift every-time rules from the read and write skills into
*Workspace Rules*, turn task procedures into small skills and the workflow
skill into workflow definitions (`domain-refresh.md`).

---

## Creating Things

Things are instances of your atomic unit, following the structure defined in `thing.md`.

**Each thing file includes:**

```yaml
---
id: unique-identifier
type: [domain-specific-type]
status: [not-started/in-progress/blocked/paused/completed/cancelled]
created: ISO-datetime
linked_things:
  - id: related-thing-id
    relation: relationship-type
---

# Thing Title

## Summary
[1-2 sentence overview]

## Content
[Detailed narrative body]
```

Thing types are domain-specific but follow `thing.md` patterns for metadata, relationships, and structure.

### When Specification Outruns Usage: Prune or Park

Emergent detail cuts both ways. The familiar drift is usage outrunning the
spec (types in use the schema never declared); the quieter one is the
inverse — types, pipelines, and trigger vocabularies specified in detail
that no session ever exercised. "You don't predict what you'll need; you
discover it through use" (manifesto) — a declared type with zero instances
after weeks of real sessions is a *prediction that didn't land*, and the
floor surfaces it (`mdllm coherence`: dead vocabulary).

The honest routes are the divergence primitive's, and **manufacturing usage
is not one of them**:

- **Prune** — remove the unused declaration; the schema shrinks back to what
  the domain actually is. Git keeps the history if it's ever wanted again.
- **Park** — keep it deliberately, and say so: comment the type out in
  `_schema.yaml` with an uncomment-on-first-instance note (a live pattern —
  the schema stays quiet AND the intent is recorded), or record the
  foreseen-not-deployed ruling where the next reader will meet it.

Either way the divergence is routed; what must not happen is a schema that
silently describes a domain that doesn't exist.

---

## Knowledge Management

The framework includes primitives that help domains accumulate understanding across sessions. These are available to every domain automatically — you don’t need to configure them.

### The Orient View — Forward State Is The Thing Graph

There is no file to place or maintain. A domain's forward-looking state — open threads, pending work, unresolved conflicts — lives in the **thing graph**, and the generated **orient** view surfaces it: `mdllm session-start` emits the open loops (non-terminal owned work + open conflicts) at session start, with imported mirrors filed under a separate **Watched** line — a mirror's status is the source's state, not this domain's work. The hand-maintained `continuity.md` brief is retired (v3.17) — a singleton that drifted and conflated the corpus's two sides; forward state is now things, and the backward record is the commit stream (`mdllm worklog` views it on demand). Nothing to seed: a new domain has session memory from its first commit.

### `type: insight` — Preserved Ideas

Insights are emerging ideas, held views, or hypotheses that surface during a session but aren’t yet ready to become specs or domain things. They live in `things/insights/`. At session end, the agent extracts insights worth preserving and commits them.

Seed from `templates/insight.md.template`.

### `type: conflict` — Contradictions Held Explicitly

When two things in your domain conflict, the agent creates a `type: conflict` thing in `things/conflicts/` rather than silently picking one. Conflicts are held in tension until you resolve them: which view supersedes, whether both are valid, or whether to dismiss.

Seed from `templates/conflict.md.template`.

### `type: retrospective` — Periodic Quality Reflection

After significant activity — typically monthly, or after >10 new conflicts or >20 new insights — write a retrospective to reflect on the domain’s reasoning quality. What’s working? What patterns have emerged? What should change?

Seed from `templates/retrospective.md.template`.

**Full specifications:** `session-memory.md`, `belief-revision.md`, `retrospective.md`.

---

## Vendor Tooling Integration

Different tools discover entry files and bind lifecycle events differently.
The canonical domain contract remains `AGENTS.md`; an entry pointer is core
scaffold surface, while a lifecycle adapter is optional hardening.

Start from the registry rather than hand-written vendor files:

```text
mdllm doctor . --harness <name>
mdllm adapter-install . --harness <name> --dry-run
```

Doctor reports support, project configuration, currency, trust, runtime, and
execution independently. `adapter-install` is only for project-bound adapters
and writes nothing in dry-run mode. Apply the reviewed diff only by explicit
operator action; add `--refresh-legacy` only when doctor names an exact legacy
ID. Unknown stale or extended state refuses. A run-time-bound adapter such as
Cowork has no project artifact, so its project configuration/currency are not
applicable and its bundle/bootstrap flow owns activation.

### If Using GitHub Copilot (in VS Code)

Enable AGENTS.md support in VS Code settings:

```json
{
  "chat.useAgentsMdFile": true,
  "chat.useNestedAgentsMdFiles": true
}
```

This enables the intended AGENTS.md discovery route. Treat it as configured,
not execution-verified, until your own session confirms the entry contract is
present before work. Copilot lifecycle compatibility is separate from Claude
Code even where shortcut or settings files overlap.

**Alternatively**, place instructions in `.github/copilot-instructions.md`:
```markdown
@AGENTS.md

[Optional Copilot-specific rules]
```

### If Using Claude Code Directly

Every scaffold selection, including `none`, writes the core `CLAUDE.md` entry
pointer that imports `AGENTS.md`; do not hand-create or copy one. Selecting the
Claude adapter additionally renders the optional project lifecycle projection.
For an existing domain, use doctor and the reviewed installer flow above; the
static adapter example is explanatory and is deliberately not pasteable.

### If Using OpenAI Codex, Cursor, Windsurf, or Gemini CLI

Codex reads `AGENTS.md` on the named tested surfaces, and its optional project
adapter is selected with `--harness codex`. Cursor, Windsurf, and Gemini CLI are
designed for the same direct-entry contract but remain unverified by this
framework until their own sessions provide evidence. If a harness fails to
deliver the entry contract, explicitly ask it to read the root `AGENTS.md`
before work and record that as manual bootstrap rather than automatic discovery.

---

## Getting Started: Step-by-Step

### Step 1: Set Up the Deployment Model

Acquire MarkdownLLM through README's pinned *Getting Started* flow. It names a
full published commit and the installer hash for each platform; verify both
before execution. Do not install by cloning or piping a moving branch. A
development checkout may follow a branch only when development, rather than
installation, is the operator's explicit intent.

Do **not** hand-create the domain directory or its git repo — birth is
mechanical (`mdllm scaffold`, run in Step 3), and the eval record is blunt
about why: hand-rolled birth sequences drop steps. The framework's
`.gitignore` already excludes `domains/`, so your scaffolded domain will have
its own independent git history. See the Deployment Model section above for
details.

### Step 2: Design Your Domain

This is where you think — not the agent. Answer these questions:
- **What problem does this domain solve?** What's the vision?
- **What are your atomic units (thing types)?** What does a "thing" look like here?
- **What workflows or processes orchestrate them?** What sequence of steps matters?
- **What reasoning constraints should the agent follow?** Are there lenses, compliance requirements, quality gates?
- **How will you use the output?** What do you need the agent to produce for you?

You don't need to answer these perfectly upfront. Start with what you know. The agent will help you structure it, and the answers will sharpen through use. But the design intent is yours — the agent executes within whatever you define.

### Step 3: Let the Framework Agent Build It

Open the **framework root** (`MarkdownLLM/`) as your workspace. The framework agent receives the framework's `AGENTS.md` through the configured entry route, knows the specifications, and knows how to scaffold domains. Describe what you want and select the target harness if you want lifecycle hardening — the agent runs `mdllm scaffold domains/my-domain --harness <selection> --autopush false` for the mechanical shell (templates, `git init`, `.gitignore` isolation, explicit publication choice, pre-commit hook, selected adapter projection, first commit — the whole birth sequence, deterministically) and then fills the semantic half inside `domains/my-domain/`:

- `AGENTS.md` at domain root — with `framework_root: ../..` pointing to the framework
- `skills/` — the framework's own skills (orient, end-session, retrospective, board, done-flow, walk-cue, refresh, mdllm-a2a); the workspace's own `skills/<name>/SKILL.md` arrives when a task needs one
- `things/` directory with initial examples and knowledge sub-folders (`insights/`, `conflicts/`, `retrospectives/`)

> `thing.md` is a framework foundational spec — your domain discovers it automatically via `framework_root`. Do not copy it into your domain.

### Step 4: Open Your Domain as Its Own Workspace

Once the framework agent has scaffolded your domain, open the domain folder as its own workspace:

```bash
cd domains/my-domain
code .
```

This is the handoff. From this point forward, the **domain agent** takes over — it discovers the domain's `AGENTS.md`, loads its skills, and operates within the domain. You don't return to the framework workspace for day-to-day domain work.

### Step 5: Test Your Domain

In your domain workspace, the domain agent should:
- Deliver `AGENTS.md` through the harness's verified direct, pointer, or explicit-bootstrap route
- Load your skills and understand the domain
- Follow the workflow when you make requests
- Reason according to your principles

If the agent doesn't behave as expected, refine your skills — they're the guidance that shapes reasoning.

### Step 6: Use It, Refine It, Grow It

This is where the real value emerges. You use the domain. You run workflows. You consume the output. And then you come back with feedback:

- "This workflow needs an extra step before the final gate"
- "The Workspace Rules should say: capture rationale, not just decisions"
- "We need a new thing type for tracking remediation actions"
- "The agent is being too conservative — loosen this constraint"

Update AGENTS.md and skills. Define new thing types. Adjust workflows. The agent picks up every change next session — no reconfiguration needed. Your domain becomes more precise, more useful, more aligned with how you actually work. Commit everything to git — it's your audit trail and the mechanism that makes state persistent.

---

## Minimal vs. Complex Domains

### Minimal Domain (1-2 workflows)

Essentials, can be concise:

- **AGENTS.md** — the entry point: *Purpose, Persona and Expertise* (a few hundred words on why the workspace exists and how it works) and short *Workspace Rules* for every read and write
- **One `workflow-definition`** — the single process, as data
- **Skills** — none needed at first; add `skills/<name>/SKILL.md` when a kind of task keeps coming back

**Example:** Life Manager (simple task tracking), Business Process Analysis (single five-phase analysis).

### Complex Domain (multiple workflows/processes)

The same pieces, scaled:

- **AGENTS.md** — a fuller *Purpose, Persona and Expertise* (may define multiple reasoning lenses) and *Workspace Rules* covering more thing types and boundaries
- **Several `workflow-definition`s** — one per process, stages naming their skill where one applies
- **Skills** — one per recurring kind of task, each with a "use when" description

**Example:** Financial System (with transactions, budgets, investments), Large Enterprise Application (with multiple concurrent workflows).

---

## Domain-Specific Reasoning Patterns (Optional)

For domains with constraints, compliance requirements, or specialized reasoning, define **reasoning lenses** in AGENTS.md (*Purpose, Persona and Expertise*, or *Workspace Rules* when a lens must hold on every read or write).

### What Are Reasoning Lenses?

Reasoning lenses are frameworks that guide how LLMs should evaluate decisions. Instead of encoding constraints as rigid rules, you encode them as reasoning patterns the LLM naturally applies.

**Example: Compliance-Heavy Domain**

```markdown
## Reasoning Lenses

When working in this domain, reason through three perspectives:

### Lens 1: Domain Logic
What does this accomplish in the domain's terms? What's the business outcome?

### Lens 2: Compliance Logic
Would this violate GDPR, data residency, audit logs, or regulatory constraints? Can we mitigate?

### Lens 3: Audit Logic
Can we explain this decision to a regulator? Is it traceable and justified?

**All three lenses must align** before proceeding. Surface conflicts to the user.
```

**Why this works:**
- LLMs naturally reason through multiple perspectives
- Lenses encode constraints without becoming rigid rules
- Conflicts become explicit
- Decisions are explainable and traceable

---

## The Deterministic Floor (v3): Schema, Hook, Kernel

Since framework v3.0, three mechanical pieces are part of every new domain's
scaffold — they replace diligence with construction:

**1. Declare a normative schema.** Copy `templates/_schema.yaml.template` to
`things/_schema.yaml` and declare your thing types, their status vocabularies,
and your relation vocabulary. Without a schema, `mdllm validate` falls back to
the default workflow vocabulary at advisory (Warning) severity; with one, your
domain's own rules are enforced as Errors. The schema is the contract — status
vocabularies are domain-owned, not framework-fixed.

**2. Install the pre-commit hook.** From the framework root:
`python tools/mdllm.py install-hook <domain-path>`. From then on, things with
structural errors physically cannot be committed. Never re-perform mechanical
checks by reasoning; never bypass the hook — if validation blocks a legitimate
change, the schema is wrong, fix it with the human.

**3. Load the kernel, not the specs.** The domain AGENTS.md "On Startup"
section should load `{framework_root}/kernel.md` (operative rules at a small
fraction of the full-spec cost) instead of the full foundational specs. Load a full spec only when
reasoning *about* the framework or when the kernel doesn't settle an ambiguity.

Two knowledge primitives also matter at scaffold time:

- **Decisions with pinned inputs** (`provenance.md`): when an output's
  correctness depends on a judgement over domain knowledge, record a
  `type: decision` thing in `things/decisions/` with `informed_by: [{id,
  commit}]` pins. `mdllm provenance <domain>` enforces the chain — including
  the quarantine rule: nothing may rest on an unverified `origin: external`
  thing.
- **Behavioural evals** (`evals/README.md`): once a workflow has a contracted
  end state, encode it as a fixture and run `mdllm eval <domain> --fixture
  <file>` as a regression net over committed state.

---

## Getting Started: Complete Checklist

- [ ] **Prerequisites** — Confirm you have an LLM tool with file-system access and a tested entry route; a product name alone is not evidence
- [ ] **Understand** — Read `llm-driven-systems.manifesto.md` and `thing.md`
- [ ] **Plan** — Answer: What problem? What atomic units? What workflows?
- [ ] **Acquire framework** — Fetch the README-named immutable release commit and verify the installer hash; do not treat a moving branch as install authority
- [ ] **Scaffold domain** — `mdllm scaffold domains/my-domain --harness <selection> --autopush false` (use true only for an explicit standing publication instruction). Never hand-create the directory or its git repo — birth is mechanical (this checklist once said "create the folder and initialise a git repo", contradicting Step 1 above; hand-rolled births drop steps)
- [ ] **Fill the semantic half** — Tell the framework agent to complete AGENTS.md's authored sections (purpose, persona, *Workspace Rules*) and declare types in `_schema.yaml`; skills come later, when a task needs one
- [ ] **Open domain workspace** — Open the domain folder as its own workspace — the domain agent takes over from here
- [ ] **Nothing to set up for session memory** — forward state is the thing graph (surfaced by the `mdllm session-start` orient view) and the backward record is the commit stream; `continuity.md` and `WORKLOG.md` are retired (v3.17)
- [ ] **Understand thing.md** — The atomic unit specification (including triggers) — do NOT copy it into your domain
- [ ] **Declare the schema** — Copy `templates/_schema.yaml.template` to `things/_schema.yaml`: types, status vocabularies, relations (enforced by `mdllm validate`)
- [ ] **Install the hook** — `mdllm install-hook <domain-path>` so structural errors cannot be committed
- [ ] **Add semantic validation rules** — Judgement-level rules in AGENTS.md's *Workspace Rules* (the agent's layer, per `validate.thing.md` v2.0; the mechanical layer is the tool's)
- [ ] **Define commit conventions** — Follow `git-workflow.md` patterns for structured commit messages
- [ ] **Enable tooling** — Configure the chosen entry route; inspect any project-bound lifecycle adapter with doctor plus `adapter-install --dry-run`
- [ ] **Test** — Verify the domain agent receives AGENTS.md before work, and label the result automatic, pointer-mediated, or manual exactly as observed
- [ ] **Iterate** — Refine skills as you learn what works
- [ ] **Commit** — Version control everything in git with meaningful messages

---

## The Self-Describing Principle

The MarkdownLLM framework itself is a domain within this framework. Its specifications are things with YAML frontmatter, relationships, statuses, and versions. The framework's AGENTS.md orchestrates its own evolution.

**What this means for you:**

When you create a domain, your AGENTS.md, skills, and even documentation can be things. They can have frontmatter. They can have relationships to each other. They can be validated. They can have statuses (`draft`, `evolving`, `stable`).

This is not required — a minimal domain can have simple skill files without full thing metadata. But as your domain matures, giving your skills and documentation the same structure as your data things creates:

- **Navigability** — The agent can traverse relationships between your specs and your data
- **Maturity tracking** — You can see which skills are stable vs. still evolving
- **Validation** — The same validation skill that checks your things can check your specs
- **Consistency** — One pattern, everywhere, no special cases

This is the fractal nature of the framework: the same structure at every scale, from the framework itself down to a single thing instance.

---

## Key Takeaways

1. **Three layers, one pattern:** Agent (orchestration) → Skills (capabilities) → Things (data)
2. **Entry contract arrives:** A verified direct/pointer route auto-loads it; an explicit-bootstrap route emits it before work
3. **Skills are composable:** Each skill stands alone but references others
4. **Things follow spec:** All instances follow `thing.md` patterns (including triggers)
5. **Everything is a thing:** Your domain's specs, skills, and data all share the same structure (YAML frontmatter + markdown body). The framework itself follows this pattern — it is self-describing.
6. **Git is the state machine:** Commits are where state becomes real. Commit at meaningful boundaries. Structured messages make git log a domain narrative. See `git-workflow.md`.
7. **Interface is existing routes:** Use VS Code, CLI, mobile, voice — whatever connects you to an LLM. Don't build a new interface. See `interface.md`.
8. **Validation is built in:** `validate.thing.md` checks structural integrity, referential consistency, and semantic coherence. Domain-specific rules live in AGENTS.md's *Workspace Rules*.
9. **Vendor agnostic by contract, evidence-specific in operation:** The files and floor are portable; each discovery and lifecycle claim names the harness that proved it
10. **Transparent:** Everything versioned in git; all logic explicit and readable; two audit layers (git log — `mdllm worklog` views it; git diff)
11. **Knowledge compounds:** Session insights, contradictions, and retrospectives accumulate as first-class `type: insight`, `type: conflict`, and `type: retrospective` things. The domain learns across sessions, not just within them.
