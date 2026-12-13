---
id: cue-write-thing-specification-2026-12-13
type: cue
status: answered
version: 1.0
created: 2026-12-13
subject: write-thing-specification
raised_at: 748fd844f6e38fda61c65f473032d73826a10082
raised_by: "floor — mdllm cues --staged --raise; walked by the framework agent, 2026-12-13, against 7636be6 (skills-as-skills Phase 2)"
verdict: inflection
verdict_reason: "The write gate moved from the role skills to AGENTS.md's Workspace Rules, plus the record of use (skills-as-skills-2026-12-13); 4 dependants revised at restatement level in this commit, the rest hold."
tags: [cue, raised-mechanically, commit-boundary]
---

# Cue: `write-thing-specification` was modified — inflection?

## The Change
Raised by the floor at the commit boundary on 2026-12-13: `write-thing-specification` — definition surface (`specification`), a line lost or replaced —
in the commit this cue rides in, on top of `748fd84`. 10 thing(s) depend on it: `domain-specification-guide`, `git-workflow-specification`, `interface-specification`, `orchestration-specification`, +6 more. `git show`
on the carrying commit shows what moved. The raise and the walk list below are mechanical; the judgement on
each line is the agent's, within the four bounds; the ruling on what the
agent may not settle is the operator's
(`the-walk-runs-on-detection-the-ruling-is-the-residue-2026-10-05`).

## The Walk
- [x] `domain-specification-guide` — linked_things `references` — revised — How-it-works steps 2-4, the Step 6 feedback example, the Minimal/Complex domain lists and the lens home restated to AGENTS.md + skills when needed (3.1)
- [x] `git-workflow-specification` — linked_things `complements` — revised — "The write skill should be aware of commit points" now names the write gate (write.thing.md's *Before writing* — the Workspace Rules)
- [x] `interface-specification` — linked_things `complements` — revised — deliverable placement: "AGENTS.md or a `workflow-definition`" (was "or workflow skill")
- [x] `orchestration-specification` — linked_things `complements` — revised — domain hook points and bindings are declared in AGENTS.md, the workflow skill named only for unconverted workspaces: the comparison table, Domain-Level Hook Points, Binding Structure, the opt-in paragraph, the prompt-count smell, and the directory tree
- [x] `read-thing-specification` — linked_things `complements` — consistent — mirrors the gate, changed in step (2.4)
- [x] `scalability-guide` — linked_things `informs` — consistent — makes no claim about role skills or the write gate
- [x] `session-memory-specification` — linked_things `complements` — consistent — its one skill line (a promoted insight becomes a skill, a definition surface) holds under the standard shape
- [x] `skills-as-skills` — linked_things `extends` — consistent — the plan this change implements; the record of use is its ruling Q5
- [x] `thing-lifecycle-specification` — linked_things `informs` — consistent — deprecated; kept as the record of what was considered
- [x] `thing-specification` — linked_things `complements` — consistent — its `skill` paragraph carries `skills_used`, restated in the same commit (2.30)
Mark each line: `consistent` — holds as written; `revised` — a
restatement-level edit in this commit (say what); `ruling` — the operator's
answer, in their words, to a question you could not settle. The conceptual
residue — a thing that reasons about `write-thing-specification` without naming it — is yours
to read; add a line for it if you find one.

## The Answer
Open until every line above is marked. `verdict: inflection` if any line is
`revised` or `ruling`; `not-inflection` if every line held. One-line
`verdict_reason`; `status: answered`; the revisions in this commit. An
unattended run leaves this open, the checklist unmarked, and writes its
proposed revisions here (`unattended-cue-carrier-2026-09-12`).
