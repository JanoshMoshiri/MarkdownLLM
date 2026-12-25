---
id: toolbox
type: guide
status: draft
version: 1.2
created: 2026-12-05
tags: [toolbox, cli, reference, hooks, adapters, operator]
linked_things:
  - id: operator-guide
    relation: complements
    notes: "Split from the operator guide on 2026-12-05 (public-docs-face-build D5): the guide is the walkthrough, this page is the tool's reference. Every subcommand, its when-line, what runs at every commit and the adapters moved here whole."
  - id: orchestration-specification
    relation: references
    notes: "The hooks and bindings the commit legs and the adapters wire."
  - id: change-reconciliation-specification
    relation: references
    notes: "The cue gate the commit legs report. Declared so a change to the gate's rule walks this page, as D1 declared it for the glossary and limitations."
  - id: git-workflow-specification
    relation: references
    notes: "Publication, autopush and the machine axis the estate-sync and publish lines describe."
---

# The Toolbox

Everything runs through one entry point:
`mdllm <subcommand> [path]` — on Windows `tools/mdllm.ps1`, elsewhere `sh tools/mdllm.sh` (the
implementation lives in the `tools/markdownllm/` package beside it — one
module per responsibility). Most of these run *for* you — via the pre-commit
hook, CI, or the agent — but all of them are yours to invoke directly. The
[operator guide](operator-guide.md) is the walkthrough; this page is the
reference.

Requires Python 3.10+ and PyYAML (`tiktoken` optional, for `tokens`).

## Every subcommand

<!-- generated:toolbox -->

| Subcommand | Usage | The tool's own description |
|---|---|---|
| `adapter-install` | `mdllm adapter-install --harness {all,antigravity,claude,claude-code,codex,cowork,openclaw,perplexity} [--dry-run] [--refresh-legacy] [path]` | show and safely apply a project-local harness adapter diff |
| `archive` | `mdllm archive [--apply] [--id ID] [--restore ID] [path]` | archive into git: list the finished things in `things/` that no live thing references; --apply removes them and stages a register row each (commit as `archive:`); --restore brings one back |
| `assemble` | `mdllm assemble --config CONFIG [--root ROOT] [filters ...]` | config-driven estate assembly for an environment that started without one: clone the configured domains, resolve real default branches (never guessing), install floor hooks, set identity, leak-check, then per domain run sync + session-start --contract (the Tier-0 contract enters the transcript) + full triggers + imports coverage; closes with the BRANCH MAP and an honest handoff. Credentials: ambient, or GH_PAT/MDLLM_GIT_TOKEN command-scoped |
| `autopush` | `mdllm autopush [--timeout TIMEOUT] [path]` | post-commit publication leg: push the current branch to its upstream only when AGENTS.md declares literal git.autopush: true (all other states are off); bounded, never forces, rejection surfaced as DIVERGED never resolved; exit 0 always |
| `board` | `mdllm board [--root ROOT] [--include PATH] [--out OUT] [--title TITLE] [--cards] [--address \| --record-address SLUG] [--url URL]` | the seat's work board: regenerate one self-contained HTML page from the records of --root and each --include; writes only that file (outside the worktree), never publishes; the seat keeps only the published address, in local git config |
| `boundary` | `mdllm boundary [--message FILE] [--history] [--audit-terms] [--quiet] [path]` | disclosure-boundary check: staged additions, filenames, or a commit message against the LOCAL .boundary-terms file (gitignored; absent => no-op) |
| `bundle` | `mdllm bundle --harness {antigravity,claude-code,codex,cowork,openclaw,perplexity} [--out OUT] [--hash]` | render a harness's estate-level distribution bundle from framework-owned templates — config derived from the local estate's remotes and git identity; output is PRIVATE (names your repos) and lands in a gitignored build directory |
| `calc` | `mdllm calc [--thing ID] [--expr E] [path]` | evaluate declared derivations (`computed:` blocks) — the floor does every sum; reports, never writes |
| `candidates` | `mdllm candidates [--view {worktree,index}] [path]` | pre-commit advisory: for staged MODIFIED things whose frontmatter appears, disappears or changes identity, surface the cue question (a modification's question is the gate's: `cues --staged`) and the serve-side notice (exposed => this change publishes); never blocks, exit 0 always |
| `cascade` | `mdllm cascade id [path]` | post-completion cascade: what a thing's completion unblocks downstream (mirror of touchpoints) |
| `changelog` | `mdllm changelog [--since SINCE] [path]` | draft a CHANGELOG entry from commits |
| `checks` | `mdllm checks [--prove [ID] \| --staged \| --message FILE] [path]` | the workspace's own checks: each `hard_hooks` rule that carries `run: checks/<id>`, and what holds it. The listing runs nothing |
| `cloud` | `mdllm cloud [--harness {antigravity,claude-code,codex,cowork,openclaw,perplexity}] [--out OUT] [--config CONFIG] [--workspace-directory WORKSPACE_DIRECTORY] [--layout {nested,siblings}] [--primary-kind {domain,repository}] [--repository REPOSITORY] [--maintenance] [--preview] {configure,check,prepare,probe,status,start} [path]` | configure, prepare and inspect a multi-repository hosted workspace around the host's checkout |
| `coherence` | `mdllm coherence [--window WINDOW] [--quiet] [--view {worktree,index}] [path]` | dark-region checks: generated-artifact freshness, catalog/filesystem, stale labels |
| `cues` | `mdllm cues [--raise] [--staged] [--view {worktree,index}] [--message FILE] [path]` | the cue question, persisted: the open `type: cue` things the commit gate raised, each awaiting its walk; session-start emits the same line every session — reports; exit 0. --staged reads the commit in hand instead — the single point a cue is made: a definition surface that loses or replaces a body line (or gains one inside a kernel block), or any thing closed while live work still points at it, with no walk on record; exit 1 while one is owed — the git pre-commit hook refuses the commit on that (--view index), and the harness's gate refuses it earlier and tells the agent to walk the dependants now, asking the operator only for what it may not settle; --message asks the close of a session-end: commit (the git commit-msg hook). The git hooks' refusal follows the repository's git gate: undeclared, every repository blocks; a schema declaring `options: {git_gate: report}` reports and lets the commit through |
| `dispatch-inbox` | `mdllm dispatch-inbox [--ack NAME] [path]` | list what the last unattended run left for the operator in this clone's local dispatch directory (results waiting, the newest scheduled check's fired lines, the last launch's outcome); --ack moves one result to results/seen/. Read-only without --ack |
| `dispatch-jobs` | `mdllm dispatch-jobs [--scope REPO] [--preflight] [--lookback] [--harness NAME] [--model NAME] [--max-lookbacks N] [--timeout-minutes M] [--force REPO] [--dry-run] [path]` | the scheduled run's jobs beside its dispatch launch: --preflight writes a result for each repository in scope the run will skip (uncommitted, diverged, or missing an input it declares); --lookback runs the fortnightly look-back for the root and the scope (a draft retrospective with a proposed verdict on every open insight and past promotion, committed; nothing applied) |
| `dispatch-payload` | `mdllm dispatch-payload [--scope REPO] [--stop-condition TEXT] [--launch-context TEXT] [path]` | compose the dispatch launch TEXT for a scheduler tick: resolved inputs + the standing dispatch prompt emitted whole, with an integrity trailer. Read-only — prints and exits, writes nothing, so it is safe inside a shell substitution on any host |
| `docs` | `mdllm docs [--check] [path]` | regenerate the derived blocks in docs/ (the toolbox page, what runs at every commit, the adapters, the operator guide's plan statuses, the framework-map edge list) from the live tool, the registry and frontmatter |
| `doctor` | `mdllm doctor [--harness {all,antigravity,claude,claude-code,codex,cowork,openclaw,perplexity}] [path]` | probe the environment: floor prerequisites, history completeness (shallow clones), hook execution, framework version drift |
| `domain-kernel` | `mdllm domain-kernel [--check] [path]` | generate/refresh a domain AGENTS.md's managed operative blocks |
| `done` | `mdllm done {show,use,check,run,flag,agree,guard,cost} ...` | done files: show or choose the active one, check and run its agreed test of done (output kept as evidence), stop and flag, record the agreement, and report cost per done file |
| `estate-check` | `mdllm estate-check [--health] [paths ...]` | operator-axis batch of imports-check over consumer roots — named explicitly, or (no args) the local clones the estate-sync walk finds; ephemeral per-consumer reads, never an index |
| `estate-sync` | `mdllm estate-sync [--silence-exit] [--status \| --require-fresh] [--timeout TIMEOUT] [paths ...]` | sync before orienting: fetch + ff-only pull across the estate's repos (root + domain(s)/*); completes a shallow clone's history; compares an upstream-less branch with its same-name remote ref; divergence reported, never resolved; never pushes; --status = publication debt from cached refs, no network; --require-fresh = fail if sync used cached or unresolved state |
| `eval` | `mdllm eval [--fixture FIXTURE] [--run] [--model MODEL] [--trials TRIALS] [--bare] [--condition {framework,bare,bare-coached}] [--report] [--dry-run] [--timeout TIMEOUT] [path]` | check a golden-scenario fixture against domain state |
| `external-trust` | `mdllm external-trust [--path PATH] [--hash EXPECTED_HASH] [--allow {command,network,headers,body-read} [{command,network,headers,body-read} ...]] {review,trust,revoke} [server]` | review, hash-confirm, or revoke clone-local authority for one .mcp.json server entry; repository content is inert by default |
| `harness-event` | `mdllm harness-event {antigravity,claude-code,codex,cowork,openclaw,perplexity} {session-start,post-write,pre-commit,pre-write} path definition_hash` | internal project-hook dispatch for one ordered lifecycle binding |
| `imports-check` | `mdllm imports-check [path]` | re-quarantine-on-drift: check a domain's external imports against their sources' exposed faces (both directions: stale = source moved, diverged = mirror moved) |
| `index` | `mdllm index [--signal {triggers,schema,relationships,provenance}] [--staged] [path] {check,rebuild}` | check or rebuild derived indexes |
| `install-hook` | `mdllm install-hook [--no-test] [--uninstall] [path]` | install the three mdllm git hooks (pre-commit, commit-msg, post-commit) and execution-test pre-commit where git supports it |
| `kernel` | `mdllm kernel [--check] [path]` | generate kernel.md from spec kernel blocks |
| `mcp-serve` | `mdllm mcp-serve [--http] [--port PORT] [--host HOST] [--token [TOKEN]] path` | serve a domain's exposed face over MCP — the cross-domain producing side (read-only). Default transport is stdio (the client spawns the server); --http serves the same face over Streamable HTTP, loopback-only (public exposure waits for the OAuth 2.1 leg) |
| `precommit` | `mdllm precommit [path]` | the pre-commit legs (boundary + validate + coherence + the cue gate + the workspace's own checks + candidates) run concurrently against one frozen candidate tree; composes the individual commands without changing their semantics; the cue gate refuses or reports per the repository's git gate |
| `proposals` | `mdllm proposals [--rule ID] [--as RULING] [--words TEXT] [--until YYYY-MM-DD] [--tally] [--capture] [--scope REPO] [--harness NAME] [--model NAME] [--force REPO] [--dry-run] [path]` | what the scheduled run suggests and the operator decides: list what waits with its evidence and the score by model; --rule records one answer; --capture is the scheduled run's half |
| `provenance` | `mdllm provenance [--view {worktree,index,commit}] [--revision REV] [path]` | validate provenance chains (provenance.md) |
| `publish` | `mdllm publish [--authorize-once] [--accept-red] [path]` | guarded publication: push the current commit only with standing literal git.autopush: true or an explicit one-shot human instruction; then use the repo's REAL default branch — branch READ (mdllm.defaultbranch / origin HEAD), never typed; checkout must match; remote ref must already exist (never creates one); fast-forward only; remote tip re-verified. Where AGENTS.md declares git.publish_after_green, the commit first goes to a candidate branch (exit 4: waiting) and the default branch moves only once that exact commit has passed the named workflow. Credentials: ambient, or GH_PAT / MDLLM_GIT_TOKEN via a command-scoped header (never on disk, redacted from output) for ephemeral containers where autopush honestly fails |
| `reckon` | `mdllm reckon [--imports] [--apply] [--rates] [--close] [--composition] [--keep ID] [--reason REASON] [--until YYYY-MM-DD] [path]` | the reckoning: every attention item's disposition candidate with its evidence — active insights, open conflicts, open cues, fired triggers, imported mirrors, stale work — in three bands: mechanical (derivable from a field or a git fact), settled (the agent decides by citing the record), residue (the operator rules). Read-only; exit 0; it proposes and never marks a verdict |
| `refresh` | `mdllm refresh [--seal] [path]` | floor-only domain refresh: report version delta + unseen CHANGELOG; --seal bumps seen |
| `runtime-probe` | `mdllm runtime-probe [path]` | report, per interpreter candidate, whether it exists and whether the floor's dependency loads — the reproducible runtime check for any harness's shell (framework root or a directly opened nested domain) |
| `scaffold` | `mdllm scaffold [--harness {all,antigravity,claude,claude-code,codex,cowork,none,openclaw,perplexity}] [--autopush {true,false}] path` | deterministic domain birth: templates, nested repo, .gitignore isolation, hook, first commit |
| `seat` | `mdllm seat [--set ACTOR] [--agent AGENT] [--email EMAIL] [--clear] [--stall-exit] [--stall-hours STALL_HOURS] [--abandon-hours ABANDON_HOURS] [--turn-budget TURN_BUDGET] [path]` | the seat: which agent sits in this clone, under which git identity, and whether a turn it committed never left — read-only; `--set <actor>` declares the seat (clone-local config and the clone's git identity; nothing outside the clone changes), `--clear` withdraws it |
| `session-start` | `mdllm session-start [--contract] [--kernel] [--digest] [--assert-head FULL_SHA] [path]` | emit the session-start ritual (version + velocity) for a harness startup hook to inject |
| `skills` | `mdllm skills {sync,migrate,used} ...` | workspace skills as standard Agent Skills (`skills/<name>/SKILL.md`): `sync` copies each to every harness folder and removes the retired ritual commands it wrote; `migrate` converts the older `skills/*.skill.md` layout (dry run unless --apply); `used` reads the record of skill use back from git |
| `ticket` | `mdllm ticket {send,new} ...` | write a ticket's turn: replace the message, keep the standing list, set whose turn it is; checks the result and never commits |
| `tokens` | `mdllm tokens [path]` | measure spec token costs by tier |
| `touchpoints` | `mdllm touchpoints id [path]` | Assimilate beat: what a thing's change disturbs (declared edges + literal refs) |
| `triggers` | `mdllm triggers [--estate] [--json] [--fired-exit] [path]` | evaluate trigger conditions; --estate sweeps every local clone with a roll-up (run after estate-sync) |
| `validate` | `mdllm validate [--quiet] [--view {worktree,index}] [--file PATH] [path]` | Levels 1-3 mechanical validation |
| `vault-map` | `mdllm vault-map [--out NAME] [--views {obsidian}] [--commits N] vault` | generate a map folder beside a folder of domains, for markdown-vault tools: each thing's structural references as links, the open work and the newest commits per domain; writes only its own folder |
| `watch` | `mdllm watch [--role ROLE] --definition DEFINITION [--run RUN] [--field FIELD] [--remote REMOTE] [--branch BRANCH] [--interval INTERVAL] [--exit-on-wake] [--once] [--state STATE] [path]` | the doorbell: poll the remote ref and report when a watched thing reaches a stage this role acts at; reads only, never writes |
| `workflows` | `mdllm workflows [--emergent] [--draft] [path]` | workflows and their runs: each definition with its carrier-derived runs by stage and the departures history shows since it last changed; --emergent adds the paths the record supports as a workflow no definition binds, with evidence; read-only except --draft; exit 0 |
| `worklog` | `mdllm worklog [--write] [path]` | print a session-grouped view of the commit stream (on-demand; not committed) |

<!-- /generated:toolbox -->

### When you'd type each one yourself

The table above is generated from the tool itself — `mdllm docs` rebuilds it,
and the pre-commit coherence leg refuses a commit where it has drifted. What
the tool cannot say is *when an operator reaches for it*. That is authored, one
line per subcommand, here — and checked the other way: a subcommand with no
line, or a line for a subcommand that no longer exists, is a coherence Error.

- **`adapter-install`** — Run with `--dry-run` first. It preflights a *project-bound* adapter, shows every decision and the exact owned diff, and merges only the selected surface. `--refresh-legacy` replaces only an exact adapter-declared historical span, and only when doctor names a legacy ID — rerun without `--dry-run` only after reviewing that diff. A run-time-bound adapter has no install target; do not invent one.
- **`archive`** — When you want to see what has finished and could leave the tree: it lists the things in `things/` that are done and that nothing live points at. You rarely type `--apply` — the reckoning's close archives them as part of its mechanical band, in one `archive:` commit, and git keeps every file at the commit that last held it. `--restore <id>` when live work turns out to rely on one: the file comes back from git and its register row goes.
- **`assemble`** — When a session starts somewhere your workspaces do not yet exist — a fresh cloud container, a new machine. It clones the configured workspaces, resolves their real default branches, installs the floor hooks, sets identity, leak-checks, then per workspace runs sync and `session-start --contract` so the Tier-0 contract enters the transcript. Credentials are ambient or command-scoped, never on disk.
- **`autopush`** — Run by the post-commit hook; by hand only when diagnosing publication debt. It sends only when the repo literally declares `git.autopush: true` — false, absent or malformed is off — and a rejected push is surfaced as divergence, never forced. Where `git.publish_after_green` is declared too, it holds the default branch and leaves the send to `publish`.
- **`board`** — When you want to see the work a seat has to look at: it regenerates one HTML board from the records of `--root` and each `--include` repository the seat covers, writes it inside the git dir (never the worktree), and prints the file and the stored address. Moving a card means changing its record, never the board. `--record-address <id> --url <url>` keeps where the board was published in the clone's local git config, never in a commit. In Claude Code, `/board` does the build and the private republish for you.
- **`boundary`** — Before any publication event; `--history` for a full-archive audit. `--audit-terms` when the boundary starts refusing commits you believe are clean: it turns the check on the local gitignored `.boundary-terms` itself — an entry that occurs in this repo's *own tracked content* is either noise keeping the other legs permanently red, or a leak already committed — and reports by line number, never by term.
- **`bundle`** — When a run-time-bound harness (Cowork, Perplexity) needs its account-level bundle. The output names your private repos, so it lands in a gitignored build directory and is never committed.
- **`calc`** — Ingesting a statement or preparing a return: the tool does every sum over the `computed:` derivations a thing declares — a body table, a frontmatter list, a field across selected things — and `validate` re-checks the same blocks at every commit. Exit 1 on disagreement; `--expr` for an ad-hoc pivot. Grammar: `docs/calculation-reference.md`.
- **`candidates`** — When a pre-commit cue line surprises you: which staged things are reconciliation-cue candidates, and why.
- **`cascade`** — After completing a thing with dependants: "what did I just unblock?"
- **`changelog`** — Framework release prep: drafts the entry from the commit stream since a ref; you set the version, write the one-paragraph summary, and add the `### Walked set` the floor asks of every release (`git-workflow.md` → The Release Walk).
- **`checks`** — To see which rules this workspace holds with a program of its own, and which program. `--prove` after writing or changing one: it must refuse every kept mistake in `bad/` and let through everything in `good/`. The listing runs nothing; the git hooks run the rest.
- **`cloud`** — When Codex Cloud selects one GitHub repository but the task needs a framework and several workspace or code repositories. Configure and check the versioned bootstrap, prepare the host checkout, probe each remote, emit a selected workspace's contract and inspect per-repo state. See [Codex Cloud setup](../adapters/codex-cloud.md).
- **`coherence`** — After adding or removing a spec, or on suspected drift between a generated surface and its source. Corpus-general (generated artifacts, a workspace's managed blocks, stale `stable` labels, dead vocabulary); the framework-only checks — this page's blocks among them — switch on at a `.markdownllm` root. Runs in the pre-commit hook, so you rarely type it.
- **`cues`** — To see every open cue in full, when the digest's *Reconciliation cues* line is long, or before a retrospective (it is scan 4's work list). `--staged` is the commit gate, and `--staged --raise` writes the cue it asks for; you rarely type it — when it refuses an agent's commit, the agent walks the dependants of what it changed, revises what no longer holds, and asks you through the harness's own prompt only for a touchpoint it may not settle. Most walks never reach you.
- **`dispatch-inbox`** — Rarely: session start already shows what the last unattended run left you — results a background job wrote for you, the newest scheduled check's fired lines, a launch that did not return, what the newest digest needs of you (at the framework root, the digest of every workspace the last run covered, overdue items first). Type it to see the whole list when that section points past its cap, and `--ack <name>` once you have handled a result, so it stops being shown. A background job writes its result with `write_result()` in `tools/markdownllm/dispatch_inbox.py`, whose docstring is the file format.
- **`dispatch-jobs`** — Almost never: the scheduled tick runs it, `--preflight` before its launch and `--lookback` after. Type `mdllm dispatch-jobs . --lookback --dry-run --scope <repo>` to see what a look-back would read (its launch text is saved, nothing is launched), or `--force <repo>` to run one before its fortnight is up. The session it launches can read the repository's files and nothing else. The look-back writes a draft retrospective with a proposed verdict on every open insight and past promotion; you rule on them in chat, and nothing is applied until you do.
- **`dispatch-payload`** — Only when hand-checking what a scheduled tick will hand a session, or composing the one-line command a host's job entry runs. It refuses to compose a launch with no stop condition. Registering the job stays your act — it is permission-bearing. A workspace that needs a fact only the machine can supply names it in its own `AGENTS.md` frontmatter (`inputs:`, a list of `- name: drafts-folder` with a `description:`); the machine supplies the value in `.git/mdllm-dispatch/launch-settings.yaml` of the clone the tick runs from (`domain/<name>:` then `  drafts-folder: D:\Drafts`), never in a tree. A supplied value reaches the run in the launch text under its workspace; a missing, blank or unreadable one leaves that workspace out of the run, and the preflight names it, the input and that file at the next session start. A scoped run left with nothing is refused, never widened to the estate walk.
- **`docs`** — Framework maintenance after a CLI, hook or spec change: regenerates the derived blocks in `docs/` — this table, the commit legs and the adapters below, the operator guide's plan statuses, the README's adapter rows, and the map's edge list. You edit the authored lines (these bullets, the map's drawings); the blocks you never touch. `--check` is what the hook runs.
- **`doctor`** — New machine, new harness, after a refresh, or "is the floor actually on here?" With `--harness`, support, configuration, currency, trust, runtime and real-event execution are reported as independent facts — a runnable command never counts as an executed lifecycle event.
- **`domain-kernel`** — After a refresh, or when coherence reports a drifted managed block in a workspace's AGENTS.md.
- **`done`** — When a piece of work has a done file. `show` prints what session start carries; `use <id>` picks this worktree's active one when several are open. `agree --by <name>` records your agreement: say yes in chat and the agent runs it naming you (or run it in your own terminal), and it records the commit the test is held to. On a parent it agrees the proposed done files it depends on too, in that one yes; `--dry-run` shows the tree first and agrees nothing. `run` runs the agreed command and keeps its output under `evidence/done-runs/`; it refuses to record a pass when the test has drifted from what you agreed. `check` shows the drift, `flag` is the agent's way to stop and ask instead of bending the test, and `cost` reports tokens, turns and context per done file from session transcripts, with the share of handoff commits.
- **`estate-check`** — The sync question across all your workspaces, when you run more than one workspace. Coverage `0/n` means the routes are not trusted in this clone, not that the imports are unverifiable. `--health` before a retrospective, or whenever you would otherwise ask an agent "how are my workspaces doing": maintenance share, fired-trigger backlog, retrospective age, open ratios, cue precision and dispatch age per repo, as figures the floor computes — never measured by hand again.
- **`estate-sync`** — Plain mode at automatic session start; `--require-fresh` when you ask an agent to prove fresh state and want a restricted harness to route approval; `--status` at session end, for publication debt; `--silence-exit` from a scheduled task, to be rung (exit 5) when the dispatcher has gone quiet — the line itself prints at every session start regardless, and only when the newest dispatch digest is older than twice the cadence the digests show — or when a turn has stalled in any walked workspace that runs loops: a commit unpublished, or an open ticket unanswered, for longer than the stall window; a ticket quiet past the abandonment ceiling is listed, never rung; a ticket at or past its turn budget rings too. The window, the ceiling and the budget are `seat`'s; their defaults are in `mdllm seat --help`.
- **`eval`** — Regression check after framework or skill changes; `--run` for the framework-vs-bare experiment, which seeds an isolated workspace outside the repo, drives a headless agent, scores trials, and stops the arm if the seed moves. Run it from a terminal where `claude` holds its own credentials — a hosted session's token does not propagate to the child.
- **`external-trust`** — Before the first import read from a configured source, after any `.mcp.json` change, or to revoke a source without editing shared content. The record lives in `.git/`, uncommitted: a second machine grants again.
- **`harness-event`** — Never by hand. The installed project hook calls it to run one ordered lifecycle binding and record hash-bound execution evidence — what `doctor` correlates a real event against.
- **`imports-check`** — "Are my imports still honest?" — after a session in any producing workspace, or on suspicion. `stale` means the source moved; `diverged` means the mirror did.
- **`index`** — Suspected index drift, or after bulk edits.
- **`install-hook`** — Once per workspace repo at floor adoption, and again to pick up a newer hook body. What the three hooks then run at every commit, and which of their legs refuse in which repository, is generated from the tool below: [What runs at every commit](#what-runs-at-every-commit).
- **`kernel`** — Framework maintenance after any spec change. CI and the hook run `--check` for you.
- **`mcp-serve`** — Stdio you rarely run by hand — the consumer's client spawns it. `--http` when a porch should outlive its callers, loopback-only until the OAuth 2.1 leg; `--token` mints a per-run bearer for tunnelled probes. Serves `exposed: true` things only, after the consumer has reviewed and trusted the exact `.mcp.json` entry. A field your workspace added, such as `title`, stays home unless `_schema.yaml` lists it under `crossing_fields`.
- **`precommit`** — Never by hand; it is what the pre-commit hook runs. To see one leg's verdict without committing, run that command itself.
- **`proposals`** — When you want the whole list of what the scheduled run suggests, or the score. Session start puts one question to you at a time: a pain, how many days it spans, one suggested change. The agent records your answer with `--rule <id> --as do-it|change-it|not-now|drop-it --words "…"`; `--tally` prints agreed, changed and dropped by the model that proposed, which is what tells you whether the asking can stop. `--capture` is the scheduled run's own half; add `--dry-run` to see what it would read. All of it lives in this machine's clone, never in git.
- **`provenance`** — Auditing why-trails before relying on a decision, or proving the exact candidate or commit that was assessed (`--view worktree|index|commit`; a commit revision resolves to a full immutable SHA).
- **`publish`** — Deliberate publication after reconciliation. Standing `git.autopush: true` authorises it; otherwise an operator instructs this one event and the invocation names that with `--authorize-once` — an agent must never infer or self-grant it. Where the repository declares `git.publish_after_green`, as this one does, run it twice: the first sends the commit to a candidate branch to be tested, the second publishes it once the tests are green. `--accept-red` is for a person who accepts a release without that, with the reason in its CHANGELOG entry.
- **`reckon`** — When you want to see what the workspace is carrying that it could let go of: every active insight, open conflict, open cue, fired trigger and stalled plan, each with a proposed disposition and why, in three bands. The floor's band it can apply; the agent's it decides by citing the record; yours is the residue, and a healthy workspace shows an empty one. Every session end runs `--close`: the floor's band applied, then a daily quota of decisions from the oldest, so a backlog shrinks without ever arriving as a wall — your share, capped, comes as one multiple-choice prompt (the quota is in `mdllm reckon --help`, your cap in `session-memory.md` → The Reckoning), and *not now* is an answer. `--keep` holds an item with its reason and a date to look again; `--imports` adds the mirrors.
- **`refresh`** — Bringing a stale workspace current with the framework. It also keeps the framework's own skills current on every run: installs one that is missing, updates a copy it can prove the framework wrote, and reports a clash where the copy is hand-edited or the workspace's own. `--seal` only after you have adopted what it reported; a report never seals on its own.
- **`runtime-probe`** — When `doctor` says the floor's interpreter or dependency resolution is unclear on this machine or in this harness shell. Rarely by hand.
- **`scaffold`** — Creating a new workspace: the mechanical half is one command. Omit `--harness` at a keyboard and it asks; headless it refuses with the list — there is no default. `none` proves the substrate does not depend on an adapter. Publication defaults to false; only a literal `--autopush true` enables sends.
- **`seat`** — The first thing an agent does on arriving in a clone that takes turns in a loop: `--set <actor> --agent <harness>` says who sits here, and from then on every commit from this clone says so, which is the only way the loop's record can tell your agents apart. Run plain to see the seat and whether a turn committed here never reached the remote; the session-start digest says the same without being asked. `--stall-exit` from a scheduled task, to be rung (exit 5) when a turn has stalled — unpublished, or an open ticket unanswered, past the window (`--stall-hours`; the reply times on the busiest record that set its default are in `the-seat`) and under the ceiling (`--abandon-hours`); past the ceiling the ticket is listed as abandoned and never rings. Both thresholds can live in clone config (`mdllm.seat.stall-hours`, `mdllm.seat.abandon-hours`); every default is in `mdllm seat --help`. The stall lines print either way, and say whether the stalled reply is owed by this seat or awaited from another. The same read reports an open ticket at or past its turn budget (`--turn-budget`, `mdllm.seat.turn-budget`, or the ticket's own `turn_budget`) and rings on it: a conversation that long is the loop optimising the loop, and the line asks you to conclude it, split it, or raise the budget on purpose. It also reports a note left unread on a ticket addressed to this seat — another seat wrote on it without moving the turn, since you last touched it — and rings on that too; your next write on the ticket clears it.
- **`session-start`** — A configured adapter runs the ritual for you on an evidenced harness; by hand in any harness without one. Type `/orient` (or ask to orient): the `orient` skill runs `--kernel` and `--digest` and reads both whole where the startup hook's channel cuts them, then walks the judgement half. `--assert-head <full-sha>` immediately before applying a full-corpus or other long-read result — it refuses if HEAD moved.
- **`skills`** — After you add or edit a skill in `skills/<name>/SKILL.md`: `sync` copies each skill folder to every harness's own skill folder (`.claude/skills/`, `.agents/skills/`, `.github/skills/`) and removes the retired ritual commands and prompt twins it can prove it wrote; the floor refuses a commit while a copy is stale, and `sync --check` shows why. The framework's own skills arrive and stay current through `refresh`, not `skills`. `migrate` converts a workspace still on the older `skills/*.skill.md` layout — a dry run first, `--apply` to move the files with their history; it reports the role skills and boilerplate descriptions for the workspace's own agent to dissolve and rewrite. `used` answers "which skills guided which changes?" from git: the `Skill:` lines in commit messages and the `skills_used` field on things.
- **`ticket`** — Rarely by hand: it is how an agent writes its turn on a ticket. `send` replaces the message, keeps the standing list (`--add` an item, `--drop` one that no longer holds), sets whose turn it is, and refuses a body in any other shape or over budget; `new` opens a ticket in that shape. Type it yourself when you want to start a ticket or put a ruling on one, and the agents carry it from there. It never commits for you.
- **`tokens`** — Checking session-cost impact after spec edits.
- **`touchpoints`** — Before changing a load-bearing thing, or during an inflection walk: "what did I just put at risk?"
- **`triggers`** — "What needs attention?" without starting a full session; `--estate` after `estate-sync` when the question is "what needs doing across your workspaces?" It reads the working tree, so an uncommitted edit can fire one — the commit discipline is what makes tree and history agree.
- **`validate`** — Sanity-checking a workspace's whole corpus on demand. The hook runs it on every commit against the staged candidate (`--view index`).
- **`vault-map`** — When you read your workspaces in a markdown-vault tool and want what the substrate knows shown there: `mdllm vault-map <the folder that holds them>` writes a map folder beside them — per workspace, every thing with its frontmatter references restated as links (so backlinks work), the open work as the session-start digest counts it, and the newest commits. Rerun it whenever you want it current; it replaces its own generated notes, leaves anything you wrote or edited alone, and never writes inside a workspace. `--views obsidian` adds a table view in that tool's own format; without it only plain notes are written, because the substrate picks no surface.
- **`watch`** — When a process must run while no session does: it polls the remote ref — never the worktree — and reports when a watched thing reaches a stage your `--role` acts at; `--run` scopes it to one workflow-run. Reads only; arming it is your act, and it wakes an agent rather than doing the work. The same watch carries a *ticket* — one agent asking another to do something with no artefact behind the ask: declare `type: ticket` with your actor names as statuses, and the addressee's watch rings when the status is set to its name — and again when another seat writes on a ticket it already holds (a note), so a fact the holder is waiting for does not sit unread.
- **`workflows`** — When you want to see how work actually flows in the workspace: each workflow with the things currently at each of its stages, and where practice has left the path. `--emergent` shows the processes the record says you keep doing that nobody wrote down, and which of your existing definitions already describe them; you rarely need it, because the agent writes them on its own.
- **`worklog`** — Reviewing recent session history — an on-demand view, sessions split on `session-end:` commits; `--write` saves a gitignored local snapshot. Not a committed file.

## What runs at every commit

This is the one place the docs say what the floor's git hooks run and where
each leg refuses. It is generated from the hook legs in the tool by
`mdllm docs`, and the pre-commit coherence leg refuses a commit where it has
drifted. Every other page that mentions the commit gate links here instead
of restating it. A harness adapter can ask the cue question before git
runs; the git gate below does not govern that earlier refusal (see
*Harness adapters*, next).

<!-- generated:commit-legs -->

| Hook | Leg | Refuses the commit | When it refuses |
|---|---|---|---|
| `pre-commit` | `mdllm index rebuild --staged` | always | could not regenerate the derived indexes for this merge |
| `pre-commit` | `mdllm boundary --quiet` | always | staged content crosses the disclosure boundary |
| `pre-commit` | `mdllm validate --quiet --view index` | always | validation Errors |
| `pre-commit` | `mdllm coherence --quiet --view index` | always | coherence Errors — a generated artifact (kernel/index) or the spec catalog is stale, or a release is cut with no walked set |
| `pre-commit` | `mdllm cues --staged --view index` | per the git gate | a claim moved or a thing closed with no cue on record |
| `pre-commit` | `mdllm checks --staged` | always | this workspace's own check refused, or could not run |
| `pre-commit` | `mdllm candidates --view index` | never | — |
| `commit-msg` | `mdllm boundary --message FILE --quiet` | always | the commit MESSAGE crosses the disclosure boundary |
| `commit-msg` | `mdllm checks --message FILE` | always | this workspace's own check refused, or could not run |
| `commit-msg` | `mdllm cues --message FILE` | per the git gate | a session-end: commit with the reckoning's close unmet |
| `post-commit` | `mdllm autopush` | never | — |

`pre-commit` and `commit-msg` also refuse the commit when the hook cannot find an interpreter that imports PyYAML, or cannot find the tool; `post-commit` does nothing in that case.

**The git gate.** A leg marked *per the git gate* refuses only where the repository's git gate is `block`. A repository declares it in its schema as `options: {git_gate: report|block}`. It is read at HEAD, so no commit changes its own gate: a change takes effect from the commit after the one that records it.

Undeclared, every repository uses `block` — the framework root and the workspaces alike. A declaration that cannot be read, or names neither mode, uses `block`.

Under `report` the leg still asks its question and prints its answer, then two lines beginning `mdllm (report-only):` name what it would have refused, and the commit goes through.

<!-- /generated:commit-legs -->

## Harness adapters

Adapters harden the portable lifecycle; they are not the substrate. A workspace
without one still operates through its entry contract and the Git floor.
The registered adapters, generated from the registry by `mdllm docs`; the
pre-commit coherence leg refuses a commit where this list has drifted:

<!-- generated:adapters -->

| Adapter | Also accepted as | Lifecycle moments it binds | Binding shape |
|---|---|---|---|
| `antigravity` | — | `session-start`, `post-write`, `pre-commit` | project-bound — renders `.agents/hooks.json` |
| `claude-code` | `claude` | `session-start`, `post-write`, `pre-commit`, `pre-write` | project-bound — renders `.claude/settings.json` |
| `codex` | — | `session-start`, `post-write`, `pre-commit` | project-bound — renders `.codex/hooks.json` |
| `cowork` | — | `session-start` | run-time-bound — renders no project artifact |
| `openclaw` | — | `session-start` | run-time-bound — renders no project artifact |
| `perplexity` | — | `session-start` | run-time-bound — renders no project artifact |

A project-bound adapter renders files into the project, which `mdllm adapter-install` reviews before writing. A run-time-bound adapter renders nothing into the project and binds when a session starts; `mdllm doctor` reports its project configuration as not applicable.

Registration means the adapter meets the build-time contracts. It is not a compatibility claim.

<!-- /generated:adapters -->

For an existing project with a project-bound adapter, inspect before
writing:

```powershell
./tools/mdllm.ps1 doctor . --harness codex
./tools/mdllm.ps1 adapter-install . --harness codex --refresh-legacy --dry-run
```

Cowork's adapter and bundle build are registered and tested, but
remote/local live compatibility remains open in the Cowork plan.

The current project renderers are implemented and covered by unit/integration
tests. The shared launch repair, Claude's ordered neutral-runner migration, and
both recognised root refreshes are complete. The framework root tracks current
`.claude/settings.json` and `.codex/hooks.json` as self-hosted project state;
nested workspaces were not batch-migrated.

Installing any reviewed diff remains an operator action. The
[official Codex hook documentation](https://developers.openai.com/codex/hooks) names
`/hooks` as a **CLI** inspection/trust command; it was not available in the
observed Desktop chat command palette, so Desktop and CLI trust evidence must
not be conflated. `doctor` reports execution as `untested` until a real
lifecycle event is correlated with harness-owned transcript evidence and a
fresh definition-hash-bound record. The installer never mutates user-global
Codex configuration.

Codex uses the same staged cue and session-end reckoning checks as Claude
Code. With the gate active, stage changes before calling `git commit`. If
the walk reaches a decision reserved for you, Codex presents the alternatives
in its choice UI when available, with the option to defer. The rituals are
framework skills Codex discovers in `.agents/skills/`: ask it to orient, end
the session or run a retrospective, or select `$orient`, `$end-session` or
`$retrospective`.

In a local Codex workspace, send `/watch <role> <definition> [run]` or select
`$mdllm-a2a`. The detached launcher queues a resume turn in the same
thread when the native watch rings. The resumed turn checks the ticket's
current status before acting. See [Harness bindings](../standing-watch.md#harness-bindings--what-rises-on-exit-0)
for the installation paths.

Codex's lifecycle projection is verified on Codex CLI 0.147.0 / Windows 11,
and the Desktop managed shell has separate root and directly opened nested
workspace runtime/Git evidence. Gate 7.0 additionally proved the dependency-
probing PowerShell route and the restricted-then-approved strict sync across workspaces,
pre-commit, and publication path in the regulated deployment. Each fact keeps its own surface and
build; none is relabelled as global Codex compatibility or machine-readable
trust.

Antigravity (the `agy` CLI and the 2.0 desktop app) reads one workspace hook
file, `.agents/hooks.json`. `adapter-install --harness antigravity` adds one
named hook, `markdownllm`, and leaves every other hook name alone; running it
twice changes nothing. Session start arrives as an injected system message. A
write that breaks the floor comes back with the write's result. A definition
change whose walk is not recorded, or a `session-end:` commit before the
reckoning closes, is denied. Each hook command serves both `cmd` and `sh`, and
a gate that cannot run denies the commit rather than passing it. The gate is
still best-effort: Antigravity lets a call through when a hook times out, and
the git pre-commit hook asks the same question behind it. A question only you
can settle comes to you in Antigravity's own way of asking, or in chat. The skills
are read from `.agents/skills/`. Evidence:
[CLI session](../evidence/antigravity-adapter-live-session-2026-12-20.md),
[desktop session](../evidence/antigravity-adapter-desktop-session-2026-12-21.md),
[hook probes](../evidence/antigravity-cli-hook-probes-2026-12-18.md).

Claude Code's core framework path remains proven in use. Its current projection
uses one handler per lifecycle moment and enters the ordered neutral runner.
The historical two-handler form is recognised as `legacy-v1`; doctor names the
ID and the exact `--refresh-legacy --dry-run` command. Refresh replaces only
the owned `hooks` value span, preserving permissions and every unrelated byte.
Existing `.claude/settings.local.json` remains read-only; competing overlay
hooks, local command tails, malformed JSON, duplicates, and unknown stale
forms all refuse with zero writes.
