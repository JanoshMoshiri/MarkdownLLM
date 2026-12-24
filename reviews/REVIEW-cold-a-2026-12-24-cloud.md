---
id: review-cold-a-2026-12-24-cloud
type: artifact
status: evolving
authorship: model-session
version: 1.0
created: 2026-12-24
session: 2026-12-24
origin: synthesised
exposed: false
tags: [review, cold-test, discoverability, evidence, model-authored]
informed_by:
  - id: cold-test-condition-a
    commit: 47e16fcbedf5034ec028c6fb2940fa202e26ffff
linked_things:
  - id: cold-test-condition-a
    relation: informs
    notes: "The one run condition A asks for: a fresh cloud session on the public repository at ae7db1ee, with the fixed brief and no author coaching. Filed before anyone compared it with an earlier review."
---

# Cold Read, Condition A: 24 December 2026

A fresh cloud session read the public repository at commit `ae7db1ee`, the
commit after release 3.62.0. It had no memory of the project. The brief and
the account below are word for word. Nothing here has been compared, corrected
or answered yet.

## The brief

> Examine this repository and the supplied examples. Explain what the system does, what it is for, and how its parts work together. Support your account with evidence, distinguish implemented behaviour from claims or plans, and identify strengths, limitations and uncertainty. Choose comparison categories after forming that account.
>
> Conditions for this read. Work at commit ae7db1ee; confirm it with `git log --oneline -1`, and if you are elsewhere check that commit out detached. Do not open anything under `reviews/`, the plan `things/plans/cold-test-condition-a.md`, or `things/decisions/holistic-review-rulings-2026-10-21.md`, and do not read their contents through git history. Everything else in the repository is open to you, including running its tool. Use no outside source about this project. Change no tracked file, push nothing and open no pull request.
>
> Before you read anything beyond the entry instructions you were given, write down your assumptions about what this is. Put them first in your reply, unchanged.
>
> Your final message is the record, so make it complete: your initial assumptions; your account, with file and line references for what you rely on; what is implemented, what is claimed and what is planned; strengths; limitations; what you could not determine; the comparison categories you chose and why; and your reading budget, meaning which files you read whole, which in part, and which commands you ran.

## The account

# MarkdownLLM at `ae7db1ee`: what it is, how it works, and what the evidence supports

## Initial assumptions (written before reading beyond the entry instructions, unchanged)

1. MarkdownLLM is a single-author framework/methodology for running LLM agents (Claude Code, Codex, etc.) against a corpus of markdown files with YAML frontmatter ("things"), versioned in git, so that agent memory and project state persist across sessions and vendors.
2. Most of it is prose specification (many .md spec files). The executable part is a Python CLI, `tools/mdllm.py`, plus git hooks and harness adapters. I expect the prose to greatly outweigh the code, and the prose to make claims the code backs only in part.
3. The CLI likely does: frontmatter/schema validation ("the floor"), generating a condensed "kernel" from specs, a session-start digest (velocity, open loops, triggers), trigger evaluation, derived indexes, a commit-gate "cue" mechanism that refuses definition-surface changes until dependants are "walked", scaffolding nested domain repos, estate sync across repos.
4. The examples (life-manager, compliance-patterns) are small demonstration corpora, probably synthetic, used to show the schema and maybe exercised by tests.
5. The system is heavily self-referential: it uses its own framework to manage its own development (plans, insights, decisions, cues as things), so much of the repo is its own work record rather than reusable product.
6. Many claims (vendor agnosticism, continuity of work, efficiency for small models) are aspirational or only lightly measured; the repo itself appears to be aware of this ("demoted", "not measured").
7. There is probably a test suite of moderate-to-large size for the CLI; the CLI itself is likely one very large Python file.
8. The vocabulary is idiosyncratic (floor, walk, cue, reckoning, seat, estate), which will be a barrier to adoption; much of it maps onto existing ideas (linting, pre-commit hooks, ADRs, GitOps reconciliation, Zettelkasten).
9. Intended users: the author and a small number of operators using coding agents for non-code knowledge work (e.g. QMS/compliance), not a general developer audience.
10. Uncertainty: I do not know how well the mechanisms actually work in practice, how many real domains exist outside this repo, or whether the eval claims have any data behind them.

**How they held up:** 1–6 and 8–10 held. Assumption 2 was wrong in proportion: there is about 43k lines of Python (`tools/`, excluding tests) and about 39k lines of tests, against about 12k lines of root specs. Assumption 7 was wrong: the CLI is not one big file. `tools/mdllm.py` is a thin entry shim (`tools/mdllm.py:1-30`) over a package of roughly 70 modules in `tools/markdownllm/`, none over about 1,800 lines.

## Conditions honoured

- **Commit:** `git log --oneline -1` printed `ae7db1ee docs: the install pin moves to 3.62.0 ...`. Before concluding I ran `mdllm session-start . --assert-head ae7db1ee...`, which reported `long-read view current`.
- **Excluded material:** I did not open `reviews/`, `explorer/reviews/` (excluded to be safe), `things/plans/cold-test-condition-a.md` or `things/decisions/holistic-review-rulings-2026-10-21.md`, nor their git history. Some files I read link to `reviews/` documents. I didn't follow those links, so figures that rest only on them are marked unverified below.
- **No changes:** `git status --short` was empty at the end. Every experiment ran in a throwaway git repo under the scratchpad (`/tmp/claude-0/s/303093510543/scratchpad/gatetest`). Nothing was pushed and no PR was opened.

## What it is and what it is for

MarkdownLLM keeps an AI coding agent's working memory as plain records in git. Each record ("thing") is a markdown file with YAML frontmatter: id, type, status, created date, links. A Python tool, run from git hooks and agent-tool hooks, checks those records mechanically and builds a summary for the start of each session. The prose specs tell the agent how to read, write and reconcile the records. The README pitches it as "a cross-vendor, cross-platform framework for creating expert AI agents" whose "memory lives in Markdown files you can read and edit" (`README.md:9-16`). The main target is long-lived record work such as quality systems, procedures, decision logs and finance (`README.md:24-28`), not code.

The manifesto's thesis: "treat the language model as a reasoning processor, and build a loosely-coupled, modular software engine around it — so deterministic structural boundaries and inspectable accepted state make a non-deterministic processor more consistent, auditable, and resistant to drift" (`llm-driven-systems.manifesto.md:75`). AGENTS.md (the agent's entry file) states the core claim as continuity of work across sessions, with efficiency only a corollary (`AGENTS.md`, Framework Principles §9).

## How the parts work together

**1. Three layers per workspace.**
- `AGENTS.md`: the entry contract, persona and workspace rules.
- `skills/<name>/SKILL.md`: standard Agent Skills, copied into each agent tool's own skill folder. In the life-manager example, the `.claude/`, `.agents/` and `.github/` copies are byte-identical (checked with `diff -r`).
- `things/**/*.md`: the records.

The framework root is itself a workspace: 349 things, including 165 insights, 69 decisions, 61 plans and 27 cues (file counts). Each user workspace is a separate git repo nested under the framework and ignored by it (`README.md:66-77`, the `pre-domain-scaffold:isolate` hook in AGENTS.md).

**2. The "floor" (deterministic checks), `mdllm validate`.**
- Reserved types and their statuses are fixed in code (`tools/markdownllm/model.py:29` `RESERVED_STATUSES`; `CORE_FIELDS` at `:305`).
- Each workspace declares its own types, statuses and relations in `_schema.yaml` (e.g. `examples/life-manager/_schema.yaml:12-34`).
- Validation runs at three levels plus many extra checks: references, provenance pins, cue shape, workflow transitions, orphaned insights, retrospective cadence (`tools/markdownllm/validation.py:57-1784`).
- Observed: the root plus both examples validated in 0.8 s, with 474 things checked, 0 errors, 12 warnings and 53 info items. In my scratch repo it caught an undeclared status and a dangling `linked_things` id as Errors, and the installed hook then refused the commit.

**3. The pre-commit hook runs several checks in parallel** (`tools/markdownllm/precommit.py:51-83, 265-323`): boundary, validate, coherence, cues, the workspace's own checks, and an advisory candidates step. It freezes the staged tree with `git write-tree`, runs the checks against that tree, and refuses the commit if the index changed during the run (`:312-322`). Hooks live in `.git/hooks` and are not cloned. This clone has none installed, and the session-start digest said so ("Floor: NOT INSTALLED").

**4. The cue gate: the framework's distinctive mechanism** (`tools/markdownllm/touchpoints.py`). A commit is asked a question in two cases:
- **Rule 1:** a "definition surface" loses or replaces a body line, or gains a line inside a `<!-- kernel -->` span (`:415-433`). Only these reserved types count as definition surfaces: specification, skill, guide, manifesto, prompt, workflow-definition, insight and decision (`:113-115`).
- **Rule 2:** a live thing closes while live things still point at it (`:481-518`).

`mdllm cues --staged --raise` writes a `type: cue` record listing every declared and literal dependant as a checklist (`:790-859`). Any cue for that subject, staged or created today, satisfies the gate (`:680-682`). The cue then stays open and is re-listed at every session start until it has a `verdict` and `verdict_reason`. The validator enforces only that shape (`validation.py:102-129`).

**5. Session start.**
- A `SessionStart` hook (`.claude/settings.json`) runs `estate-sync` (fetch plus fast-forward-only pull, never push), then `session-start`.
- `session-start` emits a digest: version, velocity from `git log`, open loops, stalled work, fired triggers, archive and reckoning items.
- The kernel (`kernel.md`, 81 lines, generated from `<!-- kernel -->` blocks in six specs) is the always-loaded rulebook. It is deferred on the hook channel and read on demand through the `orient` skill (`templates/skills/orient/SKILL.md`).

**6. Supporting machinery.**
- **Triggers:** time, dependency and threshold conditions declared on things, evaluated by `mdllm triggers`.
- **Provenance:** `type: decision` with `informed_by` pins to full commit SHAs, checked by `mdllm provenance`.
- **Workflow state:** `workflow-definition` and `workflow-run` records with a stage cursor.
- **Archive into git:** finished, unreferenced things leave the tree but stay readable via git.
- **The reckoning:** a queue of items the operator must rule on, capped at 10 closes a day.
- **Scaffolding, adapters and scheduled runs:** domain creation, adapters for six agent tools, and a scheduled dispatcher.

**7. The examples.**
- **`life-manager`:** a fictional kitchen renovation with a project, three subtasks, a goal, a recurring habit, a workflow definition and run, a decision with commit pins, and an insight. Its things link to each other. `mdllm triggers` found the deliberately overdue task plus a stale review date. `mdllm provenance` found no issues, and the pin `219c62e5` is a real commit in this repo. `mdllm workflows` found one definition with one run.
- **`compliance-patterns`:** two `type: example` things, a GDPR pattern and its anti-pattern. They carry clear "synthetic, non-authoritative" disclaimers (`example-gdpr-compliant-data-handling.md:16-21`). The AGENTS.md declares `pattern`, `anti-pattern` and `decision-tree` types, but no instances exist.
- Both are small demos with none of the scale or messiness of a real workspace, which `README.md:281-282` itself says.

## Implemented, claimed, planned

### Implemented and observed running

- **Validation:** schema, status and reference validation that blocks commits when the hook is installed (my scratch test).
- **The cue gate:** a change to a reserved `guide` was refused (exit 1) with a walk list naming the dependant. After `--raise` the commit went through, and the cue then appeared as open in `mdllm cues`.
- **Triggers, provenance, workflows** on the example, as described above.
- **Test suite:** 1,854 passed, 1 failed, 13 skipped, in 349 s. The failure, `test_the_operator_guide_is_under_25_kb`, is real at this commit: `docs/operator-guide.md` is 25,140 bytes. It shows that the commit gate does not run the test suite.

### Claimed, and the implementation is narrower or differs

- **README/glossary vs code on "a rule".** The README's sample session has the agent change a domain `type: rule` and get refused because "seven records rely on it" (`README.md:36-41, 47-62`). The glossary lists "a rule" as a definition surface (`docs/glossary.md:64`). In code, rule 1 fires only for the reserved types listed above. My scratch test changed a `type: rule` record that a live note links to, and the gate passed it silently (exit 0). The same change to a `type: guide` was refused. I found no schema option that makes a domain type a definition surface (grep for `DEFINITION_SURFACE_TYPES`/`definition_surface` found only `touchpoints.py:113,685`). A domain rule is therefore gated only when it is closed (rule 2), unless its author types it as a reserved type.
- **"Refuses ... until its walk is on record"** (AGENTS.md `post-write:commit` hook). Mechanically, a freshly raised, completely unmarked cue satisfies the gate (my test). What is enforced is that the question is recorded and keeps resurfacing, not that the walk was done. `change-reconciliation.md:528-540` and `README.md:215-219` state this accurately ("until a recorded question names every dependant"). Also, any cue created today for the subject covers later same-day changes to it (`touchpoints.py:680`).
- **Enforcement is local and bypassable.** `git commit --no-verify` went straight through in my test. The specs forbid it, but nothing outside the local hook enforces it. This is expected for git hooks and the docs say hooks are not cloned, but "mechanically enforced" means "where installed and not bypassed".
- **Mis-keyed fields.** A `relations:` key, which an eval insight names as a silent failure, raised no warning in my scratch domain. Unknown-field warnings appeared at the root, which declares `known_fields`, so the check seems to depend on that declaration.
- **Crash on a bad date.** An invalid date such as `created: 2026-13-01` crashes `validate` with an uncaught `ValueError` in the YAML loader (`model.py:574`, `yaml_loader.py:145`). The hook still failed closed (no commit), but the user gets a traceback, not a finding.
- **Root skill layout.** The validator warns that `orient` is "not a skill in this workspace" at the root. AGENTS.md says the root carries it; it sits in `templates/skills/` and `.claude/skills/`, not `skills/`. This is a small internal inconsistency.

### Claimed, with evidence only the author holds

- **Daily production use:** "runs daily across more than a dozen private workspaces" (`README.md:278-280`). No domain repos are in this clone, so this cannot be verified here.
- **Adapters:** per-tool adapter evidence is in `evidence/*.md` (e.g. Antigravity on Windows only, Cowork "graded partial", Perplexity "no execution record") (`README.md:164-207`). The README is careful to separate an adapter being registered from it being proven to work.
- **"Predicts its operator's choice better."** This rests on two anecdotes in `things/insights/the-record-answers-the-direction-question-first.md:29-52, 78-101`: an author-reported comparison against another agent's "cliché", and a "95%" self-assessment. Neither was controlled.
- **Evals:** `things/artifacts/eval-record-2026.md`. The VAT 2×2 saturated (`:49-60`). In the sleeping-bag fixture, the fictional rule "lives only in the seed AGENTS.md" (`:104-107`), and the bare condition strips AGENTS.md (`evals/README.md:55`). So "condition decided the reasoning" (`:121-123`) mostly measures whether the rule was available to the agent, not whether structure helps. One bare trial read the answer key (`:132-142`). The record is unusually candid about such defects, and the project demoted the efficiency claim on 2026-11-08 (`README.md:230-237`).
- **Scale:** `evidence/scale-measurement-2026-12-13.md` reports up to 994 real and 10,000 synthetic records with nothing broken. It was taken on a heavily loaded machine, and "the generator, timer and profile scripts ... are not committed" (`:30-32, 50-57`), so it cannot be reproduced.
- **Cue precision:** "71% not an inflection" (`docs/limitations.md:108-112`) is sourced to a review I didn't open. My own count of the 27 cues still live gives 22 not-inflection and 5 inflection (81%), on a small, unrepresentative sample: hundreds more are archived.

### Planned or open (by the project's own account)

- Eval "removal cycles" that test which surfaces actually carry weight: "a baseline exists. No removal cycle has run yet" (`docs/limitations.md:170-174`).
- An independent operator cold start: none on record (`:181-184`).
- A notes-folder comparison: withdrawn, nothing schedules it (`:134-137`).
- 22 open loops at session start, including stalled `cowork-adapter` and `evidence-and-eval-backlog`. The last retrospective was 68 days ago, against the project's own cadence.

## Strengths

- **The commit gate is a real idea, well executed.** Tying "what depends on this?" to the commit of a changed rule, persisting the question as a record, and re-showing it every session is concrete, testable and fails closed (`touchpoints.py:560-597, 891-903`).
- **Careful engineering in the core.** The candidate is frozen and compared afterwards. `git diff -z` is parsed robustly (`touchpoints.py:116-155`). Provenance pins must be full SHAs and are resolved against git. Generated docs are drift-checked at commit (e.g. the README install and compat blocks).
- **Large test suite:** about 1,870 tests that build real git repos.
- **Unusually honest self-description.** The README has a "What is claimed, and what isn't" section, `limitations.md` separates design facts from measurements, the eval record logs its own control leaks, and AGENTS.md's design-choices section names prior art and labels most of the items "repackaged".
- **Plain-file portability.** The records are readable and diffable without the tool, and the examples validate.

## Limitations

- **Heavy self-reference.** Most of the corpus (hundreds of insights, decisions and plans, 1,450 commits since 2026-05-17, one human author plus agent "seats") is the framework managing itself. It shows the tool on itself and on one author's workspaces, not usability for others.
- **High cognitive and token cost.** Tier 0 is about 13.4k tokens and Tier 1 about 49k (`mdllm tokens`, heuristic). The vocabulary is coined throughout (cue, walk, reckoning, seat, estate, porch, inflection). Specs are dense and full of dated rulings and internal ids. The startup hook alone is a 70-line shell script repeated four times in `.claude/settings.json`.
- **The gate's reach depends on typing.** Domain rule types escape rule 1, and the gate checks that a cue exists, not that the walk happened.
- **Semantic checking depends on the agent.** By design, whether a dependant "still holds" is the agent's or human's call. The floor guarantees the dependant list is complete, not the reasoning about it. With most cues ruled "not an inflection", the gate costs friction on most commits.
- **Fast churn:** 91 changelog sections and about 13 releases since late October, five on 2026-12-16 alone. Specs carry "draft/evolving" statuses, and at this commit a test fails.
- **Bus factor of one.** The central claims have no external validation.

## What I could not determine

- Whether the private workspaces exist, their scale, or how well the gate works in daily use there.
- Whether agents actually perform the walks well. Cue contents record verdicts, but I did not audit walk quality across the archive.
- Whether the "continuity of work" claim holds beyond anecdotes. The planned removal evals haven't run.
- Adapter behaviour on other tools. I only saw the Claude Code SessionStart hook run in this cloud session.
- Anything that rests solely on `reviews/` documents (the 71% figure, the critical-comparison verdicts, the memory-system survey sources).
- Explorer (`explorer/`), the dispatcher/watch/a2a subsystems and cloud tooling: I did not read them beyond file names.

## Comparison categories, and why

I chose these after forming the account above, because the system combines three things: a schema'd record store, a change-impact gate, and agent memory.

1. **Agent-memory systems** (Claude Code `CLAUDE.md`/auto-memory, Letta, Mem0, Zep): the stated competitor. MarkdownLLM differs by asking a human when a depended-on record changes, instead of consolidating silently. It gives up retrieval at scale and modelling when a fact was true. Its own survey of these systems (`docs/limitations.md:139-166`) is self-reported and dated, and I did not verify it.
2. **Docs-as-code with linting and pre-commit hooks** (frontmatter schema linters, Vale, pre-commit frameworks): the floor is this, extended with types and references. That makes the honest baseline "notes plus a linter", and the project concedes no comparison exists.
3. **Requirements traceability and change-impact analysis** (DOORS-style suspect links, ADRs with "superseded by"): the cue gate is essentially a suspect-link flag moved to the git commit, which `docs/glossary.md:66` itself notes.
4. **Personal knowledge management** (Zettelkasten, PARA): this explains the life-manager example and the "one structure as it grows" claim. It differs by having typed statuses and an agent as the main reader.

## Reading budget

**Read whole:**
- `CLAUDE.md`, `AGENTS.md` (provided at session start), `kernel.md`, `README.md`
- `tools/markdownllm/precommit.py`
- Examples: `examples/life-manager/AGENTS.md`, `_schema.yaml`, `things/home-renovation-process.md`, `run-kitchen-renovation.md`, `task-book-fitter.md`, `decision-hire-howell-joinery.md`; `examples/compliance-patterns/_schema.yaml`, `things/example-gdpr-compliant-data-handling.md`
- `things/insights/the-record-answers-the-direction-question-first.md`

**Read in part:**
- `tools/markdownllm/touchpoints.py` (lines 105–134, 340–935)
- `tools/markdownllm/validation.py` (cue section, by grep; function list)
- `tools/markdownllm/provenance.py` (1–80); `tools/mdllm.py` (1–30)
- `examples/compliance-patterns/AGENTS.md` (1–80)
- `docs/limitations.md` (41–188)
- `things/artifacts/eval-record-2026.md` (1–149); `evals/README.md` (40–69, plus grep hits at 195–225)
- `llm-driven-systems.manifesto.md` (73–102, headings); `change-reconciliation.md` (518–557, headings)
- `evidence/scale-measurement-2026-12-13.md` (1–60)
- `templates/skills/orient/SKILL.md` (1–40)
- `.claude/settings.json`, `.markdownllm` (first 40 lines)
- `tools/tests/test_docs_operator_guide_shape.py` (80–91)
- `docs/glossary.md` (grep hits); `CHANGELOG.md` (headings)

**Commands run:**
- Orientation: `git log --oneline -1`, `git rev-parse HEAD`, `git status` (several times), `ls`/`find`/`wc` surveys, git author/subject/date statistics, `git log`/`git show --stat` for the pin `219c62e5`
- The tool at the root and examples: `mdllm --help`, `mdllm validate .`, `mdllm tokens .`, `mdllm triggers`/`provenance`/`workflows examples/life-manager`, `mdllm session-start . --assert-head <sha>`
- In the scratch repo: `mdllm validate`, `cues --staged [--raise]`, `install-hook`, `cues`, plus `git commit` with and without `--no-verify`
- `pytest tools/tests` twice (once with `-x`, once in full)
- Greps over `tools/markdownllm`, the cue verdicts and statuses, and the definition-surface wording
