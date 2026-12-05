---
id: cue-limitations-guide-2026-12-05
type: cue
status: answered
version: 1.0
created: 2026-12-05
subject: limitations-guide
raised_at: ada2b38384f345e8fb94246d4d33e62a5b7aba3e
raised_by: "floor — mdllm cues --staged --raise"
verdict: not-inflection
verdict_reason: "D5 moved the commit-legs block from the operator guide to docs/toolbox.md; the guide's one link to it followed, and no claim it carries changed"
tags: [cue, raised-mechanically, commit-boundary]
---

# Cue: `limitations-guide` was modified — inflection?

## The Change
Raised by the floor at the commit boundary on 2026-12-05: `limitations-guide` is a
definition surface (`guide`) and changes in the commit this cue rides in,
on top of `ada2b38`. 4 thing(s) depend on it: `holistic-review-rulings-2026-10-21`, `review-documentation-audit-2026-10-20-claude`, `review-memory-systems-reread-2026-11-09-workspace-1`, `the-public-corpus-is-the-self-description-the-use-is-private`. `git show` on the carrying commit shows what
moved. The raise and the walk list below are mechanical; the judgement on
each line is the agent's, within the four bounds; the ruling on what the
agent may not settle is the operator's
(`the-walk-runs-on-detection-the-ruling-is-the-residue-2026-10-05`).

## The Walk
- [x] `holistic-review-rulings-2026-10-21` — linked_things `informs` — consistent: its rulings cite the guide's argument about when not to use the framework; the commit only retargets one link (what runs at every commit) from the operator guide to docs/toolbox.md, where the same generated block now lives
- [x] `review-documentation-audit-2026-10-20-claude` — linked_things `informs` — consistent: a dated review pinned to its own read; the link retarget changes no claim it audited
- [x] `review-memory-systems-reread-2026-11-09-workspace-1` — linked_things `informs`; informed_by pin — consistent: its informed_by pin is to a past commit and holds by construction; no comparison claim in the guide moved
- [x] `the-public-corpus-is-the-self-description-the-use-is-private` — linked_things `informs` — consistent: reasons about what the public pages may say; a link moving between two public pages changes nothing it holds
Mark each line: `consistent` — holds as written; `revised` — a
restatement-level edit in this commit (say what); `ruling` — the operator's
answer, in their words, to a question you could not settle. The conceptual
residue — a thing that reasons about `limitations-guide` without naming it — is yours
to read; add a line for it if you find one.

## The Answer
Open until every line above is marked. `verdict: inflection` if any line is
`revised` or `ruling`; `not-inflection` if every line held. One-line
`verdict_reason`; `status: answered`; the revisions in this commit. An
unattended run leaves this open, the checklist unmarked, and writes its
proposed revisions here (`unattended-cue-carrier-2026-09-12`).
