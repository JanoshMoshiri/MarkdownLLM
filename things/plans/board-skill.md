---
id: board-skill
type: plan
status: in-progress
version: 1.5
created: 2026-12-02
priority: high
tags: [orchestration, board, seat, derived-view, skill]
linked_things:
  - id: derived-index-specification
    relation: references
    notes: "The board follows the same rule as a derived index: it is regenerated from the records and never stored as a second source of truth."
  - id: conformance-roadmap
    relation: references
    notes: "Each seat's board is how an orchestrating seat sees the work it routes, including this roadmap's phases."
---

# Board Skill

## Why this exists

On 2026-12-01 the operator began running orchestration from bridge sessions:
one per scope, each with a work board. The substrate bridge's board was built
by hand in a separate session and rebuilt whenever the bridge asked. The
operator asked for "every orchestration seat to have a Kanban board of tasks
that they've got to look at and to deal with". The substrate bridge proposed
the same day that the builder become something any bridge can run, given a
scope. On 2026-12-02 the operator asked for the skill to be built.

## What it must be

These constraints come from the operator and from a seat domain's own
decision record:

- **A derived view.** The board is regenerated from the records every time
  it is used. Moving a card means changing a record's status, never editing
  the board.
- **The seat stores only the address.** A seat domain records where its
  board lives (an artifact URL), never the board's content.
- **It reads the seat's own records too.** It reads not just the work owners'
  plans, tickets, cues and triggers, but also the seat's own routing records:
  `workflow-run` things and their `current_stage` (for example, a seat's
  dispatch runs).
- **Agent-ready flags live in owner records.** Whether an item is ready for
  an agent to pick up is a field on the owning record. The board reads it and
  never holds it.
- **Scope is a parameter.** The same builder serves a substrate-only board in
  a public repository and an estate-wide board in a private seat. Nothing
  private enters the public repository: the builder is generic, and each
  seat's board is published privately from that seat.
- **Publication status is visible.** A card whose change is committed but not
  yet on the remote shows that. This was learned on the substrate board on
  2026-12-01.

**Exposure:** no. The skill is framework tooling. Each seat's board stays
private to that seat.

## What the builder does

`python tools/board/build.py --root <repo> [--include <repo>]... --out <file>
[--title <text>]`, run with an interpreter that can import `yaml` (the route
`sh tools/mdllm.sh` selects; the repository `.venv` is one). It reads, and
writes only the `--out` file; it never publishes and never touches a repo.
Since Phase 3 the same builder is also `mdllm board` (the floor's launch
route, same arguments): with no `--out` it writes
`<git-dir>/mdllm/board.html` of `--root`, outside the worktree, and its
output ends with `board-file: <path>` and `board-address: …`.
`--record-address <slug> [--url <url>]` keeps where the board was published
in the clone's local git config (`mdllm.board.slug`, `mdllm.board.url`),
never in a commit; `--address` reads it back; `--cards` lists every card.
The page opens with a doctype, a UTF-8 charset and a viewport.

- **Reads.** Per repository: the records through the floor's own `scan`
  (types `plan`, `workflow-run`, `ticket`, `cue`, `conflict`, under `things/`,
  skipping `/imports/`); the last commit date per file from `git log`; the
  floor's trigger evaluation (`evaluate_results`); the floor's cue report
  (`cues_report`); the files in `<upstream>..HEAD` for publication; and the
  last body change per file, from one `git log -p -U0` over `things`: a
  commit whose every hunk ends above the closing frontmatter fence (tracked
  back from HEAD by each such commit's net line delta) touched frontmatter
  only and is skipped.
  "Today" is `markdownllm.clock.today()`, so `MDLLM_TODAY` pins it.
- **Lanes** (first matching rule wins). A terminal status (`completed`,
  `cancelled`, `closed`, `resolved`, `answered`, `abandoned`) goes to Done, only
  if touched in the last 7 days or in an unpublished commit, else dropped.
  Then: `ticket` to Waiting; `cue` or `conflict` to Decide; a record with a
  fired trigger to Review due; `blocked` to Waiting; `paused` to Paused;
  `in-progress` or `active` to Doing if touched within 21 days, else Stalled;
  anything else to Backlog. Lanes use the last commit of any kind, since a
  status change is real movement and lives in frontmatter. Within each lane
  cards sort critical, high, medium, low, then no priority, then by
  staleness. In Done, real records come first and answered cues sit behind
  one "N answered cues" control that expands them.
- **Runs as stage cards.** An explicit `workflow-run` shows its
  `current_stage`. A `workflow-definition` with a `carrier` makes every thing
  of the carrier type a run of it (workflow-state.md, Carrier Binding): the
  card shows `stage <status>`, mapped through `carrier.map` when present,
  resolved by the floor's own `workflows.carrier_types` and `stage_of`. A
  seat's dispatches are read this way.
- **Badges.** priority (not on Done cards); type and status;
  `stage <current_stage>` on a `workflow-run`; `agent-ready` when the record
  says `agent_ready: true`; review fired (date of the fired time trigger);
  trigger (date, within 30 days); cue owed (changed with no reconciliation
  cue raised); committed locally, not yet published; `body unchanged N days`
  (days since the last body change, so a bulk frontmatter pass such as a
  reckoning's dispositions does not reset it; a pass that also writes a body
  section still counts); and the repository name when more than one
  repository is in scope.
- **Why it fired.** A card with a fired trigger carries a "Fired:" line: the
  trigger's condition, with the declaration's `note` when it has one.
- **Domain filter.** When more than one repository is in scope, the filter
  bar carries a "domain" dropdown: "All domains" plus one option per
  repository, named as the card badge names it. It narrows every lane, the
  lane counts and the header stats, and combines with the other filters
  (AND). The health tiles follow it: other repositories' publication tiles
  hide, and the triggers, cues and runs tiles show the chosen repository's
  figures (precomputed per repository by the builder). Like the other
  filters it is not remembered across reloads. With one repository in scope
  the dropdown is omitted, not disabled.
- **Phase counts.** `phases x/y` from `- [x] **Phase` lines, replaced by
  `items P0 a/b ...` when the body has `### Phase N` sections.
- **Output.** One self-contained HTML page: header from the scope and date,
  health tiles (publication per repository, triggers, cues, workflow runs),
  filters, the lanes, and a footer listing triggers due within 7 days.
- **Agent-ready.** The board reads an optional boolean `agent_ready: true` on
  the owning record and never stores it; the name and meaning are fixed by
  `agent-ready-is-an-owner-field-2026-12-02`.

## Phases

- [x] **Phase 1, harvest.** Take the working substrate board builder (built
  2026-12-01 in the board session) as the starting point, rather than writing
  a new one. Record what it reads, how it sorts records into lanes, and what
  it outputs. Done 2026-12-02: the builder and its template live in
  `tools/board/` (`build.py`, `board.tpl.html`); the account is under
  "What the builder does".
- [x] **Phase 2, generalise.** Add scope as a parameter (which repositories to
  read, and which seat's own records). Add workflow-run stages as a source.
  Read agent-ready flags from owner records. Add the local-only/published
  badge. Keep the output a single self-contained page suitable for a private
  artifact. Done 2026-12-02: `--root`, repeatable `--include`, `--out`; every
  input derived; tests in `tools/tests/test_board_builder.py`.
- [x] **Phase 3, the skill.** A command or skill that any seat can invoke to
  regenerate and republish its board from its records, and that stores only
  the board's address in the seat. Ship it the way `/orient` and `/watch` are
  shipped (templates projected into harness adapters). Done 2026-12-05 on the
  operator's approval ("We want that to work for everyone."): `mdllm board`
  is the launch route to the same builder (`--root`, `--include`, `--title`);
  with no `--out` it writes `<git-dir>/mdllm/board.html`, outside the
  worktree. The address lives in the clone's local git config beside the
  seat (`mdllm.board.slug`, `mdllm.board.url`), set by `--record-address`
  and read by `--address`, so it never enters a commit. `/board`
  (`templates/commands/board.md`, projected to `.claude/commands/`) builds,
  then republishes a private Claude artifact to the stored slug or creates
  one and records it; `templates/copilot-prompts/board.prompt.md` is the
  build-only form for a harness with no artifact tool. The page template now
  opens with a doctype, a UTF-8 charset and a viewport.
- [ ] **Phase 4, proof.** The substrate bridge regenerates its board with the
  skill, and a private seat regenerates an estate-wide board with it. Both
  match their records, and no private content enters the public repository.

## Log

- 2026-12-02: created at the substrate bridge on the operator's request,
  relayed from a private seat. The build is delegated.
- 2026-12-02: Phases 1 and 2 built. Harvested the substrate builder into
  `tools/board/`; scope is `--root` plus `--include`; today, triggers, cues,
  publication and record reading all come from the floor and git, none copied
  by hand; workflow-run stages and an optional `agent_ready` boolean are shown.
  Phase 3 (the skill and its harness projection) is next.
- 2026-12-02: carrier-bound runs added on the coordinator's correction: things of a definition's carrier type show as stage cards, via the floor's carrier resolution.
- 2026-12-03: domain filter added on the operator's request ("a domain drop
  down so you can filter by domain"): a dropdown over the repositories in
  scope, applied client-side to cards, lane counts, stats and health tiles;
  omitted with a single repository. Tests in `test_board_builder.py`.
- 2026-12-03: on the coordinator's follow-up, four board fixes: answered
  cues collapse behind a count in Done (they were 39 of 40 Done cards);
  fired cards say why (condition plus the trigger's `note`); Done cards drop
  the priority badge and lanes sort strictly by priority, an unknown value
  last; the age badge reads the last body change, skipping frontmatter-only
  commits, while lanes keep the any-commit age.
- 2026-12-05: Phase 3 built on the operator's approval. `mdllm board`, the `/board` command and its build-only Copilot prompt; the address kept in local git config, never the repository; the charset fix that garbled the middle dot when the page was opened from disk. Existing workspaces receive `/board` by domain refresh, the way they received `/watch`. Phase 4 (the proof on two boards) is next.
- 2026-12-09: Phase 4, substrate half: the substrate bridge regenerated its board with the skill (119 cards at `7342d9e`; the template now carries its own doctype and charset, no hand fix needed) and republished it to its own address. Only public record ids appear on it. The box stays open for the other half, a private seat regenerating an estate-wide board.
