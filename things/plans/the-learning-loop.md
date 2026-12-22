---
id: the-learning-loop
type: plan
status: in-progress
version: 0.8
created: 2026-12-20
priority: high
tags: [learning-loop, self-improvement, insights, evidence, independence, mechanism, vision, estate, floor, gates, witness, generated-surfaces, session-start, look-back, unattended-run, check-scope]
linked_things:
  - id: a-promise-holds-only-where-an-independent-check-sees-its-behaviour
    relation: implements
    notes: "The principle every stage and every gate must meet: a mechanism, observing behaviour, with a check whose errors are not the author's, grounded in outcomes, out of the author's reach."
  - id: the-loop-is-driven-from-session-start-2026-12-20
    relation: implements
    notes: "The ruling the build order rests on: session start is the trigger and the delivery point; a due look-back runs unbidden beside the session; transcripts may be read."
  - id: the-operator-rules-on-every-proposal-for-now-2026-12-22
    relation: implements
    notes: "The agent proposes and the operator rules on every one, until the score by model supports automating."
  - id: checks-are-practical-by-default-2026-12-20
    relation: implements
    notes: "Trust by default, strict mode a choice, a check sized to the change, a plain bug fixed as a bug."
  - id: dispatcher-record-survey-2026-12-20
    relation: derived-from
    notes: "The scheduled run is live and its output has no route home; its launch contract is reused and the return path is build 1."
  - id: substrate-bottlenecks-2026-12-20
    relation: derived-from
    notes: "Where work waits and where checking costs: the queues nothing drives, and whole-repository checks on small changes."
  - id: closed-loop-operating-state
    relation: extends
    notes: "Builds the one reader of the local dispatch folder that plan names as its next build, and gives its scheduled run the look-back job."
  - id: learning-loop-substrate-survey-2026-12-20
    relation: derived-from
    notes: "The blast-radius survey of floor, harness, rituals, insights and surfaces. Since v0.5 it is the backlog the loop draws from, and the operator's view of the system's details, not a build list."
  - id: verification-and-the-learning-loop-2026-12-20
    relation: derived-from
    notes: "The literature test: supported with amendment. Supplies the rules every phase follows."
  - id: done-first-working-model
    relation: references
    notes: "The procedural face already built: a test agreed before the work and frozen at its bytes. Phase 2 applies it to lessons, Phase 3 to the floor itself; Phase 4 closes its own two holes."
  - id: execution-independence-is-not-judgement-independence
    relation: references
    notes: "Written 2026-08-30, never cited, kept active: a fresh session of the same model is independent in execution, not in judgement. Anticipated the literature test's main amendment. Bears on the fresh-reader ruling (Open Questions)."
  - id: a-uniform-answer-is-a-dead-judgment
    relation: references
    notes: "The first verify-stage pilot: promoted 2026-10-17 with a stated prediction; keep-active holds rose afterwards and nothing read the prediction."
  - id: a-generated-surface-collapses-its-walk
    relation: references
    notes: "The operator's generation insight; Phase 7 carries it."
  - id: llm-driven-systems-manifesto
    relation: references
    notes: "The vision this plan completes: an expert agent system that gets better with use. Phase 1 names the loop there."
  - id: session-memory-specification
    relation: references
    notes: "Owns the insight lifecycle, the reckoning and Where A Promotion Lands."
  - id: retrospective-specification
    relation: references
    notes: "The period-scale analyse and verify stage, 64 days overdue on 2026-12-20."
  - id: change-reconciliation-specification
    relation: references
    notes: "Owns the cue, the walk and its verdicts, the gate Phases 3 and 6 harden."
  - id: operating-model-specification
    relation: references
    notes: "The metabolism this loop is an instance of."
  - id: framework-upward-signal
    relation: references
    notes: "The estate leg: a workspace's learning reaching the framework."
---

# The Learning Loop

## The Problem, in the Operator's Terms

Specialist workspaces do real jobs for their operator: software shipped, a
tax return filed, a CV written. Through doing those jobs they should get
better at them. The record shows what happened without anyone's bias; the
session's insights are conclusions drawn from it; an accumulated conclusion
is a **hypothesis**, to be merged with the evidence of what actually happened
next and judged "right, a little off, or wrong". Without that look back,
lessons pile up as untested guesses, and "a bunch of hypotheses that are
stuck together" is not a solution.

The two parties bring different things. The agent focuses into the details
and surfaces what the operator was not looking at. The operator holds the
whole and judges. The loop exists to join them: the agent surfaces evidence
and proposes, the person rules.

Between agent and operator most things run on trust, in prose, and that
mostly works. Mechanism is for the places where the record shows trust was
not enough: drift, forgery, making the test pass to reach the end. And it
must stay usable. The done flow's terminal signature was unforgeable and
unusable from a phone, so it was relaxed on purpose. Strictness is something
a workspace opts into, never the only path.

## How This Plan Got Here (2026-12-20)

Six rounds in one day. Six small checks; the learning loop; the loop amended
by a literature test (`verification-and-the-learning-loop-2026-12-20`); a
ten-phase rebuild from a survey of the whole substrate
(`learning-loop-substrate-survey-2026-12-20`, plan v0.4 at commit `fd90b3a`);
one build (v0.5); and this version, after the operator's rulings and two more
reads (`dispatcher-record-survey-2026-12-20`,
`substrate-bottlenecks-2026-12-20`).

What the operator corrected along the way:

- v0.4 read the system through the one frame it was given and called
  deliberate, practical decisions holes
  (`checks-are-practical-by-default-2026-12-20`);
- it treated learning as something that happens to the framework, when the
  point is learning from use;
- it stacked plans, each an untested hypothesis, without closing the loop
  once;
- v0.5 invented a look-back with its own hypotheses beside a loop that
  already existed. The insight is the hypothesis, the retrospective is the
  look-back, the disposition is the verdict. The work is to make that loop
  run, with no new kind of record;
- the only trigger that fires every time is session start
  (`the-loop-is-driven-from-session-start-2026-12-20`).

## The Loop, as It Already Exists

1. **Capture.** A session's conclusions become insights. An insight is a
   hypothesis.
2. **Experience.** History collects by itself: commits, and the transcripts
   of the sessions.
3. **Look back.** A reader other than the author merges each hypothesis with
   what happened since and proposes right, a little off, or wrong. The
   operator rules.
4. **Promote.** What held is written into the place sessions read from.
5. **After-check.** A promotion states what should change. The next look-back
   reads that against the record.

So there are two tests, one before promotion and one after. What was missing
is anything that drives the stages: capture and the reckoning run only at
session end (9 session-end commits against 42 days with commits), and the
look-back was a reminder that fired for 64 days.

## What Drives It

- **Session start is the trigger and the delivery point.** Whatever a
  background run produced is shown beside the operator's answer. A due
  look-back runs without being asked, in a reader of its own, never in front
  of the request.
- **The scheduled run stays beside it.** The waiting queues sit in workspaces
  that rarely get a session, and session start cannot fire where nobody
  opens. The daily run covers dormant workspaces, session start covers
  active ones: one job contract, one return path.
- **Fourteen days** between look-backs to start, tuned by use.
- **The reader may read transcripts, not only commits.** Conclusions that
  were spoken and never written are part of what it reads.
- **Practical by default.** The operator rules in plain words from a phone.
  Strict verification is a workspace's choice.

## Build Order

Each build has a test of done agreed with the operator before it starts.
Builders run focused tests; the full suite runs once before a release and in
the unattended run. A focused run always includes the architecture-fitness
tests: the first one without them let an import cycle through, and the whole
run caught it (`01a1ce8`).

- [ ] **1. The return path.** Session start shows what a background run
  left: its results, the fired lines of the newest check, the items a digest
  addressed to the operator. Results persist until acknowledged. One reader
  of the local dispatch folder, named as the next build in
  `closed-loop-operating-state` and never built.
  *Built and merged 2026-12-20 (`bee1fed`, `01a1ce8`). Run from a worktree
  it reported that morning's launch as died before its closing line, which
  led to the fix in `0e31b81`. Not yet shown with a real result: the
  scheduled run writes none until step 3.*
- [ ] **2. Checks sized to the change.** An edit validates the written file
  and what links to it; the commit's slowest leg stops repeating its own
  work. Whole-repository checks and the full test suite move to release and
  to the unattended run, and report through the return path.
*Built and merged 2026-12-20 (`ea79942`), in part. The check after an
  edited record went from about 7.3 s to about 2.7 s, and to about 1.1 s
  for code; the guard before each edit (about 2.4 s) is untouched, so a
  record edit costs about 5 s against the 3 s predicted below. The commit
  is no faster. The full suite is not yet run by the unattended run. A
  second pass is owed.*
- [ ] **3. The look-back as a job of the scheduled run.** Every 14 days, for
  the framework root and two or three workspaces the operator picks: read
  the record and the transcripts, propose a verdict on each open insight and
  each past promotion, write a draft retrospective and a result file. It
  never completes itself. Reuses the tick's launch contract and the
  reckoning's unattended half. With it: why working runs have ended in an
  error since 2026-11-06, and why about a quarter of launches fail at
  sign-in.
  *Ruled 2026-12-21. Pilot: the framework root and five of the operator's
  workspaces (engineering, overview, accounting, quality and regulatory),
  which are exactly the daily run's scope, so the look-back rides the run
  that already exists rather than a list of its own. The task was widened
  from four to six the same day, then a company workspace was taken back
  off: its repository is not visible to the account the unattended run
  signs in as, so the run could neither pull into it nor push from it. The names live in the
  task's local scope, never in this repository. Test of done for the pilot: the
  scheduled run drafts the retrospective with a proposed verdict on each
  item, session start shows it, the operator rules in chat, and nothing
  completes without the operator. That is the first instance only. In the
  operator's words, if
  it is never fully automated "we're going to have the same problems
  before": items flagged as proposals, and retrospectives to run, that never
  get run. So the end state is a loop that closes itself, with the operator
  ruling only what it may not settle; see Open Questions.*
  *Built 2026-12-21 on a branch (`be2cb4c` and after), not yet on `main`:
  `mdllm dispatch-jobs --lookback`, called by the tick after its launch.
  The marker lives under the tick clone's local dispatch directory; the
  session may write one file, and the run checks it (draft status, a
  verdict on every item, nothing else changed, nothing copied from a
  transcript) before committing it through the repository's hooks. One live
  session ran on a throwaway clone of this repository: 159 items (36
  promotions), 387 commits and 13 transcripts read, every item given a
  verdict (64 right, 7 a little off, 88 untested, none wrong), about six
  minutes, $1.93 at list price (28k output, 135k new input, 1.4M cached
  input tokens). Its first commit was refused by an index the retry did not
  stage; fixed, and the same draft then landed and showed at session start.
  Not yet seen: the scheduled task running it, and the operator ruling. The
  verdicts lean on commit subjects; the session said so itself. The
  "untested" verdict is an addition to right / a little off / wrong: most
  items meet nothing in a fortnight, and a forced verdict would be faked.
  The two questions: every run from 2026-11-06 ended in an error because
  the tick died on the harness's first line of stderr (`0e31b81`, on `main`
  since 2026-12-21 11:51; that morning's launch, which wrote nothing after
  its launch line, ran the old script). Sign-in failed on 22 of 79 launches,
  in four unbroken runs of days, every one "OAuth session expired and could
  not be refreshed", each ended only by someone signing in on the machine.
  The look-back now warns five days before the harness's sign-in expires; a
  sign-in that does not expire is the operator's call.*
- [ ] **4. Capture without session end.** The same run picks up the
  conclusions of sessions that never ran session end, from commits and
  transcripts, as candidate insights for the operator to keep or drop.
  *Ruled 2026-12-22: the agent proposes and the operator is asked about every
  one at session start (`the-operator-rules-on-every-proposal-for-now-2026-12-22`).
  Built the same day on a branch, not yet on `main`: `mdllm proposals`,
  specified in `session-memory.md` → Capture Without Session End. Candidates
  wait in the clone's local dispatch folder, not in the tree: they are unruled,
  drawn partly from private transcripts, and would otherwise need a new record
  type. The cost is that they and the score live on one machine. Every 7 days
  per repository, not 14: something must have come up on two separate days to
  be asked, and a fortnight's gap would leave most of the trial week with no
  question. One real run on a throwaway clone of this repository read 300
  commits and 6 transcripts over 30 days and proposed two changes, both with
  citations that hold when read: about three and a half minutes, $1.21 at list
  price (5k output, 125k new input, 534k cached input tokens). Six repositories
  at that rate would be about $7 a week; that run read a month, so it is
  expected to be high. Nothing is launched where nothing happened or five
  proposals already wait. One live session on that clone, given an
  unrelated question, answered it first and then put the proposal in plain
  chat. That is one trial, with no choice prompt available to it. Not yet
  seen: the scheduled task running it, the native choice prompt, a proposal drawn from look-back verdicts by a
  real model (no look-back draft is committed here yet), and a ruling.*
- [ ] **5. Launch from session start.** For a machine with no scheduled
  task. Untested on every harness: the hook is synchronous and also fires on
  clear and on compaction, so it is probed per harness before it is
  promised. Same job, same return path, a different launcher.
- [ ] **6. Use it.** A few weeks. Then the loop looks back at itself: what it
  produced, and what it cost in tokens and in the operator's attention.

## Predictions, to Be Checked at Step 6

- Each pilot workspace gets a look-back on cadence with no operator prompt.
- By the second look-back every earlier hypothesis carries a verdict.
- The operator can rule on one from a phone in a few minutes.
- At least one verdict changes what a workspace does next.
- The count of holds stops growing (372 across the estate on 2026-12-20, up
  50 in 60 days).
- An agent's edit at the root costs under 3 seconds of checking (about 15
  on 2026-12-20). *First reading, same day: about 5 s. Not met.*

## First Hypotheses for the Loop to Test

- **A uniform answer is a dead judgement** (promoted 2026-10-17 with a
  stated prediction). Holds rose from 63 to 75 at the root afterwards and
  nothing read the prediction. This is the first after-check.
- **Most cue walks find nothing.** 65% at the root and 71% in the workspaces
  were ruled no change needed; the root raised 169 cues in twenty days of
  December. Narrowing what raises a cue was ruled on 2026-10-20 and is still
  open. The loop tests a narrowing before it is made.

## Done Outside the Loop

Plain bugs are fixed as bugs. On 2026-12-20: three wrong lines of prose
(`e28cf63`), the disclosure check silent in a worktree (`cff84bc`), the
release gate passing when it could not read the previous changelog
(`77eba7f`), a test date moving the real gates' day (`088ebdb`). On
2026-12-21 a fresh reviewer, given the code and each fix's goal but not the
builder's conclusions, found all four hold on the main path and that each
new test fails on the old code; it found five gaps (a worktree's own terms
file hiding the main checkout's, `scaffold` creating one, the gate passing
an unreadable or deleted candidate changelog, a first commit that can never
pass, and session start misnaming the date refusal). They are being fixed
as bugs, and the same reviewer re-checks before the merge to `main`.

## Parked: the Backlog the Loop Draws From

Nothing below is scheduled. The loop pulls an item when use shows it
matters; a workspace that needs it sooner opts into strict mode. The detail
is in the survey and in v0.4
(`git show fd90b3a:things/plans/the-learning-loop.md`).

- **Strict-mode options:** a pinned floor; rules read from the last commit;
  floor code owing a walk; merge and rewrite covered; the cue gate reading
  the walk; the operator's acts confirmed against the harness transcript; an
  operator-only signature.
- **Verdicts from outside:** sampled cue walks, a fresh reader per release,
  high-stakes verdicts to the other seat, probes re-run at release.
- **Generate what can be generated:** seven candidates ranked
  (`a-generated-surface-collapses-its-walk`).
- **The record made consistent:** the manifesto naming the loop; a dozen
  unlinked predecessor insights; `retrospective.md` and each workspace's
  "attended only" trigger text, which change when step 3 lands.
- **A commit that rebuilds its own generated indexes** where it now refuses
  them as stale.

## Open Questions

- **How the loop closes itself.** *Ruled for now, 2026-12-22: the operator
  decides every proposal, asked at session start, "and then after a week or so
  I can decide to automate it completely"
  (`the-operator-rules-on-every-proposal-for-now-2026-12-22`). The evidence for
  that later ruling is `mdllm proposals --tally`. A week yields few rulings at
  one question a session, so read the count beside the split.* The pilot waits on the operator's ruling
  by design; the end state cannot, or it becomes one more list nobody
  works. What may the look-back settle alone (a verdict of "right" on an
  insight the record bears out, a hold whose reason has expired), and what
  stays the operator's? The pilot's rulings are the evidence for drawing that line.
- **What a "job" is.** Workspaces record work differently; the look-back
  needs a plain way to find what was attempted and what got done.
- **Where transcripts live on each harness,** and what a reader may carry
  from one into a repository that is public.
- **Three evidence files on desktop and cloud sessions** were not read by
  the dispatcher survey; what is said about those surfaces is thin.

## Done Looks Like

The loop is done when a lesson from one piece of real work provably changes
how a later one goes, and the record shows it.
