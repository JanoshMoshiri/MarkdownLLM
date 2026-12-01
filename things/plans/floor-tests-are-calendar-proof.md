---
id: floor-tests-are-calendar-proof
type: plan
status: completed
version: 1.5
created: 2026-12-01
priority: high
tags: [ci, tests, floor, reckoning, time-bomb]
linked_things:
  - id: floor-structure-residue
    relation: references
    notes: "That plan owns the floor's CI and test-structure residue; this one is a single defect class found in the same pipeline, kept separate because it has its own finish line."
  - id: the-reckoning
    relation: references
    notes: "The failing assertion is the reckoning's session-end close: an age rule in reckon.py made a fixed-date fixture owe an item once the calendar passed it."
---

# Floor Tests Are Calendar-Proof

## Why this exists

On 2026-12-01 the public repo's `deterministic-floor` workflow went red on
both pushes of the day (runs 46660428632 on `f21d06d` and 46660597282 on
`1148966`), on ubuntu-24.04 and windows-2025 alike, at the "Floor self-tests"
step. 1 failed and 1,215 passed:

`tools/tests/test_cues.py::test_a_session_end_commit_opens_once_the_close_is_met`

Neither push changed code. The cause is the calendar. The `_seed_surface`
fixture writes an insight dated `created: 2026-08-01` that two live leaves
cite. `reckon.py` owes a "promote or state why it stays" item on a cited,
never-promoted insight once it reaches `2 × INTERVALS["insight"]`, which is
120 days. That fell on 2026-11-29, so the test's close stopped being "met".
The last green run was on 2026-11-28, at 119 days.

This defect class is wider than one test. About 30 test files carry fixed
`created: 2026-…` dates, and any of them can cross a 30-, 60- or 120-day rule
as the real date moves.

**Exposure:** no. This is the framework's own test suite, and no domain rests on it.

## Phases

- [x] **Phase 1 — green now.** Make the failing test independent of today's
  date with the smallest change. For example, give the fixture insight
  `settles_when:` in that test only, which the promotion rule already skips.
  Run the full floor self-test suite locally. Commit.
- [x] **Phase 2 — a fixed "today" through the gate path.** `reckon_report`
  and `close_report` already accept `today=`, but the commit-gate path the
  tests use (`_run_staged`) does not pass it through. Add a single
  test-controllable source of "today" on that path, with no change to
  production behaviour. Use it in the fixtures. Run the full suite and commit.
- [x] **Phase 3 — audit the dated fixtures.** Go through the tests carrying
  fixed dates. For each one, either pin it to the fixed today or confirm that
  no age rule can reach it. Name any that can't be fixed cheaply. Commit.
- [x] **Done when:** the suite passes locally with the system clock moved
  forward a year (or an equivalent check), and a pushed commit turns
  `deterministic-floor` green. Pushing is the operator's act.

## Log

- 2026-12-01 — diagnosed by a delegated read from the substrate bridge
  session. Plan created there, and the phases handed to a subagent.
- 2026-12-01 — Phase 1 landed. `test_a_session_end_commit_opens_once_the_close_is_met`
  now commits `settles_when: 2099-12-31` onto the seeded insight before the
  close. That is the promotion rule's own skip, so the close no longer depends
  on today. Test-only: `_seed_surface` is unchanged for the other gate tests.
  Full floor self-tests, run as CI runs them: 1,210 passed, 14 skipped,
  0 failed (before: 1 failed, 1,209 passed).
- 2026-12-01 — Phase 2 landed. New `tools/markdownllm/clock.py`: `today()`
  returns `MDLLM_TODAY` (YYYY-MM-DD) when set, else `date.today()`; a
  malformed value raises rather than falling back. Production is unchanged
  when the variable is unset. The gate path reads it: `reckon_report`,
  `keep` and `close_report` (through `rep["today"]`) in `reckon.py`, and in
  `touchpoints.py` the cue window, `raise_cues`, `staged_report` and
  `raise_staged_cues`. The test harness gains `FIXED_TODAY = 2026-08-15` and
  `pin_today(monkeypatch)` in `corpus_harness.py`. `test_cues.py` pins it for
  every test through an autouse fixture, so the Phase 1 `settles_when`
  workaround is gone: the pin alone keeps the 2026-08-01 fixtures 14 days old.
  One test, `test_a_cue_created_today_covers_the_days_later_edits`, pins to
  the run's own day instead, because the carrier compares the cue's day with
  the commit's git date and the test dates nothing literally. Three clock
  tests were added to `test_reckon.py`, including the 2026-11-28/11-29 edge.
  Full suite: 1,213 passed, 14 skipped, 0 failed.
- 2026-12-01 — Phase 3 landed. The audit's instrument is a process-wide clock
  shift, now committed as `tools/tests/clock_shift/sitecustomize.py` with a
  "Calendar independence" section in `tools/tests/README.md`. It moves
  `date.today()`, `datetime.now()` and `date.fromtimestamp()` (file mtimes),
  and dates every commit a test makes at the shifted "now" through
  GIT_AUTHOR_DATE and GIT_COMMITTER_DATE. That is the world a future run
  really sees. A pinned `MDLLM_TODAY` is not moved.
  Control: the pre-fix `test_cues.py` from `9a0a958` passes at −5 days and
  fails at +0 and +365, so the shift reproduces the original failure.
  Full suite under the shift: +30, +120, +240, +365 and +730 days were all
  1,213 passed, 14 skipped, 0 failed. No fixture in the suite meets an age
  rule within two years.
  The first +365 run, before mtimes were shifted, failed one test:
  `test_stale_trigger_reads_git_history_not_mtime`. That was a harness
  artefact (a fresh file's mtime read as a year old), not a time bomb.
  Per-file disposition of the ~30 files with literal dates:
  - **Pinned to a fixed today.** `test_cues` uses the clock pin. These pass
    `today=`: `test_reckon` (`_reckon`, `keep`), `test_health`,
    `test_workflows` and `test_seat`.
  - **Relative to the run.** `corpus_harness.RECENT`; `_days_ago` in
    `test_digest_signals`; `test_cohesiveness_sensors`; the commit dates
    `test_estate_sync` sets from `now()`. Explicit old git dates (the
    `test_mdllm` stale-trigger tests) are monotone: old stays old.
  - **No age rule reads the date.** `test_calc` (statement rows), the
    `test_mdllm` ticket-shape cutover dates (compared to a fixed rule date,
    not today), `test_membrane` (`source_checked` is displayed, not aged),
    `test_watch`, `test_strict_yaml`, the template, structural and
    repository-view tests, and the rest.
  - **Clock-dependent but tolerant.** The `cmd_reckon` paths in
    `test_reckon` read the real clock. Their assertions hold either side of
    their trigger dates (2026-12-20). The shifted runs confirm this, so they
    were left as they are.
  Nothing is left that could not be fixed cheaply. Outside this plan's
  reach: the age rules in `validation.py`, `triggers.py`, `session.py`,
  `health.py` and `provenance.py` still call `date.today()` directly. Their
  tests are calendar-proof today, as shown above. Routing them through
  `clock.today()` is a choice for later, not a defect.
  The "Done when" box is left open. Its local half is met: the clock-shift
  runs above stand in for moving the system clock. Its other half, a pushed
  commit turning `deterministic-floor` green, waits on the operator's push.
- 2026-12-01 — awaiting the operator's push; origin CI still red on
  `f21d06d`/`1148966`. Status stays `completed`; the open "Done when" box
  closes when a pushed commit turns `deterministic-floor` green.
- 2026-12-01 — done. Pushed `1148966..5a3618c` under the conformance phase-publish grant; `deterministic-floor` run 46719605132 is green on ubuntu-24.04 and windows-2025. The "Done when" box is ticked.
