---
id: harness-guardrails-guard-the-act-the-floor-guards-the-record
type: insight
status: active
version: 1.0
created: 2026-12-01
session: 2026-12-01
source: both
confidence: high
origin: stated
tags: [harness, guardrails, floor, ci, signing, approval, irreversibility, conformance, field-research]
linked_things:
  - id: review-harness-guardrails-vs-the-floor-2026-12-01
    relation: references
    notes: "The evidence: where Claude Code and Codex intercept, from their public docs, set against the floor's record-level checks (commit 55fb4a9)."
  - id: conformance-roadmap
    relation: references
    notes: "Phase 1 is where this division of labour is built on: CI as the out-of-reach anchor, the signed seat as the top of the stack."
  - id: out-of-reach-is-ci-now-signing-ends-phase-1-2026-12-01
    relation: references
    notes: "The ruling that made CI the anchor now and carried the signed seat into Phase 1. This insight names the gap that ruling leaves open until the seat exists: who approved what."
  - id: consequence-is-recoverable-only-in-retrospect
    relation: extends
    notes: "That insight placed the irreversible act at the harness ('the harness is the model's hands'). This one names what each layer then guards, and what neither guards yet."
  - id: hook-enforcement-has-three-anchors
    relation: complements
    notes: "The floor's own gate rides the harness anchor, so it inherits the harness layer's properties. The three-anchor test says which; this insight says why the two layers are not rivals."
---

# Harness Guardrails Guard The Act; The Floor Guards The Record

## The Insight

A harness's guardrails and the floor guard different things, and neither can
stand in for the other. The harness sits on the model's input and on each
proposed action inside one session, so it can stop an irreversible act
before it happens. The floor sits on the committed record, and can re-check
it on another machine and under another vendor, but it cannot stop an
action. It can only refuse a record. Neither layer proves who approved what
until signed approvals exist.

The operator, 2026-12-01, in his own words:

> "the security level and checked work on Harness level are… they capture a
> specific input before it gets sent to the LLM… And then what will happen
> is you'll get an output that may not come from the LLM, may come from the
> harness. So, and again, it's all about the semantics, which is slightly
> different than what I'm doing, which is about signing. So I agree, they're
> complementary."

## What the review corrected

The review read both vendors' public documents and held the operator's
framing up against them. Three corrections, all of which leave the
conclusion standing:

- **The harness layer is not only semantic.** Hooks and classifiers judge.
  Permission rules are deterministic pattern matches, the sandbox is
  enforced by the operating system, and managed policy outlives every
  session on the machine.
- **The floor is not wholly vendor-neutral.** Its commit gate was delivered
  by the harnesses' `PreToolUse` adapters until 2026-12-02; it is now the
  git hooks' (`the-gate-is-git-the-harness-is-convenience-2026-12-02`), and a git hook can be skipped with `--no-verify`. Only CI on push is out of the agent's
  reach, and only as far as the remote's protection allows.
- **The harness answers in the user's place, not the model's.** Permission
  hooks, Claude Code's auto-mode classifier and Codex's reviewer settle an
  approval the user would otherwise give.

## Why It Matters

- **It tells the roadmap what not to build.** The floor should not try to
  prevent external, irreversible effects that never touch the record. A
  sent message or a dropped table leaves nothing to refuse. That job is the
  harness's and the operating system's.
- **It tells the roadmap what only it can build.** A check that persists
  after the session, runs again out of the agent's reach, and binds an
  approval to the commit it approves. The harnesses record no attributable
  approval that survives the machine, and today the floor records only
  *that* a ruling happened, in a commit whose author anyone can set.
- **It keeps the claim honest.** The defensible statement is narrow: the
  floor adds a record-level, cross-session and partly vendor-neutral check
  the harnesses do not offer, and depends on them, and on the remote, for
  the parts it cannot give itself.

## Context

On 2026-12-01 the operator asked where a harness's safety checks intercept
and how that differs from what he is building. A delegated read of the
Claude Code and Codex documentation produced
`review-harness-guardrails-vs-the-floor-2026-12-01`. The same session had
just ruled that CI is the out-of-reach anchor and that the operator's
signed seat ends Phase 1.
