---
id: cue-operator-guide-2026-12-03
type: cue
status: answered
version: 1.0
created: 2026-12-03
subject: operator-guide
raised_at: f5126226d032c7e0047917a4c4a56d32c6dba3ad
raised_by: "floor — mdllm cues --staged --raise"
verdict: inflection
verdict_reason: "The operator guide now carries the one generated telling of what runs at every commit; the five pages that restated it were revised in this commit to point to it."
tags: [cue, raised-mechanically, commit-boundary]
---

# Cue: `operator-guide` was modified — inflection?

## The Change
Raised by the floor at the commit boundary on 2026-12-03: `operator-guide` is a
definition surface (`guide`) and changes in the commit this cue rides in,
on top of `f512622`. 30 thing(s) depend on it: `documentation-rulings-2026-10-20`, `first-hour-guide`, `framework-map`, `glossary`, +26 more. `git show` on the carrying commit shows what
moved. The raise and the walk list below are mechanical; the judgement on
each line is the agent's, within the four bounds; the ruling on what the
agent may not settle is the operator's
(`the-walk-runs-on-detection-the-ruling-is-the-residue-2026-10-05`).

## The Walk
- [x] `documentation-rulings-2026-10-20` — linked_things `informs` — consistent — the new section keeps the outward wording (repository, workspace, operator)
- [x] `first-hour-guide` — linked_things `complements` — revised — step 3 links the new section instead of crediting one harness with the gate (its own cue)
- [x] `framework-map` — linked_things `complements` — revised — View 3's `docs/` derived-blocks node now names the commit legs (its own cue)
- [x] `glossary` — linked_things `complements` — revised — the walk-gate row links the new section and states the gate conditionally (its own cue)
- [x] `limitations-guide` — linked_things `complements` — revised — both gate sentences link the new section and state it conditionally (its own cue)
- [x] `review-documentation-audit-2026-10-20-claude` — linked_things `informs` — consistent — a dated review; its toolbox-page split is D5's, untouched here
- [x] `the-substrate-picks-no-surface-2026-11-10` — linked_things `informs` — consistent — names no hook leg
- [x] `assistant-register` — names it in the body — consistent — names the page for another section; restates no hook leg and no gate claim
- [x] `cross-domain-sync-catchup` — names it in the body — consistent — names the page for another section; restates no hook leg and no gate claim
- [x] `cue-carrier` — names it in the body — consistent — names the page for another section; restates no hook leg and no gate claim
- [x] `derived-transport-is-not-derived-content` — names it in the body — consistent — the new block is one more instance of content derived from its source
- [x] `deterministic-calculation` — names it in the body — consistent — names the page for another section; restates no hook leg and no gate claim
- [x] `estate-git-sync` — names it in the body — consistent — names the page for another section; restates no hook leg and no gate claim
- [x] `estate-mechanics-guide` — names it in the body — revised — diagram 1 redrawn against the legs, now checked by `mdllm docs`, and its prose links the new section (its own cue)
- [x] `explorer-white-label-presentation-2026-09` — names it in the body — consistent — names the page for another section; restates no hook leg and no gate claim
- [x] `framework-retrospective-2026-06d` — names it in the body — consistent — names the page for another section; restates no hook leg and no gate claim
- [x] `framework-upward-signal` — names it in the body — consistent — names the page for another section; restates no hook leg and no gate claim
- [x] `harness-native-onramp-supersedes-desktop` — names it in the body — consistent — names the page for another section; restates no hook leg and no gate claim
- [x] `independent-review-2026-06-11-fable` — names it in the body — consistent — names the page for another section; restates no hook leg and no gate claim
- [x] `independent-review-2026-07-02-fable` — names it in the body — consistent — names the page for another section; restates no hook leg and no gate claim
- [x] `markdownllm-desktop-is-primary-accessible-product` — names it in the body — consistent — names the page for another section; restates no hook leg and no gate claim
- [x] `membrane-attention-cluster` — names it in the body — consistent — names the page for another section; restates no hook leg and no gate claim
- [x] `public-docs-face-build` — names it in the body — consistent — D1 is ticked in the next commit; its history lines hold
- [x] `response-depth-control` — names it in the body — consistent — names the page for another section; restates no hook leg and no gate claim
- [x] `review-docs-scoping-2026-12-03-claude` — names it in the body — consistent — the read-only scoping pinned to e4ceeca; this commit carries out its Phase 1, and its line numbers stay history
- [x] `review-holistic-substrate-2026-10-21-codex` — names it in the body — consistent — names the page for another section; restates no hook leg and no gate claim
- [x] `review-loop-2026-08-10` — names it in the body — consistent — names the page for another section; restates no hook leg and no gate claim
- [x] `run-floor-sprint-1-2026-08` — names it in the body — consistent — a completed run; its 'install-hook row' note is history
- [x] `run-floor-sprint-3-2026-08` — names it in the body — consistent — names the page for another section; restates no hook leg and no gate claim
- [x] `scaffold-carries-the-universal-workflow` — names it in the body — consistent — names the page for another section; restates no hook leg and no gate claim
Mark each line: `consistent` — holds as written; `revised` — a
restatement-level edit in this commit (say what); `ruling` — the operator's
answer, in their words, to a question you could not settle. The conceptual
residue — a thing that reasons about `operator-guide` without naming it — is yours
to read; add a line for it if you find one.

## The Answer

Walked by grepping every dependant for a restatement of what the hooks run or where the gate refuses ('install-hook', 'what runs at every commit', 'walk gate', 'commit gate', 'cue gate', 'git_gate', 'report-only', 'refused until', 'cannot land', 'toolbox', 'edge list', 'block(s)', and `<page>.md:<line>` citations), then reading each hit in context. The change replaces the `install-hook` line's hand list of legs with a link to a new section whose table is generated from `precommit.git_hooks()` and `touchpoints.git_gate_rule_lines()`, and names that block in the `docs` line. Every page that restated the gate was revised in this commit to point to it, each under its own cue. The dated records hold as history. Nothing needed a ruling.

Open until every line above is marked. `verdict: inflection` if any line is
`revised` or `ruling`; `not-inflection` if every line held. One-line
`verdict_reason`; `status: answered`; the revisions in this commit. An
unattended run leaves this open, the checklist unmarked, and writes its
proposed revisions here (`unattended-cue-carrier-2026-09-12`).
