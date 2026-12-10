---
id: archive-into-git
type: plan
status: completed
version: 1.6
created: 2026-12-10
priority: high
tags: [metabolism, archive, lifecycle, outflow, floor, git]
linked_things:
  - id: archive-into-git-evidence-2026-12-10
    relation: derived-from
    notes: "The five read-only investigations this plan builds from; every number below is from there."
  - id: a-record-that-only-accumulates-has-no-metabolism
    relation: implements
    notes: "Builds the expulsion half the insight names as missing."
  - id: thing-lifecycle-specification
    relation: references
    notes: "The deferred stub design this plan does not use: here the file leaves the tree and git holds it."
  - id: conformance-roadmap
    relation: references
    notes: "Phase 3's unruled 'retired by disuse' is the rule ruled here; recall by association is ruled out."
---

# Archive Into Git

## Why this exists

Every outflow the framework has built changes a status or a date; none
removes a file. In its whole history no thing file has been archived. The
live corpus is 78% finished records, cues are a third of its bytes, and
since September about half of all file touches in a commit are index or
cue files. Git already holds every version, so the working tree need only
hold what is live (`archive-into-git-evidence-2026-12-10`).

## The operator's rulings (2026-12-10)

1. **Archiving is automatic.** No per-item yes.
2. **What leaves:** a thing that is finished (terminal by its type's
   vocabulary) and that no live (non-terminal) thing references. In-force
   terminal records that live work cites — most made decisions — stay,
   because they are cited. Root specifications are out of scope: `things/`
   only.
3. **A link does not bring a record back.** History is read from git. A
   record returns only when something genuinely relies on it being live,
   and that is a deliberate restore, not an automatic one.

## The design

- **One archive commit** removes the files, labelled `archive:` (already a
  commit type in `git-workflow.md`), and in the same staged change adds one
  row per thing to an archive register: id, last path, last status,
  `archived_from` (the last commit that held the file, from `git rev-parse
  HEAD`, never typed). The register is staged because the pre-commit check
  cannot see the commit message.
- **The floor reads the register.** A reference to an archived id is Info,
  not an Error. Every row is checked: absent now, present at its pin (the
  commit-pin registry already degrades to a Warning in a shallow clone). An
  unknown id that is not in the register stays an Error.
- **Archived reads as finished at its last status** for triggers, cascade
  (unblocking) and the reckoning.
- **Guards against silence:** only terminal things can be archived;
  archiving counts as a disposal in the reckoning's rates; the session-start
  digest names how many things were archived since its baseline.
- **Automatic means the close.** The reckoning's mechanical band
  (`reckon --close --apply`) archives what matches, the way it already
  applies promotions. `mdllm archive .` lists candidates; `--apply` does it;
  `--restore <id>` brings one back from its pin and removes its row.

## Phases

- [x] **0. The walk prunes private and worktree folders.** Path walks skip
      `domain/` and `.claude/worktrees/` (`repository_view.py`
      `_WALK_PRUNE`); worktree-view coherence ~45 s → ~6 s.
- [x] **1. Register and floor.** The register, validate resolving archived
      ids, row checks, triggers/cascade/reckon/watch/vault-map reading
      archived as terminal-at-last-status.
- [x] **2. `mdllm archive`.** List, `--apply`, `--restore`; refuses non-terminal
      and live-referenced things.
- [x] **3. Guards and the close.** Disposal counted, digest line, the close's
      mechanical band archives.
- [x] **4. Specs say it.** `thing.md` (the tombstone sentence),
      `belief-revision.md` (resolved conflicts), `git-workflow.md`,
      `session-memory.md` (the reckoning), `thing-lifecycle.md` marked as
      superseded by this mechanism; kernel and docs regenerated.
- [x] **5. First pass.** 940bf65 (2026-12-10): 415 things archived — 352 cues, 25 decisions, 15 plans, 13 insights, 4 retrospectives, 3 workflow-runs, 2 conflicts, 1 ticket; 127 held by live references. things/ went from 682 to 279 files. Left over: the advisory "is deleted — route its inbound" still fires once per registered archive (415 lines on this commit); it should recognise a register row.

## Next, not in this plan

Narrowing cue intake (ruled 2026-10-20, half built). Archiving clears the
paperwork; narrowing stops it refilling at ~50 cues a week.
