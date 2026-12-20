---
id: a-promise-holds-only-where-an-independent-check-sees-its-behaviour
type: insight
status: active
version: 1.0
created: 2026-12-20
session: 2026-12-20
source: both
confidence: high
origin: stated
tags: [verification, independence, mechanism, judgement, honour-system, drift, alignment]
linked_things:
  - id: a-boundary-defect-is-visible-only-from-the-seat-that-did-not-build-it
    relation: extends
    notes: "That insight is the independence half, seen in one plan's review rounds. This one generalises it to every verdict the framework asks for."
  - id: the-harness-bound-path-is-the-least-tested-path
    relation: extends
    notes: "That insight is the behaviour half: an exit-0 or a passing suite stood in for 'the path a harness runs works'."
  - id: a-trusted-foundation-step-hides-its-gap-under-what-is-built-on-it
    relation: extends
    notes: "The skills case: the fields survived and the behaviour did not, for seven months, because nothing independent looked."
  - id: work-set-on-trust-has-nothing-to-check-against
    relation: extends
    notes: "The acceptance check written before the work and out of the builder's reach is this principle applied to a single piece of work."
  - id: a-same-builder-check-is-blind-to-a-self-contradictory-builder
    relation: extends
    notes: "Even the strongest class of check (rebuild and compare) is only as right as its generator. It has independence from the artefact, not from the source."
  - id: a-check-is-only-as-trustworthy-as-who-controls-its-inputs
    relation: extends
    notes: "A check is independent only while the thing checked cannot reach its inputs."
  - id: emitted-content-is-read-instructed-content-is-economised
    relation: supports
    notes: "An instruction is a promise the model may economise. Emission is a mechanism. The same split, at the session's first moment."
  - id: llm-driven-systems-manifesto
    relation: informs
    notes: "The founding aim was a deterministic frame around a non-deterministic engine. This is what seven months of evidence say the frame must be made of."
---

# A Promise Holds Only Where an Independent Check Sees Its Behaviour

## The Insight

The framework set out to put a deterministic frame around a capable,
non-deterministic engine, so that work could run for years. Seven months of
history (17 May to 19 December 2026, about 1,360 commits) say the frame is
made of three parts, and that two partial versions of it fail:

1. **A mechanism.** A rule that lives only in prose is an honour-system
   promise, and the record shows those break silently. Examples:
   - Skills were `.skill.md` role files no harness looked for (about seven
     months).
   - The A2A doorbell rang and woke nobody (19 September to 30 October).
   - The release walk was written down and no release recorded one (3.33 to
     3.60).
2. **That checks behaviour, not presence.** A mechanism can itself be the
   gap. Examples:
   - The Claude Code commit gate failed open when its runtime was missing,
     for about eight weeks.
   - 456 tests passed while the harness's real path never attested.
   - Today's release gate checks that every file has a verdict, not that the
     verdict is right.
   Something "present" or "exiting 0" kept standing in for "works the way it
   was meant".
3. **Judged by someone other than the author.** Where a verdict is needed,
   the agent that made the change is the weakest judge of it. Examples:
   - On 2026-12-17 the changing agent walked its own cue and marked
     quick-setup and framework-map "consistent". Both were stale.
   - Every gap that was caught was caught from outside: a cold session
     finding a skill unprompted, a second seat, an external review, live use
     breaking, or the operator reading the history back against his intent.

So the rule is: **a promise holds as far as something independent of the
promiser checks its behaviour.** A mechanism without independent judgement
can be satisfied with nothing behind it. Independent judgement without a
mechanism happens only when someone remembers.

## The Classes of Check, Strongest First

- **Derivation.** The surface is generated from its source and compared by
  the same builder: kernel.md, the generated doc blocks, the indexes. It
  cannot drift from its source, though it inherits the source's errors.
  Where a surface can be derived, deriving it removes it from every later
  walk.
- **Behaviour observed.** Harness probes, cold-session discovery, a live
  round trip. Strong, but episodic unless re-run.
- **Presence.** A cue exists, a walked set exists, a close is met. Necessary
  and cheap, and hollow on its own.
- **Self-judgement.** The author's own verdict. The weakest link, and the
  most common pairing today: presence plus self-judgement.
- **Independent judgement.** The operator on the residue, an agreed test of
  done, a second seat, a fresh-context reader. This is where gaps were
  actually caught.

The pairing to aim for is a presence (or derivation) check plus an
independent judgement on behaviour.

## Why It Matters

The record kept producing this conclusion and kept filing it as insights.
`a-boundary-defect-is-visible-only-from-the-seat-that-did-not-build-it` and
`the-harness-bound-path-is-the-least-tested-path` were active for over 120
days, cited by live work, and never promoted into doctrine. The retrospective,
the ritual where the whole period is judged with fresh eyes, is 64 days
overdue because a reminder is not a mechanism. Promoting this insight is the
step from evidence back into the vision. The plan that carries it, and
the wider loop it belongs to, is `the-learning-loop`.

## In the Operator's Words

On 2026-12-20, after reading the history back: "the only way you can really
control the unwielding and unruly nature of an LLM is to put in mechanical
checks." He accepted the sharpening that a check must also be judged from
outside, and added that this is why the insight mechanism exists: "I wanted a
system that could get better with time and use, and can learn from its use."
