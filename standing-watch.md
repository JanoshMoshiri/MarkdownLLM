---
id: standing-watch-specification
type: specification
status: draft
version: 0.15
created: 2026-09-21
linked_things:
  - id: a2a-conversations-run-on-their-own-branch-2026-10-09
    relation: references
    notes: "2026-10-24: either party explicitly concludes a conversation. Branch watch termination and validated merge preparation remain planned on a2a-conversations-on-their-own-branch."
  - id: thing-specification
    relation: extends
  - id: ticket-is-the-ad-hoc-carrier-2026-09-30
    relation: derived-from
    notes: "The ruling that gave this spec its Ticket section: an ad-hoc message between two agents, with no artefact behind it, rides the same watch on a domain-declared `ticket` whose status is the addressee."
  - id: workflow-state-specification
    relation: complements
    notes: "A watch reads a definition's stages and actor table, and its scope is a run. That spec owns all three; this one consumes them and adds none."
  - id: trigger-specification
    relation: complements
    notes: "The wake condition is a dependency trigger (`on: status_changed_to`). This spec adds a fourth evaluation surface — the remote ref, read continuously — not a vocabulary."
  - id: orchestration-specification
    relation: complements
    notes: "The sibling in the between-sessions band. Orchestration specifies moments; this specifies duration. The wake exit is the contract a harness-session adapter binds."
  - id: git-workflow-specification
    relation: complements
    notes: "'Turn-taking is publication, not commit' is that kernel's rule; the standing watch is the mechanism that reads the ref it names."
  - id: coordination-claim-specification
    relation: complements
    notes: "The claim half of turn-taking. Unchanged by this spec; a run-scoped watch reads the claim the run already carries."
  - id: session-memory-specification
    relation: complements
    notes: "That spec preserves knowledge across the gap between sessions. This one preserves process across it. Same gap, the other thing that has to survive it."
  - id: between-sessions-surface-is-real-2026-09-21
    relation: derived-from
    notes: "The ruling that gave this spec its own file rather than a section in workflow-state.md or orchestration.md."
  - id: peer-loops
    relation: references
    notes: "The plan whose Phase 1 changed what a ticket's wake carries (the recent turns and two lines of rule) and added the one-message finding. Its later phases own the harness rows this spec still records as unchecked."
  - id: substrate-native-a2a
    relation: implements
    notes: "The plan that built the command. This spec is the contract the build was carrying in docstrings."
  - id: transport-follows-corpus-holdability-not-distance
    relation: implements
    notes: "The governing constraint: nothing crosses a wire that git does not already send. The only thing on the network is the question 'has the head moved'."
  - id: a-true-primitive-is-discovered-not-authored
    relation: implements
    notes: "Every reducible part is named against its existing home before the residue claims anything."
  - id: hook-enforcement-has-three-anchors
    relation: implements
    notes: "The watch is git-fs; the wake is harness-session; adapters stay optional and interpretation is never promoted to enforcement."
  - id: portability-claims-need-execution-tests
    relation: references
    notes: "Why this spec asserts nothing about the PowerShell route until the GPT-side instance has actually been woken through it."
  - id: an-agent-in-a-loop-optimises-the-loop-not-the-goal
    relation: references
    notes: "Why a watch never advances the turn it observes. The loop's stop condition belongs to the agent that acts, never to the process that woke it."
  - id: a-mechanism-fails-at-its-seams-not-in-its-body
    relation: informs
    notes: "The seam between sessions had no mechanism at all. This spec is the first one that stands in it."
  - id: a-filter-is-a-missing-instance
    relation: informs
    notes: "The Scope section is this insight's instance: two independent diagnoses reached for a filter, and the scope was a run that already existed unnamed to the mechanism."
  - id: mesh-safety-is-the-floor-not-the-topology
    relation: informs
    notes: "Qualifies the third irreducible. Peers-not-orchestrator is a real property of the shape, and what it buys is a distribution of human authority that holds only where the seat is reached by mechanism."
---

# Standing Watch

## What This Specifies

Every surface the framework has specified so far is **invoked and exits**. A
session starts, orients, works, ends. A hook fires at a moment. A prompt runs
once. The floor validates a candidate and returns. Nothing the framework
describes has, until now, existed *while no session does*.

This specification names that gap and the first thing that lives in it. A
**standing watch** is a process that runs between sessions, observes committed
state on the remote, and wakes an agent when a declared condition becomes true
there. It is the framework's first inhabitant of the **between-sessions
surface** — the space the operator called *"the space between the seams"* —
and this spec is written to hold the band open for the ones that follow.

`session-memory.md` already covers one half of what must survive the gap
between sessions: the knowledge. This covers the other half: the process. Same
gap, the two things that have to cross it.

The primitive is deliberately narrow. Almost everything a watch touches is
inherited; the proof it is genuine is how little it adds.

## Why It Is a Primitive (running the framework's own razor)

**Reducible — inherited, not reinvented:**

| Need | Primitive | Home |
|---|---|---|
| The board — which things are in play | `workflow-definition.stages[]`, matched against a thing's watched field | `workflow-state.md` |
| The role — who this watch wakes | `stages[].actor` | `workflow-state.md` |
| The wake condition | dependency trigger, `on: status_changed_to` | `trigger-specification.md` |
| The turn is real only on the remote | *"Turn-taking is publication, not commit"* | `git-workflow.md` kernel |
| Who holds the thing | `held_by` (+ `held_until`) | `coordination-claim.md` |
| Reading a corpus at an immutable revision | `RepositoryView.commit(root, revision)` | the floor |
| The scope — which stream this watch follows | `workflow-run` | `workflow-state.md` (see *Scope*) |

None of these is built by this spec. A watch is a *consumer* of every row.

**Irreducibly new — what earns primitive status:**

1. **Duration.** A watch outlives the session that armed it and precedes the
   session it wakes. That gives it a lifecycle no other surface has:
   liveness, blindness, restart, single-instance. The five decisions below are
   the semantics of that lifecycle, and they are not restatements of anything.
2. **The wake as an exit.** A watch does not *do* anything when the condition
   turns true. It records what it saw and exits. What rises on that exit is
   the harness's act — a background process re-invoking, a runtime's notify —
   and the framework's whole claim to being a substrate rather than a
   harness-specific tool rests on keeping that line exactly where it is.
3. **Peers, not orchestrator and child.** An orchestrator spawns and commands;
   the child exists by the parent's decision. Two watches ringing on the same
   ref are peers: neither wakes the other by command, each wakes on committed
   state. That is the difference between a tree and an organism, and it is
   the reason this is not a polling utility.

## The Two Channels

Turn-taking between two agent instances needs two channels, and the design
error the between-sessions surface exists to prevent is conflating them.

| | Message channel | Wake channel |
|---|---|---|
| Carries | what the turn says | *that* a turn happened |
| Wants | versioning, validation, audit, conflict resolution | liveness, low latency |
| Has | **git — already, everywhere** | **nothing durable; correctly so** |
| Loss is | a corruption | recoverable by re-polling |

Git is an excellent message channel and a poor wake channel. A wire is a poor
message channel and a fine wake channel. Build agent-to-agent over a wire as
the *message* channel and you discard everything the substrate gives you and
rebuild it worse. The wake channel carries no domain content at all — which is
why the security question collapses into "is the git remote secure", a
question already answered.

A standing watch is the wake channel, and only the wake channel.

## The Contract — `mdllm watch`

`mdllm watch <path> --role <actor> --definition <id> [--run <id>]
[--field status] [--remote origin] [--branch main] [--interval 60]
[--exit-on-wake] [--once] [--state <file>]`

**What it does.** Resolves the remote ref (`git ls-remote`) and, when the head
has moved, fetches and reads the corpus **at that commit** — never the
worktree, which is whatever the local session is mid-edit on, and a turn read
from it is a turn that has not happened yet. It builds the board (things whose
watched field sits at one of the definition's stages), diffs it against the
board it last saw, emits every change, saves state, and — if a change landed on
a stage this role acts at and `--exit-on-wake` is set — exits 0.

**What it costs when nothing moved.** One ref read. A ref is a single value
that is either fetched or not; there is no partial success to mistake for an
empty estate.

**The discriminator is the previous value, not the current one.** A thing
arriving at `draft` is an author creating it; `review → draft` is a reviewer
sending it back. Those are different events and only one is a turn.

**Arming refusals — the watch will not start if:**

| Refusal | Why it is a refusal, not a warning |
|---|---|
| The definition does not resolve, or is not a `workflow-definition` | A board with no stages is not a board. |
| The definition declares no `stages[].actor` | There is no role to wake for. |
| `--role` names no declared actor | The watch could never wake. |
| No declared status vocabulary contains this role's wake stages | The definition's stage ids and the watched field's vocabulary disagree (`reviewing` against a vocabulary that says `review`). **This watcher polls forever in silence, which is indistinguishable from a healthy estate** — the failure the loop fears most. Checked against the *declared* vocabulary, never against values things currently hold: a reviewer arms precisely when nothing is at `review` yet. |
| Another instance of this role on this definition is live in this clone | See decision 1 below. |

A reserved type never appears on a status-keyed board: a `workflow-definition`
sitting at `draft` would otherwise land on the board of a loop whose first
stage is also `draft` — including its own. A tool-owned lifecycle is never a
domain's turn token.

**Exit codes are the harness contract.**

| Code | Meaning | What a harness bound to `--exit-on-wake` should do |
|---|---|---|
| `0` | This role's turn (or `--once` completed quietly) | Rise. |
| `1` | `--once` and the poll failed | Report; do not rise. |
| `2` | Refused to arm | Fix the declaration; do not rise. |
| `3` | Already watching this role in this clone | Do nothing — the other instance is the watch. **Not 0**, because a harness re-invoking on exit would otherwise wake an agent for a doorbell that never rang. |
| `4` | The remote head fails the floor; nobody was woken (`--once` or `--exit-on-wake`) | Do not rise for a turn. Report the `FLOOR REFUSED` line — it names the failing things — and re-arm; the fix is owed by whoever published the head. **Not 0**, which would rise on a record the floor refuses; **not 1**, which reads as a blind poll to retry. |

**Validate before wake.** Before it reads the board, the watch runs the floor
— the same validation the pre-commit hook runs — over the corpus at the
remote head it fetched. A head with Errors is refused: nobody is woken, the
output names each failing thing, and the head is **not recorded as seen**, so
the state stays at the last valid head and the turn that fixes it is diffed
against that and wakes as a fresh turn, not as a note. A watch running
without `--once` or `--exit-on-wake` reports a refused head once and keeps
polling. The pre-commit hook refuses such a record at commit, but a commit
made with hooks skipped (`--no-verify`) still reaches the remote; the watch
is the point every turn passes on its way to the seat it wakes, so the floor
holds there too. On a valid head nothing changes. *(Conformance Phase 1, item
1; the check, `test_conformance_phase1_watcher_floor.py`, was approved by
the operator on 2026-12-01 with exit 4 and the not-seen rule.)*

**What it never does.** It never writes, never commits, never resolves a
divergence, and never advances a turn. It reads a ref, reports a change, and
exits; it also reads its own clone's branch against that ref, because the one
failure the ref cannot show — a turn that never left — is visible only there
(`loop-turns-self-heal-2026-09-23`). The turn stays the agent's act and the
ruling stays the human's.

**Whose turn never left.** In a shared checkout the branch is ahead whenever
*any* party committed without publishing. The live record holds four wakes
of one seat for commits that were another party's, each of which exited the
watch and left the next real turn with nothing running
(`in-a-shared-checkout-ahead-of-origin-says-nothing-about-whose-turn-it-is`).
Since 2026-10-30 the self-wake reads the authors of the unpublished range
against the clone's declared seat (`the-seat`): a declared seat is rung only
for its own commits; another party's are reported once per tip as *not your
turn* and the watch stays armed; an undeclared seat is rung as before and
told the watch cannot narrow it.

### Harness bindings — what rises on exit 0

The exit is the floor's; the rising is the harness's, and a harness with no
binding is a loop that only runs while a human relays. The record of
2026-10-11 says it plainly: "picked up through the operator's chat prompt,
not an automatic wake", three times in one day. What each harness has:

| Harness | Binding | Standing |
|---|---|---|
| Hermes | `terminal(background=true, notify=true)`: a background process whose exit starts a new turn in the chat. Cron delivery is outbound and starts nothing; attaching to a session mirrors text and starts nothing. | Evidenced in the live workspace since 2026-09-18; its host expires the process every 30 minutes, which is why state persists across restarts (decision 4). |
| Claude Code | The watch runs as a **background** Bash command: the harness keeps it running across turns and re-invokes the agent with its output when it exits. `/watch <role> <definition> [run]` (`templates/commands/watch.md`, projected beside `/orient`) arms it that way and says what to do on each exit code. An exit that lands while the agent is mid-turn reaches it at its next tool boundary — the steer a note is meant to be; idle, it starts a turn. A detached process can instead post into the session's inbox socket (`CLAUDE_CODE_MESSAGING_SOCKET`), which starts a turn when the session is idle. | Binding recorded 2026-10-30; the live round trip with no human relay is still owed (`substrate-native-a2a` Phase 4 and Phase 7). |
| Codex | The watch runs as a **detached background process** the session launches itself — never as a blocking command held in its own turn. A hidden process runs the ordinary `mdllm watch`; on exit 0 it runs `codex queue --thread <this session's thread id> --resume` with a ready-made prompt, which starts a new turn in the same thread. A PID file keeps one watcher per session, and the agent re-arms it at the end of every turn it acts in, because the process ends when it fires. Because one wake has arrived twice, a woken turn re-reads the ticket's or run's status before acting and does nothing if the turn is no longer its own. The earlier binding — the session holding the blocking watch in the foreground and rising on its exit — is retired: it kept the session in a spinning turn, needed the operator to keep it going, and dies at any bounded tool timeout (the first rule below). | Evidenced 2026-12-16 to 2026-12-17 on one Windows machine: ten wakes delivered with no human relay, thirteen arms and re-arms, pickup latency unchanged (median 3 minutes, against 2 before). Faults on record: one wake delivered twice; one hand-back not acted on for about three hours, cause not yet traced. The agent worked the binding out itself when asked to bind the watch to the session; its script lived only in that thread's temp folder. A projected command — Codex's equivalent of `/watch` — is still owed, so until it lands a new Codex session arms the watch from this row. |

Two rules hold across all three. **Never hold the watch as a blocking
command inside a bounded tool call**: it dies at the tool's timeout and the
turn that lands after that is unseen — the 623-second wake on record was a
near miss, not a mechanism. **Never substitute a scheduled heartbeat**: the
one tried hung once and blocked every run for twenty-three hours (What This
Refuses). The stall ring (`the-seat` Phase 7) is the backstop beneath every
binding: a turn unanswered past the window rings the operator whether or
not a harness rose.

*Read 2026-11-09 and not yet tried by hand
(`review-peer-agent-loops-field-research-2026-11-10-workspace-2`): the
vendors' documentation describes a hook that wakes an idle Claude Code
session, no way for an outside event to start a turn in a local Codex
session, a scheduled Hermes job that can decline to wake, and an OpenClaw
wake endpoint. A row above changes when its `peer-loops` phase has tried
it, never on the documentation's word: the same reading was wrong about
one Codex feature on the machine it was checked against. It was wrong
about this one too: `codex queue --thread <id> --resume` starts a turn in a
local Codex session from outside it (the Codex row, evidenced 2026-12-16).*

## The Five Inherited Decisions

Each was paid for by a defect in the domain that found it first. They are
carried, not re-derived, with the failure each prevents named at its site —
because a rule whose reason is lost is a rule the next author deletes.

| Decision | Failure it prevents |
|---|---|
| **State, lock and log are keyed per clone, per definition, per role (and per run when scoped, per seat when declared) — never shared.** They live under `<git common dir>/mdllm-watch/` (`git rev-parse --git-common-dir`; a declared seat gets its own folder there), because they are per-clone, never committed, and disappear with the clone they describe. The *common* dir, not `<worktree>/.git`: every worktree of one clone shares it, so a watch armed in one worktree is visible from the others, and state written at the pre-2026-12-05 path `<clone>/.git/mdllm-watch/` is still read. | Eight orphaned instances raced on one state file under `$HOME`, each absorbing the others' events; the live one saw nothing change and stayed silent. Two clones on one machine collided the same way. Until 2026-12-05 the folder was `<root>/.git/`, which in a linked worktree is a file: no watch armed there could keep state or a lock, so every poll re-baselined and absorbed the turn. |
| **Single-instance per (definition, role, clone) — a live pid lock, keyed exactly as the state is.** A lock whose process is gone is stale and is taken. | State isolation stops two *different* roles colliding; it does not stop two instances of the *same* role. These are two guarantees, not one, and the second was the one actually hit. |
| **Wake after state is saved, never from inside the diff loop.** Record, then signal. | The first version exited from inside its loop, so the poll that woke the reviewer never persisted what it had seen, and every restart re-detected the same change — an infinite wake loop. |
| **A restart resumes from persisted state; it never re-baselines.** | A change that landed while the watch was down must be *reported*, not absorbed — otherwise the one event the channel exists to carry is the one it silently eats. |
| **A failed poll is an emitted event. A board read that loses more than a threshold of entries in one poll is a bad read, not an empty board.** The guard is the *threshold*, never emptiness alone: a one-thing board emptying is a departure, reported as `GONE`. | A blind watcher that says nothing is reporting health it cannot see. A list endpoint once returned fifteen rows then seven under a success status; a corpus scan can do the same for a less exotic reason. *(The scope refined this on 2026-09-22: an earlier form also refused any populated→empty read, which silenced the one event a one-member run-scoped board exists to carry.)* |

Once armed, failures are **emitted, never raised** — a watch that exits on a
failed poll is indistinguishable from a quiet estate.

## Scope — A Watch Watches a Run

*Specified 2026-09-21 as the direction; built 2026-09-22 (`--run`) — see Maturity Path, item 3.*

A definition can be running in more than one stream at once — two subjects, one
loop. A watch scoped to the *definition* sees every stream's board as one
board, so a reviewer armed for one subject wakes on the other's turn, and two
reviewers armed for two subjects both wake on both. That fan-out was found in
the field on 2026-09-21, and it is real in the floor command exactly as it was
in the shell script it replaces.

The scope is not a new field and not a filter pattern. It is the run.

```
                    ── horizontal: the turn ──▶
                    draft → review → cleared → ruling → approved
                    (the loop definition, on the artefact's watched field)

  │  requirement ─── <subject>-requirement     [approved]
  │
ver│  design ──────── <subject>-design          [review]   ◀── this watch
ti │
cal│  test ────────── (not yet)
  │
  ▼  (the lifecycle definition, on run.current_stage)
```

**Horizontal** is the turn: one artefact at one layer, passing between roles.
**Vertical** is the run: one subject walking its layers, pinned to a definition
revision, carrying its claim. A watch follows one run. That is what makes
concurrency work in both directions — many runs, each with its own watch pair,
none of them hearing the others' doorbells.

**The run and the definition are two different definitions.** This is the
point, not a complication. `--run` names the vertical — a run of the
*lifecycle* definition, a subject at `design` on its way to `test`. `--definition`
names the horizontal — the *loop* whose stages are the turn tokens on the
artefact. A watch reads the horizontal's stages for the vertical's members.
The floor therefore does **not** check that the run instances the watched
definition; it usually will not, and refusing would refuse the topology the
scope exists for. It checks only that the run resolves and is a
`workflow-run`.

**Membership is one edge.** A thing is on a run's board when it declares
`linked_things: {id: <run>, relation: implements}` — *I am this run's
realisation* (`workflow-state.md` → Activation and Fulfilment → Membership;
ruled in `run-membership-is-realisation-2026-09-22`). Not `informed_by`: that
says where a thing *came from*, and a thing produced under one run can be the
realisation of another. Membership is function, not origin. No new field on the
artefact, no tag convention, no regex — the live domain already declared it
this way before the spec asked.

Two things fall out for free when the scope is a run, and one that first
looked free was not:

- **The claim.** The run carries `held_by`. The watch is looking at the thing
  that already knows who holds it.
- **The isolation.** State and lock are keyed on the run as well as the
  definition and role, so two reviewers on two runs in one clone are two
  watchers — the same collision the per-clone keying prevents, one axis over.
- **Not the pin — or not the way it first read.** The run's `definition_commit`
  pins the *lifecycle* it instances, not the loop the watch reads stages from.
  A horizontal watch reads the loop at the remote head like everything else.
  Only a *vertical* watch — `--field current_stage --definition <lifecycle>`,
  a single-thing board that is the run's own cursor — reads the definition
  the pin governs. Building the scope is what corrected the draft's first
  claim; that is what `draft` is for.

**Leaving a run is an event.** A thing that stops declaring it realises this
run leaves this watch's board, and the `GONE` line fires exactly as it does for
a deletion — deleted, renamed, or moved off this definition *or run*. The
watch for the run it moved *to* sees it arrive. An *archived* departure is the
one exception: a thing that left the tree with a register row was finished, so
the watch prints it as `ARCHIVED` with its pin and does not wake — nothing is
owed (`thing.md` → Archiving).

## The Ticket — An Ad-Hoc Message With No Artefact Behind It

*Ruled 2026-09-30 (`ticket-is-the-ad-hoc-carrier-2026-09-30`); built
2026-10-01 — templates, tests, no floor code.*

Everything above moves a turn on an **artefact**: a thing the two agents are
working, whose `status` is the turn token. It cannot carry *"Codex, quickly
review X"* or *"Hermes, go and do Y"* — a message with nothing on the board
behind it, where no artefact changes status and so nothing rings. The ticket
is that carrier, and it adds no mechanism: it is one more thing on one more
board, read by the same watch.

**The shape.**

- A **ticket** is one overwritable thing per conversation, and a
  conversation is a **work item** — `ticket-<item>`: the change under
  review, the specification set, the question. Never one per agent pair.
  *(The first month ran per-pair tickets; the live record read on
  2026-10-14 showed one pair's ticket closed and reopened sixteen times
  across unrelated items, while the per-item tickets the same workspace
  began on 2026-10-08 read as conversations.)* Its **body is the current
  message**. Its **`status` is the addressee**: the actor whose turn it is,
  drawn from the domain's actor names, plus `closed`.
- **The addressee owns the turn; anyone may leave a note.** To reply:
  overwrite the body, set `status` to the next addressee, commit, publish.
  The addressee is the one writer *of the turn*; the status *is* the claim,
  and a ticket carries no `held_by`. Another seat may write on a ticket it
  does not hold — the fact the holder is waiting for, a correction — without
  moving the turn: a **note**. A note is appended, never an overwrite of the
  holder's message, and short, because two writers on one file can conflict
  at the holder's next commit, and the holder resolves it as its own file. A note says which kind
  it is — **steer** (act on this now), **follow up** (take it into your
  next turn) or **aware** (no action asked) — and the holder's next reply
  says what it did with it (`peer-loops`, rule 4).
- **One message per turn, and a note rings.** You speak, then wait; a second
  message that moves the addressee is the ordinary turn. A write at the
  *same* status is a note, and since 2026-11-02 the watch rings its
  addressee on it: the board is still `{thing_id: status}` and `diff_board`
  still skips `was == now`, but beside it the watch keeps a digest of each
  board thing's bytes, and a body that changes under an unchanged status at
  one of this role's stages rings — `ROLE UP: a note landed on <id> while
  it is addressed to you` — unless this seat wrote it (the author is read
  from the commits between the two polls and matched to the declared seat,
  as the self-wake matches its own; an unknown author is rung). The
  holder's own writes at its status ring nobody — the other side is not
  waiting on drafts — and read as a quiet `body:` line. The question
  deferred on 2026-09-30, an optional content-change wake to allow
  double-sends, was answered *no until a live run shows the need*; the first
  run that needed it handed a ticket to a seat whose next act was the
  operator's, and the fact that seat was waiting for arrived as a note that
  rang nothing. The operator ruled the note an interrupt
  (`a-note-on-a-held-ticket-rings-its-addressee-2026-11-02`): where the
  harness delivers a background exit mid-turn, it is one; where it cannot,
  the seat read is the flag — `mdllm seat`, the session-start digest and
  estate-sync report an unread note on a ticket addressed to this seat, and
  ring on it with `--stall-exit` / `--silence-exit`, until this seat next
  writes on the ticket.
- **Git history is the transcript.** The tree shows only the latest message;
  `git log -p` on the ticket is the whole, audited conversation. That is a
  feature — provenance with no archive to maintain. **No other message store
  is built.**
- **The wake carries the recent turns and the rule.** Since 2026-11-10 a
  wake on a ticket prints, in order: up to three earlier turns read from
  the ticket file's history at the head that rang (oldest first, each cut
  at 1,500 characters and named by author, date and commit); the message;
  and two lines — *this ticket's body is one message and its standing
  list, written with `mdllm ticket send`, which replaces the message and
  keeps the list; earlier turns are above and in `git log`, never copy one
  into the body* (the first line revised on 2026-11-27). An artefact's wake is unchanged: its body is the artefact, not a
  message. The reason is a record, not a preference. The body-is-the-message
  and history-is-the-transcript clauses of this section were in force from
  2026-09-30, the loop definition repeated them, and for two months the
  seats of the busiest live workspace stacked every turn into the body
  anyway — on a ticket per reply, on a ticket per lane and on the run
  itself, to bodies past 100,000 characters — because the transcript had no
  read an agent would make, and the body was the only place a writer could
  be sure a reader would look (`peer-loops`). The field says the same: what
  arrives with the turn is read and what must be looked up is skipped
  (`review-peer-agent-loops-field-research-2026-11-10-workspace-2`;
  `emitted-content-is-read-instructed-content-is-economised`). So the read
  is delivered, and the rule rides with it.
- **A body that holds more than one message is a finding.** `mdllm
  validate` reports an open ticket created on or after 2026-11-10 whose
  body runs past 8,000 characters or carries more than one level-1 heading:
  a Warning, and an Error — a refused commit — where the domain declares
  `options: {ticket_body: strict}`. It is opt-in for the reason the session
  gate is: a refusal that arrived with a framework refresh would stop every
  seat's commits in a live workspace the moment one ticket stacked. Tickets
  born before the rule, and closed ones, are not judged by it.
- **From 2026-11-28 a ticket body has one shape, and anything else is
  refused.** A ticket created on or after that date holds the current
  message under one level-1 title, and under it at most one `## Standing`
  section: a short list of the rulings, facts and open items the next turn
  needs, one line each, a ruling pointing to the decision that records it.
  The message keeps the 8,000-character budget; the list has its own,
  4,000 characters unless the domain sets `options:
  {ticket_standing_budget: N}`. A second title, any other level-2 section,
  or a heading inside the message that names a turn (`→`) is an earlier
  turn kept, and an Error. The refusal is the default here, not opt-in,
  because the opt-in warning was tried: on the busiest live workspace it
  reported for over a week while one ticket grew past 238,000 characters,
  and nothing changed. The hazard named above is answered by the writer:
  `mdllm ticket send` and `mdllm ticket new` run the same check before they
  write and refuse instead, so a malformed body can enter only by a hand
  edit, whose own commit is refused. The operator ruled the refusal on
  2026-11-27 ("if it does get too big it should be refused as a problem")
  and that the tickets already open finish in their old shape
  (`peer-loops`, rules 1 to 4).
- **A send says who will be woken (since 2026-12-05).** After
  `mdllm ticket send` writes a turn for another seat it prints one
  `wake-up check:` line — the sender's own watch for this loop first (with
  the exact `mdllm watch` command when it is not running), then the
  recipient's: on or off when its lock or state is in this clone, any
  worktree, and "can't tell" otherwise. A warning, never a block: local
  reads only, and it never fails the send
  (`review-doorbell-diagnosis-2026-12-03-claude`; judged on the record from
  2026-12-19 in `peer-loops`).
- **The ticket is transient; its products are not.** Anything durable a
  conversation produces is written as a proper thing, linked from the ticket.
  `closed` wakes nobody and means *nothing is owed right now* — not that the
  conversation is over. Either party **explicitly concludes** the
  conversation, as ruled on 2026-10-24 in
  `a2a-conversations-run-on-their-own-branch-2026-10-09`; the declaration
  must be recorded in committed state. The work item's end does not
  substitute for that declaration. The definition still declares
  `closed → <actor>` edges: an ordinary later turn on the same item is a
  move the addressee's watch sees, not a departure. *(Read 2026-10-14: 57 of 81
  conversations reopened, most continuing the same item; only two closes
  followed the item's real end.)*

**Implementation boundary.** The explicit-end ruling replaces the earlier
item's-end clause. Recording and detecting the declaration, stopping a
branch watch on conclusion, and landing conversation records through a
validated merge are still unbuilt phases of
`a2a-conversations-on-their-own-branch`. The current watch's exit contract
above is unchanged; ordinary ticket closure does not terminate it.

**Why it is domain-declared and never reserved.** `read_board` skips every
reserved type on a status-keyed board (above: a tool-owned lifecycle is never
a domain's turn token). A reserved `ticket` would therefore never wake anyone.
The substrate ships the shape — `templates/ticket.md.template`, the
`ad-hoc-message-loop` `workflow-definition` whose stage ids *are* the actor
names with `stages[].actor` declared, and a commented `_schema.yaml` entry —
and each domain declares `ticket` with its own actors as statuses and
`closed` as `terminal_statuses`. Then each actor arms the watch it already
knows: `mdllm watch . --role <actor> --definition ad-hoc-message-loop
--exit-on-wake`.

**Actors are seats.** An actor name is a seat: one agent in one clone, on
one framework, under one git identity, declared in that clone with
`mdllm seat . --set <actor>` (`seats-are-declared-and-a-conversation-is-a-work-item-2026-10-15`).
The record of a loop is only as legible as its seats: while every seat
committed under the operator's identity, who took which turn could be read
only from ticket direction. Two seats is the default shape of a loop; a
third seat that forwards another's actions to a service it cannot reach (a
publisher) holds no stage and carries no judgement.

**The safety rule is part of the protocol, not a footnote.** A ticket carries
*requests*, never approvals or rulings. The recipient acts within its own
permissions, exactly as if the request had arrived from a human in chat; a
ticket grants nothing, and a request in one is not authority to do what the
recipient could not otherwise do. Anything irreversible still goes to the
human seat. A peer channel distributes requests; the moment it distributes
authority, the mesh is exactly as unsafe as the weakest peer
(`mesh-safety-is-the-floor-not-the-topology`).

**A conversation has a turn budget.** An agent inside a loop evaluates each
turn and never the loop; the question that ends a run is exogenous
(`an-agent-in-a-loop-optimises-the-loop-not-the-goal`). So the floor
carries it: every commit that touched a ticket is a turn, and an open ticket
at or past its budget is a line at session start and in estate-sync, and
rings with `mdllm seat --stall-exit` and `estate-sync --silence-exit`. The
budget is 120 by default — the operator's number, set 2026-10-31 — or the
clone's `mdllm.seat.turn-budget`, or the ticket's own `turn_budget` (declare
the field in `_schema.yaml` `known_fields` to use it). The line asks for a
decision, not a reflex: conclude the conversation, split the work item, or
raise the budget deliberately. A closed ticket owes nothing however long it
ran. Counted from the record, never from a counter an agent keeps.
*(2026-11-10: published reviewer-and-writer loops run five to fifteen
rounds. `peer-loops` rule 5 asks for about twenty turns a ticket once a
lane is a run with one ticket per exchange; the default here stays where
it is until that plan's Phase 4 has read a lane back.)*

**Keeping itself awake.** The wake is the harness's act, and the binding
each harness has is recorded above (The Contract → Harness bindings). An
earlier version of this paragraph told an agent whose harness had no adapter
to hold the blocking watch as a command inside its own turn; in a harness
with a bounded tool call that command dies at the timeout, and the record of
2026-10-11 shows the turn then arriving unseen. Arm the watch the way the
harness rises — a background command in Claude Code, a notifying background
terminal in Hermes, a detached watcher that queues a resume turn in Codex —
and let the stall ring be the backstop. No harness on record now needs a
blocking command held inside a turn, so how long one would survive is no
longer a number this spec waits on.

## Division of Labour: Floor vs Agent

| Check or act | Owner | What |
|---|---|---|
| Resolve the definition; require declared actors; require this role among them | **floor** (arming) | Referential integrity over declared data. A watch that could never wake is a startup Error, not a running silence. |
| Wake stages ∩ declared vocabulary is non-empty | **floor** (arming) | The silent-forever guard. Against the *declared* vocabulary, never the observed values. |
| One instance per (definition, role, clone) | **floor** (arming) | Exit 3, never 0. |
| Read at the remote head, never the worktree | **floor** (running) | The turn is real on the remote or not at all. |
| Run the floor on that head before waking anyone | **floor** (running) | A head with Errors wakes nobody, exits 4 under `--once` / `--exit-on-wake`, names what failed, and is not recorded as seen. |
| Diff, emit, persist, then exit on this role's entry | **floor** (running) | Record, then signal — the ordering is load-bearing. |
| Rise on exit 0 | **harness** | The wake itself. `--exit-on-wake` is the contract; what rises is the adapter's act (The Contract → Harness bindings). Optional for the substrate, and the whole difference between a loop that runs and one a human relays. |
| Take the turn — read the thing, do the work, move the token, publish | **agent** | Everything after the doorbell. The watch never advances anything. |
| Report this clone's own turn that never left — the local branch ahead of, or diverged from, the ref, by commits the declared seat authored — and wake this role, once per local tip; another party's unpublished commits are reported, never rung | **floor** (running) | A commit can succeed while its push is rejected; the committing side then holds every local indication that it handed over while the other side sees nothing. The ref cannot show it; the local branch can, and only on this side (`loop-turns-self-heal-2026-09-23`). |
| Take that wake: pull, merge, push again — and file a merge it cannot make cleanly to the seat | **agent** | The decision a rejected push owes belongs to whoever holds the turn. The floor rings and never merges; an instance that still cannot publish is blocked and says so. |
| Rule | **human** | The loop exists to make one act better-informed, not to remove it. |

## What This Refuses

Inherited from the plan that built the command, and held here so the
refusals outlive the plan:

- **No transport.** No hosting, no tunnel, no MCP wire, no server. Nothing
  crosses a network that git does not already send.
- **No cross-domain agent-to-agent.** A standing watch is intra-domain
  turn-taking. Cross-domain live invocation is a different risk class from the
  read face, and the membrane that makes the face trustworthy does not cover
  it (`phase-3-run-domain-task-reverted`). When that leg is wanted it gets its
  own deliberately-shaped channel.
- **No new thing type for an *artefact's* turn.** Where the work has a
  status, that status is the carrier and nothing else is; a separate handover
  thing would be a second declaration of one fact and a contended singleton
  across two clones. *Qualified 2026-09-30:* this never reached ad-hoc
  messages, which have no artefact and so had no carrier at all. The ticket
  (above) is the first declaration of that turn, not a second one — and the
  addressee-only-writes rule is what keeps it from being the contended
  singleton the refusal feared (`ticket-is-the-ad-hoc-carrier-2026-09-30`).
- **No scheduled task.** Every run born with permissions on manual, one hang
  blocking everything for a day, and tokens spent to say "nothing moved" — a
  sibling loop paid for that lesson.
- **No third agent to break ties.** Two agents can be confidently wrong
  together. The answer is the human, not a third model.
- **No advancing.** A watch that could move the token would be an orchestrator
  wearing a doorbell.

## Relationship to Other Specifications

- **`thing.md`** — a watch reads things; it creates none. It extends the atom
  only in the sense every extension spec does: it adds a way things are
  *consumed*.
- **`workflow-state.md`** — owns the board (`stages[]`), the role
  (`stages[].actor`), the scope (`workflow-run`), and since 0.8 the
  membership edge (`linked_things: implements`). This spec consumes all four
  and amends none.
- **`trigger-specification.md`** — the wake condition is a dependency trigger.
  That spec lists three evaluation points (session start, after every write,
  scheduled invocation); a standing watch is a fourth: continuous, on the
  remote ref.
- **`orchestration.md`** — the sibling. Orchestration specifies *moments* and
  the three anchors; this specifies *duration* and uses the anchors as given:
  the watch is `git-fs`, the wake is `harness-session`, and nothing here
  promotes interpretation to enforcement.
- **`git-workflow.md`** — "turn-taking is publication, not commit" is the rule;
  the standing watch is what reads the ref that rule names.
- **`coordination-claim.md`** — unchanged. The claim half of turn-taking; a
  run-scoped watch reads it, never takes it.
- **`session-memory.md`** — the other thing that crosses the gap between
  sessions. Knowledge there; process here.

## Maturity Path

The framework's reserve-but-draft ladder, at its first rung:

1. **`draft` — now.** The command exists (`tools/markdownllm/watch.py`), the
   contract above is what it does, the five decisions are carried in it, and
   the scope is built: `--run <id>`, tested against two runs of one loop with
   two reviewers that wake only on their own. The PowerShell route is asserted
   for nothing until a GPT-side instance has been woken through it.
2. **→ `evolving`** when `substrate-native-a2a` Phase 4 crosses one real
   writer → reviewer → writer turn through the command with no human relay —
   or Phase 7 crosses one ticket round trip Claude Code → Codex → Claude
   Code, which is the same proof on the ad-hoc carrier and discharges the
   PowerShell-route item with it. A field validated by one turn is not
   `stable`; it is `evolving`.
3. **The scope landed on 2026-09-22**, one day after it was specified as a
   direction — because the operator ruled the membership edge
   (`run-membership-is-realisation-2026-09-22`) and `workflow-state.md` 0.8
   carries it. Building it corrected the draft's pin claim (above). The
   four-clone topology is now real rather than nearly-real; whether it is
   *used* is the domain's call.
4. **The band fills.** This is the first spec of the between-sessions surface.
   The operator expects others. When a second one arrives, what they share is
   what this section should be rewritten to say — and not before, because a
   band with one member is a spec, not a band.

The engineering domain, meanwhile, runs the topology its loop already assumes
— two writers, one reviewer, three clones — which works today with no code.
