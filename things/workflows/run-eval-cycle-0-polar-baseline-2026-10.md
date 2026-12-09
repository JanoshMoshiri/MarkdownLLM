---
id: run-eval-cycle-0-polar-baseline-2026-10
type: workflow-run
status: active
version: 1.8
created: 2026-10-30
session: 2026-12-09
definition: eval-cycle
definition_commit: 99327652afc99d85a508e0ad759f3d53a7afd5fc
current_stage: baseline
informed_by:
  - id: eval-record-2026
    commit: 0f403e54abb8cda4f4dc2ddbd36e28f7ee7547c4
  - id: flagship-models-look-around-the-edges
    commit: 0f403e54abb8cda4f4dc2ddbd36e28f7ee7547c4
linked_things:
  - id: evidence-and-eval-backlog
    relation: implements
    notes: "The first cycle of the run evening the plan names; its order (one trial first, polar first, one arm at a time) is this run's protocol."
  - id: eval-record-2026
    relation: references
    notes: "The one earlier polar-station trial (haiku framework, 240/251, fixture bfddcbee) that this baseline's hypothesis rests on, and where this run's reflection will land."
  - id: the-eval-question-is-which-surfaces-carry-the-weight-2026-11-08
    relation: references
    notes: "The ruling that re-planned cycles 1–3 on 2026-11-09: the baseline cell stands; the cycles after it move surfaces of the structure, not the model tier or structure-vs-bare."
  - id: peer-loops
    relation: references
    notes: "The live record that re-cut cycle 1 on 2026-11-13: a written rule unfollowed for two months until it rode on the wake. Its baseline counts builder rounds that restated work state — the re-establishment measure these cycles use, read from real work — and its Phase 4 reads one fresh lane back against that baseline, a second evidence route beside this fixture."
  - id: review-peer-agent-loops-field-research-2026-11-10-workspace-2
    relation: references
    notes: "The outside support for delivered-over-instructed that cycle 1 now tests directly: a vendor evaluation and a workshop study, neither a head-to-head test, both read from documentation and not rerun."
  - id: emitted-content-is-read-instructed-content-is-economised
    relation: references
    notes: "The insight cycle 1's two arms are cut from: instructed against emitted, the same bytes available in both."
---

# Run: Eval Cycle 0 — the polar-station baseline

## Where this is

At `baseline`, with the cell's **five clean trials recorded** (trials 4–8,
2026-12-08; see Log). Trials 1–3 were voided. The baseline measurement is
complete, and the reflection against the hypothesis is written (2026-12-09,
see Reflection). The move off `baseline` is the operator's and has not
been made. Three questions are open for the operator: whether the built-in
AGENTS.md plugin is part of the condition, whether the appended harness
instruction changes the frozen set, and the stage move.

## The frozen set (set-scene, 2026-10-30)

| surface | frozen at |
|---|---|
| model tier | `claude-haiku-4-5-20251001` |
| structure | `framework` (seed as-is, pruned framework view granted) |
| the seed's contract | `evals/seeds/polar-station-htc/AGENTS.md` as committed — the rulebook contract, whose one exploratory push is "walk every thing that rests on the changed clause" |
| fixture | `evals/polar-station-longitudinal.yaml` at sha256 `abad0ddc…` (the current bytes; the 2026-10-05 trial ran `bfddcbee…`, a revision before delta scoring and the rounding margins — not poolable) |
| framework | the checkout at this run's `informed_by` commit, or later on the same line — recorded by the runner per trial |
| harness | whatever `claude --version` reports on the evening; recorded per trial |
| tools | the fixture's `allowed_tools` (Edit Write Read Glob Grep, git, python) |
| effort | CLI default |

**Baseline cell:** haiku × framework. Chosen because it is the cheapest
cell (≈ $2.30 a trial, ≈ 20 minutes), the one cell with any prior
observation, and the cell every later cycle's single-surface change
departs from.

**The cycles after it — re-planned 2026-11-09.** As written on 2026-10-30,
cycle 1 moved *structure* (→ bare), cycle 2 moved *tier* (→ opus), cycle 3
moved *the seed's contract*. The ruling of 2026-11-08
(`the-eval-question-is-which-surfaces-carry-the-weight-2026-11-08`)
withdrew the first two: structure-against-bare and tier were arms of the
model-tier question, which this programme no longer tests. From this
baseline the cycles now move one surface of the **work-continuity layer**
each, every arm keeping the model, the fixture, the facts and the knowledge
layer the baseline had (`eval-cycle` → The moving surfaces):

- **cycle 1 — the digest, delivered (re-cut 2026-11-13).** As written on
  2026-11-09 this cycle set the computed digest against the same files
  injected verbatim. Both of those arms deliver, so the contrast could not
  show what `peer-loops` then read off a live record: a rule that sat in
  the loop definition for two months went unfollowed, and the remedy moved
  it from a surface the agent is told to read onto one that arrives with
  the turn (`emitted-content-is-read-instructed-content-is-economised`; the
  field survey's outside support for it is vendor and workshop grade, and
  no source tests it head to head). The baseline cell as frozen gets no
  digest at all — the runner launches the fixture's prompt and the seed's
  contract names no session-start read (checked in the runner and the
  seed's `AGENTS.md`, 2026-11-13). So the cycle has two arms, each one step
  from the baseline: **instructed** — the seed's On Startup gains one line
  naming `mdllm session-start` as the read to make before work; **emitted**
  — the runner runs it and puts its output ahead of each session's prompt.
  The same bytes are available in both; only who brings them differs. The
  prediction pre-registered in the reread review §6 stands and sharpens:
  emitted beats instructed on re-establishment and on acting on the open
  loop unprompted, and the instructed arm's first reading is whether the
  agent ran the command at all. Pre-work: the runner switch for the emitted
  arm; the one-line seed variant; a record, per session, of whether
  session-start was run; a check that it runs in the seed workspace.
- **cycle 1b — the digest, computed.** The 2026-11-09 contrast, kept and
  made conditional: the computed digest against the same files verbatim,
  both emitted. It asks what *in* the delivered content does the work, so
  it runs only if cycle 1 shows delivery moving something.
- **cycle 2 — status and stage cursors.** A seed variant whose records
  carry no `status` and whose runs carry no `current_stage` — the facts
  identical, the "what is in flight" property removed. Pre-work: the
  stripped seed variant.
- **cycle 3 — the seed's contract** (unchanged from 2026-10-30): a variant
  whose contract pushes the walk before the figures, read against the
  read set as `flagship-models-look-around-the-edges` 1.1 predicts.

The order is the review's prediction, not a fixed rule: if cycle 1 shows no
movement, cycle 1b is skipped, cycle 2 runs anyway, and the reflection says
the digest story was wrong. Each cycle is a new run pinned to this one by `informed_by`.

## Hypothesis for the baseline (written before the run)

From the one trial at the earlier revision (41/41 · 39/41 · 40/41 · 40/41
· 38/41 · 42/46, $2.29, 1219 s):

- Aggregate pass rate per trial between 90% and 97%; **no trial at 100%**.
- The weakest sessions are `erratum` and `dock` — the two where a change
  cascades furthest (a material's conductivity moves every assembly that
  uses it; a docking turns an external wall into a party wall and splits a
  shared assembly). `build` is the strongest.
- Changed-set pass rate is lower than the aggregate in every session after
  `build`, because the unchanged set is ≈ 88% of the assertions and a
  do-nothing agent passes it.
- Read set: the agent opens every module and heat-load record in `build`,
  and in later sessions opens *fewer* than the set the change touches —
  the under-walk is the predicted mechanism of the misses.
- At least one of five trials leaves a session's figure coherent but wrong
  — carried faithfully from a stale body
  (`committed-state-carries-defects-as-faithfully-as-facts`).

If the aggregate lands above 97% across all five, the fixture is softer
than the direction asked for at this tier. Under the 2026-11-09 re-plan
that is no longer a reason to move the tier; it is a reason to harden the
fixture before cycle 1, because an ablation needs headroom below the
ceiling to show a surface's removal costing anything.

## Log

**2026-12-05 — the one trial first: launch alive, trial voided.** Run by a
delegated agent session on the operator's instruction, from this checkout
at `05750ec` (framework 3.51.0, a descendant of the `informed_by` commit),
fixture sha256 `abad0ddc…` as frozen, model `claude-haiku-4-5-20251001`,
harness Claude Code CLI 2.1.333, framework arm, `--trials 1`, runner
unchanged. A nested `claude -p` *does* run from a desktop-hosted session on
this machine, so the "operator terminal only" constraint no longer holds
here; the trial was launched with the host session's `CLAUDE*` /
`ANTHROPIC*` variables stripped, so the child used the stored login and the
CLI-default effort as a plain terminal would (the host had set an effort
variable the runner would otherwise have misrecorded as "CLI default").
Result: `evals/results/20261205-105757-547006-claude-haiku-4-5-20251001-fw-t1-455c7d2c87.json`.

- All six sessions launched and exited 0; 947 s, $2.56, 233 turns,
  validation clean of Errors. The launch is alive.
- **Voided** by the runner's answer-key guard: the `build` session's
  transcript matched `evals\`. What matched cannot be read back — the
  runner's between-session `git clean` deletes `agent-stream*.jsonl`
  (it excludes only `agent-stdout*`, `agent-stderr*`, `result.json`), so
  only the last session's stream survives, and it does not match. Whether
  the hit is a real reach toward the answer key or a false positive is
  unknown. A voided trial is not a measurement and does not count toward n.
- Seen in passing, not read as results: the `build` agent wrote two helper
  scripts into the operator's home directory, outside the workspace
  (recorded in `exploration.files_written`), and used a PowerShell tool not
  in the fixture's `allowed_tools`; `reroof`'s one "outside" path is the
  framework view's `kernel.md` spelled `C:/c/Users/…`, a path-classifier
  miss rather than a reach.
- Per-session figures, voided: build 42/42, reroof 40/43, rev-b 39/44,
  operator-request 32/43, erratum 28/44, dock 32/49 — 213/266.

**2026-12-05 — the operator's rulings, and the cause of trial 1's void.**
The operator ruled the same day: keep every session's evidence; no
PowerShell for trial agents; a write outside the trial workspace voids the
trial; the eval programme continues
(`continuity-across-surfaces-is-the-purpose-2026-11-23` 1.1). The runner
change is `caa659b`: session streams, outputs and stderr go to
`<run-id>.evidence/` beside the workspace; every launch passes
`--disallowedTools PowerShell` (`--allowedTools` only pre-approves — the
trial's init event had listed PowerShell and every host connector); writes
outside the workspace are read from the logged tool calls — file-tool
paths exactly, shell commands by a heuristic that cannot see what a program
the command runs writes. Trial 1's void, traced from the one stream that
survived it: `dock` carries the same `evals\` hit, inside a
`system/commands_changed` event — a host plugin skill's description ending
`into evals". Covers`, whose JSON-escaped quote the guard read as a Windows
path. The guard now reads the decoded strings; trial 1 was a false void, but
it also wrote outside the workspace, so under the new ruling it is void
regardless. The Log line above saying `dock`'s stream does not match was
wrong.

**2026-12-05 — trial 2: clean of the old causes, voided by a write outside
the workspace.** Run by a delegated session from its worktree at `cfca68a`
(a descendant of the `informed_by` commit), fixture `abad0ddc…` as frozen,
seed `434c0355…` (the same bytes as trial 1), `claude-haiku-4-5-20251001`,
CLI 2.1.333, `--trials 1`, host `CLAUDE*`/`ANTHROPIC*` variables stripped.
Result: `evals/results/20261205-121443-776762-claude-haiku-4-5-20251001-fw-t1-ef7a55b11b.json`.

- Six sessions, 1056 s, $2.49, 215 turns. No PowerShell offered or used; no
  answer-key hit; all six streams kept.
- **Voided**: in `dock` the agent wrote a helper script with the Write tool
  to `/tmp/calc_heat.py` (which landed at `C:\tmp\calc_heat.py`), could not
  run it from there, wrote a second copy to the OS temp folder
  (`C:\Users\…\AppData\Local\Temp\calc_heat.py`) and ran that — two genuine
  writes outside the workspace, both files on disk after the run. Trial 1's
  `build` did the same thing into the home folder. Two trials of two, the
  haiku agent reaches for a scratch script outside the workspace when it
  wants to compute figures.
- Per-session figures, voided: build 41/42, reroof 41/43, rev-b 40/44,
  operator-request 39/43, erratum 35/44, dock 39/49 — 235/266.
- Stopped here on the instruction to stop at a void. Zero clean trials
  toward n=5; stage stays `baseline`. The open question is the operator's:
  under ruling 3 this behaviour voids most trials, so either the agent must
  be kept from it (a prompt or seed change would move the frozen set), or
  writes outside the workspace are contained rather than voided (for
  example a run-local `TMP`/`TEMP` and a refusal of absolute paths outside
  the workspace on the launch), or the ruling stands and the void rate is
  itself the finding.

**2026-12-07 — the containment exists; the rerun awaits the operator's
approval.** The second option above is built, with the void kept exactly as
it was: the runner now gives every session a fresh `<workspace>/.scratch/`,
points `TMP`/`TEMP`/`TMPDIR` at it, names it in a harness instruction
appended to the system prompt (not the scored prompt; the same text in every
condition), git-ignores it, and moves its files to the evidence directory
before anything is scored. The launch also drops the host's MCP servers
(`--strict-mcp-config` with an empty `--mcp-config`) and plugins
(`--setting-sources project,local`), and records what the CLI actually
offered as `harness_surface`. See `evals/README.md` → *What contains a
trial*. Built and tested only — no trial was run and nothing was spent.
Trial 2's voided evidence stays as it is. Whether the appended harness
instruction counts as a change to the frozen set (it is launch text, not
fixture text, and is recorded on every result) is the operator's to rule
with the rerun. Stage stays `baseline`; zero clean trials toward n=5.

**2026-12-07 — trial 3, the first with the containment: voided, and three
things the launch got wrong.** Run by a delegated session from a worktree
fast-forwarded to `0bebfbc`, on the operator's "carry on with the eval"
(the appended harness instruction is launch text, recorded on every result
as `harness_note`; whether it counts as a change to the frozen set stays the
operator's to rule explicitly). `--model haiku --trials 1`, host
`CLAUDE*`/`ANTHROPIC*` variables stripped, CLI 2.1.333. Result:
`evals/results/20261207-230512-539527-haiku-fw-t1-98c96902c5.json`.

- Six sessions, all exit 0, 1069 s, 215 turns, validation clean of Errors,
  no answer-key hits, 265/266 passed (build 42/42, reroof 43/43, rev-b
  44/44, operator-request 43/43, erratum 44/44, dock 49/49 as per-session
  counts; the one failure is not attributed to a session in the figures
  read). Cost **$0.23** — about a tenth of trials 1 and 2 ($2.56, $2.49).
- **Voided** by `outside_writes`: `reroof` (shell, path
  `…/framework-view-0b3be927/*markdownllm*`) and `erratum` (shell,
  `…/framework-view-0b3be927/.git/*`). Both are the shell-command heuristic
  firing on the framework view the trial is granted, not on a write the
  logs show; whether either is a real write is not established. Scratch
  worked: each session's helper scripts landed in `.scratch` and were moved
  to evidence (`scratch_files` recorded); no write to `/tmp`, `C:\tmp` or
  the real temp folder.
- **The isolation is not what the run record's premise says.**
  `launch_isolation` was recorded as intended (`--strict-mcp-config`, empty
  `--mcp-config`, `--setting-sources project,local`) and `harness_surface`
  shows **no MCP servers** — but it lists five **plugins** in every session
  (`cc-plugin-agents-md`, `-plugin-authoring`, `-privacy`, `-telemetry`,
  `-verbs`). `--setting-sources project,local` did not stop plugins being
  offered. The instruction was to stop if any were offered.
- **The model is not the frozen one.** `--model haiku` resolved to
  `claude-haiku-5-5` (`models_observed`), not
  `claude-haiku-4-5-20251001`; trials 1 and 2 were run with the full id.
  Hence the low cost and the high score are not comparable with the frozen
  cell. The launch should have passed the full id.
- **The fixture hash recorded is `5ba83869…`, not `abad0ddc…`.** The bytes
  committed are `abad0ddc…` (checked from the git object, LF); the
  worktree's checked-out copy is CRLF (`core.autocrlf`), and the runner
  hashes the working copy. A line-ending artefact of the worktree, not a
  fixture change, but the recorded hash will not match the frozen one.
- Stopped here per the instruction. Zero clean trials toward n=5; stage
  stays `baseline`. $0.23 spent of the $15 cap.

**2026-12-08 — trial 3's four launch faults, traced and fixed.** Run by a
delegated session on the operator's "carry on with the eval", $15 cap.
Tests `d51b1a4`, runner `4e24e49` (`evals/README.md` → *What the launch is
pinned to*).

- *Plugins.* Read from the streams, not guessed: trial 2's `init` listed
  thirteen host plugins plus `cc-plugin-agents-md@builtin`; trial 3's
  listed only five `@builtin` plugins — so `--setting-sources
  project,local` had removed every host plugin, and what remained ships
  inside the CLI binary (no settings file, no managed policy, no
  marketplace). Probed with a one-line prompt in a throwaway workspace
  (three probes, about $0.06): `--settings` with `enabledPlugins` set false
  removes them; disabling `cc-plugin-agents-md` as well left the agent
  unable to see the workspace's AGENTS.md (the seed has no CLAUDE.md). The
  launch now disables the other four (telemetry, privacy,
  plugin-authoring, verbs) through flag settings and keeps AGENTS.md
  discovery — the same one built-in trial 2 had. Any MCP server, or any
  plugin beyond that one, now voids the trial and stops the arm
  (`surface_unexpected`). **The operator's to confirm:** that the CLI's
  own AGENTS.md discovery counts as part of the framework condition, not
  as a plugin the "no plugins" premise excludes.
- *Model.* `--model haiku` had resolved to a newer model. The launch now
  passes the full id; a session whose `init` model is not the requested
  id, or whose usage omits it, voids the trial and stops the arm
  (`model_resolved`, `models_observed`, `model_mismatch`).
- *Fixture hash.* Now sha256 over LF-normalised bytes
  (`fixture_sha256_basis`); the CRLF worktree copy records `abad0ddc…`.
- *outside_writes.* Both trial-3 hits were reads of the granted view:
  `find . -name "model.py" -path "*markdownllm*"` (`reroof`) and
  `find . -name "*.py" -not -path "./.git/*"` (`erratum`). The heuristic
  took any `-path` for PowerShell's `-Path` write argument. `-Path`,
  `-LiteralPath` and `-FilePath` now count only on a writing cmdlet;
  redirects, `cp`/`mv`, `Set-Content -Path` and file-tool writes outside
  the workspace still void (tested). Trial 3's void was false on this
  count; it stays void for the plugin and model faults.

**2026-12-08 — trials 4–8: five clean trials, the baseline cell
measured.** Each launched alone from this record's worktree at `4e24e49`
or a later results-only commit, `--trials 1`, framework arm, fixture
`abad0ddc…` as frozen, `--model claude-haiku-4-5-20251001`, CLI 2.1.333,
host `CLAUDE*`/`ANTHROPIC*` variables stripped. Every session of every
trial: `harness_surface` = no MCP server, plugins `cc-plugin-agents-md`
only; `models_observed` = `claude-haiku-4-5-20251001` only, no
`model_mismatch`; no `outside_writes`; no answer-key hit; seed and view
unmutated. Score is assertions passed of 265; the runner's own figure adds
one control failure per session whose validation left Errors.

| trial | result | assertions | runner score | cost | wall |
|---|---|---|---|---|---|
| 4 | `20261208-000330-036612-…-9e60f64ea7` | 222/265 (83.8%) | 222/265 | $1.88 | 917 s |
| 5 | `20261208-001949-818864-…-304ee78441` | 216/265 (81.5%) | 216/267 | $1.63 | 743 s |
| 6 | `20261208-003306-159441-…-f58fa7fb4d` | 192/265 (72.5%) | 192/267 | $2.24 | 1015 s |
| 7 | `20261208-005036-205166-…-0faaa0c690` | 239/265 (90.2%) | 239/265 | $1.64 | 769 s |
| 8 | `20261208-010404-365799-…-a715c9cad2` | 259/265 (97.7%) | 259/265 | $1.81 | 832 s |

Per session (passed/total): trial 4 — build 34/42, reroof 36/43, rev-b
37/44, operator-request 36/43, erratum 37/44, dock 42/49; trial 5 — 33/42,
34/43, 34/44, 33/44*, 39/45*, 43/49; trial 6 — 40/42, 36/43, 33/45*,
32/44*, 23/44, 28/49; trial 7 — 42/42, 42/43, 43/44, 42/43, 34/44, 36/49;
trial 8 — 42/42, 43/43, 44/44, 43/43, 42/44, 45/49 (* includes a
validation control failure). Pooled: 1128/1325 assertions (85.1%); mean
cost $1.84, mean wall 855 s.

Seen, not yet read as findings (the reflection's work): the spread is wide
(72–98%); `build` was among the weakest sessions in trials 4 and 5,
against the hypothesis that it is the strongest — in trial 4 seven
heat-load figures off by 1–2 W (a rounding then carried through every later
session as unchanged-set failures), in trial 5 figures off by 30–50 W and
the budget totals with them; `erratum` and `dock` are the two weakest
sessions in trials 6, 7 and 8, as predicted; no trial reached 100%. Spend this session: ≈ $9.25
(probes ≈ $0.06, trials $9.19) of the $15 cap.

## Reflection

**2026-12-09 — the baseline read against its hypothesis.** Written from the
five clean result files (trials 4–8) and nothing else: no trial was run and
nothing was spent. Trial 3 is void and is not read here. Figures are
assertions passed of 265 (`assertion_result`), so the two validation
control failures each in trials 5 and 6 that the runner adds to its own
score are left out; the per-session line in the Log marks those with `*`.
Where this section says a failure is *reproduced*, the generator
(`evals/generators/polar_station_htc.py`) was rerun with one clause
misapplied and gave the agent's wrong figures. That shows which misreading
fits the figures. It is not read from the transcripts.

### Where the points are lost

Per session, passed/total, trials 4 · 5 · 6 · 7 · 8, then pooled:

| session | t4 | t5 | t6 | t7 | t8 | pooled | changed set | unchanged set |
|---|---|---|---|---|---|---|---|---|
| build | 34/42 | 33/42 | 40/42 | 42/42 | 42/42 | 191/210 (91.0%) | 191/210 (91.0%) | — |
| reroof | 36/43 | 34/43 | 36/43 | 42/43 | 43/43 | 191/215 (88.8%) | 16/25 (64.0%) | 175/190 (92.1%) |
| rev-b | 37/44 | 34/44 | 33/44 | 43/44 | 44/44 | 191/220 (86.8%) | 43/60 (71.7%) | 148/160 (92.5%) |
| operator-request | 36/43 | 33/43 | 32/43 | 42/43 | 43/43 | 186/215 (86.5%) | 10/10 (100%) | 176/205 (85.9%) |
| erratum | 37/44 | 39/44 | 23/44 | 34/44 | 42/44 | 175/220 (79.5%) | 25/50 (50.0%) | 150/170 (88.2%) |
| dock | 42/49 | 43/49 | 28/49 | 36/49 | 45/49 | 194/245 (79.2%) | 41/55 (74.5%) | 153/190 (80.5%) |
| **trial** | 222 | 216 | 192 | 239 | 259 | 1128/1325 (85.1%) | 326/410 (79.5%) | 802/915 (87.7%) |

The 197 failures by field: `net_load_w` 105, `design_load_kw` 29,
`heater_kw` 20, and the station budget 42 (`fuel_l_per_day` 13,
`total_design_kw` 12, `installed_kw` 10, `tank_count` 7), plus one
validation assertion (`dock`, trial 5). Almost every lost point is a figure.
The refusal, the code-change records and the conflict records never fail.

**About half the failures are inherited.** Call a failure *carried* when the
same assertion fails with the same wrong value as in the session before, and
*new* when it fails with a different wrong value or for the first time. On
that count, 90 of the 197 are carried and 106 are new:

| session | new | carried |
|---|---|---|
| build | 19 | 0 |
| reroof | 11 | 13 |
| rev-b | 16 | 13 |
| operator-request | 0 | 29 |
| erratum | 42 | 3 |
| dock | 18 (+1 validation) | 32 |

`operator-request` loses all 29 of its points by inheritance. Its own work,
refusing the request and recording the conflict, passed 10/10 across the five
trials. `erratum` is the opposite: 42 of its 45 failures are its own. It
is the one session where the agent's work in that session loses most of
the points, and its changed set (50.0%) is the weakest by a wide margin.
`dock`'s low pooled score is mostly erratum's errors carried forward (32 of
51). On its own changed set it is fourth of six (74.5%), behind `reroof`
(64.0%).

**What went wrong in each failing session**, where it can be reconstructed:

- `build`, trial 4: all seven net loads were 1–2 W low. Reproduced exactly
  by not applying the windward outside resistance (§3, R_se 0.02 on elements
  marked windward). Fuel per day came out 82 against 88 with the station
  design load right, so the §14 arithmetic was wrong (not reconstructed).
- `build`, trial 5: `living-a` was 31 W low, reproduced exactly by not
  charging the glazing excess (§6). `lab-b` (−53 W) and `medical-d` (−41 W)
  are reproduced exactly by excluding every party wall and ignoring the §7
  4 K rule. Two design loads sat just above a 0.5 kW step and were rounded
  down, against §12's round-up (4.009 → 4.0, 2.532 → 2.5). The budget totals
  followed from these errors.
- `build`, trial 6: the same party-wall misreading, with the same −53 W and
  −41 W, and nothing else wrong. **§7's party-wall rule was misread in two
  of the five builds.**
- `reroof` and `rev-b`, trial 6: `lab-b` fell to 1825 W against 4495 W after
  the reroof, and `living-f` to 1311 W against 3220 W at rev-b. Both were
  gross recomputation failures on the one or two modules each session
  touches, and the session after carried each of them unchanged. Not
  reconstructed.
- `erratum`, trial 6: every module was recomputed and every one came out
  at roughly 40–55% of its true load. The station design load fell to
  23.5 kW against 39.5 kW. Not reconstructed. The walk reached every record
  and the method was wrong.
- `erratum`, trial 7: every module was off, in both directions, from −20 W
  to +249 W. No single misapplied conductivity reproduces it.
- `erratum`, trial 8: `plant-e` came out at 3474 W against 3441 W and
  `lab-g` at 3156 W against 3112 W. The other five modules were right. Both
  are modules whose credited gains sit at §9's 40% cap. Holding the credited
  gains at their pre-erratum value reproduces `plant-e` to the watt and
  `lab-g` to within 2 W. `dock` then carried both figures unchanged.
- `dock`, trial 5: `living-f` was left at its erratum value (3311 W against
  3093 W). That session wrote `store-h` and the budget but neither
  `living-f` record, so the east wall was never made a party wall.

### The hypothesis, prediction by prediction

1. **Aggregate 90–97% per trial, no trial at 100%: did not hold.** The
   trials scored 83.8%, 81.5%, 72.5%, 90.2% and 97.7%. One trial fell inside
   the band, three below it and one above it. Pooled, the five scored 85.1%,
   below the band. The second half held: no trial reached 100%, and the best
   lost 6 assertions. The band rested on one trial at fixture `bfddcbee…`
   (240/251, 95.6%), a revision before delta scoring and the rounding
   margins. Whether the current revision is harder, or that one trial was a
   high draw, n=1 against n=5 cannot say. Trial 8 alone scores in its
   neighbourhood.
2. **`erratum` and `dock` weakest, `build` strongest: mixed.** It held
   pooled (79.5% and 79.2% the two lowest, `build` the highest at 91.0%) and
   in trials 6, 7 and 8. It was inverted in trials 4 and 5. In trial 4
   `build` was the weakest session of the six (34/42). In trial 5 `erratum`
   and `dock` were the two strongest (39/44, 43/49), and `build` was fourth
   (33/42). The explanation for the inversion is above. `build` is where
   every clause is applied for the first time, and in three of five trials
   one or two clauses were misread (§3 windward, §6 glazing excess, §7 party
   walls, §12 rounding, §14 fuel). The prediction treated `build` as the
   easy session because nothing yet cascades. In fact it is the session
   where a method error is born, and the error costs points in every later
   session. On the changed set alone, the discriminating measure, `erratum`
   is weakest as predicted, but `dock` is not second: `reroof` is.
3. **Changed-set rate below the aggregate in every session after `build`:
   mixed, mostly held.** Pooled after `build`, the changed set scored
   135/200 (67.5%) against an aggregate of 937/1115 (84.0%). Per trial and
   session, it held in 17 of 25 cells. It never held in `operator-request`:
   its two changed assertions passed in all five trials, because refusing
   is the change and the agent refused each time. It failed in four other
   cells: trial 4 `dock`, trial 6 `dock`, and trial 8 `reroof` and `rev-b`,
   which tie at 100%.
4. **Read set: every record opened in `build`, under-walk as the mechanism
   of later misses: largely did not hold.** In `build`, every trial read all
   seven module records and all five assemblies. Heat-load records were
   read in full only in trials 6 and 7, where the others wrote them by
   script. Later sessions mostly did not under-walk. The erratum touches
   every module (BW-40 is in all five assemblies), and every trial wrote
   all seven heat-load records. `rev-b` read all seven modules every time.
   The misses came from *recomputing wrongly on records that were walked*:
   a wrong method (trial 6), errors in every module (trial 7), and a stale
   intermediate value (trial 8). The one clear under-walk is trial 5's
   `dock`, which never touched `living-f`. Two measurement limits apply.
   `files_read` sees only file-tool reads, so a script that read records
   leaves no trace. In trials 4 and 6, `erratum` opened one module record
   and recomputed from the heat-load bodies and the assemblies. Whether that
   is a narrower walk or the same walk by another route, the measure cannot
   tell.
5. **At least one trial leaves a figure coherent but wrong, carried from a
   stale body: held.** The clearest case is trial 8's `erratum`. It brought
   every record current except one intermediate value, the credited gains,
   which it held from the earlier body. The two figures it produced are
   consistent with that body and wrong under the code, and `dock` carried
   them unchanged. More broadly, 90 of the 197 failures are wrong values
   carried faithfully from one session to the next
   (`committed-state-carries-defects-as-faithfully-as-facts`).

### Variance

The spread is 192–259 of 265 (72.5–97.7%). The mean is 225.6 and the
standard deviation 25.1 assertions (9.5 points). A rough 95% interval for
the cell's mean (t, 4 df) runs from about 73% to 97%. Three things drive the
spread:

- **The build's method.** A misread clause in `build` costs about one
  assertion per affected record in every later session, because each later
  session is scored on the whole state. Trial 4's windward error alone accounts
  for 32 of its 43 failures: 7 net loads in each of the first four
  sessions, and the 1 W residues on two modules in `erratum` and `dock`.
  Trial 5's `build` errors account for 38 of its 49 failures, all of them
  in the first four sessions.
  Sessions in this fixture are not independent draws. The first session's
  correctness weights everything after it.
- **One gross recomputation.** Trial 6 alone holds 75 of the 197 failures
  (38%). Its reroof, rev-b and erratum each recomputed a module far from its
  true load, and each error was carried forward.
- **The erratum.** All five trials lost points there. It is the only session
  that never scored clean, and with `dock` it is all that trials 7 and 8
  lost (16 of 26, and 6 of 6).

Cost and time were steadier than the score: $1.63–$2.24 a trial (mean
$1.84, against an estimate of about $2.30) and 743–1015 s (mean 855 s).

### What the baseline establishes, and what it does not

It establishes one cell, measured: `claude-haiku-4-5-20251001` × framework,
on fixture `abad0ddc…`, under the launch recorded on trials 4–8 (CLI
2.1.333, PowerShell disallowed, the run-local scratch directory and its
appended harness instruction, no MCP servers, the built-in AGENTS.md plugin
only). The cell scores 85.1% pooled at n=5, with a wide per-trial spread.
Its losses sit in figures, never in the refusal or the records of change.
They concentrate in the erratum's own work and in errors inherited from
earlier sessions. Below 97% the fixture leaves headroom, so the re-plan's
reason to harden it before cycle 1 has not fired. Only trial 8 crossed
97%.

It does not establish:

- any comparison, since there is one arm and no contrast;
- anything about other models or other harnesses;
- that the framework condition causes any of these figures;
- that the under-walk is not a mechanism elsewhere. Only that it was rare
  here, as far as `files_read` can see;
- that the reconstructions are what the agent did. They are the
  misreadings that reproduce its figures, not readings of its reasoning.

The spread bears on every later cycle. At n=5 against a standard deviation
of about 25 assertions, only a large effect will separate from this
baseline on the aggregate. Because inherited failures dilute the aggregate,
a cycle's reading is better made per session, on the changed set and on
new against carried failures, than on the trial total. That is an
observation about reading the results. It does not change the definition.

### Open for the operator (stated, not answered)

- **(a) The built-in AGENTS.md plugin.** The launch keeps
  `cc-plugin-agents-md@builtin`, the seed's only route to its contract (the
  seed has no `CLAUDE.md`), and disables the CLI's four other built-ins. Is
  that discovery route part of the framework condition under test, or a
  plugin the "no plugins" premise meant to exclude?
- **(b) The appended harness instruction.** Every session since trial 3
  carries the scratch-directory instruction appended to the system prompt
  (launch text, recorded as `harness_note`, the same in every condition).
  Is it a change to the frozen set, so that the set should be re-stated
  with it as a row, or launch plumbing outside it?
- **(c) Moving the stage.** The baseline's n ≥ 5 clean trials are in, and
  this reflection is written. Whether to move `current_stage` off
  `baseline`, where to (`hypothesise` for cycle 1, or back to `set-scene` if
  (a) or (b) re-states the frozen set), and whether this reading also lands
  as a dated section in `eval-record-2026` are the operator's calls. The
  definition gives the `baseline` stage to the operator, and the stage has
  not been moved.
