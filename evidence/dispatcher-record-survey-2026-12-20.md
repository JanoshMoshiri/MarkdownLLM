---
id: dispatcher-record-survey-2026-12-20
type: artifact
status: stable
version: 1.0
created: 2026-12-20
origin: synthesised
tags: [dispatcher, unattended-run, digest, between-sessions, session-start, learning-loop, survey]
linked_things:
  - id: the-learning-loop
    relation: informs
    notes: "What was already designed, built and run for the unattended tick, and what of it the loop reuses: the launch contract, the reckoning's unattended half, the dated cadence. The missing piece it names is the return path."
  - id: closed-loop-operating-state
    relation: informs
    notes: "Finds the plan's 'Next build' (one reader of the local dispatch directory at session start) never built, and the scheduled task still launching on 2026-12-20."
---

<!-- Read-only survey by a delegated reader, 2026-12-20. Workspaces are referred to
     generically. The coordinating session verified on the machine that the scheduled
     task was registered and had launched at 07:30 that day (last result 1). Three
     evidence files on desktop and cloud sessions were not read, so its conclusions
     about those surfaces are thin. -->

# Survey: the dispatcher and the daily digest — what was designed, built, run, and what can be reused

Read-only survey, 2026-12-20. Framework paths are relative to the worktree
`.claude/worktrees/awesome-cannon-157669`. `<main clone>` is the operator's primary
framework checkout (the one the scheduled task runs from). Private workspaces are
named generically. Launch logs live under `<main clone>/.git/mdllm-dispatch/`, per
clone, never committed; they are cited by filename only.

**Not read.** Three evidence files could not be opened: the first read was declined
in-session and the permission system blocked a retry, so I did not fetch them another
way. They are `evidence/codex-desktop-session-start-negative-2026-08-14.md`,
`evidence/claude-code-cloud-first-session-2026-09-24.md` and
`evidence/codex-cloud-live-task-2026-12-13.md`. Everything said below about Codex
Desktop and the cloud surfaces is therefore from titles, adapters and other records,
and is marked as such. Reading them needs the operator's own approval.

---

## 0. The three findings that change the picture

1. **The dispatcher is not retired. It ran this morning.** A Windows scheduled task
   named "MarkdownLLM dispatch tick" is registered, state Ready, daily 07:30, last
   run 2026-12-20 07:30, next run 2026-12-21 07:30, last result 1 (read with
   `Get-ScheduledTask`, read-only). It launches `tools/dispatch/tick.ps1` from
   `<main clone>` against four private workspaces with a 90-minute stop condition and
   a pinned Opus model. Today's run took about 16 minutes and filed digests. The
   record says otherwise in one place: `the-scheduled-run-is-vendor-neutral-2026-12-07.md:42`
   opens "The between-sessions run (the dispatcher) was retired from the machine it
   ran on". The machine contradicts that sentence.
2. **Its output has no mechanical route back to an attended session.** Session start
   reads a filed digest in exactly two ways: the silence line (only when the newest
   digest is older than twice the observed cadence, `tools/markdownllm/sync.py:806-849`)
   and the reckoning close, which names the newest digest carrying a `## Reckoning`
   section (`tools/markdownllm/reckon.py:1035-1051`). Nothing emits a digest's seat
   items. So the runs keep asking the same questions: today's log lists one item as
   "the fifteenth run without one", another "unanswered since 14/12", and on
   2026-12-06 "This is the third run to ask". The reader the 2026-12-07 decision named
   as "next build" (`the-scheduled-run-is-vendor-neutral-2026-12-07.md:99-102`,
   `things/plans/closed-loop-operating-state.md:668-673`) was never built.
3. **The unattended retrospective has never run, in about 51 working ticks.** It is
   specified three times (`retrospective.md:94`, `templates/prompts/dispatch-loop.md:114-120`,
   `templates/skills/retrospective/SKILL.md` step 0). The live runs declined it:
   2026-12-02 log, "The dispatch rules say an unattended run should draft it, but this
   domain's own trigger says to run it only in an attended session and never silently.
   Please rule which applies." The ruling was never given. Today's log: one workspace
   has had no retrospective for 116 days, another never.

---

## 1. Timeline — designed, built, ran, stopped

### Designed (record only)

| Date | What | Where |
|---|---|---|
| 2026-08-27 | Target state declared: loops fire on their own triggers, the human sits at four seats (options, ambiguity, irreversibles, breakage) | `things/plans/closed-loop-operating-state.md` (20f181b, 8f6d92c) |
| 2026-08-27 | Design commitment before any design: the schedule is things, the only artefact outside the corpus is a dumb tick | `things/insights/a-dispatch-layer-outside-the-corpus-is-a-second-brain.md` (f1fade7) |
| 2026-08-27 | Four design decisions: schedule is the repos' own triggers; the inside half is one prompt file; guards declared in its frontmatter; the outside half generated, minimal, dumb | archived plan `dispatch-design-2026-08` (`git show bc2f686:things/plans/dispatch-design-2026-08.md`; commit dd2dfed) |
| 2026-08-28 | Gates census ratified; registering a scheduled job is the operator's grant (row 7); pilot chosen | e27240d |
| 2026-08-29 | Host designed against a measured machine (a server-resident agent runtime); digest home ruled | `things/decisions/dispatch-host-design-2026-08-29.md` (c964b2e), `dispatch-digest-home-2026-08-29.md` (a82c375) |
| 2026-09-12/13 | Unattended run may raise a cue, never answer; retrospective cadence is a dated chase, unattended half is the dispatcher's | `unattended-cue-carrier-2026-09-12.md`, `retrospective-cadence-is-a-dated-chase-2026-09-13.md` (7487ab3) |
| 2026-09-23 | Re-host ruled: one tick per machine, headless | `dispatcher-ticks-headless-on-the-substrate-machine-2026-09-23.md` |
| 2026-10-05/08 | The reckoning: floor reckons, attended close decides, the tick drafts | `the-reckoning-is-the-digestion-beat-2026-10-05.md` (9b58abb) |
| 2026-10-27 | Silence line, pin-governs-drift, owned-credential seat item | `things/plans/the-record-holds-unattended.md` (f1c8f40) |
| 2026-12-07 | Vendor-neutral split: mechanical half with no model, judgement half any harness's headless mode | `the-scheduled-run-is-vendor-neutral-2026-12-07.md` (0508a28, merged c56bb3d) |

### Built (code and prompts in the repo)

- `mdllm dispatch-payload` — `tools/markdownllm/dispatch_payload.py` (4e5e2f1, fixes 0ecd64d, 3f38990, 85d1ac4); tests `tools/tests/test_dispatch_payload.py`.
- The standing prompt — `templates/prompts/dispatch-loop.md`, now v1.8.
- The tick — `tools/dispatch/tick.ps1` (8d3a635, 2026-09-23; Windows PowerShell parse fix and model pin 44bbf41, 2026-09-26).
- Unattended reckoning — `MDLLM_UNATTENDED` path in `tools/markdownllm/reckon.py:1055-1125,1209` (5730ac1; fix 477afc4).
- Unattended cue raise at the commit gate — `tools/markdownllm/touchpoints.py:339,757-760`.
- Silence line and ring — `dispatch_silence` in `tools/markdownllm/sync.py:806-849`, `--silence-exit` returns 5 at `sync.py:1002-1007` (d7e6b8d).
- Estate health read — `tools/markdownllm/health.py` (`mdllm estate-check --health`, f2da8b7).
- Let-go at session start — `let_go_lines` in `reckon.py:925-948`, called from `tools/markdownllm/session.py:1018-1030` (1d48fda, 2026-12-05).
- Scheduled mechanical check — `mdllm triggers --json` and `--fired-exit` (`tools/markdownllm/cli.py:188-194`, `triggers.py:969-977`); tests `tools/tests/test_scheduled_check.py`.

### Ran and observed

**Phase A — the pilot host (a server-resident agent runtime, that harness's own scheduler).**
Registered by the operator 2026-08-29, daily 08:00 Europe/London, scoped to one
regulated workspace. Five digests: 29 August twice, 30, 31, 1 September; "every one
filed fail-closed before touching a fired trigger"
(`closed-loop-operating-state.md:413-420`). The workspace's history holds six digest
files for the period (probably one reconstructed record; not checked). Work done: none.
Refusal path proven, work path not.

**Phase B — headless Claude Code on the operator's Windows machine (Task Scheduler).**
84 launch logs, 2026-09-23 to 2026-12-20, all `claude -p`; the Codex branch of the
tick has never been launched by the task.

| Outcome | Count | Dates |
|---|---|---|
| Dry runs | 5 | 09-23, 09-24, 09-25, 09-26, 10-04 |
| Sign-in failure ("Failed to authenticate", exit 1) | 22 | 09-25; 10-01 to 10-04; 10-21 to 11-06 (14); 11-27 to 11-30 (3) |
| Launched, no output at all | 5 | 09-28, 09-30, 11-24 to 11-26 |
| Network/API failure | 1 | 12-03 |
| Returned a digest report | 51 | 09-26 onward; duration by log timestamps median about 10 min, mean 11, longest 64 |

Scope grew from one workspace (September) to two (4 October), three (1 December) and
four (2 December). Stop condition grew 25, then 45, then 90 minutes. Digest files in the
four workspaces' git histories: 96 in all (20, 49, 15 and 12), first 2026-08-29, last
2026-12-20.

Work the runs did, from the record and the logs:

- 2026-10-07: run 3 worked a fired trigger end to end, published, re-dated its chase, filed (`closed-loop-operating-state.md:449-455`).
- 2026-10-10: applied the reckoning's mechanical band unattended and committed it as `reckon:`; drafted nothing, which was a bug, fixed the same day (477afc4).
- 2026-10-11: drafted five reckoning decisions in its digest, applied none (`things/plans/the-reckoning.md:95-110`; log `2026-10-11T08-30-04.log`).
- 2026-11-06 to 11-23: daily digests, an intake trigger run end to end, a cue raised and filed daily (`closed-loop-operating-state.md:498-506`).
- Throughout: skipped workspaces whose tree was dirty or DIVERGED and said so (27 logs mention a skip).

### Designed only, never ran

- The unattended retrospective draft (see finding 3).
- An unattended refresh of a paused workspace (`dispatch-loop.md:181-193`); dropped as not felt on 2026-12-03 (`the-record-holds-unattended.md:265`). Today's run tried it and found that `mdllm refresh` now also installs skills, which the dispatch rules forbid it to touch; it discarded the attempt and reported "the one version behind path is broken for any workspace that falls behind". That report sits in a log and a private digest.
- The vendor-neutral mechanical check: the flags exist; no scheduler entry runs them (no `check-*.json` under `<main clone>/.git/mdllm-dispatch/`, no second scheduled task).
- Session start reading the local dispatch folder; the silence line's second source (`closed-loop-operating-state.md:531-537`).
- The generated, doctor-checked task entry (the one task is hand-registered; `closed-loop-operating-state.md:297-303`).
- The seat queue's assembly and a declared seat cadence (`closed-loop-operating-state.md:217-223`, Phase 3 at `:318`).
- `estate-sync --silence-exit` as a ring: nobody armed it (dropped 2026-12-03).

### What stopped, and why

- Phase A was deregistered by a human act around 1 to 15 September when the host was refocused. The act left no record; fourteen days of silence were indistinguishable from failure (`closed-loop-operating-state.md:413-436`).
- Phase B never stopped being scheduled. It lost 22 launches to sign-in expiry in three stretches, the longest seventeen days. The operator re-logged in by hand each time.
- Its let-go purpose moved to session start on 2026-12-05 because "the scheduled run kept failing before it got there" (`closed-loop-operating-state.md:574-584`).
- What remains for it by the record: fired triggers in workspaces nobody opens, and one workspace's external board check (`closed-loop-operating-state.md:600-610`).

---

## 2. The mechanism as built

**What launches a run.** Windows Task Scheduler, daily. The registered action (workspace
names replaced):

```
powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "& '<main clone>\tools\dispatch\tick.ps1'
  -Scope 'domain/<A>','domain/<B>','domain/<C>','domain/<D>'
  -StopCondition 'queue drained, or 90 minutes of work, whichever comes first'
  -HarnessArgs '-p','--output-format','text','--permission-mode','acceptEdits','--model','<opus>',
               '--allowedTools','Bash(git:*)','Bash(python:*)','Bash(*mdllm*)','Edit','Write','Read','Glob','Grep',
               '<two external-board MCP servers>'"
```

`tick.ps1` then does, in order (`tools/dispatch/tick.ps1:44-106`):

1. Takes a per-clone pid lock, `.git/mdllm-dispatch/tick.pid`; a live lock refuses with exit 3, a stale one is taken.
2. Composes the launch: `mdllm dispatch-payload . --scope … --stop-condition … --launch-context <name>@<host>` into `.git/mdllm-dispatch/<stamp>.payload.md`.
3. Sets `MDLLM_UNATTENDED=1`.
4. Pipes the payload text into the harness from the estate root: `claude -p …` (stdin), or `codex exec --cd <root> --full-auto <text>` when `-Harness codex`.
5. Tees output to `.git/mdllm-dispatch/<stamp>.log` and writes `tick ended: <harness> exited <code>`.

The decision's one-line form for any host:
`<runtime> --oneshot "$(python3 tools/mdllm.py dispatch-payload . --scope … --stop-condition '…' --launch-context '…')"`
(`dispatch-host-design-2026-08-29.md:93-97`).

**What text it is handed.** `dispatch_payload.py:187-237`: a short header, the resolved
launch inputs (estate root, scope, stop condition, launch context), then the whole of
`templates/prompts/dispatch-loop.md` including its frontmatter guards, then an integrity
trailer with line count and sha256. About 17 KB. Emitted, never pointed at
(`dispatch-host-design-2026-08-29.md:99-103`). The composer refuses a launch with no
stop condition or launch context (`dispatch_payload.py:162-172`), and refuses if the
prompt declares an input it cannot supply (`:197-205`).

**What a run may do unattended** (`templates/prompts/dispatch-loop.md:83-230`):

- Sync, read the digest, skip and report any repo that is dirty or DIVERGED.
- Ask each in-scope repo's floor what fired (`mdllm triggers`), one repo at a time.
- Run each fired trigger's bound ritual under that repo's own contract.
- Write a retrospective as `status: draft` (never complete it).
- Run `mdllm reckon . --close --apply`: the mechanical band only, committed alone as `reckon:`; draft one line per owed item under `## Reckoning`.
- Raise a cue for a definition surface it changed, in the same commit.
- Regenerate a stale generated artefact when the floor printed the exact command; regenerate a behind workspace's managed blocks with `refresh` and no seal.
- Commit and publish under the workspace's own authority.

**What it may never do:** answer a cue; complete a retrospective; rule a conflict or
choose among options; send anything outward (a `notify` is filed as an idled
irreversible, `trigger-specification.md:241`); work outside its scope, including the
framework root; launch sessions or touch schedules, hooks or permissions (depth limit
1); add the digest type to a workspace's schema; commit past a refusal or use
`--no-verify`; merge a divergence; seal a refresh; touch skills or prompts.

**Where output lands.** (a) A committed `type: dispatch-digest` thing in the worked
repo, never the framework root (`dispatch-digest-home-2026-08-29.md:53-84`). Its
frontmatter carries launch context, scope, stop condition and stop reason; its body
has `## Reckoning` and `## Seat items`. (b) Whatever the rituals commit. (c) The run's
final text in the per-clone log. An undeclared workspace gets no digest; the run
prints and works nothing there.

**How the next attended session receives it.** Weakly:

- `estate-sync` prints `dispatch: silent — last digest Nd ago …` only when silent (`sync.py:842-849`).
- The close names the newest digest with reckoning drafts (`reckon.py:1035-1051`); "the next attended close adopts what still holds, by citation" (`session-memory.md:445-449`).
- The dead-man is a dated trigger on the closed-loop plan, read when a session opens at the root (`dispatch-digest-home-2026-08-29.md:107-132`).
- Since 2026-12-05 the let-go list is computed by the floor at session start and no longer depends on a digest (`session-memory.md:451-464`).
- Seat items: no route. They are read only if someone opens the digest.

**What stops two runs colliding.** Three layers:

1. The tick's pid lock per clone, and the scheduler not overlapping its own job.
2. The digest as an advisory claim: opened `in-flight` with `held_by`/`held_until`, a lease shorter than the gap to the next tick, committed before any work; another holder's live claim means skip and report (`dispatch-loop.md:100-110`, `dispatch-digest-home-2026-08-29.md:92-105`).
3. Dirty tree means another session may be live, so skip (`dispatch-loop.md:88-91`).

The asymmetry is stated: the scheduled side takes claims, the operator's attended
session does not (`coordination-claim.md:79`).

**Silence against death.** An empty run still files a digest. A digest left
`in-flight` with a live lease means the run died mid-work. The silence line (since
2026-10-27) reports within a day or two in every clone. Known hole: the line reads
committed digests, so a tick that fails at launch looks the same as a dead one
(`closed-loop-operating-state.md:531-537`); the launch logs that would tell them
apart are under `.git` and nothing reads them.

---

## 3. What can drive the new design directly

### (a) Can a session-start hook launch the same headless run in the background?

**Never tested.** No adapter spawns anything at session start, and no evidence record
describes a hook-launched model run.

What a session-start hook is today: one synchronous command with a 120-second timeout
(`tools/markdownllm/harness_ports.py:44`), running `mdllm harness-event <harness>
session-start`, which runs `estate-sync` then `session-start` in sequence
(`lifecycle_runner.py:357`) inside a 105-second budget and a 9,800-character output cap
(`harness_ports.py:61`). A look-back cannot run inside that; it would have to be
detached from it.

The pieces that are evidenced separately, per harness:

| Harness | Session start fires by hook | Headless run launched by a script | Result returned into a live session |
|---|---|---|---|
| Claude Code CLI | Yes (adapter `claude_code.py:147`; POSIX and Windows live evidence, 3254a99, a47e897) | Yes: 51 working ticks under Task Scheduler; the eval runner launches `claude -p` from Python (`evals.py:359,1286`) | Yes when the *agent* arms a background command (`standing-watch.md:238`, live since 2026-11-30). A messaging socket and an `asyncRewake` hook are documented, "read 2026-11-09 and not yet tried by hand" (`standing-watch.md:250-258`) |
| Claude Code desktop | Same project hooks; no separate evidence found | Not recorded | Not recorded; field research notes held messages expire after five minutes in the desktop app |
| Claude Code cloud | An evidence file exists (not read) | Unknown | Unknown |
| Codex CLI | Yes, in `exec` and `exec resume` (`evidence/codex-cli-live-dispatch-2026-08-14.md`) | Scripted in `tick.ps1:74`, never run by the task | Yes: a detached process queues a resume turn with `codex queue --thread <id> --resume` (`tools/codex-watch.py:90-124`; `evidence/codex-session-bound-watch-2026-12-16.md`: 10 wakes with no human relay, one double delivery, one three-hour miss, one machine, one day) |
| Codex Desktop | An evidence file titled "session-start negative" exists (not read) | Unknown | Field research: a second process touching a thread the desktop app holds fails |
| Codex Cloud | Environment start command, not a project hook (`adapters/codex_cloud.py:14-24`) | Unknown | Unknown |
| Cowork, Perplexity, OpenClaw | Bound at run time through an account bundle or plugin (`adapters/cowork.py:121`, `perplexity.py:118`, `openclaw.py:123`) | Not recorded | Not recorded |
| The Phase A host | Loads the entry file in one-shot mode | Yes, five runs | Yes, a background process whose exit starts a turn (`standing-watch.md:237`) |

Four things the record shows a hook-launched run would meet:

- **It would recurse.** A headless run opened in the workspace fires the same session-start hook. The doctrine covers it (depth limit 1, `dispatch-loop.md:157-161`); the mechanism would be the `MDLLM_UNATTENDED` variable the tick already sets.
- **It would fire more often than "a session".** In Claude Code the startup hook fires on start, `/clear` and compaction alike (`orchestration.md:126`). A due check needs a marker and a lock, as `tick.pid` is.
- **The dispatch loop as written would skip every time.** It skips a dirty or claimed repo, and a parallel run shares the checkout with the operator's live session. The parallel job has to be a reader that writes outside the working tree.
- **Sign-in.** The 22 failures were all in the scheduled context. A run launched from inside the operator's signed-in session has not been tried.

### (b) Can the existing unattended retrospective or the reckoning's "tick's half" be the look-back as it is?

- **The reckoning half: yes, and it is the proven part.** `MDLLM_UNATTENDED=1 mdllm reckon . --close --apply` applies the mechanical band and hands over the owed list to draft (`reckon.py:1088-1125`). Evidenced 2026-10-10 and 10-11. Its let-go output is already computed at every session start.
- **The retrospective half: not as it is.** It has the right contract (draft, file, never answer) and has never executed. It is also the wrong content for the learning loop: it is the scan list (conflicts, schema coherence, index, reconciliation, insight triage, conditions, skill coherence), not the four questions or the hypothesis check in `things/plans/the-learning-loop.md` step 2 and 3. `health.py` supplies outcome figures (maintenance share, fired backlog, open populations) as a read.
- **The cadence form is reusable unchanged:** a `type: time` trigger carried by the last look-back, gated on activity, each run arming the next (`retrospective-cadence-is-a-dated-chase-2026-09-13.md:91-121`). Fourteen days is a date in data, not code.

### (c) Is there any mechanism for capturing a finished session's lessons without the session-end ritual?

**No.** The bound lifecycle moments are session-start, post-write, pre-commit and
pre-write (`harness_ports.py:162-214`). No adapter binds a stop, session-end or
compaction event. Insight capture exists only inside the explicitly invoked
`end-session` skill. The `session-end:` commit gate fires only if someone makes that
commit. What exists nearby and could feed a capture job:

- Rich commit messages, which the framework names as the backward record.
- `.git/mdllm-attest`: one line per clone written at every session start with the time and HEAD (`session.py:644-676`). It gives "commits since the last session start" mechanically, but it is overwritten each start, so the previous value must be read before it is replaced.
- `mdllm worklog`.

### (d) What can a later run see of an earlier session?

- **Commits: always, on every harness.** The spec states the limit itself: "git cannot contain an idea that was never written" (`session-memory.md:183-187`).
- **Transcripts: locally, per harness, by precedent.** `mdllm done cost` already finds and reads Claude Code's session files under the user's `.claude/projects/<path-derived-name>/*.jsonl`, worktree folders included (`tools/markdownllm/done.py:647-650,803-817`). It reads token counts only, "never prompt or reply text" (`done.py:676-679`), which was a deliberate privacy choice. Codex keeps a JSONL transcript too (`evidence/codex-cli-live-dispatch-2026-08-14.md`). Cloud and desktop transcripts are not on the local disk; unknown.
- **The dispatch logs and payloads** under `.git/mdllm-dispatch/`.

---

## 4. Failure modes on record, and how each was handled

| Failure | Evidence | Handling |
|---|---|---|
| Runs stopped fail-closed before any work (stale index, a missing staging location) | five Phase A digests | Narrow repair allowance and repair-to-convergence added to the prompt (`dispatch-loop.md:172-201`). The staging location is still missing, fifteen runs on |
| The digest's home sat behind the gate that refused the run | Phase A run 1 | Fallback: the delivered report becomes the record (`dispatch-loop.md:203-209`) |
| A human switched the job off and left no record | `closed-loop-operating-state.md:413-436` | Recorded as a finding; silence line built later |
| Sign-in expiry | 22 launches | Re-login by hand. Seat item with options filed 2026-10-27 (`:539-572`); 2026-12-07 ruling refused both vendor-locked fixes; the model half's sign-in is still owed |
| Silent death read late | dead-man read after ten days (September), five (October) | Silence line at every session start in every clone. Failing-at-launch still reads as silence; second source owed, not built |
| Launch with no output | 5 logs | None beyond the stale-lock rule. A sibling loop's scheduled heartbeat "hung once and blocked every run for twenty-three hours" (`standing-watch.md:244-246`) |
| Unclean exit | every working run since 2026-11-06 15:20 (29 logs) has no `tick ended:` line, and the task's last result is 1 | Noted once for 12-01 only (`closed-loop-operating-state.md:509-511`). Not traced, not fixed. My guess, unverified: `tick.ps1` runs under `$ErrorActionPreference = 'Stop'` and merges the harness's error stream, so one stderr line ends the script before the final line |
| First unattended close drafted nothing | 2026-10-10 | Fixed 477afc4 |
| Collision with live work | skips in 27 logs; a workspace with a running two-agent loop is skipped every run | Skip and report. The question "skip while its loop is live, or claim between turns?" was asked 2026-11-07 and not answered |
| External connector unavailable when unattended | 2026-10-19; four runs in a row to 2026-12-20 | Run stops at that step and asks; unanswered since 14/12 |
| A workspace's trigger text contradicts the dispatch prompt | retrospective, 2026-12-02 onward | Run asks for a ruling; unanswered |
| Seat items pile up unread | today's digest | Seat cadence "still owed" (`:217`); queue assembly open (`:318-366`) |
| Framework moved under the tick | today: `refresh` installs skills | Run discarded its attempt and reported; the report has no path to the root |
| Prompts written for a human reader run with nobody there | `closed-loop-operating-state.md:395-407` | Recorded, direction unsettled |
| Cost | never measured for a tick; output is plain text with no token counts | Standing-watch refused scheduled runs partly for "tokens spent to say nothing moved" (`standing-watch.md:585-587`). Today: a daily Opus run of roughly 10 to 20 minutes |
| Privacy | — | Logs stay under `.git`; digests live in the private workspace; the host cannot push the root; the transcript reader takes counts only; a machine-username scrub (af2e160) |
| Compression mid-run on a turn-bounded host | `dispatch-host-design-2026-08-29.md:72-78` | Stop condition stated as work, sized inside the bound |
| Windows PowerShell | parse failure; `>` writes UTF-16 | 44bbf41; recipes use `Set-Content -Encoding utf8`. The logs themselves are UTF-16 |

---

## 5. Rulings already made that constrain the design

1. **An unattended run raises, drafts and files. It never answers.** No cue verdict, no completed retrospective, no conflict ruling (`unattended-cue-carrier-2026-09-12.md:47-52`; `retrospective-cadence…:101-106`; `the-reckoning-is-the-digestion-beat-2026-10-05.md:151-154`: "The dispatcher drafts; the attended close adopts").
2. **"No silent auto-run at t=0 of an attended session"** (`retrospective-cadence…:126`), restated in the spec as "never silently run before the operator's first request" (`retrospective.md:94`). The reason given is that a ritual *instructed to the session's own agent* is economised or derails the session (`:77-84`). A separate reader running beside the request is not what that reason describes, but it is what the sentence forbids as written. The new design needs this ruling extended on the record in the operator's words.
3. **The schedule is things; the tick is dumb.** No scheduler logic outside the corpus; cadences are declared triggers; installed entries are generated and doctor-checked; "one hand-registered task is an install; a fleet of them would be the second brain" (`a-dispatch-layer-outside-the-corpus-is-a-second-brain.md`; `dispatcher-ticks-headless…:86-90`).
4. **Every automated run carries a stop condition at launch, depth limit 1, one run per repo** (`dispatch-loop.md:7-13`).
5. **Emit, never point** (`dispatch-host-design-2026-08-29.md:99-103`).
6. **The digest is a committed thing in the worked repo, under a type that workspace declared itself.** A visiting run never adds vocabulary (`dispatch-digest-home-2026-08-29.md:70-78`).
7. **Installing a schedule and granting tool trust are the operator's acts**, once per harness (`closed-loop-operating-state.md:205-216`).
8. **Vendor neutral.** "Should use whatever we can use across vendors"; the judgement half is "any harness's headless mode, chosen through the adapter registry, never one vendor's path"; the mechanical check writes to no remote (`the-scheduled-run-is-vendor-neutral-2026-12-07.md:66-91`).
9. **Irreversibles stay human**; outward pushes idle (`trigger-specification.md:241`).
10. **Let go is asked, not applied.** A hook that writes dispositions with nobody asked was refused (`closed-loop-operating-state.md:612-617`).
11. **Seat items arrive as a prompt**, recommended option first, with a skip that defers and never dismisses (`:360-366`).
12. **No scheduled task standing in for a session-bound watch; no unattended process rewriting a record when a deadline lapses** (`standing-watch.md:585-587`; `things/plans/peer-loops.md:984-989`).
13. **No line at session start that is always there**; quiet when healthy (`the-record-holds-unattended.md:240-241`).
14. **The daily digest's purpose, in the operator's words:** "the automated let-go mechanism" (`closed-loop-operating-state.md:576`).

---

## 6. Recommendation (mine, not the record's)

**Reuse the dispatcher's contract, not its walk.** What survived contact is the launch
contract: composed payload emitted whole, stop condition, launch context, integrity
trailer, the unattended marker, draft-and-file output, a claim. What did not fit is the
estate walk run from outside by a scheduler: it loses its sign-in, it skips any
workspace someone is working in, and its output has no way home.

**The smallest change, in four parts:**

1. **A due check in `mdllm session-start`** (floor, no model, every harness). It reads
   declared cadences (the look-back's `type: time` trigger, as the retrospective chase
   already is) and one per-clone marker under `.git/`. It prints one line only when
   something is due or a result is waiting. A lock stops `/clear` and compaction
   launching twice.
2. **A launcher that is `tick.ps1` moved into the tool and detached.** Generalise
   `dispatch-payload` to take the prompt it emits, add one look-back prompt with the
   dispatch contract's guards, and launch the workspace's own harness headless with
   `MDLLM_UNATTENDED=1`, detached the way `tools/codex-watch.py:118-124` already
   detaches. Each adapter names its headless command; the registry already exists.
3. **The run is a reader.** It writes its result outside the working tree, in the
   per-clone folder the dispatcher already uses, and commits nothing while a session
   is live. The attended session adopts it, exactly as the close adopts the tick's
   reckoning drafts today.
4. **One reader for that folder at session start and on the post-write hook.** This is
   the "next build" the 2026-12-07 decision already named. It is the return path that
   works on every harness: the result is emitted into the session at the next hook
   after it finishes. Same-turn delivery (Claude Code's socket or rewake hook, Codex's
   queued resume) is a per-harness upgrade to add after a probe.

**For capture of the last session's lessons:** start mechanical. The marker gives the
commit range since the last start; the launcher hands that range, and where the harness
keeps one locally the transcript path, to a short reader. Whether the reader may open
transcript text is a privacy ruling the operator has not made; the only precedent reads
counts.

**On "trust first":** a digest line telling the live agent to launch the reader is the
form the record has measured failing (instructed judgement at session start, and the
retrospective offer unanswered for 64 days). I would make the launch mechanical and
leave only the telling to trust.

**Decisions I would put to the operator before building:**

- Extend ruling 2 so a parallel reader at session start is permitted by name.
- Keep or disable the live scheduled task. It costs a daily Opus run, exits 1, and its questions go unread. If kept, part 4 gives it a way home at no extra cost.
- May the reader open transcript text, or commits only?
- The grant: a hook that launches a model run is a permission-bearing install, per workspace and harness.

**Unknown, needing a live probe (one afternoon, Claude Code CLI on this machine first):**

- Does a process detached from the session-start hook survive the hook's return on Windows and POSIX?
- Does a headless run started that way inherit the session's sign-in?
- Does the recursion guard hold (the headless run fires the same hook)?
- Can the result reach the same session before the operator's next message (socket, rewake hook), or only at the next hook?
- The same four on Codex CLI; then what, if anything, the desktop and cloud surfaces allow.
- What one look-back costs in tokens and minutes; nothing has measured a tick.
- Why every working tick since 2026-11-06 exits 1 without its closing line.
