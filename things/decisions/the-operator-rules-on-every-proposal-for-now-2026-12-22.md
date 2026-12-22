---
id: the-operator-rules-on-every-proposal-for-now-2026-12-22
type: decision
status: made
version: 1.0
created: 2026-12-22
session: 2026-12-22
decided_by: Janosh Moshiri
confidence: high
origin: stated
tags: [learning-loop, insights, session-start, capture, look-back, automation, operator]
informed_by:
  - id: the-learning-loop
    commit: 646985dcc0fe6b931c6e7439f0f757bdf2f38168
  - id: the-loop-is-driven-from-session-start-2026-12-20
    commit: 646985dcc0fe6b931c6e7439f0f757bdf2f38168
  - id: session-memory-specification
    commit: 646985dcc0fe6b931c6e7439f0f757bdf2f38168
linked_things:
  - id: the-learning-loop
    relation: informs
    notes: "Step 4 is built to this ruling, and it sets how the open question on the loop closing itself will be answered: by the score."
  - id: the-loop-is-driven-from-session-start-2026-12-20
    relation: extends
    notes: "Session start delivers a question to rule on, not only a result to read."
---

# Decision: The Operator Rules on Every Proposal, for Now

## Context

Steps 3 and 4 of the learning loop have the scheduled run judge insights and
draft new ones. The plan left open what it may settle alone.

## Options

1. The agent settles what the record bears out and files the rest.
2. The results are listed in the session-start digest. A retrospective
   reminder fired that way for 64 days with nothing done.
3. The agent proposes, and the operator is asked about each one.

## Decision

Option 3, for a trial period. In the operator's words:

> "I actually don't want straight away for the agent to make its own judgment
> about the insight. I would quite like to start a session and then I'll be
> given a question. It was found during the retrospective that these insights
> actually, X amount of days have been pointing to a pain point that you've
> been experiencing over X amount of days. The suggestion is to build them
> into a skill or add them to agents.md or something of the type, and then I
> can decide on it. And I want to run that for a little while, and then I'll
> get a feel for how good that judgment is. And it's relative because I'm
> going to be getting like Opus agents to do the judgment. We've just got Opus
> 5.6, and it's like a moving target. It's going to keep changing, but at
> least I can get a feel for that, and then after a week or so I can decide to
> automate it completely."

## Consequences

- One question at a session start, after the operator's own request: do it,
  change it, not now, or drop it. Nothing is applied before the ruling.
- Every ruling is recorded with the exact id of the model that proposed,
  because the model will keep changing and a score that mixes them says little.
- Automating is a later ruling, made on that score. This decision grants none.
- The mechanism is specified in `session-memory.md` → Capture Without Session
  End.
