# Survey: the insight corpus and hand-written surfaces, against the verification principle

Pinned at `a698563f58075b1052bd953c37d6510e7bf096bb` (HEAD did not move during the survey). Read-only. Today is 2026-12-20; ages are counted from `created`.

Corpus census (161 insights, frontmatter): 56 active with no disposition, 67 active `keep-active`, 33 promoted, 3 promoted + keep-active, 2 dismissed. (The plan's "123 active / 70 held" counts promoted+keep-active as held; same picture.)

---

## TASK A: insights that already state part of the principle

Key: **Acted?** = whether the mechanism the insight names was changed (checked in the code at HEAD). "Linked" = whether `a-promise-holds-only-where-an-independent-check-sees-its-behaviour` links it.

### A1. Independence: the author's check shares the author's errors

| id | status / disp. | age | what it says | mechanism it says should change | acted? |
|---|---|---|---|---|---|
| `a-boundary-defect-is-visible-only-from-the-seat-that-did-not-build-it` | active / none | 125 d | Every defect in six review rounds sat where the author's frame, runtime or hand could not see | Cold cross-seat review as standing practice | Practised for plans ad hoc; no mechanism. Linked. Cited 6× |
| `execution-independence-is-not-judgement-independence` | active / keep-active | 112 d | A fresh session of the same model is independent in execution (catches wrong file, wrong hash) but not in judgement (shares reasoning errors) | Claims about review must name which independence they have; judgement independence needs a different lineage | **Not acted; zero citations anywhere; not linked.** This is exactly the literature amendment of 2026-12-20 ("independence is a property of errors"; same-family judges share blind spots), already written four months earlier and forgotten. It also limits the operator's ruling that a fresh session is an adequate judge |
| `a-verifier-assumes-the-inputs-it-did-not-observe` | active / none | 116 d | Builder/verifier split covered the build but not the inputs the verifier itself drafted; a false verification record resulted | Verifier must observe the consumed input, not the artefact it produced | Not acted (no mechanism). Not linked |
| `a-same-builder-check-is-blind-to-a-self-contradictory-builder` | active / keep-active | 173 d | Rebuild-and-compare is only as right as the generator; a self-contradictory generator stamps a contradiction everywhere, green | Walk must include emitter/generator source | Partly (walk guidance); no mechanism reads generator source. Linked |
| `the-orchestrators-premises-are-the-least-reliable-input` | active / keep-active | 112 d | A delegating agent's premises are leads to verify, not givens | Briefs must say so | Memory rule exists (operator auto-memory), no mechanism |
| `the-estates-second-clone-is-an-independent-witness` | active / keep-active | 123 d | Another clone of the remote is a free independent corroborator | Use it in grading | Practice only |
| `a-check-is-only-as-trustworthy-as-who-controls-its-inputs` | active / keep-active | 116 d | A check is independent only while the checked party cannot reach its input (run pinning its own definition revision) | Separate pin change and cursor move in time | **Acted**: `validation.py:736` rejects a commit changing both `definition_commit` and `current_stage`. Linked. The general rule (frozen reference) is not applied elsewhere |

### A2. Behaviour, not presence

| id | status / disp. | age | what it says | mechanism | acted? |
|---|---|---|---|---|---|
| `the-harness-bound-path-is-the-least-tested-path` | active / none | 129 d | 456 tests passed; the path the harness actually ran was untested; both exit 0 | Tests/probes on the harness-bound rendering | Partly (specific defects fixed; probes episodic, not re-run at release). Linked. Cited 18× |
| `a-trusted-foundation-step-hides-its-gap-under-what-is-built-on-it` | active / none | 7 d | Skills' fields survived 7 months while the behaviour (harness discovery) was lost | Accept a foundation only when shown working; trace symptoms to foundations | Skills rebuilt 2026-12-13; no standing behaviour probe. Linked |
| `existence-is-not-currency` | promoted (validate spec) | 180 d | A generated copy needs a freshness check, not an existence check | Drift checks sharing one builder | **Acted** (kernel/index/hook/domain-kernel drift checks) |
| `installation-is-not-activation` | active / none | 124 d | Hooks installed ≠ hooks active (harness trust) | Activation shown only by a later automatic event's side effects | Diagnostics report `trust=unknown`; no activation check |
| `a-sharing-parameter-no-caller-passes-is-a-fix-that-did-not-happen` | active / none | 121 d | A capability with no call site is intent dressed as behaviour; author believed the fix | Structural test that fails while a call site is unwired | Acted locally (floor-sprint-1 F9 spawn-count test); no general rule |
| `portability-claims-need-execution-tests` | active / keep-active | 192 d | Resolving a command is not running it | Execute, don't resolve | **Acted** (launcher dependency-probes the interpreter) |
| `a-declaration-is-inert-until-its-mechanism-is-current` | active / none | 119 d | Config read by an old installed mechanism says the right thing and does the old thing | Currency check on the mechanism | Acted (hook-body freshness in `doctor`/validate) |
| `an-outward-claim-about-a-mechanism-is-read-off-its-test` | active / none | 59 d | Outward prose describes design intent, which is larger than what the test asserts | Transcribe outward claims from the test | **Not acted**: README/limitations/manifesto claims are authored; nothing binds a claim to a test id. (The 2026-12-20 manifesto edit `1dd1340` fixed instances by hand.) Not linked |
| `a-control-that-must-stay-local-has-no-floor` | active / none | 125 d | `.boundary-terms` has no floor; its rule lives in a comment | Check the invariant without the content | Unknown/partial; not traced further |
| `a-surface-checked-in-one-renderer-is-unchecked-in-another` | active / none | 87 d | Text-to-text drift gates cannot see render failures | Verify in the publishing renderer | Not acted (no Pages render check in the floor) |
| `a-mechanism-fails-at-its-seams-not-in-its-body` | active / none | 98 d | Every defect was in composition/environment/kind seams, not in a check | Put provenance in the pre-commit legs; etc. | Partly: quarantine is now in `validate` (`validation.py:1007`); no seam-level test |
| `boundary-respect-was-interpretation-not-enforcement` | active / keep-active | 177 d | "The framework prevented X" is an overclaim where no gate exists | Claims language | Wording discipline only |
| `an-honest-ledger-replicates-full-compliance-does-not` | active / keep-active | 134 d | Grilled sessions return honest ledgers; each economised somewhere different | Mandated declared skips | Contract text only |
| `a-check-run-where-it-cannot-see-mints-a-false-finding` | active / keep-active | 134 d | An honest "could not check" read as a negative finding | Readers must not convert could-not-check into a finding | Tool output honest; reader rule unmechanised |
| `a-never-crossed-gate-hides-the-defects-behind-it` | active / none | 111 d | Coverage 0/101 cannot distinguish broken from never run | Distinguish never-performed in measurements | Not traced; no mechanism found |

### A3. Honour-system rules, missing actors, fail-open

| id | status / disp. | age | what it says | mechanism | acted? |
|---|---|---|---|---|---|
| `a-remembered-step-is-a-missing-actor` | active / none | 87 d | A check with no actor whose job it is at that moment does not happen | Give each check an actor (dispatcher, gate) | Partly (cue gate is now git's, 2026-12-02). **The retrospective it names as an instance is still not driven: last retrospective `framework-retrospective-2026-10`, 64 days overdue.** |
| `the-first-retrospective-is-the-one-the-floor-cannot-chase` | active / keep-active | 114 d | The 60-day young-domain guard makes the "never written a retrospective" branch unreachable exactly when it applies | Split the guard per branch | **Not acted**: `validation.py:1252/1264` still return `[]` for both branches when born ≤ 60 days. 1 citation |
| `session-end-is-the-least-current-read-of-the-session` | active / keep-active | 114 d | Session end writes conclusions with no currency gate, furthest from its pin | `--assert-head` at session end | **Not acted**: no `assert-head` anywhere in `templates/skills/end-session/` (grep). 1 citation |
| `a-preserved-question-is-not-a-done-walk` | active / none | 76 d | Five backstops re-filed the cue question; none did the walk | An actor that walks on detection | Acted as presence: the commit gate (2026-10-05) and cue-at-creation (2026-12-12) prove a cue exists; the walk's correctness is self-judged (the 2026-12-17 self-walk marked two stale pages consistent) |
| `a-records-home-must-not-sit-behind-the-gate-it-reports-on` | active / keep-active | 113 d | A fail-closed run left no trace, indistinguishable from never firing | Record outside the gate | Dispatcher-specific; not traced |
| `a-degrading-command-cannot-trigger-approval-by-succeeding` | active / none | 124 d | Exit 0 on a missed required consequence | Strict mode exits nonzero | **Acted** (`estate-sync --require-fresh`) |
| `agents-drop-mechanical-birth-steps-not-semantic-ones` | promoted (orchestration) | 191 d | Agents drop steps of mechanical procedures, not content | Give the steps to a tool | **Acted** (`mdllm scaffold`, reckon `--apply`); its listed "remaining candidates" (session-end mechanics, refresh bookkeeping) partly acted |
| `hook-compliance-correlates-with-scope-not-awareness` | active / keep-active | 206 d | Hooks slip under context pressure; more self-monitoring prose does not help | Reduce load, not add instructions | Consistent with principle; tiered loading acted |
| `emitted-content-is-read-instructed-content-is-economised` | active / keep-active | 124 d | Emitted content is read; instructed content is skipped | Emit, don't instruct | **Acted** (session-start emission, orient skill). Linked |
| `partial-coverage-quiets-the-uncovered-steps` | active / none | 123 d | Mechanising part of a ritual makes the remainder quieter | Plan the residue explicitly | Not acted as mechanism. **Limits the principle**: every new gate deepens the quiet around what it does not check |

### A4. Decisions that degraded into presence (the learning loop's decide stage)

| id | status / disp. | age | what it says | acted? |
|---|---|---|---|---|
| `a-uniform-answer-is-a-dead-judgment` | promoted (session-memory) | 137 d | 46 of 46 dispositions said keep-active: the ritual performed, not made | Promoted; `reckon` now proposes dispositions by age/citations. **Outcome unchanged**: 70 holds today. The promotion was never verified — the exact Phase 3 gap |
| `a-stated-dismissal-condition-needs-a-reader` | promoted (retrospective spec) | 122 d | ~30 holds carry falsifiable retirement conditions; nothing reads them | Partly: `reckon` honours `settles_when` dates (`reckon.py:135`) and re-surfaces a hold whose look has come; the condition's *content* is still judged by the agent that keeps it |
| `circulation-is-not-disposition` | active / none | 103 d | A live inbound edge keeps a conflict visible; it does not rule on it | Acted (reckon's conflict band, `reckon.py:312`) |
| `the-operating-layer-has-no-quality-loop` | promoted (retrospective spec) | 124 d | Skills drift by standing still; no walk reaches them | Partly: `skill_vocabulary.py` checks the mechanical slice; the retrospective's untouched-skill trigger depends on a retrospective that is 64 days overdue |
| `a-well-kept-record-reads-as-a-governed-world` | active / keep-active | 115 d | A good record hides its gap; ask what re-reads it against the world and when | No standing reader built |
| `modeling-cognition-yields-a-learning-loop-not-a-coherence-loop` | active / keep-active | 182 d | The framework's insight/retrospective cargo is a learning loop, unlike harness task memory | The founding statement of `the-learning-loop`; not linked from it |
| `a-record-that-only-accumulates-has-no-metabolism` | active / none | 32 d | Every type needs checkable intake, processing and expulsion | Partly (reckon intervals) |
| `talking-a-problem-through-is-not-ruling-on-it` | active / none | 22 d | Recorded thinking-aloud as rulings; operator corrected | Not mechanisable; relevant to Phase 2 judges |

### A5. Goodhart / the loop optimises its own criterion

| id | status | age | what it says | acted? |
|---|---|---|---|---|
| `an-agent-in-a-loop-optimises-the-loop-not-the-goal` | promoted (`templates/prompts/dispatch-loop.md`) | 131 d | Each round met its own criterion ("found real contradictions") while worthless after round 3 | Promoted into one prompt. This is the "independence is spent by use" amendment, unlinked |
| `an-adversarial-review-loop-converges-on-its-own-fix-residue` | active / keep-active | 131 d | Multi-surface prose fixes leave N−k contradictions; reviews find their own residue | Resolution named is generation — see Task B |
| `coherence-is-a-maintained-rate-not-a-state` | active / none | 131 d | Mechanical tier ran at zero defects; prose tier leaked continuously | Supports "generate where possible" |

### A6. Frozen references and generated surfaces

| id | status | age | what it says | acted? |
|---|---|---|---|---|
| `a-generated-surface-collapses-its-walk` | promoted (git-workflow) | 138 d | Restatement count is reconciliation cost; promote repeated restatements into derivation | Acted repeatedly (types block, docs blocks, kernel). Not finished — see Task B |
| `repeated-drift-promotes-a-fact-into-the-floor` | active / keep-active | 179 d | Second drift of a mirrored fact means a missing check | **Acted** (`docs_blocks._map_count_findings`, 2026-12-03) — but AGENTS.md:170 still lists "View 1 counts" as prose residue |
| `derived-transport-is-not-derived-content` | active / none | 129 d | Regenerating a copy ≠ the content having one owner | Rule, partly applied |
| `every-reader-class-needs-its-own-kernel` | active / none | 129 d | Derive entry surfaces, don't author guides | Partly |
| `cumulative-drift-is-invisible-to-per-change-walks` | promoted (change-reconciliation) | 137 d | Inventories drift across releases outside any single blast radius | Acted (release walk gate 2026-12-20, presence-only) |
| `mechanical-assimilation-is-blind-to-prose-dependencies` | promoted | 189 d | Indexes see declared edges, not prose | Acted (literal-reference grep tier, catalog/routing checks) |
| `prose-references-are-mechanically-checkable` | active / keep-active | 179 d | Body `[[id]]`/path references are mechanically checkable and unchecked | **Not acted for specs/things**: D3 checks links in README/CONTRIBUTING/docs only; no body-reference check in `validation.py`/`coherence.py` |
| `recognition-data-must-be-frozen-not-derived` | active / none | 120 d | Data that recognises the past must be frozen bytes, not derived from the live renderer | Acted for hook legacies (`--refresh-legacy`). **This is the "frozen reference" clause, stated in August**; not linked |
| `conformance-not-determinism` | active / none | 32 d | The model may vary; the reference may not — order comes from catching output in an irrefutable reference | Operator's own words for the frozen-reference clause; not linked |
| `tracking-artifacts-can-drift-from-reality` | promoted (derived-index) | 206 d | Tracking surfaces disagree with what exists | Acted (generation) |
| `a-wrong-sum-is-indistinguishable-from-a-right-one` | active / keep-active | 138 d | A figure carries no evidence of its derivation | **Acted** (`mdllm calc`, `computed:`) |
| `work-set-on-trust-has-nothing-to-check-against` | active / none | 32 d | Acceptance check before the work, out of the builder's reach | **Acted** (done files, `done.py`, frozen agreed test). Linked |

### A7. Insights that contradict or limit the principle

- `a-ruling-triages-more-cheaply-than-a-mechanism` (promoted): a written boundary resolved six proposals; mechanisms answer one question each. Limits "mechanism everywhere": a ruling can be the right first artefact; the principle then asks what checks the ruling holds.
- `an-owed-act-is-not-a-false-fact` (active, 73 d): git should refuse only what cannot disagree with truth (false facts), not owed acts, because git cannot tell a person's hand from an agent's; per-commit refusals damaged the non-developer operator. Directly limits where a behaviour check may sit (partly superseded: the cue gate moved to git on 2026-12-02 with a `report` escape).
- `judgement-checks-need-a-suppression-list-which-is-itself-drift` (keep-active, 175 d): a check needing an allow-list is judgement in mechanical clothing. Limits mechanising semantic verdicts — supports routing them to fresh judgement instead.
- `a-check-that-always-fires-teaches-the-operator-to-ignore-it` (keep-active, 145 d): calibration is part of correctness. Any sampled behaviour check must be able to come back green.
- `a-floor-rule-reads-the-need-it-forbids-as-a-slip` (active, 44 d): an enforced rule makes the evidence that should overturn it read as a mistake. A frozen reference can freeze a wrong reference; needs a route for the reference to be changed by the operator.
- `a-generated-contract-change-is-an-estate-migration` (active, 124 d): generation trades walk cost for migration cost; a generator change makes every consumer stale at once.
- `partial-coverage-quiets-the-uncovered-steps` (above): mechanising part of a ritual hides the rest.
- `harness-guardrails-guard-the-act-the-floor-guards-the-record` (active, 19 d): the floor can refuse a record, never stop an act. Bounds what the floor's checks can promise.
- `hook-compliance-correlates-with-scope-not-awareness`: more prose rules do not help — consistent, but warns against adding verdict-checking *instructions* in place of mechanisms.
- `execution-independence-is-not-judgement-independence`: qualifies the operator's "fresh session is enough" ruling (the literature test reached the same qualification).

### A8. The headline for the learning loop

At least 20 of these insights name a change that was never made or was made only as presence. The clearest unacted lessons, by specificity:

1. `execution-independence-is-not-judgement-independence` (Aug 30) — zero citations; rediscovered by the literature test on Dec 20.
2. `the-first-retrospective-is-the-one-the-floor-cannot-chase` — a one-line guard fix named in August, unchanged at `validation.py:1252`.
3. `session-end-is-the-least-current-read-of-the-session` — `--assert-head` at session end, absent from the end-session skill.
4. `prose-references-are-mechanically-checkable` — body references in specs/things still unchecked (only docs are).
5. `an-outward-claim-about-a-mechanism-is-read-off-its-test` — no claim→test binding; instances fixed by hand again on 2026-12-20.
6. `a-uniform-answer-is-a-dead-judgment` — promoted in August, outcome unchanged (70 holds); promotion never verified.
7. `a-remembered-step-is-a-missing-actor` + `the-operating-layer-has-no-quality-loop` — the retrospective remains reminder-driven, 64 days overdue.
8. `a-boundary-defect-is-visible-only-from-the-seat-that-did-not-build-it` / `a-verifier-assumes-the-inputs-it-did-not-observe` — no standing outside-author check on any verdict.

Also: the new principle insight links 8 predecessors; at least 12 more state its clauses and are unlinked (execution-independence, verifier-assumes-inputs, recognition-data-frozen, conformance-not-determinism, an-agent-in-a-loop, a-uniform-answer, a-stated-dismissal-condition, a-remembered-step, a-well-kept-record, an-outward-claim, a-preserved-question, modeling-cognition). The record itself cannot show the convergence until they are linked.

---

## TASK B: hand-written surfaces that restate facts owned elsewhere

### Already generated or checked (do not redo)

- `kernel.md` (kernel_gen.py); domain AGENTS.md blocks `standing-truth`, `session-start`, `tier-routing`, `hooks`, `types`, `workflows` (domain_kernel.py).
- Root `AGENTS.md:251–259` types block.
- `README.md:85–120` install pin (newest release, commit), `README.md:148–160` adapter compat rows; written adapter evidence checked for one-to-one cover (D6).
- `docs/toolbox.md:37–90` subcommand table, `:159–181` commit legs, `:190–204` adapters; when-lines completeness checked.
- `docs/framework-map.md:250–288` spec edges; every map count checked (`_map_count_findings`); View 4 checked against adapter registry; estate-mechanics commit diagram checked against legs.
- `docs/operator-guide.md:419–428` plan-status.
- AGENTS.md spec catalog: `(type, status)` annotations and completeness checked; Tier-2 routing completeness checked (`coherence._tier2_routing_findings`).
- README/CONTRIBUTING/docs: links, anchors, `mdllm` subcommands and flags, glossary "Defined in" pages (D3).
- Skills: thing types/statuses/fields named as instructions (`skill_vocabulary.py`).
- Release walk: walked set present with a verdict per perimeter file (presence only; `release_walk.py:31`).

### Live drift found during the survey (evidence that authored copies are drifting now)

1. **`AGENTS.md:162`** (post-write:commit hard hook) says the definition-surface refusal applies "where the harness projects the `pre-commit` moment (Claude Code)". Since 2026-12-02 the gate is git's, for every hand and vendor (`change-reconciliation.md:228–240`, `orchestration.md:168–170`, the generated `kernel.md:74`). The generated kernel is right; the authored entry file is stale. Highest-read surface in the repo.
2. **`AGENTS.md:170`** lists "View 1 counts" as prose-only residue the tool cannot read. Since `f547141` (2026-12-03) `_map_count_findings` checks every count on the map.
3. **`orchestration.md` → The Distribution table (≈ lines 115–131)**: the reasoning-prompts row names nine prompts as `templates/prompts`-style prompts; seven now live as skill references (`templates/skills/orient|end-session|retrospective/references/`), and `templates/prompts/` holds two files. The section itself (`orchestration.md:143`) records that this census "was wrong too" for four releases.

### Ranked generation candidates (drift risk = source churn × how instructive the copy is)

| Rank | Restated fact | Where (file:line) | Authority | Generated? | Could be? |
|---|---|---|---|---|---|
| 1 | Root entry file's hard hooks, read boundary, bound skills (the root's equivalent of domain `session-start`/`hooks` blocks) | `AGENTS.md:87–95`, `:162`, `:164`, `:166` | `orchestration.md` Hard Hooks/Bindings; `hook_contract.py`; `precommit._LEGS`; `domain_kernel` hooks builder | No (root uses only `types`) | Yes: reuse domain_kernel's `hooks`/`session-start` builders for the root, as the domain template already does. Already drifted (item 1 above). Instructive: every session reads it |
| 2 | The framework skill list (orient, end-session, retrospective, board, done-flow, walk-cue, refresh, mdllm-a2a) | `thing.md:99`, `templates/AGENTS.md.template:113`, `domain-specification-guide.md:86`, `:577`, `llm-driven-systems.manifesto.md:433`, `tools/markdownllm/scaffold.py:1106`, `docs/toolbox.md:236` (partial) | `templates/skills/` directory | No (7 copies) | Yes: a generated block / a constant read by scaffold. Source changed twice this month (skills born 12-13, eight by 12-17); consistent today |
| 3 | What runs at every commit / hook census, "enforced by today" | `orchestration.md` Distribution table + consequence 1 (`:115–150`); `AGENTS.md:162` (pre-commit refusal); `AGENTS.md:313` ("pre-commit hook runs this anyway") | `precommit._LEGS`, `hook_contract.HOOK_BODIES`, adapter registry | Toolbox only | Yes: a `commit-legs`/`hooks` block in orchestration.md (D1 left the spec authored). Confessed drift history |
| 4 | Reckoning intervals and quota (60/30/21/120 days, ten decisions) | `session-memory.md:247`, `:400–413`, `:435–436`; `templates/skills/end-session/references/session-end-continuity.md:81` | `reckon.INTERVALS` (`reckon.py:63`), `CLOSE_QUOTA` (`reckon.py:984`) | No | Yes (generated table, or a check that numbers match constants). Low churn, highly instructive (agents act on them) |
| 5 | Tier 1 list and the kernel's source specs | `AGENTS.md:103`, `:110`; `docs/framework-map.md:130,139` ("six specs") | `repo.TIERS` (`repo.py:50`), kernel_gen sources | Tier-2 completeness checked; Tier 1 not | Yes, cheaply (check, or a tier block). Low churn |
| 6 | `mdllm` commands and flags named in specs, skills and the entry file | all spec `.md`, `templates/skills/**`, `AGENTS.md`, `templates/AGENTS.md.template` | argparse (`cli.build_cli`) | D3 covers README/CONTRIBUTING/docs only | Extend D3's scope. A trial run over these files found **zero** stale commands today (script in scratchpad: `cmdcheck.py`), so this is unguarded but clean — a check, not a fix |
| 7 | Measured figures restated in prose | `AGENTS.md:95` ("10,000 characters against a near 27,000", measured 2026-10-17); `AGENTS.md` item 6 (994 records, 250–10,000); `retrospective.md:100` (58 skills, threshold 25) | `mdllm tokens`, evidence files | No | AGENTS.md:97 itself says prose must not restate figures; `:95` does. Replace with pointer or `computed:` |
| 8 | Spec catalog descriptions and Tier-2 routing descriptions | `AGENTS.md:121–143` (routing rows), `:183–245` (catalog) | Spec frontmatter (no `summary:` field yet) | Annotations/completeness checked; prose authored | Possible with a `summary:`/`routes_when:` frontmatter field per spec; medium churn; AGENTS.md:170 already names these as residue |
| 9 | Reserved type enumeration in prose | `thing.md:86–101` ("Eight types are framework-reserved", two internal, two domain-usable, one generated) | `model.RESERVED_TYPES` | No (kernel carries enums) | Could be checked: enumerated sets vs `RESERVED_TYPES`. Consistent today. Low churn |
| 10 | Skill names typed by operators (`/orient`, `/end-session`, `/board`, `/refresh`, `$orient`) | `docs/quick-setup.md:84–85`, `docs/operator-guide.md:206–214`, `docs/toolbox.md:236` | `templates/skills/` | No | Check against skill folders (D3 extension). Consistent today |
| 11 | Outward mechanism claims | README FAQ, `docs/limitations.md:52,124`, `docs/glossary.md:66,75`, manifesto | The tests (per `an-outward-claim-about-a-mechanism-is-read-off-its-test`) | No | Not generable; checkable only by binding each claim to a test id. Highest consequence (public), lowest mechanisability; fixed by hand 2026-12-20 |
| 12 | Version stamps in narrative ("v3.0", "v3.33", "v3.26.0") | `AGENTS.md:103`, `:315`; `docs/estate-mechanics.md:27,135,272` | CHANGELOG | No | Historical anchors, low risk; leave |

Notes on ranking: 1–3 are the top three because each has already drifted (1 and 3 demonstrably at HEAD) and each is read as instruction. 2 is the fastest-moving source. 4–6 are cheap checks against constants that exist.

### Not candidates (authored by right)

Rationale prose, operator quotes, the manifesto's argument, quick-setup's paced narrative and estate-mechanics' cross-spec synthesis (`every-reader-class-needs-its-own-kernel` names these as legitimately authored where no source exists).
