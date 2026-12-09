---
id: cue-derived-index-specification-2026-12-09
type: cue
status: answered
version: 1.0
created: 2026-12-09
subject: derived-index-specification
raised_at: 7342d9e88f1fb17e22f5eb8815e79f183f7e7668
raised_by: "floor — mdllm cues --staged --raise"
verdict: not-inflection
verdict_reason: "Additive: derived indexes are regenerated on merge (mdllm-index driver + pre-commit merge leg) and one rebuild reaches the fixed point; every dependant holds as written."
tags: [cue, raised-mechanically, commit-boundary]
---

# Cue: `derived-index-specification` was modified — inflection?

## The Change
Raised by the floor at the commit boundary on 2026-12-09: `derived-index-specification` is a
definition surface (`specification`) and changes in the commit this cue rides in,
on top of `7342d9e`. 18 thing(s) depend on it: `belief-revision-specification`, `board-skill`, `change-reconciliation-specification`, `derived-index-is-attention-cache-not-search-layer`, +14 more. `git show` on the carrying commit shows what
moved. The raise and the walk list below are mechanical; the judgement on
each line is the agent's, within the four bounds; the ruling on what the
agent may not settle is the operator's
(`the-walk-runs-on-detection-the-ruling-is-the-residue-2026-10-05`).

## The Walk
- [x] `belief-revision-specification` — linked_things `complements` — consistent — additive Maintenance Model subsection (merges regenerate, never merge) and the one-rebuild fixed point; nothing it restates changed
- [x] `board-skill` — linked_things `references` — consistent — additive Maintenance Model subsection (merges regenerate, never merge) and the one-rebuild fixed point; nothing it restates changed
- [x] `change-reconciliation-specification` — linked_things `complements` — consistent — additive Maintenance Model subsection (merges regenerate, never merge) and the one-rebuild fixed point; nothing it restates changed
- [x] `derived-index-is-attention-cache-not-search-layer` — linked_things `informs` — consistent — additive Maintenance Model subsection (merges regenerate, never merge) and the one-rebuild fixed point; nothing it restates changed
- [x] `directional-graph-reads-come-in-inbound-outbound-pairs` — linked_things `informs` — consistent — additive Maintenance Model subsection (merges regenerate, never merge) and the one-rebuild fixed point; nothing it restates changed
- [x] `dissolve-continuity-into-reconciliation` — linked_things `references` — consistent — additive Maintenance Model subsection (merges regenerate, never merge) and the one-rebuild fixed point; nothing it restates changed
- [x] `framework-map` — linked_things `documents` — consistent — additive Maintenance Model subsection (merges regenerate, never merge) and the one-rebuild fixed point; nothing it restates changed
- [x] `framework-v3-transformation-plan` — linked_things `references` — consistent — additive Maintenance Model subsection (merges regenerate, never merge) and the one-rebuild fixed point; nothing it restates changed
- [x] `git-workflow-specification` — linked_things `complements` — consistent — commit points and conventions unchanged; a merge still commits through pre-commit, which now also regenerates the indexes
- [x] `orchestration-specification` — linked_things `complements` — consistent — additive Maintenance Model subsection (merges regenerate, never merge) and the one-rebuild fixed point; nothing it restates changed
- [x] `provenance-specification` — linked_things `complements` — consistent — additive Maintenance Model subsection (merges regenerate, never merge) and the one-rebuild fixed point; nothing it restates changed
- [x] `reflexive-behaviors-are-indexes-plus-prompts` — linked_things `informs` — consistent — additive Maintenance Model subsection (merges regenerate, never merge) and the one-rebuild fixed point; nothing it restates changed
- [x] `retrospective-specification` — linked_things `complements` — consistent — additive Maintenance Model subsection (merges regenerate, never merge) and the one-rebuild fixed point; nothing it restates changed
- [x] `scalability-guide` — linked_things `complements` — consistent — additive Maintenance Model subsection (merges regenerate, never merge) and the one-rebuild fixed point; nothing it restates changed
- [x] `structural-pointers-need-reverse-edge-indexing` — linked_things `informs` — consistent — additive Maintenance Model subsection (merges regenerate, never merge) and the one-rebuild fixed point; nothing it restates changed
- [x] `trigger-specification` — linked_things `complements` — consistent — additive Maintenance Model subsection (merges regenerate, never merge) and the one-rebuild fixed point; nothing it restates changed
- [x] `validate-thing-specification` — linked_things `validates` — consistent — the drift rule it names is unchanged; the merge leg regenerates before the check reads, it does not relax it
- [x] `tracking-artifacts-can-drift-from-reality` — names it in the body — consistent — the mitigation (validation detects drift) still holds; the merge leg removes one drift source at its origin
Mark each line: `consistent` — holds as written; `revised` — a
restatement-level edit in this commit (say what); `ruling` — the operator's
answer, in their words, to a question you could not settle. The conceptual
residue — a thing that reasons about `derived-index-specification` without naming it — is yours
to read; add a line for it if you find one.

- [x] residue: `coordination-claim-specification` names a shared derived index as the next-likely claim adopter (a merge-conflict magnet) — consistent: it adopts nothing until a domain feels the collision, and the merge driver now answers that collision by regeneration

## The Answer
Open until every line above is marked. `verdict: inflection` if any line is
`revised` or `ruling`; `not-inflection` if every line held. One-line
`verdict_reason`; `status: answered`; the revisions in this commit. An
unattended run leaves this open, the checklist unmarked, and writes its
proposed revisions here (`unattended-cue-carrier-2026-09-12`).
