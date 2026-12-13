---
id: a-trusted-foundation-step-hides-its-gap-under-what-is-built-on-it
type: insight
status: active
version: 1.0
created: 2026-12-13
session: 2026-12-13
source: both
confidence: high
origin: stated
tags: [trust, verification, skills, foundation, intent, drift, workflows]
linked_things:
  - id: work-set-on-trust-has-nothing-to-check-against
    relation: extends
    notes: "The same failure at the deepest layer: an unproven step at the foundation is not just unverifiable, it becomes the ground every later step stands on, so its gap reads as normal"
  - id: consequence-is-recoverable-only-in-retrospect
    relation: supports
    notes: "The gap was recovered seven months later, by reading the history back, not foreseen"
---

# A Trusted Foundation Step Hides Its Gap Under What Is Built On It

## The Insight

When the very first steps of a system are delegated and trusted rather than
proven, a gap in them does not stay a gap. Everything built afterwards
stands on it, so the gap stops looking like a defect and starts looking like
the way things are. Its symptoms surface far away, get attributed to other
causes, and are worked around. The fields of the original intent can survive
intact while the behaviour they were meant to carry is lost, and the
surviving fields make the loss harder to see.

## What Happened

From the framework's first days in May 2026 the intent was that a skill is a
normal agent skill — the same building block every harness already uses,
discovered by its name and description — with extra frontmatter as the only
difference. The early README said skills "auto-resolve" across Copilot,
Claude Code and Codex, and the 2.0.0 changelog said the skill files aligned
with the SKILL.md standard. No workspace skill was ever placed where a
harness looks for skills (`.claude/skills/<name>/SKILL.md`,
`.agents/skills/<name>/SKILL.md`). Nobody decided to diverge; nobody checked
that it had been done. The extra fields were kept, the discovery was not.

Seven months of work were built on top. Skills came to be used only when
something named them; agents twice tried to load a workspace skill by name
in October and got "Unknown skill"; workflows never emerged the way they had
been expected to, and that was treated as a workflow problem. The gap was
found on 2026-12-13 by tracing the history back to the original intent
(session scratch report, skills origin and evolution).

The operator, 2026-12-13, in his own words: *"I didn't verify that the job
was done in the way I wanted it to be done. I just trusted. … if that was
back then, I would have verified it. I would have said, okay, is this done?
Is it working in this shape? I would have got it to prove it to me. … I
carried on so far that I forgot about it."* And: *"The whole point was I'm
extending the atomic blocks of what makes an agent an agent. It's
instructions and it's skills."*

## How To Apply

- A foundational piece is accepted only when it is shown working in the
  shape intended — the behaviour, not the presence of its fields. For a
  skill: the harness finds and loads it by its description, in a fresh
  session, unprompted.
- When a downstream symptom persists (workflows that do not emerge, a layer
  agents never load), trace it back to the foundation before treating it
  where it shows.
- Write the original intent down where the structure can be held against it.
  Intent that lives only in the operator's memory cannot catch its own drift.
