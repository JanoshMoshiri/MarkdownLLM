---
id: trust-is-built-in-layers-and-ours-start-at-the-shape-of-a-thing
type: insight
status: active
version: 1.0
created: 2026-12-22
session: 2026-12-22
source: both
confidence: medium
origin: stated
tags: [vision, trust, environment, layers, structure, floor, verification, prose, human-review, learning-loop]
linked_things:
  - id: the-substrate-is-how-a-field-grows-its-own-compiler
    relation: extends
    notes: "That insight says a lesson climbs. This one names the layers it climbs through, what each is in the substrate, and what each cannot do."
  - id: a-promise-holds-only-where-an-independent-check-sees-its-behaviour
    relation: complements
    notes: "The condition the verification layer must meet."
  - id: the-learning-loop
    relation: references
    notes: "The loop that should move a lesson up a layer. It does not ask which layer a lesson belongs in."
---

# Trust Is Built in Layers, and Ours Start at the Shape of a Thing

## The Insight

The operator wants an environment that lets an agent be trusted with a task:
asked for a picture of an apple, it does not come back with a computer game.
That trust is built in layers, an upside-down pyramid. Most effort belongs at
the top, where a mistake is prevented for everyone, and least at the bottom,
where a person has to catch it.

The model comes from software. The substrate's material is not code, so each
layer needs its own answer here.

| Layer | In software | In the substrate | What it cannot do |
|---|---|---|---|
| 1. Structure | Well-shaped, typed code | The shape of the things (types, statuses, fields, links), and the framework's own code | Make the content true |
| 2. Static analysis | Linters, CI | The floor at every commit; CI repeats its main checks for the framework | See meaning, or whether the work was any good |
| 3. Verification | Running it, walking the interface, reading the logs | Tests, done files, a separate reviewer trying to break the work | Be sure, when the checker shares the author's blind spots |
| 4. Prose | Agent files, skills | Entry files, specs, skills, prompts | Refuse anything |
| 5. The person | Review | Rulings: what right means, and what cannot be undone | Scale |

## Why the Top Layer Matters Most

An agent finds a pattern and repeats it. Good structure is copied, and so is
bad structure. This holds for things as much as for code: a new record is
usually modelled on its neighbour.

## Does the Code Layer Exist Here?

The operator's open question. The working answer is that it exists twice: as
the shape of the things, and as the framework's Python, which later checks
will be modelled on. Neither settles truth. A thing can pass every check and
still lead an agent wrong. That is where the analogy with code stops: code
can be run to see whether it works, while a memory can only be compared with
what happened next. The look-back is that comparison.

## Where the Substrate Stood on 2026-12-22

- A scratch record with an amount of "quite a lot" and a paid date of
  "soonish" passed validation: names are typed, values mostly are not. Real
  records rarely had that fault (13 wrong-kind values in about 3,470).
- None of 69 promoted lessons records a check as where it ended up.
- A workspace has nowhere to keep a check of its own.
- The framework's code has structure tests (no import cycles, no vendor
  names outside the adapters). No linter or type checker was found in CI.
- The look-back itself spans three layers: code runs and bounds it, prose
  guides its judgement, and the person rules.

## Questions Left Open

Recorded for the operator to examine. None is a decision or a build.

- Which layer does each existing rule sit in, and could it sit higher?
- Which words could be deleted because a check already holds them?
- Should every lesson the loop proposes name the highest layer it could
  reach, and why not higher? *Raised the same day; the operator held it until
  this was written down.*
- What does "strongly typed" mean for a memory: its values, or how much
  weight it may claim?

**Refuted if** moving a rule up a layer does not reduce how often the
operator has to correct the same thing.

## In the Operator's Words

> "An agent, it likes to find a pattern and repeat it. So if it's badly
> structured, then it's conducive to replicate that bad structure."

> "Our code is not code; it's Markdown. It's the shape of the things. Are
> they structured well? And then the structure is upheld by the static
> analysis."

> "For us, our code are the things, and things can still lead the agent if
> not correct."
