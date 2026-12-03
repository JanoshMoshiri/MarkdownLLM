---
id: session-start-hardening
type: plan
status: completed
version: 1.8
created: 2026-08-19
priority: high
tags: [session-start, tier-0, emission, kernel, gates, adapters, hardening, evidence]
linked_things:
  - id: cowork-remote-phase5-evidence-2026-08-19
    relation: references
    notes: "Live proof that preview truncation and marker-only freshness could manufacture a false receipt claim."
  - id: harness-capability-evidence-matrix-2026-08-20
    relation: references
    notes: "Shows which historical live surfaces can be re-probed and why those records do not accept changed definitions."
  - id: emitted-content-is-read-instructed-content-is-economised
    relation: implements
  - id: a-prerequisite-declared-only-inside-its-target-cannot-gate-it
    relation: implements
  - id: session-start-loses-to-the-first-request
    relation: implements
  - id: an-honest-ledger-replicates-full-compliance-does-not
    relation: references
  - id: pretooluse-action-boundary-gate
    relation: references
  - id: vendor-harness-adapter-foundation
    relation: references
  - id: orchestration-specification
    relation: references
  - id: partial-coverage-quiets-the-uncovered-steps
    relation: references
  - id: nested-isolation-is-declared-upward-and-silent-downward
    relation: references
    notes: "Second limb of the 2026-08-20 tripwire below, sighted live on 2026-08-30 before Phase 5 ran: at the root the lifted read gate does not merely name an absent surface for the root's own corpus — it has no trigger at all for the root→domain step, so a root session reads a domain's things under no contract. Unplanned evidence ahead of the planned ladder."
---

# Session-Start Hardening

## Current purpose

Tier 0 is now delivered as content or loudly deferred, its computable digest
is mechanical, and the remaining judgement has an explicit `orient` pull —
typed as `/orient` in Claude Code since 2026-10-17 (Phase 6). The plan
remains open because changed delivery/attestation definitions require fresh
product events; deterministic tests cannot accept their own harness
projection.

The detailed baseline predictions, phase diaries and reconciliation notes are
preserved in Git:

`git show 27b95e7:things/plans/session-start-hardening.md`.

The forward build/evidence boundary is
[`harness-capability-evidence-matrix-2026-08-20`](../../evidence/harness-capability-evidence-matrix-2026-08-20.md).

## Problem statement

Agents economise instructions that ask them to load more content, and emitted
mechanics can quiet the judgement they do not cover. A successful command or a
fresh timestamp therefore cannot stand in for receipt, reading or compliance.
The system must:

1. put the non-negotiable Tier-0 contract in the delivery channel;
2. distinguish whole delivery, explicit deferral and missing/elided content;
3. bind receipt evidence to the actual contract definition;
4. compute only the digest signals the floor can answer;
5. route the irreducible judgement through an explicit invocation; and
6. grade real consequences, never assurances.

## Completed phases

| Phase | State | Durable result |
|---|---|---|
| 0 — baseline | complete | Five cross-harness/model observations scored the delivery and masking hypotheses before the contract changed |
| 1 — position | complete | Read-side prerequisite moved into the upstream kernel; the gate no longer lives only inside the skill it gates |
| 2 — delivery | complete in code | Direct channels emit the kernel whole with hash/line integrity; budgeted hook channels defer loudly to an openable receipt; contract emission writes definition-bound evidence |
| 3 — digest | complete | Velocity trend, high/critical stall lines and self-answering trigger cues are computed and emitted without pretending to judge the residue |
| 4 — residue | complete | `orient` owns the deep judgement walk; entry contract, prompts and operator probe ladder use one two-voice model |

## Current receipt semantics

- Direct/manual/Codex/bootstrap channels emit the kernel whole and include an
  integrity trailer. A missing trailer or `[truncated]` means the channel did
  not deliver the claimed whole.
- The protected lifecycle-hook channel explicitly defers the kernel and names
  the full file read owed before acting on domain state.
- Preview-truncating routes persist a full receipt artifact rather than
  guessing a product-specific chunk threshold.
- The session attestation records a SHA-256 fingerprint of the operative
  kernel plus domain `AGENTS.md`, together with evidence and delivery levels.
  It does **not** claim `read`, `applied` or `compliant`.
- The session gate checks that contract fingerprint. Unrelated HEAD movement
  does not expire it; a contract change does. Legacy timestamp-only records
  remain usable but warn that contract currency is unknown.

These are implementation statements at the current working boundary, not a
live-harness acceptance. The historical Cowork packet used older marker-only
semantics and remains historical.

## Phase 5 — re-test, disposition and seal

- [ ] Re-run the probe ladder on at least two harnesses: one Claude Code and
  one Codex surface. Record exact build, contract fingerprint, delivery level,
  transcript consequence and any truncation/manual recovery.
- [ ] Confirm the next cold direct session receives Tier 0 whole and the next
  budgeted-hook session defers it loudly before domain-state action.
- [ ] Update `emitted-content-is-read-instructed-content-is-economised` from
  the new evidence; emission remains delivery, not behavioral compliance.
- [ ] Re-score and disposition
  `a-prerequisite-declared-only-inside-its-target-cannot-gate-it`,
  `session-start-loses-to-the-first-request` and
  `partial-coverage-quiets-the-uncovered-steps`.
- [ ] Record the resolved-for-now decision on
  `pretooluse-action-boundary-gate`: emission first; reopen an action gate only
  if live evidence shows an irreversible pre-action failure that Git cannot
  recover.
- [ ] **Tripwire (2026-08-20):** Phase 1's lifted read gate does not resolve
  at the framework root — no specification or read skill exists there, so it
  names an absent surface and a session hunting for it read `templates/`
  instead (documents addressed to a domain being scaffolded). Fix is the
  framework's own thin specification skill plus a stated read/write collapse
  (`a-scaffold-cannot-birth-its-own-author`); a new inflection, sequenced
  AFTER the acceptance runs so the baseline stays comparable.
- [ ] **Tripwire, second limb (2026-08-30):** the same gate has no trigger for
  the root→domain step. A root session stepping into `domain/x/things/` is
  doing domain read work, but the gate's grammar ("load *the* domain's read
  skill") addresses an agent already inside one domain, and the root is inside
  none. Sighted live: a framework-root session read another domain's things
  under no contract with the kernel emitted whole. Note the direction — this is
  not the absent-surface limb above, and the fix is not the same one: the
  framework's own specification skill would not have caught it. See
  `nested-isolation-is-declared-upward-and-silent-downward`, which also records
  what this does *not* claim (the root's access to its own subdirectories is
  not in question — only which contract governs the read).
- [ ] Decide from evidence whether any per-domain skill emission is earned.
  Do not build it merely because the mechanism is imaginable.
- [ ] Reconcile specs/docs/generated kernel, add the release changelog/version,
  and offer per-domain refresh rather than silently migrating the estate.

## Phase 6 — the typed pull (2026-10-17)

The operator reported the hook-delivered session start "loads in, but never
seems to get read". The record, measured rather than argued:

- [x] **The channel.** Claude Code caps a hook's `additionalContext` at
  10,000 characters, with no setting to raise it; the session-start emission
  measured 27,203 (kernel 22,208 + digest 4,995). The runner's fair-share
  bound therefore cut the digest mid-bullet on every line while deferring the
  kernel — the complaint was the channel, not the model. Re-running the
  command by hand restores the whole, and that is an *instruction*: the form
  this plan's own insight says is economised.
- [x] **`/orient`** — `templates/commands/orient.md`, projected beside
  `/end-session` and `/retrospective`: two `!` blocks (`session-start
  --kernel`, `session-start --digest`) whose output replaces the commands
  before the model reads the prompt, then the four-step walk as the turn's
  instruction — emission for the content, a pull for the act. The split keeps
  each block under the command channel's ~30,000-character bound (the single
  emission sat 2,800 under it; one busy digest would have overflowed to a
  file plus a 2,000-character preview, the hook's failure again).
  `tools/mdllm.sh` carries the hooks' interpreter walk verbatim so the `!`
  line never assumes `python` has PyYAML; the attestation records
  `kernel=separate delivery=kernel-separate`. Copilot twin:
  `orient.prompt.md` (instruction, since that surface has no injection).
- [x] **First typed run** (the build session, Claude Code 2.1.283): kernel
  block landed with its trailer (106 lines, sha256 aaf8444534c1), digest with
  no `[truncated]` marker. Delivery evidence — `emitted`, `received-whole` by
  inspection — not adherence.
- [x] **Acceptance — met 2026-10-20:** the next cold session that types `/orient` performs the
  four-step walk unbidden and reports in the operator's words; a session that
  does not type it still gets the hook's bounded digest and owes the read.
  Record exact build and consequence here; Phase 5's ladder then re-runs with
  this route as the Claude Code arm.
- [x] **Retune the hook's share** (2026-10-18) — the cut was the runner's
  own envelope, not the channel: `LifecycleBinding.output_limit_characters`
  was 2,200 for every moment, so the digest arrived cut at a fifth of a cap
  it fitted under with room. The `session-start` binding now declares a
  9,800-character envelope (`harness_ports.STARTUP_CONTEXT_CHARACTERS`, 200
  under Claude's cap), allocated reader-first — the digest takes what it
  needs, the sync report takes the rest, never below a waiting step's
  protected share (450 / 6,000) — and a step is cut on its tail, on whole
  lines, with one `[truncated]` marker (`lifecycle_runner._bounded_tail`);
  feedback and gate keep the 2,200 fair share. On the runner channel
  `estate-sync` orders its report for that cut: heading and a counts line as
  one section, attention lines, quiet lines last. Codex's
  `additionalContextLimit` moved to 5,000 — a token threshold in its docs,
  misread as characters since 2026-08-16. The pre-change gated projection is
  frozen as `legacy-gated-v1` (the two-moment legacies now render from frozen
  bindings too — this change caught them reading the live ones) and the
  root's hooks were refreshed through it (`adapter-install --harness
  claude-code --refresh-legacy`; session-start definition `sha256:6cbcf5cf…`).
  **Live proof**, the SessionStart command run exactly as
  `.claude/settings.json` carries it, Claude Code 2.1.283 at HEAD 611ed8e:
  `additionalContext` 7,155 characters, no `[truncated]` marker, all 50
  digest bullets byte-identical to a fresh `session-start` run, the kernel
  deferral line intact. Delivery evidence — the digest lands whole and only
  the kernel is deferred — not adherence; the acceptance bullet above still
  owns that.

## Exit condition

A cold session on each accepted harness begins with Tier 0 either landed whole
or explicitly owed, its attestation is bound to the contract actually emitted,
the digest supplies computable attention, and `orient` carries the remaining
judgement. The evidence record states exact builds and does not promote
delivery into a claim of compliance.

## Acceptance run 2026-10-20 (Phase 6)

A fresh Claude Code session (2.1.283, Fable, auto mode) was opened with the
single message `/orient` and nothing else. Recorded from its own report:

- **Receipt.** The SessionStart hook delivered the estate-sync report and the
  digest whole, the kernel deferred with its integrity facts; the command then
  delivered the kernel block ending in its trailer and the digest again, no
  `[truncated]` marker. Both receipts were checked unprompted. The digest
  arrived twice, once per channel — about 5k characters, harmless.
- **The walk ran unbidden.** It read the four prompts, then: git log and diff
  since the last `session-end:` commit; `mdllm cues`, `triggers`, `reckon
  --rates`, `touchpoints`; 30-day churn and the unblock commits; the trigger
  blocks of the fired and imminent things; the heads of seven stalled plans.
  Read-only throughout — no commits, no file changes, HEAD unmoved.
- **It reported in the operator's words**, leading with what mattered: the
  undeclared seat; both fired triggers answerable from the record; six more
  triggers within three days; five of six unraised cues owing no walk; the
  thirteen stalls as statuses that no longer told the truth; 53 untracked eval
  result files; the estate's credential case; and "fine, said once" for what
  was fine.

This is the first instance of the behavioural evidence
`emitted-content-is-read-instructed-content-is-economised` has waited for:
content emitted whole on a channel that carries it, and the judgement half
performed because the typed command made it the pulled thing. One instance
is not the disappearance of variance; Phase 5's ladder still owes the second
harness. Its findings were independently reached and acted on the same day
by the parent session (`close:` 379f497, `ruling:` cb192bf), which is its own
small evidence that the walk reads the record rather than the session.

## Log

- 2026-12-03: Built: Tier 0 emitted whole with an integrity trailer or
  loudly deferred, the contract-bound attestation, the computed digest, the
  `orient` bound prompt typed as `/orient`, and the hook envelope retuned so
  the digest lands whole; the `/orient` acceptance met 2026-10-20 (Phases
  0–4 and 6). Closed on the operator's ruling
  (`drop-what-was-not-felt-2026-12-03`). Phase 5 — the cross-harness re-test
  ladder, the insight re-scores and its two tripwires — was not felt and is
  dropped; if one bites, it is scoped fresh.
