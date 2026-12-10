---
id: archive-into-git-evidence-2026-12-10
type: artifact
status: stable
version: 1.0
created: 2026-12-10
origin: synthesised
exposed: false
tags: [evidence, metabolism, archive, lifecycle, cues, accumulation, outflow]
linked_things:
  - id: review-substrate-critical-2026-12-09-claude
    relation: derived-from
    notes: "The review whose 'points inward' verdict opened the question; this record measures the outflow half it named."
  - id: a-record-that-only-accumulates-has-no-metabolism
    relation: informs
    notes: "Supplies the numbers for the insight's claim: intake is mechanised, expulsion is not built."
  - id: conformance-roadmap
    relation: references
    notes: "Phase 3 'Metabolism' and its unruled 'retired by disuse, recalled by association' are the closest prior statement of the proposal."
  - id: thing-lifecycle-specification
    relation: references
    notes: "The deferred spec keeps stubs in archive/; the proposal measured here removes the file and lets git hold it."
  - id: drop-what-was-not-felt-2026-12-03
    relation: references
    notes: "Point 6 allowed clearing by hand; no mechanism was built after it."
---

# Archiving Into Git — The Evidence

Five read-only investigations at commit `63bcd21` (2026-12-10), run on the
operator's proposal: *archiving a thing is one commit that removes its file
and says it was archived; git history is the archive; the floor treats a
reference to an archived id as fine, not broken.* Each investigator's key
claims were checked against the code or the commits before inclusion.
Nothing was changed by the investigation.

## 1. What the record already decided

- **The proposal has been stated before.** `conformance-roadmap` Phase 3
  ("Metabolism", 2026-11-18) carried *Retired by disuse, recalled by
  association*: a thing leaves the working set when no live thing links to
  or pins it and it has not moved for its type's age; it returns when a live
  thing links to it again; git keeps everything, so a wrong retirement costs
  one rehydration. The operator, 2026-11-23: "my mind works from
  association." Proposed, never ruled; dropped with the roadmap on
  2026-12-03.
- **The rulings on clearing reversed twice.** 2026-11-21: nothing cleared by
  hand. 2026-11-27: "the focus should be on the outtake." 2026-12-03
  (`drop-what-was-not-felt-2026-12-03`, point 6): clearing by hand is
  allowed — but the metabolism phase was dropped as not felt. Clearing has
  been permitted since, with no mechanism.
- **`thing-lifecycle.md` was never rejected on merit.** Drafted 2026-05-23,
  touched once since, flagged as a due ruling by four reviews and two
  retrospectives, never ruled. Its design keeps stubs in `archive/` and is
  explicitly "not … deletion" — the opposite of the proposal.
- **No outflow mechanism removes a file.** The reckoning, the 120-day
  promotion rule, cue verdicts, holds and the session-start let-go list all
  change a status or a date. `git log --diff-filter=D -- things/` finds one
  file in the corpus's history, and that was a move (`bbc17c3`).
- **Git-as-archive has precedent at the root.** `WORKLOG.md` (`0c4f41a`) and
  `continuity.md` (`d5fc848`), both 2026-06-27. The latter cost five edits
  to historical records to clear dangling `linked_things` — the cost an
  archived-is-fine rule removes.

## 2. What the corpus is made of

`things/` (excluding `_index`): 682 records, 3.77 MB, about 940k tokens.

| Measure | Value |
|---|---|
| Terminal share | 78% (35% on 2026-09-01) |
| Cues | 343 — 341 answered, 2 open; a third of all bytes (~310k tokens) |
| Answered cues not-inflection | 243 of 341 (71%) |
| Answered cues with any live inbound reference | 4 of 341 |
| Growth 2026-12-01 → 12-09 | +104 files, of which +94 cues |

Candidate rules (files removed / ~tokens / structured references left dangling):

| Rule | Files | ~Tokens | Dangling |
|---|---|---|---|
| All answered cues | 341 | 307k | 0 structured, 8 prose |
| Terminal and no live inbound | 374 | 376k | 26 structured, all from other terminal things |
| All terminal | 531 | 682k | 379 structured — wrong rule: 56 of 66 decisions are cited by live work |
| Age alone (30/60/90 days) | — | — | hundreds; the corpus is 207 days old, age does not separate |

Terminal things account for 73% of `relationships.md` lines and 78% of
`provenance.md` lines.

**The let-go list is a different problem.** All 50 items it offers are live
(45 active insights, 2 open cues, 2 stalled plans, 1 fired trigger).
Archiving does not touch it; it is insight disposition.

## 3. What accumulation costs

| Snapshot | Things | validate (s) | session-start (s) |
|---|---|---|---|
| 2026-08-01 | 89 | ~1.7 | ~2 |
| 2026-09-01 | 244 | ~3.6 | ~4 |
| 2026-10-01 | 399 | ~5.6 | ~7 |
| 2026-11-01 | 532 | ~10 | ~9.5 |
| 2026-12-09 | 686 | ~9.3 (index view) | ~8 |

- Tool time grows roughly linearly (~15–19 ms per thing). The pre-commit
  hook runs at ~9–10 s, inside its 12 s budget. The "slow past 300 things"
  hypothesis is only weakly supported in seconds.
- **The felt cost is effort, not seconds.** Index and cue files per
  substantive file touched in a commit: ~0.01 in the summer, 0.58 in
  October, 1.06 in December. Since September about half of all file
  touches are index or cue files.
- Unrelated but found: worktree-view `coherence` takes ~45 s because the
  path walk does not prune `domain/` or `.claude/worktrees/`
  (`repository_view.py` `_WALK_PRUNE`); the hook's index view takes ~6 s.

## 4. What the floor needs (verified in code)

- One check blocks a removal: `validation.py:195-196` reports any structural
  reference to an absent id as an Error.
- **The exemption already exists for one field.** `informed_by` sets
  `validate_local_target=False` (`structural_refs.py:61-65`: "an input that
  now exists only at its pinned commit"), and `mdllm provenance` accepts a
  missing input that exists at its pinned SHA.
- **The commit message cannot be the flag.** Validate runs in pre-commit on
  staged files; the message reaches only commit-msg. So the archiving
  commit must stage the fact itself — one row in an archive register (id,
  last status, `archived_from`: the last commit holding the file), checked
  mechanically: absent now, present at the pin. `archive:` remains the
  commit label (`git-workflow.md:166` already defines it).
- **The main risk is silence.** Deletions pass the cue gate (only `M`
  gates), the unraised-cue carrier skips them because "a deletion's
  dependants already dangle into a validate Error", the reckoning drops the
  item from what is owed and does not count it as a disposal, and open loops
  drop it. Remove the Error and nothing is loud. Guards: archive terminal
  things only; count an archive as a disposal; a digest line naming what
  was archived since the baseline; triggers and cascade read an archived
  thing as terminal at its last status.
- Rehydration needs no new plumbing: `RepositoryView.commit(root, sha)`
  already reads a thing at a past commit.
- Two spec sentences say the opposite and need open revision:
  `thing.md:467` ("Do not delete it … git keeps the content") and
  `belief-revision.md` ("Resolved conflict things are not deleted").

## 5. Reading

Intake is mechanised and outflow is a relabel. The proposal fits the floor's
existing pattern (the `informed_by` exemption generalised, the commit-pin
registry, a staged record of the disposition) and needs none of
`thing-lifecycle.md`'s stub machinery. Archiving alone does not stop growth:
cues arrive at ~45–50 a week, three-quarters non-events, and the narrowing
ruled on 2026-10-20 is only half built. The two moves are a pair — narrow
intake, build outflow.
