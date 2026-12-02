---
id: cue-git-workflow-specification-2026-12-02
type: cue
status: answered
version: 1.0
created: 2026-12-02
subject: git-workflow-specification
raised_at: e543741d921328f5cbfeb9c1bd7bcf9b4cbe1707
raised_by: "floor — mdllm cues --staged --raise; walked by the framework agent, 2026-12-02, building conformance Phase 1 item 2 under the operator's approval of the design"
verdict: inflection
verdict_reason: "The gate moved to git (the-gate-is-git-the-harness-is-convenience-2026-12-02): the operator's ruling, cited not re-asked. Restatements revised in the same commit; no dependant's meaning changed beyond what the decision rules."
tags: [cue, raised-mechanically, commit-boundary]
---

# Cue: `git-workflow-specification` was modified — inflection?

## The Change
Raised by the floor at the commit boundary on 2026-12-02: `git-workflow-specification` is a
definition surface (`specification`) and changes in the commit this cue rides in,
on top of `e543741`. 38 thing(s) depend on it: `a-remote-fetched-before-and-not-found-now-is-a-credential-change`, `a-shared-worktree-merges-authorship-at-the-index`, `a-surface-without-a-floor-accumulates-repairs-not-progress`, `a2a-conversations-on-their-own-branch`, +34 more. `git show` on the carrying commit shows what
moved. The raise and the walk list below are mechanical; the judgement on
each line is the agent's, within the four bounds; the ruling on what the
agent may not settle is the operator's
(`the-walk-runs-on-detection-the-ruling-is-the-residue-2026-10-05`).

## The Walk
- [x] `a-remote-fetched-before-and-not-found-now-is-a-credential-change` — linked_things `informs` — consistent
- [x] `a-shared-worktree-merges-authorship-at-the-index` — linked_things `references` — consistent
- [x] `a-surface-without-a-floor-accumulates-repairs-not-progress` — linked_things `references` — consistent
- [x] `a2a-conversations-on-their-own-branch` — linked_things `extends` — **revised** (this commit): 'the commit gate opens silently' -> the harness gate cannot run (silent until 2026-12-02; now reports, and the git hook refuses)
- [x] `a2a-conversations-run-on-their-own-branch-2026-10-09` — linked_things `references` — consistent
- [x] `autopush-moves-the-deliberate-act` — linked_things `informs` — consistent
- [x] `autopush-requires-explicit-authority` — linked_things `informs` — consistent
- [x] `codex-cloud-conversational-launcher` — linked_things `references` — consistent
- [x] `codex-cloud-workspace` — linked_things `implements` — consistent
- [x] `coordination-claim-specification` — linked_things `complements` — consistent
- [x] `derived-index-specification` — linked_things `complements` — consistent
- [x] `dissolve-continuity-into-reconciliation` — linked_things `references` — consistent
- [x] `domain-refresh-specification` — linked_things `references` — consistent
- [x] `domain-specification-guide` — linked_things `references` — consistent
- [x] `estate-git-sync` — linked_things `extends` — consistent
- [x] `estate-mechanics-guide` — linked_things `documents` — **revised** (this commit): three restatements of where the commit gate binds: 'where the harness projects it' -> the git pre-commit hook, earlier the harness's; 'the agent's commit' -> every commit
- [x] `framework-discovery-specification` — linked_things `references` — consistent
- [x] `framework-map` — linked_things `documents` — consistent
- [x] `interface-specification` — linked_things `complements` — consistent
- [x] `long-running-tasks-lack-pre-compaction-checkpoint` — linked_things `references` — consistent
- [x] `loop-turns-self-heal-2026-09-23` — linked_things `informs`; informed_by pin — consistent
- [x] `operator-guide` — linked_things `references` — **revised** (this commit): the authored `install-hook` when-line: the cue-gate leg blocks, commit-msg asks the session-end close, both refuse when they cannot run
- [x] `orchestration-specification` — linked_things `complements` — consistent
- [x] `provenance-specification` — linked_things `complements` — consistent
- [x] `retrospective-specification` — linked_things `complements` — consistent
- [x] `session-memory-specification` — linked_things `complements` — consistent
- [x] `standing-watch-specification` — linked_things `complements` — consistent
- [x] `substrate-native-a2a` — linked_things `extends` — consistent
- [x] `substrate-reconciliation-2026-08-09` — linked_things `informs`; informed_by pin — consistent
- [x] `the-estates-second-clone-is-an-independent-witness` — linked_things `extends` — consistent
- [x] `the-notation-changed-not-the-primitives` — linked_things `references` — consistent
- [x] `the-record-answers-the-direction-question-first` — linked_things `references` — consistent
- [x] `thing-lifecycle-specification` — linked_things `complements` — consistent
- [x] `thing-specification` — linked_things `complements` — consistent
- [x] `uncommitted-work-is-judged-from-the-record-that-left-it` — linked_things `extends` — consistent
- [x] `workflow-state-specification` — linked_things `complements` — consistent
- [x] `write-thing-specification` — linked_things `complements` — consistent
- [x] `a-generated-surface-collapses-its-walk` — names it in the body — consistent
Mark each line: `consistent` — holds as written; `revised` — a
restatement-level edit in this commit (say what); `ruling` — the operator's
answer, in their words, to a question you could not settle. The conceptual
residue — a thing that reasons about `git-workflow-specification` without naming it — is yours
to read; add a line for it if you find one.

## The Answer

Walked by reading each dependant for a claim about where the commit gate binds, whom it gates, or what it does when it cannot run (corpus grep for the gate's harness placement, 'separate flip', hand commits, 'fails open'/'gate opens', 'PreToolUse', then each hit read in context). Dated records (plans' progress notes, reviews, retrospectives, CHANGELOG, the 2026-10-05 decisions) hold as history; the decision supersedes their forward-looking clauses by citation.

Open until every line above is marked. `verdict: inflection` if any line is
`revised` or `ruling`; `not-inflection` if every line held. One-line
`verdict_reason`; `status: answered`; the revisions in this commit. An
unattended run leaves this open, the checklist unmarked, and writes its
proposed revisions here (`unattended-cue-carrier-2026-09-12`).
