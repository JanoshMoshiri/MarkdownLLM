---
id: conformance-roadmap
type: plan
status: cancelled
version: 1.18
created: 2026-11-18
priority: critical
origin: stated
exposed: false
tags: [roadmap, conformance, four-pillars, floor, gauges, metabolism, handoff-contract, wake, domain-agents, acceptance-check, dogfooding]
linked_things:
  - id: conformance-not-determinism
    relation: implements
    notes: "The principle and the four pillars this roadmap is organised by."
  - id: work-set-on-trust-has-nothing-to-check-against
    relation: implements
    notes: "Why every phase here opens with its acceptance check, written before the work and out of the builder's reach."
  - id: a-record-that-only-accumulates-has-no-metabolism
    relation: implements
    notes: "Phase 3 builds the missing organ."
  - id: consequence-is-recoverable-only-in-retrospect
    relation: references
    notes: "The standing truth the principle rests on."
  - id: peer-loops
    relation: references
    notes: "Phases 5 to 7 carry that plan's rules and phases forward. Its order of work, the eval first, was lifted by the operator's ruling of 2026-11-21."
  - id: a2a-conversations-on-their-own-branch
    relation: references
    notes: "Phase 1 builds the watcher's check at the remote ref. That plan's validated landing stays its own phase."
  - id: review-catch-on-the-road
    relation: references
    notes: "Paused by the operator's ruling of 2026-11-23 and kept paused on 2026-11-26. Gates nothing here. Its isolated machine is to be the clean surface for Phase 7."
  - id: thing-lifecycle-specification
    relation: references
    notes: "The deferred spec that already holds the expulsion half of Phase 3."
  - id: standing-watch-specification
    relation: references
    notes: "Owns the watcher Phase 1 and Phase 6 change."
  - id: change-reconciliation-specification
    relation: references
    notes: "Owns the gate Phase 1 carries to every repository."
  - id: continuity-across-surfaces-is-the-purpose-2026-11-23
    relation: implements
    notes: "What the four pillars are for, and what Phase 7 has to show."
  - id: every-spec-stays-and-gauges-come-before-clearing-2026-11-23
    relation: implements
    notes: "The Phase 0 rulings: the eval gates nothing, every specification stays, the gauges come before any clearing."
  - id: agentic-workflow-across-tools-needs-a-mechanically-validated-record
    relation: implements
    notes: "The problem at its full width, and the operator's statement that the floor's concern is the handoff and not the inside."
  - id: the-entry-file-opens-with-what-the-domain-is-for-2026-11-23
    relation: implements
    notes: "The ruling on Phase 4's entry-contract item."
  - id: the-remaining-phase-0-rulings-2026-11-26
    relation: implements
    notes: "The order of work, rules 9 to 11, the baseline, standing, and the points under The Session's Critique."
  - id: review-conformance-roadmap-cold-start-2026-11-26-workspace-2
    relation: references
    notes: "A fresh agent's cold read of version 1.5. Version 1.8 corrects the errors of fact it found."
  - id: out-of-reach-is-ci-now-signing-ends-phase-1-2026-12-01
    relation: references
    notes: "The ruling on Phase 1's open question: CI is the anchor now, and the operator's signed seat is carried into Phase 1 ahead of protected paths."
  - id: harness-guardrails-guard-the-act-the-floor-guards-the-record
    relation: references
    notes: "What Phase 1 builds and what it leaves to the harness: the harness can stop an act before it happens, the floor can only refuse a record, and neither proves who approved what until the signed seat exists."
  - id: the-harness-bound-path-is-the-least-tested-path
    relation: references
    notes: "The known gap under 'The gate rides in every repository': the gate's harness hook failed open when its runtime was missing. Closed 2026-12-02."
  - id: the-gate-is-git-the-harness-is-convenience-2026-12-02
    relation: implements
    notes: "The operator's ruling on item 2's design question: git's hooks are the mechanism, his hand commits are gated too, every path fails closed, the harness keeps the earlier, richer refusal."
  - id: drop-what-was-not-felt-2026-12-03
    relation: references
    notes: "The ruling that cancelled this plan on 2026-12-03: dropped, not parked; what was built and fixes a felt problem stays."
---

# The Conformance Roadmap

> **Cancelled 2026-12-03 by the operator's ruling**
> (`drop-what-was-not-felt-2026-12-03`). Not parked: nothing here waits to
> be resumed. "When the pain comes and when you feel it, it's the time to
> scope it." What stays built, because it fixes a felt problem: Phase 1
> item 1, the watcher validates at the remote ref (`c630d1f`), and item 2,
> the git gate (`bce490b`, `4d8da05`), which reports in the workspaces and
> blocks at the framework root. Anything else in this plan is scoped fresh,
> in its own plan, if and when its pain is felt. The alert for a loop that
> goes quiet or runs past its budget (Phase 6) returns to `peer-loops`; the
> operator's signed seat returns there unscheduled. Its two triggers were
> removed with the cancellation. The rest of this file is kept as history.

## What This Is

The forward plan for the framework, organised by one principle and four
pillars the operator named on 2026-11-18
(`conformance-not-determinism`).

The principle: let the model be what it is, non-deterministic and good at
reaching the end of a problem, and catch its result in a reference it cannot
argue with. The rule that follows: **every clause of every contract is either
bound to a mechanical check or assigned to a named human decision.**

The pillars:

1. **The blueprint of operation.** The workflow recipe, with an inspection at
   each station.
2. **The operation substrate.** The record, the floor and the watcher, where
   the gauges live.
3. **The definition of each atomic domain.** What a domain owns, checks and
   publishes.
4. **The communication path.** The handoff contract between domains.

This plan sits above the open plans. It does not replace them. It orders
them, and says which phase each one serves.

## What It Is For

Ruled by the operator on 2026-11-23
(`continuity-across-surfaces-is-the-purpose-2026-11-23`): continuity of the
work across every point of handoff. A handoff is any move to a new surface:
a new session in the same environment, a new machine, a different vendor's
agent. Each one starts cold. The person carries on their stream of thought,
and the new surface already knows where things got to, what was decided and
why, and the state of the whole.

What carries it is one shared record under one floor, "managed by the
floor, not the agent", one that "discards as well as creates". Each agent
keeps its own context. The four pillars exist to make that record sound
enough to pick up cold. This is not a claim that the record beats a good
prompt, and nothing here sets out to prove that.

Stated at its full width the same day
(`agentic-workflow-across-tools-needs-a-mechanically-validated-record`):
the work moves between agents of any vendor, repeatable, structured and
audited, and continuity between one person's sessions is one case of it.
The value is "the mechanical piece that upholds the structure", since
anyone can keep a record. The floor's concern is the boundary: "you don't
care what happens inside. You just care about the handoff, the contract,
the handover."

## What It Rests On

- Three insights recorded the same day, in the operator's words:
  `conformance-not-determinism`,
  `work-set-on-trust-has-nothing-to-check-against`,
  `a-record-that-only-accumulates-has-no-metabolism`.
- A read-only survey of the estate on 2026-11-18: 19 corpora, 3,228 things,
  6,084 commits, read at committed HEAD. Most specifications are used and
  checked. The weakness is uneven gauges and accumulation: the cue and
  session-end gate is projected in 5 of 19 repositories, `held_by` is on 123
  things and nothing reads it, 113 of 344 decisions are pinned, 1,481 things
  are open.
- Three research reports, on practitioners' cross-vendor agent setups
  (2026-11-17), a deeper pass on the same (2026-11-18) and testable
  boundaries for agentic work (2026-11-18), with the estate survey and a
  synthesis of the four pillars. All five are local working documents in
  `reports/` on workspace-2's machine and are not yet committed. Phase 0
  banks them.
- One finding in the code: the watcher reads the remote ref and wakes the
  right seat without ever running the floor on what it read. The check was
  believed built.

Every judgement the research makes about this framework is by analogy to
similar practice. None of it is a measurement of this system. Phase 8 exists
to change that.

## How Every Phase Runs

This roadmap is built the way it says work should be built. The framework's
own building is the radius of the fractal where the principle slipped
(`work-set-on-trust-has-nothing-to-check-against`), so these rules bind every
phase below.

1. **The check comes first.** A phase opens with its acceptance check
   committed on its own: a test or a fixture that fails today. The operator
   approves that commit before any building starts.
2. **The builder does not touch the check.** Until Phase 1 builds the lock,
   the operator reads the diff of the check's files when the phase closes.
   That reading is a named human decision, not an assumption.
3. **Done is the check passing where the builder cannot reach it.** The
   framework root's CI already runs the floor and the tests on every push.
   A phase closes on a green run there, not on the builder's report.
4. **What cannot be checked is named.** Each phase lists the decisions that
   stay the operator's.
5. **New rules arrive as warnings.** A new floor rule reports first, with
   its count across the estate recorded. It blocks only after the operator
   has seen the count. Counts may then only fall.
6. **Each phase leaves one line of evidence:** the commit where its check
   went green.
7. **A gauge checks against a reference the worker did not write:** the
   record's structure, the commit history, a timestamp, a re-run. A field
   in which an agent reports its own behaviour is a form, not a gauge.
   Where the thing to be held is behaviour, a tool that does it and records
   it comes before a check.
8. **The accumulated record is the gauges' first test.** Nothing is cleared
   by hand before the gauges run
   (`every-spec-stays-and-gauges-come-before-clearing-2026-11-23`).
   Ruled 2026-11-26: the baseline is the commit just before Phase 1's first
   check lands, and each gauge's first count is taken against it. That
   check's commit names it.
9. **Guidance and the floor do different jobs, and both stay.** Guidance
   raises the odds that an agent's work passes first time; the floor
   decides what is accepted. The operator, 2026-11-23: "I agree that the
   things we have already should be guidance. We can give the agents pros
   [prose] and hope they follow, but the flaw [floor] is what we know they
   will have to follow. So I still feel there's value in those pieces, for
   now at least." What the specifications say falls into three kinds,
   proposed by the session and ruled by the operator on 2026-11-26:
   - **The map:** how the record is laid out, what a link means, where the
     authority for a thing lives. No model can guess a private structure,
     however strong it is, so the map stays as guidance. The operator: "I
     still think the read skill is important because it helps guide the
     agent in how it traverses through the knowledge graph and the memory
     graph."
   - **The contract:** what a record must look like when it crosses a
     boundary: a commit, a handback, a session end, an answered wake. This
     is the floor's. A rule becomes a check only where its effect can be
     seen in the record at a boundary.
   - **The procedure:** the order of steps and how to reason through them.
     It stays as guidance, labelled as guidance, until the gauges show it
     no longer helps the work pass (rule 11).
10. **A new view enters as a hypothesis beside the one it would change.**
    Proposed by the session; ruled 2026-11-26. The operator,
    2026-11-23: "what is said in words is taken as truth in every instance
    by the agent, so it can change perspectives, and it's vulnerable to
    perspective infiltration in that way." The view that the floor holds
    the boundary and the agent holds the inside is itself a hypothesis
    here. The operator came to it "by sort of studying what works well in
    agent behavior", and it has not been run in this estate; the
    prescriptive specifications it is in tension with are partly tried. So
    it sits beside them and does not displace them. A stated view changes
    a ruling only when the operator rules that it does, or when use has
    tested it. The session broke this rule on the day it was written, by
    drafting rule 9's first version from the newest statement.
11. **Guidance is retired by the gauges, never by hand.** Proposed by the
    session; ruled 2026-11-26. A piece of guidance goes when the
    gauges show no difference in passing with it or without it, and the
    metabolism (Phase 3) retires it. Until then it stays. Reading leaves no
    trace at a boundary, so the floor can never prove an agent read well;
    the nearest trace is a decision's pinned inputs. That is why the map
    stays as guidance however strong the floor becomes.

The checks written below are specifications of the test, not the test. The
test itself is the first commit of its phase.

## The Order Of Work

*Proposed by the session on 2026-11-23 and ruled by the operator on
2026-11-26, with critique 3's fallback: if the thin slice does not prove
useful, the roadmap falls back to Phases 1 to 3. The phases keep their
numbers.*

0. **The ticket fix first.** Ruled by the operator on 2026-11-27, ahead of
   Phase 1: "the biggest problem for us right now is probably those loops
   that are running." A ticket body kept every earlier turn under
   second-level headings and was read whole on every turn. As first
   written here, the fix was a check that only reported. What was built on
   2026-11-27 (`ca29c74`), in the operator's shape, is a writer and a
   refusal: the body is the current message and a short standing list,
   `mdllm ticket send` writes the turn, and a ticket created from
   2026-11-28 in any other shape is refused at commit. The refusal sees one
   domain at a time; whether a report across every domain is still wanted
   is the operator's. What is left lives in `peer-loops` Phase 1.
1. **Phase 1 first.** Its first check is written report-only, with a first
   count of how many remotes pass the floor today (the cold review's plan
   of action, ruled 2026-11-26). A check that rides one vendor's harness does not hold
   another vendor's agent. The gauge at the remote is the only one every
   agent's work passes through, so no handoff is trusted before it.
2. **Then a thin slice of Phase 7,** before Phase 5 is designed in full: one
   real piece of work handed from an agent of one vendor to an agent of
   another, with its acceptance check written first. The operator's own
   example is a story written with one agent and picked up by another to
   make the video. It runs on the least contract that can be checked.
3. **Then Phase 5,** written from what the slice showed missing. The
   operator, 2026-11-23: "through doing, you realize what's required".
4. **Phases 2, 3 and 4 run alongside once Phase 1 is green,** each on its
   own check. They make the record sound. They do not wait on the handoff,
   and the handoff does not wait on them.
5. **Phase 6, then Phase 7 in full, then Phase 8.**

## Work Streams, For Picking Up

*Added 2026-11-28. The operator is taking the work one stream at a time,
each in a fresh session. Each entry says where the stream lives, where it
stands and where to start. A session picking one up reads its entry and
the places it names; the rest of this plan is context, not instructions.*

1. **Tickets: the loops running now.** Lives in `peer-loops` Phase 1,
   which lists what was built and what is left. Built 2026-11-27
   (`ca29c74`): the message and a short standing list, `mdllm ticket
   send`, and the refusal from 2026-11-28. *Start:* push the commits, let
   the workspace running the loops refresh, and watch the first ticket in
   the new shape cross between two seats.
   *Progress, 2026-12-01 by citation:* the ticket fix (`ca29c74`,
   `75fa9f1`) was on origin by 2026-11-28. Four tickets in the new shape
   ran in the engineering workspace from 2026-11-30 to 2026-12-01 — 12,
   12, 4 and 1 turns, alternating two seats (seat A / seat B). Every
   open-turn revision passes the shape check, the largest body is 8.5 KB,
   and no `## Standing` list has been used yet. Whether any turn was
   hand-relayed is not recorded.
2. **Gauges out of reach.** Phase 1. Nothing built. *Start:* the first
   check, report-only, with a first count of how many remotes pass the
   floor today.
   *Progress, 2026-12-01:* no longer blocked. The operator ruled option C
   (`out-of-reach-is-ci-now-signing-ends-phase-1-2026-12-01`): CI is the
   anchor now; the watcher at the remote ref, the gate in every
   repository and the remote backstop start at once; the signed seat,
   carried from `peer-loops` Phase 5, comes at the end, ahead of protected
   paths. The first check (the watcher validates at the remote ref) is
   drafted and committed on its own as an expected failure, awaiting the
   operator's approval before any build (rule 1). Approved the same day
   and built in `c630d1f`: the first Phase 1 item is ticked; the gate in
   every repository and the remote backstop are next.
   *Progress, 2026-12-02:* the operator accepted item 1's close under
   rule 2. Item 2 is open. Why the gate sits in the harness is written
   under it, with the design question and a recommendation for the
   operator to rule on. Its check is committed on its own as expected
   failures, awaiting approval. Approved the same day
   (`the-gate-is-git-the-harness-is-convenience-2026-12-02`) and built in
   `bce490b`: item 2 is ticked; the remote backstop is next.
3. **What is core and what is not.** Phase 4: each rule's class, each
   specification's standing (tried and tested, or hypothesised), and the
   lighter duty a hypothesis carries. Nothing built. Ruled: every
   specification stays, and the floor derives standing from history.
   *Start:* write how standing is derived and what the lighter duty is.
   Known stale: `conformance-not-determinism` still names the universal
   workflow and the operating model as doctrine, which the ruling of
   2026-11-21 withdrew. The estate survey in stream 5 is the evidence.
4. **Letting go: metabolism.** Phase 3, with `the-reckoning` and
   `thing-lifecycle.md`. Nothing built. For now the focus is outtake
   (the operator, 2026-11-27); intake is not closed. Ruled: nothing is
   cleared by hand until the gauges run, a bet dated 2027-01-31. Proposed,
   not ruled: retired by disuse, recalled by association. *Start:* the
   rate of intake and disposal per type, read from the commit history.
5. **Evidence from practice.** Phase 0's banking, and Phase 8. *Start:*
   bank the five documents named under *What It Rests On*, after a check
   for private names. Also here, from a reading of its code on
   2026-11-26: optimAIzr, a local tool that prices the tokens Claude Code,
   Codex and opencode spend, from the harnesses' own logs. It is kept
   outside the floor, as an instrument the operator runs; nothing here
   installs or runs it. Its `results --since` compares usage before and
   after a date, which suits a before-and-after reading of the ticket fix.
   Its handoff note is built without a model, from five facts in the log,
   which is a shape the standing list could be generated in. Its guard
   refuses whole-file reads over 64 KiB and adds hooks to the personal
   Claude Code settings, where this record cannot see them. It cannot see
   what this framework's hooks inject, so it prices the tickets but not
   the startup. The retold count (critique 2) is taken every session; where
   it is kept is not ruled.

Also owed, from the session of 2026-11-27: an alert when a loop goes quiet
or runs past its budget (Phase 6). One ticket ran 153 turns against a
budget of 120. *Corrected 2026-12-01:* the line here said the dispatcher
had been silent about 40 days; the launch logs say otherwise. The tick
ran, but its sign-in failed from 2026-10-21 to 2026-11-06; from 2026-11-06
to 2026-11-23 it filed daily digests, worked a fired intake trigger and
raised and filed a cue daily in a pilot workspace; sign-in failed again
from 2026-11-24 to 2026-11-30; on 2026-12-01 it ran after the operator
re-logged in and exited uncleanly (no `tick ended:` line, task result 1).
Logs: `.git/mdllm-dispatch/`, per clone, uncommitted
(`closed-loop-operating-state` cites the filenames). What looked like
silence was failing launches, which the silence line cannot tell apart.

## Phases

### Phase 0. Rulings and evidence

*Nothing is built. The operator rules, and the evidence is banked.*

- [x] **Ruling: the order of work.** Made 2026-11-21: the eval gates
      nothing. The gauges are built and run without waiting on any eval. On
      2026-11-23 the operator went further and stepped away from the
      cross-vendor review question, and `review-catch-on-the-road` is paused
      (`continuity-across-surfaces-is-the-purpose-2026-11-23`). `peer-loops`
      is revised to match.
- [x] **Ruling: doctrine.** Made 2026-11-21: every specification stays, and
      none is set aside as doctrine to make the enforced set smaller. The
      proposal of three doctrine specifications is withdrawn. The manifesto
      and the writing about history and theory are the exception. Tried and
      tested is to be told apart from hypothesised, and Phase 4 carries
      that.
- [x] **Ruling: the open plans.** Made 2026-11-21: none is closed. The
      accumulated record stays as the test the gauges will sort. The table
      under *The Open Plans* stands as proposed, and each row is confirmed
      by reading the plan when its phase opens.
- [x] **Ruling: what the first rulings left open.** Made 2026-11-26
      (`the-remaining-phase-0-rulings-2026-11-26`): the order of work,
      rules 9 to 11, the baseline, standing, the points under *The
      Session's Critique*, and the cold review's five-step plan of action.
      `review-catch-on-the-road` stays paused. The work-continuity ablation
      is held until Phase 8.
- [ ] **Still the operator's.** The cold-pickup check for Phase 7,
      deferred until that phase opens.
- [x] **The cold review is banked,** 2026-11-28
      (`review-conformance-roadmap-cold-start-2026-11-26-workspace-2`). Its
      errors of fact in this plan are corrected in 1.8.
- [ ] **The research is banked.** The three research reports, the estate
      survey and the synthesis named under *What It Rests On* are committed
      as review artifacts with pinned inputs, as the swarms review was,
      after a check for private names.
      *Check:* all five exist under `reviews/`, pass the floor and the
      disclosure boundary, and this plan links them.

### Phase 1. Gauges out of reach

*Pillar 2. The gauge sits where the worker cannot reach it.*

- [x] **The watcher validates at the remote ref.** Before it wakes a seat,
      the watcher runs the floor on the record as it stands on the remote. A
      record that fails wakes nobody and is reported.
      *Check:* a test builds a remote holding a ticket turn that fails the
      floor, committed with hooks skipped. The watcher exits with a distinct
      refusal and no wake. The same turn made valid wakes the seat.
      *Done:* check `0909d82` approved by the operator 2026-12-01 (exit 4,
      a refused head not recorded as seen); built in `c630d1f`, where the
      check went green (`standing-watch.md` 0.12). *Closed* by the
      operator on 2026-12-02 under rule 2, on reading the check's diff:
      "yes i accept". The reading covers the xfail markers removed from
      `tools/tests/test_conformance_phase1_watcher_floor.py` and the
      adjusted `TestTicketLoop::test_a_reserved_type_could_never_carry_a_ticket`
      in `tools/tests/test_watch.py`.
      *Left open by the build (noted 2026-12-02, not fixed here):*
      - **`/watch` has no instruction for exit 4.** The command
        `templates/commands/watch.md` lists exits 0 to 3 only, so a seat
        woken by a refused head has no step to take. The command is
        projected into the harness adapters, so fixing it moves the adapter
        hashes, and every seat then refreshes its projection.
      - **The refusal reads the whole corpus.** The watcher refuses on any
        Error at the remote head, not only on the thing that would wake. A
        workspace that carries an unrelated Error has every turn refused
        until that Error is fixed. This needs flagging, with a count of the
        workspaces whose head carries an Error today, before private
        workspaces adopt the watcher.
- [x] **The gate rides in every repository.** The cue gate and the
      session-end gate apply to any commit, from any vendor's agent, in every
      domain. Today they ride the harness hook and reach 5 of 19
      repositories. The phase first reads why the gate was placed in the
      harness, since the agent's walk and the operator's residue both pass
      through it.
      *Check:* in a scratch domain with no harness settings, a commit that
      changes a definition surface with no cue on record is refused, and a
      `session-end:` commit with the reckoning open is refused.
      *Done:* check `191ebd7` approved 2026-12-02; built in `bce490b`.
      The operator: "I would agree with what you said here, how things are
      going to work, where the hook needs to go, and that the harness is
      essentially the convenience of it, not the mechanism"
      (`the-gate-is-git-the-harness-is-convenience-2026-12-02`). The git
      `pre-commit` hook runs the cue question as a blocking leg (`cues
      --staged --view index`); the `commit-msg` hook asks the close of a
      `session-end:` subject (`cues --message`); both refuse when they
      cannot run. The operator's hand commits are gated too. The harness
      gate refuses earlier, as convenience.
      *Closed* by the operator on 2026-12-02 under rule 2, on reading the
      diffs of the tests changed outside the check: "I accept it". The check
      file lost only its xfail markers. The changed tests all reverse the
      old fail-open behaviour into the ruled fail-closed one, and none was
      loosened: `test_commit_gate.py` (a gate that cannot run now refuses;
      no floor gives a loud `systemMessage`, not an empty allow; a remedy
      test and the frozen `legacy-gated-v2` tests added),
      `test_repository_transactions.py` (five legs, not four), and the Claude
      golden settings fixture.
      *Rollout ruled 2026-12-02:* report-only first. The operator: "we just
      have it as reporting at first, and then we can get a feel for it and
      we can tune as we go." In the workspaces the new legs report what
      they would refuse and let the commit through. The count of would-be
      refusals decides the tuning before they block. The framework root
      keeps blocking.
      *Rule 5 count, read 2026-12-02 (read-only, the workspaces under
      `domain/`, counts only):* of 15 workspaces, all with the previous git hooks installed and all with a clean worktree, none owes a walk on its current worktree (the cue leg would refuse 0 today); 10 carry open or unraised cues, the backlog the cue leg would have refused at the commits that made it; and a `session-end:` commit would be refused by the close leg in all 15, each carrying a reckoning backlog its close has not met. Read-only: `cues --staged`, `cues --message` with a probe subject, and `cues`; no file was written in any workspace.
      *Corrected 2026-12-03:* this note said the new legs reach the
      workspaces only when their hooks are reinstalled through domain
      refresh. That was wrong. Every workspace's `pre-commit` hook resolves
      `MDLLM_ROUTE="../../tools/mdllm.py"`, the framework root's live tool,
      and calls its `mdllm precommit` coordinator, so the cue leg ran, and
      blocked, in every workspace from `bce490b` until the fix below; the
      `commit-msg` close leg ran, blocking, wherever a workspace had
      reinstalled its hooks since. The read-only count above stands: no
      workspace owed a walk on its worktree when it was taken.
      *Fixed 2026-12-03 in `4d8da05`:* the two new legs now follow each repository's
      git gate, `options: {git_gate: report|block}` in its schema, read at
      HEAD. The framework root declares `block` (and blocks undeclared);
      any other repository, undeclared, prints a marked `mdllm
      (report-only):` line naming what it would have refused and lets the
      commit through. A workspace flips to blocking by declaring `block`,
      one at a time, from the counts. Every other leg blocks everywhere, as
      before item 2. Nothing records the would-be refusals beyond the
      printed line, so a count reads captured hook output.
      *Known gap (2026-12-01), closed 2026-12-02 by this item:* where the
      gate did ride the harness, it failed open when its runtime was
      missing. This repository's Claude Code
      `PreToolUse` hook on `Bash|PowerShell` sets no `onFailure` block, and
      Claude Code lets an action through when a hook errors, times out or
      exits non-blocking. When the hook finds no Python that can import
      `yaml`, it prints an empty line and exits 0, so the commit proceeds
      unchecked (`review-harness-guardrails-vs-the-floor-2026-12-01`,
      commit 55fb4a9; `the-harness-bound-path-is-the-least-tested-path`,
      fourth instance). This item's check is where it gets closed: a gate
      that cannot run is refused or reported loudly, not passed. *Closed:*
      the Claude Code carrier now reports with a `systemMessage` naming the
      remedy (it cannot tell a commit from a call that mentions one, so it
      reports rather than refuses), the git hook refuses the commit behind
      it, and the runner refuses a gate step that errors.

      **Why the gate sits in the harness, and what moving it costs.** Read
      2026-12-02, before the check was written.

      *Why it was put there.*
      1. *It was built to put the walk in the agent's hands at the moment
         of change.* The refusal arrives in the tool's own channel, and its
         text sends the agent to walk the dependants and to ask the operator
         through the harness's native choice prompt only for the residue
         (`the-walk-runs-on-detection-the-ruling-is-the-residue-2026-10-05`;
         `change-reconciliation.md` → The Walk, Where The Change Lands). A
         git hook cannot open a choice prompt. It can only print. Claude
         Code's deny envelope adds the name of its own prompt tool
         (`AskUserQuestion`), and Codex's names `request_user_input_async`.
         The floor's text is the same in both, so a git hook's output would
         reach the agent too, since a failed `git commit` prints into the
         same tool result. What the harness adds is that prompt tool's name,
         and a refusal that comes before the commit is run.
      2. *The git-level refusal was held back on purpose.* The first
         ruling: "Making the git pre-commit hook itself refuse is a separate
         flip, not taken here, because it would also gate every hand edit
         the operator makes"
         (`the-verdict-is-asked-where-the-change-lands-2026-10-05`, Where it
         binds). The ruling that superseded it kept that: "the git-level
         refusal is still a separate flip, not taken". So the gate was
         placed in the harness to aim it at the agent, not because git could
         not carry it.
      3. *The session-end gate needs the commit message.* The pre-commit
         hook runs before git collects the message, so it cannot tell a
         `session-end:` commit from any other. The harness reads the
         subject off the command line (`lifecycle_runner.is_session_end_commit`)
         and sets `MDLLM_GATE_SESSION_END` for the step. On the git side
         only the `commit-msg` hook sees the message, and today it runs the
         disclosure-boundary check and nothing else (`hook_contract.py`).
      4. *It reads the worktree, not the index.* A `PreToolUse` hook fires
         before `git add -A && git commit` has staged anything, so
         `cues --staged` diffs the worktree against HEAD
         (`touchpoints.py`, the gate's header comment). A git hook would
         read the index, which is the exact candidate.
      5. *Its failure policy is the opposite of the floor's.* The harness
         binding is `surface-and-continue`: "a gate that cannot run does
         not refuse" (`harness_ports.LifecycleBinding`), and the close
         opens on a floor error because "a broken reckoning must not lock
         the repository" (`touchpoints._close_refuses`). Both are pinned by
         tests (`test_commit_gate.py`). The git pre-commit hook fails
         closed: with no interpreter that can import `yaml` it prints
         "validation floor unavailable … commit blocked" and exits 1
         (`hook_contract.HOOK_BODY`). The known gap above comes from this
         policy, not from a slip in the code.

      *What moving it costs.*
      - Every hand commit is gated too, the operator's included. That is
        the cost the first ruling named. Nothing mechanical tells a person
        from an agent until the signed seat exists (*Why it mattered*,
        below).
      - Git hooks can be skipped with `--no-verify`, and they are local to a
        clone (`install-hook` per clone; `doctor` reports a missing one).
        CI and the watcher catch only what they check. Today they run the
        floor's Errors. A missing cue is not an Error; it is a question
        about a commit and its parent. So the remote half needs the cue
        question asked of a commit against its parent, which belongs with
        the next item.
      - The fail-open choices in point 5 need a ruling. They are either
        reversed in the git path, or kept as named exceptions.
      - Where an adapter is installed, the gate runs twice: the harness
        refuses first with its richer text, and the git hook refuses
        behind it. The two must agree, or the agent gets told two
        different things.
      - The added leg costs a corpus scan, but `mdllm precommit` runs its
        legs concurrently, so the hook's wall time is the slowest leg, not
        the total.

      *The design question the build answers.* Does the git hook take the
      refusal, with `pre-commit` asking the cue question of the staged
      candidate and `commit-msg` asking the close of a `session-end:`
      message? That would be mechanical, would work for every vendor and in
      every repository, and could be skipped with `--no-verify`, which the
      remote has to catch. The harness hook would then keep only what it
      does better: refusing before the commit runs, prefilling the walk,
      and naming the native prompt. Within that: (a) are the operator's
      hand commits gated as well, or exempted, and by what mark; (b) does
      the gate fail closed in every path, with the harness hook on a
      missing runtime reporting loudly rather than refusing, since the git
      hook refuses behind it; (c) does the reckoning's "broken floor opens"
      exception survive.

      *Recommendation, the session's, for the operator to rule on.* Yes:
      the git hooks take the refusal, and they fail closed like the rest of
      the floor. The harness hook stays as the early, richer refusal. When
      its runtime is missing it says so loudly, and the git hook behind it
      refuses. The operator's hand commits are gated too, because raising
      the cue is one command and a gate that can be stepped around is the
      gap this phase exists to close. The signed seat, at the end of this
      phase, is where an exemption for the operator could later be
      anchored. The remote half (the cue question asked of a pushed commit)
      goes in the next item's check, not this one.

      *The check:* `tools/tests/test_conformance_phase1_gate_everywhere.py`,
      committed on its own as expected failures, awaiting the operator's
      approval before any build (rule 1).
- [ ] **A remote backstop for every domain.** The framework root's CI runs
      the floor on push. Each live domain gets the same, or the watcher's
      check from the first item stands in where a remote has no CI.
      *Check:* for each domain remote, a commit made with hooks skipped that
      breaks the floor is reported within one watch interval.
      *Check drafted (2026-12-02):* `tools/tests/test_conformance_phase1_remote_backstop.py`
      (deleted 2026-12-03 with the plan), commit `1a7d24b`, committed on its own as expected failures, awaiting
      the operator's approval before any build (rule 1). The root's CI
      already runs the floor on push, kept as an ordinary test. What is
      missing: the watcher of the first item validates only as a doorbell.
      It arms only on a loop definition with declared actors, so a domain
      with no loop cannot arm it, and nothing watches a domain's remote for
      the floor's own sake. The check asks for `mdllm watch --floor`, a
      watch with no definition, role or seat. Each poll runs the floor at
      the remote head and reports a broken head with item 1's `FLOOR
      REFUSED` line and exit 4. The check covers one domain under `--once`,
      the running loop (reported within one one-second interval plus a
      margin, once, and still watching after), and `--estate`, one watch
      over every repository the estate-sync walk finds, naming the domain
      that broke and any domain with no remote. It reports and never
      blocks: nothing is reverted, pushed or written. That matches item 2's
      report-only rollout, and it is all a backstop can do once the commit
      is on the remote.
      *Design questions, for the operator to rule on before approving:*
      1. *One watch for the estate, or one per domain?* Recommendation:
         one, over the same repositories estate-sync walks, so a new domain
         is covered without anyone arming anything.
      2. *Who runs it, and where does the report land?* The report is the
         watch's output and its exit code, so it counts only if something
         is running. Recommendation: the operator's machine runs it, in the
         background or as a scheduled `--once`; the watch stays read-only
         and writes nothing into a domain. Whether it is running is not
         checkable here and stays the operator's (rule 4).
      3. *Domains that do get CI?* Recommendation: watch them anyway.
         Telling whether a domain's CI runs the floor is judgement, and the
         overlap is cheap. The check adds CI to no domain.
      4. *A head that already carries Errors* is reported on the first
         poll. Recommendation: report it. Before the watch is armed across
         the estate, take the count read-only (rule 5), as the first item
         already noted for the turn watch.
      5. *The remote half of item 2's cue question.* Item 2 deferred it
         here, so the check carries it: a definition-surface change pushed
         with hooks skipped and no cue in its commits is reported, and the
         same change carrying its cue is not. No exit code is asserted for
         it. Recommendation: keep it in this item, report-only like the
         rest. If the operator strikes it, that class is removed from the
         check before approval, not by the builder.
- [ ] **The operator's signed seat.** Carried here from `peer-loops`
      Phase 5 by the ruling of 2026-12-01
      (`out-of-reach-is-ci-now-signing-ends-phase-1-2026-12-01`). The
      operator declares a seat and creates a signing key the agents cannot
      use; that is the operator's act and no agent does it for them. Git's
      repository-local allowed-signers mechanism is read at source before
      the check is designed. The floor checks the signature on an approval,
      and an approval names the commit it approves. Estimated, not
      measured: about 15 minutes of the operator's act and half a day to a
      day of agent build.
      *Check:* a signed approval naming a commit is accepted. The same
      approval unsigned, or made by an agent, is refused.
- [ ] **Protected paths.** Built on the signed seat. The floor's code, the
      schemas, the hooks, any ratchet baseline and every acceptance check in
      this roadmap cannot be changed by a working agent without the
      operator's approval on record.
      *Check:* a commit from an agent seat that touches a protected path
      with no approval record is refused locally. The same commit made with
      hooks skipped and pushed is caught at the remote, by CI or by the
      watcher, before any seat acts on it.

*Yours:* ~~the form the approval record takes, and what "out of reach" is
anchored to.~~ **Ruled 2026-12-01, option C**
(`out-of-reach-is-ci-now-signing-ends-phase-1-2026-12-01`). The operator:
"Yeah, let's go with option C." Branch protection is not available to the
operator. CI is the out-of-reach anchor now, and the three items that need
no signing start immediately, in the order above. The signed seat is
pulled forward from `peer-loops` Phase 5 to the end of this phase, ahead
of protected paths, which is built on it. The form the approval record
takes is a signed approval naming a commit. Until the signed seat exists,
rule 2 (the operator reads each check's diff when its phase closes) stands
in for approval.
*Why it mattered:* a commit's identity does not tell a person from an
agent. About 1,000 of this repository's 1,100 commits carry the operator's
name as author and committer, and dispatch commits (those the unattended
tick makes) are authored under it too (noted 2026-12-01). So "the operator
approved" has no mechanical meaning until the signed seat exists.

### Phase 2. Conventions become checks

*Pillar 2. What is left to convention today gets a gauge, one rule at a
time, warning first.*

*Opens only when Phase 1's checks are green. The rules that exist run
everywhere before a new rule is added. Each new rule arrives with its own
resolution, or it adds to the operator's queue.*

- [ ] **Claims are read.** `held_by` is enforced with an expiry in
      `held_until`: a second writer on a held thing is a finding, and a claim
      past its expiry is released and reported.
- [ ] **Conflicts name their parties.** 16 of 85 do.
- [ ] **Decisions are pinned.** A decision with no `informed_by` is a
      finding. 113 of 344 carry one.
- [ ] **Unverified external content ages.** 208 of 484 external things are
      unverified.
- [ ] **`keep-active` carries a reason and an expiry.** 323 of 446 active
      insights are exempt from the orphan check by it.

*Check, for each rule:* a fixture corpus holding one violating thing yields
the finding. The rule's count across the estate is recorded when it starts
warning and again when it starts blocking.

*Yours:* for each rule, whether the count it reports is acceptable debt, and
when it moves from warning to blocking.

### Phase 3. Metabolism

*Pillars 2 and 3. Inception, processing, expulsion
(`a-record-that-only-accumulates-has-no-metabolism`).*

- [ ] **A lifecycle per type.** Each type declares how a thing is born and
      what it must carry, the states it moves through, how long it may sit
      in each, and how it leaves: closed, superseded, promoted or archived.
- [ ] **The floor ages what does not move.** A thing past its declared time
      in a state is a finding that names its exits.
- [ ] **The rate measures the record, not the queue.** Intake and disposal
      per type and per domain, from the commit history.
- [ ] **`thing-lifecycle.md` is brought back** and rebuilt around this, with
      the floor behind it. It already specifies the rolling window, stubs
      and rehydration.
- [ ] **Retired by disuse, recalled by association.** Proposed by the
      session, for the operator's approval. The operator, 2026-11-23: "how
      do I judge what's important and what's not?" and "my mind works from
      association. I forget it until there's something that brings me to
      that place, and all of a sudden the connections come together and I
      remember again." Nobody judges importance ahead of time: consequence
      is recoverable only in retrospect. A thing leaves the working set
      when no live thing links to it or pins it and it has not moved for
      its type's age. It returns when a live thing links to it again. Git
      keeps everything, so a wrong retirement costs one rehydration. The
      floor sees links and pins and cannot see reading, so use is told
      from those. An exemption carries a reason and an expiry (Phase 2).

*Check:* a fixture repository with a known history returns its known intake
and disposal per type. A fixture thing past its state's age yields the
finding. Run on this corpus for the week ending 2026-11-18, the rate reports
the things that week added, where `mdllm reckon --rates` reported none.

*Yours:* the ages and the exits for each type, and the verdict on the first
clearing of what has accumulated: the stalled plans, the open cues, the
abandoned tickets. The gauges do that clearing. Nothing is cleared by hand
before they run.

### Phase 4. The blueprint

*Pillar 1. The recipe, with a class on every clause.*

- [ ] **Every operative rule carries its enforcement class:** enforced,
      tested, detectable and routed, human-owned, or doctrine. Doctrine
      covers only the manifesto and the writing about history and theory;
      the ruling of 2026-11-21 set no specification aside as doctrine. A rule marked
      enforced names the check that enforces it. Each also carries its kind
      under rule 9: map, contract or procedure. An agent today reads every
      "must" with equal weight, including stale ones; the label is what
      tells it which ones bind.
- [ ] **The map moves into tools where it can.** Proposed by the session.
      Where the read skill describes a traversal a tool can perform, the
      tool performs it and hands the agent the records, as the session-start
      digest does. What is emitted is read; what is only instructed is
      economised (`emitted-content-is-read-instructed-content-is-economised`).
      The skill keeps what no tool can do.
- [ ] **Prose that must happen becomes a check or is relabelled.** The
      kernel, `AGENTS.md`, the skills and the bound prompts are instructions.
      Each "must" in them either gains a check or is marked as guidance.
- [ ] **Workflow definitions take the two shapes.** A repeatable workflow
      fixes its stations and gates each one. An accumulative workflow fixes
      only the gate on its result and on each step that cannot be taken
      back.
- [ ] **Each specification carries a standing: tried and tested, or
      hypothesised.** A hypothesis may sit in the record to be proven or
      disproven, and the two are told apart. Ruled 2026-11-26: the
      floor derives the standing from history, from live records of the
      types the specification owns or from commits in which use changed
      it, and does not trust a label. A hypothesised specification
      carries a lighter duty to be kept consistent until it is used
      (critique 5, ruled 2026-11-26). What that duty is gets written here.
- [ ] **The entry file opens with what the domain is for.** Ruled by the
      operator on 2026-11-23
      (`the-entry-file-opens-with-what-the-domain-is-for-2026-11-23`): its
      first lines say what the domain is and what it must achieve, before
      the launch mechanics. A building domain states its outcome and a
      standing domain states the steady state it keeps. The entry template
      puts this below about twenty-five lines of mechanics today. The
      check is written first: coherence reports each entry file whose first
      section is not the statement, and the first count across the estate
      is recorded before anything is changed.

*Check:* coherence fails when a kernel rule has no class, or names a check
that does not exist. A generated report lists every operative rule with its
class and its check.

*Yours:* which rules are human-owned, and who owns each. How a
specification's standing is told.

### Phase 5. The handoff contract

*Pillars 3 and 4. What one domain hands another, and what makes it done.*

- [ ] **One contract shape,** carried by the ticket or beside it: a strict
      schema, acceptance criteria, a proof command, a done condition, a
      fixed handback, a verdict tied to one commit, a version, and who may
      issue and accept. Each clause carries its enforcement class.
- [ ] **The floor holds it.** A ticket handed to another seat without
      criteria and a proof command is refused. A handback without the fixed
      block is refused. A verdict that names a commit other than the head it
      reviewed has lapsed and is reported.
- [ ] **The proof is re-run by someone other than the worker.** The
      worker's report routes the work. It is not the evidence.
- [ ] **Each domain publishes what it accepts and what it returns.**
- [ ] **The contract binds what crosses and is silent on the inside.** It
      says which clauses the floor checks and which a named person judges.
      Form, references, required parts and the proof are the floor's.
      Whether the result is good is a person's decision, or a second
      agent's review.

*Check:* fixture tests for each refusal, and one fixture exchange that
passes end to end.

*Yours:* the verdict vocabulary, the round cap, and who may accept on each
domain's behalf.

### Phase 6. Wakes proved by a commit

*Pillar 4. Delivery is the receiver writing to the record.*

- [ ] **Wakes move to the vendors' own routes** and carry no content: a
      turn is waiting, and nothing more. *A hypothesis, beside the wake that
      is built:* since 2026-11-10 the wake carries the last three turns and
      the loop's rules (`peer-loops` Phase 1, `standing-watch.md`), because
      emitted content is read. This item would reverse that, and no reason
      for the reversal is recorded. It is weighed against the built wake
      when this phase opens.
- [ ] **Delivery is three facts:** stored, accepted, read. Only read counts,
      and read is the woken seat's commit to the record.
- [ ] **A wake nobody answered raises an alert** to the operator by its
      deadline. It is not resent blind.
- [ ] **Every wake is logged with its three facts.**

*Check:* a test wake that reports success and produces no commit raises the
alert by the deadline. A test wake followed by a commit closes clean.

*Yours:* a hands-on test on the operator's own machines of whether each
vendor's route reaches the session a person has open. The vendors do not
document it, and no test here can stand in for it.

### Phase 7. Two domains, one contract

*All four pillars. The proof nobody has published, and the purpose shown
on real work: a handoff that needs nothing told again.*

- [ ] Two real domains, each with its own agent, pass one real piece of
      work under the Phase 5 contract and the Phase 6 wakes.
- [ ] Predictions are written and approved before it runs, as an eval cycle
      is.
- [ ] The run records, from the commit history alone: every turn and its
      acknowledging commit, every handback and its verdict, and each time
      the operator had to step in.
- [ ] **A cold pickup across surfaces.** Proposed by the session; the
      operator deferred it on 2026-11-26 until this phase opens. A fresh surface of a different vendor, on a
      clean machine and given only the record, states what is open, what
      was decided and why, and what comes next, and then carries the work
      on. Its statement is compared with what the record holds. This is a
      pass or a fail for that surface. It is not a comparison with a
      prompt. The isolated machine built for `review-catch-on-the-road` is
      the clean surface.

*Check:* the record shows the exchange complete with no turn missing its
acknowledgement and no handback accepted without its proof re-run. The
count of operator interventions is stated against the prediction. For the
cold pickup: every open item and every governing decision the record holds
for the piece of work appears in the receiving surface's statement, and the
count of things the operator had to tell it again is stated against the
prediction.

*Yours:* which two domains, which piece of work, and the verdict.

### Phase 8. Measure the framework itself

*The evidence the research could not supply.*

- [ ] **The emitted kernel and the skills:** task outcome and cost with and
      without them.
- [ ] **The walk:** how often an agent's reconciliation walk misses a
      dependant that a fresh session or a person finds.
- [ ] **Wake reliability:** one month of the Phase 6 log.
- [ ] **Review-catch on the road** is paused by the operator's ruling of
      2026-11-23, kept paused on 2026-11-26. It is not part of this phase
      unless it is reopened.
- [ ] **The work-continuity ablation** in `evidence-and-eval-backlog` is
      held here by the operator's ruling of 2026-11-26. It gates nothing
      before this phase.

*Check:* each measurement has its predictions written before it runs.

*Yours:* what is written up, and when. The standing direction of 2026-10-05
holds: nothing is concluded until much more testing.

## The Session's Critique

*Asked for by the operator on 2026-11-23: "Be critical. Don't tell me what
I want to hear." The operator's answer: "I like your critiques". Each point
is the session's. The operator ruled on them on 2026-11-26
(`the-remaining-phase-0-rulings-2026-11-26`), and each point says how.*

1. **The floor cannot see what was never written.** It checks the form of
   what reaches the record. The rulings of 2026-11-21 sat in a conversation
   for two days and failed no check. Capture happens inside the turn, the
   part left to the agent, and it is the one piece of the inside the
   operator has to care about.

   *The operator's answer, 2026-11-23.* Capture is meant to be intentional:
   "the capture piece is kind of it's intentional, and I want it to be
   intentional." "And I think there should be a reason for creation. It
   shouldn't just be a running history, you know." And on who decides: "I
   think I don't want the agent to be the only one responsible for that.
   But I think in many cases, I do let the agent make that decision. So I
   think we need to be clear on what I actually do and maybe what the
   records say."

   The session's first proposal, a second reader comparing every transcript
   with its commits, is withdrawn: it leans towards the running history the
   operator does not want. What stands is narrower. On 2026-11-21 the
   reason for creation existed, a ruling was made, and nobody acted on it.
   An intention with no actor is a remembered step
   (`a-remembered-step-is-a-missing-actor`). *Proposed instead, for the
   operator's approval:*
   - **The test for what merits a record:** a cold surface would act
     wrongly without it. That covers a ruling, a changed plan, a reason, a
     corrected reading. The conversation that led there is not stored.
   - **What is actually done, said plainly:** the operator decides the
     content, and the agent usually decides to record it. The agent names a
     ruling when it hears one and records it then. At session end it lists
     the rulings it heard beside what was recorded, and the operator keeps
     or discards. The agent proposes and the operator can refuse, so the
     agent is not the only one responsible.
   - **The gauge is point 2's count.** Anything the operator has to tell an
     agent again is a capture that was missed.

   *Held, 2026-11-26.* The operator: "I’m happy to leave it for how it is
   right now." Capture stays as it is: the agent records when there is a
   reason. The reason: "we still don’t have enough mechanisms to let go
   of the things we have let alone adding more ways to add more". The
   proposals above wait for proof that capture can be measured. This is
   not a ban on intake. The operator, 2026-11-27: "It just means, I think, for now, the focus should be on the outtake."
   Smarter intake stays open to be considered and analysed; outtake comes
   first.
2. **A record that conforms can still be useless.** The gauges measure
   whether the record obeys its rules, not whether it helps. *Proposed:*
   the count of things the operator had to tell an agent again is taken
   every session, not only in Phase 7. On 2026-11-23 it was four.
   *Ruled 2026-11-26.* Where it is kept is not ruled. The session's
   reading, given point 1, is the session-end commit, so that no new kind
   of record is added.
3. **The purpose grew in one conversation.** Memory across one person's
   sessions is tried. The record under a business's agentic workflow has
   never been run end to end, and under rule 10 it is a hypothesis.
   *Proposed:* Phases 1 to 3 serve both readings; if the thin slice of
   Phase 7 does not prove useful, the roadmap falls back to them.
   *Ruled 2026-11-26,* with the order of work.
4. **"Nothing cleared by hand" is a bet on timing.** Metabolism is third in
   line, and until it runs every session start carries the whole
   accumulated record. *Proposed:* the bet carries a date, and the
   operator rules again if Phase 3's gauge is not running by then.
   *Ruled 2026-11-26:* the date is 2027-01-31, and a trigger on this plan
   surfaces it.
5. **Keeping every specification has a running cost.** Each is kept
   consistent with the rest on every change. *Corrected 2026-11-28:* this
   point first cited twenty-six changes with no walk as the cost not being
   paid. The cold review found none of the twenty-six was a specification;
   they were plans, reviews and records the gate does not cover, and that
   week the gate walked one of one definition-surface change. The cost is
   real but unmeasured. *Proposed:* a hypothesised
   specification carries a lighter duty until it is used, so that standing
   is more than a label. *Ruled 2026-11-26;* Phase 4 writes what the
   lighter duty is.
6. **One person checks everything.** The operator holds the vision, approves
   the checks and judges the results. *Named, since no check can stand in
   for it:* a second person picking a piece of work up cold tells more
   than a handoff between two vendors with the author watching.

## The Open Plans

Proposed, from each plan's title and the session-start digest. Each mapping
is confirmed by reading the plan when its phase opens. The operator ruled on
2026-11-21 that none is closed by hand.

| Open plan | Serves |
|---|---|
| `a2a-conversations-on-their-own-branch`, `cue-carrier`, `the-record-holds-unattended` | Phase 1 |
| `mechanical-coherence-checks-backlog`, `floor-structure-residue` | Phases 2 and 4 |
| `the-reckoning` | Phase 3 |
| `workflows-emerge-from-use`, `estate-workflow-derivation`, `session-start-hardening` | Phase 4 |
| `peer-loops`, `substrate-native-a2a` | Phases 5 to 7 |
| `the-seat`, `closed-loop-operating-state` | Phase 6 |
| `evidence-and-eval-backlog` | Phase 8 |
| `review-catch-on-the-road` | Paused by ruling. Its machine is proposed for Phase 7 |

Not touched by this roadmap. They stay as they are, part of the test the
gauges will sort:
`codex-cloud-workspace`, `codex-cloud-conversational-launcher`,
`cowork-adapter`, `explorer-macos-and-navigation-sprint-2026-09`,
`explorer-publication-readiness`, `public-docs-face-build`,
`response-depth-control`, `scaffold-carries-the-universal-workflow`,
`scaffold-declares-visibility`, `framework-upward-signal`,
`operator-seat-and-harness-native-onramp`, `coherence-mechanism-build`,
`substrate-review-consolidated-remedy-2026-08-20`, `cold-test-condition-a`.

## What Stays The Operator's

- Every ruling in Phase 0, and approval of each phase's check before
  building starts.
- Reading the diff of each check when its phase closes, until Phase 1's
  lock exists.
- Risk acceptance: when a warning becomes a block, and what debt is
  accepted.
- The ages, the exits and the first clearing in Phase 3.
- The hands-on wake test in Phase 6, and signing in to any vendor.
- Which two domains prove the contract, and the verdict on the proof.
- Whether anything is written up.

## Done When

- [ ] Every phase's check is green on the remote, with its line of evidence
      recorded here.
- [ ] Every operative rule in the kernel carries its class.
- [ ] The rate shows disposal keeping pace with intake across the estate.
- [ ] Two domains have passed one piece of work under the contract with no
      turn carried by the operator.
- [ ] A piece of work has moved to a fresh surface of another vendor and
      carried on with nothing told again by the operator.
