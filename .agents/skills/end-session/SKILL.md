---
name: end-session
description: >-
  End a session: keep its insights, close the reckoning, make the rich
  session-end commit, report unpushed work. Use when the operator says to end
  or wrap up the session, or types /end-session.
id: end-session
type: skill
status: draft
version: 1.0
created: 2026-12-17
---

# End session

Run only because the operator chose to end here. `mdllm` below means the
launch route the workspace's AGENTS.md names. The full reasoning is
`references/session-end-continuity.md`; the spec is `session-memory.md`.

1. **Insights.** Reconstruct the logical session from the surviving dialogue
   and its commit range (compaction is not a boundary). Record what is worth
   keeping as `type: insight` things. Not every session earns one.
2. **Close the reckoning.** Run `mdllm reckon . --close --apply`. Decide the
   settled items by citing the record. Put the residue (at most four) to the
   operator in one native choice prompt, with *not now* as an option. A hold
   is `mdllm reckon . --keep <id> --reason "…"`. Walk any cue the commit gate
   raised, or leave it open. The gate refuses the `session-end:` commit until
   the close is met (`session-memory.md` → The Reckoning). An unattended run
   applies the mechanical band and drafts the rest; it never answers.
3. **Contradictions.** Record each one this session introduced as a
   `type: conflict` thing (`belief-revision.md`).
4. **Open loops.** Create or update a plan or work thing for new forward
   intent; move resolved ones to a terminal status.
5. **Commit** with a rich `session-end:` message. The commit is the backward
   record.
6. **Report publication debt:** `mdllm estate-sync . --status`. Under literal
   `git.autopush: true`, `ahead +n` is an anomaly to route. Otherwise it is
   debt awaiting a push the human authorises. Never force a rejected push or
   infer authority from silence (`git-workflow.md` → The Outbound Rules).

If nothing in the session is worth harvesting, say so and still do step 6.
