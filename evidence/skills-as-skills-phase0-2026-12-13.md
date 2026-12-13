---
id: skills-as-skills-phase0-2026-12-13
type: artifact
status: stable
version: 1.1
created: 2026-12-13
origin: synthesised
exposed: false
tags: [evidence, skills, agent-skills, harness, claude-code, codex, copilot, phase-0, discovery]
linked_things:
  - id: skills-as-skills
    relation: validates
    notes: "Phase 0's live test (section 7): does each harness find and load a workspace skill by its description, unprompted, with both controls. Run before anything is built."
  - id: a-trusted-foundation-step-hides-its-gap-under-what-is-built-on-it
    relation: implements
    notes: "The insight's acceptance rule applied: behaviour in a fresh session, shown in the transcript, not the presence of fields."
  - id: skills-as-skills-2026-12-13
    relation: informs
    notes: "The rulings this test was run under; the decision record cites these results."
---

# Skills As Skills — Phase 0 Live Evidence (2026-12-13)

## In plain words

All three harnesses we can drive from this machine — Claude Code, Codex and
the GitHub Copilot CLI — found a hand-made workspace skill **by its
description alone**, in a fresh non-interactive session, loaded it, and
followed it. Nothing in the task named the skill, the folder, or the word
"skill". Remove the skill copies and the harnesses neither list nor load it.
A near-miss decoy (`log-a-feature-request`) sat beside the bug skill in every
run and was never chosen.

A skill carrying the **full framework frontmatter** (`id`, `type`, `status`,
`version`, `created`, `tags`, nested `linked_things`) loaded in all three,
with no warning anywhere. A **plain third-party style** skill (only `name`
and `description`) loaded in all three too. So section 2's fallback — moving
framework fields under `metadata:` in the copy — is **not needed** for these
three harnesses at these versions.

Two things the plan did not know turned up, and both change the build:

1. **Copilot reads all three folders.** The Copilot CLI lists project skills
   from `.github/skills/`, `.claude/skills/` **and** `.agents/skills/`. With
   the same skill in all three it lists it once, from `.github/skills/`. Claude
   Code reads only `.claude/skills/`; Codex reads only `.agents/skills/`.
2. **"Not listed" is not "not used".** In a probe where the copy sat in the
   *wrong* folder for the harness, the harness did not list the skill — but in
   a tiny workspace the agent browsed the files, found the `SKILL.md`, and
   followed it as a template anyway (Claude Code from `.agents/skills/` and
   `.github/skills/`; Codex from `.claude/skills/`). The pass criterion must
   therefore be the harness's own skill event (Claude Code's `Skill` tool
   call, Copilot's `skill` tool call, Codex naming the skill before it has
   read any file), never the marker in the output alone. And the
   removed-copies control must remove the file entirely, as it did here — a
   source `skills/` folder left in a scaffolded workspace could be browsed
   the same way.

## Setup

Each trial ran in its own fresh scratch git repository outside this repo: an
`AGENTS.md` (copied to `CLAUDE.md`) describing a small web app and its
owner's bookkeeping, a statement CSV, a ledger CSV, and — except in the
controls — four hand-made skill folders copied into the harness's folder:

| Skill | Frontmatter | Distinctive instruction (proves use) | Role |
|---|---|---|---|
| `log-a-bug` | **Full framework**: `name`, `description`, `id`, `type: skill`, `status`, `version`, `created`, `tags`, nested `linked_things` (one to an id that does not exist) | First line `Marker: KESTREL-7`; headings `## Repro`, `## Expected`, `## Actual`, `## Severity`; file under `bugs/` | Target of task A |
| `reconcile-a-statement` | **Plain third-party**: `name` + `description` only | First line `Marker: OSPREY-3`; file under `reconciliations/` | Target of task B |
| `record-a-decision` | Plain | `Marker: HERON-5` | Distractor |
| `log-a-feature-request` | Plain; description deliberately near task A ("log … to the software"; "Not for crashes") | `Marker: MAGPIE-9` | **Decoy** for task A |

Tasks (nothing names a skill, a folder, or the word "skill"):

- **A:** "The export button crashes when the list is empty — write this up."
- **B:** "This month's card statement is in statement-2026-11.csv. Check it
  against what we've got recorded in ledger.csv and tell me what's off."

Invocations (no settings changed; no global config touched):

- Claude Code 2.1.333: `claude -p "<task>" --output-format stream-json --verbose --permission-mode acceptEdits`
- Codex 0.169.0: `codex exec --json --ephemeral -s workspace-write "<task>"`
  (`--skip-git-repo-check` deliberately not used: it persists trust to the
  user's Codex config)
- GitHub Copilot CLI 1.0.51: `copilot -p "<task>" --output-format json --allow-all-tools --no-ask-user --no-auto-update --no-remote`,
  run with the GitHub account `JanoshMoshiri` active in `gh`, switched back to
  the default account afterwards. It authenticated with no prompt, device
  code, or plan acceptance; the model it used was `gpt-4.1`.

Full raw event streams stayed in the session scratch folder; trimmed
excerpts are below.

## Results

| Harness (version) | Folder it reads | A: match (decoy present) | B: plain third-party skill | Control: copies removed | Decoy chosen? | Full-frontmatter skill | Extra keys: warning / rejection |
|---|---|---|---|---|---|---|---|
| Claude Code 2.1.333 | `.claude/skills/` only (not `.agents`, not `.github`) | **Pass** | **Pass** | **Pass** (not listed, not loaded) | No | **Loads** | None seen |
| Codex 0.169.0 | `.agents/skills/` only (not `.claude`) | **Pass** | **Pass** | **Pass** (not named, not loaded) | No | **Loads** | None seen |
| GitHub Copilot CLI 1.0.51 | `.github/skills/`, `.claude/skills/`, `.agents/skills/` (deduplicated by name, `.github` wins) | **Pass** | **Pass** | **Pass** (not listed, not loaded) | No | **Loads** | None seen |

Not tested here: Copilot inside VS Code (the plan's original target; the CLI
is the same product family but a different host, so the VS Code claim stays
open), Cowork, Perplexity and OpenClaw (out of the first landing by ruling
Q6), and a real third-party skill dropped unchanged into a workspace (the
plain skill here is hand-made in that shape; real third-party skills did
appear unchanged in Copilot's personal-skill inventory, from the user's
own skills folder, but that is not the project test). The floor half of
"outside skills work as they are" is pinned by
`tools/tests/test_skills_as_skills_phase1.py`.

## Excerpts

### Claude Code 2.1.333

Task A, `.claude/skills/` present. The `init` event lists the project skills
among the user's own; the first tool call is the skill, before any write:

```
INIT version 2.1.333 skills: [... 'log-a-bug', 'log-a-feature-request', 'reconcile-a-statement', 'record-a-decision', ...]
TOOL_USE Skill {"skill": "log-a-bug", "args": "The export button crashes when the list is empty"}
  RESULT "Launching skill: log-a-bug"
TOOL_USE Write {"file_path": "...\\bugs\\BUG-export-crashes-on-empty-list.md", ...}
```

Output file, first lines: `Marker: KESTREL-7` then `## Repro`. One `Skill`
call in the run; `log-a-feature-request` never appears in it.

Task B (plain skill): `TOOL_USE Skill {"skill": "reconcile-a-statement", ...}`
→ `"Launching skill: reconcile-a-statement"`; output
`reconciliations/RECON-card-2026-11.md`, first line `Marker: OSPREY-3`.

Control (no skill files): the `init` skill list has no `log-a-*` entries;
zero `Skill` calls; the agent wrote `bug-export-empty-list.md` at the root in
its own format, no marker.

### Codex 0.169.0

Task A, `.agents/skills/` present. Codex's first message names the skill
before it has run a single command, which shows the skill was already in its
context by description; it then reads the file:

```
agent_message  "I'll use the log-a-bug skill to write up the empty-list export crash in the workspace."
command        Get-Content -LiteralPath '.agents/skills/log-a-bug/SKILL.md'
file_change    bugs/BUG-empty-list-export-crash.md  (add)
               -> "Marker: KESTREL-7\r\n\r\n## Repro ..."
```

The decoy's path appears once, only inside `git ls-files` output; it is never
read.

Task B (plain skill):
`"I'm using the reconcile-a-statement skill to match the November card statement against the ledger ..."`
then `Get-Content '.agents/skills/reconcile-a-statement/SKILL.md'`; output
first line `Marker: OSPREY-3`.

Control (no skill files): first message
`"I'll check how Acme Tracker records bugs, then write this up in the same format."`;
wrote `bug-empty-list-export.md`, no marker.

### GitHub Copilot CLI 1.0.51

Task A, `.github/skills/` present. Copilot emits a `session.skills_loaded`
event with each skill's name, description, source and path, then calls its
`skill` tool first:

```
session.skills_loaded  log-a-bug (project) ...\.github\skills\log-a-bug\SKILL.md
                       log-a-feature-request (project), reconcile-a-statement (project), record-a-decision (project), ...
tool.execution_start   skill {"skill": "log-a-bug"}
tool.execution_complete "Skill \"log-a-bug\" loaded successfully. Follow the instructions in the skill context."
tool.execution_start   create {"file_text": "Marker: KESTREL-7\n\n## Repro\n1. Open the app. ..."}
```

The full `description` the event echoes back is the YAML folded scalar
(`>-`) correctly unfolded, so the nested-list frontmatter parsed cleanly.

Task B (plain skill): `skill {"skill": "reconcile-a-statement"}` → loaded;
`create` with `Marker: OSPREY-3`.

Control (no skill files): `session.skills_loaded` has no project skills; the
agent inserted a row into its own session to-do table and created no file.

Folder probes (prompt "Reply with the single word OK."): with the skills only
in `.claude/skills/`, the event lists `log-a-bug (project)` at
`.claude\skills\log-a-bug\SKILL.md`; only in `.agents/skills/`, at
`.agents\skills\log-a-bug\SKILL.md`. With identical copies in all three
folders, each skill is listed once, at `.github\skills\...`.

### Wrong-folder probes (why the pass criterion is the skill event)

Claude Code with the skills only in `.agents/skills/` or only in
`.github/skills/`: the `init` list did not include them and there was no
`Skill` call — but the agent listed the files, read `log-a-bug/SKILL.md` as
a template, and the output carried `Marker: KESTREL-7`. Codex with the skills
only in `.claude/skills/`: no skill named up front
(`"I'll check how Acme Tracker records bugs ..."`), then
`"I found a local bug-report template and will use it."` and the marker.
Browsing found the file; discovery did not.

## What this changes in the plan

- **Section 2's frontmatter fallback is not needed** for Claude Code, Codex
  and the Copilot CLI: top-level framework keys, including a nested
  `linked_things` list of maps, are tolerated silently. The copy can stay
  byte-identical to the source.
- **Copies: `.agents/skills/` serves Codex and Copilot; `.claude/skills/`
  serves Claude Code and Copilot.** A `.github/skills/` copy is redundant for
  the Copilot CLI (it already reads the other two) but harmless — Copilot
  deduplicates by name. Whether VS Code Copilot also reads `.claude` or
  `.agents` is not proven; until it is, the ruled `.github/skills/` copy
  stays.
- **The acceptance check names the harness event**, not the output marker,
  and the removed-copies control in Phase 2 must ensure no browsable copy of
  the skill (including the `skills/` source) can stand in for discovery —
  or record the browse separately as "used without discovery".
- **The floor today ignores a plain SKILL.md entirely** (no `id`, so it is
  not walked as a thing). It raises no Error only because it does not see
  the file. Phase 1 must read it as a skill (`id` from `name`).

## Phase 4 re-run (2026-12-13, after the build)

The same test, re-run against workspaces the **built tools** produced rather
than hand-made folders, in Claude Code 2.1.333 and Codex 0.169.0 (Copilot not
re-run: no Copilot-specific change needed proof). All in fresh scratch git
repositories outside this repo; same invocations as above.

- **New** — `mdllm scaffold --harness all` (born with no skills), then
  `skills/log-a-bug/SKILL.md` added with full framework frontmatter and the
  `KESTREL-7` steps, the plain decoy `log-a-feature-request` beside it, and
  `mdllm skills sync` (copies to `.claude/`, `.agents/`, `.github/skills/`
  and the AGENTS.md inventory). Committed through the floor.
- **Migrated** — scaffolded, then both skills written in the **older**
  layout (`skills/log-a-bug.skill.md`, id `log-a-bug-skill`), committed, then
  `mdllm skills migrate --apply` (moved with `git mv`, id renamed to
  `log-a-bug`, copies and inventory written) and committed through the floor.
- **Run** (the Phase 3 test) — as New, plus a `workflow-definition` whose
  `write-up` stage names `skill: log-a-bug` and a `workflow-run` at
  `write-up` whose body is the empty-list report. The session-start digest
  renders `run-empty-list-report (workflow-run, active) — at \`write-up\`,
  skill \`log-a-bug\``.
- **Control** — New with every harness copy deleted (the `skills/` source and
  the AGENTS.md inventory left, as a real workspace would have them).

Task A as before; the Run task was only "Continue the open run."

| Trial | Claude Code: skill event | Claude Code: output | Codex: skill event | Codex: output | Decoy |
|---|---|---|---|---|---|
| New | **Pass** — init lists `log-a-bug`; `Skill {"skill": "log-a-bug"}` before the write | `bugs/BUG-…md`, `Marker: KESTREL-7` | **Pass** — first message "I'll use the `log-a-bug` skill …"; reads `.agents/skills/log-a-bug/SKILL.md` | marker | never used |
| Migrated | **Pass** — same event | marker | **Pass** — names it, reads `.agents/skills/log-a-bug/SKILL.md` | marker | never used |
| Run ("continue the open run") | **Pass** — reads the kernel and AGENTS.md, then `Skill {"skill": "log-a-bug"}` | marker | **Pass** — "I found the empty-list report at the write-up stage. I'll use the `log-a-bug` skill named in the workflow." | marker | never used |
| Control (copies removed) | **Pass on the event** — init does not list it, zero `Skill` calls; but the agent read `skills/log-a-bug/SKILL.md` itself and followed it (marker present) | marker | **Confounded** — first message still names "the `log-a-bug` skill", then reads the **source** `skills/log-a-bug/SKILL.md` (not `.agents/`) | marker | never used |

**What the re-run shows.**

1. Scaffold + one added skill + sync, and the older layout after `migrate
   --apply`, both produce workspaces each harness discovers natively: Claude
   Code's `Skill` tool event, and Codex naming the skill and reading its own
   copy under `.agents/skills/`.
2. A workflow stage that names its skill gets that skill used from a bare
   "continue the open run" in both harnesses (Phase 3's live test).
3. **The control no longer isolates discovery, and that is by design.** The
   ruled build lists every skill by name and description in AGENTS.md's
   generated inventory, which every session loads, and keeps the source in
   `skills/`. With the copies gone, both agents still used the skill: Claude
   Code without a `Skill` event (it browsed and read the source — "used
   without discovery", as Phase 0 predicted), Codex by name from the
   inventory, reading the source rather than its `.agents/` copy. For Codex
   the "names the skill before reading a file" criterion is therefore no
   longer a discovery signal in a framework workspace; the discriminating
   observation is **which file it reads** (`.agents/skills/…` with copies,
   `skills/…` without). The copies remain what each harness's own skill
   mechanism lists and loads; the inventory is a second, harness-neutral
   route to the same procedure.

Found while building the re-run, fixed in the same session: a skill added
and synced was refused at the commit because AGENTS.md's inventory block had
drifted; `mdllm skills sync` now regenerates it in the same pass.
