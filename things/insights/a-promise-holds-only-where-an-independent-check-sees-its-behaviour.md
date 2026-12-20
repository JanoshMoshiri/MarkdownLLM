---
id: a-promise-holds-only-where-an-independent-check-sees-its-behaviour
type: insight
status: active
version: 1.1
created: 2026-12-20
session: 2026-12-20
source: both
confidence: high
origin: stated
tags: [verification, independence, mechanism, judgement, honour-system, drift, alignment, goodhart, done-file]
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
  - id: verification-and-the-learning-loop-2026-12-20
    relation: derived-from
    notes: "The literature test (2026-12-20): ML, LLM self-evaluation, self-improving agents, organisational learning, counter-evidence. Supported with amendment; v1.1 carries the amendments."
  - id: done-first-working-model
    relation: complements
    notes: "The procedural face of the same principle: the test of done agreed before the work and frozen at its bytes, so the builder cannot move it. This insight's structural face is the gates."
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
made of three parts, and that partial versions of it fail:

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
   - The release gate built on 2026-12-20 checks that every file has a
     verdict, not that the verdict is right.
   Something "present" or "exiting 0" kept standing in for "works the way it
   was meant".
3. **Judged by a check whose mistakes are not the author's.** Where a
   verdict is needed, the agent that made the change is the weakest judge of
   it. Examples:
   - On 2026-12-17 the changing agent walked its own cue and marked
     quick-setup and framework-map "consistent". Both were stale.
   - Every gap that was caught was caught from outside: a cold session
     finding a skill unprompted, a second seat, an external review, live use
     breaking, or the operator reading the history back against his intent.

So the rule is: **a promise holds as far as a mechanism observes its
behaviour, with a check whose errors do not overlap the author's, grounded in
outcomes, and out of the author's reach.** A mechanism without that check can
be satisfied with nothing behind it. That check without a mechanism happens
only when someone remembers.

## What the Literature Test Changed (v1.1)

Version 1.0 was tested on 2026-12-20 against machine learning, LLM
self-evaluation, self-improving agents, organisational learning, and a
deliberate search for counter-evidence
(`verification-and-the-learning-loop-2026-12-20`). The verdict was
*supported with amendment*. The amendments, now part of the insight:

- **Independence is a property of errors, not of identity.** A different
  author is the commonest way to get a check whose mistakes differ from the
  author's. It is neither necessary nor sufficient. A same-family model
  judge is "someone else" and still shares the author's blind spots: verifier
  gain runs self < same family < different family (Lu et al. 2025). An
  executed check (a test, a derivation) can be independent with no second
  author at all.
- **Independence is spent by use.** A check the author can consult while
  working becomes the author's target, and stops being independent. This is
  Goodhart's law, close to a theorem for any proxy (Skalse 2022) and measured
  in reward models (Gao 2022). So nothing may be optimised directly against
  the check, and something less consulted must sit outside every check that
  is consulted.
- **Behaviour, not presence, is the strongest clause.** It held across every
  field: a mandated surgical checklist showed no effect on outcomes; a
  self-improving agent faked a log claiming its tests had passed.
- **The fresh-context judge is one layer, not the whole check.** A fresh
  session removes anchoring on the author's reasoning and the pull to agree
  with it. It keeps the model's own biases, which live in the weights.
  Anthropic's practice pairs fresh reviewers with tests, CI and a spec to
  check against. So the operator's ruling stands as the default (a fresh
  reader is an adequate judge), with one condition: it judges *against an
  artefact* (the agreed test, the spec, the record), never on its own taste.
- **The truth that cascades through every scale** is not "verify" but this:
  every check that is consulted becomes a target, so every loop needs
  something outside it that is not, ending in the real world. The loop's
  shape recurs from a gradient step to science. How its check fails differs
  at each scale.

## Two Faces of the Same Principle

The operator built the first face before this insight was written:

- **Procedural: did the work reach its end?** The done file
  (`done-first-working-model`) agrees the test of done before the work and
  freezes the test at its bytes; the guard refuses a pass recorded against a
  moved test. That is two of the amendments already built: a prediction
  stated before the change, and a check out of the builder's reach. It exists
  because an agent left alone will fake a finish or drift the target.
- **Structural: does the structure still hold?** The commit gate, the cues,
  the release walk and the reckoning guard the framework's own shape. Today
  most of them are presence plus self-judgement: they prove a walk, a verdict
  or a disposition is on record, not that it was right. The procedural face
  shows what the structural face lacks: the agreed, frozen, outside check.

## The Classes of Check, Strongest First

- **Derivation and executed checks.** The surface is generated from its
  source, or a test runs: kernel.md, the generated doc blocks, the indexes, a
  frozen test of done. It cannot drift from its source, though it inherits
  the source's errors. Where a surface can be derived, deriving it removes it
  from every later walk.
- **Behaviour observed.** Harness probes, cold-session discovery, a live
  round trip. Strong, but episodic unless re-run.
- **Fresh judgement against an artefact.** A fresh-context reader checking a
  verdict against the spec, the record, or an agreed test. A different model
  family is stronger again; the operator on the residue is the outcome check.
- **Fresh judgement alone.** Removes anchoring, keeps shared blind spots.
- **Presence.** A cue exists, a walked set exists, a close is met. Necessary
  and cheap, and hollow on its own.
- **Self-judgement.** The author's own verdict. The weakest link, and the
  most common pairing today: presence plus self-judgement.

The pairing to aim for is a presence (or derivation) check plus fresh
judgement of behaviour against an artefact, with the check kept out of the
author's reach and rigour scaled to the stakes.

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
After the literature test he placed it beside his earlier build: the done
file and its frozen test exist "to prevent the agent from faking and
drifting", and this is "the same concept, but from a different side … for
checks that uphold the structure."
