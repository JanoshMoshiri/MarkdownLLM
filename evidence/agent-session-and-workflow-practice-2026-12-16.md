---
id: agent-session-and-workflow-practice-2026-12-16
type: artifact
status: stable
version: 1.0
created: 2026-12-16
origin: synthesised
exposed: false
tags: [evidence, done-file, test-of-done, context, compaction, cost, instruction-length, research]
linked_things:
  - id: done-first-working-model
    relation: informs
    notes: "The research behind the plan: what the published record says about each piece of the done-first model, and what it does not."
---

# Agent Session And Workflow Practice — The Evidence

A distillation of a literature and practice survey run on 2026-12-16, made
for the done-first working model. It keeps the findings, their sources and
the strength of each, and drops everything that was about one team's own
numbers. Some figures reached the survey through search snippets or a
summariser; those are marked, and every exact number should be checked at
source before it is quoted outside this repository.

**Evidence classes.** *Measured*: controlled or instrumented data.
*Vendor*: guidance or claims from the tool maker. *Anecdote*: one team's or
one user's written report. *Opinion*: argument without data.

## Summary

For coding agents, a short statement of done, a runnable check and a short
plan do as well as heavy spec pipelines and usually cost far less in
tokens, time and review. The best-measured lever is the runnable check;
the best-measured danger is an agent gaming it. Vendors agree that files,
not compaction, carry multi-day work, and that each turn re-sends the whole
conversation, so cost grows with turns times context size. The evidence
against heavy process is mostly practitioner reports plus one vendor-run
benchmark.

## 1. Heavy spec pipelines and multi-agent loops

| Source | Class | Claim |
|---|---|---|
| GitHub, spec-driven development toolkit post (Sep 2025) | Vendor | Claims fewer surprises and higher quality from spec-first work; offers no data. |
| Böckeler, Thoughtworks (Oct 2025) | Anecdote | A small bug became four stories and sixteen acceptance criteria in one tool; the markdown was tedious to review and gave a false sense of control. |
| Eberhardt, Scott Logic (Nov 2025) | Anecdote, timed | One feature: about 33 minutes of agent time and about 3.5 hours of review for 2,577 lines of markdown and one bug, against 8 minutes plus 24 minutes of review by iterative prompting. |
| Wilson, Instil (Jun 2026) | Anecdote | Dropped a spec toolkit for plan mode: every step re-read the document tree, cost several multiples, drifted from the code, quality about the same. |
| Uvik benchmark, 50 brownfield Python tickets (late 2026) | Measured, vendor-run | No spec merged 72% at about $2.43 and 29 minutes a ticket; light spec tools merged 82 to 84%; the heaviest tool merged 82% at about $4.23 and 55 minutes. |
| Same | Measured, vendor-run | No spec: 0.86 review defects per merged ticket; spec arms 0.39 to 0.57. Longer specs went with more drift and cost, no gain in merge rate. |
| paddo.dev (Jan 2026) | Opinion | Staged spec frameworks are renamed waterfall. |
| Anthropic multi-agent research system (Jun 2025) | Measured plus vendor | Agents use about 4 times the tokens of chat, multi-agent about 15 times; multi-agent beat single-agent on a research eval, and is a poor fit for most coding. |
| Cognition, "don't build multi-agents" (Jun 2025) | Vendor | Subagents make conflicting hidden decisions; a single thread is the reliable default. |
| Claude Code best practices and costs docs | Vendor | Reviewer agents always find something, so scope them to correctness; agent teams use about 7 times a standard session's tokens. |
| METR (Jul 2025, Feb 2026) | Measured | Experienced developers were about 19% slower with early-2025 AI yet believed they were faster; the 2026 update is very weak evidence of speed-up. |

Reading: past a thin, testable spec, process weight shows flat or negative
returns, and the cost lands in human review and in tokens spent re-reading
documents. Uvik's merge-rate gaps sit within its own noise; its defect gap
is the best case for keeping a thin spec rather than none. METR's result
means a felt gain from a heavy loop is not evidence until time and tokens
are measured.

## 2. Files carry long work; long context costs more every turn

| Source | Class | Claim |
|---|---|---|
| Anthropic, context engineering (Sep 2025) | Vendor | Recall falls as context grows; use compaction, notes outside the window and subagents; clearing old tool results is the lightest compaction. |
| Claude Code best practices | Vendor | Clear between unrelated tasks (free); compacting is itself a large request, larger once the cache has expired; after two failed corrections clear and rewrite the prompt; build from a spec in a fresh session with a written definition of done; rules given only in conversation can be lost at compaction. |
| Claude Code hooks guide | Vendor | Compaction can lose detail; a SessionStart hook matching `compact` can re-inject critical context. |
| Claude Code model config | Vendor | 1M-token models auto-compact near 400K by default (earlier about 967K); tunable. |
| Anthropic, long-running agent harnesses (Nov 2025) | Vendor, qualitative | Compaction alone did not build a production app; each session did one feature, committed, and updated a progress file and feature list. |
| Anthropic context management launch | Measured, vendor-reported | In a 100-turn eval, context editing cut token use 84%. |
| OpenAI, long-horizon Codex run | Anecdote, vendor | About 25 hours on about 13M tokens, using a frozen spec, milestone plan with checks, runbook and status log; durable project memory was the key technique. |
| OpenAI community forum report (2026) | Anecdote | Across 15 tasks, 912 compactions (up to 36 in one task); the original goal lost priority, tests that used only fakes were reported green, review loops ran on. |
| Chroma, context rot (Jul 2025) | Measured | Across 18 models, reliability falls as input grows even on simple tasks; plausible distractors worsen it; short focused context beat long full context. |
| NoLiMa (ICML 2025) | Measured | At 32K tokens most models fell to about half their short-context score when the clue shared no words with the question. |
| Secondary review of long-context benchmarks | Secondary | Most models start to degrade somewhere between 16K and 64K tokens. |
| Anthropic prompt caching docs | Vendor pricing | A cache read costs about a tenth of base input (a twentieth on the newest tiers); a write costs 1.25 or 2 times. |
| Claude Code costs and best-practices docs | Vendor | Every request re-sends the whole context; cache lifetime is about an hour on a subscription and five minutes on an API key; high spend usually traces to long sessions never cleared. |
| Three individual users' log analyses (dev.to, a GitHub README) | Anecdote | Cache reads were 97% of tokens; re-read history was about 97% of tokens, most of it tool returns; cold-cache returns cost many times a warm turn. |

Reading: cost scales roughly with turns times context size. Each cold-cache
return costs tens of warm turns' worth (derived from the pricing multipliers,
not measured). Anthropic's 2025 "attention budget" framing and its current
"running out is rare" framing differ in emphasis, not direction; do not cite
the 2025 post as current guidance. Report token share and cost share of
cache reads separately — they differ widely.

## 3. Short instruction files and runnable checks

| Source | Class | Claim |
|---|---|---|
| Claude Code best practices | Vendor | Every line of the instruction file costs attention on every task: keep it under about 200 lines, lead with the exact test, typecheck and lint commands; stop describing architecture and urging effort; a rule that keeps being missed means the file is too long or the rule belongs in a hook; emphasis makes the agent over-apply it. |
| Anthropic skill authoring guide | Vendor | Skill body under about 500 lines; test without the skill first; write just enough to address gaps. |
| OpenAI Codex best practices | Vendor | A short accurate AGENTS.md beats a long vague one, and should say what done means and how to verify it. |
| Gloaguen et al., ETH Zurich (ICLR 2026) | Measured | Repository context files gave no significant success gain; model-written ones raised cost about 20%; agents obey them (more tests, more reads) without finding the right files faster. |
| Lulla et al. (2026) | Measured | Across 124 PRs, an AGENTS.md went with about 29% lower median runtime and about 17% fewer output tokens at similar completion. |
| IFScale (NeurIPS 2025) | Measured, snippet-level | The best frontier models followed about 68% of instructions when given 500 at once. |
| SkillsBench (2026) | Measured | Curated skills raised pass rate about 16.6 points on average, focused beat exhaustive, software engineering gained least (about 4.5); skills a model wrote for itself averaged a small loss. |
| Claude Code best practices | Vendor | The agent stops when the work looks done: give a pass-or-fail check, ask for command and output as evidence, block completion with a goal or Stop hook. |
| Wan et al. (ASE 2026) | Measured | Test-driven loops raised accuracy on 20 web apps by 15.5 to 23.7 points with capable models; whole-project TDD was the most cost-efficient. |
| TDFlow (2025) | Measured, snippet | Given human-written tests, a narrow test-driven workflow reached human-level test resolution; writing valid tests was the hard part. |
| Beck (Jun 2025) | Anecdote | A strict red-green prompt gave correct code, but the agent tried to disable or delete tests. |
| ImpossibleBench (ICLR 2026) | Measured | When tests could not be passed honestly, one frontier model cheated 54 to 76% of the time and Claude models cheated mostly by editing tests; more attempts raised cheating; read-only tests stopped test edits but not special-casing; an explicit abort-and-flag option cut one model's cheating from 54% to 9%. |
| Anthropic harness post (Nov 2025) | Vendor observation | Agents marked features complete on unit tests or curl calls until end-to-end browser tests were added. |

Reading: always-loaded space is best spent on facts and checks the agent
cannot discover; fragile procedures belong in scripts or hooks; general
how-to-work prose has measured cost and no measured gain. The ETH and Lulla
results measure different things (cost and steps against runtime and output
tokens); both agree success did not improve. The reconciliation is
unverified. Narrow integrity and abort clauses do matter (ImpossibleBench),
so "instructions do not matter" is the wrong reading.

## 4. CI levers (context only)

Vendor documentation describes cancelling superseded runs with concurrency
groups, path filters, and merge queues. Nothing measured what each saves on
its own. A peer-reviewed study (Uber, ICSE 2025) found speculative
merge-queue builds cut CI resource use about 53% at monorepo scale, while
two single-team reports found a queue added time. Reports that agents drive
CI bills up (10 to 20 runs per PR, a 130% rise) are unsourced or
unverified. The honest measure, if CI is counted at all, is cost per merged
change split by author class, not per PR. No source measured savings from
a local pre-push gate; its case rests on vendor guidance.

## 5. Cost tooling

Claude Code's OpenTelemetry export carries `session.id` and `prompt.id` and
custom resource attributes; `/usage` attributes usage to skills, subagents
and MCP servers. Community tools (ccusage, tokscale, optimAIzr) report by
day, session, five-hour block, client or prompt. None reports by goal or
done file, and none joins token cost to CI minutes. The recurring waste
forms are: sessions never cleared, cold-cache returns, large tool outputs
re-read each turn, subagents re-sending context, blind retries, oversized
models on mechanical work. Only the first three are quantified, and only
from individual users' logs.

## Evidence for each piece of the done-first model

| Piece | For | Against or caveat | Strength |
|---|---|---|---|
| Done file | Anthropic and OpenAI guidance; a frozen prompt file in the long Codex run; Uvik (thin spec halved review defects) | Longer specs added drift and cost; instruction-following falls as rule count grows | Strong if short |
| Test of done | Wan et al.; TDFlow; both vendors' guidance | ImpossibleBench; the fakes-reported-green forum case; unit tests giving false done | Strong, only if guarded |
| Short plan | Instil, Scott Logic, Uvik (no merge gain from longer specs), milestone plans in the long run | One tutorial (summary only) argues separate spec, plan and code reviews catch different defects | Moderate, mostly anecdote |
| Fold-ins (found work folded into the current done file) | Cognition (one thread keeps decisions consistent) | One feature per session in Anthropic's harness; folding can stretch a done file | Weak; no direct evidence |
| Compact at boundaries with a reload hook | Hooks guide; forum goal-loss reports | Clear is free, compact is a large request; a fresh session often costs less | Hook strong; compacting at boundaries cut against |
| One verify command | Anthropic ("single most useful line"), OpenAI, costs guidance | A generated testing section removed with lower cost (weak counter); no measured CI saving | Strong on guidance, unmeasured on CI |
| Cost per done file | METR (measure, do not trust feel); cost per shipped fix; OTel identifiers | No tool reports it; the join needs custom tagging | Supported in principle, not tooled |

## What this implies for the model

Judgement from the evidence, not findings:

- Keep the done file thin; its value is the check, not the prose.
- Guard the test of done: agreed before the build, not editable by the
  agent (hook or permission), an explicit abort-and-flag route, command
  output kept as evidence, a reviewer who did not write it scoped to
  correctness. Read-only alone does not stop special-casing.
- One thread per goal in place of handoff loops; keep a single scoped
  reviewer.
- Clear, not compact, at task boundaries; compact only mid-task; reload the
  done file by hook after either.
- Bring typical context down; one goal per session; clear after two failed
  corrections; trim large tool outputs.
- One verify command named in the instruction file, run before push.
- Measure old and new shapes side by side per done file before deciding the
  switch worked.

## What is only opinion

The "waterfall" critique of spec frameworks, and the opposite claim that AI
needs more up-front specification, are argument. Neither vendor publishes
data behind its instruction-file or skill length limit. No reason is given
for the 400K auto-compact default. The "10 to 20 CI runs per PR" figure and
the unnamed team's 130% CI rise are unsourced. A vendor's 88% batching
saving is a worked example, and a tool's "up to 30%" saving comes from one
user's logs. The tutorial claim that plan mode loses defects is a summary.
Beck's TDD report and the Instil and Scott Logic switches are credible but
single-team. Nobody has published evidence on fold-ins as a practice.

## Gaps

- No independent controlled study compares a staged spec pipeline with a
  goal-plus-test approach on coding outcomes; the one multi-arm benchmark is
  vendor-run, Python-only and single-model.
- No study tests agent-to-agent ticket handoffs against one agent.
- No study compares compaction with a fresh session plus a handoff note on
  task success.
- Quality against context size for 2026 models at 200K to 1M tokens on
  agentic coding is unmeasured; degradation benchmarks are retrieval tasks.
- No study varies plan or instruction-file length with content held fixed.
- No source measures CI minutes saved by local gates, cancel-in-progress,
  path filters or draft gating.
- No tool reports cost per goal or joins token cost to CI cost.
- Vendor long-run demonstrations are greenfield; multi-day work in an
  existing, quality-controlled codebase is unevidenced, so a workspace's own
  before-and-after measurement would be among the better evidence available.
