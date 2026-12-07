---
id: cue-scaffold-declares-visibility-2026-12-07
type: cue
status: open
version: 1.0
created: 2026-12-07
subject: scaffold-declares-visibility
raised_at: 6ec3d8af8b776feede59700e56387397b12b1fe1
raised_by: "floor — mdllm cues --raise"
verdict:
verdict_reason:
tags: [cue, raised-mechanically]
---

# Cue: `scaffold-declares-visibility` was modified — inflection?

## The Change
Raised by the floor on 2026-12-07: `scaffold-declares-visibility` is reasoned-from (3 inbound edge(s)) and
was modified in 3 commit(s) since the baseline 2026-10-17 — latest
2026-12-03 (`6ec3d8a`) — with no cue covering the change. `mdllm touchpoints
scaffold-declares-visibility` lists what depends on it; `git log -p 6ec3d8a` shows what moved.
The raise is mechanical (`inflection-candidates-are-computable`); the
verdict never is (`unattended-cue-carrier-2026-09-12`).

## The Question
Does this change alter the logical path — a rule, a workflow, a thing the
domain reasons from — or only how an existing path is expressed?
(`change-reconciliation.md` → The Driver Names The Inflection.)

## The Answer
Open. Two verdicts, for a human or for the framework agent citing the ruling
that already covers it (`framework-agent-closes-settled-cues-2026-09-13`);
set `verdict`, `verdict_reason` and `status: answered` in one commit:

1. `not-inflection` — the dependants still hold as written; say why.
2. `inflection` — run the four beats (cue → assimilate → walk → seal) and
   name the touch points walked and the commit that sealed them.
