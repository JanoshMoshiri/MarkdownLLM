---
id: the-gate-is-git-the-harness-is-convenience-2026-12-02
type: decision
status: made
version: 1.1
created: 2026-12-02
session: 2026-12-02
decided_by: Janosh Moshiri
confidence: high
origin: stated
exposed: false
tags: [conformance, commit-gate, git-hooks, fail-closed, cue, reckoning, session-end, harness, authority]
linked_things:
  - id: conformance-roadmap
    relation: informs
    notes: "Answers the design question under Phase 1 item 2, 'The gate rides in every repository': the git hooks take the refusal, the operator's hand commits are gated too, and every path fails closed."
  - id: the-walk-runs-on-detection-the-ruling-is-the-residue-2026-10-05
    relation: references
    notes: "Supersedes one clause of it: 'the git-level refusal is still a separate flip, not taken'. The flip is taken. The walk, the four bounds and the operator's residue stand as that decision rules them. Recorded as a reference, not `supersedes`, because the rest of that decision is not replaced."
  - id: the-verdict-is-asked-where-the-change-lands-2026-10-05
    relation: references
    notes: "Supersedes its 'Where it binds' clause, the exemption of the operator's hand edits ('a separate flip, not taken here, because it would also gate every hand edit the operator makes'). The decision as a whole was already superseded the same day by the walk ruling."
  - id: change-reconciliation-specification
    relation: informs
    notes: "The Walk, Where The Change Lands; the Enforcement table; The Nets: the gate is git's, the harness refuses earlier as convenience."
  - id: orchestration-specification
    relation: informs
    notes: "The hook census: the gate's anchor moves from harness-session to git-fs."
  - id: session-memory-specification
    relation: informs
    notes: "The Reckoning: the session-end close is asked by the git commit-msg hook."
  - id: out-of-reach-is-ci-now-signing-ends-phase-1-2026-12-01
    relation: references
    notes: "The signed seat at the end of Phase 1 is where an exemption for the operator's hand commits could later be anchored."
  - id: the-harness-bound-path-is-the-least-tested-path
    relation: references
    notes: "Its fourth instance, the harness gate failing open on a missing runtime, is the known gap this decision closes."
---

# The Gate Is Git; The Harness Is Convenience

## Context

Until this decision the cue gate (a definition surface changed with no cue
on record) and the session-end gate (a `session-end:` commit with the
reckoning's close unmet) rode only the harness's `PreToolUse` adapter. They
reached the repositories where an adapter was installed, and nothing else:
a hand commit, or any vendor's agent whose harness carried no adapter, met
the `candidates` advisory and no refusal. Where the gate did ride the
harness it failed open: with no Python that could import `yaml` the Claude
Code carrier printed an empty line, which Claude reads as allow, and a gate
step that errored opened by rule ("a broken floor must not lock the
repository"; "a broken reckoning must not lock the repository").

The conformance roadmap's Phase 1 item 2 read why the gate was put there
(five reasons, recorded under the item) and asked the operator one design
question with three parts: does the git hook take the refusal; are the
operator's hand commits gated as well; does the gate fail closed in every
path. Its check, `tools/tests/test_conformance_phase1_gate_everywhere.py`,
was committed on its own as expected failures in `191ebd7`.

## Decision

The operator, 2026-12-02, approving check `191ebd7` and the session's
recommendation: *"I would agree with what you said here, how things are
going to work, where the hook needs to go, and that the harness is
essentially the convenience of it, not the mechanism."*

1. **Git's own hooks are the mechanism.** The `pre-commit` hook asks the
   cue question of the staged candidate (`mdllm cues --staged --view
   index`, a blocking leg of `mdllm precommit`): a definition surface
   staged with no staged cue is refused, and the refusal names the subject
   and the walk. The `commit-msg` hook asks the close of a `session-end:`
   subject (`mdllm cues --message <file>`), because `pre-commit` cannot see
   the message. Both run in any repository with the floor installed, for
   every vendor's agent, with no harness settings.
2. **The operator's own hand commits are gated too.** Git cannot tell his
   commits from an agent's, and raising the cue is one command. This
   supersedes the 2026-10-05 exemption ("a separate flip, not taken").
   The signed seat at the end of Phase 1 is where an exemption could later
   be anchored.
3. **Fail closed, loudly.** A gate that cannot run refuses and names the
   remedy: the git hooks refuse with no floor interpreter (`commit-msg`
   included, which until now exited 0); a `cues` step that errors refuses
   (exit 2: git could not answer although there is a HEAD, the candidate
   could not be frozen, or the corpus could not be scanned); the close
   refuses when the reckoning cannot be read; and the harness runner
   refuses a gate step that exits anything but 0 or 1, attesting it
   failed. This reverses "a broken floor opens" (`harness_ports.
   LifecycleBinding`, `touchpoints._close_refuses`).
4. **The harness keeps the convenience.** The `PreToolUse` gate still
   refuses first, before the commit runs, with the richer text, the walk
   prefilled, and the harness's own prompt tool named for the operator's
   residue. When its carrier finds no floor at all it reports loudly
   instead of silently allowing: Claude Code now emits a `systemMessage`
   naming the remedy; Codex already emitted model-visible context. It
   reports rather than refuses there because, with no interpreter, the
   carrier cannot tell a commit from a shell call that only mentions one;
   the git hook, which fails closed, refuses the commit behind it.

## Consequences

- The gate's anchor moves from `harness-session` to `git-fs`
  (`orchestration.md` → the hook census).
- The two questions read the index at the git hook and the worktree at the
  harness hook. A cue on disk but not staged satisfies the harness and not
  the git hook; the harness's text already says `git add things/cues`.
- A repository's first commit has no HEAD to compare against, so nothing in
  it is modified and the cue question opens. That is not a failure to run.
- Every existing repository keeps its old hooks until it reinstalls them
  (`mdllm install-hook`; `doctor` reports the hook body STALE). Rolling the
  new hooks out is domain refresh's, not this build's.
  *Corrected 2026-12-03:* true of the `commit-msg` close
  only. Every workspace's old `pre-commit` hook already runs the framework
  root's live `mdllm precommit` (`MDLLM_ROUTE="../../tools/mdllm.py"`), so
  the cue leg blocked in every workspace from `bce490b`, before any
  refresh. The rollout the operator ruled next (report-only first in the
  workspaces, the framework root blocking; `conformance-roadmap`, item 2)
  is now each repository's git gate, `options: {git_gate: report|block}`,
  read at HEAD: the framework root blocks, any other repository reports
  until it declares `block`.
  *Ruled again 2026-12-13* (`cue-at-creation-2026-12-12`): undeclared,
  every repository blocks; a workspace may still declare `report`.
- Every Claude Code seat's projection moves; the previous one is
  recognised as `legacy-gated-v2` and refreshes with
  `mdllm adapter-install . --harness claude-code --refresh-legacy`. The
  Codex projection's bytes are unchanged.
- `--no-verify` still skips both hooks. The remote half, the cue question
  asked of a pushed commit against its parent, belongs to the next Phase 1
  item.
- Rule 5: the two new blocking legs arrive with their estate count
  recorded in the roadmap; the operator decides the ratchet.
