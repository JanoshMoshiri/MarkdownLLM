---
id: framework-retrospective-2026-12
type: retrospective
status: draft
version: 0.1
created: 2026-12-25
period_start: 2026-10-17
period_end: 2026-12-25
domain: markdownllm-framework
tags: [retrospective, learning-loop, predictions-first, archive-into-git, skills-as-skills, done-files, git-gate, subtraction]
triggers:
  - type: time
    condition: "2027-01-24 reached"
    action: "Retrospective chase (thirty days from period_end 2026-12-25; retrospective-cadence-is-a-dated-chase-2026-09-13). Armed by this draft. If things/ moved since 2026-12-25: run the mechanical scans, offer the ritual as the session's first item, or, unattended, draft it and file the rulings to the seat. If nothing moved: re-date. If this draft is never completed, the attended session that completes or replaces it decides whether this chase stands."
linked_things:
  - id: framework-retrospective-2026-10
    relation: references
    notes: "Prior retrospective. Its five open questions are answered below: two answered, one ruled, one dropped, one changed shape. Its chase (2026-12-22) fired on a terminal carrier; this draft does not touch it and proposes it be disarmed when this one is completed."
  - id: the-learning-loop
    relation: references
    notes: "The period's last arc and its stated purpose: a correction climbs to words, a check, a structure. All seven steps unticked at the period's end; its one timed prediction not met."
  - id: autonomous-engineering-environment
    relation: references
    notes: "The scope widened in the period's last week; its layout is not yet agreed by the operator."
  - id: evidence-and-eval-backlog
    relation: references
    notes: "High priority, in progress, untouched since 2026-11-13. The eval programme ran its first clean baseline under it and the prediction failed."
  - id: run-eval-cycle-0-polar-baseline-2026-10
    relation: references
    notes: "Five clean trials after three voided; the 90-97% band held in one trial of five. Stage still baseline, three questions waiting."
  - id: eval-cycle
    relation: references
    notes: "The period's one workflow-definition with runs (2 explicit)."
  - id: substrate-floor-development
    relation: references
    notes: "No run since August; the carrier question was ruled 'left' on 2026-10-20. Proposed for subtraction below."
  - id: mechanical-coherence-checks-backlog
    relation: references
    notes: "Stalled: high, in progress, two commits in the period."
  - id: explorer-publication-readiness
    relation: references
    notes: "Stalled: blocked on signing credentials, the operator's."
  - id: cowork-adapter
    relation: references
    notes: "Stalled: paused, one commit in the period (2026-10-20), 3 of 16 boxes."
  - id: codex-cloud-workspace
    relation: references
    notes: "Stalled: paused, 0 of 12 boxes; Gate 1 is a three-option operator choice."
  - id: review-catch-on-the-road
    relation: references
    notes: "Stalled: paused, 17 of 25 boxes; built and smoke-tested, never scored."
  - id: closed-loop-operating-state
    relation: references
    notes: "Its chase fired 2026-12-21. The unattended half has not finished a working run in the period on the record."
  - id: peer-loops
    relation: references
    notes: "Its chase fired 2026-12-19. The proof between the two root clones has not crossed."
  - id: drop-what-was-not-felt-2026-12-03
    relation: references
    notes: "The period's one subtraction ruling; amended the same day to 'consolidate, do not drop'."
  - id: the-operator-rules-on-every-proposal-for-now-2026-12-22
    relation: references
    notes: "The governance this draft follows: it proposes and settles nothing."
  - id: a-uniform-answer-is-a-dead-judgment
    relation: references
    notes: "Promoted at the October retrospective with a prediction; the hold count it predicted would be read rose from 63 to 75 and nothing read it (fd90b3a7)."
---

# Framework Retrospective — December 2026: Built Faster Than Used

**Status: draft.** Written by one agent session at the operator's request, to
be ruled on, not acted on. It settles no insight, closes no plan and changes
no other record. **Period:** 2026-10-17 → 2026-12-25, releases 3.49.0 to
3.62.0: sixteen release commits for fifteen versions in sixty-nine days,
3.61.0 cut twice. **Range:** every count below is over
`2a0657a9..72d2d638` — everything after the October retrospective's own
commit — unless a source is named: 439 commits, 396 not merges. (A first
draft counted `--since=2026-10-17`, which reads the clock's time of day; the
refuter caught it.) **Significant-read base:**
`72d2d638f6dd2336cde883827ed7324504c4c6cd`, asserted with `--assert-head`
before this was written. **How it was read:** five readers took one slice of
the period each (10-17→11-30, 11-30→12-07, 12-07→12-14, 12-14→12-21,
12-21→HEAD) and read every commit message in full, every `--stat`, and the
diffs of specs, skills, plans, decisions, insights and evidence. They read
the `tools/` diffs through commit messages and stats only. Where slices
disagreed, the commit settles it; three such corrections are noted inline.
The draft was then put to an independent refuter (below, *What The Refuter
Changed*).

## What We Were Trying To Do

The October retrospective ended with every step given an actor. This period
asked what the actors cost, and then what the framework is *for*. It did so
in roughly three moves:

- **October and November: narrow the claim, test the loop.**
  - The outward claim was cut back to the record. "Key Innovations" became
    "Design Choices And Their Prior Art" (cc0f5025, 33f2f224).
  - Principle 9 became continuity of work, with efficiency demoted to a
    corollary (9bcf5c61).
  - The eval programme set out to show which surfaces carry the weight
    (52f5309e).
  - The agent-to-agent loop was rebuilt where it was weak: the ring, the
    budget, the note and the message (e346d971).
- **Early December: move the gate and empty the tree.**
  - The commit gate moved from harness hooks into git (bce490be); it blocks
    at the root and reports in the workspaces (4d8da059).
  - A conformance roadmap was cancelled on the ruling "drop what wasn't felt"
    (2018629a).
  - Finished records left the tree into git: 415 in the first pass
    (940bf655).
  - The cue was made only at the commit gate (7c74fa8d).
  - Workspace skills became standard Agent Skills (d0771828).
- **The second half of December: make the framework learn from use.**
  - Done files (3db6cc1d), eight framework skills shipped into every
    workspace (e32630b5), and the learning loop's look-back, proposals and
    kept checks (be2cb4c3, 708c40bf, 8efd7c38).
  - On 24 December, ten streams were started at once with their predictions
    written first (`evidence/parallel-kickoff-2026-12-24.md:21-106`, cb31e3cc).

## 1. What Changed In What It Is For, And In What It Can Do

**What it says it is for** was restated at least seven times in
sixty-nine days. It ended somewhere new.

- **2026-10-18 to 10-21: narrowed to what the record supports.**
  - A model-authored comparison ruled five of seven "innovations" prior art,
    and the section was retitled (cc0f5025, 611ed8e4).
  - The "10 to 10,000" scale claim was dropped, and seventeen reviews were
    labelled model-authored (33f2f224).
- **2026-10-27: the manifesto grew.** It gained "The Accumulation" (992bf04d)
  and "the record as a training harness for its operator" (0e17b526).
- **2026-11-08 to 11-23: continuity is the claim.**
  - Principle 9 was rewritten: continuity of work is the claim and the
    model-tier efficiency claim is a corollary (9bcf5c61, ab99dae4).
  - On 11-23 continuity across surfaces was ruled the purpose, "not a claim
    that a structured record beats a good prompt, and no eval is run to show
    it" (e01169c2). On 12-05 the work-continuity ablation was allowed to go
    ahead, with the no-eval-against-a-good-prompt ruling left untouched
    (cfca68a8).
- **2026-12-02: where enforcement lives.** "The harness is the convenience,
  not the mechanism" (bce490be). The public pages stopped saying a commit is
  refused everywhere (6411cb1f).
- **2026-12-08 to 12-13: the opening reversed some of the October narrowing.**
  - A tagline ("The record that becomes what training is for a model…") was
    added and dropped the same day (7c0c2d0a → 84f6a1d1).
  - The README now opens as "a cross-vendor, cross-platform framework for
    creating expert AI agents" (7e6212cd).
  - The comparison with other memory systems was deleted, along with the
    "parts are old and borrowed" line (593417d8). "Who it isn't" went too,
    including the line that a `CLAUDE.md` and a notes folder is cheaper
    (1de7e53d).
  - These went in commits with short bodies, three days after a review
    wrote that "the honesty of the public face is unusually good"
    (300bbacf). The cold read of 12-24, written after the change, still
    lists an "unusually honest self-description"
    (`reviews/REVIEW-cold-a-2026-12-24-cloud.md:149`). So the drift is in
    what the opening says, not yet in how it reads.
  - A measured scale claim came back: every command ran on 250 to 10,000
    records (2446f33d, 1435bfcc). It is stronger than its table, since at
    10,000 neither validate nor the pre-commit hook was run. GLM was counted
    "tested" on an operator run with no execution record (7342d9e8).
  - The entry file's principle 9 still cites the memory-systems comparison
    (`AGENTS.md`, principle 9), so the two surfaces now disagree on whether
    that comparison is part of the case.
- **2026-12-16 to 12-25: a system that learns from use.**
  - The guardrail claim was reduced to "guidance; it holds only as far as a
    mechanism enforces it" (9c91c44b, now `AGENTS.md:26`).
  - The manifesto withdrew delivery it never had (1dd13400).
  - The vision insight `the-substrate-is-how-a-field-grows-its-own-compiler`
    (73bb0c77) was recorded and `the-learning-loop` implements it. The README
    says "new, and shown once" (291649d9).
  - The plan `autonomous-engineering-environment` widened the scope to
    engineering work run overnight (b7b39ddd → fe50da65). Most of its
    subject is private.

**What it can do** grew more than in any earlier period:

| Area | New | Commits |
|---|---|---|
| Session start | `/orient`; the digest lands whole on the hook channel (2,200 → 9,800 characters); kernel cut from 108 to 81 lines | e6ae01da, d1d94942, cd772cad |
| Commit gate | in git hooks for every hand; `git_gate: report\|block`; cue made only at the gate; release-walk gate | bce490be, 4d8da059, 7c74fa8d, 1dd13400 |
| Records | archive-into-git (`thing-lifecycle.md` deprecated); a made decision stays in force; merge driver for indexes | 940bf655, 9effd6c8, 136d5aeb |
| Loop | stall ring, `/watch`, turn budget, ticket send, doorbell; Codex detached watcher | f258b0eb, 5862d170, d82db7b0, ca29c749, 76590e93, 55c2d57f |
| Skills | standard Agent Skills, `skills migrate\|sync\|used`; eight managed framework skills; `stages[].skill` | d0771828, 71c1dcbe, e32630b5 |
| Work | done files (`done run\|agree\|flag`), the `pre-write` gate | 3db6cc1d, 04796eb8, 7d77f4d9 |
| Learning | `dispatch-jobs --lookback`, `proposals --capture\|--rule\|--tally`, `mdllm checks` | be2cb4c3, 708c40bf, 8efd7c38 |
| Harness | Antigravity adapter; Codex Cloud siblings | 69fc8c1b, 05750ec9 |
| Docs | generated blocks and drift checks D1–D6; `docs/toolbox.md` | 6411cb1f, f5471411, 5467e934, 38e8a50b |
| Other | `mdllm vault-map`; `mdllm board` and `/board` | 9f0cc58c, 1fba932a |
| Evals | trial containment, void rules, the review-catch road | 0f403e54, 9acab7dd, 4e24e496, 4141bedc |

## 2. What The Predictions And Experiments Showed — Failed First

**Refuted or not met:**

- **The eval baseline missed its band.** The prediction, written before any
  run (99327652), was 90–97% per trial. The five clean trials scored
  72.5–97.7%, pooled 1128/1325 (85.1%), with one trial in the band. The
  named mechanism, under-walking, "largely did not hold": the misses were
  wrong recalculation on records the agent had reached (bc8b98cc). Getting
  there took three voided trials first (3ca43dab, cb216202, da565663). The
  framework arm also turned out to depend on a builtin CLI plugin to see
  `AGENTS.md` at all (4e24e496).
- **The October runs were mostly void.** Of 53 result files, 38 died at
  launch and 11 were excluded, leaving 4 clean. Every bare trial was void,
  and the runner had scored void trials as failures. The files sat
  uncommitted for fifteen days (6af9b4c6). No opus or bare trial of the hard
  fixture exists.
- **Narrowing the cue walks: refuted twice.** No rule over 438 answered cues
  dropped 40% of walks and kept 95% of the ones that changed something.
  Nothing is narrowed (`parallel-kickoff-2026-12-24.md:63-66, 117,
  135-142`).
- **"Five rules give half the yeses": refuted.** The top five gave about 27%
  (`:76, :119`).
- **"Under a quarter of promoted lessons can be held by a check": refuted.**
  It was 14 of 45, 31% (`:98-100, :124`).
- **The learning loop's "an edit at the root costs under 3 s": not met.**
  The first reading was about 5 s (`things/plans/the-learning-loop.md:418`).
  This is the plan's own prediction; the 24 December build of the same
  target is in *held in part* below.
- **The October promotion's prediction was never read.** The hold count it
  predicted would be read rose from 63 to 75 and nothing read it (fd90b3a7).
- **The review-catch programme measured nothing.** Its predictions were
  written first: a 15–40% catch rate, with the vendors within 10 points
  (888eb7b3). Pass 1 cost $33.25 for 32 reviews and was never scored
  (589e5b8f). The road was rebuilt with only smoke tests (4141bedc), and the
  programme was paused (e01169c2).
- **Never run at all:**
  - the read-set prediction (0f403e54);
  - the digest-versus-schema ablation (9bcf5c61);
  - the cold-test A/B/C design (7424e722);
  - the cycle-1 prediction (1148966d).
- **The unattended half never closed a working run on the record.** Every
  working dispatch run from 11-06 to 12-20 died before its closing line
  (b57fb26b's survey; the fix in 0e31b818 is proved only in a scratch
  clone). The look-back has run only on throwaway clones (646985dc,
  0726b494). Its trial found 0 of 159 items wrong and said its verdicts
  leaned on commit subjects. Its first live commit failed on index drift.

**Held only in part:**

- **Words or a check.** No rule: 10 of 10 runs made the mistake. Words, a
  check, or both: 0 of 30 (`:115`). By the refutation condition written
  beforehand, this is "the check saves words and nothing else" (`:52-54,
  :126-133`). The refusal-teaches half was never tested, because no agent
  was refused.
- **Faster checks (24 December).** 5.7 s to 3.0 s on a quiet machine,
  about 4.6 s on a busy one. The build lost a finding on a junction before
  its repair (`parallel-kickoff:123, 162-163`).
- **A smaller entry file.** The cut was 40% shorter. Counted by answer, 4 of
  48 were worse, exactly at the predicted one in twelve. Counted by
  question, the cut was worse on 3 of 12. Four readers a version cannot call
  that (`:118, :144-148`). The branch is not in this clone.

**Held:**

- **The cold read.** The parts were read correctly and the whole was taken
  for agent memory (`:116`). It found two new defects, both unfixed at HEAD
  (`evidence/second-round-2026-12-25.md`).
- **Where the day waited.** On 24 December the sessions spent 136–150
  session-hours waiting for the operator against 34 working; 78% of the
  waiting was not for a judgement (`:120, :156-159`).
- **Skills by description.** Claude Code, Codex and Copilot CLI each found
  a skill by its description in skills-as-skills Phase 0 (5a256cec). That
  was apparently one run per cell, and the Phase 4 re-run's control no
  longer isolated discovery (445db21b).
- **Smaller results:**
  - the clock-shift audit passed at five offsets (9035effa);
  - each docs check failed 100% before its build (f5126226, 176e595d,
    8d798316);
  - the cue replay kept 53% against a predicted 56% (2a1925c5), though it
    dropped 16 of 101 past inflection verdicts. The 3.54.0 notes word this
    as "every known real catch but one" (7c74fa8d), and that wording
    overstates it.

**Releases.** "About six in fourteen" releases since 17 October failed
their public tests after publishing, 3.62.0 among them
(`parallel-kickoff:85-87`; c1cc9daf). That is the source's count; the range
holds fifteen versions. Further cases:

- Windows CI was red from 3.49.0 over a line-ending attribute (dced262c).
- CI went red on 11-29 because a dated test fixture aged past the
  reckoning's 120-day rule (9a0a9585).
- 3.51.0 shipped with a red test because the suite was not rerun (c502b0c5).
- A seal called the suite green while one test failed (4de3c685, corrected
  in 341e3b97).

The release gate built on 24 December has not yet been tried against the
real server (`:121`).

**The method held.** Of the eight predictions written beforehand on 24
December, three failed outright and two held only in part (`:169-171`).
Every build attack found something real (`:161-167`). Writing the
predictions first is the period's clearest gain in method, and the record
keeps the failures as written.

## 3. What Was Used And What Was Not

Counts are from the commits (`git log --since=2026-10-17`) unless a source
is named.

| Mechanism | Built or changed | Used in the period |
|---|---|---|
| Commit gate, cue walks | moved to git, narrowed | **265** cue files added (`--diff-filter=A -- things/cues`); 0 open and 0 unraised at HEAD (`mdllm cues .`). Before 12-12, 20–31% of walks changed something; after, 45 of 82 (`parallel-kickoff:135-137`) |
| Derived indexes | merge driver added | **239 of 396** non-merge commits touch `things/_index/`. An earlier review counted 1,246 index and cue file touches against 385 for tool code (300bbacf). A walked commit needs a second rebuild-and-commit pass (cb5a43f6) |
| Archive | built | 3 runs (940bf655: 415; f81c8ee6: 55; 908bab26). The first pass took 22 decisions still in force, restored next day (9effd6c8) |
| Session end | `end-session` skill shipped 12-17 | **5** `session-end:` commits (47e16fcb, e346d971, ef7215d2, f21d06dd, cb5a43f6). None since 12-18, across 105 commits |
| Reckoning close | `reckon --close` | 7 commit bodies record a close. One close resolved an open conflict mechanically, though the conflict's text reserves it for an operator ruling (e346d971) |
| Skills named | `Skill:` line, `skills_used` (71c1dcbe) | **1** `Skill:` line in the period, `Skill: retrospective (historical comparison only)` (9c17d4e9); `skills_used: [orient]` on 5 records (3 under `things/`, 2 in `evidence/`), and every one draws a validate Warning at the root: "not a skill in this workspace (`skills/orient/SKILL.md`)", because the framework skills live in `templates/skills/`. No other skill is named anywhere. `board` was run once by its own plan's proof (e6e5d3ff). The done-file commands ran for one plan |
| Done files | `done run/agree/flag/cost`, `pre-write` gate | At the root, 2 things carry `test_of_done`; 2 run logs, both one plan (`evidence/done-runs/antigravity-adapter/`). The first done file closed with its test never agreed, on the operator's word that done files had run to completion in workspaces (b529caaf). `done flag` and `done cost` unused |
| Tickets | `ticket send`, doorbell | 1 ticket at the root, 6 touches. The two-clone proof never crossed (`peer-loops`) |
| Workflow runs | `eval-cycle` defined | 2 explicit runs, both `eval-cycle`. `substrate-floor-development`: 0 in the period, 2 completed in August. `ad-hoc-message-loop`: no run record, but it is the definition the ticket watch is armed with (`standing-watch.md:494-499`), edited 12-17 (d082dee0). Emergent: none |
| Conflicts | — | 1 created, 0 open now |
| Insights and decisions | — | 21 insights added, 10 promoted, 1 dismissed (status lines in the diffs); 43 decisions added |
| Retrospectives | look-back built, draft-aware cadence | **0** until this draft. The chase was re-dated twice and offered, not run (f21d06dd, d7b49fd8) |
| Release gate | built 12-17 | 2 releases walked, no inflection verdict either time, but each walk corrected a stale public page: the README and quick-setup's "not yet tested" for Gemini (5b0a4038), and the glossary's insight line (291649d9). 3.62.0 still failed CI after release (c1cc9daf) |
| Learning loop | look-back, proposals, `checks` | On throwaway clones and stand-ins only. One climb in a downstream workspace deleted 144 words and broke older clones briefly (fcaee4f0) |

**What cost words or time and changed nothing visible:**

- **Index churn.** 60% of non-merge commits carry generated index diffs
  (`things/_index/`). Tools read them (`indexes.py`, `dispatch_jobs.py`),
  but no person reviews them, and the hand-back of this very record leaves
  them out because they are rebuilt on arrival.
- **The 36-cue backlog sweep of 12-07** (674ebd6f). It produced thirty
  not-inflection verdicts, was archived on 12-10, and the sweep itself was
  retired on 12-13 (a1de4aee).
- **The conformance roadmap.** Eight versions in ten days, then eleven more
  commits (+836/−541), then cancelled (2018629a). Its push grant lasted two
  days (5a3618cb → 2018629a). One check written for it was never approved
  and was deleted (1a7d24b1).
- **The 438-cue replay** concluded "nothing is narrowed" (`parallel-kickoff:
  117`). That was a real result, but it cost two readers. *(The release
  walks are not on this list: the refuter showed each corrected a page.)*
- **Release bookkeeping.**
  - 16 release commits, each followed by install-pin commits; 3.61.0 was
    re-cut before publication (21d0488d).
  - 3.51.0 was cut only so workspaces would see a version change (56699dfc).
- **The learning-loop research.** About 2M tokens (a698563f, fd90b3a7),
  followed by the operator cutting its ten phases (950e14e8).

## 4. Where Work Stalled, And What It Waited For

The digest names six high-priority plans past the 21-day line. Read against
their own commits, each waits on something other than effort.

| Plan | Status | Period commits | Waits on |
|---|---|---|---|
| `cowork-adapter` | paused, 3/16 | 1 (379f4970, 10-20) | nothing named since its pause; 66 days untouched |
| `evidence-and-eval-backlog` | in progress | 4, last 1148966d (authored 11-13, committed 12-01) | the cycle-0 run's three operator questions (bc8b98cc). The backlog's own file stopped moving while its run moved |
| `mechanical-coherence-checks-backlog` | in progress, no boxes | 2, one a cross-tick (763b1341) | no actor. The October item "estate-sync names the credential case" landed elsewhere (fb503245) without this plan recording it |
| `explorer-publication-readiness` | blocked, 15/32 | 3, one a fold (7326abc3) | Windows and Mac signing, the operator's |
| `codex-cloud-workspace` | paused, 0/12 | 2, one a fold (c4c75334) | Gate 1, a three-option operator choice |
| `review-catch-on-the-road` | paused, 17/25 | 4 | the 11-23 ruling that the programme is "no longer pursued" (e01169c2). Paused is kinder than the record |

Two more have fired chases. `closed-loop-operating-state` (12-21) waits on
the unattended sign-in route, the operator's ruling since 10-27, with 22
sign-in failures, all OAuth expiry (646985dc). `peer-loops` (12-19) waits on
a crossing between the two root clones, with "not now" from the operator
(e346d971).

**The pattern.** Of the eight, six wait on one person: a ruling, a
credential, or a choice among options already written. The other two,
`cowork-adapter` and `mechanical-coherence-checks-backlog`, wait on nothing
named, and have no actor. That matches the waiting measurement
(`parallel-kickoff:156-159`): on 24 December waiting for the operator was
the largest cause, though it held up only "about 8 hours of following
work". `in-progress` is still the
status of record for work nobody is doing. The October retrospective said
so (`framework-retrospective-2026-10.md:384-386`), and the 10-20 close
paused eleven plans (379f4970). It held for about six weeks.

## 5. The October Retrospective's Open Questions

| Question (2026-10 §Open Questions) | Now |
|---|---|
| Should `plan` carry `substrate-floor-development`? | **Answered: no.** Ruled "left" on 2026-10-20 (cb192bf7, ruling 3). The definition has not been touched since August; its two runs (`run-floor-sprint-2-2026-08`, `run-operating-model-seams-2026-08`) both completed in August, none since. Proposed for subtraction below |
| Is the cue exhaust felt? | **Answered: yes, and acted on.** archive-into-git replaced `thing-lifecycle.md` (940bf655: 352 answered cues out); the cue is made only at the gate (7c74fa8d). The residue is the index churn (§3) and the walk length, whose test is set for 2027-01-15 (`second-round-2026-12-25.md`) |
| Verify `review-external-conflict-lifecycle-2026-09-08` | **Answered.** Verified 2026-10-18 in its own commit (52bca5bb; `reviews/REVIEW-external-conflict-lifecycle-2026-09-08.md:9-10`). Three slice readers reported it unverified because they looked only in their own weeks; the commit settles it |
| The estate retrospective fires tomorrow | **No longer worth asking.** Its chase was disarmed on 2026-10-20 after a fourth re-date; the per-workspace half is `mdllm reckon`'s (cb192bf7, ruling 1). It never ran in the period. The fortnightly look-back is meant to fill the role and has not run on schedule. Whether it ran in the estate's own vantage workspace cannot be read from this public repository |
| Declare this clone's seat | **Changed shape.** Seats were named and used as authors: `workspace-1`/`workspace-2` (0f403e54, ee5940dc), renamed `substrate`/`substrate-workspace-2` (7d5301b4). 333 of 439 commits carry `substrate`. The declaration is clone-local config, so a fresh clone, this one included, reports "Seat: undeclared" at session start. The question is now whether a fresh clone should learn its seat from the record |

October's *What Should Change* items, for the record:

- **Landed:**
  - 2: `the-reckoning` Phase 4 (e5de9fa4). The one-field-set hold is
    visible in the registry: `disposition` 73 = `disposition_reason` 73,
    against 60/61 in October.
  - 3: the stall statuses, at the 10-20 close (379f4970).
  - 5: estate-sync explains "not found" (fb503245).
- **Not landed:**
  - 6: the adapter-doctrine sentence in `orchestration.md` (no match for
    "the tick is dumb" or "the schedule is things").
  - 7: the seat's entry-file line (`AGENTS.md` has none).

## Reflexive Scans — The Record

**Scan 1 — conflict scan.** Scoped to the period's delta and the
composition pairs, as `detect-conflicts` allows where the carrier has walked
the period (`mdllm cues .`: none open, none unraised). The scoping rests on
a caveat: before 12-02 the gate lived only in harness hooks (bce490be), and
a fresh clone runs without it until `install-hook`. This clone did, at
session start ("Floor: NOT INSTALLED"). So "the carrier walked the period"
is true for the commits that met a hook, and unknowable for the rest.

- **Thing against thing: no contradictions found.** No new `type: conflict`
  is proposed.
- **Surface against surface: one tension.** The README opening (593417d8,
  1de7e53d) dropped the memory-systems comparison and the cheaper
  alternative that the entry file's principle 9 and `docs/limitations.md`
  still lean on. It is a claim drift, not two records contradicting.
- **Proposal:** confirm the tension as a conflict, or walk it as a
  restatement at the next docs change.

**Triage — the open set.** Zero open conflicts.

- `the-gate-reads-presence-the-spec-promises-the-walk` was resolved by a
  close's mechanical step (e346d971), while its own body reserved the ruling
  for the operator.
- **Proposed:** the operator confirms that resolution, or re-opens it.

**Scan 2 — schema coherence.** Registry read at 346 things, 47 fields
(script over `things/**/*.md`).

- **October's overlap is closed:** `disposition` 73, `disposition_reason` 73.
- **New this period:** `skills_used` (3), `test_of_done` (2), `closed_as`
  (1), `definition_commit` (3).
- **Two fields the tool writes are undeclared at the root.** `test_of_done` (2) and `closed_as` (1) each draw "not in CORE_FIELDS or declared `known_fields`" (`mdllm validate .`). Also, `done-first-working-model` lacks the `closed_as` its own rule asks for. Proposed: declare both in `_schema.yaml`. That is a schema change, so it waits for a ruling.
- **One near-overlap, not merged:** `completed` (6, plan and workflow-run)
  beside `closed_as` (1, plan). One is a date, the other the kind of close.
  The value spaces differ, so there is no loss to report and no
  normalisation is owed.
- **Overlaps: none found.**

**Scan 3 — index rebuild.** Not run, to change no other record. `mdllm
index . check` is reported at the end. The rebuild belongs to the commit
that completes this retrospective.

**Scan 4 — change-driven reconciliation.** `mdllm cues .`: no cue open, and
no reasoned-from thing modified without a cue. As scan 1 says, commits from
clones without the hook are not listed for this scan. The only list is the
judgement of looking back. Three such cases are on record:

- **Report-only that was not.** The report-only rollout ruled 12-02 was
  never in force (4d8da059).
- **A body that describes what it does not contain.** A compound command
  was refused and left files unstaged, so the next commit's body describes
  edits it does not hold (8373b462 → d7e6b8d8).
- **Commits on unpublished ids.** Re-pinned cues cite a commit that never
  reached origin (decf609c, d9a3655a).
- **A leak through the public boundary.** The operator's machine username
  sat in 26 published files until a scrub (af2e160a). The scrub fixed them
  going forward; history keeps the strings. No gate looks for this class.

None needs a cue now. All three show the gate as one net, not the only one.

**Scan 5 — insight triage, proposed only.** `mdllm reckon .`: 75 settled
items, 1 mechanical (28 finished cues to archive), 0 residue. In the
settled band, 23 insights are "cited and never promoted" (121–136 days), 5
are "nothing live cites it", and the rest are holds to re-read (scan 6).
`--composition`: 38 pairs, of which the strongest is the same sibling pair
judged in September and October. No merge is proposed. The dispositions
below are proposals for the operator; none is applied.

- **Dismiss**: the reckon band "dismiss or consolidate — nothing live cites
  it":
  - `a-declaration-is-inert-until-its-mechanism-is-current`
  - `a-test-anchored-in-source-text-fails-loudly-on-drift-and-silently-on-ambiguity`
  - `an-explanation-committed-to-a-specification-outlives-the-doubt-that-made-it`
  - `an-owed-act-is-not-a-false-fact`
  - `nested-isolation-is-declared-upward-and-silent-downward`
- **Promote**: holds (`keep-active`) whose stated condition this period's
  events met. They are scan 6's reading, listed here because the result is
  a promotion:
  - `portability-claims-need-execution-tests` → `interface.md`, which
    already states the execution-evidence rule (`interface.md:62, 96,
    114`), and the README compatibility rows now say "registration is not a
    compatibility claim" (38e8a50b).
  - `agents-md-discovery-is-harness-dependent` → `interface.md`. The eval
    found the framework arm sees `AGENTS.md` only through a builtin plugin
    (4e24e496), a second instance.
  - `a-check-that-always-fires-teaches-the-operator-to-ignore-it`, look-again
    11-16, passed → `change-reconciliation.md`. The cue replay measured the
    calibration (`parallel-kickoff:135-137`), and the narrowing it argued
    for was built (7c74fa8d).
  - `fixture-fixes-correct-bugs-not-difficulty` → `evals/README.md`. The
    baseline fixed fixture bugs, not difficulty (e87cb1c1: the CRLF fixture
    hash).
- **Dispose (promote or dismiss), the plan it waited on has closed:**
  - `srp-extraction-is-tier-promotion`, which waited on
    `floor-structure-residue`, completed 2026-12-03 (6b3ec02b).
- **Re-date**, condition unmet:
  - `boundary-respect-was-interpretation-not-enforcement`: no
    framework-versus-bare A/B ran.
  - `cross-domain-handoff-is-built-inbound-only`
  - `live-agent-handoff-is-for-new-output-not-known-implementation`
  - `hook-compliance-correlates-with-scope-not-awareness`
  - `felt-deployment-lands-in-undisclosable-work`
  - `structure-decides-figures-scale-decides-convention` and
    `withholding-is-not-isolation`: their look-again was "the polar-station
    run". It ran, but as a baseline with no bare arm, so the condition is
    not met.
- **The 23 "cited and never promoted" items, 121–136 days old.** None of
  the proposals above is among them. They are not October's population:
  October read five such items, aged 122–124 days, and disposed of them
  (`framework-retrospective-2026-10.md:284`, f83e82d4). These 23 crossed the
  120-day line in December. Not read item by item in this draft; owed at
  completion, and the largest share of the settled band.

**Procedures in disguise.** Not read item by item in this draft; scan 5's
own read is owed at completion.

**Scan 6 — conditions-met.**

- **Holds:** listed with scan 5 above.
- **Work past `settles_when`:**
  - `closed-loop-operating-state` (12-21): the condition, a ruled sign-in
    route and clean tick logs, is not met on the record.
  - `peer-loops` (12-19): the condition, a ticket in the new shape that
    crosses, is not met.
  - Both are proposed for re-date or for cancelling to be put to the
    operator.
- **Fired triggers:** three.
  - October's chase fired on a terminal carrier. It should be disarmed by
    the session that completes this draft, which also confirms the new chase
    above (2027-01-24). Until then it stands.
  - The other two are the plans above.

**Scan 7 — skill coherence.** Enacted practice first: 439 commits, of which
`fix` 45, `plan` 42 (any `plan…` prefix), `merge` 39, `docs` 35, `feat` 18,
`release` 16. The
period's shape, read from the stream: *decide → plan → check (xfail first)
→ build → attack → release → pin*. `fix` comes at one per 1.5 days, and
`session-end` five times in sixty-nine days. Proposed dispositions:

- **`orient`: update.** It is enacted and named in `skills_used` five
  times and in cb5a43f6, but each naming draws a floor Warning at the
  root (scan 2). Either the root's skill lookup should read
  `templates/skills/`, or the convention should say what a root records.
- **`end-session`: confirm-current, enactment lagging.** Shipped 12-17,
  enacted once (cb5a43f6), and no `session-end:` commit in the 105 commits
  since.
- **`retrospective`: update.**
  - Its step numbers disagree with the spec it orders. Step 0 says "run the
    mechanical scans (3, 4, …)" (`templates/skills/retrospective/SKILL.md:23`),
    which in the skill's own numbering are schema coherence and index
    rebuild (`:30-31`). The spec's "(3, 4 …)" means index rebuild and
    reconciliation (`retrospective.md:94`).
  - This is its first full run. It was named once before, for comparison
    only (9c17d4e9). Step 9's "re-date the predecessor's trigger" was set
    aside on this run's instruction, so the skill should also say what a
    draft-only run does with step 9.
- **`board`, `done-flow`: confirm-current.** `board` ran once, through its
  plan's proof (e6e5d3ff). The done-file commands ran for one plan. Neither
  skill is named in any commit.
- **`walk-cue`: confirm-current.** Enacted inside every walked commit and
  never named, because a `Skill:` line is owed only by a commit that changes
  no thing (`kernel.md:50`). So the 1-line count in §3 undercounts use. The
  count measures the convention, not the practice.
- **`refresh`: not applicable at the root.**
- **`mdllm-a2a`: park.** No crossing at the root in the period.
- **`AGENTS.md` authored sections: update.**
  - The seat line October owed is absent.
  - The 40% cut (`parallel-kickoff:144-148`) is evidence for a smaller file
    and not yet a ruling.
- **The workflow definitions, both ways.**
  - (a) Enacted? `eval-cycle` yes (2 runs). `ad-hoc-message-loop` yes, as
    the ticket watch's definition, with no run record.
    `substrate-floor-development` no (last runs August).
  - (b) De facto process? The emergent read says none, as in October. The
    root's process is the commit-stream shape above, and it was ruled not to
    become a carrier (cb192bf7).

## Patterns We Noticed

- **Built faster than used.**
  - Sixteen release commits, and about 8,000 lines inserted under `tools/`
    in the last four days alone, 3,207 of them tests
    (`git diff c97fa9c5^ HEAD --stat -- tools/`).
  - Against that, the use at the root: one done file run to completion, one
    ticket, two workflow runs, and no unattended working run finished on the
    record.
  - The new mechanisms were mostly proved on throwaway clones or stand-ins.
- **Predictions written first earned their keep, and they mostly failed.**
  This is the method working: the eval band, the walk narrowing, the
  five-rules figure and the checkable-lessons figure were each wrong in a
  way only a pre-written number could show. The period before had none.
- **Claims moved by ruling faster than by evidence.**
  - At least seven restatements of purpose.
  - Two reversals on skills in two days (c3c80825 → e32630b5).
  - Done files compulsory, then optional about two hours later (268c349c →
    38a1a0db).
  - Drop, then consolidate, in one day (2018629a → 2eb38478).
  - Each was the operator's word recorded faithfully. The record shows the
    direction set in chat and the evidence arriving after it, the pattern
    October named (`the-felt-symptom-names-one-cause-the-record-ranks-them`).
- **Records corrected their own agents within the day, again.** Examples:
  - "retired" dispatcher that was launching daily (b57fb26b);
  - a "green" suite with a red test (341e3b97);
  - a round trip "not on record" that was (3aced55c);
  - a "report-only" gate that blocked (4d8da059);
  - the holistic review's diagnosis withdrawn (d4947cd0, 0b3d8929);
  - the doorbell review's "left as it is", reversed two days later by
    building it (736d8348 → 76590e93).
  - The record caught each one. The check in each case came from another
    reader, not from the author.
- **Operator acts are typed by the agent.** `done agree` moved from refusing
  in an agent shell to recording a yes from chat (3db6cc1d → 04796eb8), and
  the dispatcher survey lists it as a finding. The period's governance
  decision (708c40bf) leans the same way: the agent proposes, the operator
  rules, and the agent writes the ruling down.

## What Should Change — Proposed Subtractions (At Most Five)

Each is a proposal. With each, what holds the need once it is gone.

1. **Stop committing the derived indexes** (`things/_index/*`).
   - **Why:** 239 of 396 non-merge commits carry them. A walked commit
     needs a second pass (cb5a43f6). A merge driver exists only because
     they are committed (136d5aeb). The hand-back of work from the cloud
     already leaves them out. An earlier review found the same weight
     (300bbacf).
   - **Holds the need:** the tools that read them (`indexes.py`,
     `dispatch_jobs.py`) rebuild them on read or into a cache. The
     coherence check's rebuild-and-diff would no longer be needed, since
     there is nothing committed to drift; the refuter noted that check
     cannot itself be the holder. The cost is a rebuild per read; measure it
     before ruling.
2. **Shorten each walk: leave finished work and dated records off its
   dependant list.** Conditional on the 2027-01-15 test it is already armed
   for.
   - **Why:** the replay saw 29% fewer lines with none of 128 changed lines
     lost since 12-12, but 7 of 151 lost before (`parallel-kickoff:
     138-142`).
   - **Holds the need:** the gate still raises every cue, and the full list
     stays one `mdllm touchpoints` call away.
3. **Retire `substrate-floor-development`.**
   - **Why:** no run since August, the carrier ruled out (cb192bf7), and the
     emergent read finds nothing. (`ad-hoc-message-loop` was in the first
     draft's proposal; the refuter showed the ticket watch is armed with it,
     so it stays.)
   - **Holds the need:** the commit-stream shape (scan 7), and `git show` of
     the archived definition and its two August runs.
4. **Take the "past their exit" insight list off the session-start digest.**
   - **Why:** 72 items are shown at every start. The holds it reads grew
     63 → 75 unread (fd90b3a7). Its October population was disposed of only
     at a ritual (f83e82d4), not at a session start.
   - **Holds the need:** scans 5 and 6 at this ritual, which `mdllm reckon`
     already serves whole. The 60-day cadence check stays beneath it.
5. **Remove the entry-file passages whose content demonstrably lives
   elsewhere.** Conditional on a second, larger reader panel.
   - **Why:** the 40% cut held by answer and not by question
     (`parallel-kickoff:144-148`).
   - **Holds the need:** `kernel.md` at Tier 0 and the specs the routing
     table names. A cut passage is deleted only where its content is shown
     to live there.

**Not proposed for subtraction:** prediction-first records, the independent
attack on every build, and archive-into-git. Each changed an outcome this
period.

## Open Questions Going Forward

- **Retrospective cadence.** Whether the fortnightly look-back's draft
  should count as the retrospective, or only feed it. The spec says it does
  not count (`retrospective.md:96`). This draft is attended-requested and
  the same status.
- **The unattended half.** Until one scheduled working run ends with its
  closing line on the record, the closed loop is a design, and the learning
  loop's steps 3 to 6 rest on it.
- **The public claim.** The README opening and the entry file now describe
  different frameworks. The cold read (`parallel-kickoff:116`) took it for
  agent memory, which is neither.

## What The Refuter Changed

A fresh reader that wrote none of this opened 35 of its sources and
recomputed its counts. It proved nine claims wrong; each is corrected
above:

1. **Scan 5's proposals were filed under the wrong reckon band.** They are
   met holds and uncited insights, not the 23 cited-never-promoted, so the
   first question 3 would have settled none of those 23.
2. **The 23 are not October's population.** October's five were disposed
   of (f83e82d4).
3. **The two release walks did correct pages** (5b0a4038, 291649d9). They
   came off the "changed nothing" list.
4. **`ad-hoc-message-loop` is live**, as the ticket watch's definition, and
   left subtraction 3 and question 4.
5. **`substrate-floor-development` has two completed August runs**; it was
   called runless.
6. **"Seven of eight wait on one person" is six.** The draft's own table
   said so.
7. **The learning-loop prediction and the 24 December build had been merged
   into one refuted line**; they are split now, matching the source's
   tally.
8. **The skill-naming counts:** the one `Skill:` line is
   `retrospective`'s (9c17d4e9), and `board` and `done-flow` were never
   named.
9. **Three mis-citations:** 7e6212cd for the README quote, cfca68a8 dated
   12-05 and not a reversal, and 300bbacf's wording.

It also showed that the counts used a clock-dependent window. Every count
is now over `2a0657a9..72d2d638`. It softened six claims: the index
readers, subtraction 1's holder, the root-only done-file count, the tools
line count, the waiting qualifier and the release count. It added nine
omissions: af2e160a, 992bf04d/0e17b526, 7c0c2d0a→84f6a1d1, the scale claim
(2446f33d, 1435bfcc), 5a256cec, 9a0a9585, d4947cd0/0b3d8929,
736d8348→76590e93, and vault-map and `/board` in the table. Its privacy
check found the draft clean. It warned that several cited sources carry
private names; none is quoted here.

## Questions Only The Operator Can Answer

1. **Disarm October's chase and keep the 2027-01-24 chase** when this
   draft is completed? *Recommend: yes.*
2. **Stop committing `things/_index/*`** (subtraction 1)? *Recommend: yes,
   as a plan.*
3. **Scan 5's proposals as listed:** four promotions of met holds, five
   dismissals of uncited insights, one disposal, and the rest re-dated?
   *Recommend: yes.*
4. **Retire `substrate-floor-development`** (subtraction 3)? *Recommend:
   yes.*
5. **The six stalled high plans.** Set each to `paused` with what it waits
   on, or lower its priority? *Recommend: lower to medium.*
