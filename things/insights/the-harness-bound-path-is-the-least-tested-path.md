---
id: the-harness-bound-path-is-the-least-tested-path
type: insight
status: active
version: 1.3
created: 2026-08-13
session: 2026-08-13
source: field
confidence: high
origin: stated
linked_things:
  - id: portability-claims-need-execution-tests
    relation: supports
    notes: "That insight measures availability per environment; this one names the sibling gap — a path can be available, execute, exit 0, and still not do the thing the operator's contract depends on."
  - id: field-report-2026-08-13-domain-session
    relation: derived-from
    notes: "First instance: the harness-bound --assistant rendering emitted the contract but never attested, so the strict gate fired against the integration that satisfies its intent."
  - id: claude-gate-5r4-acceptance-2026-08-13
    relation: derived-from
    notes: "Second instance, same day, different mechanism: the reconciled root's session-start step exceeded its per-step budget, so orientation truncated silently under surface-and-continue."
  - id: review-harness-guardrails-vs-the-floor-2026-12-01
    relation: derived-from
    notes: "Fourth instance (2026-12-01): the commit gate's Claude Code PreToolUse hook fails open when its runtime is missing, the harness's documented default."
  - id: conformance-roadmap
    relation: supports
    notes: "Evidence for Phase 1's 'The gate rides in every repository': a gate delivered only through a harness hook is a convenience, and its acceptance check is where fail-open gets closed."
---

# The harness-bound path is the least-tested path

## The observation

Three defects surfaced across two live acceptance sessions, in unrelated
mechanisms. All had the same shape: **the path a harness actually runs diverged
from the path everyone tests, and the divergence was invisible because both
paths exit 0.**

- A live domain session opened through the scaffolded hook, which runs
  `session-start . --assistant`. That rendering emitted the Tier-0 contract
  and returned before writing the attestation, so under
  `session_gate: strict` the gate blocked every commit — firing against the
  one integration that satisfies its own intent. 456 tests passed
  throughout; the plain rendering, which everything tested, attested
  correctly.
- The reconciled framework root's `session-start` step exceeded its
  per-step budget and truncated, so a session began with no orientation.
  The hook still exited 0 by design (`surface-and-continue`).
- A fresh QMS Codex task's automatic lifecycle lane attested `estate-sync=0`
  and did fetch the private remote. A later ordinary manual rerun in the same
  task crossed into the restricted tool-shell lane, degraded to cached refs,
  and also returned 0. The shared status code hid two different consequences;
  only the per-invocation outcome and an approved rerun distinguished them.
  This earned the stricter companion insight
  `a-degrading-command-cannot-trigger-approval-by-succeeding`.

## Why the usual defences miss it

A harness-bound path is defended by the same tests as the interactive one,
and those tests pass — because they exercise the *function*, not the
*integration*. Three properties conspire:

1. **Advisory-by-design.** A lifecycle hook must never block the operator's
   work, so failure is reported and execution continues. The same rule that
   keeps a hook safe keeps its failure quiet.
2. **The tested path is the ergonomic one.** Humans and tests both run the
   plain command; only the harness runs the variant with the flag, the
   timeout, and the redirected output.
3. **Success is indistinguishable from the failure.** Exit 0 and plausible
   output are produced either way. Only a *consequence* — a blocked commit,
   a missing orientation — reveals it, and consequences appear in live work,
   not in suites.

## The rule

**A harness-bound path earns its own execution test, asserting the
side effect the contract depends on — not merely that the command ran.**

For the gate that means: assert the attestation exists *and* that the clone
clears the gate afterwards. For a budgeted lifecycle: assert the step
completes inside its budget at realistic corpus scale, not that it returns.
For a degrading transport: assert the reported transport state or freshness
consequence, not merely its intentionally non-blocking return code.
The question to ask of any harness integration is not "does it run?" but
"what does the operator's contract depend on it having *done*, and is that
asserted?"

## The wider claim this refines

`portability-claims-need-execution-tests` established that availability is
measured per environment. This adds: **availability is not sufficiency.** A
path can be present, execute, and exit 0 while failing to perform the act
the contract rests on — so an execution test that only proves the command
ran is measuring the weaker fact.

## Fourth instance: the gate fails open (2026-12-01)

*Closed 2026-12-02 (`the-gate-is-git-the-harness-is-convenience-2026-12-02`): the carrier now reports loudly with a
`systemMessage`, the git pre-commit hook asks the same question and fails
closed, and a gate step that errors refuses.*

The commit gate is delivered in this repository by a Claude Code
`PreToolUse` hook on `Bash|PowerShell` (`.claude/settings.json`). Claude
Code lets an action through when a hook errors, times out or exits
non-blocking, unless the hook is configured to block on failure
(https://code.claude.com/docs/en/hooks). This hook sets no such option. When
its launcher finds no Python that can import `yaml` within its ten-second
probe deadline, it prints an empty line and exits 0, so the commit proceeds
unchecked. Exit 0 again; this time the act the contract depends on is the
refusal itself. Found by `review-harness-guardrails-vs-the-floor-2026-12-01`
(commit 55fb4a9, "Testing the operator's framing", qualification (a)).

What it adds to the rule above:

- **A gate delivered through a harness hook is a convenience, not a
  guarantee.** It inherits the harness's failure default. The git
  pre-commit hook stands behind it and can be skipped with `--no-verify`;
  CI on push is the only layer out of the agent's reach.
- **A gate that cannot run must say so loudly.** Advisory-by-design is right
  for lifecycle hooks that orient a session. It is wrong for a gate whose
  whole job is to refuse, where silence reads as a pass.
- **The fix belongs to an acceptance check, not a patch.** Recorded as a
  known gap on `conformance-roadmap` Phase 1, "The gate rides in every
  repository", whose check is where fail-open gets closed.
