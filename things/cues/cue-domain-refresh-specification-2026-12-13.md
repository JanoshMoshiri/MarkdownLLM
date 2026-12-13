---
id: cue-domain-refresh-specification-2026-12-13
type: cue
status: answered
version: 1.0
created: 2026-12-13
subject: domain-refresh-specification
raised_at: 748fd844f6e38fda61c65f473032d73826a10082
raised_by: "floor — mdllm cues --staged --raise"
verdict: inflection
verdict_reason: "Only the integration point moved (the refresh procedure lives where processes live, not in a deleted template); framework-discovery restated alongside, the rest hold."
tags: [cue, raised-mechanically, commit-boundary]
---

# Cue: `domain-refresh-specification` was modified — inflection?

## The Change
Raised by the floor at the commit boundary on 2026-12-13: `domain-refresh-specification` — definition surface (`specification`), a line lost or replaced —
in the commit this cue rides in, on top of `748fd84`. 6 thing(s) depend on it: `framework-discovery-specification`, `operator-guide`, `orchestration-specification`, `skills-as-skills`, +2 more. `git show`
on the carrying commit shows what moved. The raise and the walk list below are mechanical; the judgement on
each line is the agent's, within the four bounds; the ruling on what the
agent may not settle is the operator's
(`the-walk-runs-on-detection-the-ruling-is-the-residue-2026-10-05`).

## The Walk
- [x] `framework-discovery-specification` — linked_things `complements` — **revised** in this commit: its step 7 restated to the new gate
- [x] `operator-guide` — linked_things `references` — consistent — names domain refresh on another subject; no claim on where the refresh procedure lives
- [x] `orchestration-specification` — linked_things `implements` — consistent — domain hooks and bindings may still be declared in a workflow skill of a workspace not yet converted, and in AGENTS.md otherwise; its tree shows that older, still-valid layout
- [x] `skills-as-skills` — linked_things `extends` — **revised** in this commit (Phase 2 boxes); `skills migrate` on the refresh rail lands in Phase 4
- [x] `the-record-holds-unattended` — linked_things `extends` — consistent — names domain refresh on another subject; no claim on where the refresh procedure lives
- [x] `vendor-harness-adapter-foundation` — linked_things `extends` — consistent — names domain refresh on another subject; no claim on where the refresh procedure lives
Mark each line: `consistent` — holds as written; `revised` — a
restatement-level edit in this commit (say what); `ruling` — the operator's
answer, in their words, to a question you could not settle. The conceptual
residue — a thing that reasons about `domain-refresh-specification` without naming it — is yours
to read; add a line for it if you find one.

## The Answer
Open until every line above is marked. `verdict: inflection` if any line is
`revised` or `ruling`; `not-inflection` if every line held. One-line
`verdict_reason`; `status: answered`; the revisions in this commit. An
unattended run leaves this open, the checklist unmarked, and writes its
proposed revisions here (`unattended-cue-carrier-2026-09-12`).
