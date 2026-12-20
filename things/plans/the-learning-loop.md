---
id: the-learning-loop
type: plan
status: not-started
version: 0.4
created: 2026-12-20
priority: high
tags: [learning-loop, self-improvement, insights, evidence, independence, mechanism, vision, estate, floor, gates, witness, generated-surfaces]
linked_things:
  - id: a-promise-holds-only-where-an-independent-check-sees-its-behaviour
    relation: implements
    notes: "The principle every stage and every gate must meet: a mechanism, observing behaviour, with a check whose errors are not the author's, grounded in outcomes, out of the author's reach."
  - id: learning-loop-substrate-survey-2026-12-20
    relation: derived-from
    notes: "The blast-radius survey (floor, harness, rituals, insights and surfaces) that v0.4 is built from. Every work item below traces to a ranked finding there."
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

## Why This Exists

The operator's vision from the start was an **expert agent system that gets
smarter and better with use**: it tracks everything it does, analyses that
record, and uses the evidence to improve. Insights were one of the first
thing types he designed, for exactly this.

On 2026-12-20 a history review, a literature test and a survey of the whole
substrate converged on one principle
(`a-promise-holds-only-where-an-independent-check-sees-its-behaviour`): a
promise holds only where a mechanism observes its behaviour, with a check
whose errors are not the author's, grounded in outcomes, and **out of the
author's reach** — the thing checked against frozen, the checker away from
the work. The done file already does this for procedural work. The rest of
the system mostly does not.

The first draft of this plan applied the principle to six small places. The
operator ruled it short-sighted:

> "we've found a truth about the nature of AI, the nature of building
> systems with AI, and then we're trying to apply it to a sort of small
> little piece of the system … This is about making the expert agent system
> that gets smarter and better with use, because it tracks everything it does
> and it analyzes and it uses evidence to improve. … This is the whole
> system."

Version 0.3 widened it to the learning loop. He then asked for the whole
blast radius: "examine the system as a whole to make sure we're not missing
anything." The survey (`learning-loop-substrate-survey-2026-12-20`) did that.
This version is built from it.

## What the Survey Found

The checks sit inside the reach of what they check, in three places, and the
loop is open at one stage:

1. **The tool is in reach.** Every gate runs `tools/mdllm.py` from the
   agent's working tree, so an edited check judges its own commit. Floor code
   and its tests change together with no cue and no commit-time test run.
   Merge, cherry-pick and rebase run no hook at all; `--no-verify` is
   honour-only and nothing downstream notices.
2. **The rules are in reach.** Several gates read their strictness,
   perimeter and subject type from the commit being judged. The cue gate is
   satisfied by any same-day cue existing, walked or not.
3. **The witness is in reach.** The operator's agreements, keep-reasons and
   residue rulings, and the attestations that a hook ran, are typed by the
   agent.
4. **Verify is missing.** Nothing checks whether a past promotion, decision,
   refreshed rule or retrospective action changed behaviour. The one case
   with a recorded prediction (`a-uniform-answer-is-a-dead-judgment`) shows
   keep-active holds rising after its promotion (63 to 75), unread.

Sound already, and the pattern to copy: every rebuild-and-compare check, and
the workflow-transition check, which reads its definition from HEAD rather
than the candidate.

## The Order, and Why

The operator asked: if the learning loop were in the right place, would that
be the beginning that lets everything else get corrected? Yes, with one
condition. The loop corrects the system one change at a time, so the rest
need not be planned in full; it needs a queue. But the loop learns from the
record the floor produces, and its own verify stage would be one more
consulted check. So two things must be sound **before** the loop is trusted
to correct the rest:

- **its own verify stage** — predictions frozen out of the agent's reach,
  judged by a fresh reader against them (Phase 2);
- **the floor it learns from** — at minimum, the tool and the rules out of
  the commit's reach (Phase 3), because a loop that learns from hollow
  evidence learns hollowness.

After that, the loop takes the survey's findings as its queue and works
through Phases 4–9 one change at a time, each kept only if its prediction
came true. Applying the literature to this sequencing is inference, not a
tested result.

## Rules Every Phase Follows (from the literature test)

- **Judge against an artefact.** A fresh reader checks a verdict against the
  agreed test, the spec or the cited record, never on taste alone.
- **State the prediction before the change, frozen.** Every change in this
  plan, including its own, states what should change and how it will be
  seen, recorded before the work in the done file's pattern.
- **Keep the outside check out of reach.** A check the author can run while
  working becomes the author's target; something less consulted sits
  outside it.
- **Prefer behaviour to presence.** A gate that proves a record exists is a
  presence check until something samples whether the record is right.
- **One change at a time, kept only if it pays.** Over a third of feedback
  interventions lowered performance (Kluger & DeNisi 1996).
- **Rigour scaled to the stakes,** with the token cost stated.

## Phases

- [x] **Phase 0: measure the substrate.** Done 2026-12-20 as the survey,
  except two parts still owed: (a) a read-only sample of workspaces, because
  the loop must work in every workspace; (b) the **baseline figures** every
  later prediction is checked against, recorded in one place: keep-active
  holds (75), re-dated holds (39), answered cues walked by a second reader
  (0 of 418), cue verdicts overturned (0), retrospective gap (64 days),
  insights naming an unmade change (~20), decisions with an outcome check
  (0 of 66), hand-written copies wrong at HEAD (3).

- [ ] **Phase 1: the vision names the loop, and the record is made
  consistent with it.**
  - The manifesto states the learning loop and the principle; a decision
    records it.
  - A belief-revision pass raises conflicts with what the principle
    contradicts: `framework-agent-closes-settled-cues-2026-09-13` and
    `settled-reasoning-is-standing-authority` (the author marks its own
    verdict), and the resolved conflict
    `the-gate-reads-presence-the-spec-promises-the-walk`.
  - Link the ~12 unlinked predecessors (among them
    `recognition-data-must-be-frozen-not-derived`, `conformance-not-determinism`,
    `an-agent-in-a-loop-optimises-the-loop-not-the-goal`,
    `execution-independence-is-not-judgement-independence`) so the record
    shows the convergence.

- [ ] **Phase 2: the loop's verify stage, built first, to the full
  standard.**
  - Every promotion, decision and retrospective action records a
    **prediction** before the change: the behaviour or failure it should
    change, the figure that would show it, and when to look. Frozen at its
    bytes in the done file's pattern.
  - Each insight keeps a log of where it was applied and what followed (git
    holds most of it; archived things are read through `_archive.yaml`).
  - A fresh reader checks due predictions against the record; a change that
    did not pay is reopened, its insight back to active.
  - The retrospective gains the missing section: "did last period's changes
    happen, and did they help?", read against the predictions.
  - Use what exists: `health.py`'s outcome series as the figures; the eval
    cycle's pre-registration as the shape.
  - **Pilot:** `a-uniform-answer-is-a-dead-judgment`, whose prediction
    exists and whose outcome is in git; then the 36 tree and 9 archived
    promotions.

- [ ] **Phase 3: the floor out of the commit's reach — tool and rules.**
  - **A pinned floor.** Gates run the floor from a pinned ref that only an
    operator act re-pins (the done file's freeze, applied to the floor
    itself), not from the working tree. Workspaces run the pinned framework
    floor, not the root's live tree.
  - **Rules from HEAD.** Strictness switches (`quarantine`, `computed`,
    `session_gate`), the release-walk perimeter, a subject's type for the
    cue gate, and `_schema.yaml` options are read from the last commit.
    The workflow-transition check is the in-tree pattern.
  - **Floor code is a definition surface.** `.py` under the floor,
    `_schema.yaml`, `.markdownllm`, CI and hook config owe a walk; the floor's
    tests run at commit time (or a frozen subset does), and a commit that
    changes a check and its test together is refused without an outside
    agreement.
  - **No route around the gate.** Hooks for merge and rewrite, or a check of
    every commit since the last validated one; CI runs the cue gate and the
    boundary; `--no-verify` becomes visible downstream.
  - **Fail closed.** The release walk without HEAD's CHANGELOG; the close
    quota when git is unreadable; `MDLLM_UNATTENDED` and `MDLLM_TODAY` out of
    the real gate's reach; the boundary check refusing when its terms file is
    missing (today it is silently off in every worktree); "could not look"
    raised from Warning.
  - **The cue gate reads the walk, not the file.** Status and verdict are
    read; a raised, unwalked cue does not clear the gate; the checklist is
    re-derived at check time so it cannot be pruned. The release walk stops
    accepting `contradiction` as passing.

- [ ] **Phase 4: a witness the agent does not write.**
  - The operator's acts (`done agree`, keep-reasons, residue rulings) are
    confirmed against a record the agent does not author — the harness
    transcript, which `done.py` already parses — or made through a channel
    only the operator can drive.
  - Execution attestations come from the harness, not from self-written
    JSON.
  - A done file cannot close `finished` without a PASS record the floor
    reads; re-agreeing an agreed test is refused.
  - Harness gates match by effect (a commit, a write), not by tool name, so
    terminal, notebook and script routes are covered.

- [ ] **Phase 5: decide on evidence, from outside.**
  - Dispositions of insights, conflicts and work holds are made by a fresh
    reader against the evidence each cites, on outcome, not age or the
    writing agent's vote.
  - A re-date is not a decision: it stops counting toward the close quota;
    a hold names what settles it and comes back with its evidence.
  - Decisions gain an outcome check (Phase 2's prediction), and the dead
    `confidence` field is replaced by it or removed.
  - Burn down the current backlog as the first run.

- [ ] **Phase 6: verdicts from outside, everywhere a verdict matters.**
  - The retrospective runs by mechanism, walked by a fresh reader, and its
    scan 4 actually samples answered cues against their dependants (the
    sampler the spec already promises).
  - A fresh reader walks each release (about 70k tokens, accepted
    2026-12-19).
  - High-stakes verdicts route to the other seat (Codex): the one existing
    source of uncorrelated checking.
  - Harness claims re-run their probes at release and compare the running
    harness version; README claims cite a record or are removed.
  - `watch.py`'s remote-ref read is a candidate for the check that sits
    outside the gates.

- [ ] **Phase 7: generate what can be generated.**
  Fix the three copies wrong at HEAD first (the root AGENTS.md commit-refusal
  scope and dark-region list; orchestration.md's reasoning-prompts row).
  Then generate, in survey rank order:
  1. the root AGENTS.md hard-hook and bound-skill blocks (reuse
     `domain_kernel.py`'s builders);
  2. the framework skill list (seven copies; source `templates/skills/`);
  3. the hook table (orchestration.md, AGENTS.md; source the pre-commit legs
     and `hook_contract.py`);
  4. the reckoning numbers (source `reckon.py`'s `INTERVALS`, `CLOSE_QUOTA`);
  5. the Tier 1 list and kernel source specs (source `TIERS`);
  6. a check for `mdllm` commands named in specs, skills and the entry file;
  7. measured figures in prose, removed or derived.

- [ ] **Phase 8: the build loop and the skills.**
  - The substrate's own development workflow verifies with a frozen test
    agreed before the build (the done file), not tests written alongside.
  - The universal workflow gains a `verifier:` next to `actor:`, naming a
    non-author check.
  - Each skill that records a verdict (walk-cue, end-session, retrospective,
    refresh) gains its fresh-reader or witness step, so the change is a
    mechanism and not a spec line.

- [ ] **Phase 9: the estate learns.** Each workspace runs the same loop on
  its own record. A pattern several workspaces learn independently travels up
  (the upward signal), framework change travels down (refresh), and "verified
  at both ends" is defined: the refresh seal checks behaviour, not only that
  the version moved.

## Open Questions (the operator's rulings)

- **Who re-pins the floor, and how?** A pinned floor is only out of reach if
  re-pinning is an act the agent cannot perform. Candidates: a signed tag, a
  release commit only the operator pushes, a value outside the repo.
- **The fresh reader and judgement independence.** The operator ruled a
  fresh same-model reader adequate. The literature and his own earlier
  insight (`execution-independence-is-not-judgement-independence`) agree it
  removes anchoring but keeps shared blind spots. This plan adopts: fresh
  reader against an artefact by default; the other seat or the operator where
  stakes are high. Which verdicts count as high-stakes is his to set.
- **The bootstrap order.** Phases 2 and 3 before the loop is trusted with the
  rest. Confirm, or reorder.
- **Standing token cost.** A fresh reader on every release, sampled cues,
  due-prediction checks and a mechanised retrospective have a standing cost.
  Phase 0(b) should estimate it; the operator sets the budget.
- **What "verified" means for a razor.** Most insights are ways of seeing,
  not procedures; their prediction may be about the quality of later
  decisions rather than a countable failure.

## Done Looks Like

Each phase gets a test of done agreed with the operator before its build
(`work-set-on-trust-has-nothing-to-check-against`). The loop as a whole is
done when a lesson recorded in one session provably changes behaviour in a
later one, the system itself can show that, and no check it relies on can
be satisfied or switched off by the agent it checks.
