---
id: first-hour-guide
type: guide
status: evolving
version: 3.2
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
    notes: "v3.0 promises automatic pick-up of AGENTS.md only where the README's adapter evidence shows it (Claude Code, Codex); every other agent gets one fallback line."
  - id: explorer-publication-position
    relation: derived-from
    notes: "v1.5 offered Explorer as an optional visual route; v1.8 dropped it while Explorer is parked."
  - id: markdownllm-desktop-is-primary-accessible-product
    relation: derived-from
    notes: "v1.6 named the eventual guided route while retaining the published path."
  - id: harness-native-onramp-supersedes-desktop
    relation: derived-from
    notes: "v1.7 recorded Desktop frozen and named the harness-native onramp."
  - id: the-onramp-is-the-operators-own-sentence
    relation: references
    notes: "v2.0 opened on the operator's sentence; v3.0 is only that: install, open the folder, one sentence, leave the agent to build, then turn a process into a workflow and be walked through it."
  - id: documentation-rulings-2026-10-20
    relation: implements
    notes: "Workspace wording and the generated install pin, still. v1.8's one-whole-session ending was cut in v3.0 on the operator's 2026-12-08 ruling."
  - id: operator-seat-and-harness-native-onramp
    relation: implements
    notes: "v2.0 was Phase 5 from the 2026-12-07 ruling. v3.0 (2026-12-08, operator): renamed from docs/first-hour.md — nobody wants to spend an hour; the number of minutes goes in the title, not the file name; the floor demonstration, the whole-session tour and the footnotes are cut; the guide ends on turning a process into a workflow and being walked through it."
---

# The 20-Minute Setup

About twenty minutes of your time: ten to fifteen to install, two to say what
you want, a minute to check. After that your agent builds the workspace on its
own, and you do not need to watch. How long it takes depends on what you ask
for: a thorough legal workspace, built from one sentence with the agent
researching as it went, took about 75 minutes with nobody at the keyboard.

## What You Need

Git, Python 3.10 or later, and an agent that can read and write files on your
computer. It works with any agent that reads `AGENTS.md` — for example Claude,
Codex (OpenAI), GLM, Gemini or Kimi. Claude (in Claude Code), Codex, GLM and
Gemini (in Google Antigravity) are tested; Kimi is expected to work and not yet
tested.

## 1. Install (10–15 minutes)

Follow [Get started](../README.md#get-started) in the README. It ends with a
check that should read **FLOOR ACTIVE**.

## 2. Open the Folder (a minute)

Open the `MarkdownLLM` folder in your agent. Claude Code, Codex and
Antigravity find their instructions there on their own. If your agent answers like it has never heard
of the place, tell it once: "Read AGENTS.md first."

## 3. Say One Sentence (two minutes)

Say what you want, in your own words. For example:

> Create a legal workspace for a UK Ltd: contracts, NDAs.

Pick something real: a made-up subject tells you nothing.

## 4. Leave It to Build

The agent makes a new folder with its own history, decides what kinds of
record the workspace keeps, writes the instructions it will read every time it
opens it, adds a first record or two, and saves each step as it goes. It may
ask you a question or two first — which agent you use, or something only you
know.

When it is done it tells you where the new folder is. Open that folder from
now on. Everything in it is plain text you can read; if something is not how
you think about the subject, say so and it changes it. Ask "why did you set it
up this way?" and it shows its working. The workspace comes with the
framework's own skills, so in Claude Code you can type `/orient` at the start of
a session and `/end-session` at the close (in Codex, `$orient` and `$end-session`).

One thing sets this apart from a notes folder: the record will not let
anything a later session relies on change silently
([what runs at every commit](toolbox.md#what-runs-at-every-commit)).

## Now Try This

Describe something you do regularly, in plain words — how you check a
contract before signing it, how you take on a new client. Then ask:

> Turn that into a workflow.

And once it has:

> Walk me through it, step by step.

It builds the workflow into your workspace, then takes you through it one step
at a time, asking you for what it needs and writing down what you decide. This
is the part worth the twenty minutes.

**It grows when you need it.** Ask for more kinds of record when the work
shows you what is missing, more [workflows](glossary.md#workflow) as you
notice routines, and [linked workspaces](operator-guide.md#running-more-than-one-workspace)
so one can read what another chooses to share. None of it is needed on day
one.

## Read Next

- **[Operator guide](operator-guide.md)** — what working in a workspace is
  like day to day, and what stays yours.
- **[Glossary](glossary.md)** — the plain meaning of every word the framework
  coined.
- **[Limitations](limitations.md)** — what it is not built for, and how it
  differs from a notes folder.
