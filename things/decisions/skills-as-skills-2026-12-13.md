---
id: skills-as-skills-2026-12-13
type: decision
status: made
version: 1.0
created: 2026-12-13
session: 2026-12-13
decided_by: Janosh Moshiri (operator)
confidence: high
origin: stated
tags: [skills, agent-skills, harness, copilot, workflow, scaffold, record-of-use, naming-freeze]
informed_by:
  - id: skills-as-skills
    commit: 106fbd5c72c2b0fe6b4b921cc6209c3be60c965a
  - id: a-trusted-foundation-step-hides-its-gap-under-what-is-built-on-it
    commit: 5bb26962fe468fbe19eb5e0a5b479c8a89f9d1ab
linked_things:
  - id: skills-as-skills
    relation: informs
    notes: "The plan these rulings settle; its Rulings section carries the same words, and its six open questions are closed by them."
  - id: a-trusted-foundation-step-hides-its-gap-under-what-is-built-on-it
    relation: implements
    notes: "The rulings come with the insight's acceptance rule: a skill is accepted only on behaviour — a harness finds and loads it by its description, in a fresh session, unprompted."
---

# Decision: Skills Are Skills

## Context

From May 2026 the intent was that a workspace skill is an ordinary agent
skill — the building block every harness already loads by itself — with the
framework's frontmatter as the only difference. No workspace skill was ever
placed where a harness looks, so none was ever found by description; skills
were read only when something named the file, and agents that tried to load
one by name in October got "Unknown skill". The gap was found on 2026-12-13
by tracing the history back to the intent
(`a-trusted-foundation-step-hides-its-gap-under-what-is-built-on-it`). The
plan `skills-as-skills` (v0.1–0.4) set out the design and six open
questions; the operator ruled on all of them the same day.

## The Rulings

The operator, 2026-12-13, quoted from the plan's Rulings section:

1. **The design is accepted.** "I agree with the recommendations … The
   design's good."
2. **Q1 — the four role skills are dissolved.** "Yes, let's dissolve them."
   Rules that must hold on every read or write move into AGENTS.md; task
   procedures become small skills; the workflow skill becomes workflow
   definitions.
3. **Q2 — copies go to every harness, and GitHub Copilot is in scope.**
   "let's distribute the new skills setup." And: "We also are forgetting the
   GitHub Copilot stuff too … Dot GitHub … I started building this on
   .GitHub Copilot, so can't forget those." Targets: `.claude/skills/`,
   `.agents/skills/`, `.github/skills/`.
4. **Q3 — a new workspace starts with no skills.** "no skills to the start."
   The workspace's purpose, persona and what its expert agent is for are
   written into AGENTS.md; the `*-specification` file folds into AGENTS.md
   rather than moving to `specification.md`: "I wanted the instructions to
   define the persona … and then I wanted the specification to specify what
   the agent, as the expert agent, was supposed to do … it's better that we
   integrate all that into the agents.md. And then skills come when they're
   needed."
5. **Q4 — the floor checks presence, length and duplicates; the live test
   judges quality.** The recommendation stands.
6. **New requirement — outside skills work as they are.** "I want them to
   bring their skills from outside into this space and use it, you know,
   cross-vendor, cross-platform … it takes away from its ability to be
   universal if people can't integrate their own skills." A plain standard
   `SKILL.md` carrying only `name` and `description` is a valid workspace
   skill. The framework fields are optional enrichment; where absent, `id` is
   read from `name` and `type: skill` is implied by the location. The floor
   must not refuse, and the copy step must carry, a skill imported unchanged.
7. **Q5 — skill use is recorded in git, in this plan.** "the place to store
   something like this is in the commit … we should change the front matter.
   For a thing to be able to [list the] skills used … And then for things
   that don't get committed as a thing, if it's just a change, then we put in
   the commit." A thing may carry `skills_used: [name, …]`; a commit whose
   change is not a thing carries a `Skill: <name>[, <name>]` line in its
   message.
8. **Q6 — Cowork and Perplexity come later.** "Perplexity comes later." The
   run-time bundles wait until Claude Code, Codex and GitHub Copilot pass.

## What It Supersedes

- `CONTRIBUTING.md`'s freeze on the `.skill.md` naming conventions: the move
  to `skills/<name>/SKILL.md` is a deliberate breaking change, released with
  a note and migrated through refresh. The CONTRIBUTING line is rewritten to
  point here when Phase 4 lands.
- The plan's own section 3 table row that moved the specification skill to
  `specification.md` (ruling 4).

## Consequences

- Nothing is built before Phase 0 proves the target live. That evidence is
  recorded separately and cited back to this decision.
- The floor gains skill checks (name, folder and id agreement; description
  presence, length and duplicates; copy currency; `stages[].skill` and
  `skills_used` resolution), written first as failing tests.
- A green floor does not pass the plan. Only live transcripts do.
