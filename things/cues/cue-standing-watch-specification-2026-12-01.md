---
id: cue-standing-watch-specification-2026-12-01
type: cue
status: answered
version: 1.0
created: 2026-12-01
subject: standing-watch-specification
raised_at: 0909d8244f3cb15a7f5eb221c2b52250538685b1
raised_by: "floor — mdllm cues --staged --raise"
verdict: not-inflection
verdict_reason: "Additive: a new exit code 4 and a validate-before-wake step; every dependant holds as written and none restates the exit table as contract."
tags: [cue, raised-mechanically, commit-boundary]
---

# Cue: `standing-watch-specification` was modified — inflection?

## The Change
Raised by the floor at the commit boundary on 2026-12-01: `standing-watch-specification` is a
definition surface (`specification`) and changes in the commit this cue rides in,
on top of `0909d82`. 23 thing(s) depend on it: `a-note-on-a-held-ticket-rings-its-addressee-2026-11-02`, `a-ring-is-calibrated-on-the-healthy-rhythm-not-the-failures`, `a2a-conversations-on-their-own-branch`, `ad-hoc-message-loop`, +19 more. `git show` on the carrying commit shows what
moved. The raise and the walk list below are mechanical; the judgement on
each line is the agent's, within the four bounds; the ruling on what the
agent may not settle is the operator's
(`the-walk-runs-on-detection-the-ruling-is-the-residue-2026-10-05`).

## The Walk
- [x] `a-note-on-a-held-ticket-rings-its-addressee-2026-11-02` — linked_things `informs` — consistent — the change is additive (exit 4, validate-before-wake); nothing here restates the exit table or the wake rule it changes
- [x] `a-ring-is-calibrated-on-the-healthy-rhythm-not-the-failures` — linked_things `informs` — consistent — the change is additive (exit 4, validate-before-wake); nothing here restates the exit table or the wake rule it changes
- [x] `a2a-conversations-on-their-own-branch` — linked_things `extends` — consistent — its Phase 2 plans a conclusion exit code "of its own" without naming a number; 4 is now taken, so that build takes the next free code
- [x] `ad-hoc-message-loop` — linked_things `implements` — consistent — stages and actors unchanged; a refused turn simply wakes nobody
- [x] `between-sessions-surface-is-real-2026-09-21` — linked_things `informs` — consistent — the change is additive (exit 4, validate-before-wake); nothing here restates the exit table or the wake rule it changes
- [x] `conformance-roadmap` — linked_things `references` — consistent — this change is its Phase 1 item 1; the tick lands in the next commit with this commit's sha
- [x] `loop-turns-self-heal-2026-09-23` — linked_things `informs`; informed_by pin — consistent — the change is additive (exit 4, validate-before-wake); nothing here restates the exit table or the wake rule it changes
- [x] `mesh-safety-is-the-floor-not-the-topology` — linked_things `informs` — consistent — the change is additive (exit 4, validate-before-wake); nothing here restates the exit table or the wake rule it changes
- [x] `openclaw-adapter` — linked_things `implements` — consistent — OCA-07 names exits 0/1/2/3 as dated acceptance; the bridge lives outside this repo and rises on 0 only, so an exit 4 reads as no wake, the intended outcome
- [x] `openclaw-adapter-acceptance-matrix-2026-09-24` — linked_things `implements` — consistent — a dated evidence record of exits 0/1/2/3; history, not restated contract
- [x] `openclaw-adapter-seam-analysis-2026-09-24` — linked_things `references` — consistent — the change is additive (exit 4, validate-before-wake); nothing here restates the exit table or the wake rule it changes
- [x] `peer-loops` — linked_things `extends`; informed_by pin — consistent — owns what a ticket wake carries; a valid wake is unchanged
- [x] `review-agent-coordination-leaders-2026-11-13-workspace-2` — linked_things `informs`; informed_by pin — consistent — the change is additive (exit 4, validate-before-wake); nothing here restates the exit table or the wake rule it changes
- [x] `review-harness-guardrails-vs-the-floor-2026-12-01` — linked_things `references` — consistent — it names --no-verify as the gap the local floor leaves; the watch now refuses such a turn at the remote head, which the review predicts rather than contradicts
- [x] `review-peer-agent-loops-field-research-2026-11-10-workspace-2` — linked_things `informs`; informed_by pin — consistent — the change is additive (exit 4, validate-before-wake); nothing here restates the exit table or the wake rule it changes
- [x] `run-membership-is-realisation-2026-09-22` — linked_things `informs`; informed_by pin — consistent — the change is additive (exit 4, validate-before-wake); nothing here restates the exit table or the wake rule it changes
- [x] `seats-are-declared-and-a-conversation-is-a-work-item-2026-10-15` — linked_things `references` — consistent — the change is additive (exit 4, validate-before-wake); nothing here restates the exit table or the wake rule it changes
- [x] `seats-are-named-for-the-clone-not-the-agent-2026-10-30` — linked_things `references` — consistent — the change is additive (exit 4, validate-before-wake); nothing here restates the exit table or the wake rule it changes
- [x] `substrate-native-a2a` — linked_things `informs` — consistent — the change is additive (exit 4, validate-before-wake); nothing here restates the exit table or the wake rule it changes
- [x] `the-record-holds-unattended` — linked_things `references` — consistent — the change is additive (exit 4, validate-before-wake); nothing here restates the exit table or the wake rule it changes
- [x] `the-seat` — linked_things `extends` — consistent — the change is additive (exit 4, validate-before-wake); nothing here restates the exit table or the wake rule it changes
- [x] `ticket-is-the-ad-hoc-carrier-2026-09-30` — linked_things `informs`; informed_by pin — consistent — the change is additive (exit 4, validate-before-wake); nothing here restates the exit table or the wake rule it changes
- [x] `work-set-on-trust-has-nothing-to-check-against` — linked_things `references` — consistent — the change is additive (exit 4, validate-before-wake); nothing here restates the exit table or the wake rule it changes
Mark each line: `consistent` — holds as written; `revised` — a
restatement-level edit in this commit (say what); `ruling` — the operator's
answer, in their words, to a question you could not settle. The conceptual
residue — a thing that reasons about `standing-watch-specification` without naming it — is yours
to read; add a line for it if you find one.

## The Answer
Open until every line above is marked. `verdict: inflection` if any line is
`revised` or `ruling`; `not-inflection` if every line held. One-line
`verdict_reason`; `status: answered`; the revisions in this commit. An
unattended run leaves this open, the checklist unmarked, and writes its
proposed revisions here (`unattended-cue-carrier-2026-09-12`).
