---
id: review-conformance-roadmap-cold-start-2026-11-26-workspace-2
type: artifact
status: evolving
authorship: model-session
version: 1.0
created: 2026-11-26
session: 2026-11-18/28
origin: synthesised
exposed: false
tags: [review, cold-start, conformance-roadmap, gauges, out-of-reach, evidence, metabolism, model-authored]
informed_by:
  - id: conformance-roadmap
    commit: 915518243792ad7f0217fd6c82fa6ce098c29afd
linked_things:
  - id: conformance-roadmap
    relation: informs
    notes: "A fresh agent's cold read of the roadmap at version 1.5, given only the record. Its plan of action was ruled on 2026-11-26, and the roadmap's corrections of 2026-11-28 come from its section B."
  - id: the-remaining-phase-0-rulings-2026-11-26
    relation: informs
    notes: "The operator ruled the review's five-step plan of action, all five steps."
---

# Cold-start review of the conformance roadmap

*Banked on 2026-11-28. Until then it existed only in the session that asked
for it. It was written by a fresh agent with no part in the plan, reading the
record alone at commit `9155182` (roadmap version 1.5, 2026-11-23); its line
numbers are that version's. Two edits were made in banking: absolute paths
are written relative to the repository, and one nested domain's name is
left out. Nothing else is changed.*

*Since it was written:* the operator ruled most of what its section A
lists as unruled, and its plan of action, on 2026-11-26
(`the-remaining-phase-0-rulings-2026-11-26`). The cold pickup was
deferred; retire-by-disuse and moving the map into tools are still
proposals. The roadmap's 1.8 corrects
the errors of fact in points 1, 3, 4, 5 and 6. Point 1's question, what "out
of reach" is anchored to, is still open and belongs to Phase 1.

Startup ran clean and nothing in the repository was created, changed, committed or pushed by me. HEAD was `9155182` at start and at the end (`--assert-head` passed). The plan reviewed is `things/plans/conformance-roadmap.md` (v1.5, 624 lines); "the plan" below means that file.

## A. The state of the work, from the record alone

**What the system is for.** A framework where git-versioned markdown records, checked by a mechanical "floor" (`mdllm`), carry work across handoffs. The operator ruled on 2026-11-23 that the purpose is continuity across every handoff: a new session, a new machine, another vendor's agent. It is explicitly not a claim that a structured record beats a good prompt. The value is the mechanical check, and the floor's concern is the boundary, not what an agent does inside.

**What is decided, and why.**
- **Principle (2026-11-18):** "conformance, not determinism". Every clause of every contract is bound to a mechanical check or to a named human decision. The trigger was finding that the watcher wakes seats without running the floor on the remote, a check believed built.
- **Phase 0 rulings (2026-11-21, recorded 2026-11-23):** the eval gates nothing; every specification stays; tried is told apart from hypothesised; nothing accumulated is cleared by hand before the gauges run; no open plan is closed.
- **Review-catch:** the cross-vendor review question is dropped, `review-catch-on-the-road` is paused at its Phase 5, and `peer-loops`' "eval first" order is lifted.
- **Entry file:** it must open with what the domain is for. Nothing has been changed yet.

**What is proposed but not ruled.**
- The order of work: Phase 1, a thin slice of Phase 7, Phase 5, with Phases 2 to 4 alongside.
- Rules 9, 10 and 11: the three kinds, a new view as a hypothesis, guidance retired only by gauges.
- The baseline commit `6d4e504`, and how a specification's standing is derived.
- The cold-pickup check for Phase 7, retire-by-disuse, and moving the map into tools.
- All six points of the session's critique.
- Whether review-catch closes, and whether the work-continuity ablation continues.

**What is open.** No phase of the plan has started and no acceptance check exists. Around it:
- 33 open loops, 13 high-priority plans stalled past 21 days.
- 26 changed things with no reconciliation cue.
- 6 fired triggers, deliberately left standing.
- No `session-end:` commit since 2026-11-10, with 19 commits since.
- Estate: dispatcher silent 39 days, two clones diverged, two trees dirty, one repository ahead by three, one local-only.

**What comes next.** Finish Phase 0 (the operator's open rulings, and banking the research), then Phase 1's first check, committed alone and approved before building. The plan's own trigger asks on 2026-12-02 whether that happened. `peer-loops` and `the-record-holds-unattended` triggers fire on 2026-11-24.

## B. The review, most serious first

**Verdict.** The principle is sound and "Phase 1 first" holds under both the original and the proposed order. Beyond that the plan is not yet executable: much of it is unruled proposal, its evidence is not in the record, and its central promise, a gauge the worker cannot reach, has nothing to stand on yet.

**1. "Out of reach" has no anchor. This is the riskiest part.**
- Phase 1 (plan lines 270–304) puts the gauge in hooks, floor code, CI and the watcher. A working agent can reach all four: hooks can be skipped, the floor and watcher run from the local clone, and `.github/workflows/validate.yml` sits in the same repository.
- `gh api` returned Not Found for branch protection on `main` and an empty ruleset list. I take that as no protection; I read it through the local login, not the repository settings.
- Today's commits reached the remote within about ten minutes although the root declares `autopush: false`, so whoever commits also pushes.
- CI runs after the push. It reports; it does not prevent.
- The plan leaves "the form the approval record takes" to the operator (lines 302–304), yet rules 1 and 2 (lines 142–147) need that approval from the first commit.
- The only unforgeable form in the record is the operator's signed seat, `things/plans/peer-loops.md` Phase 5 (lines 671–685), waiting on the operator's act since 2026-11-10. The plan maps `peer-loops` to Phases 5 to 7, not Phase 1.
- The plan says "No commit in this estate has a human committer today". `git log` shows roughly 1,000 of 1,100 commits carrying the operator's name as author and committer. The accurate statement is that identity does not distinguish human from agent.
- "Protected paths" includes the floor's code (lines 289–291), which every phase must change, so every build commit would need an approval.

**2. The headline success measure breaks rule 7.**
- Rule 7 (lines 158–162): a field where an agent reports its own behaviour "is a form, not a gauge".
- The count of "things the operator had to tell an agent again" is the gauge for critique 1 (lines 550–551), critique 2 (lines 552–555), Phase 7's check (lines 485–491) and the last "Done When" box. The session counts it about itself. The "four" on 2026-11-23 exists only as that sentence; nothing records what they were.
- The cold-pickup check compares free text with the record. That is a judgement, it measures recall only, and a surface that recites the whole digest passes.
- Rule 11 calls a decision's pinned inputs "the nearest trace" of reading (lines 207–208), and Phase 2 makes `informed_by` mandatory (lines 319–320). The writing agent fills that field in.

**3. The plan contradicts its own rule.**
- The rule (lines 71–72) allows two classes: checked, or a named human decision. Rules 9 and 11 (lines 169–209) add a third, guidance that is hoped to be followed.
- Phase 4 lists five classes including "doctrine" (lines 375–377). The 2026-11-21 ruling withdrew the doctrine set. `things/insights/conformance-not-determinism.md` still names the universal workflow and operating model as doctrine and was not revised.
- Rule 10 says the boundary view "is itself a hypothesis here" (lines 195–199). The purpose section, the order of work and Phase 5's last item are built on it.
- Rule 11 retires guidance when gauges show "no difference in passing with it or without it". That is an ablation. It exists only in Phase 8, and the operator has not said the ablation continues. As written, guidance never retires.

**4. Phase 6 reverses a mechanism built two weeks ago and does not say so.**
- Plan lines 449–450: wakes "carry no content".
- `peer-loops` Phase 1 (lines 548–556) and `standing-watch.md` line 392 built the opposite on 2026-11-10: the wake carries the last three turns and the rule, because emitted content is read.
- Phase 4 of the plan cites that same insight to justify moving the map into tools (lines 381–385).
- No reason for the reversal is in the record. Under rule 10 it should sit beside the built mechanism as a hypothesis.

**5. The evidence is not in the record.**
- The estate survey and the research reports are "local working documents and are not yet committed" (lines 118–133).
- The plan says three reports at line 124 and two at lines 264–266.
- The survey is not in the banking item at all, yet every count in Phase 2 and the "5 of 19" in Phase 1 rest on it.
- Banking is unticked while Phase 1 is proposed first.

**6. One critique rests on misread evidence.**
- Critique 5 (lines 565–569) cites "twenty-six changes with no walk" as the cost of keeping every specification.
- `mdllm cues .` lists the 26: plans, reviews, an eval run and similar records. None is a specification.
- The gate covers only definition-surface types (`tools/markdownllm/touchpoints.py` lines 111–113), and `mdllm reckon . --rates` reports "walks 1 of 1 definition-surface change(s)" for the week.
- So carrying the gate to every repository would not touch this accumulation. The plan itself is among the 26: five changes, seven inbound edges, no cue.

**7. Phase 1 blocks from day one in an estate that is not ready, and says nothing about whether the gauges stay alive.**
- Rule 5 (warn first, count recorded) covers "new rules". Phase 1's checks are refusals, and no first count of how many remotes pass the floor today is asked for.
- `things/plans/the-record-holds-unattended.md` (lines 57–70) records four paused workspaces refusing a one-line commit on 2026-10-25 from framework drift alone. Its Phase 1 is still open.
- A watcher that "wakes nobody" on a failing remote lets one bad commit halt a loop.
- One domain is local-only, so it cannot have a remote backstop.
- The dispatcher has been silent 39 days, and commit `c502b0c` records the published head red for a week unnoticed. A gauge nobody reads is the "believed built" failure again.

**8. "Nothing cleared by hand" suspends the metabolism that exists, and the plan's own alarm.**
- `things/decisions/every-spec-stays-and-gauges-come-before-clearing-2026-11-23.md` (decision 4 and Consequences) leaves fired triggers and open cues standing.
- The retrospective that answers unraised cues is overdue: its trigger fired on 2026-11-16.
- The plan's only dated self-check is a trigger of the same kind (lines 54–58).
- Critique 4 says the bet "carries a date" and gives none.
- Whether a reckoning close or a retrospective counts as "by hand" is not said.

**9. The operator is the gate on everything.**
- The insight says the human-owned layer "is the scarcest resource, so it is kept small". The plan adds a check approval and a diff read per phase, per-rule debt rulings, and a Phase 0 box holding about fourteen open rulings (lines 256–263).
- The proposed order runs five streams at once.
- The record shows the latency: rulings sat two days uncaptured, and the signing key has been owed 13 days.
- Critique 6 names this and offers nothing for it.

**10. The thin slice and the cold pickup are under-specified.**
- The order (lines 222–226) puts a slice of Phase 7 before Phase 5 "on the least contract that can be checked". Neither that contract nor the slice's check is written, and Phase 7's first item requires Phases 5 and 6.
- `things/plans/review-catch-on-the-road.md` (Phase 1 and 2 boxes) built the proposed clean machine with no route to GitHub, repositories with no remote, and two vendors' harnesses. "Carries the work on" cannot pass the remote gauge from there.
- The operator's example ends in a video, which the floor does not check.

**11. Rule 1 and rule 3 collide on one branch.** A failing check "committed on its own" turns the public `main` red. With phases overlapping it stays red, so "a green run" (lines 148–150) cannot mark one phase's close.

**Missing.**
- A threat model: drift or an adversarial agent.
- The credential boundary.
- A budget for the operator's attention.
- How a new floor reaches 19 repositories.
- A stop or fallback condition that is ruled, not proposed.
- Access control and concurrent writers, which `things/insights/agentic-workflow-across-tools-needs-a-mechanically-validated-record.md` (reading 4) names as needed for the widened purpose.

**What to do first.**
1. Close Phase 0. Commit the survey and the research, and get two rulings: the order of work, and what "out of reach" is anchored to. Branch protection with a required check, or the signed seat moved ahead of Phase 1, would each do.
2. Then write Phase 1's watcher check as report-only, with a first read-only count of how many of the 19 remotes pass the floor today.

## C. What the record did not tell me

**Guessed or not found.**
- Which order binds today. The proposed order is unruled and the original is not restated.
- What the research says, and whether there are two or three reports.
- The survey's method, and which five repositories carry the gate.
- Which plan the watcher's remote check was "planned as a phase of". A search of the plans and `standing-watch.md` found none.
- What the four re-told things were.
- Who pushes to the root remote under `autopush: false`.
- Whether the 2026-11-18/23 session is still open elsewhere.
- What "by hand" excludes.

**Contradictions.**
- Three reports against two, and the "no human committer" claim against `git log`, both as in section B.
- `things/conflicts/the-gate-reads-presence-the-spec-promises-the-walk.md` is `resolved` / `superseded`, while its body says an operator ruling resolves it and names none. `the-record-holds-unattended` Phase 4 still calls it open.
- `AGENTS.md` principle 9 says the eval programme "now tests" the open question; the 2026-11-23 decision says the eval gates nothing.
- The digest reports 46 settled; `reckon --rates` a minute later reports 52.
- The plan says it "sits above the open plans". No entry file, README or specification names it, and the digest lists it alphabetically among 33.

**Startup steps run.**
1. `tools/mdllm.ps1 estate-sync .` succeeded across 22 repositories. Side effect: it fast-forwarded one nested domain repository by 30 commits.
2. `tools/mdllm.ps1 session-start .` succeeded: 27,882 characters, kernel trailer present (106 lines, `b1acbd1ea7e3`), no truncation marker.
3. The orient walk was done by hand from `templates/commands/orient.md`, since `/orient` is a slash command. I did not open the four prompt files under `templates/prompts/`.
4. The root has no `skills/` directory, so the kernel's "load the read skill" gate had nothing to load.
5. `mdllm cues .` and `mdllm reckon . --rates` ran read-only.
6. `session-start . --assert-head 9155182…` returned current.
7. One of my own searches timed out walking the nested domain repositories; I reran it with `git grep`. `gh run list` shows recent CI green.

**Files read, all repository-relative.**
- In full:
  - `things/plans/conformance-roadmap.md`
  - `things/plans/review-catch-on-the-road.md`
  - `things/insights/conformance-not-determinism.md`
  - `things/insights/work-set-on-trust-has-nothing-to-check-against.md`
  - `things/insights/a-record-that-only-accumulates-has-no-metabolism.md`
  - `things/insights/agentic-workflow-across-tools-needs-a-mechanically-validated-record.md`
  - the three 2026-11-23 decisions under `things/decisions/`
  - `things/conflicts/the-gate-reads-presence-the-spec-promises-the-walk.md`
  - `templates/commands/orient.md`
  - `.github/workflows/validate.yml`
- In part:
  - `things/plans/peer-loops.md`
  - `things/plans/a2a-conversations-on-their-own-branch.md`
  - `things/plans/the-record-holds-unattended.md`
  - `things/plans/evidence-and-eval-backlog.md`
  - `things/plans/the-reckoning.md`
  - `thing-lifecycle.md`
  - `standing-watch.md`
  - `things/insights/a-check-is-only-as-trustworthy-as-who-controls-its-inputs.md`
  - `things/insights/a-remembered-step-is-a-missing-actor.md`
  - `tools/markdownllm/touchpoints.py`, `watch.py`, `precommit.py`
