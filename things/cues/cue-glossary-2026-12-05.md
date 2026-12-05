---
id: cue-glossary-2026-12-05
type: cue
status: answered
version: 1.0
created: 2026-12-05
subject: glossary
raised_at: 8d798316adf678041e34715d8bd19345b4cc07c9
raised_by: "floor — mdllm cues --staged --raise"
verdict: not-inflection
verdict_reason: "The substrate row now cites the page that defines it; seat and claim are split into two rows with their own sources; no dependant's claim changed."
tags: [cue, raised-mechanically, commit-boundary]
---

# Cue: `glossary` was modified — inflection?

## The Change
Raised by the floor at the commit boundary on 2026-12-05: `glossary` is a
definition surface (`guide`) and changes in the commit this cue rides in,
on top of `8d79831`. 10 thing(s) depend on it: `documentation-rulings-2026-10-20`, `limitations-guide`, `review-documentation-audit-2026-10-20-claude`, `external-review-response-2026-08-10`, +6 more. `git show` on the carrying commit shows what
moved. The raise and the walk list below are mechanical; the judgement on
each line is the agent's, within the four bounds; the ruling on what the
agent may not settle is the operator's
(`the-walk-runs-on-detection-the-ruling-is-the-residue-2026-10-05`).

## The Walk
- [x] `documentation-rulings-2026-10-20` — linked_things `informs` — **consistent**: the wording ruling's rows (workspace, the folder, your workspaces, operator) are untouched; the new and fixed rows use 'operator' and 'workspace' as ruled
- [x] `limitations-guide` — linked_things `complements` — **consistent**: it links the glossary as a whole and quotes none of the changed rows
- [x] `review-documentation-audit-2026-10-20-claude` — linked_things `informs` — **consistent**: a dated review pinned to its read; nothing in it rests on the substrate or seat rows
- [x] `external-review-response-2026-08-10` — names it in the body — **consistent**: cites the glossary as where the prior-art acknowledgement lives; the prior-art column of the changed rows still names git author identity and the advisory lease, now on the row each belongs to
- [x] `first-hour-guide` — names it in the body — **consistent**: links six glossary anchors (workspace, floor, thing, orient, walk, the-close); none moved, and the D3 link check confirms each resolves
- [x] `framework-map` — names it in the body — **consistent**: draws the glossary node as `(draft)`; the status is unchanged (version 1.3 -> 1.4 only)
- [x] `public-docs-face-build` — names it in the body — **consistent**: names the glossary as a D1/D3 target; the D3 box is ticked in its own commit
- [x] `review-critical-comparison-2026-10-17-claude` — names it in the body — **consistent**: a dated review; its 'seat → advisory lease' mapping was the source of the merged row. The glossary now gives the lease its own row (claim) and the seat its own; the review stays true at its pin
- [x] `review-docs-scoping-2026-12-03-claude` — names it in the body — **consistent**: a dated review; items 5 and 6 are what this commit fixes, true at its pin
- [x] `review-substrate-examination-2026-10-24-claude` — names it in the body — **consistent**: its glossary sentence is about the gate row, which this commit does not touch
Mark each line: `consistent` — holds as written; `revised` — a
restatement-level edit in this commit (say what); `ruling` — the operator's
answer, in their words, to a question you could not settle. The conceptual
residue — a thing that reasons about `glossary` without naming it — is yours
to read; add a line for it if you find one.

## The Answer
Open until every line above is marked. `verdict: inflection` if any line is
`revised` or `ruling`; `not-inflection` if every line held. One-line
`verdict_reason`; `status: answered`; the revisions in this commit. An
unattended run leaves this open, the checklist unmarked, and writes its
proposed revisions here (`unattended-cue-carrier-2026-09-12`).
