---
id: independent-verdicts
type: plan
status: not-started
version: 0.1
created: 2026-12-20
priority: high
tags: [verification, independence, mechanism, judgement, release, manifesto, alignment]
linked_things:
  - id: a-promise-holds-only-where-an-independent-check-sees-its-behaviour
    relation: implements
    notes: "The insight is the principle. This plan carries it into the framework's mechanisms and its vision."
  - id: llm-driven-systems-manifesto
    relation: references
    notes: "Phase 1 writes the principle into the manifesto."
  - id: git-workflow-specification
    relation: references
    notes: "Phase 2 changes who walks the Release Walk, which this spec defines."
  - id: change-reconciliation-specification
    relation: references
    notes: "Phase 3 changes who judges cue verdicts."
---

# Independent Verdicts

## Why This Exists

On 2026-12-19 the operator asked for a look back over the framework's
history: had it stayed aligned with the vision, and what had he believed was
in place that was not? The review (on the record through `1dd1340`, which
made the release walk a gate) found one repeating pattern: promises held only
where a mechanism checked them. On 2026-12-20 that was sharpened into the
insight `a-promise-holds-only-where-an-independent-check-sees-its-behaviour`.
A mechanism must check behaviour, not presence, and the verdicts that matter
must come from someone other than the author. Most of today's machinery pairs
a presence check with self-judgement.

**Status: captured, not scoped.** The operator asked for the plan first, so
the conclusion is held. He will give his broader view next, and that may
widen or reorder everything below. Do not start a phase until that view is
recorded here.

## What Stays

The evidence supports the frame and the plan does not touch it:
- the three layers;
- git as the state;
- things as the unit;
- gates in git rather than in the harness;
- generated surfaces.

The change is to who gives the verdicts inside the frame, and to which checks
are recognised as weaker than they look.

## Phases (candidates, before the operator's broader view)

- [ ] **Phase 1: the vision says it.** Write the sharpened principle into
  the manifesto. The model reasons, mechanisms hold the frame, the verdicts
  that matter come from someone other than the author, and the human rules on
  the residue. Promote the contributing insights the principle now carries,
  among them `a-boundary-defect-is-visible-only-from-the-seat-that-did-not-build-it`
  and `the-harness-bound-path-is-the-least-tested-path`. Record the promotion
  as a `type: decision`.
- [ ] **Phase 2: the release walk is walked by a fresh reader.** The walked
  set's verdicts come from a fresh-context reader that never saw the
  release's reasoning, given only the release diff and the 14 perimeter files.
  The release author does not judge their own release. Token cost stays at
  the full walk, about 70k, which the operator accepted on 2026-12-19 because
  he wants the full picture rather than a squashed one. Open question: how
  the gate can tell an independent walk from a self-walk (for example, a
  recorded walker distinct from the release commit's session).
- [ ] **Phase 3: cue verdicts are sampled from outside.** A fresh-context
  reader re-walks a sample of answered cues, for example one in five, and a
  disagreement goes to the operator. The 2026-12-17 quick-setup and
  framework-map misses are the test case: would the sample have caught them?
- [ ] **Phase 4: derive what can be derived.** Turn the remaining
  hand-restated tool facts in the walk perimeter into generated blocks, so
  they leave the walk for good. Inventory first, from the 3.50 documentation
  audit and the 2026-12-19 doc fixes.
- [ ] **Phase 5: behaviour claims re-run their probes.** Every behaviour the
  README or the docs claim, harness compatibility first, is backed by a probe
  that re-runs at release, not a probe run once.
- [ ] **Phase 6: scheduled duties get a mechanism as well as a reminder.**
  The retrospective has been overdue 64 days with its reminder firing.
  Options: a release refused while the retrospective is past a set lag, or
  another binding. This is the operator's ruling, because it makes the
  retrospective owed work at release.

## Open Questions

- The operator's broader view (pending, 2026-12-20).
- Is a fresh-context subagent independent enough, or does a verdict that
  matters need a different seat or vendor? The record's catches came from
  both kinds. Which catches which?
- Where does the operator's own reading sit? He caught the skills gap by
  reading the history back. Should a periodic read-back of history against
  intent become part of the retrospective?

## Done Looks Like

To be written with the operator once the scope is settled. Each phase will
need a test of done agreed before its build, following
`work-set-on-trust-has-nothing-to-check-against`.
