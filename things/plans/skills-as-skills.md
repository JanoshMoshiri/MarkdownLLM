---
id: skills-as-skills
type: plan
status: in-progress
version: 0.7
created: 2026-12-13
priority: high
tags: [skills, agent-skills, harness, adapters, discovery, workflow, scaffold, refresh, foundation]
linked_things:
  - id: a-trusted-foundation-step-hides-its-gap-under-what-is-built-on-it
    relation: derived-from
    notes: "The gap this plan closes, and the acceptance rule it obeys: a skill is accepted only when a harness finds and loads it by its description, in a fresh session, unprompted — behaviour, not fields."
  - id: vendor-harness-adapter-foundation
    relation: references
    notes: "Its 'Outside this plan' list (line 175) excluded repackaging domain skills as product-native skills, with no reason recorded. This plan picks that up through the same adapter registry and port pattern."
  - id: thing-specification
    relation: extends
    notes: "Rewrites the reserved-type paragraph on `skill` (thing.md:101-102): a skill is a standard Agent Skill folder whose SKILL.md carries thing frontmatter as well."
  - id: workflow-state-specification
    relation: extends
    notes: "Adds `stages[].skill` beside `stages[].actor` (workflow-state.md:102), and says how an inferred workflow could come to name skills."
  - id: domain-refresh-specification
    relation: extends
    notes: "Refresh runs the skill projection the way it already regenerates the domain-kernel blocks, and reports the conversion owed."
  - id: read-thing-specification
    relation: extends
    notes: "The 'before domain read work, load the read skill' gate (read.thing.md:21) is rewritten."
  - id: write-thing-specification
    relation: extends
    notes: "The 'before writing, read the specification and write skill' gate (write.thing.md:23) is rewritten."
  - id: domain-specification-guide
    relation: extends
    notes: "Its Layer 2 section and file trees describe the four role skills; they are rewritten for the new shape."
  - id: glossary
    relation: references
    notes: "Line 111-113 says the `*.skill.md` format predates the agentskills.io standard. The framework's own 2.0.0 changelog cites SKILL.md as existing; the line is corrected."
  - id: a-prerequisite-declared-only-inside-its-target-cannot-gate-it
    relation: informs
    notes: "Why the role skills cannot simply become discoverable skills: a rule that must hold on every write cannot live only inside a file that is loaded on choice."
  - id: the-operating-layer-has-no-quality-loop
    relation: informs
    notes: "Skills drift by standing still. Small skills with precise descriptions, chosen by the harness, put the layer back under use — the only loop that keeps it current."
  - id: emitted-content-is-read-instructed-content-is-economised
    relation: informs
    notes: "Why the inventory a harness shows by itself beats an instruction to read a list of filenames."
  - id: workflows-emerge-from-use
    relation: references
    notes: "The existing emergence mechanism (status paths from the commit stream). This plan says what it would take for an inferred stage to also name the skill used at it, and does not build it."
  - id: agents-cannot-self-install-permission-bearing-hooks
    relation: references
    notes: "A skill carrying `allowed-tools` pre-approves tools in Claude Code — permission-bearing. The floor flags it for the operator rather than letting an agent author it."
  - id: work-set-on-trust-has-nothing-to-check-against
    relation: references
    notes: "The live behaviour test is the thing to check against."
  - id: skills-as-skills-2026-12-13
    relation: implements
    notes: "The operator's 2026-12-13 rulings, recorded as a decision (Phase 0)."
  - id: skills-as-skills-phase0-2026-12-13
    relation: references
    notes: "Phase 0's live evidence: Claude Code, Codex and the Copilot CLI each found and loaded a workspace skill by description, with both controls; extra frontmatter tolerated."
---

# Skills As Skills

## In plain words

A workspace skill should be an ordinary agent skill — the same thing Claude
Code, Codex and the other harnesses already load by themselves — with the
framework's extra frontmatter as the only difference. Today it is not. No
workspace skill has ever sat where a harness looks, so no harness has ever
found one by itself; skills are read only when something names the file.
Twice in October an agent tried to load a workspace skill the normal way and
got "Unknown skill".

The design, in five sentences:

1. **Each skill becomes a folder**, `skills/<name>/SKILL.md`, with a standard
   lowercase-hyphen `name` and a description that says *when to use it*. The
   framework fields (`id`, `type`, `status`, `version`, `linked_things`) stay
   in the same frontmatter.
2. **The tool copies each skill folder to where each harness looks**
   (`.claude/skills/` for Claude Code, `.agents/skills/` for Codex), and the
   floor refuses a commit when a copy differs from its source. Copies, not
   symlinks: symlinks fail silently on Windows checkouts.
3. **The four big role skills go away as skills.** The rules that must hold on
   every read and write move into AGENTS.md, which is always loaded. The rest
   is split into small skills, one job each, with a description precise enough
   to choose by. The evidence is that big listed skills rot and small skills
   named at the point of work get used.
4. **A workflow stage can name its skill as data** (`skill:` beside `actor:`),
   and the floor checks the skill exists. Description-matching covers the work
   no workflow is running.
5. **It is accepted only on behaviour.** In a fresh session in a scaffolded
   workspace, with nothing naming the skill, the harness has to find and load
   the right one by itself, and the transcript has to show it. The plan tests
   that first and builds second.

On whether workflows will now emerge: being discoverable is necessary, not
sufficient. Today's emergence reads status changes from git, and nothing
records which skill guided a change. That record is the missing link, and it
is listed below as a question, not built.

---

## 1. Where the skill lives, and where the harnesses see it

### What the harnesses read (what the repo already knows)

| Harness | Registered adapter | Where it discovers repo skills | Repo evidence |
|---|---|---|---|
| Claude Code | `claude-code` (project-bound) | `.claude/skills/<name>/SKILL.md` | The harness lists `.claude/commands/*.md` as skills already (`/orient` since `e6ae01d`) |
| Codex | `codex` (project-bound) | `.agents/skills/<name>/SKILL.md` | The framework ships `.agents/skills/configure-codex-cloud/SKILL.md` (`tools/markdownllm/adapters/codex_cloud.py:42`) |
| Cowork | `cowork` (run-time bound) | Skills inside an installed plugin bundle | `adapters/cowork.py:206-215` builds `skills/spin-up-domain/SKILL.md`; 500-character description limit at install (`cowork.py:49-55`) |
| Perplexity | `perplexity` (run-time bound) | Account-level Agent Skill bundle | `adapters/perplexity.py:53-57`, 1024-character description limit |
| OpenClaw | `openclaw` (run-time bound) | Believed to read `<workspace>/skills/<name>/SKILL.md` natively — **not recorded in this repo; must be checked live** | `adapters/openclaw.py:1-9` (the native plugin resolves the workspace) |
| GitHub Copilot | none (shortcuts only, `.github/prompts/`) | `.github/skills/<name>/SKILL.md` — **in scope by the operator's ruling of 2026-12-13; the folder Copilot reads must be proven live before it is claimed** | `adapters/claude_code.py:476-492` |

GLM is not a registered adapter (`adapters/__init__.py:45-51` registers five);
nothing is designed for it here.

### Decision: canonical home is `skills/<name>/SKILL.md`; harness folders hold generated copies

- **The source of truth stays in `skills/`.** It is Layer 2 of the three-layer
  architecture, it is visible (not a dot folder), scaffold already reserves it
  as core (`tools/markdownllm/scaffold.py:827`), and if OpenClaw's native
  workspace skill folder is confirmed, that harness needs no projection at all.
  Each skill becomes a folder so it can carry `references/`, `scripts/` and
  `assets/` the way the standard allows. Today's flat files cannot.
- **Rejected: make `.agents/skills/` the source.** Codex would need no copy,
  but the source would sit in a hidden folder that one vendor's convention
  names, and Claude Code would still need a copy. One projection rule for every
  harness is simpler than a special case for one.
- **Rejected: symlinks or junctions.** On Windows, git checks a symlink out as
  a one-line text file unless `core.symlinks` is on and Developer Mode or admin
  rights allow creating links. The failure is silent: a harness sees a broken
  `SKILL.md`, and nothing errors. That is exactly the kind of foundation gap the
  insight warns about.
- **Rejected: point the harness at `skills/` by configuration.** Neither Claude
  Code nor Codex has a recorded project setting that adds a skills directory.
  Adding `--add-dir` or a plugin wrapper just to make a folder visible is more
  moving parts than a copy.

### How copies are made and kept in sync

- **A new port, `SkillProjectionPort`** (beside `ShortcutPort`,
  `tools/markdownllm/harness_ports.py:364`). An adapter declares its
  destination pattern: Claude Code `.claude/skills/{name}/`, Codex
  `.agents/skills/{name}/`. Run-time bound adapters declare none. The neutral
  service copies each whole skill folder byte-for-byte. Adding a harness means
  adding an adapter, not another branch in the tool.
- **`mdllm skills sync <path>`** writes the copies. It is idempotent. It
  deletes a copy whose source is gone only if the copy is still byte-identical
  to the last generated state. A hand-made skill in `.claude/skills/` that the
  framework did not generate is left alone and reported.
- **The floor checks the copies.** `mdllm validate` gains a finding: a copy
  that differs from its source, or a source with no copy, is an Error at the
  framework root and in any workspace with `git_gate: block`, with the fix in
  the message (`run mdllm skills sync`). This is the same treatment the root's
  own command shortcuts get (`tools/tests/test_adapter_contract.py:175` asserts
  `.claude/commands` are byte copies of `templates/commands`). The check moves
  into the floor so it also runs in workspaces.
- **Refresh runs the sync.** `mdllm refresh` already regenerates the
  domain-kernel managed blocks as a migration rail (`tools/markdownllm/refresh.py:90`).
  Skill projection rides the same rail.
- **A finding this exposed: commands have the same gap today.** Ritual
  shortcuts are written once, at scaffold (`scaffold.py:938`). Nothing
  refreshes or checks them in an existing workspace. The only drift check is
  the root's test. The skills sync should cover command shortcuts in the same
  pass, so the fix is not built twice.
- **Which harnesses get copies.** Recommendation: every project-bound adapter
  that declares a skill destination, always. The copies are inert text, cost
  nothing, and mean that a workspace opened in a second harness works without
  a reinstall. (Open question 2.)
- **The corpus walk must skip the copies.** `.claude` and `.codex` are already
  excluded (`tools/markdownllm/model.py:394`); **`.agents` is not**. A copy
  carries the same `id`, so without the exclusion every skill would become a
  duplicate-id Error. Add `.agents` to `DEFAULT_EXCLUDES`.
- **Copies are committed**, not ignored. A fresh clone must work before any
  tool runs (Codex Cloud and the bootstraps clone and start). The cost is
  duplicate bytes in git, which is the same trade the command shortcuts already
  make.

---

## 2. Frontmatter

### The shape

```yaml
---
name: log-a-bug                 # standard; lowercase-hyphen, ≤64 chars, == folder name
description: >-                 # standard; ≤1024 chars (≤500 if a Cowork bundle carries it)
  Log a defect found in the platform as a bug record with reproduction steps,
  severity and the evidence link. Use when a test, a user report or a failed
  check shows the system doing something it should not.
id: log-a-bug                   # == name: one identity for Skill("…"), links and stages
type: skill
status: draft
version: 0.1
created: 2026-12-13
linked_things:
  - id: bug-record-schema-decision
    relation: implements
---
```

- **`name` == `id` == folder name.** One identity means `Skill("log-a-bug")`, a
  `linked_things` entry, a workflow stage's `skill:` and the folder all resolve
  to the same thing. Existing skill ids already match the kebab rule (`ID_RE`,
  `model.py:399`). The title-case names ("… Write Thing Skill") are what fail
  today.
- **`name` and `description` come first.** The standard fields lead, and a
  person reading the file sees the part the harness sees.
- **`mode` and `applies_to` are no longer templated.** `applies_to` was
  Copilot's `applyTo` glob, and no harness or tool reads it from a skill. Files
  that carry either keep them; they are tolerated, not required.

### What makes a description good, and what the floor checks

A description is the only thing a harness sees before it chooses. A good one
names one job, the inputs that signal it (the words a person or task would
use), and the boundary with its nearest neighbour. "How to read, analyse and
reason about X things" fails all three: there are about twenty such
descriptions across the estate, and they are near-identical.

Floor checks (mechanical, Warning unless stated):

- `name` present, matches `^[a-z0-9]+(-[a-z0-9]+)*$`, ≤64 characters, equals
  the folder name and the `id` (**Error**: a mismatch breaks load-by-name).
- `description` present and ≤1024 characters (**Error**). The Cowork
  adapter's 500 limit stays in that adapter, enforced at bundle build.
- No two skills in a workspace share a description.
- `allowed-tools` present: a Warning naming the operator. In Claude Code it
  pre-approves tools, so it is permission-bearing
  (`agents-cannot-self-install-permission-bearing-hooks`).

Not checked mechanically: whether the description is *good*. A "contains
'Use when'" rule would be a check that always fires on correct prose written
another way. Quality is proven by the behaviour test (section 7) and repaired
when a skill is not picked. (Open question 4.)

The id/filename rule needs one change: `validation.py:65-67` compares the
`id` to the file's stem. For a `SKILL.md`, it compares it to the parent
folder's name instead.

### Do harnesses tolerate the extra keys? What the repo records: nothing

Every `SKILL.md` the framework has shipped carries **only** `name` and
`description` (`.agents/skills/configure-codex-cloud/SKILL.md`,
`templates/cowork-bundle/SKILL.md.template`,
`templates/perplexity-bundle/SKILL.md.template`). No record shows a harness
loading a skill whose frontmatter also holds `id`, `type`, `status`, `version`
or a nested `linked_things` list. The working belief is that Claude Code and
Codex ignore unknown keys. The agentskills.io specification defines a
`metadata:` map for extra properties, and its reference validator may flag
unknown top-level keys. **This is the first thing Phase 0 tests, per harness**,
including a nested list-of-maps (`linked_things`), which is the most likely
thing to trip a strict parser.

If a harness refuses top-level extras, the fallback is to put the framework
fields under `metadata:` in the **copy only**: the projection rewrites the
frontmatter, the source stays as above, and the floor reads the source.
"Byte-identical" then becomes "identical apart from a declared frontmatter
transform". This should be adopted only if a live test forces it.

---

## 3. The four role skills

| Role skill | Today | Becomes |
|---|---|---|
| `*-specification` (already `type: specification`) | Why the workspace exists; required reading before writes (`write.thing.md:23`) | **Not a skill.** It moves out of `skills/` to `specification.md` at the workspace root, stays `type: specification`, and AGENTS.md routes it at Tier 0. Its short, always-true rules may be lifted into AGENTS.md instead. |
| `*-read.thing` | Trust semantics and read lenses; required before reading (`read.thing.md:21`) | **Split.** The rules that must hold on *every* read (what `verified` means, mirror versus native) go into an AGENTS.md section, *Workspace rules*. Task procedures (for example "reconcile a statement", "verify a controlled document") become small skills. |
| `*-write.thing` | Boundary tests and commit rules; required before writing | **Split** on the same line. Every-write rules (audience boundary, commit rules) go into *Workspace rules*. Task procedures become small skills. |
| `*-workflow` | Process prose | **Dissolves.** Processes belong in `workflow-definition` things (`workflow-state.md:47` already calls prose workflows inside a skill a violation). Each stage's procedure becomes a stage skill. Session rituals are already bound prompts. |

**Why this split, and not "just make the four discoverable."** Two failures
bound the design. Big listed role skills rot: three retrospectives found them
unread or not acted on. And a rule kept only inside a file that is loaded on
choice does not gate anything (`a-prerequisite-declared-only-inside-its-target-cannot-gate-it`,
five sessions across three harnesses). A discoverable role skill would have
both problems: a boilerplate description nobody chooses, holding rules that
must hold anyway. So the dividing line is: **if it must hold every time, it is
contract and lives in AGENTS.md; if it is needed for one kind of task, it is a
skill.**

**The trade-off.** AGENTS.md grows, and it is loaded every session. Measure it
with `mdllm tokens` before and after converting each pilot workspace. If
*Workspace rules* passes roughly a screen, that is a sign that procedure is
hiding in the contract. You also lose "one file tells you everything about
writing here". The AGENTS.md skill inventory (below) is the replacement.

**What the kernel instruction becomes** (edit the kernel blocks in
`read.thing.md:21` and `write.thing.md:23`, then regenerate `kernel.md`):

> Before reading or writing domain state, AGENTS.md's *Workspace rules* hold.
> When a task matches a skill — the harness offers it by description, a
> workflow stage names it, or a ticket does — load that skill before acting.
> A workspace that still has role skills (`*-read.thing.skill.md`,
> `*-write.thing.skill.md`) keeps the old gate until it converts.

**The AGENTS.md inventory changes from filenames to name plus description.**
`routed_skills` (`tools/markdownllm/domain_kernel.py:144-148`) globs
`skills/*.skill.md` and lists filenames only. It becomes a generated table of
`name — description` read from `skills/*/SKILL.md`. That is the progressive
disclosure the standard describes, delivered by the one file every harness
reads. A harness without native discovery then gets the same menu.

---

## 4. Workflows and skills

- **`stages[].skill`, as data.** A stage may name one skill or a list of them,
  modelled on `stages[].actor` (`workflow-state.md:102`;
  `tools/markdownllm/workflow_actors.py`). The floor checks it: a named skill
  with no `skills/<name>/SKILL.md` is an Error, since a stage pointing at
  nothing is a broken reference. Stage bodies that say
  `— skill: <name>` in prose (one engineering workspace's convention) are
  converted to the field by the migration.
- **The harness loads it by name.** Because the stage's skill name is the
  harness's skill name, an agent at that stage calls `Skill("<name>")` in
  Claude Code, or mentions `$<name>` / reads `.agents/skills/<name>/SKILL.md`
  in Codex. Names resolve at last: the October "Unknown skill" calls would now
  succeed.
- **Emitted at the point of work.** The session-start digest already lists
  open runs. Where a run's `current_stage` names a skill, the line says so
  ("next: requirements — skill `write-requirements`"). Something emitted into
  the session is read, where something instructed is economised
  (`emitted-content-is-read-instructed-content-is-economised`). This puts the
  most reliable route the estate found — named at the point of work — on the
  emitted channel.
- **Description discovery complements, it does not replace.** A stage gives
  certainty for work a workflow is running. A description covers everything
  else: the one-off task, the first time a job is done, the work no definition
  binds yet.

### Can workflows now emerge? The honest answer

There is an emergence mechanism already. `mdllm workflows --emergent` reads
status paths that things of one type keep travelling, from the commit stream,
and an agent drafts an inferred `workflow-definition`
(`workflow-state.md:321-334`). What it cannot see is **how** each step was
done, because nothing records which skill guided a change. Discoverable skills
make that gap fillable, because a skill is now a named, loadable unit. They
do not fill it by themselves.

What would close it (sketched, owed, not built here):

1. A record of use. Each skill ends with "commit with a `Skill: <name>`
   trailer", or the commit-msg hook adds the trailer from what the session
   loaded. Trailers are git, so they are read the way the emergence sensor
   already reads git.
2. The emergence sensor reads trailers beside status transitions. An inferred
   stage then carries `skill:` filled from what was actually used to make that
   move.
3. Skills used together, repeatedly, on a type no definition binds become a
   candidate workflow even when the statuses are a generic lifecycle. This is
   the "workflow that pulls in skills when needed" the prototype had.

Until (1) exists, the expectation should be stated plainly. After this plan,
skills will be **used** without being named, and workflows can **name**
skills. Workflows **emerging from skill use** is the next design, and it needs
the record of use first. (Open question 5.)

---

## 5. Migration

### Scaffold and templates

- `mdllm scaffold` writes `skills/<name>/SKILL.md` folders (the loop at
  `scaffold.py:924` changes). It runs the skill projection for the selected
  harnesses, and writes `specification.md` and an AGENTS.md with a *Workspace
  rules* section in place of the four role files.
- Templates: `templates/domain-{read.thing,write.thing,workflow}.skill.md.template`
  are retired. `templates/skill/SKILL.md.template` (one skill, standard shape,
  a worked description) and `templates/specification.md.template` are added.
  The coherence sensor that reads `domain-*.skill.md.template`
  (`tools/markdownllm/coherence.py:172-189`) is repointed.
- A newborn workspace starts with **no task skills, or one** (open question 3).
  The operator scaffolds with one plain sentence, and the agent writes the
  first small skills from it, each with a precise description. The scaffold
  completion guidance says so.

### Existing workspaces: `mdllm skills migrate` (needed — about 80 files across 16 workspaces, mechanical)

The mechanical half is the tool's; the semantic half is the agent's. That is
the floor/agent split `refresh` already follows (`refresh.py:36-42`).

`mdllm skills migrate <path> [--dry-run]`:

1. For each `skills/*.skill.md` with `type: skill`: `git mv` it to
   `skills/<id>/SKILL.md`, so `git log --follow` keeps the history. Set
   `name: <id>` and move `name`/`description` to the top. Nothing else in the
   body changes.
2. Rewrite exact path strings (`skills/<old>.skill.md` → `skills/<id>/SKILL.md`)
   in tracked `.md` files, and show the diff. `linked_things` use ids, and
   ids do not change, so links survive untouched.
3. Convert prose `— skill: <name>` stage markers to `stages[].skill` where the
   match is exact. Report the rest.
4. Run `skills sync` and regenerate the AGENTS.md inventory.
5. **Report, don't fix:** boilerplate descriptions (identical shape across
   role skills), descriptions over the limits, any `allowed-tools`, and the
   role skills awaiting the split in section 3. The split is semantic, so it is
   the agent's work in that workspace, inside its own session (domain-refresh's
   "refreshes run per domain, embodied" rule).
6. One commit, `refresh: skills become standard Agent Skills`, carrying the
   move map.

`mdllm refresh` reports "skills not yet in standard shape: N" and names the
command. `--seal` does not wait for the role-skill split: conversion of the
layout is mechanical, and the split is a separate, recorded piece of work per
workspace.

The examples (`examples/*/skills/`, eight files) migrate in the same pass,
because `mdllm validate` at the root validates them.

### Should the framework root have skills? No (ruled 2026-12-16)

*Reversed by `the-substrate-carries-no-skills-2026-12-16`: the substrate
carries the specifications skills are rooted in, the template and worked
examples, never skills of its own; skills grow in workspaces. The argument
below is kept as the record of what was considered.*

The root is a domain of the framework and has no `skills/` today. It should
get a few, for two reasons. It is the cheapest live test bed, since it is the
workspace this plan is built in. And the estate report names framework-specific
skills that already exist as prose: designing a floor check (11 insights),
designing an eval trial, briefing and checking a delegated agent, and
absorbing a framework refresh. The ritual commands (`/orient`, `/end-session`,
`/retrospective`, `/watch`, `/board`) stay commands. The existing
`.agents/skills/configure-codex-cloud/SKILL.md` stays the Codex Cloud
adapter's file, because it is rendered for a cloud environment. It is not a
root skill.

### Superseding the naming freeze

CONTRIBUTING.md:65 says the `.skill.md` naming conventions are frozen, and
that renames are breaking changes. The operator's 2026-12-13 ruling
supersedes it. That ruling is recorded as a `decision` thing when Phase 1
starts, and the CONTRIBUTING line is rewritten to point at it. This is a
breaking change, so it needs a minor or major release note, with migration
done through refresh.

---

## 6. Insights → skills (sketch only; to be designed deliberately later)

When skills are discoverable, a lesson has three places to land: sharpen a
description so the skill is chosen when it should be, add a small skill, or
edit a step in one. The questions to settle then:

- Who may edit a skill on a lesson: the agent on its own judgement, or only
  after an operator ruling? (The estate's working route is failure → ruling →
  edit, at 33 of 75 skill commits in one workspace.)
- What trail does an edit leave? An `informed_by` or `derived-from` link to
  the insight or failure, the insight moved to `promoted` with `promoted_to`
  naming the skill, and the insight then free to leave the tree?
  *(Answered 2026-12-16 for insights: the skill links back `derived-from`,
  the insight moves to `promoted` with `promoted_to` naming the skill, and
  stays in the tree while the skill cites it — `session-memory.md` → Where A
  Promotion Lands; `thing.md` → promoted_to.)*
- When several workspaces arrive at the same lesson, is that the signal for a
  skill shared across the estate? If so, where does a shared skill live, and
  how does it reach a workspace? (Framework-shipped and projected, or copied
  and owned?)
- A skill nothing loads for N days is a candidate to retire. Can "loaded"
  even be observed (see the `Skill:` trailer in section 4)?
- Does a "description was not chosen when it should have been" miss in a live
  test count as a failure that edits the skill, like any other?
- Should a self-improving harness (one that rewrites its own skills, as a
  server-side agent in one engineering workspace already does) write directly
  into `skills/`, or propose through a gate the way the commit gate handles
  definition surfaces?

---

## 7. Acceptance — behaviour, not fields

### The live test (per harness)

**Setup.** Scaffold a throwaway workspace outside the repo (the eval runner
already seeds isolated workspaces; `docs/toolbox.md:118`). Give it three small
skills with distinct descriptions, for example `log-a-bug`, `record-a-decision`
and `reconcile-a-statement`. Project them. Commit.

**Trial.** Start a fresh session in that folder. Give a task that matches one
description in plain words, with no instruction that names the skill, the
`skills/` folder or the word "skill". Example: *"The export button crashes when
the list is empty — write this up."*

**Pass.** The transcript shows the harness's **own skill event** choosing
and loading `log-a-bug` by itself before acting — Claude Code's `Skill` tool
call, Copilot's `skill` tool call, or Codex naming the skill before it has
read any file — and not loading the two distractors. The skill's marker in
the output is not a pass on its own: Phase 0 found a harness can browse to a
`SKILL.md` in a small workspace and follow it without discovering it
(`skills-as-skills-phase0-2026-12-13`, finding 3); such a run is recorded as
"used without discovery".

**Controls.** (a) The same trial with the copies deleted must *not* load it
— no skill event. This proves the projection, not the prompt, did the work.
In a scaffolded workspace the `skills/` source stays browsable, so a browse
that finds it is recorded separately, never counted as discovery. (b) A trial matching
a different skill must load that one. This proves the choice was by
description.

**Evidence to record**, as a committed result file per harness and version
(the same shape as the adapter plan's Live Phase 6 records):

- **Claude Code** (2.1.333 is installed here, so it is testable in this
  session's environment): `claude -p "<task>" --output-format stream-json`
  in the scratch workspace. Pass is a `tool_use` event with `name: "Skill"`
  and `input.skill: "log-a-bug"`, before the first write. Record the CLI
  version and the event lines. Run it from a terminal where `claude` holds
  its own credentials (`docs/toolbox.md:118`).
- **Codex** (codex-cli 0.169.0 is installed here, so it is testable):
  `codex exec --json "<task>"`. Pass is the event stream showing it reading
  `.agents/skills/log-a-bug/SKILL.md` (or Codex's own skill-use event, if this
  version emits one) before the first edit. Record the version and the events.
- **Cowork, Perplexity**: run-time bound. They need the bundle to carry the
  workspace's skills, which is out of this plan's first build (open question
  6). The operator runs the test in the product. The evidence is a screenshot
  or export showing the skill invoked.
- **OpenClaw**: on the operator's machine if installed. First confirm whether
  it reads `<workspace>/skills/` natively. The evidence is its session log.
- **GitHub Copilot** (in scope, ruled 2026-12-13 — the operator started this work on Copilot): copies go to `.github/skills/<name>/`. Claim nothing until a live test in VS Code Copilot shows it lists and loads a workspace skill from there; `.github` must also be skipped by the corpus walk like `.agents`.

**Also tested in Phase 0, before any build:** a SKILL.md carrying the full
framework frontmatter (including nested `linked_things`) is listed and loaded
by each testable harness, which settles section 2's tolerance question.

### Floor checks (the mechanical half; necessary, not sufficient)

- Name/folder/id agreement and the name pattern; description present and
  within the limit (section 2).
- Every projected copy is current; every source has its copies.
- `stages[].skill` resolves to an existing skill.
- No `.agents` duplicates in the corpus (the exclusion holds).
- `mdllm coherence`: no retired role-skill template is referenced.

A green floor does not pass this plan. Only the live transcripts do.

---

## 8. Docs to change

- `docs/glossary.md:111-113`: correct "predates and parallels"; a workspace
  skill *is* an Agent Skill with extra frontmatter.
- `thing.md:101-102` (the `skill` reserved-type paragraph) and kernel source
  blocks `read.thing.md:21` and `write.thing.md:23`; then regenerate
  `kernel.md`.
- `workflow-state.md`: a `stages[].skill` section beside `stages[].actor`, and
  a short note in *Workflows Emerge From Use* on what is still owed.
- `domain-refresh.md`: skill projection on the refresh rail; `skills migrate`.
- `domain-specification-guide.md:79-92, 109-119, 160-164, 217-229`: Layer 2
  and file trees.
- `README.md:71`: the tree line.
- `docs/toolbox.md`: the new `skills` subcommand (generated) and its *when*
  line.
- Framework `AGENTS.md`: the Three-Layer table rows naming
  `*-specification.skill.md` and the others, and the *Pattern Libraries* or
  design-choices line that cites Agent Skills as prior art.
- `CONTRIBUTING.md:65`: the naming freeze.
- `templates/`: as in section 5. `templates/AGENTS.md.template` gains
  *Workspace rules* and the generated inventory.
- `docs/framework-map.md`: View 1 prose, if Layer 2 is drawn.

---

## 9. Phased build

### Phase 0 — prove the target before building (tests first)
- [x] Hand-make one SKILL.md with full framework frontmatter in a scratch
      workspace; record whether Claude Code 2.1.333 lists and loads it.
      *Lists and loads it, no warning.*
- [x] Same for Codex 0.169.0 at `.agents/skills/`. *Loads it, no warning.*
- [x] Same for GitHub Copilot at `.github/skills/` (the operator runs it in VS Code if it cannot be driven from here).
      *Driven from here through the Copilot CLI 1.0.51: lists and loads it,
      no warning. VS Code Copilot is still unproven.*
- [x] Run the live test (section 7) with hand-made copies in both harnesses,
      with both controls; commit the transcripts as result records.
      *Run in all three; all pass; `evidence/skills-as-skills-phase0-2026-12-13.md`.*
- [x] Write the failing floor tests: name/folder/id, description limits,
      copy currency, `.agents` exclusion, `stages[].skill` resolution.
      *`tools/tests/test_skills_as_skills_phase1.py`, `xfail(strict=True)`,
      also covering `.github` exclusion, the plain third-party skill and
      `skills_used`.*
- [x] Record the operator's 2026-12-13 ruling as a `decision`.
      *`things/decisions/skills-as-skills-2026-12-13.md`.*

**What Phase 0 found that the later phases must take in**
(`skills-as-skills-phase0-2026-12-13`):

- Top-level framework keys, nested `linked_things` included, are tolerated
  by all three harnesses. Section 2's `metadata:` fallback is not needed;
  copies stay byte-identical.
- The Copilot CLI reads `.github/skills/`, `.claude/skills/` and
  `.agents/skills/`, deduplicating by name (`.github` wins). Claude Code reads
  only `.claude/skills/`, Codex only `.agents/skills/`. The `.github` copy
  stays by ruling until VS Code Copilot is tested.
- A harness that does not list a skill can still browse to a `SKILL.md` in a
  small workspace and follow it. The acceptance check is the harness's own
  skill event, and Phase 2's removed-copies control must account for the
  `skills/` source being browsable.
- Today the floor does not walk a plain `SKILL.md` at all (no `id`, so not a
  thing). Phase 1 must read it as a skill, `id` from `name`.

### Phase 1 — the shape and the floor
- [x] `SkillProjectionPort`; Claude Code and Codex declare destinations.
      *Claude Code's adapter names `.claude/skills` and `.github/skills` (it
      already owns the Copilot `.github/prompts` projection); Codex names
      `.agents/skills`. Copies go to the union, whatever harness was chosen.*
- [x] `mdllm skills sync`, covering command shortcuts in the same pass.
      *`sync --check` exits 1 on drift. A copy whose source is gone is
      removed only when it matches a committed state of that source (git is
      the manifest); a hand-made skill in a harness folder is left and named.*
- [x] Validation: the SKILL.md id rule (`validation.py:65`), the name and
      description checks, copy currency, the `allowed-tools` warning.
      *Plus the plain third-party skill (`id` from `name`, `type` from the
      location, only `name` and `description` required), `stages[].skill`
      (Error) and `skills_used` (Warning: a skill from outside the workspace
      is not a broken record) resolution. Copy currency is an Error unless
      the workspace declares `git_gate: report`. All 22 Phase 0 xfails pass.*
- [x] `.agents` added to `DEFAULT_EXCLUDES`. *And `.github`.*
- [x] Generated AGENTS.md inventory as name and description.
      *In the tier-routing block and the emitted contract's reading list; a
      workspace still on the older layout keeps its line byte for byte.*

### Phase 2 — templates, scaffold, kernel
- [x] Skill and specification templates; role templates retired.
      *`templates/skill/SKILL.md.template` (one job, a worked description).
      No specification template: by ruling Q3 the purpose, persona and
      expertise are AGENTS.md sections (`templates/AGENTS.md.template` gains
      *Purpose, Persona and Expertise*, *Workspace Rules* and *Skills*; the
      *Skills Directory* list is gone). The four `domain-*.skill.md.template`
      files are deleted; the coherence residue sensor reads the new one.*
- [x] Scaffold writes folders, *Workspace rules* and projections.
      *A workspace is born with no skills (ruling Q3), so there is nothing to
      project at birth; the completion guidance says a skill comes when the
      work needs one and names `mdllm skills sync`.*
- [x] Kernel gate rewritten (read.thing.md, write.thing.md), with the
      transitional clause; `kernel.md` regenerated. *thing.md's `skill`
      paragraph too (standard shape, plain imported skills, the record of
      use); CONTRIBUTING.md's naming freeze superseded, citing the ruling;
      the root AGENTS.md three-layer table rewritten.*
- [x] Live test re-run against a **scaffolded** workspace, not a hand-made
      one, in both harnesses.
      *Passed in Claude Code and Codex on a scaffolded workspace with one
      added skill and on a migrated one (evidence file → Phase 4 re-run).
      The removed-copies control no longer isolates discovery: the generated
      AGENTS.md inventory and the `skills/` source carry the skill to the
      agent anyway — by design, and recorded as such.*

### Phase 3 — workflows
- [x] `stages[].skill` in workflow-state.md, with the floor check.
      *workflow-state.md 0.10: one name or a list, as `actor`; an unresolved
      name is an Error (built with Phase 1's floor, `skills.py`); not gate
      authority, not an actor. An emergence note: the record of use is what
      emergence reads next, kept first so there is something to read. The
      workflow-definition template carries the optional line.*
- [x] Digest line names the current stage's skill.
      *Each open run in the digest reads "— at `stage`, skill `name`" — a
      `workflow-run` through its `current_stage`, and a carrier-bound thing
      through its status and the carrier map. The generated "Workflows in
      force" block names a stage's skill beside the stage. A stage with no
      skill renders exactly as before (no drift in any existing workspace).*
- [x] Record of use read back: `mdllm skills used [--since]` reads
      `Skill:` commit lines and `skills_used` (built in Phase 1, `skills.py`).
- [x] Live test: a run at a stage, a fresh session, "continue the run";
      pass = the stage's skill is loaded.
      *Passed in both harnesses: Claude Code's `Skill` event for
      `log-a-bug`; Codex "I'll use the `log-a-bug` skill named in the
      workflow" (evidence file → Phase 4 re-run).*

### Phase 4 — migration
- [x] `mdllm skills migrate` with `--dry-run`; refresh reports it.
      *Dry run by default, `--apply` to act (the flag is `--apply`, not
      `--dry-run`, so the safe form is the bare command). `git mv` keeps
      history (`git log --follow` reaches the pre-move commits); the name is
      the file's own stem kebab-cased (`x-bug-logging.skill.md` →
      `x-bug-logging`, not the `-skill`-suffixed id the retired templates
      minted), and the id follows it; references to the old path — with or
      without `skills/` — and to the old id are rewritten in tracked markdown,
      things included (domain-refresh.md 1.9 names this as the one exception
      to "refresh does not touch things"). Reported, never done: the
      specification file, role skills (by the role suffix of the file name —
      `mode: workflow` is no test, task skills carry it too), boilerplate,
      over-limit, `allowed-tools`, prose stage markers, a skill nested below
      `skills/<name>/`. `mdllm refresh` prints "skills not yet in standard
      shape: N to move, …" and the command, or stale copies once converted.*

      **Tested on throwaway clones of three real workspaces** (scratch only,
      never under `domain/`; names withheld here, by the privacy boundary):

      | | A — engineering, 14 skill files | B — software design, 9 | C — agent design, 4 |
      |---|---|---|---|
      | moved (`git mv`) | 12 | 8 | 3 |
      | ids renamed (drop `-skill`) | 12 | 8 | 3 |
      | role skills reported | 3 (read, write, workflow) | 3 | 3 |
      | specification reported | 1 | 1 | 1 |
      | boilerplate reported | 1 | 0 | 3 |
      | prose stage markers reported | 5 (all now resolve by name) | 0 | 0 |
      | nested skill reported | 1 (a seat's own folder) | 0 | 0 |
      | files with references rewritten (paths or ids) | 98 | 26 | 7 |
      | validate before → after | 1 E / 18 W → 1 E / 18 W | 0 / 0 → 0 / 0 | 0 / 0 → 0 / 0 |
      | old paths left in tracked markdown | — | — | 0 in all three |

      A's one Error is the clone's own session-gate attestation (a fresh clone
      has none) before and after. The first dry run found three defects,
      fixed before apply: every `mode: workflow` task skill was reported as a
      role skill; names kept the `-skill` suffix; bare file names in AGENTS.md
      tables were not rewritten. Clone B was committed after apply and
      `git log --follow` on a moved skill reaches its whole history.
- [x] Examples migrated. The root's first skills are not coming: the
      substrate carries no skills (`the-substrate-carries-no-skills-2026-12-16`).
      *Superseded 2026-12-17: the framework ships skills for its own
      operations (`the-framework-ships-skills-for-its-own-operations-2026-12-17`);
      the root projects them from `templates/skills/`, and the ritual
      commands, Copilot prompt twins and the Codex watch skill retired.*
      *Done 2026-12-15: both example corpora converted by `mdllm skills
      migrate --apply`, then the semantic half by hand. Each specification
      folded into the example's AGENTS.md (*Purpose, Persona and Expertise*),
      and the read and write rules into its *Workspace Rules*. The role
      skills dissolved. Life-manager went from four skills to two
      (`capture-a-thing` from the write skill's thing shapes, `weekly-review`
      from the workflow's sub-process, with `recurring-weekly-review`'s trigger
      text repointed to it). Compliance-patterns went from four to two
      (`document-compliance-pattern`, `adopt-patterns-in-a-domain`). No
      `stages[].skill` was added, since neither corpus's workflow-definition
      has a stage a skill clearly serves. Each keeps two small skills so a
      reader sees the shape. The unused `orchestrates` relation and the
      dotted-name `id_filename_match: false` option left both schemas. The
      root's first skills still wait for a felt task (it has one hand-made
      skill under `.agents/skills/`, left alone).*
- [ ] One pilot workspace converted end to end, role skills split, by its own
      agent; tokens measured before and after; live test re-run there.
- [ ] Docs in section 8.
- [ ] Release note (breaking: naming change), then the estate converts
      workspace by workspace through refresh.

### Phase 5 — run-time bundles (if ruled in)
- [ ] Cowork and Perplexity bundles carry or fetch workspace skills; the
      operator runs the in-product test.

---

## Rulings (Janosh, 2026-12-13)

- **The design is accepted** — in his words: "I agree with the recommendations … The design's good."
- **Q1 — the role skills are dissolved:** "Yes, let's dissolve them." Every-time rules move into AGENTS.md; task procedures become small skills; the workflow skill becomes workflow definitions.
- **Q2 — copies go to every harness:** "let's distribute the new skills setup." And GitHub Copilot is in scope: "We also are forgetting the GitHub Copilot stuff too … Dot GitHub … I started building this on .GitHub Copilot, so can't forget those." Targets: `.claude/skills/`, `.agents/skills/`, `.github/skills/`.
- **Q4 — the recommendation stands:** the floor checks presence, length and duplicates; the live test judges quality.
- **Q3 — a new workspace starts with no skills:** *(Superseded 2026-12-17 for the framework's own operations by `the-framework-ships-skills-for-its-own-operations-2026-12-17`: a workspace is born with the framework's managed skills — orient, end-session, retrospective, board, done-flow, walk-cue, refresh, mdllm-a2a — and Q3 still holds for its own: those come when the work needs them.)* "no skills to the start" — skills come when the work needs them. The workspace's purpose, persona and what the expert agent is for are written into AGENTS.md, so the `*-specification` file folds into AGENTS.md rather than moving to `specification.md` (this supersedes the table row in section 3): "I wanted the instructions to define the persona … and then I wanted the specification to specify what the agent, as the expert agent, was supposed to do … it's better that we integrate all that into the agents.md. And then skills come when they're needed."
- **New requirement — outside skills work as they are:** "I want them to bring their skills from outside into this space and use it, you know, cross-vendor, cross-platform … it takes away from its ability to be universal if people can't integrate their own skills." So a plain standard `SKILL.md` carrying only `name` and `description` is a valid workspace skill. The framework fields (`id`, `type`, `status`, `version`, `linked_things`) are optional enrichment, never a requirement; where absent, `id` is read from `name` and `type: skill` is implied by the location. The floor must not refuse, and the copy step must carry, a skill imported unchanged from another vendor. Phase 0 adds a test: drop in an unmodified third-party skill and confirm the floor accepts it and every harness copy loads it.
- **Q5 — skill use is recorded, in this plan:** "the place to store something like this is in the commit … we should change the front matter. For a thing to be able to [list the] skills used … And then for things that don't get committed as a thing, if it's just a change, then we put in the commit." So: a thing may carry `skills_used: [name, …]` (a framework-known optional field, each entry resolving to a skill by name), and a commit whose change is not a thing — or that touches no thing — carries a `Skill: <name>[, <name>]` line in its message. Both are read back from git; nothing else stores them. This is the record of use that workflow emergence needs (section 4).
- **Q6 — Cowork and Perplexity come later:** "Perplexity comes later." The run-time bundles wait until Claude Code, Codex and GitHub Copilot pass; Phase 5 stays out of this plan's first landing.
- All six open questions are settled.

## Open questions for Janosh

1. **The split of the role skills.** The recommendation is that every-time
   rules move into AGENTS.md and task procedures become small skills, so the
   four role files stop existing. Is that the shape you want, or do you want
   the role skills kept as discoverable skills too (with sharper
   descriptions), accepting that the evidence says they get skipped?
2. **Copies for every harness, or only the ones a workspace selected?** The
   recommendation is every harness, because the copies are inert and it lets
   a workspace open in a second harness without a reinstall. The cost is a
   second copy of each skill in git.
3. **What a new workspace starts with.** Should scaffold deliver no skills
   (the agent writes them from your one-sentence description), or should the
   framework ship a few skills every workspace gets, such as "absorb a
   framework refresh" or "record a decision"? If the framework ships them,
   who owns them once they are in a workspace?
4. **Should the floor judge descriptions at all?** The recommendation is that
   it checks only presence, length and duplicates, and that the live test
   judges quality. The alternative is a warning when a description has no
   "use when" clause, which will sometimes fire on good descriptions.
5. **Recording which skill was used.** Workflows emerging from skill use
   needs a record of use in git (for example a `Skill:` line in commit
   messages). Do you want that designed next, as part of this plan or as its
   own plan, or held until skills have been in use for a while?
6. **Cowork and Perplexity.** Should workspace skills reach the run-time
   bundles in this plan, or wait until Claude Code and Codex pass?
