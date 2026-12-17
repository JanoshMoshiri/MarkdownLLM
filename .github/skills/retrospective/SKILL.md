---
name: retrospective
description: >-
  Write the periodic retrospective and run the scans it binds (conflicts,
  coherence, reconciliation, insight triage). Use when the operator asks for a
  retrospective or types /retrospective, or the retrospective chase fired.
id: retrospective
type: skill
status: draft
version: 1.0
created: 2026-12-17
---

# Retrospective

Write a `type: retrospective` thing, then run the scans
`retrospective.md` → Reflexive Scans At Retrospective binds to it. That spec
owns each scan; this skill is the order. `mdllm` below means the launch route
the workspace's AGENTS.md names.

0. **If the chase fired** and `things/` has not moved since the last
   retrospective's `period_end`, re-date the chase and stop. Otherwise run the
   mechanical scans (3, 4, the orphan findings, the holds for 7) and offer the
   rest as the session's first item. An unattended run writes the
   retrospective as `status: draft`, files the cues and rulings to the seat,
   and never answers a cue.
1. **Conflict scan** — `references/detect-conflicts.md` (scan mode).
2. **Triage every open conflict** — rule it, link it from the work that will
   resolve it, or hold it with a `disposition_reason`.
3. **Schema coherence** — `references/review-schema-coherence.md`.
4. **Index rebuild** — `mdllm index . rebuild`.
5. **Reconciliation pass** — `change-reconciliation.md` → Retrospective
   Reconciliation, over the period's `git log`.
6. **Insight triage** — `mdllm reckon` and `mdllm reckon --composition`;
   promote, dismiss, consolidate or hold each.
7. **Conditions-met pass** — the holds `mdllm reckon` lists as due; rule on
   each, or re-date with `--keep`.
8. **Skill coherence** — `references/review-skill-coherence.md`; a
   disposition per skill, landing promotions where `session-memory.md` →
   Where A Promotion Lands puts them.
9. **Arm the next chase** — a `type: time` trigger thirty days after the new
   `period_end` (`templates/retrospective.md.template` in the framework), and
   remove or re-date the trigger on the retrospective this one succeeds.

Commit the retrospective, the conflicts and their rulings, the reconciled
things and the skill edits.
