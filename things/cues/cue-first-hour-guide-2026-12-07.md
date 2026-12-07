---
id: cue-first-hour-guide-2026-12-07
type: cue
status: answered
version: 1.0
created: 2026-12-07
subject: first-hour-guide
raised_at: 0c783c7852229aeaf4fcde5c1647dae1c4731cdc
raised_by: "floor — mdllm cues --staged --raise"
verdict: inflection
verdict_reason: "first-hour v2.0 opens on the operator's one-sentence create (ruling 2026-12-07); the onramp plan was revised in this commit to record it, every other dependant holds as written."
tags: [cue, raised-mechanically, commit-boundary]
---

# Cue: `first-hour-guide` was modified — inflection?

## The Change
Raised by the floor at the commit boundary on 2026-12-07: `first-hour-guide` is a
definition surface (`guide`) and changes in the commit this cue rides in,
on top of `0c783c7`. 5 thing(s) depend on it: `documentation-rulings-2026-10-20`, `glossary`, `operator-seat-and-harness-native-onramp`, `review-documentation-audit-2026-10-20-claude`, +1 more. `git show` on the carrying commit shows what
moved. The raise and the walk list below are mechanical; the judgement on
each line is the agent's, within the four bounds; the ruling on what the
agent may not settle is the operator's
(`the-walk-runs-on-detection-the-ruling-is-the-residue-2026-10-05`).

## The Walk
- [x] `documentation-rulings-2026-10-20` — linked_things `informs` — **consistent**: workspace/operator wording kept, the generated install pin still linked, and the hour still ends in one whole session (/orient, talk, a walked change, /end-session)
- [x] `glossary` — linked_things `complements` — **consistent**: every glossary anchor the guide links (workflow, thing, floor, orient, walk, the-close) exists; the glossary restates nothing the opening changed
- [x] `operator-seat-and-harness-native-onramp` — linked_things `references` — **revised** in this commit: the operator's ruling recorded in his words, Phase 5 ticked as landed, Phase 6 (the gaps between the sentence and the tool) added, response-depth-control folded in; triggers untouched
- [x] `review-documentation-audit-2026-10-20-claude` — linked_things `informs` — **consistent**: a dated review record; its findings on first-hour (stale pin, no whole session, the onramp shown as live) stay answered — the footnote names the onramp as planned, not built
- [x] `the-onramp-is-the-operators-own-sentence` — linked_things `references` — **consistent**: the rule (the sentence is the onramp) is what v2.0 enacts; its corollary is a dated 2026-09-06 observation, and stays half-true while the install needs a terminal. first-hour's own note on this link was revised to say so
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
