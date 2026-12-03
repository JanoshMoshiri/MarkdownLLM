---
id: cue-carrier
type: plan
status: completed
version: 1.9
created: 2026-09-12
session: 2026-09-12
priority: high
tags: [change-reconciliation, cue, seat-protocol, floor, session-start, dispatcher]
linked_things:
  - id: an-owed-act-is-not-a-false-fact
    relation: references
    notes: "Why Codex parity goes through Codex's own hooks and never through git."
  - id: the-walk-runs-on-detection-the-ruling-is-the-residue-2026-10-05
    relation: implements
    notes: "Phase 7, corrected the same day: the gate demands the walk's record, the agent walks on detection within four bounds, the operator rules on the residue through the harness's own prompt."
  - id: the-verdict-is-asked-where-the-change-lands-2026-10-05
    relation: references
    notes: "The first shape of Phase 7, superseded within the day: it asked the operator first. Kept as the record of the wrong half."
  - id: a-preserved-question-is-not-a-done-walk
    relation: references
    notes: "Why Phase 7 exists at all: Phases 0–6 preserved the question perfectly and the walk count did not move."
  - id: unattended-cue-carrier-2026-09-12
    relation: implements
    notes: "The ruling this plan builds. Every phase below is that decision made operative; nothing here widens it."
  - id: closed-loop-operating-state
    relation: implements
    notes: "Phase 3's F5 row is ruled; this plan delivers the carrier that row said did not exist. The queue's assembly stays with that plan."
  - id: change-reconciliation-specification
    relation: extends
    notes: "Phase 4 writes the carrier into the spec's Cue beat and Enforcement table."
  - id: inflection-candidates-are-computable
    relation: implements
    notes: "The pre-commit advisory asked the question at the boundary; this plan gives the question somewhere to wait."
  - id: feels-automatic-is-persistence-of-the-question
    relation: implements
    notes: "The session-end harvest of the day this plan was built: what the operator wanted forgotten-proof was the question, and this carrier is that principle's first instance."
---

# Plan: The Cue Carrier

**What this delivers.** A reasoned-from thing gets modified. Today the floor
asks *"inflection?"* once, at the commit boundary, to whoever is at the
terminal — and at 3am that is nobody. After this plan the question is a
thing that waits: computed from the commit stream, listed at every session
start until a human answers it, and answered with a recorded verdict and
reason that the floor checks for shape.

**What it does not deliver.** The verdict. No floor path, hook, or prompt
answers a cue. Automating the answer is the exact move
`change-reconciliation.md` refuses and the operator reaffirmed on ruling
this. The plan makes reconciliation *feel* automatic — nothing is forgotten
— without making it *be* automatic.

**Shape may change.** The operator ruled this as deploy-and-see. Phase 6
is the seeing.

## Phases

- [x] **Phase 0 — Record the ruling.** `unattended-cue-carrier-2026-09-12`:
      option 3 with option 2's net; the cue is a reserved thing; loud at
      session start; the verdict stays human. *Done 2026-09-12.*
- [x] **Phase 1 — Two landings the review found and the record agrees
      with.** *Done 2026-09-12: 039dd84, 9760931.* (a) The pre-commit hook's block message stops advertising
      `--no-verify` — the contract says never, and the hook said "run with"
      at the one moment the contract matters. (b) The trigger actions table
      marks which actions cross a seat: `notify` pushes through an output
      route, which is an external effect, and belongs to whoever holds that
      route's authority; the rest are agent-executable reads and status
      moves.
- [x] **Phase 2 — The type in the floor.** *Done 2026-09-12: e2bad9f.* `cue` joins `RESERVED_STATUSES`
      (`open` / `answered`, terminal `answered`); `subject` joins the
      structural reference registry (id-scalar, validated, reverse-indexed,
      not cue-relevant — a cue must not count toward its own subject's
      fan-in); `raised_at` joins the commit-pin registry (scalar, local,
      resolved by the structural-pin check). Validation: answered ⇒ verdict
      ∈ {inflection, not-inflection} and reason non-empty (Error); open ⇒
      no verdict (Warning). A `templates/cue.md.template` beside the
      conflict template. Tests pin each rule.
- [x] **Phase 3 — The question, computed and emitted.** *Done 2026-09-12:
      e2bad9f; the same-commit coverage rule added in the sealing commit —
      a cue raised in the modifying commit pins the parent, and the commit
      that adds the cue file is covered by construction.* `mdllm cues`:
      the commit stream since the newest retrospective (30 days when none),
      modifications only, filtered to reasoned-from things by the same
      predicate `candidates` uses (definition-surface type or fan-in ≥ 3);
      a cue covers its subject's modifications at and before its `raised_at`
      commit; what is left is *unraised*. Open cue things are *unanswered*.
      Both under one heading in the session-start digest, every session,
      after the open-conflicts line. Exit 0 always — advisory, like
      `candidates`. Tests: unraised listed; a raised cue covers; an answered
      cue silences until the next modification; the digest carries the line.
- [x] **Phase 4 — Specs, prompts, generated surfaces.** *Done 2026-09-12: 1da4bca.*
      `change-reconciliation.md` gains the carrier (the Cue beat, the
      unattended rule, the Enforcement table rows); `thing.md` and
      `validate.thing.md` list the type where they list the others; the
      session-end brake reads open cues beside open conflicts (the prompt
      and its four command surfaces); `retrospective.md` scan 4 answers the
      accumulated open set; `dispatch-loop.md` step 6 names the cue as
      seat-shaped and says raise-never-answer; the orient bound-prompt line
      and `orchestration.md`'s digest enumeration name the new line; kernel
      and the entry file's generated block regenerated; `framework-map.md`
      and the README's template list updated in the prose walk.
- [x] **Phase 5 — Reconcile the inflection this plan is.** *Done 2026-09-12
      in the `reconcile:` commit: nine cues raised in `things/cues/` for the
      things this work modified — eight answered on the record (two
      inflections, change-reconciliation and thing, walked and sealed; six
      not-inflections with their reasons) and **one left open on purpose**:
      the closed-loop plan's cue, because a cue covers everything at and
      before its pin and this session did not walk that plan's six earlier
      un-reconciled edits — the first question the carrier holds for the
      operator. The review's F5 and the closed-loop plan's Phase 3 row
      marked ruled; operator-guide, estate-mechanics and framework-map
      walked. The eight verdicts were recorded by the build session under
      the operator's delegated authority, each saying so; the operator may
      overturn any by editing it.* Adding a reserved
      type and a digest line is an inflection by the spec's own test. Run
      `touchpoints` on the changed specs, walk the prose residue, update the
      closed-loop plan's Phase 3 row and the review artifact's F5 disposition,
      seal with a `reconcile:` commit. Answer the cues this work raises —
      the first real use of the carrier is on itself.
- [ ] **Phase 6 — See.** One session that starts with an open cue in the
      digest and ends with it answered; one dispatch run that raises a cue
      and files it. Record both as evidence, including what the shape got
      wrong. Then decide whether the cue stays a thing, becomes a computed
      view only, or grows an age finding like conflicts have.
      *2026-09-23: the raise is mechanical now (`mdllm cues --raise`, run by
      a tick or offered at session start), so the dispatch half of this box
      reads "one dispatch run that runs the raise and files what it raised".*
      *First observations, 2026-09-12, from the build itself:*
      · *The loud half is loud.* First live reading on this root: **36
        unraised** reasoned-from modifications since the 27 August
        retrospective, none covered — the un-reconciled change the record
        said was being *felt*, now counted. The digest shows eight and
        says "and 28 more". Whether that reads as signal or wallpaper
        (`a-check-that-always-fires-teaches-the-operator-to-ignore-it`) is
        the thing to watch; the honest answer to 36 is the overdue
        retrospective, whose scan 4 now has an explicit work list.
      · *The same-commit raise needed a rule the design missed.* A cue
        raised in the modifying commit cannot pin that commit; it pins the
        parent and the floor covers the cue's own birth commit. Found by
        writing the ninth cue, not by design.
      · *Coverage reaches backwards, and that is a feature with an edge.*
        A cue covers its subject at and before its pin, so a cue raised
        today for a thing with six un-walked edits since the baseline
        would, if answered, answer all six. Right for the retrospective's
        net (one verdict per accumulated subject); wrong if the answerer
        only looked at the latest edit. The closed-loop cue was left open
        for exactly this reason rather than answered narrowly.
      · *A pass raises its own tail.* Walking an inflection modifies its
        dependants — two guides and the review artifact here — and those
        modifications are themselves reasoned-from candidates, so the seal
        commit produced three more cues the next session would have listed
        (raised and answered in ebad3d5). Whether a `reconcile:` seal
        should cover its own dependant edits by construction is a design
        question with one sighting; a commit-prefix rule would be a bypass
        anyone could label, so not built.
      · *The receipt wants an `answered_by`.* Eight verdicts were recorded
        by an agent under delegated authority and say so in prose; a field
        the floor could read would make that attributable without reading
        the body. Candidate, not built — one sighting.
      · *Seen, 2026-09-13 — the loop closed the next morning.* The session
        opened with the seeded open cue and 27 unraised. The operator's
        answer was not to rule on 28 cues but to rule once on *who may*
        (`framework-agent-closes-settled-cues-2026-09-13`): the framework
        agent answers by citing the decision that already covers a change,
        or on settled reasoning. Every one of the 28 traced to one of four
        rulings already on the record, each sealed by its own session at the
        time; all 28 answered by citation in one commit, the digest's line
        to zero. The wallpaper risk resolved by *linking*, not by a
        mechanism — the operator's own formula. The count to watch now
        starts from zero. A dispatch run raising one: still not seen.
      · *The `answered_by` candidate is now half-built by `informed_by`:* a
        cue answered by citation names its authority mechanically; only the
        no-decision case (settled reasoning) still carries its authority in
        prose. One more sighting before a field.
      · *Seen, 2026-12-01 by citation — the dispatch half.* From 2026-11-06
        to 2026-11-23 the scheduled tick raised a cue and filed it on
        nearly every run in a pilot workspace — cue commits `3bd59fd`
        (11-06), `c719aed` (11-07) … `1753caa` (11-23) in that workspace's
        own repository, reported in the root clone's launch logs
        (`.git/mdllm-dispatch/2026-11-06T15-20-53.log` through
        `2026-11-23T07-30-03.log`, uncommitted, cited by filename). The
        runs proposed verdicts and left the cues open for the operator,
        as unattended runs must. Both halves of this phase are now seen;
        the box stays open for the decision it ends on (thing, computed
        view, or age finding), which is not this note's to make.

- [ ] **Phase 7 — The ask, where the change lands.** *Ruled 2026-10-05:
      `the-verdict-is-asked-where-the-change-lands-2026-10-05`.* Phase 6's
      wallpaper worry came true from the seat: the operator reads past the
      digest, and a question relayed there is not decided at the moment it
      needs to be — 172 and 146 unraised in two live domains on 1 October,
      none answered since August. So the question moves to the commit
      boundary and takes the harness's own choice dialog. A third lifecycle
      moment, `pre-commit` (delivery `gate`), bound in Claude Code to a
      PreToolUse hook on the shell tools; its one step, `mdllm cues .
      --staged`, refuses the commit while a definition surface changes with
      no cue on disk, and the refusal tells the agent to ask the operator
      through the native prompt — options, the agent's recommendation first,
      *file to the seat* last — then `cues --staged --raise`, record the
      verdict in the operator's words, commit again. Scope: definition
      surfaces, one ask per subject per day; fan-in data things stay with the
      digest and the retrospective. Unattended (`MDLLM_UNATTENDED` set by the
      tick): the same refusal says raise-and-file, never answer. Boxes:
      - [x] (a) floor — `cues --staged` and `--staged --raise`; a cue raised
            today covers the day's later edits to its subject. *Done
            2026-10-05.*
      - [x] (b) harness — the moment and the `gate` delivery; the Claude Code
            projection (PreToolUse, `Bash|PowerShell`); the runner's stdin
            prefilter so only a `git commit` pays for the scan; the deny
            envelope; goldens; doctor currency on every seat. *Done
            2026-10-05; the two pre-gate generations are recognised legacy
            forms (`legacy-two-moment-v1`, `-v2`) so a seat refreshes with a
            reviewed `adapter-install --refresh-legacy` instead of a refusal.*
      - [x] (c) this repository's settings refreshed; the tick marks its
            launches unattended. *Done 2026-10-05.*
      - [x] (d) specs — `change-reconciliation.md` gains *The Ask*;
            `orchestration.md`'s hook table; `dispatch-loop.md` step 6; the
            entry file's commit hook; kernel; CHANGELOG. *Done 2026-10-05;
            change-reconciliation 1.6, orchestration 1.25, the generated
            domain hook list, dispatch-loop step 6.*
      - [ ] (e) see — the first commit a seat makes with the gate live: did
            the dialog appear, did the pick land in the cue, what the shape
            got wrong. The floor cannot see the click; the transcript can.
            *First sighting, 2026-10-05, in the session that built it:* the
            refreshed hooks went live without a restart, and the next shell
            call that carried the words of a commit command (a `printf` of a
            test input, not a commit) was refused — carrier, runner, floor
            and envelope all fired, and the model read the four owed
            subjects and the instruction to ask. The operator was not at the
            keyboard, and the ruling of that morning covered the change, so
            the four were answered by citation and say so. Two things the
            sighting taught: the sh prefilter is a glob over the whole hook
            input, so any shell line mentioning `git` and `commit` pays for
            the floor (cheap, and the runner's regex then says no) — fine,
            noted; and the harness picked up the refreshed hook file at once,
            so a refresh is live in the same session. Still to see: the
            dialog itself, in a seat with the operator present.
            *Corrected the same day.* The operator read the build back and
            said it was the wrong half: it asked him first, every time, for
            a verdict only the walk can give — when his problem was that
            the walk never ran. The estate's record agreed (see
            `a-preserved-question-is-not-a-done-walk`). Ruled:
            `the-walk-runs-on-detection-the-ruling-is-the-residue-2026-10-05`.
      - [x] (f) the corrected shape — the refusal demands the walk's record:
            `cues --staged --raise` prefills the cue with the subject's
            declared and literal touchpoints as a checklist; the agent
            judges each (consistent / revised / ruling), revises at
            restatement level in the same commit, and asks the operator
            through the native prompt only for what it may not settle;
            unattended runs assimilate and file. Spec: *The Walk Runs On
            Detection* replaces *The Ask*; *The Driver Names The Inflection*
            becomes the driver naming the residue. *Done 2026-10-05
            (ae4e61d, 69dade0, 8c52a72); walked on itself: nine cues in the
            day, one residue question put through the prompt and answered
            in the room (narrow two insights in place).*
      - [ ] (g) Codex, after Claude Code proves it: verify whether Codex's
            hook contract has a pre-tool event that can deny; bind the
            `pre-commit` moment there if so, and in either case carry the walk
            list through its post-write channel. Never through git
            (`an-owed-act-is-not-a-false-fact`): the operator ruled a gate at
            every commit damaging to the person's experience.
            *2026-11-06:* Codex `PreToolUse` now carries the staged walk and
            the session-end close. The Windows carrier returned the denial
            and choice instructions on a staged definition change. Live
            Desktop prompt delivery and a post-write preview are still owed.
            *2026-12-01, annotated by citation:* built for Codex in
            `e4b639f` (2026-11-06); live Desktop prompt delivery is still
            owed, so the box stays unticked — partial.
      - [x] (h) The gate runs where the commit lands. *Found 2026-10-15 when
            the framework session committed in a nested workspace on the
            operator's instruction and met no gate: the step read the
            session's project repository, which was clean. Built 2026-10-16:
            `gate_root` resolves the command's directory (the hook's cwd,
            any `cd` before the commit, `git -C`) to its repository and runs
            the step there when it is another workspace with an entry file;
            a domain session in its own clone resolves to its own root and
            nothing changes; a repository with no entry file is left alone.
            The operator's one condition: single-workspace use is never
            compromised — pinned by test.*

## Done when

- [ ] A commit that changes a definition surface in a Claude Code seat
      waits for the operator's verdict, asked through the harness's own
      dialog, and lands carrying the cue.
- [x] A modification of a reasoned-from thing with no cue is named in the
      next session-start digest, and keeps being named until a cue covers it.
      *Live: 36 on first reading, 27 the next morning, tests pin the rule.*
- [x] An open cue is named in every session-start digest until answered, and
      an answered cue is silent until its subject moves again. *Live: the
      closed-loop cue held overnight and was answered the next session.*
- [x] The floor rejects an answered cue without a verdict and reason.
- [x] The full suite is green (839 passed, 3 skipped at a18600a), the kernel
      and generated blocks are current, and the change is reconciled on the
      record (5e48421, 589fcbf).
- [x] Phase 6 has at least one real observation recorded — five, and the
      loop's first closure. Phase 6 stays open for the dispatch-run sighting.

## Log

- 2026-12-03: Built: the `cue` type and its validation, `mdllm cues` with
  `--raise` and the digest line, and the commit gate that refuses a
  definition-surface change until its walk is on record — in Claude Code, in
  Codex's `PreToolUse` since `e4b639f`, and in the repository where the
  commit lands (Phases 0–5, 7 a–d, f, h). Closed on the operator's ruling
  (`drop-what-was-not-felt-2026-12-03`). Dropped as not felt: Phase 6's
  choice of form (the cue stays a thing, as used), 7(e)'s sighting of the
  dialog with the operator present, and 7(g)'s live Codex Desktop prompt
  delivery.
