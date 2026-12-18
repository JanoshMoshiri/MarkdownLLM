---
id: a-check-run-where-it-cannot-see-mints-a-false-finding
type: insight
status: active
version: 1.1
created: 2026-08-08
session: 2026-08-08
source: agent
confidence: high
origin: synthesised
tags: [floor, degraded-environment, null-result, imports, false-negative]
linked_things:
  - id: cowork-integrity-estate-sweep
    relation: informs
    notes: "Phase 2 held the lived instance: a conflict recorded 0/101 imports pinned from a single-repo container; the full-estate re-run read 77/101 with the control working. The record was corrected by amendment the same day."
  - id: mechanical-coherence-checks-backlog
    relation: informs
    notes: "The backlog's null-result primitive is this insight's mechanical half — does the tool distinguish nothing-found from could-not-look? The INCOMPLETE-bucket conflation item is the imports-check instance."
  - id: claude-code-cloud-first-session-2026-09-24
    relation: references
    notes: "The second lived instance, by a second mechanism: a shallow clone. Its mechanical half landed the same week as clone_depth."
disposition: keep-active
disposition_reason: "Promotion is weighed at the retrospective, owed since 2026-10-17 and offered 2026-12-18; not decided at an orient-only close"
settles_when: 2027-01-08
---

# A check run where it cannot see mints a false finding

A documented check that is never run leaves the same evidence as no check —
the estate already knew that. This is the sharper corollary the breach
produced: **a check run in an environment where it cannot see is worse than
no check**, because it emits output, and output gets read as a finding.

The lived instance: the regulated deployment's QMS domain ran
`imports-check` from a session container holding only its own repo. The
tool answered honestly — `COVERAGE: 0/101`, everything bucketed
could-not-check — but the session's prose turned the bucket into a
positive claim ("none of the 101 carries the reference triple") and raised
a conflict on it. Re-run from the full estate the same day: 77/101 pinned,
75 fresh, the control demonstrably working. The false finding was minted
at the boundary between an honest tool and a reader who did not ask *what
could this run see from here?*

The general rule: absence-shaped output (0 stale, 0 found, empty list) is
only a finding when the run could have found things. Every consumer of a
floor report owes the environment question before the content question —
and tool-side, every command whose result can be empty should say whether
it looked and could not, or looked and found nothing (the null-result
primitive). The mechanical residue of this insight lives in the coherence
backlog; this thing carries the reading discipline no tool can.

**The second instance names a sharper form (2026-09-24).** A Claude Code cloud
container cloned the framework root at depth 50 of 938 commits. This time the
tool was *not* honest: git answered every pin lookup "no such commit", so
`validate` minted 148 Errors, and the stall detector — whose failure is
silence — went quiet, hiding eleven stalls. The first instance was a run that
could not see *sideways* (sibling repos); this one could not see *backwards*
(its own history), and the environment question had no tool to ask it. So the
rule gains a clause: **the environment question includes "is my view of this
repository complete?" — not only "can I reach it?"** A check that reads
history owes the depth of that history before its answer. The floor now asks
it once (`clone_depth`), repairs it where the remote is reachable
(estate-sync), and otherwise downgrades history-dependent findings to
could-not-look.
