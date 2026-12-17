---
id: the-substrate-carries-no-skills-2026-12-16
type: decision
status: superseded
version: 1.0
created: 2026-12-16
session: 2026-12-16
decided_by: Janosh Moshiri (operator)
confidence: high
origin: stated
tags: [skills, substrate, foundation, examples, skill-extraction]
informed_by:
  - id: skills-as-skills
    commit: 1af9745517a84538f39367cb75d7e667c6110ac5
linked_things:
  - id: the-framework-ships-skills-for-its-own-operations-2026-12-17
    relation: superseded-by
    notes: "Superseded 2026-12-17 for the framework's own operations; still holds for workspace procedures."
  - id: skills-as-skills
    relation: informs
    notes: "Reverses the plan's section 'Should the framework root have skills? Yes' and closes its deferred 'root's first skills' item."
---

# Decision: The Substrate Carries No Skills

## Ruling

The framework root never carries workspace skills. It carries the
specifications skills are rooted in, the template a skill starts from, and
worked examples of skills (`examples/*/skills/`). Skills grow in
workspaces.

Janosh's words: "the reason the substrate doesn't have skills is because it's
the substrate. It should have examples of skills, and it should have the
specifications that the skills are rooted in, but never the skills, because
it's the foundation that everything is grown upon. It's like the soil that
allows the tree to root is not the same shape as the tree. But it gives the
tree everything it needs to grow."

His condition: the substrate must hold everything a workspace needs to grow
its skills.

## What it reverses

The `skills-as-skills` plan argued the root should get a few skills (designing
a floor check, designing an eval trial, briefing a delegated agent, absorbing a
refresh), as a cheap test bed. That is withdrawn. What those would have held
belongs in specifications, or in examples a workspace can copy.

## What it leaves alone

- The ritual commands (`/orient`, `/end-session`, `/retrospective`, `/watch`,
  `/board`) are the framework's bound prompts projected into a harness, not
  workspace skills.
- `.agents/skills/configure-codex-cloud/SKILL.md` is the Codex Cloud
  adapter's rendered file, not a root skill.

## What it asks of the substrate

The condition is not yet met for growing skills out of experience. Evidence
gathered on 2026-12-16 (skill-extraction survey, held locally because it quotes
private workspaces) found that `session-memory.md` and `retrospective.md`
still name "the workflow skill" as the place an insight is promoted to, which
3.55.0 dissolved; `promoted_to` cannot point at a skill folder or an AGENTS.md
section; and nothing links a skill to the insights it absorbed. Closing that
is the substrate half of skill extraction.
