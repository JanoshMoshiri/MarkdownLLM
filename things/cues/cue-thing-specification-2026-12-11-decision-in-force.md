---
id: cue-thing-specification-2026-12-11-decision-in-force
type: cue
status: answered
version: 1.0
created: 2026-12-11
subject: thing-specification
raised_at: 9effd6c8904e9ba5a8d2c147dbc8fdba23fde33f
raised_by: "agent — the floor's `cues --staged --raise` found today's cue-thing-specification-2026-12-11 and raised nothing; this second same-day change to thing.md is a different ruling, so its walk is recorded here rather than folded into that answered cue (precedent: cue-estate-mechanics-guide-2026-12-09-index-merge)"
verdict: inflection
verdict_reason: "thing.md 2.28: a decision at `made` is in force by the tool's reserved set (operator ruling 2026-12-11) and leaves the tree only once superseded; the register-row Warning extends to a reserved in-force status; kernel.md regenerated in this commit; no dependant restates the archive rule for decisions in a way the change contradicts"
tags: [cue, commit-boundary]
---

# Cue: `thing-specification` was modified — inflection? (decision in force)

## The Change
thing.md 2.27 → 2.28, on top of `9effd6c` (the code: `RESERVED_IN_FORCE =
{"decision": {"made"}}` in model.py, the register-row Warning in
structural_pins.py). The Status kernel paragraph, the `in_force` field
entry, Archiving → the hold rule and Archiving → What the floor does with it
now say: for reserved types the tool owns the in-force set; today that is a
`decision` at `made`, which stays in the tree until `superseded`; a domain
`in_force` on a reserved type is ignored with a Warning. Operator ruling,
his words: "made decisions should be kept, because it's a decision that's
been made, and we want to remember what's been made".

## The Walk
Dependants as listed on today's earlier cue (42), re-read against this
narrower question — does any of them say when a *decision* may leave the
tree, or that reserved types have no in-force reading?
- [x] `kernel.md` (generated) — revised: regenerated in this commit from the thing.md kernel block
- [x] `provenance-specification` — consistent: defines `made`/`superseded` and the knowledge → decision → output chain; says nothing about archiving a decision, and a made decision staying in the tree is what its reverse-provenance index wants
- [x] `belief-revision-specification` — consistent: its archive paragraph (line 201) is about resolved conflicts only; supersession (`supersedes`/`superseded`) remains the way a decision leaves force, unchanged
- [x] `session-memory-specification` — consistent: The Reckoning's archive band summarises "finished things nothing live references" and defers to thing.md → Archiving; the hold narrows the candidates the band receives, not the band
- [x] `validate-thing-specification` — consistent: its register row (line 69-71) lists the Errors (absent, terminal, at its pin), unchanged; the in-force Warning is additive and documented in thing.md, as with the earlier `in_force` change
- [x] `scalability-guide` — consistent: its note defers to thing.md → Archiving
- [x] `write-thing-specification` — consistent: "archive or clean up things that no longer apply" — a made decision still applies
- [x] `docs/toolbox.md` / `docs/framework-map.md` — consistent: describe the archive as "finished things nothing live references"; summaries pointing at thing.md → Archiving; `mdllm docs .` regenerated no change
- [x] the remaining 34 dependants — consistent: none restates the settled/in-force distinction or the archive candidate rule (as walked this morning on cue-thing-specification-2026-12-11; this change touches only the reserved-type half of the same rule)

## The Answer
Every line marked; one `revised` (the generated kernel), so `inflection`.
