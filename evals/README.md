# Behavioral Evals

Golden-scenario fixtures that make spec quality measurable (transformation plan
Phase 6). A fixture declares the *expected end state* of a domain after a
workflow runs; `mdllm eval` checks the assertions deterministically.

```
python tools/mdllm.py eval <domain-path> --fixture evals/<fixture>.yaml
```

## Assertion kinds

```yaml
name: short fixture name
description: what scenario this verifies
domain_dir: client-tracker   # optional — scaffold fixtures: thing/status/field/link/
                             # validates assertions scan this workspace subfolder
allowed_tools: "..."         # optional — override the agent's tool allowlist
assertions:
  - thing_exists: some-thing-id
  - status: { id: some-thing-id, equals: figures-ready }
  - field: { id: some-thing-id, name: net_vat_due, equals: 1234.56 }
  - link: { from: a-return, relation: has-deadline, to: a-deadline }
  - validates_clean: true
  # scaffold-style (workspace-relative; added for the cold-start rehearsal):
  - file_exists: client-tracker/AGENTS.md      # or a list — any match passes
  - file_contains: { path: .gitignore, text: "client-tracker" }
  - git_repo: client-tracker                   # subfolder is its own git repo
  - git_commits: { path: client-tracker, min: 1 }
  - min_things: 5
```

## The two-stage loop

**Stage 1 (implemented):** assertion checking against current state. Use after
running a workflow with the agent: did it leave the domain in the contracted
state? `validates_clean` invokes the complete `mdllm validate` boundary,
including scan/parse findings rather than only validators that received a
corpus. Any failed assertion returns a non-zero command status. Also usable in
CI as a regression net over committed state.

**Stage 2 (implemented):** the full loop. The fixture adds `seed` (a directory
copied into an isolated git workspace under `evals/runs/`, gitignored) and
`prompt` (the scenario instruction). The runner invokes a fresh headless agent
(`claude -p`, requires the CLI on PATH: `npm i -g @anthropic-ai/claude-code`),
then runs the Stage 1 assertions on whatever the agent left behind. A non-zero
process, timeout, unparseable result, agent-reported error, validation Error, or
failed assertion fails the trial and makes the command return non-zero. It is
impossible for a failed evidence leg to produce a successful eval exit status.

```bash
# the framework condition
python tools/mdllm.py eval . --fixture evals/vat-quarter-basic.yaml --run --model haiku --trials 5
# the no-framework condition: same data, AGENTS.md/skills/schema stripped
python tools/mdllm.py eval . --fixture evals/vat-quarter-basic.yaml --run --model haiku --trials 5 --bare
# inspect what a run would do without invoking an agent
python tools/mdllm.py eval . --fixture evals/vat-quarter-basic.yaml --run --dry-run
# aggregate all recorded runs into the per-cell summary table
python tools/mdllm.py eval . --report
```

Run workspaces live outside the source repository by default (`$TMP/mdllm-evals`,
or `MDLLM_EVAL_RUN_ROOT`). This is an isolation boundary, not merely a
gitignored folder: an agent cannot walk upward into the canonical seed and edit
or read the answer key. The bare condition also withholds the framework
`--add-dir`. Timed-out and failed invocations are recorded, never discarded —
and because the OS cleans its temp directory, **the result JSON is the only
durable copy of a trial**: when an invocation fails, the agent's reported
result and the stderr tail travel with it (`agent_result_excerpt`,
`stderr_tail`). A trial that aborts, or runs no turns at no cost, is
`voided`, never failed, and `--report` scores only live trials. Two
consecutive trials that die at launch stop the arm: that is one fact about
the account or the CLI, not two about the model (eval-record-2026, defects
6 and 7).

**The read set is observed, not inferred.** The agent runs under
`--output-format stream-json`, so every tool call is in the transcript
(`agent-stream*.jsonl`; the result event alone in `agent-stdout*.json`).
Every session's stream, output and stderr are kept in the trial's evidence
directory — `<run-id>.evidence/`, a sibling of the workspace — so the
between-session clean cannot delete them and a later session cannot read an
earlier one's transcript; the result records its path as `evidence_dir`.
Each session's result carries `exploration`: the
workspace files it read, the framework-view files it read, any path it
reached *outside* both, what it wrote, and a count per tool; the trial
carries the union, and `--report` prints mean reads (workspace/framework)
per cell. This is the measurement the `eval-cycle` definition's hypotheses
are written against: whether structure makes a model look around is a
number, not a story.

**What voids a trial beyond an abort (operator rulings, 2026-12-05).**
`allowed_tools` only pre-approves tools; it does not narrow what the CLI
offers, so every launch also passes `--disallowedTools PowerShell`, which
removes the tool from the agent's list (recorded as `disallowed_tools`). A
write the transcript shows landing outside the trial workspace voids the
trial, the paths recorded per session as `outside_writes`: file-tool paths
are read exactly; shell commands are read by a heuristic that sees
redirections, `tee`/`touch`/`mkdir`/`cp`/`mv`, the PowerShell writers and
`cd` within one command — but not what a program the command runs writes
(`python helper.py`), nor a path behind an unresolvable variable. The
answer-key guard reads the transcript's decoded strings, not its JSON bytes
(an escaped quote, `evals\"`, read as a path and voided the 2026-12-05
trial), and keeps the text around each hit as `answer_key_context`.

**What contains a trial (2026-12-07).** The void stands; what changed is
that the agent is given somewhere legitimate to put a helper script, after
two haiku trials of two wrote one outside the workspace. Every session gets
a fresh `<workspace>/.scratch/`; `TMP`, `TEMP` and `TMPDIR` point at it in
the launched process (Git Bash's `/tmp` follows `TEMP`), and the harness
instruction naming it goes through `--append-system-prompt` — identical for
every condition, so the fixture's scored prompt is unchanged (recorded as
`harness_note`). Git ignores the folder (`.git/info/exclude` in the seeded
workspace), and after each session its files are moved to
`<evidence_dir>/scratch[-<n>-<session>]/` and the folder emptied before any
assertion or validation runs: scratch is never scored and never carries
between sessions (named per session as `scratch_files`). A write to
`/tmp`, `C:\tmp` or the real temp folder still voids. The launch also loads
none of the host's extensions: `--strict-mcp-config --mcp-config
'{"mcpServers":{}}'` (no MCP server) and `--setting-sources project,local`
(the user settings file, where host plugins are enabled, is not read),
recorded as `launch_isolation`; the CLI's own `init` event is kept per
session as `harness_surface` (the MCP servers and plugins the agent was
actually offered), so a run evidences its isolation rather than asserting
it. `--bare` and `--safe-mode` were not used: both turn off `CLAUDE.md`
discovery, which the framework condition is made of.

**What the launch is pinned to (2026-12-08).** Trial 3 showed three gaps.
*Plugins:* with user settings off, the CLI still offered five plugins, each
`<name>@builtin` — shipped inside the CLI, not installed on the host. One,
`cc-plugin-agents-md`, is the CLI's own AGENTS.md discovery; the seed carries
AGENTS.md and no CLAUDE.md, and with it disabled the agent did not see its
contract, so it stays (`TRIAL_EXPECTED_PLUGINS`). The other four (telemetry,
privacy, plugin-authoring, verbs) are disabled by the launch's own
`--settings '{"enabledPlugins":{…@builtin:false}}'` — flag settings; no
settings file is read or written. A session offered any MCP server, or any
plugin outside the expected set, is recorded as `surface_unexpected`, voids
the trial, ends its chain, and stops the arm. *Model:* pass the full model
id, never an alias (`haiku` resolved to a newer model than the frozen one). A
session whose `init` model is not the requested id, or whose usage does not
include it, voids the trial and stops the arm; each session records
`model_resolved` and `models_observed`, the trial `model_mismatch`. A helper
model reported beside the requested one is recorded, not voided. *Fixture
hash:* `fixture_sha256` is taken over LF-normalised bytes
(`fixture_sha256_basis: lf-normalised`), so a CRLF checkout under
`core.autocrlf` records the committed blob's digest. And `-Path`-style
arguments count as write targets only on a writing cmdlet: `find … -path
"*x*"` is a filter, and two such reads of the granted view voided trial 3.

Every result uses a collision-resistant run id and records the full framework
commit, framework/tool version, fixture SHA-256, model, requested and observed
effort facts, harness and observed CLI build, process status, complete validation
summary, and assertion result. Raw stdout/stderr stays with the isolated run;
the result JSON is mirrored into `evals/results/` so any committed evidence can
travel with the claim.

**Longitudinal fixtures (Stage 2 only):** replace the top-level `prompt` /
`assertions` pair with a `sessions:` list — each entry `{name, prompt,
assertions}`. The runner seeds the workspace once, then runs each session as a
**fresh** headless agent (`claude -p`, no conversation memory) against the
**same** workspace, checking that session's assertions after it exits. The only
carrier between sessions is committed state — which is exactly the property
under test: drift resistance. A session timeout aborts the chain (downstream
sessions depend on its end state) and fails all remaining assertions. The
result JSON gains a per-session breakdown; `--report` aggregates trial totals
as before. Stage 1 (no `--run`) against an existing domain checks the *final*
session's assertions — the end-state contract.

## The structure-beats-scale experiment (historical framing)

*Reframed 2026-11-08: the model-tier claim is no longer what the programme
tests. The arms below remain as the runner's conditions and as the record of
the 2026-06 and 2026-10 runs; the live question is which surfaces of the
structure carry the weight, run as an ablation of the structure against
itself with model and facts held constant — see* `things/workflows/eval-cycle.md`
*(The moving surfaces → the work-continuity layer) and*
`things/decisions/the-eval-question-is-which-surfaces-carry-the-weight-2026-11-08.md`.

The manifesto's efficiency corollary holds that a smaller model in a
well-defined domain can outperform a larger model without structure. The 2×2
that was built to test it:

| | framework | bare |
|---|---|---|
| **haiku** | `--model haiku` | `--model haiku --bare` |
| **opus** | `--model opus` | `--model opus --bare` |

Protocol: ≥5 trials per cell per fixture (models are stochastic — single runs
mean nothing); score = assertion pass rate; report cost and wall time alongside
(`eval --report` builds the table from `evals/results/*.json`, the committed
evidence mirror). The first
fixture (`vat-quarter-basic`) embeds a discriminator: blocked
client-entertainment VAT that must *not* be reclaimed — summing naively gives
430.00 instead of 380.00. Run directories are kept as evidence; prune manually.

**Fairness note for interpreting the 2×2:** some assertions encode contracts
the bare prompt does not state — e.g. the `has-deadline` link in
`vat-quarter-basic` is named in the seed's AGENTS.md workflow but not in the
`bare_preamble`. That asymmetry is the point (spontaneous structure is part of
what the framework buys), but it caps the bare cells below 7/7 by construction.
Report per-assertion results, not just totals, so the comparison stays honest:
the figures assertions (output/input/net VAT) are condition-neutral; the
link/status assertions measure structure-following.

## The loop the evenings run

`things/workflows/eval-cycle.md` — the operator's evidence-led
traceability loop as a workflow-definition: name the moving surfaces,
freeze them, take a baseline, change **one** surface, write the hypothesis
before the run, run one arm at a time, reflect, log either way; the next
cycle is a new run pinned to the last. The 2×3 above is six single-surface
moves from one baseline when run this way. Cycle 0 is
`run-eval-cycle-0-polar-baseline-2026-10`.

## Where the record lives

This file is the shape of the programme; it does not carry results. The dated
record — every run since 2026-06-11, what each found, the controls the
2026-10-05 cold review added and the defects still owed — is a thing:
[`things/artifacts/eval-record-2026.md`](../things/artifacts/eval-record-2026.md).
Result files are the evidence mirror under `results/`; `results/excluded/`
holds the trials the record excludes and says why in its own README. The
forward work is `things/plans/evidence-and-eval-backlog.md`. The standing
direction (2026-10-05): no write-ups or conclusions until much more testing —
the next fixture must be genuinely hard, its bare arm isolated rather than
merely withheld, and its model ids pinned.

## Conventions

- One fixture per scenario, named `<domain>-<scenario>.yaml`
- Fixtures assert *contracts* (statuses, links, key figures), not exact prose
- A fixture that asserts current production state doubles as a regression net:
  it fails if a future session corrupts what was already correct
