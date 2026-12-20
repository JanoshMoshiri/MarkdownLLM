---
id: learning-loop-substrate-survey-2026-12-20
type: artifact
status: stable
version: 1.0
created: 2026-12-20
origin: synthesised
tags: [verification, independence, learning-loop, floor, gates, harness, rituals, insights, generated-surfaces, survey, blast-radius]
linked_things:
  - id: the-learning-loop
    relation: informs
    notes: "The blast-radius survey behind plan v0.4: every floor check, harness mechanism, ritual and insight read against the verification principle."
  - id: a-promise-holds-only-where-an-independent-check-sees-its-behaviour
    relation: informs
    notes: "Where the substrate meets the principle today and where it does not."
  - id: verification-and-the-learning-loop-2026-12-20
    relation: references
    notes: "The literature test that set the standard each mechanism was read against."
---

# The substrate against the verification principle — survey, 2026-12-20

Four read-only surveys, all pinned to `commit:a698563f58075b1052bd953c37d6510e7bf096bb`
(asserted current before the plan was written from them). Each read one band
against the principle: a mechanism, observing behaviour, with a check whose
errors are not the author's, grounded in outcomes, and out of the author's
reach. The full tables, with file:line for every row, are in
`learning-loop-substrate-survey-2026-12-20-notes/`:

| File | Band | Size |
|---|---|---|
| `survey-floor.md` | Every check in `tools/markdownllm/` that refuses, warns or certifies | ~5,300 words |
| `survey-harness.md` | Hooks, adapters, skills, seat/ticket/watch, honour-system instructions, probe records | ~4,100 words |
| `survey-rituals.md` | 36 rituals and loop stages in spec and code; cue, retrospective, decision and promotion records | ~3,700 words |
| `survey-insights-surfaces.md` | The 161 insights; every hand-written surface that restates a fact owned elsewhere | ~3,700 words |

Key claims were spot-checked by the coordinating session against the code
(the hook route, the cue gate's same-day clause, the pre-commit legs, the
installed hook set, the done-file agreement path, the keep-active count
before and after the 2026-10-17 promotion, the uncited
`execution-independence-is-not-judgement-independence`). Cost: about one
million tokens across the four readers.

## The finding in one paragraph

The checks sit inside the reach of what they check, in three places. **The
tool**: every gate runs `tools/mdllm.py` from the agent's working tree, so an
edited check judges its own commit, and floor code and its tests change
together with no cue and no commit-time test run. **The rules**: several
gates read their strictness, perimeter and subject type from the candidate
commit, and the cue gate is satisfied by the presence of any same-day cue,
walked or not. **The witness**: the operator's agreements, keep-reasons and
residue rulings, and the attestations that a hook ran, are typed by the
agent. Separately, the learning loop is open at verify: nothing anywhere
checks whether a past promotion, decision, refreshed rule or retrospective
action changed behaviour, and the one case with a recorded prediction
(`a-uniform-answer-is-a-dead-judgment`, promoted 2026-10-17) shows
keep-active holds rising after it (63 to 75 across the tree). Already sound:
every rebuild-and-compare check (kernel, domain kernel, doc blocks, indexes),
the workflow-transition check (it reads the definition from HEAD), structural
pins, and the estate imports check.

## Ranked findings across the four bands

1. Floor runs from the working tree; no pinned floor (`.git/hooks/pre-commit:6-11`, `hook_contract.py:158`).
2. Cue gate passes on a same-day cue's existence; status and verdict unread (`touchpoints.py:680-682`).
3. Floor code and tests are not a definition surface; pytest is not a commit-time leg (`touchpoints.py:113`, `precommit.py:50-77`).
4. Merge, cherry-pick and rebase run no hook; `--no-verify` is honour-only; CI runs neither cues nor boundary (`hook_contract.py:300-304`).
5. Operator acts are agent-typed: `done agree --by`, `reckon --keep --reason`, cue verdicts (`done.py:1010-1036`).
6. Execution attestations are self-written and forgeable (`harness_diagnostics.py:197-257`).
7. Loosening switches read from the candidate (`validation.py:1023`, `:1366`, `:1559`); retyping a spec escapes the gate (`touchpoints.py:677`).
8. Fail-open paths: release walk without HEAD's CHANGELOG, close quota when git is unreadable, `MDLLM_UNATTENDED`, `MDLLM_TODAY`, boundary terms absent in every worktree (`release_walk.py:120-145`, `reckon.py:1066`, `boundary.py:52-62`).
9. Release walk accepts `contradiction` as passing and takes its perimeter from the candidate (`release_walk.py:48`, `:110-114`).
10. Close quota counts re-dates as decisions; 39 holds re-dated, all by agent sessions (`reckon.py:797-799`, `:984`).
11. No verify stage at any scale: promotion is presence (`promotion.py:12`); the retrospective has no "did last period's changes help" section; decisions carry no outcome check (59 of 59 confidences are `high`).
12. A spec-promised sampler of cue walks has no mechanism (`change-reconciliation.md:321-325`); 418 answered cues, none walked by a second reader, none overturned.
13. The substrate's own build loop verifies with tests its builder wrote; the universal workflow names no non-author verifier.
14. Harness gates list tool names; terminal, notebook and script routes pass. Harness evidence predates the commit gate and write gate; two README rows overclaim.
15. About 20 insights name a change never made; `execution-independence-is-not-judgement-independence` (2026-08-30, uncited) anticipated the literature test's main amendment. At least 12 predecessors of the new principle are unlinked to it.
16. Three hand-written copies wrong at HEAD (the root AGENTS.md commit-refusal scope and dark-region list; orchestration.md's reasoning-prompts row); seven generation candidates ranked in the notes.

## Assets the plan can reuse

- The Claude Code transcript, written by the harness and already parsed by `done.py`: a witness the agent does not author.
- The Claude/Codex two-seat loop: the only existing source of uncorrelated checking.
- The eval cycle: pre-registered prediction, frozen fixture, pinned model (`eval-cycle.md`, `evals.py`).
- `health.py` outcome series (including the cue not-inflection rate), computed and unused.
- `watch.py`, which reads the remote ref, outside the worktree.
- The workflow-transition check, the floor's one existing HEAD-read reference: the pattern to copy.
