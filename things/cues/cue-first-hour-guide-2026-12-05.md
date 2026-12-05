---
id: cue-first-hour-guide-2026-12-05
type: cue
status: answered
version: 1.0
created: 2026-12-05
subject: first-hour-guide
raised_at: 8d798316adf678041e34715d8bd19345b4cc07c9
raised_by: "floor — mdllm cues --staged --raise"
verdict: not-inflection
verdict_reason: "One restated harness list in step 2 replaced by a pointer to the generated scaffold usage; no dependant reasons from the list."
tags: [cue, raised-mechanically, commit-boundary]
---

# Cue: `first-hour-guide` was modified — inflection?

## The Change
Raised by the floor at the commit boundary on 2026-12-05: `first-hour-guide` is a
definition surface (`guide`) and changes in the commit this cue rides in,
on top of `8d79831`. 5 thing(s) depend on it: `documentation-rulings-2026-10-20`, `glossary`, `operator-seat-and-harness-native-onramp`, `review-documentation-audit-2026-10-20-claude`, +1 more. `git show` on the carrying commit shows what
moved. The raise and the walk list below are mechanical; the judgement on
each line is the agent's, within the four bounds; the ruling on what the
agent may not settle is the operator's
(`the-walk-runs-on-detection-the-ruling-is-the-residue-2026-10-05`).

## The Walk
- [x] `documentation-rulings-2026-10-20` — linked_things `informs` — **consistent**: one sentence in step 2 changed — the inline harness list (three of six names) became a pointer to the toolbox's generated `scaffold` usage; the wording rulings are untouched
- [x] `glossary` — linked_things `complements` — **consistent**: no glossary anchor first-hour links to moved; the glossary rows changed in this same commit are walked in their own cue
- [x] `operator-seat-and-harness-native-onramp` — linked_things `references` — **consistent**: its hold says first-hour is not rewritten without the operator's account; this is not that rewrite — one restated list replaced by a pointer, no new content, the newcomer path unchanged
- [x] `review-documentation-audit-2026-10-20-claude` — linked_things `informs` — **consistent**: a dated review pinned to its read; it asked for restatements to go, and this removes one
- [x] `the-onramp-is-the-operators-own-sentence` — linked_things `references` — **consistent**: the onramp route is untouched; only the scaffold flag's value list stopped being restated
Mark each line: `consistent` — holds as written; `revised` — a
restatement-level edit in this commit (say what); `ruling` — the operator's
answer, in their words, to a question you could not settle. The conceptual
residue — a thing that reasons about `first-hour-guide` without naming it — is yours
to read; add a line for it if you find one.

## The Answer
Open until every line above is marked. `verdict: inflection` if any line is
`revised` or `ruling`; `not-inflection` if every line held. One-line
`verdict_reason`; `status: answered`; the revisions in this commit. An
unattended run leaves this open, the checklist unmarked, and writes its
proposed revisions here (`unattended-cue-carrier-2026-09-12`).
