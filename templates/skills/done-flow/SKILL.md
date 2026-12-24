---
name: done-flow
description: >-
  Run a piece of work to a guarded finish line: draft a done file (what done
  looks like plus a runnable test), get the person's yes to that test, build,
  and prove it by running the test. Use when someone wants work run with an
  agreed test of done, says "done file" or "run this as a done flow", or wants a
  big multi-part piece planned and agreed in one go. The agent may also choose
  it, saying so, when the work runs past one sitting, splits into parts, or
  needs a finish line that cannot quietly move. Optional: the person can
  decline it. Not for quick tasks that finish in one sitting.
id: done-flow
type: skill
status: draft
version: 0.1
created: 2026-12-16
---

# Done flow

A done file holds one finite piece of work: a test the person agrees before the
work starts, and the agent can no longer edit. Full spec: `thing.md` → Done
Files.

## Steps

1. **Draft the done file.** One thing with four sections (Done looks like, Test
   of done, Plan, Fold-ins) and a `test_of_done` block: `command` (one runnable
   command, exit 0 = done) and `guards` (the files the command reads).
2. **Show the person** a few lines of what done looks like, and the test. Wait
   for their yes in chat.
3. **Record the yes:** `mdllm done agree --by <them>`. For a parent with child
   done files, run it first with `--dry-run`, show the tree, then agree: one
   yes agrees the graph.
4. **Build.** Tick the Plan as you go. Work found on the way that reaching done
   needs goes in Fold-ins; anything else gets its own done file.
5. **Prove it:** `mdllm done run`. It records the result of the agreed test only.
6. **If the test cannot pass honestly,** do not edit it: `mdllm done flag`, and
   say why.
7. **Close** with a terminal status and `closed_as: finished` or
   `handed-over`.
8. **Split big work** into child done files, each with its own test, listed in
   the parent's `dependencies`. The parent cannot close before its parts.

Record the skill: `skills_used: [done-flow]` on the done file.
