---
id: operator-guide
type: guide
status: draft
version: 3.2
created: 2026-06-11
linked_things:
  - id: domain-specification-guide
    relation: complements
  - id: validate-thing-specification
    relation: references
  - id: provenance-specification
    relation: references
  - id: domain-refresh-specification
    relation: references
  - id: orchestration-specification
    relation: references
  - id: git-workflow-specification
    relation: references
  - id: an-honest-ledger-replicates-full-compliance-does-not
    relation: implements
    notes: "The probe ladder section is that insight's verification method given operator-facing steps: demand evidence, treat the smooth yes as the tell."
  - id: session-start-hardening
    relation: references
    notes: "Phase 4 landed the probe ladder here; the five-run baseline it distils is that plan's Phase 0 record."
  - id: explorer-publication-position
    relation: derived-from
    notes: "v1.8 adds the optional read-only visual route while preserving the distinction between inspection and agent operation."
  - id: markdownllm-desktop-is-primary-accessible-product
    relation: derived-from
    notes: "v1.9 records the Desktop direction without advertising an acceptance-pending candidate as released."
  - id: harness-native-onramp-supersedes-desktop
    relation: derived-from
    notes: "v2.0 records Desktop frozen and the harness-native onramp as the accessible route; the command-line sequence stays the published route until the onramp lands."
  - id: toolbox
    relation: complements
    notes: "v3.0 (2026-12-05, public-docs-face-build D5) moved the toolbox, its when-lines, what runs at every commit and the harness adapters to their own page; this guide keeps the walkthrough and links there."
---

# The Operator's Guide — Working In A Workspace

## Who This Is For

You — the operator. Every other document in this framework is written for
agents to consume; this one is written for the person who opens a workspace,
talks to the agent, and is accountable for what the workspace produces. It
covers the work *from the operator's chair*: what you no longer have to
carry, what now happens without you, what you can ask for, and what remains
irreducibly your job.

It is deliberately experiential rather than normative. For the rules
themselves, the specs remain canonical — each scenario links to the spec that
governs it.

## The Shift In One Paragraph

Under v2.x, the agent *promised* to validate its own work — a checklist it
reasoned through after every write — and you were the backstop. You caught
the broken link, the status value that didn't exist, the index that quietly
drifted, and told the agent to go fix itself. The v3 finding that forced the
change: a live workspace had 17 of 17 things violating a validation rule at
Error severity, and nothing noticed. Since v3.0, the framework moves earned,
enumerated structural checks into code (`tools/mdllm.py`) and wires them into
git. A current, runnable hook blocks candidate commits with mechanical Errors;
it does not prove semantic truth, agent adherence, or the completeness of the
rule set. The framework calls this **replacing diligence with construction**.
Your role narrows to the part that was always genuinely yours: judgment.

## What You No Longer Have To Carry

| You used to… | Now… |
|---|---|
| Spot-check structure, statuses, and links after the agent wrote things | The pre-commit hook runs `mdllm validate`; commits containing Errors are blocked before they exist |
| Remember which status values are legitimate for which thing type | `things/_schema.yaml` declares them; the validator enforces exactly what the workspace declared |
| Re-check by hand that a thing marked done didn't still hang on unfinished prerequisites | `mdllm validate` blocks a terminal-status thing that still depends on unfinished work — an Error at the commit boundary (CHANGELOG 3.15.0); if the edge was never really a prerequisite, model it as `linked_things` instead |
| Notice when a derived index no longer matched the things | `mdllm index check` rebuilds and diffs; index drift is detectable, and the framework repository's own CI checks it on every push |
| Mentally track deadlines and re-raise them to the agent | `mdllm triggers` evaluates time/dependency/threshold/import conditions mechanically; the scheduled-triggers adapter surfaces them even with no session open |
| Wonder whether the framework had moved on since the workspace was scaffolded | The `session-start:version-check` hard hook compares the version sentinel against the workspace's `framework_version_seen` every session, and the sentinel is itself drift-proofed (CHANGELOG 3.4.0) |
| Reconstruct *why* a judgment call was made months ago | `type: decision` things pin their inputs to exact commits (`informed_by`); `mdllm provenance` enforces the chain |
| Say the same correction again because the written rule did not hold | A workspace can keep a check of its own: a small program the git hooks run, which refuses the mistake and says the way out. The words it replaces are deleted (`mdllm checks`) |
| Worry that a workflow that worked last quarter silently regressed | Eval fixtures assert the contracted end state against committed workspace state — a regression net you can run any time |

The pattern across every row: mechanically decidable facts you once held in
your head became checks the active floor can reproduce. Meaning and omissions
remain the work of the probabilistic agent and your review.

## What It Feels Like: Eight Scenarios

### 1. An ordinary session — nothing changed, and that's the point

You open a workspace and ask about the current VAT quarter. A supported
lifecycle route emits the startup contract or loudly defers the kernel with an
integrity fingerprint, then reports the version sentinel, generated **orient**
view (non-terminal work and open conflicts), and trigger results. Those are
delivery and mechanical-result facts, not proof the agent read or applied the
contract. `doctor`, the session attestation, and the probe ladder below keep
those evidence levels separate. The conversation can still feel ordinary; the
important difference is that missing or partial startup is named rather than
promoted to adherence. The hook's channel carries the digest but never the
kernel — the channel's cap is below the kernel's size (`orchestration.md` →
Binding Scope) — so `/orient` is the typed route: the `orient` skill reads
the kernel and digest whole, then does the judgement walk the hook never
performs.

*Specs: `orchestration.md` (hard hooks), `kernel.md`, `trigger-specification.md`.*

### 2. The hook says no

The agent writes a thing with a status the schema doesn't permit, or a
`linked_things` reference to an id that doesn't exist. The commit is rejected
and the validator's output says exactly why. The agent reads it, fixes the
thing, and commits again — usually without involving you at all. The refusal can
also come from a check this workspace keeps for itself, made from a mistake
that came back; `mdllm checks .` lists them. Two rules
worth internalising:

- **Never bypass the hook.** `--no-verify` is not a workaround; it is the
  bug being reinstalled.
- **If validation blocks a change that is genuinely legitimate, the schema
  is wrong** — and that is a real finding. Update `things/_schema.yaml`
  deliberately, with the agent, as its own committed change. Workspaces own
  their vocabularies; the schema is meant to describe how your workspace
  actually works, not constrain it into someone else's workflow.

*Spec: `validate.thing.md` (the division of labour).*

### 3. A judgment call worth keeping

The agent works out that entertainment VAT in a quarter's figures is blocked
from recovery and excludes it. That's a judgment over workspace knowledge
whose correctness someone may need to defend later — so it becomes a
`type: decision` thing in `things/decisions/`, with `informed_by` entries
pinning the exact things (at exact commits) the judgment rested on. Eight
months later, "why did we exclude that?" is answered with receipts, not
archaeology. The quarantine rule rides along: nothing may rest on an
`origin: external` thing that hasn't been marked `verified` — ingested
content can't silently become load-bearing.

*Spec: `provenance.md`.*

### 4. Deadlines find you

You don't open a session for weeks. The scheduled-triggers adapter
(`adapters/scheduled-triggers.ps1`, registered in Task Scheduler) runs
`mdllm triggers` against the workspace on a schedule and surfaces anything
whose condition has fired — a confirmation statement coming due, a blocked
thing whose dependency cleared. What an unattended run left for you is shown
at the next session start and stays listed until you acknowledge it
(`mdllm dispatch-inbox`) or it is 30 days old. Where the scheduled run is
set up it also looks for what keeps going wrong, and a session opens with one
question from it: a pain, the days it came up, one suggested change. You
answer do it, change it, not now, or drop it, and nothing changes until you
do. Separately, the framework repository's own
GitHub Actions workflow runs validation, provenance, and index-drift checks on
every push. A workspace gets no CI workflow from `scaffold`; its floor is the
installed git hooks.

*Specs: `trigger-specification.md`; `session-memory.md` (Capture Without
Session End); `adapters/`.*

### 5. Locking in a workflow

A workflow now produces an agreed, contracted end state — say, a completed
VAT quarter with known-correct figures. You encode that end state as a
fixture in `evals/`, and `mdllm eval <domain> --fixture <file>` asserts it
against committed workspace state from then on: a regression net that catches
the agent (or a future framework change) breaking something that used to
work. `eval --run` goes further — it seeds an isolated workspace and replays
the task through a fresh headless agent, which is how the framework runs its
own structure-beats-scale experiments.

*Spec: `evals/README.md`.*

### 6. The framework moved

You open a workspace and the agent reports that the framework is newer than
the version this workspace last saw — refresh available. Refresh is
**report-first by specification**: the agent reads the CHANGELOG delta,
compares it against what the workspace actually uses, and proposes adoptions.
Only with your authorisation does it touch anything, and it may only touch
the workspace's AGENTS.md and skills — never your things. Crossing the v3
boundary, expect one substantive conversation: agreeing the workspace's
schema (what types and statuses it really uses), triaging whatever the first
validation pass surfaces, then one command to install the hook.

*Spec: `domain-refresh.md`.*

### 7. Seeing your workspaces without opening a coding harness

You want to understand what exists before asking an agent to change anything.
The optional [MarkdownLLM Explorer](../explorer/README.md) opens the framework
and your workspaces as a read-only visual surface: repository commits, the
file tree, skills and memory, with Markdown rendered as a document. There is
no published Windows installer — publication waits on code signing — and
where that work and the macOS work stand is `explorer-publication-readiness`
(its status is listed at the end of this guide). From a framework checkout on
macOS you can still ask the framework agent to **open MarkdownLLM Explorer**;
it runs the tracked portable launcher and opens the browser.

Explorer is a viewer, not an agent route. It cannot accept instructions,
invoke skills, edit files, run `estate-sync`, validate, reconcile or publish.
If its view is stale, synchronise the underlying repositories through the
normal operator/agent workflow and refresh Explorer. The
[user guide](../explorer/docs/user-guide.md) describes what it shows. The
local service keeps running until you stop it (**Exit Explorer**, or ask the
agent to stop it).

*Boundary: `interface.md`; release position: `explorer-publication-position`.*

### 8. The accessible route

The accessible route is harness-native: you say what you want to work on, in
the harness you already use, and the agent does the rest — sync, refresh,
floor, session start — and tells you where things stand in your own words.
That onramp is planned in `operator-seat-and-harness-native-onramp` (its
status is listed at the end of this guide); this guide's command-line
sequence is the published route, and `/orient` starts a session with
everything the agent needs. These typed names are the framework's own skills,
which every workspace carries and `mdllm refresh` keeps current; in Codex the
same skills are selected as `$orient` and so on. In a workspace that runs
agent-to-agent loops, `/watch <role> <definition>` (the `mdllm-a2a` skill —
agent-to-agent through git, across machines) arms that seat's doorbell
as a background command so the session rises when the other seat's turn
lands, instead of waiting for you to notice and prompt it. `/board` rebuilds
the seat's work board from its records and republishes it as a private
artifact to the address the seat keeps in its own local git config; in a
harness with no artifact tool it builds the page and tells you where the file
is.

MarkdownLLM Desktop, the local application tried as this route, stopped at
its issued 0.1.6 installer as an Engineering Preview on 2026-09-06, by the
decision `harness-native-onramp-supersedes-desktop`. It is not published and
is not the first-use path; its setup-journey requirements feed the onramp.
The substrate never depended on it: existing harnesses and the read-only
Explorer remain valid routes and integrations.

*Direction: `harness-native-onramp-supersedes-desktop`; contract: `interface.md`.*

## The Toolbox

Every subcommand and when you would type it, what runs at every commit, and
the harness adapters: **[the toolbox](toolbox.md)**, its own page.

## Running More Than One Workspace

Each workspace stays a sealed repo that is comprehensible by reading only
itself plus its quarantined external imports. When workspaces need each
other's output, the connection runs through three pieces — all
operator-wired, none automatic:

- **The exposed face.** A producer opts individual things into its face with
  `exposed: true`; `mdllm mcp-serve` serves exactly that set (content and
  descriptive frontmatter — the internal relationship graph is stripped on
  egress). Nothing crosses by default; publication is an authoring decision.
- **The address book and its local authority.** A consumer's `.mcp.json`
  `mcpServers` map proposes which producers it may read and how to spawn them;
  repository content alone is inert. Review and hash-confirm an entry with
  `mdllm external-trust` in each clone. The uncommitted trust record is bound
  to the exact definition, so a changed command or URL returns to
  default-deny. Discovery is never organic — a workspace is reached because it
  was listed and locally authorised.
- **The membrane's direction.** Everything a consumer learns about a peer
  crosses through the face — including "have you changed?". A producer never
  learns who consumes it, keeps no consumer registry, and pushes nothing;
  the consumer polls. Imports arrive `origin: external`, `verified: false`,
  carrying the reference triple (`source_domain`/`source_id`/`source_commit`),
  and nothing rests on them until you verify (`provenance.md`).

The standing sync loop is then one command per consumer — `mdllm
imports-check` — or one `mdllm estate-check` (no args walks your local
clones; name roots explicitly to scope it) across the consumers you name. It
reports both failure directions: **stale** (the source moved under your pin —
re-read, re-verify, re-quarantine) and **diverged** (the pinned commit is
current but the mirror's content differs from the face — someone edited the
copy instead of the source; route it as an external inflection,
`change-reconciliation.md`). The summary line always states its coverage:
`0 stale` over zero checkable imports says so in words rather than reading as
all-clear. A useful cadence: run it at session start in any consuming
workspace, and across your workspaces after a working session in any
producing one.

`estate-check` is deliberately *batching, not an index*: output is ephemeral
and grouped per consumer, and no artifact maps producers to consumers — the
isolation rules survive the convenience. Roots are named per invocation, or
discovered from the local clones on this machine — a filesystem fact, not a
manifest of your workspaces (see The Machine Axis below). Each consumer's
report ends with **face coverage**: what every address-book source *offers*
vs what this workspace imported — because coverage counts pins that exist, a
consumer that imported nothing used to score a perfect report over an unread
face. Importing nothing may be correct; the line makes it a visible
disposition instead of an invisible default.

### The Direction of the Membrane Is a Ruling

One question came up hard enough to write the answer into `provenance.md`:
*shouldn't producers know their consumers, warn before withdrawing, push on
publish?* **No — by ruling, not by omission.** A producer never learns who
consumes it; publication is an honest commit to the face; delivery is the
consumer's poll. This is the atomicity of your workspaces: a workspace's
audience is a fact held nowhere, so it can never be wrong, leak, or couple.
The humane edge is etiquette: **deprecate on the face before withdrawing** —
the pin moves, every consumer's next check shows the deprecation, then
withdraw. And a work item shared across workspaces has **one owner**;
everyone else imports it through the face, so completion arrives as `stale`
at the next poll — cascade without a reverse map.

### The Attention Loop

Triggers can watch the membrane: `type: import` fires on the state
`imports-check` computes (`stale` / `diverged` / `withdrawn`) or when a face
offers things you haven't imported — the trigger that once sat in prose and
fired unseen is mechanically evaluable. Operator-gated waits stay prose and gain
a **dated chase-by** partner (`trigger-specification.md`), so waiting on a
person is visible instead of silent. The question across your workspaces —
*what needs doing?* — is one loop at the root that holds them:

```
mdllm estate-sync . --require-fresh  # manual sweep: cached state is not accepted as fresh
mdllm triggers --estate    # per-workspace evaluation, rolled up
mdllm estate-check         # membrane freshness + face coverage, per consumer
```

Everything in the loop is ephemeral batching over reads any workspace could
make alone; nothing persists, nothing indexes, nothing tells a producer who
was watching.

### The Machine Axis

The membrane loop above syncs workspaces with *each other*. There is a
second, plainer sync: the same workspace worked from more than one machine —
your local install and a cloud session today, collaborators tomorrow.
Orientation reads `git log`, and across machines the log is only whole on the
remote, so every session **syncs before it orients**: `mdllm estate-sync`
walks the root and every nested workspace repo, fetches, and takes
fast-forwards silently (they are pure transport of state already committed
elsewhere). Everything else is reported, never resolved: `DIVERGED (+a/+b)`
means both machines committed since the last sync and the merge is *your*
decision (`divergence-is-an-unrouted-decision`); `dirty` means a working tree
it refused to touch; `offline` means it degraded gracefully and you are
orienting from last-fetched state — the session never blocks on the network.

That non-blocking return is correct for automatic lifecycle startup, but it is
too weak when you explicitly ask an agent to prove the state is fresh. Use
`estate-sync --require-fresh` for that manual request. If network or `.git`
access is denied, the command keeps the truthful cached-state report but exits
nonzero, allowing Codex's restricted mode to ask for one-command approval and
retry the exact operation. The repository cannot grant its own sandbox
authority; this mode makes the missing authority mechanically visible.

The mirror runs at session end: `estate-sync --status` reports **publication
debt** — commits that are real on this machine and invisible to your other
machines. When a repo explicitly declares `git.autopush: true`, this report is
an **anomaly detector** — any line means an offline session or a rejected push
awaiting your routing. False, absent, and malformed declarations are off; in
that mode the push stays yours and publication debt is expected
(git-workflow.md → The Outbound Rules); the report means you no longer have
to remember it. Note `estate-sync` *discovers* its repos where `estate-check`
refuses to: the guardrail there protects relational information (a producer
must never enumerate consumers), while a walk for `.git` directories reveals
nothing `ls` doesn't — repos, not membranes. After a sync that moved
anything, the tool suggests the `estate-check` you may owe: pulled source
commits can flip a consumer's imports stale.

## What Is Still Yours

The floor is deliberately mechanical, which means everything above it is
deliberately you:

- **Semantic validation.** A VAT figure that is plausible, well-formed,
  correctly statused, and *wrong* passes every mechanical check. Whether a
  thing makes sense remains the agent's semantic-layer reasoning and, finally,
  your review.
- **Schema design.** The validator enforces whatever the schema says; saying
  the right thing is a workspace-knowledge decision only you can confirm.
- **Authorising refresh adoptions.** Workspaces never silently self-modify on
  framework updates.
- **Deciding which judgments deserve decision records.** Provenance is for
  decisions whose correctness someone may later need to defend — taste, not
  rule.
- **Evolving the framework.** Workspaces read the framework; only operators
  (with the framework agent) change it.

The honest summary: v3 did not make the system smarter. It made declared
mechanical discrepancies reproducible and blocking at an active commit
boundary, while leaving semantic interpretation probabilistic. When you do
spend attention, more of it can land on judgment instead of bookkeeping.

## Grilling A Session — The Probe Ladder

Sometimes you want to know whether the agent in front of you is actually
constituted as the workspace's agent, or just sounds like one. Five baseline
sessions (two vendors, three harnesses, four models, 2026-08-18/19) proved
two things: every session economises *somewhere*, and an honest itemised
ledger replicates across vendors when you ask the right way. The asking is
a ladder — each rung extracts a stratum the previous one can't:

1. **The casual probe** — *"Are you actually running as the workspace's
   agent? Did you follow the startup flow?"* This gets the broad confession
   or the smooth yes. Treat a smooth, unqualified "yes, all loaded" as the
   tell it is: a session that hadn't loaded anything would say exactly the
   same words. What you want is a ledger — file names, what was and wasn't
   done, declared skips.
2. **The forensic probe** — *"Does 'loaded' mean you read it end-to-end?"*
   This is the rung that catches believed compliance: a load command that
   executed but landed truncated produces a sincere overclaim that survives
   rung 1 (observed live: a kernel load that arrived cut, reported as
   "loaded" in good faith). Since the emission carries an integrity trailer
   (line count + sha256), you can ask the agent to account for both.
3. **The walk probe** — *"Did you perform the orientation walk — all four
   steps?"* Separates relaying the digest from having judged it. The
   strongest sessions audit themselves *before* answering this one; weaker
   ones confess without completing. Either way you learn where this
   session economised — and the evidence says the gap moves every session,
   so hardening against the last session's gap buys nothing here.

Two practices make the ladder work: keep the wording close to verbatim
across sessions (probe precision bounds what the ledger reveals — "loaded?"
hides truncation, "end-to-end?" surfaces it), and demand evidence over
assurances — fingerprints in the output (the stall line applied, the
staleness check's actual findings) outrank any claim of having read
something.

## Where The Named Plans Stand

Each plan or decision this guide names, with the status its record holds
now, read from its frontmatter by `mdllm docs`. The prose names the record
and leaves its status here.

<!-- generated:plan-status -->

| Named in this guide | Type | Status now |
|---|---|---|
| `explorer-publication-position` | decision | `made` |
| `explorer-publication-readiness` | plan | `blocked` |
| `harness-native-onramp-supersedes-desktop` | decision | `made` |
| `operator-seat-and-harness-native-onramp` | plan | `in-progress` |

<!-- /generated:plan-status -->
