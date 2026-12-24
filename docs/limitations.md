---
id: limitations-guide
type: guide
status: draft
version: 2.1
created: 2026-10-18
tags: [limitations, positioning, design-boundaries, prior-art, memory-systems]
linked_things:
  - id: review-critical-comparison-2026-10-17-claude
    relation: derived-from
    notes: "The survey of other memory systems began as this review's finding, cited to its sources. Since 2.0 the page no longer carries its 'when not to use' list, which was a reviewer's example list never measured."
  - id: review-memory-systems-reread-2026-11-09-workspace-1
    relation: references
    notes: "The 2026-11-09 reread; the survey rows it moved are corrected in place and dated to it."
  - id: scale-measurement-2026-12-13
    relation: references
    notes: "The Measured section's source: live workspaces to 994 things, synthetic to 10,000; the ruling queue bites first."
  - id: review-substrate-critical-2026-12-09-claude
    relation: references
    notes: "Source of the cue-precision count (243 of 341) and of the withdrawal of the notes-folder comparison."
  - id: scalability-guide
    relation: references
    notes: "How a workspace grows, and what to watch as it does; its numbers come from the 2026-12-13 measurement."
  - id: evidence-and-eval-backlog
    relation: references
    notes: "The measurements that would answer what this page lists as not yet known."
  - id: operator-guide
    relation: complements
    notes: "The operator guide says what the tooling carries for you; this file says what it is not built for."
  - id: glossary
    relation: complements
    notes: "The vocabulary this file avoids is translated there."
  - id: change-reconciliation-specification
    relation: references
    notes: "The why-not-a-notes-folder answer is this spec's walk and gate, told for a newcomer. Declared 2026-12-03 (public-docs-face-build D1) so a change to the gate's rule walks this page: 4d8da05 changed where the gate refuses and its walk never reached it."
  - id: orchestration-specification
    relation: references
    notes: "The hard hooks behind the commit checks. Declared with the edge above, for the same reason."
---

# Limitations — what it is not built for, and why not just a notes folder

This page says what the framework is not built for, what has been measured
about its limits, how it differs from a plain notes folder and from the other
memory systems, and what is still unknown. The first section lists only facts
about the design. Anything that depends on measurement is in the section
labelled **Measured**, with its source.

**What the checks cover.** The checker (`mdllm`) reads only the workspace's
own memory files: the records, their frontmatter, their links and the
questions raised about them, in the workspace's own git repository. It never
reads or blocks the code, documents or other work you produce with the agent.
Those live in their own repositories and keep their own conventions.

## What it is not built for, by design

Each line below describes how the framework is built. None of them is a
prediction about how it performs.

- **Joins and relational queries.** "Every record linked to X whose status
  changed last month, grouped by owner" is a database query. Records are
  markdown files with YAML frontmatter. The derived indexes cache a few
  signals to steer attention. Nothing here joins, aggregates or runs a query
  language.
- **Sub-second answers from the checks.** The checks run when you commit, not
  when you read. Reading a record is reading a file. Validating the workspace
  is a commit-time step that takes seconds and grows with the workspace. It
  is not something you put on a request path.
- **No filesystem, no git.** The agent reads and writes files, and git holds
  the history. A chat window or a bare API call that cannot touch files cannot
  run the framework. `mdllm mcp-serve` can serve a workspace's exposed records
  read-only over MCP, but it cannot write to them or run the checks.
- **High-volume transactional data.** Every record is a file and every change
  is a commit. Streams of writes, such as events, orders or telemetry, belong
  in a database. A record here can describe or link to that data.
- **Several writers on one record at the same moment.** People and agents
  share a workspace the way they share any git repository. Each works in their
  own clone and publishes to a shared remote, and they take turns. An advisory
  claim (`held_by`, with an optional lease) marks who is working on a record.
  It is respected, not enforced as a lock. Two writers editing the same file at
  the same moment is the case git does not resolve for you, here or anywhere
  else.
- **Learning that never leaves the machine.** Where the scheduled run is set
  up, it gives the model the workspace's recent commits and a bounded month of
  your own messages from that machine's session transcripts, to find what you
  had to say twice. The messages are not committed. The run is off unless you
  register it.
- **Contradictions settled without a person.** When a record others rely on
  changes, the agent walks the records that depend on it and settles what it
  can. What it may not settle goes to a person, and the question stays open
  until that person rules on it. If you want a system that decides quietly in
  the background, several of the systems surveyed below do that.

## Measured

- **Size.** Read-only measurement on 2026-12-13
  ([evidence](../evidence/scale-measurement-2026-12-13.md)). Every command ran
  on real workspaces of up to 994 records and on synthetic workspaces of 250
  to 10,000. Nothing broke. The limit real workspaces hit first was how much a
  person can rule on, not the number of records. The reckoning closes at most
  ten rulings a day. One untended workspace of 329 records held about 400
  waiting items, while a tended one of 994 held far fewer. Next comes what the
  agent can hold: reading every record's frontmatter filled a 200k-token
  context at about 600 records. Commit time grows mostly because of one check
  that the code can fix. The timings were taken on a heavily loaded machine,
  so the ratios between sizes are reliable and the absolute seconds are high.
  How to work as a workspace grows: [scalability guide](../scalability-guide.md).
- **The reconciliation question's precision.** Of 341 answered cues counted on
  2026-12-09, 243 (71%) were ruled "not an inflection"
  ([review](../reviews/REVIEW-substrate-critical-2026-12-09-claude.md)). Most
  of the questions the commit check raises turn out to need no change. That is
  the price of the check until its trigger is narrowed.

## Why not `CLAUDE.md` plus a notes folder

A notes folder costs less. Nothing checks a commit, and nothing asks a
question when a note changes. This framework adds one specific thing on top.

Suppose a workspace holds a rule that other records reason from, such as a
VAT threshold, an escalation route or a definition of "done", and seven other
notes were written against it. The rule changes. In a notes folder nothing
knows the seven exist. The agent reads whichever note it opens. When notes
disagree, the harness documentation says the model "may pick one
arbitrarily". With the floor installed, the rule is a *definition surface*.
The commit that changes it raises a question naming the seven dependants. The
agent reads each one and marks it as still holding, revised, or needing a
ruling. The commit waits until that question is on record, and an open
question is listed again at every session start until it is answered. Every
repository blocks by default; a workspace can choose to have the gate only
report and let the commit through
([what runs at every commit](toolbox.md#what-runs-at-every-commit)). The cost
is a file per question and a slower commit.

**Not compared.** No measurement has compared this framework with a notes
folder. That comparison was withdrawn from the evaluation programme on
2026-11-08, and nothing schedules it
([review](../reviews/REVIEW-substrate-critical-2026-12-09-claude.md)).

## What other memory systems do about "is it still true"

A dated survey, corrected in place: each row states the system as last read,
and the read date is on the row. All rows come from model-authored web reads
in the [critical comparison](../reviews/REVIEW-critical-comparison-2026-10-17-claude.md)
(2026-10-17/18) and the [reread](../reviews/REVIEW-memory-systems-reread-2026-11-09-workspace-1.md)
(2026-11-09). None has been checked since its date, and vendors move fast.

| System | What it does | Read |
|---|---|---|
| **Mem0** | Platform runs a background "Dream" pass whose Supersede step retires facts into labelled history. Its own evaluation page still calls knowledge update "the hardest category" for its add-only architecture. | 2026-11-09 |
| **Zep / Graphiti** | Keeps every fact bi-temporal: when it was true in the world and when the system knew it. New information invalidates old facts instead of deleting them. The model decides, with no operator step. | 2026-10-17 |
| **Letta** | Git-backed markdown memory with background "dreaming" passes that consolidate and update it, without asking for approval. | 2026-10-17 |
| **Claude Code** | `CLAUDE.md` and auto-memory are advisory context. When files contradict, the model "may pick one arbitrarily". Auto-memory files carry a `modified` stamp, and `/doctor prompt-audit` proposes edits without recording the question. | 2026-11-09 |
| **GitHub Copilot Memory** | Stores each repository fact with a code citation and re-verifies it before use. Memories expire after 90 days by default (7–180 configurable). A "Dreaming" preview edits memories and proposes pull requests to instruction files, without undo. | 2026-11-09 |
| **Codex** | Background two-phase memory (extraction, then consolidation) with "supporting evidence" per memory and usage-driven decay; off by default. | 2026-11-09 |
| **Karpathy's LLM wiki** | A lint step the user invokes reports contradictions and stale claims, then forgets the report. | 2026-10-17 |
| **Hermes Agent** | A small memory page the agent rewrites itself, and skills it patches as it uses them. A write-approval setting was added, and protected files (instruction files, skills, memory stores) now always require approval, on security grounds. | 2026-11-09 |

As of those dates, several of these systems run a model over the memory while
nobody is watching. The human gates that have appeared sit at *write* time and
exist for security reasons. None sits at the moment a record that others
depend on changes. That is where this framework puts its gate. The agent walks
the dependants, the open question persists until someone answers it, and
decisions are pinned to the commits they were read from. In return the
framework does not retrieve at scale, does not model when a fact was true as
distinct from when it was recorded, does not run without a filesystem, and
does not consolidate in the background without asking.

## What is not yet known

- **Which parts of the structure do the work.** Since 2026-11-08 the
  evaluation programme has asked one question. With the model, the facts and
  the knowledge layer held constant, does removing the session-start digest,
  the status on every record, or the change gate cost anything measurable? A
  baseline exists. No removal cycle has run yet.
- **Whether a lesson stays learned.** A repeated mistake can now become a check
  the workspace keeps, in place of the written rule. One has, on 2026-12-24
  ([what it showed](../things/plans/the-learning-loop.md#what-the-first-climb-showed-2026-12-24)).
  Whether it stops coming back, and how much of a field's work can be checked
  this way, is not known. In the one workspace read so far, 6 of 22
  corrections could be checked in full and 10 were judgement.
- **Whether anyone else can run it.** All evidence of the mechanisms in use
  comes from one author's workspaces. No independent operator has scaffolded a
  workspace from the public repository alone and reached a validated commit
  on record.

If either matters to your decision, wait for the measurement or run it
yourself. The fixtures are in `evals/`. The words this page avoids are
translated in the [glossary](glossary.md).
