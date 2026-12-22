---
name: orient
description: >-
  Orient at the start of a session: read the rules and the workspace's state
  whole, then judge what matters now. Use when the operator says "orient" or
  types /orient, or when work first touches the workspace's records.
id: orient
type: skill
status: draft
version: 1.1
created: 2026-12-17
---

# Orient

The startup hook carries the digest and defers the kernel; this skill is the
pull that reads both whole and then does the judgement the digest cannot.
`mdllm` below means the launch route the workspace's AGENTS.md names. Full
spec: `orchestration.md` → Bindings (the `orient` binding).

## Read

From the workspace root, run each and read its output end to end:

```text
mdllm session-start . --kernel
mdllm session-start . --digest
```

The kernel must end with its `[kernel emitted whole — …]` trailer and the
digest must carry no `[truncated]` marker. If either fails, say so and read
the file it names in full before going on.

## Walk

Four steps, each in `references/`. Consume the digest's figures; never
recompute them.

1. `session-orientation.md` — what changed since the last `session-end:`
   commit, and the scoped insight-staleness check.
2. `domain-velocity.md` — what the trend and stall lines mean.
3. `evaluate-triggers.md` — the triggers the floor could not evaluate.
4. `surface-attention.md` — order what the steps found; the digest's cues,
   let-go list and seat line are inputs.

## The question owed

When the digest opens with *QUESTION FOR THE OPERATOR*, ask it this session:
after their first request is answered, through the harness's own choice prompt
(plain chat where there is none), with its four options. Record the answer
with the command the line gives, in their words. Never answer it yourself, and
change nothing it suggests before they rule. A yes is made in this session,
through the normal commit gates.

## Let go

Read each item on the digest's *Let go?* list against the record, then ask
the operator once, through the harness's own choice prompt: "these were found
finished — OK to let them go?", naming each with its reason. A yes closes with
`mdllm reckon . --close --apply`; a no or not-yet is a hold,
`mdllm reckon . --keep <id> --reason "<their words>"`.

## Report

Tell the operator where things stand in plain words, leading with what
matters. If they opened with a request, answer it first; the walk is
background to it.
