---
id: first-hour-guide
type: guide
status: evolving
version: 2.0
created: 2026-06-12
linked_things:
  - id: operator-guide
    relation: complements
    notes: "This guide covers arrival; the operator-guide covers the steady state"
  - id: domain-specification-guide
    relation: references
  - id: framework-map
    relation: references
  - id: framework-discovery-specification
    relation: references
  - id: explorer-publication-position
    relation: derived-from
    notes: "v1.5 offered Explorer as an optional visual route; v1.8 drops it while Explorer is parked."
  - id: markdownllm-desktop-is-primary-accessible-product
    relation: derived-from
    notes: "v1.6 named the eventual guided route while retaining the published first-hour path."
  - id: harness-native-onramp-supersedes-desktop
    relation: derived-from
    notes: "v1.7 recorded Desktop frozen and named the harness-native onramp; that onramp is paused, and v1.8 says so."
  - id: the-onramp-is-the-operators-own-sentence
    relation: references
    notes: "The domain-expert newcomer — ten minutes, four ideas — was the guide still to be written; v2.0 opens on the operator's sentence and keeps the four ideas as a footnote. The install still needs a terminal."
  - id: documentation-rulings-2026-10-20
    relation: implements
    notes: "v1.8 is package 5: workspace wording, the generated install pin, and an hour that ends in one whole session — /orient, real work, a refused commit walked, /end-session."
  - id: operator-seat-and-harness-native-onramp
    relation: implements
    notes: "v2.0 is Phase 5 written from the operator's account (ruling 2026-12-07): the hour opens on one sentence to the agent, the agent creates the workspace, the newcomer looks at what was made, and a couple of lines say it can be extended. The manual material is kept below the opening, not lost."
---

# The First Hour

## Who This Is For

You have never used this framework. You have an agent tool that can read
files, write files and run commands — Claude Code, Codex or Cowork — and an
hour. This page and the [operator guide](operator-guide.md) are written for
you; almost everything else in this repository is written for your agent. When
a word gets in the way, the [glossary](glossary.md) has its plain name; if you
are still deciding whether to use this at all, [limitations](limitations.md)
says when a notes folder would serve you better.

## Your First Workspace, in One Sentence

1. **Install once.** Follow [Get started](../README.md#get-started) in the
   README. It ends on a check that should read **FLOOR ACTIVE**.
2. **Open the `MarkdownLLM` folder in your agent tool.**
3. **Say what you want, in one sentence.** For example:

   > Create a legal workspace for a UK Ltd: contracts, NDAs.

4. **Watch the agent create it.** It makes a new folder with its own history,
   decides what kinds of record the workspace keeps — here, perhaps contracts
   and NDAs, each with a status — writes the instructions it will read every
   time it opens the workspace, adds a first record or two, and saves each
   step as it goes. It may ask you a question or two first: which agent tool
   you will work in, and anything only you know.
5. **Look at what was made.** The agent tells you where the new folder is
   (usually inside `domains/`). Three things are worth a minute:
   - `AGENTS.md` — what the agent reads when it arrives: what the workspace
     is for and how to work in it.
   - `things/_schema.yaml` — the kinds of record, and the statuses each may
     have.
   - the records in `things/` — plain text files you can read and edit, each
     a short header of fields above a body of notes.

   `git log` in that folder lists every step the agent saved. If anything is
   not how you think about the subject, say so — rename it, cut it, add to
   it — and the agent changes it. Its reports stay short; ask "why did you
   set it up this way?" and it shows its working.

From now on you open that folder, not `MarkdownLLM`, to work.

**It grows when you need it.** Ask for more kinds of record when the work
shows you what is missing, describe a routine and the agent turns it into a
[workflow](glossary.md#workflow) it follows, and
[link workspaces](operator-guide.md#running-more-than-one-workspace) so one
can read what another chooses to share. None of that is needed on day one.

The rest of this page is the remainder of the hour: what just happened, the
check that refuses a mistake, and one whole working session.

## What This Is, In Three Sentences

You describe something you want to track and reason about over time, and your
agent builds it as a workspace: a folder of markdown records with structured
headers, in its own git repository. A small tool, `mdllm`, runs at every commit
and refuses anything that breaks the workspace's declared structure. The agent
reasons about meaning, and the questions it may not settle on its own come to
you.

Below, `mdllm <command>` means the repository's tool: on Windows run
`./tools/mdllm.ps1 <command>`, elsewhere `sh tools/mdllm.sh <command>`.

## If the Agent Did Not Recognise the Framework

When you open the `MarkdownLLM` folder, a correctly oriented agent answers in
the framework's terms — workspaces, records, skills, the
[floor](glossary.md#floor). If you ask "What is this repository, and what
would you do here on my behalf?" and it answers generically ("this appears to
be a documentation project"), your tool did not find `AGENTS.md` on its own.
That happens; it is a property of the tool, not of the framework. One pasted
line fixes it:

> Read AGENTS.md at the repository root and follow its startup instructions
> before anything else.

## What Happened Behind Your Sentence

Pick something real but small for your first workspace — a legal file, expense
tracking, a hiring pipeline, your allotment. Real, because an invented subject
teaches you nothing about the fit; small, because the structure grows with use
by design. If one sentence feels thin, a short paragraph that says what you
care about most works the same way:

> I want a workspace for tracking my freelance clients: each client, the
> projects I run for them, invoices and whether they're paid. I care most about
> never losing track of an unpaid invoice.

What the agent did, so you can check it:

- **It built the workspace as its own repository.** The workspace gets its
  own git history, and the framework ignores its folder. The mechanical half is
  one command: `mdllm scaffold <path> --harness <selection>`. The selection is
  never guessed — omitted, it asks, which is why the agent may have asked you
  which tool you use; the harnesses it accepts are in
  [the toolbox](toolbox.md#every-subcommand), read from the tool itself. A red
  flag worth catching now: the workspace's files appearing in the
  *framework's* `git log`.
- **It filled in the half only you and it can write** — the kinds of record
  and their statuses, the workspace's instructions, its first records. You
  know the subject; it knows the structure. Rename the record types into
  *your* words and cut anything you do not recognise as yours.
- **You got a first record or two**, not an empty shell. Ask for one if you
  didn't.

Each record is a [*thing*](glossary.md#thing) — the whole unit of the system.
For a populated example, open `examples/life-manager/things/task-choose-worktop.md`
and skim the headings of `examples/life-manager/AGENTS.md`. Skip
`domain-specification-guide.md` — that one is your agent's reading.

## Watch the Floor Catch Something

`scaffold` installed git hooks in your workspace: the floor runs before every
commit. Prove it bites — open any record, change its `status:` to `banana`, and
run

```
mdllm validate .
```

You get an Error naming the file, the field and the legal values; with the hooks
installed, that same Error would have refused the commit. Revert it.

That is the framework's core bargain. Everything mechanical — structure,
references, vocabularies — is checked by code at the commit. Neither the agent
nor you spot-checks it by eye. What stays yours and the agent's is what code
cannot check: whether a status is *true*, whether a link *means* something,
whether the text still matches the world.

## One Whole Session

This is what every working session looks like from here on. In Claude Code the
start and the end are typed commands; in another tool, say "orient" and "end the
session" and the agent runs the same steps.

1. **Start: `/orient`.** The agent is handed the framework's rules and your
   workspace's current state whole, then tells you in plain words what matters
   today — what changed, what is due, what is stuck. It should read like a
   colleague catching you up, not a dashboard. ([orient](glossary.md#orient))
2. **Work by talking.** "Add the NDA we signed yesterday; it renews at the end
   of next year." The agent writes the records and commits as it goes; `git
   log` in the workspace shows each step.
3. **Change something other records rely on.** Ask for a rule to change — "our
   standard NDA term is three years now, not two" — where the rule lives in the
   workspace's skills or a record others link to. The agent reads every record
   that depends on it before the change is final; where the commit gate is set
   to refuse, the commit waits until that walk's question is on record
   ([what runs at every commit](toolbox.md#what-runs-at-every-commit)
   says where git refuses and where it only reports). It tells you which still
   hold, which it revised, and asks you only what it may not settle — "do
   NDAs already signed keep two years?" Your answer is committed with the
   change. That walk is the point: nothing a later session relies on changes
   silently. ([walk](glossary.md#walk))
4. **End: `/end-session`.** The close: anything worth keeping becomes a lesson
   on record, up to ten open items are decided, and the ones only you can rule on
   come to you as one question with options. The session ends in a commit;
   nothing is left uncommitted. ([the close](glossary.md#the-close))

That loop — orient, talk, rule, close — is the whole system. Everything else is
refinement.

## What to Read Next

- **[Operator guide](operator-guide.md)** — the steady state: what the tooling
  carries for you, the eight recurring scenarios, what remains your job.
- **[Glossary](glossary.md)** — keep it open; every coined word has a row.
- **[Framework map](framework-map.md)** — how the specifications relate, for
  when you are curious what is underneath.

The specifications are your agent's operating manual; read them when you want
to, not because you must.

## Honest Footnotes for Hour One

- **Installing still needs a terminal.** The sentence is the whole of creating
  a workspace, but getting the framework onto your machine is the README's
  copy-and-paste step. An agent that does that part for you — and that picks up
  an existing workspace from "I want to work on X today" — is the planned next
  step of `operator-seat-and-harness-native-onramp`, not something to expect
  yet.
- **The one-sentence route is the agent's judgement over a fixed command.** The
  folder, its history and its hooks are made by `scaffold` the same way every
  time; the record types and first records are the agent's reading of your
  sentence, which is why looking at what was made is a step, not a courtesy.
- **Four ideas carry the whole hour.** The agent writes things down in files
  you can read; nothing is real until it is committed, and you can always see
  what changed; the agent proposes, and some things only you can rule on; what
  you rule on accumulates.
- **Finding the entry file varies by tool.** Claude Code and the named Codex
  builds have execution records; Copilot, Cursor, Windsurf and Gemini are
  designed for but not yet exercised. The pasted bootstrap line works in any
  tool that can read files, but it is manual, not proof of auto-loading.
- **The floor needs Python.** If the hooks cannot run on some machine (no Python,
  sandboxed git), you are in degraded mode: ask the agent to run `mdllm
  validate` before each commit and say so out loud. `mdllm doctor <path>
  --harness <name>` checks whether the hooks actually *run*, not just exist.
- **Your workspace is born without permission to publish.** Its `AGENTS.md`
  declares `git.autopush: false`. If automatic pushing is what you want, choose
  it at birth (`mdllm scaffold <path> --autopush true`) or change the
  declaration later, and add the remote yourself.
- **Some words should never reach a commit.** `scaffold` gave your workspace a
  local `.boundary-terms` file, never committed. List client names or personal
  identifiers there and the hooks refuse any commit that would carry them.
- **If validation blocks a legitimate change**, the schema is wrong, not you:
  extend `things/_schema.yaml` with the agent rather than fighting the finding.
