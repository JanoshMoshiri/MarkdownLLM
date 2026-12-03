---
id: cue-glossary-2026-12-03
type: cue
status: answered
version: 1.0
created: 2026-12-03
subject: glossary
raised_at: f5126226d032c7e0047917a4c4a56d32c6dba3ad
raised_by: "floor — mdllm cues --staged --raise"
verdict: not-inflection
verdict_reason: "The walk-gate row now states the gate conditionally and links the block; no dependant restates the row."
tags: [cue, raised-mechanically, commit-boundary]
---

# Cue: `glossary` was modified — inflection?

## The Change
Raised by the floor at the commit boundary on 2026-12-03: `glossary` is a
definition surface (`guide`) and changes in the commit this cue rides in,
on top of `f512622`. 10 thing(s) depend on it: `documentation-rulings-2026-10-20`, `limitations-guide`, `review-documentation-audit-2026-10-20-claude`, `external-review-response-2026-08-10`, +6 more. `git show` on the carrying commit shows what
moved. The raise and the walk list below are mechanical; the judgement on
each line is the agent's, within the four bounds; the ruling on what the
agent may not settle is the operator's
(`the-walk-runs-on-detection-the-ruling-is-the-residue-2026-10-05`).

## The Walk
- [x] `documentation-rulings-2026-10-20` — linked_things `informs` — consistent — the row keeps the outward wording
- [x] `limitations-guide` — linked_things `complements` — consistent — revised in this commit for its own gate sentences (its own cue); it restates no glossary row
- [x] `review-documentation-audit-2026-10-20-claude` — linked_things `informs` — consistent — a dated review
- [x] `external-review-response-2026-08-10` — names it in the body — consistent — names the page for another section; restates no hook leg and no gate claim
- [x] `first-hour-guide` — names it in the body — consistent — its glossary links (`#walk`, `#orient`, `#the-close`) still resolve; the `walk-gate` anchor is unchanged
- [x] `framework-map` — names it in the body — consistent — names the glossary as a node, not its rows
- [x] `public-docs-face-build` — names it in the body — consistent — D1 is ticked in the next commit
- [x] `review-critical-comparison-2026-10-17-claude` — names it in the body — consistent — a dated review; the row's prior-art cell, which derives from it, is unchanged
- [x] `review-docs-scoping-2026-12-03-claude` — names it in the body — consistent — this commit carries out its Phase 1 for the walk-gate row
- [x] `review-substrate-examination-2026-10-24-claude` — names it in the body — consistent — a dated review; its 'presence, not completion' finding is what the row now says
Mark each line: `consistent` — holds as written; `revised` — a
restatement-level edit in this commit (say what); `ruling` — the operator's
answer, in their words, to a question you could not settle. The conceptual
residue — a thing that reasons about `glossary` without naming it — is yours
to read; add a line for it if you find one.

## The Answer

The walk-gate row said a definition-surface change 'cannot be committed until its walk is on record'. It now asks whether a cue naming the dependants is on record, says it refuses where the repository's git gate is set to block and only reports elsewhere, and links the generated block. The page also declares `references` edges to change-reconciliation-specification and orchestration-specification, so the next change to the gate walks it. No dependant restates the row.

Open until every line above is marked. `verdict: inflection` if any line is
`revised` or `ruling`; `not-inflection` if every line held. One-line
`verdict_reason`; `status: answered`; the revisions in this commit. An
unattended run leaves this open, the checklist unmarked, and writes its
proposed revisions here (`unattended-cue-carrier-2026-09-12`).
