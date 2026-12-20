---
id: closed-loop-operating-state
type: plan
status: in-progress
version: 2.7
created: 2026-08-27
informed_by:
  - id: estate-workflow-derivation
    commit: cb68dfb8468021db2a2a99b7ff889546b4d8bda4
priority: high
tags: [operating-model, closed-loop, human-seats, dispatcher, gates-census, vision]
linked_things:
  - id: a-remembered-step-is-a-missing-actor
    relation: references
    notes: "Why this plan's dispatcher is the answer to the operator's coherence question: every hole the 2026-09-23 sweep traced was a check with no actor."
  - id: review-external-conflict-lifecycle-2026-09-08
    relation: references
    notes: "F5 — who declares an inflection when a dispatch run commits — is the seat-protocol question Phase 3 now carries; the review names the three options and what exists toward the third."
  - id: operating-model-specification
    relation: implements
    notes: "This plan works the estate-radius composition that spec describes toward its target state; Phase 5 seals the discovered doctrine back into it."
  - id: universal-workflow-methodology
    relation: implements
    notes: "The plan is itself the methodology applied at the widest radius: current state, desired state, evidence-gated route — and the loop it automates is that spec's own iteration clause."
  - id: framework-retrospective-2026-08c
    relation: derived-from
    notes: "The retrospective's closing open question — a census of gates, not a feeling — is Phase 1 of this plan. The operator's declaration arrived the same night, from the other direction."
  - id: consequence-is-recoverable-only-in-retrospect
    relation: implements
    notes: "The boundary law this plan must never move: the irreversible stays human. The gates census exists to find where that boundary actually runs, not to relocate it."
  - id: an-agent-in-a-loop-optimises-the-loop-not-the-goal
    relation: implements
    notes: "Its own dismissal condition is Phase 2's launch discipline: every automated run carries an exogenous stop condition at launch. Building the dispatcher this way is what would promote it."
  - id: coherence-is-a-maintained-rate-not-a-state
    relation: implements
    notes: "The imperfection budget, already named: the target is not zero defects but a correction rate that exceeds the drift rate, held by the loops."
  - id: operating-layer-quality-loop
    relation: references
    notes: "The sibling plan that gave the operating layer its quality loop; this plan closes the remaining loops around it."
  - id: a-true-primitive-is-discovered-not-authored
    relation: supports
    notes: "Nothing below is a new mechanism. Every phase wires or classifies primitives that already exist; the only genuinely new artifact is the census's verdicts."
  - id: agents-cannot-self-install-permission-bearing-hooks
    relation: implements
    notes: "The doctrinal basis for the operator's irreducible list below: the dispatcher is a permission-bearing installation, so granting its authority is the one constructive act only the human can perform."
  - id: a-dispatch-layer-outside-the-corpus-is-a-second-brain
    relation: implements
    notes: "Phase 2's governing design commitment: the schedule is things, the tick is dumb. This plan keeps the insight in live circulation until Phase 5 absorbs it into doctrine."
  - id: estate-workflow-derivation
    relation: derived-from
    notes: "The operator-declared precondition for Phase 2b, met 2026-08-28 and pinned above: unattended sessions must not execute undeclared process. Seven of seven definitions declared; three carry recorded process gaps, which the gate did not ask about."
  - id: dispatch-digest-home-2026-08-29
    relation: implements
    notes: "Phase 2b's corpus half: where the digest lands, why the root loses, and the dead-man armed below — with its coverage limit stated rather than implied."
  - id: a-records-home-must-not-sit-behind-the-gate-it-reports-on
    relation: informs
    notes: "The pilot's first firing paid for this one. It is the standing design lens on Phase 4's remaining runs: a fail-closed loop that cannot file its own refusal is silent exactly where it is meant to speak."
triggers:
  - type: time
    condition: "2026-12-21 reached"
    action: "Answered 2026-12-07 by citation, from this plan's own record: the tick is alive and keeps failing before it files — sign-in failures 2026-10-21 → 11-06 and 11-27 → 11-30, a run that hung or was killed 11-24 → 11-26, an unclean exit on 12-01 after the operator re-logged in, a network failure on 12-03 (Done When box 2 and the 2026-12-05 let-go section). Let-go moved to session start on 2026-12-05, so the tick now owns only the time-driven work (the pilot workspace's external register check, fired triggers in workspaces nobody opens). Its sign-in route is the operator's ruling (seat item 2026-10-27, five options now), and the silence line's second source is an open Done When box. Re-dated two weeks, the cadence this chase has kept since 2026-10-22: by 2026-12-21, has the sign-in route been ruled, and have the launch logs since 12-05 ended with a clean `tick ended:` line? Earlier: Answered 2026-11-06 by citation, corrected within the hour: the digest of 2026-11-02 read 'dispatch: silent — last digest 17d ago (2026-10-15)' and this close first called the tick dead; the machine says otherwise. The scheduled task is registered and ran at 07:30 on 11-02, 11-04, 11-05 and 11-06 from the other clone, and every launch log under .git/mdllm-dispatch ends the same way: 'Failed to authenticate: OAuth session expired and could not be refreshed; tick ended: claude exited 1'. So the tick is alive and the harness it launches cannot sign in under the task's user — a failing launch that the silence line reads as silence, because the line reads committed digests and the launch log is per clone, under .git, never committed. Two things follow: the operator re-authenticates the harness under that user (their act — put to them at this close, who had answered 'Yes, re-register it' before the log was read); and the silence line owes a second source — the last launch's exit, read from the local dispatch log when the clone holds one — so dead and failing-at-launch stop looking alike. Earlier: Answered 2026-10-22 by citation: the tick is alive — a dispatch record dated 2026-10-19 exists in the pilot workspace (cited, anonymised, in review-holistic-substrate-2026-10-21-codex, F2), where the run found the external connector unavailable in unattended execution; so digests land and the external leg failed, and whether the DIVERGED run was routed is not visible from the root. Next window: do digests keep the daily cadence, and was the connector repaired in the workspace? Earlier — answered 2026-10-08: yes. The tick was re-registered on the operator's machine on 2026-09-23 and has filed digests in two workspaces, on 2026-10-04 and 2026-10-07 (runs 2 to 5 on the 7th), last result 0; run 3 worked a fired trigger end to end. The question for this window: do digests keep landing at the daily cadence, and has the workspace one run skipped as DIVERGED been routed? A tick never merges. Earlier: re-dated 2026-09-15 after its first answer (Phase 4: the tick had been deliberately retired, not lost). The question now is whether the tick has been re-registered on the operator's own host and has filed a digest. Dead-man on the dispatcher. Check whether a dispatch digest has been filed in the pilot repo within the window; if none has, the loop is silent and silence is not health — establish whether the job was never registered, was registered and never fired, or fired and died mid-run (a digest left in-flight with a live claim says the third). Re-date this trigger to the next window once answered. Coverage is honestly partial: this fires into the operator's own session-start orientation at the framework root, so it is read at the operator's session cadence and not before — the chase pattern, not a monitor (dispatch-digest-home-2026-08-29)."
disposition: keep-active
disposition_reason: "Held by the ruling of 2026-11-23 (every-spec-stays-and-gauges-come-before-clearing-2026-11-23, decision 4): fired triggers stand until the gauges run. The operator is taking the streams one at a time from 2026-11-28 (conformance-roadmap, Work Streams); the roadmap's own two-week check falls on 2026-12-02. Corrected 2026-12-03: that ruling is superseded and the roadmap cancelled (drop-what-was-not-felt-2026-12-03), so no gauge will sort this; whether the plan is felt is read when it is trimmed."
settles_when: 2026-12-21
---

# The Closed-Loop Operating State

The target operating state of the substrate, written down as the operator
declared it at the close of 2026-08-27 — and echoed independently the same
day by a collaborator in the estate, whose one-line version is the sharpest:
**"we only need to be involved if something breaks."**

The declaration, in the operator's own arc: every piece of the substrate now
has the pieces it needs to run on its own. A retrospective fires and runs.
From the retrospective comes a plan — because a retrospective plus the
current state yields a desired state and a problem statement. From there the
universal workflow carries it forward, the review feeds the next cycle's
current-state assessment, and the loop closes. The human steps in only where
it is time for a human to be in the loop. This document exists so that the
goal is defined rather than felt — something to work to, tasks to tick off,
a route to discover.

**Exposure: not yet.** Other domains will rest on this through the sealed
doctrine in `operating-model.md` (Phase 5) and through their own refresh —
never on a framework-root plan mid-flight. The condition that changes the
answer is Phase 5 completing.

## Current State (honest, evidenced)

- **Every loop exists and has run at least once — but each was pulled, by
  hand or by chase.** The retrospective loop closed on 2026-08-27 from a
  dated trigger (first proof at that radius that the chase pattern works).
  The universal workflow has carried three floor sprints and a seams run as
  pinned workflow-runs, independently verified. Review loops, refresh,
  reconciliation, publication-under-authority: all real, all exercised.
- **The dispatcher exists and has fired twice — and has done no loop work
  yet.** *(Corrected 2026-08-29; this bullet read "There is no dispatcher"
  until that morning.)* The corpus half shipped
  (`mdllm dispatch-payload`, the standing prompt at v1.2), the operator
  registered the job (daily 08:00 Europe/London, scoped to the Phase 4
  pilot), and the pilot repo declared `dispatch-digest` in its own schema.
  Two runs have fired. **Both stopped fail-closed before working a single
  fired trigger** — the first refused at the pilot's pre-commit boundary by
  pre-existing generated-index drift, the second by a missing
  execution-supplied staging location its workflow forbids substituting.
  Both are filed as digests in the pilot repo; seventeen fired carriers
  remain unworked after both.
  What that evidences and what it does not, kept apart deliberately: the
  **refusal path is proven twice** — launch validity, payload integrity,
  scope, the advisory claim, the narrow generated-artifact repair, and the
  leave-the-tree-clean discipline all held on contact. The **work path is
  proven zero times.** A safety property demonstrated is not a liveness
  property demonstrated, and no restatement of this plan may read the two
  firings as a working loop.
- **Judgment beats are invocation-bound by design** — orient, session-end,
  the retrospective's residue — because un-pulled judgment at t=0 does not
  happen on any model tier. Automation must therefore schedule the
  *invocation*, never dilute the judgment.
- **The human seats are undefined by census.** The operator is present at
  many points; nobody has classified which of those points are
  consequence-gated (must stay) and which are familiarity-gated (habits of
  the builder's presence). The 08c retrospective posed exactly this question.
- **Some operator inputs are still understanding-seeking** — prompts for
  explanation, weighing, learning. In the target state those trend toward
  reads of the system's own surfaces; each one today marks a place where the
  system's self-description is thin.

## Desired State (the vision, in the corpus's own vocabulary)

Each loop fires on its own trigger, executes through the universal workflow,
files its outputs as committed things, and surfaces to a human at exactly
four seats:

1. **Option-selection / dissemination** — a retrospective or reconciliation
   has produced genuine alternatives; the system presents options with
   evidence, and the human chooses.
2. **Convergence ambiguity** — a change sits on a boundary (which domain,
   which spec, which side of a membrane) and the structure cannot rule;
   the ambiguity is surfaced as a conflict or decision-in-waiting.
3. **Irreversibility gates** — publication, money, external-party effects,
   seals on stable surfaces. These are seats *by design, not by failure*:
   the human here is not "stepping in", they are the declared authority the
   structure routes to. `consequence-is-recoverable-only-in-retrospect` is
   the law; these gates are its enforcement.
4. **Breakage** — something the loops did not catch. This seat never closes,
   *because* the unknown-unknowns are precisely what cannot be pre-routed.

The system unfolds imperfectly and that is budgeted: the loops capture what
does not work and refine it out each iteration — coherence as a maintained
rate, not a state. Verification is layered (floor validates corpus, hooks
validate commits, reviews validate builds, retrospectives validate the
loops themselves) — and the layering is honestly bounded: **risk is routed,
not eliminated.** Every named failure mode has a loop or a seat; the
residual is the reason seat 4 exists. The corpus's own insights forbid the
stronger claim: a verifier assumes the inputs it did not observe, and a
same-builder check is blind to a self-contradictory builder. Any future
restatement of this vision that says "risk eliminated" is drift against
this document.

**The reframe that dates this document:** *an input creates action.* Inputs
that are questions are the system reporting thin self-description — each
should leave a residue (a surface, an insight, a lens) so its successor is a
read, not a prompt. The measurable trend: operator inputs shift from
explanations toward rulings.

### What It Looks Like, Lived (added v1.1 — the operator asked, so it leaves residue)

The operator does not open sessions; sessions open themselves. Retrospectives
fire on their clocks in each domain, read their current state, write their
findings, birth or advance plans; workflow-runs execute those plans against
pinned definitions; reviews verify; findings feed the next cycle's
current-state assessment. All of it lands in committed state while the
operator is elsewhere.

What reaches the operator is **a queue, and only a queue**: conflicts
carrying proposed directions, option briefs where a loop produced genuine
alternatives, approval requests idling at the irreversible, and — rarely —
a breakage report with its evidence attached. Every item is a
verdict-in-waiting: options with evidence, never homework. Each ruling
becomes a committed decision the loops absorb. The operator's questions
become reads — orient, worklog, retrospectives — surfaces the system
maintains because it knows they will be read. And **silence is a report,
not an absence**: a heartbeat digest says what ran and that nothing needs a
human, because a quiet system must be distinguishable from a blind one
(the null-result discipline: "nothing found" is never "could not look").

Two honesty clauses, so the picture cannot be over-read:

- **The rolling does not stop — it idles at the gates, by design.**
  Everything reversible rolls; everything irreversible waits. Throughput at
  the desired state is bounded by the operator's seat latency, and that is
  the feature: stepping out of the loop does not mean the loop runs away.
  It also means the operator declares a seat cadence — an undated human
  wait is exactly the drift the estate already learned to chase.
- **The loops learn to maintain and refine; they never learn to want.**
  Intent is the one input that never automates. The operator's role at the
  desired state, in one line: **source of intent, judge at gates, reader
  of digests.**

### The Operator's Irreducible List (what "getting there" asks of the human)

1. **Say go on Phase 1.** ✅ *Done 2026-08-28.* The census runs without the
   operator; the verdict table comes back for ratification in one sitting.
   This is the decisive act: it converts habits-of-presence into named
   gates. *(All twenty verdicts confirmed as proposed —
   `gates-census-ratified-2026-08-28`.)*
2. **Grant the dispatcher its authority — once per harness.** ✅ *Done
   2026-08-29, for one harness.* The corpus
   already proved this seat: `agents-cannot-self-install-permission-bearing-hooks`.
   Scheduling autonomous launches is permission-bearing, so the grant is
   the one constructive act only the human can perform. After it, launches
   are structure. *(The pilot harness's job is registered and has ticked
   twice. "Once per harness" means exactly that: this item re-opens
   unspent at every further harness, and the recorded cross-harness intent
   is intent.)*
3. **Declare the seat cadence.** ⬜ *Still owed, and now the sharpest of the
   four.* When the queue gets drained is the
   operator's choice; *that* it has a date is the system's requirement.
   *(The dispatcher now generates seat items on a clock while nothing
   declares when they are read. `operator-queue-2026-08-28` carries a dated
   chase for 2026-09-10 — a chase on the queue, which is not the same as a
   declared cadence for the seat.)*
4. **Stop supplying the middle.** ◐ *Structurally enacted 2026-08-28,
   behaviourally unmeasured.* Getting out of the loop is mostly
   subtraction — stop dispatching by hand, stop pre-empting sessions, route
   understanding-questions into surfaces. The census legitimises the
   not-doing. *(`settled-reasoning-is-standing-authority` converted the
   subtraction from per-instance restraint into a standing grant. Whether
   the behaviour followed the grant is a trend nothing measures yet; the
   plan's own stated metric — operator inputs shifting from explanations
   toward rulings — has no instrument.)*

## Route

- [x] **Phase 0 — Define it.** This document. The goal is written, dated,
      and linked into the graph; the vision can now drift-check its
      restatements against one owner.
- [x] **Phase 1 — The gates census.** *Run 2026-08-27 →
      `gates-census-2026-08`: twenty gate classes, each with a proposed
      verdict — eight consequence-permanent, six designed seats confirmed,
      six familiarity-shaped (four already moved in practice). Ratification
      queued at the operator's next sitting; the Done-When box stays open
      until then.* Walk every point where a session
      currently waits on the operator (the commit stream and the plans'
      human-gated holds are the source material). Classify each:
      consequence-gated (stays, and is named as a seat-3 gate) or
      familiarity-gated (moves to structure, with the mechanism named).
      Output: one small decision per gate, or one batch decision with a
      table — verdicts, not homework. This is the 08c retrospective's
      closing question executed.
- [ ] **Phase 2 — The dispatcher** *(reshaped v1.3, before its design
      session ran: the operator saw the scheduling logic becoming a program
      in itself, and the design commitment landed as
      `a-dispatch-layer-outside-the-corpus-is-a-second-brain` — the schedule
      is things; the second-brain future is refused at birth. The phase
      splits accordingly and shrinks.)*
  - [x] **2a — Declare the schedule (corpus work, agent-runnable now).** A
        design session through the universal workflow produces: the
        estate's operating-schedule declaration (which loops, which radii,
        what cadences — as things), the standing dispatch prompt as a
        versioned `type: prompt`, and the guards as declared state per the
        insight's corollaries (depth, rates, serialization, the dead-man
        trigger) — pointers to the insight, never restatements. Reviewed at
        the push like everything else at the root. *Done 2026-08-27 →
        `dispatch-design-2026-08` (the light traversal and four decisions)
        + `templates/prompts/dispatch-loop.md` (the standing prompt, guards
        in frontmatter). Decision 1 dissolved the central declaration: the
        repos' own triggers are the schedule; the walk is the estate's.*
  - [x] **2b precondition — the derivation gate, met 2026-08-28.**
        `estate-workflow-derivation` (pinned in `informed_by`): every owned
        workflow-definition in the estate now declares its relation to the
        universal workflow, so an unattended session cannot execute an
        *undeclared* process. Honestly bounded — the gate did not ask that
        every declared process be gap-free, and three of the seven carry
        recorded gaps their domains must rule. Two consequences land here:
        the pilot in Phase 4 should avoid a definition with an open gap, and
        the estate's mirror-freshness instrument was found blind
        (`imports-check` coverage 0/101 and 0/43), which matters to any loop
        that will rest on imported state.
  - [x] **2b — Install the tick (adapter work + the one human grant).**
        *Corpus half landed 2026-08-29: `mdllm dispatch-payload` composes the
        launch text read-only (emit, never point), the standing prompt gained
        a `scope` input and the per-repo advisory claim, the digest's home is
        ruled by `dispatch-digest-home-2026-08-29`, and the dead-man is armed
        as this thing's own dated trigger — with its coverage limit stated.*
        **Closed the same day: the operator performed the grant (census row
        7) and registered the job — daily 08:00 Europe/London, scoped to the
        pilot, stop condition stated as work — and the pilot repo declared
        `dispatch-digest` in its own `_schema.yaml`, which was its own act
        as the digest-home ruling requires. The tick is installed and has
        ticked twice.** What 2b does *not* claim: that a launched run
        completes a ritual. That is Phase 4's evidence, and it does not yet
        exist. One further honesty: this single tick was registered **by
        hand** at the host, not generated. The doctor-checked generated-entry
        shape below is therefore owed by any *widening* beyond this one job,
        and is carried forward as a condition on that widening rather than
        left behind as unfinished 2b work — one hand-registered job is an
        install; a hand-maintained fleet of them is the second brain this
        phase refused at birth. The
        outside half is one generated scheduled-task entry per seat —
        written by the adapter pattern, doctor-checked against the declared
        schedule, never hand-authored. It carries no judgment: *start a
        session; the session asks the floor what is due.* Launch discipline
        stays non-negotiable: every automated run carries an exogenous stop
        condition at launch — the loop-optimisation insight's own dismissal
        condition, built in rather than owed; building it promotes that
        insight. The installation grant is the operator's (census row 7).
  - [x] **2c — Re-host: headless, on the substrate machine.** *Ruled
        2026-09-23 (`dispatcher-ticks-headless-on-the-substrate-machine-2026-09-23`):
        one tick per machine — a native scheduled task launching a harness's
        headless mode (`claude -p`, `codex exec`) with the launch composed by
        `dispatch-payload`; scope is a flag, not a second dispatcher. The
        command is `tools/dispatch/tick.ps1`; the registration and the trust
        grant are the operator's. Closes on the first tick's digest.*
        *Closed 2026-10-08: the first digests landed on 2026-10-04 and
        2026-10-07, filed by `windows-task@SURFACE` in two workspaces.*
- [ ] **Phase 3 — The seat protocol.** Define how the system presents work
      at each seat: dissemination briefs that carry options with evidence;
      conflicts that carry proposed directions; approvals as a queue the
      operator drains at their own cadence. The operator reads verdicts and
      options, never raw homework. (Much of this exists piecemeal — orient,
      conflict things, publication debt reports; the phase names the
      protocol and closes the gaps the census finds.)
      *Prototyped by hand 2026-08-28 as `operator-queue-2026-08-28`: three
      tiers, every row carrying a proposed verdict and its evidence, and it
      worked — two Tier-1 rows were ruled in one sitting and one ruling
      collapsed much of Tier 2. What that prototype does **not** supply is
      the protocol: the queue was assembled by a session that happened to
      look, from sources it happened to hold, and nothing regenerates it or
      notices when a row goes stale. Two dispatch runs have since produced
      seat-shaped output (a breakage item, an unsent irreversible) that
      reached the operator through the digests rather than through any
      queue. The phase stays open on exactly that gap — assembly, not
      shape.*
      *Added v1.9 (2026-09-11, from `review-external-conflict-lifecycle-2026-09-08`,
      F5): the protocol must also say **who declares an inflection when a
      dispatch run commits**. `change-reconciliation.md` makes the Cue human
      and assumes a human at the keyboard when the change lands — which a
      headless run falsifies. Three answers, one to be picked before runs
      commit unattended: (1) runs cannot inflect — anything that would be one
      blocks for the seat; (2) run changes are presumed un-reconciled and
      swept by retrospective reconciliation (scan 4, wired 2026-09-08) as a
      matter of course; (3) a run may raise the cue but not answer it — the
      pre-commit `candidates` advisory already fires, the change lands
      flagged, and the unanswered cue becomes a seat-queue item.
      Recommendation on the record: (3), with (2)'s net beneath it. What does
      not yet exist for (3): a persisted place an unanswered cue goes — today
      it is stdout at 3am. A Phase 3 row because the queue is the seat's; the
      ruling is the operator's.*
      *Ruled v2.0 (2026-09-12, `unattended-cue-carrier-2026-09-12`): (3) with
      (2)'s net, as recommended. The persisted place now exists — `type: cue`,
      `mdllm cues`, and a session-start line that re-lists every open or unraised
      cue until a human answers (`cue-carrier`). This is the first seat-queue
      item with a floor-readable carrier; the queue's *assembly* — one view over
      cues, conflicts, options, irreversibles and breakage — is still this
      phase's open gap, and the cue is the template the others will copy or
      refute. First live reading on the root: 36 unraised since the 27 August
      retrospective.*
      *Ruled v2.2 (2026-09-23, `open-questions-arrive-as-a-prompt-2026-09-23`):
      the presentation half — every seat item emitted as a prompt, options
      with the recommended one first and an explicit skip, a skip deferring
      to the next session and never dismissing. The assembly half stays this
      phase's open gap. Same day the raise became mechanical (`mdllm cues
      --raise`), so the first items rendered in that shape will be
      machine-raised.*
- [ ] **Phase 4 — One full cycle, hands-off, at one radius.** *Pilot ruled
      2026-08-28 (`gates-census-ratified-2026-08-28`): `regulated-qms`, on the
      stated criterion — declared, gap-free, two real runs behind it, one
      closed with attributable acceptance. The dispatcher installs there
      first, tied to a scheduled run in the harness already taking real work
      off the operator. Cross-harness exercise intended immediately after,
      recorded as intent rather than evidence.* Pick a domain
      and run its loop end to end with the dispatcher live: trigger → run →
      outputs → seats. Measure interventions by seat class. Any intervention
      outside the four seats is a defect — route it as a finding into the
      next retrospective, which is the loop debugging itself. *Proposed
      pilot (v1.3): the estate's smallest domain in real weekly use — low
      stakes, live cadence, retrospectives already running; named at the
      ratification sitting, not in this public-root file.*
      **Started 2026-08-29, no cycle yet completed.** The dispatcher is live
      on the pilot and has fired twice; neither run reached a ritual, so the
      cycle count is zero and the intervention-by-seat measurement has no
      data. What the two firings *did* buy is the first real reading of the
      seat classes under automation: run 1 produced one seat-4 breakage
      (generated-index drift in the pilot, since repaired) and run 2
      produced one seat-4 breakage plus one **idled irreversible** — an
      outbound message the run declined to send, which is seat 3 behaving
      exactly as designed. Zero out-of-seat interventions so far, from a
      sample that did no work: the number is true and means almost nothing
      yet, and must not be quoted as if it did.
      **Two build findings the pilot has already paid for** (2026-08-30,
      from the estate reconciliation; neither has a carrier of its own and
      both are small):
      · **The framework's own reasoning prompts address a human reader.**
      `templates/prompts/surface-attention.md` and `session-orientation.md`
      are written throughout for a person who will read and decide — and a
      dispatched session now runs them with nobody there. Raised by the
      pilot domain, which correctly declined to re-author framework
      templates from a domain seat. The question is not cosmetic: a prompt
      that says *surface this to the user* has no addressee in an unattended
      run, and the honest options are a dual-audience rewrite, an
      unattended variant, or a ruling that dispatched runs do not invoke
      them. One sighting; direction genuinely unsettled, so recorded rather
      than built.
      · **A digest pins its definition and launch context but not its
      runtime.** For a qualification record the question "what performed
      this act" wants the agent runtime, model and provider alongside the
      identity — the host already reports all three, so this is a capture
      gap, not a discovery one. Cheap, and worth doing before the record it
      would strengthen is the one an assessor reads.

      **Dead-man answered 2026-09-15 — the loop was silent because it was
      switched off, and the switch left no record.** The trigger fired on
      2026-09-05 and waited ten days for a session at the root. Reading the
      pilot repo: five digests in all (29 August ×2, 30, 31, 1 September),
      every one filed fail-closed before touching a fired trigger; nothing
      since 1 September. Cause, from the operator in session: the job was
      **deliberately deregistered** — the host agent it ran on was refocused
      onto development work at the business's request, and the pilot's tick
      was retired with it. So the trigger's third reading (fired and died
      mid-run) is not what happened, nor its second. A fourth reading the
      trigger did not list happened instead: registered, fired five times,
      then retired by a human act that produced no thing — which is why
      fourteen days of silence were indistinguishable from failure until
      someone asked. The deregistration is a seat-3 act (recoverable, but it
      stops a loop) and it should have left a record the digest home could
      show; that gap is a finding for the next retrospective, not a rule
      written here. **Next, as stated by the operator:** re-host the tick
      on his own machine, launched either by a personal orchestrating agent
      or by a scheduled Codex or Claude Code session — the outside half of
      2b performed again on a second host, which is also the cross-harness
      exercise this phase recorded as intent. The trigger is re-dated to
      2026-09-30 to ask one question: has the tick been re-registered, and
      has a digest been filed by it? The critical path below is unchanged —
      the work path is still proven zero times.

**Critical path, as of 2026-08-29** *(the 2026-08-27 reading — "the only
human-side blocker is the ratification sitting" — is spent: the sitting
happened, the census was ratified, the grant was given, and the tick was
registered)*: the blocker is no longer human. It is that **no dispatch run
has yet reached a ritual.** Both firings were consumed by preconditions in
the worked repo, one of which the contract has since absorbed (the narrow
generated-artifact repair) and one of which is the pilot domain's own to
supply. Phase 4's evidence begins at the first run that works a fired
trigger and closes its digest having done something; everything downstream
of that — the seat measurements, and Phase 5 — waits on it.

*2026-10-07: the work path ran.* Run 3 in the regulatory workspace worked a
fired trigger: it assessed and published an item, re-dated its chase and
filed its digest. Run 5 skipped the engineering workspace because its repo
had DIVERGED from its remote, and its digest said so. That is Phase 4's
first evidence: a run that works a fired trigger and closes its digest
having done something. The work path has now run once, which is a start, not
a cycle; the seat measurements still wait on more runs.
- [ ] **Phase 5 — Seal.** On the census's and cycle's evidence, the seat
      taxonomy and the closed-loop doctrine enter `operating-model.md`
      (operator-gated change to a draft spec expecting exactly this kind of
      convergence). Exposure happens here. Claims stay bounded — routed,
      never eliminated.
      **Judged 2026-08-29: not ready, and the condition is named rather than
      felt.** `operating-model.md` admits doctrine "only on convergence:
      felt independently in more than one live corpus" — its own stated
      razor, which exists precisely to stop a spec growing by design. What
      the last 48 hours produced is one pilot, in one domain, on one host,
      in one harness, whose work path has not executed. That is a *first
      sighting*, not convergence, and a seal taken now would be this spec
      admitting a dimension on the strength of the corpus that invented it.
      **The seal condition, stated so the next session need not re-derive
      it:** the seat taxonomy enters `operating-model.md` when the
      closed-loop shape has been felt in at least one corpus that did not
      author it — a second domain running its own loop and hitting the same
      seat classes, or a second harness exercising the dispatched shape
      (the cross-harness intent already recorded in
      `gates-census-ratified-2026-08-28` as intent, not evidence). Until
      then this plan holds the doctrine and `operating-model.md` stays as it
      is. Recording the non-seal *is* this phase's output for now.

## What This Plan Refuses

- **Autonomy over irreversibles.** No phase moves seat 3 to structure. The
  census may *narrow* it (some gates will prove familiarity in costume),
  but the class is permanent.
- **The completeness claim.** "Mitigated completely" does not survive this
  framework's own doctrine, and a regulated estate rests on that honesty.
- **Automating judgment's content.** The dispatcher schedules invocations;
  it never answers them. Detection mechanical, judgment human — the
  boundary every release this period preserved stays preserved.

## Done When

- [x] The census exists, every gate carries a verdict, and the operator has
      ratified the seat-3 list. *Done 2026-08-28: all twenty verdicts
      confirmed as proposed, no row flipped; the census is `stable`. The
      standing surface is four seats, one push, one feel.*
- [x] The dispatcher launches at least one loop from its own trigger with a
      stated stop condition, in at least one harness.
      *Ticked 2026-12-01 by citation — the loop half is now evidenced.
      Run 3 of 2026-10-07 worked a fired trigger end to end (the day's
      launch logs, `.git/mdllm-dispatch/2026-10-07T00-23-07.log` through
      `2026-10-07T23-31-18.log`). From
      2026-11-06 to 2026-11-23 the real scheduled tick filed daily digests,
      ran a fired intake trigger end to end, and raised and filed a cue
      daily in a pilot workspace (`2026-11-06T15-20-53.log` through
      `2026-11-23T07-30-03.log`). The launch logs are per clone, under
      `.git`, never committed; they are cited by filename only.*
      *Observed 2026-12-01, not ruled: sign-in failures ran 2026-10-21 to
      2026-11-06 (`2026-10-21T08-30-04.log` … `2026-11-06T07-30-03.log`)
      and again 2026-11-24 to 2026-11-30 (`2026-11-24T07-30-03.log` …
      `2026-11-30T07-30-03.log`). On 2026-12-01 the tick ran after the
      operator re-logged in, but exited uncleanly: no `tick ended:` line in
      `2026-12-01T07-30-02.log`, task result 1.*
      *Earlier — half-met 2026-08-29 and deliberately left unticked. The **launch**
      half is evidenced twice: a clock started a session in one harness, the
      stop condition was stated at launch and is refused at composition when
      absent (`mdllm dispatch-payload`), and the payload arrived whole. The
      **loop** half is evidenced zero times: no fired trigger's bound ritual
      has run. The box says "launches at least one loop", and a launch that
      reaches no loop does not tick it. Ticking on the launch alone would be
      the tracking artifact drifting from the reality it tracks.*
- [ ] One radius has run one full cycle with zero out-of-seat interventions,
      or every out-of-seat intervention is routed as a finding.
      *Untouched at 2026-08-29: cycles completed = 0. The two firings are
      not a partial cycle — they are two runs that stopped before the cycle
      began. The "zero out-of-seat interventions" reading of those runs is
      vacuously true and is not evidence for this box.*
- [ ] `operating-model.md` carries the sealed doctrine and this plan's
      remaining content is pointers, not restatements.
      *Judged not ready 2026-08-29 — see Phase 5 for the seal condition:
      the shape must be felt in a corpus that did not author it.*
- [ ] The silence line reads a second source, the last launch's exit from
      the local dispatch log.
      *Added 2026-12-01. Until now this existed only inside the dead-man
      trigger's text (answered 2026-11-06): the silence line reads committed
      digests, so a tick failing at launch and a dead tick look alike. The
      sign-in failures of 2026-10-21 → 11-06 and 11-24 → 11-30 are the
      evidence it is owed.*

## Seat item 2026-10-27 — an owned credential for the tick

Filed by `the-record-holds-unattended` Phase 2c; the operator's to rule,
not this plan's to build. The dead-man answered a third time on
2026-10-27: the tick last filed a digest on 2026-10-15 and died on
2026-10-22 when the OAuth session its harness runs under expired. That is
the second silent stop in three months with the same cause-class — a
credential the operator must renew by hand, from a second framework
checkout the tick runs in. A loop that breathes only while a human's login
is warm pauses exactly when the human does.

What an owned credential would be: an identity that belongs to the
dispatcher host rather than to the operator's interactive session — a
harness API key or service login provisioned for the tick, scoped to the
pilot repos, rotated on a calendar the record carries as a dated trigger,
and revocable without touching the operator's own. What it costs: a paid
or metered key where the interactive session was bundled; a secret on the
host that must be kept out of every clone (`.boundary-terms` names the
class); and a grant that is irreversible in the sense this plan refuses to
automate — once the tick can act without the operator present, every run
is on the operator's standing authority. Why it waits for the seat: that
grant is the operator's, by the plan's own boundary law.

What the floor does meanwhile: since 2026-10-27 `estate-sync` prints one
line at every session start in every clone when the newest digest is
older than twice the cadence the digests show, and `--silence-exit`
returns 5 on it so a scheduled task can ring. Silence is now visible
within a day or two; it is still not the loop breathing.

**Options for the ruling:** (i) provision the owned credential as above;
(ii) keep the operator's session and accept that the tick stops when it
does, with the silence line as the whole remedy; (iii) move the tick to a
harness whose unattended identity is native (a cloud environment with its
own service identity), which `codex-cloud-workspace` sketched and paused.

## Let-go moved to session start — 2026-12-05, on the operator's approval

The operator's purpose for the daily digest, in his words: it is "the
automated let-go mechanism". It finds what is already superseded, finished
or closed off, and at the next session start asks whether those can be let
go. The scheduled run kept failing before it got there. Its launch logs
show sign-in failures (2026-10-21 → 11-06 and 11-27 → 11-30), a run that
hung or was killed (11-24 → 11-26), and a network failure (12-03). On
2026-12-05 the operator approved moving let-go to session start. A present
human needs no unattended sign-in, and session start runs in every harness
and every workspace through `mdllm session-start`.

What was built, reusing what exists and adding no scheduled job:

- The session-start digest's reckoning count is now a **Let go?** list. It
  names the reckoning's mechanical and settled candidates by id, each with a
  few-word reason: the mechanical ones first, then the longest-waiting. It
  shows eight, then "and M more — `mdllm reckon .`". The residue is counted
  but not listed, because it is the operator's ruling, not a let-go. The
  list is bounded so it stays inside the hook channel's budget.
- The digest line and `/orient` (`templates/commands/orient.md`) tell the
  live agent to read each candidate against the record and then ask the
  operator in plain words: "these were found finished — OK to let them
  go?" A yes is recorded as its disposition and closed through
  `mdllm reckon . --close --apply`. A no or a not-yet is a hold, written
  with `--keep`. Nothing new decides anything.
- The dispatcher was not touched. `_dispatcher_drafts` still feeds the
  close when a digest exists, but the close no longer depends on one.

**What the scheduled run still owns.** Let-go has moved, but the
time-driven work has not: the daily check of an external register in the
pilot workspace, and fired triggers in workspaces nobody opens. Both depend
on the clock and on external data, not on a session. The tick stays for
them. Its sign-in route is still **the operator's call**: the three options
in the seat item above stand, now joined by a long-lived harness token and
a cloud scheduled task (research note of 2026-12-05). Moving let-go does not
answer that ruling. It narrows what the ruling is for.

**Left out, deliberately:** applying the mechanical band from a git hook
(option F in the same note). A hook that writes and commits frontmatter on
every commit is a new publication path from the floor. It would apply
dispositions with no one asked, which is the half of let-go the operator
wanted brought to him. In this corpus the mechanical band is empty today,
and session start already lists it first.

## The scheduled run is vendor-neutral — 2026-12-07, the operator's ruling

The sign-in question above is answered by refusing both vendor-locked
options. The operator: the dispatcher "should use whatever we can use
across vendors". Recorded as `the-scheduled-run-is-vendor-neutral-2026-12-07`.

**The shape.** The run splits by what each half needs.

1. *Mechanical half — no model.* Fired triggers, due items and estate
   status are the floor. A scheduler the host already has runs
   `mdllm estate-sync .` then `mdllm triggers . --estate --json --fired-exit`.
   No harness, no sign-in, no tokens; it cannot expire the way the tick did.
2. *Where it lands.* The tool prints and writes nothing. The scheduler
   redirects stdout into the clone's own `.git/mdllm-dispatch/` (beside the
   tick's logs): per clone, never committed, never pushed. Any harness's
   next session can read it. Exit 5 means something fired, the same ring
   code as `estate-sync --silence-exit`, so the scheduler's own notify rule
   is the alert.
3. *Judgement half — any harness's headless mode.* What needs reasoning
   (drafting a ritual, working a fired trigger) is launched through the
   adapter registry's harness choice, never one vendor's path. The existing
   tick (`tools/dispatch/tick.ps1`) is that half and already takes the
   harness as a parameter; it is not run by the mechanical schedule.
4. *External boards.* A check of an external board in one workspace is that
   workspace's adapter and its own schedule entry. Not framework.
5. *Remotes.* By default nothing reaches any remote. Whether CI may push is
   owed (below).

**Built (tests first, `tools/tests/test_scheduled_check.py`):**
`mdllm triggers --json` and `--fired-exit`. The human report and the
default exit 0 are unchanged.

**Scheduler recipes** (the operator's act to register; each is read-only):

- Windows Task Scheduler: a daily task whose action is
  `powershell.exe -NoProfile -ExecutionPolicy Bypass -Command` with this
  command (run from `<estate-root>`):
  `& .\tools\mdllm.ps1 estate-sync .; New-Item -Force -ItemType Directory .git\mdllm-dispatch | Out-Null; & .\tools\mdllm.ps1 triggers . --estate --json --fired-exit | Set-Content -Encoding utf8 .git\mdllm-dispatch\check-latest.json; exit $LASTEXITCODE`
  (`Set-Content -Encoding utf8`, not `>`: Windows PowerShell's `>` writes
  UTF-16.)
- cron (macOS, Linux):
  `30 7 * * * cd <estate-root> && sh tools/mdllm.sh estate-sync . && mkdir -p .git/mdllm-dispatch && sh tools/mdllm.sh triggers . --estate --json --fired-exit > .git/mdllm-dispatch/check-latest.json`
- A CI cron (GitHub Actions shape, not added to this repo's workflows):
  a `schedule:` job that checks out the repository, installs PyYAML, runs
  `python tools/mdllm.py triggers . --json --fired-exit > check.json`, and
  uploads `check.json` as a job artifact. Read-only permissions
  (`contents: read`); no push step. CI holds only the repositories it
  checks out, so the estate-wide walk is a local-scheduler job.

**Built 2026-12-20 (was "Next build"):** session start reads the
newest `.git/mdllm-dispatch/check-*.json` when one exists and names its
fired lines in the digest, so a fired trigger in a workspace nobody opened
reaches the next session in any harness. It joins the silence line's owed
second source (the last launch's exit, Phase 4 above): one reader for the
local dispatch directory, not two. That reader is
`tools/markdownllm/dispatch_inbox.py`, and it reads four things: the newest
check, the last launch log's outcome (the silence line in `estate-sync` now
carries it), result files a background job addresses to the operator, and
the newest committed digest's seat items. Session start prints them as one
bounded *From the last unattended run* section, only when there is
something to say. The result file (`results/<job>-<UTC stamp>.md`, written
through `write_result()`, re-listed until `mdllm dispatch-inbox . --ack`)
is the return path the fortnightly look-back job will use. The tick itself
was not changed: it does not write a result yet.

**Owed rulings (the operator's):**

- Whether a CI run may push to the repository — to commit a digest or file
  a ticket. Until ruled, every recipe is read-only.
- For the judgement half, when it is next wanted: which harness's headless
  mode, and how that harness signs in under the scheduler's user. This is
  the seat item's option (i), now narrowed to the model half only.
