---
id: substrate-bottlenecks-2026-12-20
type: artifact
status: stable
version: 1.0
created: 2026-12-20
origin: synthesised
tags: [bottlenecks, measurement, performance, queues, cue-precision, test-suite, session-start, commit-time, survey]
linked_things:
  - id: the-learning-loop
    relation: informs
    notes: "Where work waits and where cost concentrates. The largest bottleneck is judgement nothing drives (holds, unpromoted insights, fired triggers), concentrated in workspaces that rarely get a session; the second is whole-repository checks on small changes."
  - id: scalability-guide
    relation: informs
    notes: "Today's figures beside the 2026-12-13 scale measurement."
---

<!-- Measurement by a delegated reader in a scratch clone, 2026-12-20. Workspaces are
     lettered, never named. M = measured, I = inferred. The coordinating session re-timed
     a whole-repository validate at the root (11.3 s). The test suite did not finish in
     the reader's 10-minute ceiling; a separate full run the same day took 47m51s
     (1,612 passed, 16 skipped). -->

# Substrate bottleneck survey — 2026-12-20

Read-only on the framework worktree (`950e14e`, branch `claude/awesome-cannon-157669`) and on the private
workspaces; every command that executes the floor ran in a scratch clone of `950e14e`. Workspaces are
lettered by size; **A, B and C keep the letters the 2026-12-13 scale record used** (A ≈ 1,000 things,
B = the untended one, C ≈ 420), D–T follow by thing count. Machine: the same laptop as the 12-13 record; this
run was much less loaded (`python -c pass` = 0.07 s, `mdllm --help` = 1.22 s against 2.2–8.5 s on 12-13), so
today's seconds are closer to true than the record's. A test suite ran concurrently only with the git-history
queries and the cProfile runs, not with the timing runs.

"Measured" = a number read from a command or git query below. "Inferred" = arithmetic or judgement on top.

---

## Ranked bottlenecks

| # | Kind | What waits or costs | Number | How measured | M/I | Cheapest plausible relief |
|---|---|---|---|---|---|---|
| 1 | Wall-clock (agent) | **Every agent file edit at the root pays ~15 s of hook time**: the Claude Code `PostToolUse Write\|Edit` hook runs a full `validate . --quiet`; `PreToolUse Write\|Edit` runs `done guard` | post-write 12.5 s, pre-write 2.9 s (medians of 3) per Edit/Write | `harness-event claude-code post-write/pre-write` timed in the clone; binding read from `harness_ports.py` `LIFECYCLE_BINDINGS` (`post-write` → `validate --quiet`) | M | Validate only the written file (or skip non-thing paths) in the post-write leg; the commit hook already validates the whole candidate |
| 2 | Operator attention | **Holds that never leave**: `disposition: keep-active` is the fastest-growing queue and the largest | 299 holds across workspaces + 73 at root = 372; +39 in the workspaces and +11 at root in 60 days (the only queue that grew); 20 of the root's 73 have had their reason re-set at least once; median hold untouched 61 d (root), 112 d (B), 116 d (D) | `state.py` / `growth.py` (frontmatter now vs `git archive` at 2026-10-21 and 2026-11-20); re-dates = commits touching `^disposition_reason:` per file | M | Give a hold a required look-again date that the digest counts, so "kept" decays into "owed" |
| 3 | Operator attention | **Insights never promoted**: the learning loop's output sits | Root: 181 insights ever, 46 promoted (25%), median 62 d and p90 124 d to promotion, 123 active now with median age 124 d. Workspaces: 413 ever, 34 promoted (8%), 63 dismissed; 293 active | `latency.py` (first `+status: promoted` in the diff stream vs file's first commit); current counts from frontmatter | M | The reckoning's "promote or state why" is already computed — let the close take its 10/day from the oldest-cited insights first |
| 4 | Wall-clock (commit) | **One agent commit at the root ≈ 21 s; a `session-end:` commit ≈ 31 s.** The pre-commit coordinator's wall time is its slowest leg, and that leg is now **coherence**, not validate | precommit 15.5–16.0 s; coherence alone 13.6 s, validate 10.9 s, cues --staged 2.5–3.1, boundary 1.1, candidates 1.2; harness gate (cues --staged) ~3 s before it; commit-msg 1.5 s, + 10.2 s for the session-end close (`cues --message`) | `timeit.py`, 3 runs each, median; legs read from `precommit.py` `_LEGS` (run concurrently via ThreadPoolExecutor) | M (total is I: sum of measured legs) | Coherence: `repository_view.list_paths` is called 25× per run and is 58% of it (18.4 of 31.7 s under cProfile, 23,008 `relative_to` calls) — list once and share |
| 5 | Operator attention | **Fired triggers nobody answers**, concentrated in one workspace | 155 fired across the estate, 116 older than 30 d; workspace B alone 92 (88 older than 30 d, oldest 121 d); one other 21 (19 > 30 d) | `estate-check --health` over root + 20 workspaces (read-only, stdout only) | M | A fired trigger older than N days auto-files into the reckoning band as "dispose or re-date" |
| 6 | Operator attention | **The reckoning backlog at the root outruns its quota and is growing** | 63 items past their exit (52 on 12-13: +11 in 7 days) + 1 mechanical; quota 10/day; no retrospective for 64 d (the retrospective is where 5 holds say promotion is weighed) | `reckon .`, `session-start .` digest, `CLOSE_QUOTA = 10` in `reckon.py`, `estate-check --health` | M | Run the overdue retrospective — it is the named venue for most of the "settled" band |
| 7 | Agent tokens | **A cue walk on a central spec costs more context than the session has.** Any one-word change to a guide/spec stages a walk; the most-linked specs have 31–47 dependants | manifesto 52 declared + 2 literal (47 unique, ~224k tokens if every dependant read whole); git-workflow 37+4 (~163k); thing 33+3 (~163k); change-reconciliation 37+7 (~122k); orchestration 33+3 (~115k). A test edit ("The" → "The the") of `scalability-guide.md` raised 13 dependants | `touchpoints <id> .`; dependant sizes summed from files; the staged-edit test via `cues . --staged` | M (counts) / I (token totals assume whole-file reads) | The walk lists the changed hunk with each dependant's matching lines, so the walker reads excerpts, not files |
| 8 | Agent tokens / attention | **Most cues need no change** — the gate's precision | Root: 417 cues in history, 270 not-inflection (65%), 147 inflection; workspaces: 306 cues, 195 not-inflection vs 78 inflection (71% of verdicts); 169 cues created at the root in the first 20 days of December | `latency.py` verdict counts from the diff stream; `estate-check --health` agrees (root last-period 86%) | M | Narrow the trigger (a card already exists): skip lines that changed only whitespace/typo-distance |
| 9 | Operator attention | **Open conflicts age, untouched** | 40 open across workspaces (47 on 10-21), median age 121 d in B (22 open, max 154 d), 143 d in D | `state.py`, `growth.py`, `estate-check --health` | M | Surface open conflicts > 30 d in the digest's top band, not only at the retrospective |
| 10 | Flow | **Plans "in progress" whose file has not moved** | Workspaces: 64 in-progress plans, 35 untouched > 21 d (B: 27 in-progress, 23 untouched, median 81 d); 19 not-started, 16 > 21 d. Root: 10 in-progress, none > 21 d; `cowork-adapter` paused 61 d | `state.py` (last-touch per file from one `git log --name-only` pass) | M | The digest's 21-day stall line exists at the root; it is the workspaces that lack a reader — the session-start trigger point the coordinator is designing covers it |
| 11 | Agent tokens | **The release walk** | 14 perimeter files, 274,178 chars ≈ 68.5k tokens per release; 8 releases in 13 days (3.53–3.60) ≈ 550k tokens of walk reading | `walk_perimeter()` from `release_walk.py` over `git ls-files`; CHANGELOG headings | M / I (token = chars ÷ 4) | Walk only the perimeter files whose topic the release's changed paths touch, record the rest "unaffected, not read" |
| 12 | Wall-clock (machine) | **Interpreter start + import is ~1.15 s per mdllm process, and one commit spawns ~10 of them plus ~145 git processes** | `mdllm --help` 1.22 s vs `python -c pass` 0.07 s; one `precommit` = 1 coordinator + 5 Python children + 143 git spawns (59 `cat-file`, 41 `rev-parse`, 14 `show`, 14 `ls-tree`) | `PYTHONPATH` spy wrapping `subprocess.Popen` during `precommit`; `python -X importtime` (top: `markdownllm.model` 0.61 s cumulative, `validation` 0.32 s, `coherence` 0.24 s) | M (spawns) / I (per-commit total: harness gate 1 + precommit 6 + commit-msg 2 + post-commit 1) | Lazy-import per subcommand; batch `cat-file` through one `--batch` process |

Below the line but worth naming: the test suite did not finish in 10 minutes (row 13 in the wall-clock table);
4 workspaces have dirty trees (19 uncommitted files, 14 in one); 11 merged agent worktrees still checked out.

---

## 1. Operator attention — queues

### Framework root (scratch clone of `950e14e`)

| Queue | Now | Age | Earlier figure | Source |
|---|---|---|---|---|
| Open cues | 0 | — | 95 "cues waiting" on 12-13 (that column counted candidates, not open cue things) | `cues .` |
| Past their exit (settled band) | 63 + 1 mechanical (7 finished things to archive) | insights 64–131 d active | 52 on 12-13 | `reckon .`, digest |
| `keep-active` holds | 73 | median 61 d since file moved, max 125 d | 62 on 10-21, 71 on 11-20 | `state.py`, `growth.py` |
| — re-dated (reason re-set ≥ 1×) | 20 of 73 | | | `git log -G '^disposition_reason:'` per file |
| Active insights | 123 | median age 124 d, max 206 d | 114 on 10-21 | frontmatter |
| Fired triggers | 1 (`peer-loops`, 1 d) | | 1 on 12-13 | digest / `triggers .` |
| Open conflicts | 0 | | 0 | frontmatter |
| Plans in-progress / blocked / paused / not-started | 10 / 1 / 5 / 2 | in-progress median 12 d since file moved (max 19); paused max 61 d; not-started max 59 d | open plans 25 on 10-21, 30 on 11-20, 18 now | `state.py` |
| Tickets waiting | 0 live ticket files | | | frontmatter |
| Retrospective | none for 64 d | | flagged on 12-13 too | digest, `estate-check --health` |
| Unpushed | `main` 8 ahead of `origin/main` (oldest 2026-12-19 23:25 — 1 d); session branch 6 ahead of `main` | as of the last fetch | | `git rev-list`, `for-each-ref` |
| Seat | undeclared in a fresh clone | | | digest |

### Estate totals (20 workspaces, 2,940 things; root excluded unless stated)

| Queue | 2026-10-21 | 2026-11-20 | 2026-12-20 | 60-day change |
|---|---|---|---|---|
| Things | 2,218 | 2,767 | 2,939 | +33% |
| `keep-active` holds | 260 | 267 | 299 | **+39 (+15%) — fastest-growing** |
| Active insights | 330 | 335 | 292 | −38 |
| Open conflicts | 47 | 44 | 40 | −7 |
| Open cues | 23 | 35 | 28 | +5 (peaked at 35) |
| Open plans (`type: plan`) | 101 | 122 | 94 | −7 |
| Past a `due_date`, not terminal | 38 | 49 | 29 | −9 |
| Fired triggers | — | — | 155 (116 > 30 d) | history not reconstructed |

Per workspace, the queues that stand out (`estate-check --health`, `state.py`):

| Workspace | Things | Fired triggers (> 30 d) | Open conflicts (median age) | Open cues (median age) | keep-active (median idle) | In-progress plans untouched > 21 d | Last retrospective |
|---|---|---|---|---|---|---|---|
| A | 1,016 | 12 (0) | 1 (65 d) | 2 (4 d) | 84 (19 d) | 6 of 23 | 116 d |
| B | 332 | **92 (88)** | **22 (121 d)** | 0 | 92 (112 d) | **23 of 27 (median 81 d)** | 116 d |
| C | 423 | 1 (0) | 0 | **11 (11 d)** | 2 | 0 of 1 | none |
| D | 232 | 15 (0) | 5 (143 d) | 1 | 57 (116 d) | 4 of 11 | 94 d |
| F | 120 | 0 | 1 | **7 (84 d)** | 9 | — | 116 d |
| G | 103 | 6 (6) | 3 (153 d) | 0 | 9 | 1 of 1 | 116 d |
| N | 38 | 21 (19) | 0 | 0 | 0 | 1 of 1 | none |
| O | 28 | 0 | 4 (136 d) | 0 | 11 | — | 116 d |

Eleven workspaces have no retrospective on record; the rest last ran one 94–116 days ago. One workspace's
dispatch digest has been silent 11 days against an observed 1-day cadence; two report a digest today.

Unpushed: 0 commits ahead in every workspace with an upstream (autopush); 2 have no upstream; 4 have dirty
working trees (19 files; 14 in D). `estate-sync --status` across all 20: 1.66 s.

### Latencies from git history

| Measure | Root | Workspaces | How |
|---|---|---|---|
| Cues in history | 417 | 306 | `latency.py`: every file whose diff adds `type: cue` |
| — answered in the commit that raised them | 367 (88%) | 235 (77%) | first `status:` line added is `answered` |
| — raised open, answered later | 50 | 38 | |
| — raise → answer, median / p90 / max | **0.02 d / 2.2 d / 10.5 d** | A 3.6 / 7.3 d; C **18.1 / 25.3 d** (max 44.6); F **66.6 / 81.0 d** | first `+status: answered` minus file's first commit |
| — never answered in history | 0 | 33 (F 12, C 11) | |
| Verdicts | 270 not-inflection / 147 inflection (65% not) | 195 / 78 (71% not) | `verdict:` lines |
| Insight creation → promotion, median / p90 | **62 d / 124 d** (46 of 181) | 34 of 413 promoted; 63 dismissed | first `+status: promoted` |
| Version heading → push | same day for 3.53–3.60 (e.g. 3.60.0 dated 12-18, pushed 12-18 10:20) | n/a | CHANGELOG headings vs `git reflog origin/main` ("update by push") |

At the root the cue gate's latency is no longer a wait — 88% are walked in the raising commit. In the
workspaces raised cues wait days to months: the walk depends on an agent session turning up there.

---

## 2. Agent context and tokens

| Item | Characters | ≈ Tokens | Note |
|---|---|---|---|
| `AGENTS.md` (root) | 42,396 | 9,412 (`mdllm tokens`) | Tier 0 |
| `kernel.md` | 8,879 | 2,050 (`mdllm tokens`) | the 12-13 record measured a 24.4k-char kernel; it is now 8.9k |
| Tier 0 total | — | 11,462 | `mdllm tokens .` |
| Tier 1 (6 specs) | — | 42,005 | |
| Tier 2 (20 specs) | — | 101,750 | |
| Full load | — | 155,217 | |
| `session-start .` direct emission | 14,475 bytes | ~3.6k | kernel whole + digest |
| `session-start --digest` | 5,507 bytes | ~1.4k | root; 6.9k on 12-13 |
| Hook channel (`harness-event claude-code session-start`) | 5,602 chars of `additionalContext` | ~1.4k | cap `STARTUP_CONTEXT_CHARACTERS = 9_800`; root uses 57%. Workspace B's digest was 25.4k chars on 12-13 (2.6× the cap); its queues are about the same today (92 vs 103 fired, 22 vs 22 conflicts) |
| Framework skills, `SKILL.md` only | 17,024 (8 files, 1.6–3.6k each) | ~4.3k | largest: `mdllm-a2a` 3,551 |
| Skills with `references/` | orient 15,879; retrospective 16,273; end-session 12,689 | ~4k each when pulled | `du -sb templates/skills/*/` |
| `reckon .` output (root) | 23,080 bytes | ~5.8k | what a reckoning session reads first |
| Release walk perimeter | 274,178 (14 files) | ~68.5k | biggest: manifesto 48.7k, AGENTS.md 41.7k, toolbox 40.2k, framework-map 39.7k |

Cue-walk size for the five most-linked specs (`touchpoints <id> .`):

| Spec | Declared | Literal | Unique dependants | Their combined size | ≈ Tokens if read whole |
|---|---|---|---|---|---|
| manifesto | 52 | 2 | 47 | 894k chars | 224k |
| git-workflow | 37 | 4 | 35 | 653k | 163k |
| change-reconciliation | 37 | 7 | 34 | 487k | 122k |
| thing | 33 | 3 | 33 | 653k | 163k |
| orchestration | 33 | 3 | 31 | 459k | 115k |

Inferred: a walk that reads every dependant whole cannot fit in a 200k context for the manifesto and is most
of one for the others; in practice walkers read excerpts, which is exactly what the record cannot show.

---

## 3. Wall-clock (scratch clone, median of 3, seconds)

| Command | Median | Runs | Note |
|---|---|---|---|
| `python -c pass` | 0.07 | 0.07 ×3 | interpreter baseline |
| `mdllm --help` | 1.22 | 1.21 / 1.22 / 1.32 | **import cost ≈ 1.15 s per process** |
| `validate . --quiet` | 10.86 | 10.86 / 11.76 / 9.36 | 21.5 on 12-13 (loaded) |
| `coherence . --quiet` | **13.62** | 15.84 / 13.62 / 13.52 | slowest pre-commit leg |
| `cues . --staged` (nothing staged) | 2.51 | | |
| `cues . --staged` (one spec line changed) | 3.07 | | refuses; 13 dependants |
| `boundary . --quiet` | 1.12 | | |
| `candidates .` | 1.21 | | |
| `precommit .` (whole coordinator, nothing staged) | **15.97** | 15.97 / 16.10 / 15.42 | ≈ slowest leg + ~2.3 s |
| `precommit .` (staged spec edit) | 15.54 | | refuses at the cue leg |
| commit-msg: `boundary --message` | 1.53 | | |
| commit-msg: `cues --message` (session-end subject) | **10.16** | | the reckoning close check; refuses while unmet |
| `session-start .` | 5.86 | | |
| `session-start . --digest` | 5.98 | | |
| hook: `harness-event claude-code session-start` | **9.81** | 9.43 / 10.69 / 9.81 | estate-sync + session-start |
| hook: `harness-event claude-code pre-write` | 2.92 | | every Write/Edit |
| hook: `harness-event claude-code post-write` | **12.50** | 12.50 / 12.90 / 12.14 | every Write/Edit — runs full validate |
| `estate-sync . --status` | 1.66 | | |
| `reckon .` | 7.89 | | |
| `triggers .` | 2.08 | | 4.7 on 12-13 |
| `cues .` (report) | 1.91 | | 10.1 on 12-13 |
| `touchpoints scalability-guide .` | 1.96 | | |
| `kernel` (writes) | 1.45 | | |
| `docs .` (writes) | 2.14 | | |
| `index . rebuild --signal triggers / schema / relationships / provenance` (writes) | 3.01 / 2.88 / 2.97 / 3.05 | | 11.9 s if all four run |
| `estate-check --health` (root + 20 workspaces) | 100 (one run) | | |
| Test suite `pytest tools/tests -q --durations=20` | **did not finish in 600 s** | | 1,609 tests collected (7.2 s); ~350 (≈ 22%) done at the ceiling → full run ≈ 45 min inferred. See the slowest-tests table below |

**What dominates a commit:** coherence (13.6 s) — validate (10.9 s) is second. The coordinator runs its five
legs concurrently, so their sum (~29 s) collapses to ~16 s. Agent-side, an ordinary root commit ≈ 3 s
(harness gate) + 16 s (pre-commit) + 1.5 s (commit-msg) + post-commit ≈ **21 s**; a `session-end:` commit
adds the 10.2 s close check ≈ **31 s**. (Inferred sums of measured legs; post-commit autopush not timed.)

**What dominates a session start:** the hook's 9.8 s splits into estate-sync (network-free here; real fetches
are bounded at 75 s) and session-start (5.9 s), inside which cProfile shows `reckon_report` 3.3 s and
`archive.committed_candidates` 2.9 s (874 `_rel` calls, 2,466 `Path.resolve` — the 12-13 record's hot spot 3,
still present).

**Hot spots seen today (cProfile, while the suite ran — proportions, not seconds):**
- `coherence`: `repository_view.list_paths` called 25 times = 18.4 of 31.7 s; 23,008 `PurePath.relative_to`;
  `docs_block_findings` 7.7 s.
- `validate`: `validate_corpus` 9.8 of 16.0 s; worktree reads through `repository_view.read_bytes`.
- The 12-13 record's hot spot 1 (`quarantine_findings` spawning `git log -G` per verified import) does not bite
  at the root (1 verified import); it still governs workspaces A and B (record: 79% of B's validate).

**Processes per commit:** one `precommit` spawned 5 Python children and 143 git processes (59 `cat-file`,
41 `rev-parse`, 14 `show`, 14 `ls-tree`, 8 `log`). Across the whole agent commit: harness gate 1 + pre-commit 6
+ commit-msg 2 + post-commit 1 = **~10 mdllm interpreters**, each paying ~1.15 s of import, plus one
`python -c "import yaml"` probe per hook body (≥ 4).

---

## 4. Flow (root, last 60 days: 2026-10-21 → 2026-12-20)

| Measure | Value | How |
|---|---|---|
| Commits | 318 on 42 of 60 days; median 5 per active day, max 35 | `git log --since=2026-10-21 --format=%cs` |
| Per ISO week (43→51) | 11, 17, 8, 13, 7, 12, **78, 106, 66** | |
| Per month | Oct 95 (20 days), Nov 53 (16), Dec 237 (18) | |
| Maintenance-only commits (generated/tool-written surfaces only) | 13% (33/262) in 30 d; 11% (50/443) in 90 d | `estate-check --health` |
| Explicit mechanical fix-ups (re-pin, regenerate, rebuild, drift, "caught up") | 16 of 318 (5%) by subject | subject grep |
| Merge commits (worktree merges) | 30 of 318 (9%) | subject prefix |
| `session-end:` commits vs days with commits | **5 vs 42** (Oct 4/20, Nov 3/16, Dec 1/18) | subject prefix |
| Plans opened / closed per month | Aug 37/15, Sep 8/5, Oct 6/8, Nov 3/0, Dec 8/19 | first commit vs first `+status: completed\|cancelled` |
| Insights created / promoted per month | Aug 76/7, Sep 13/4, Oct 7/23, Nov 10/0, Dec 3/2 | same method |
| Cues created per month | Sep 116, Oct 111, Nov 21, Dec 169 (20 days) | same method |
| Releases | 3.51 (11-03) → 3.52 (12-05): 32 d gap; then 8 releases in 13 d (3.53–3.60) | CHANGELOG |
| Pushes to `origin/main` | 31 since 2026-12-01; none recorded by push between 11-03 and 12-01 (fetches only) | `git reflog origin/main` |
| Worktrees | 14 (main + 11 `agent-*` + this session + one Explorer checkout); the 11 agent branches are merged, HEADs 2026-12-07 → 12-18, 23–172 commits behind `main` | `git worktree list`, `rev-list --count` |
| Unmerged branches | 2: this session (6 ahead, today); `parked/explorer-white-label-presentation` (1 ahead, last 2026-09-02, parked deliberately) | `git branch -a --no-merged main` |

**Where finished work most often sits not moving:**
1. **Insights and holds** — written, judged "keep", never promoted or retired: 123 active at the root (median
   124 d old), 372 keep-active holds estate-wide and rising. The promotion step needs the retrospective, and
   the root's is 64 days overdue; eleven workspaces have never run one.
2. **Fired triggers and conflicts in the less-visited workspaces** — 116 triggers past 30 days and 40 conflicts
   with medians of 4–5 months, almost all in B, D, G, N and O. The work is announced; nobody arrives.
3. **Raised cues in workspaces** — C (median 18 d) and F (median 67 d, 12 never answered): a walk waits for a
   session in that workspace. (At the root this is solved: 88% walked in the raising commit.)

Honourable mention: the session record itself — 5 `session-end:` commits for 42 working days, so most
sessions leave no session-end trace (the coordinator's own observation, now measured at the root).

---

## Method and caveats

- Scripts (scratchpad, not committed): `timeit.py` (3-run medians), `latency.py` (one `git log -p --unified=0`
  pass per repo over things and `*.md`), `state.py` (frontmatter + one `git log --name-only` pass),
  `growth.py` (`git archive <rev> things` into memory at three dates), `spy/sitecustomize.py` (logs every
  `subprocess.Popen` argv during `precommit`).
- "Plans" counts only `type: plan`; workspaces that track work under another type are undercounted.
- Latency parsing takes the first `+status:` line added to a file; a status rewritten in a large refactor
  commit can mis-date a few entries. Archived files are included (history is read, not the tree).
- `estate-check --health` was run from the clone's tool against the live workspace paths; it is stdout-only.
  `session-start` was not run inside any workspace (to avoid writing to private repos), so today's
  workspace digest sizes are not measured — B's is cited from 12-13.
- The scratch clone has no hooks installed and no workspace mirrors; root timings represent the framework
  root only.
- Observed in passing: the Claude Code `PreToolUse Bash|PowerShell` gate matches any command whose text
  contains `git` then `commit` (`case ... in *git*commit*`). A shell command of this survey that only appended
  text to a scratch file (the text mentioned both words) was refused, and the gate evaluated the *session's*
  worktree staged state — another agent's staged `orchestration.md` with 32 dependants — not anything this
  command touched. Each such false match costs the ~3 s cue check and can block unrelated commands.

---

## Test suite — slowest tests (partial)

The required run (`python -m pytest tools/tests -q --durations=20`, 600 s ceiling) **did not finish**: 1,609
tests collected, about 350 done at the ceiling, so pytest printed no durations. A second run with `-v` and a
timestamp on every result line (540 s ceiling, while cProfile runs shared the machine) finished 345 tests in
513 s — alphabetically the files `test_a*` to `test_c*` only. Per-test time is the gap between consecutive
result lines (serial run: the test's own time plus fixture set-up). Inferred full-suite time:
1,609 × 1.49 s ≈ **40 min**.

| Seconds | Test |
|---|---|
| 34.6 | `test_assemble.py::test_reused_diverged_clone_is_reported_and_not_merged` |
| 23.9 | `test_assemble.py::test_reused_clean_clone_fast_forwards_through_shared_sync` |
| 23.7 | `test_assemble.py::test_reused_dirty_clone_is_reported_and_not_resolved` |
| 23.0 | `test_assemble.py::test_reused_dirty_up_to_date_clone_is_still_reported_as_dirty` |
| 21.7 | `test_assemble.py::test_assemble_is_idempotent` |
| 21.4 | `test_assemble.py::test_assemble_end_to_end` |
| 19.5 | `test_adapter_contract.py::test_scaffolded_settings_delegate_each_moment_to_the_neutral_runner` |
| 19.3 | `test_adapter_contract.py::test_scaffold_projects_no_retired_command` |
| 18.7 | `test_adapter_contract.py::test_scaffold_completion_guidance_frozen` |
| 18.5 | `test_conformance_phase1_gate_everywhere.py::TestTheFixtureIsWhatItClaims::test_the_installed_hook_is_live_and_refuses_a_floor_error` |
| 18.4 | `test_adapter_contract.py::test_scaffold_settings_matches_golden` |
| 17.7 | `test_architecture_fitness.py::test_port_only_adapter_survives_scaffold_and_doctor` |
| 14.9 | `test_conformance_phase1_gate_everywhere.py::…::test_the_restated_surface_owes_its_walk` |
| 13.9 | `test_conformance_phase1_gate_everywhere.py::…::test_the_domain_has_no_harness_settings` |
| 13.0 | `test_assemble.py::test_assemble_filters_and_reports_misses` |
| 11.6 | `test_commit_gate.py::test_codex_gate_runs_the_staged_walk_on_the_platform_carrier` |
| 5.1 | `test_board_builder.py::test_answered_cues_collapse_below_real_done_work` |
| 5.0 | `test_clone_depth.py::test_two_remotes_carrying_the_name_stay_no_upstream` |
| 4.5 | `test_board_builder.py::test_domain_filter_reaches_the_health_tiles` |
| 4.5 | `test_board_builder.py::test_domain_filter_lists_every_repo_in_scope` |

By file (seconds, within the 345): `test_assemble.py` 170, `test_adapter_contract.py` 80,
`test_board_builder.py` 71, `test_conformance_phase1_gate_everywhere.py` 47, `test_archive_into_git.py` 36.
The slow tests are the ones that scaffold a real workspace or clone a repository — each pays the same
interpreter-plus-git spawn cost the commit pays. Cheapest relief: a session-scoped scaffold fixture shared by
the read-only tests, and `pytest-xdist -n auto` across the 8 hardware threads.
