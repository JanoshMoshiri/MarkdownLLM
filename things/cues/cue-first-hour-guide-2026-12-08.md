---
id: cue-first-hour-guide-2026-12-08
type: cue
status: answered
version: 1.0
created: 2026-12-08
subject: first-hour-guide
raised_at: b2383beca57da7da1b3023f40ef561ed4ff2adb1
raised_by: "floor — mdllm cues --staged --raise"
verdict: not-inflection
verdict_reason: "A one-word evidence correction (GLM moves from expected to tested, on the operator's word 2026-12-08: he ran it, and GLM wrote the Perplexity adapter); no dependant states GLM's test status, the onramp plan defers to the README's evidence."
tags: [cue, raised-mechanically, commit-boundary]
---

# Cue: `first-hour-guide` was modified — inflection?

## The Change
Raised by the floor at the commit boundary on 2026-12-08: `first-hour-guide` is a
definition surface (`guide`) and changes in the commit this cue rides in,
on top of `b2383be`. 5 thing(s) depend on it: `documentation-rulings-2026-10-20`, `glossary`, `operator-seat-and-harness-native-onramp`, `review-documentation-audit-2026-10-20-claude`, +1 more. `git show` on the carrying commit shows what
moved. The raise and the walk list below are mechanical; the judgement on
each line is the agent's, within the four bounds; the ruling on what the
agent may not settle is the operator's
(`the-walk-runs-on-detection-the-ruling-is-the-residue-2026-10-05`).

## The Walk
- [x] `documentation-rulings-2026-10-20` — linked_things `informs` — consistent: rules on wording and terms, not on which agents are tested
- [x] `glossary` — linked_things `complements` — consistent: defines words; names no tested agent
- [x] `operator-seat-and-harness-native-onramp` — linked_things `references` — consistent: says agents are marked tested or expected per the README's evidence — the README now carries that evidence
- [x] `review-documentation-audit-2026-10-20-claude` — linked_things `informs` — consistent: a dated review; historical, unaffected
- [x] `the-onramp-is-the-operators-own-sentence` — linked_things `references` — consistent: about the one-sentence create; untouched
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
