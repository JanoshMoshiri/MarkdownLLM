---
id: cue-at-creation
type: plan
status: in-progress
version: 0.2
created: 2026-12-12
priority: high
tags: [change-reconciliation, cue, commit-gate, session-start, floor, simplification]
linked_things:
  - id: change-reconciliation-specification
    relation: extends
    notes: "Rewrites The Cue Persists, The Walk Where The Change Lands, Retrospective Reconciliation, the Enforcement table and The Nets: the gate becomes the only place a cue is created; the session-start listing of unraised changes is retired."
  - id: unattended-cue-carrier-2026-09-12
    relation: references
    notes: "Its listing half (the floor reads the commit stream and lists every uncovered change) is what this plan retires. The rest of that ruling stands: any session may raise, an unattended run files and never answers, the verdict is a receipt."
  - id: the-walk-runs-on-detection-the-ruling-is-the-residue-2026-10-05
    relation: implements
    notes: "The four bounds stay. Scope narrows from 'any authored change to a definition surface' to 'a claim moved or a thing closed'."
  - id: the-gate-is-git-the-harness-is-convenience-2026-12-02
    relation: references
    notes: "Why one point of creation is enough: the gate is git's, for every hand and every vendor's agent, and it fails closed."
  - id: archive-into-git
    relation: references
    notes: "The archive of 352 answered cues (940bf65) is what exposed the sweep: it read cover only from the tree, so walked changes came back as unraised. Under this plan the archive register needs no new fields."
  - id: consistency-is-maintained-at-change-not-by-sweeping
    relation: implements
    notes: "Taken literally: the change-time gate is the mechanism, and the backward listing goes."
  - id: cue-at-creation-2026-12-12
    relation: references
    notes: "The operator's rulings this plan builds: the sweep retired, the gate the single point a cue is made, no archive fields, no pointer (2026-12-12); workspaces block on the gate (2026-12-13, open question 1)."
  - id: change-safety-is-defense-in-depth
    relation: references
    notes: "The Nets list loses its fourth net (the computed listing). This plan says which misses fall through and to where."
---

# Cue At Creation

## In plain words

Today two things look for changes nobody checked. The **commit gate**
stops a commit that changes a spec-like file until the check is written
down. The **session-start sweep** reads back through git history and lists
every change it cannot match to a written check. The sweep only looks for
those written checks in the working folder. When 352 finished checks were
archived on 2026-12-10, it lost sight of them, and about 90 changes that
had already been checked came back as "not checked".

Janosh ruled on 2026-12-12: *"I don't want to fix a problem that is rooted
in the creation of a thing by adding in functionality to dispel it."* …
*"So it seems we have to retire the sweep."* The archive register must not
grow fields to work around it.

So this plan does four things:

1. **Retire the sweep.** Session start, `mdllm cues` and the board list
   only **open** cues: checks that were raised and not yet answered. A
   finished check needs nothing kept, so archiving it needs nothing either.
2. **Make the gate the only place a cue is created.** It asks in fewer
   cases than today. It asks when a spec-like file's text **loses or
   rewrites a line**. It also asks when **any thing is closed or withdrawn
   while live work still points at it**. Both rules come from the 352-cue
   evidence. Together they ask about 44% less often and keep every real
   catch except one, which had already been routed.
3. **Add no pointer.** The commit that changes the file and adds its cue
   already links the two in git. A trailer would duplicate that.
4. **Accept one known loss.** A change made around the gate is no longer
   listed later. That means `--no-verify`, a clone without hooks, or a
   workspace whose gate only reports. Session start already warns loudly
   about a clone without hooks. The report-only workspaces are the one
   real gap, and closing it is the operator's decision (open question 1).

## The evidence this rests on

The cue-intake investigation of 2026-12-12 read every answered cue at the
framework root (352) and sampled two workspaces. Its findings, briefly:

- Of today's 93 changes listed as "not checked", 90 were already checked.
  The archive took their cover out of the tree
  (`tools/markdownllm/touchpoints.py:432`, `for t in corpus.things`). The
  3 genuinely unchecked ones are `operator-seat-and-harness-native-onramp`,
  `run-eval-cycle-0-polar-baseline-2026-10` and `scaffold-declares-visibility`.
  All three are plans or runs, and none is a definition surface.
- 72% of answered cues were `not-inflection`. Most `inflection` verdicts
  record the author's own propagation in the same commit. Only about 4%
  (12 to 15 walks) found a dependant the change had not already fixed.
  Every one of those was a stale restatement: a path, a name, a shape, or
  a closed plan still listed as live.
- The real catches came from two kinds of edit. One is a **line removed or
  replaced** in a definition surface's body (standing-watch three times,
  the git-gate family of 2026-12-02, operator-guide 2026-09-22). The other
  is a **thing being closed while live work still lists it** (the plan
  closures `coherence-mechanism-build`, `floor-structure-residue` and
  `session-start-hardening` on 2026-12-07, and `cue-carrier` the same day).
- In a regulated workspace the unattended daily run has raised one open
  cue on its own intake plan every day since 2026-12-02 (9 open). That
  subject is a `plan` reached only through the fan-in path: it has 3 or
  more inbound edges and is not a definition surface. The noise comes from
  the sweep's scope, not from the gate.

## 1. What is removed

### Code — `tools/markdownllm/touchpoints.py`

| Lines (at 5233134) | What | Fate |
|---|---|---|
| :112–115 comment, `FAN_IN_THRESHOLD = 3` | the fan-in half of "reasoned-from" | removed |
| :118–125 `_inbound_counts` | fan-in counter | removed; `test_structural_reference_registry.py:18,70` re-pointed at `_inbound_ids` (:795), which counts the same `cue_only=True` edges |
| :288–305 (inside `cmd_candidates`) | the M-line "`x` is reasoned-from (definition surface / n inbound edges) — inflection?" | removed: the gate now speaks for modifications. A / D / R questions and the porch lines stay |
| :310–324 | the carrier comment ("two halves, one heading") | rewritten: one half, open cues |
| :326 `CUE_WINDOW_DAYS`, :329–354 `cue_baseline` / `_cue_baseline` | the sweep's window | moved to `archive.py` as the archived line's window only (see Session start below). No behaviour change for that line |
| :357–407 `_modifications_since` | the git-log walk | removed |
| :410–419 `_reasoned_from_reason` | the shared predicate | removed |
| :422–518 `cues_report` | the two-half report | replaced by `open_cues(corpus) -> list[dict]`, about 15 lines: the cue rows with `status: open` |
| :521–551 `_blob_pairs`, :554–569 `_covers` | coverage by commit position | removed (no other caller) |
| :572–610 `CUE_RAISED_BODY`, :612–640 `raise_cues` | `cues --raise` without `--staged` | removed. `CUE_STAGED_BODY` / `raise_staged_cues` (:933, :975) remain the only writer |
| :1235–1305 `cmd_cues` listing branch | "Unraised (n)", baseline line, `--since`, bare `--raise` | rewritten: lists open cues. `--staged`, `--staged --raise` and `--message` are unchanged |

### Code — elsewhere

- `tools/markdownllm/cli.py:745–795`: the `cues` help text loses
  "modified since the last retrospective that no cue covers" (:750). The
  `--raise` help (:767) says it works with `--staged` only. `--since`
  (:792) is removed.
- `tools/markdownllm/session.py:240–280` `_cue_lines`: the line becomes
  **"Reconciliation cues (n open): …"** and lists only open cues. There
  are no "modified-and-unraised" rows and no baseline date.
  `session.py:283–305` `_archive_lines` imports its window from `archive.py`.
- `tools/board/build.py:21, 62, 219–227, 274, 321, 327`: the "cue owed"
  card marker and its `owed` count go. The open-cue count stays and is
  read from `open_cues`.
- `tools/markdownllm/model.py:46`: the comment "computes what is unraised"
  is corrected.

### Tests

- `tools/tests/test_cues.py`: delete the tests that pin the sweep.
  - `:86` unraised listing, `:96` leaf raises nothing (listing form),
    `:103`, `:115`, `:132` (coverage by position), `:148`, `:159`, `:170`
    (`--since`).
  - `:294`, `:317`, `:325`, `:343` (bare `--raise`), `:561` (listing skips
    a disposition-only change).
- Rewrite `:251` `test_session_start_names_open_and_unraised_cues` as
  "session start names open cues only". The asserted text
  `"1 raised and unanswered, 1 modified-and-unraised"` (:265) goes. Keep
  `:272` (quiet when every cue is answered).
- Keep, unchanged: `:176`, `:191–246` (receipt shape, vocabulary, subject
  not counted toward fan-in, re-pointed at `_inbound_ids`), and every
  `--staged` / `--message` test from `:387` on, except where Phase 1 below
  changes what the gate asks.
- `tools/tests/test_commit_gate.py`, `test_git_gate_report_only.py` and
  `test_conformance_phase1_gate_everywhere.py` are unaffected: they pin
  the hook route and its modes, not the rule.

### Specs, kernel, prompts, docs (text only, Phase 4)

| Where | What changes |
|---|---|
| `change-reconciliation.md:80–90` | history kept. Add one paragraph dated 2026-12-12 on why the listing went |
| `:104–108` bound 1, Scope | data things with fan-in no longer "stay with the digest". They are asked only when they close under live work (rule 2) |
| `:127–204` *The Cue Persists* | the floor no longer computes what is missing. The cue persists from the gate, and open cues wait in the digest. Drop the `mdllm cues` walk paragraph (:158–166) and the "unraised backlog" wording (:174–176). Keep answering by citation |
| `:231–279` *The Walk, Where The Change Lands* | the gate's two rules (below) replace "a definition surface changed". Rewrite "What does not count" (:250–258): additions outside kernel blocks, frontmatter, generated blocks, dispositions. Rewrite "What it proves" (:273–279): a hookless clone is announced at session start and is no longer listed later |
| `:445–459` Retrospective Reconciliation | the work list is every open cue. The backward pass over off-gate commits remains the retrospective's judgement, with no computed list |
| `:476` Enforcement row "The cue question waits" | "open cue things, listed every session". No commit-stream walk, no bare `--raise` |
| `:512–515` The Nets, net 4 | becomes "the open cue waits". The misses it used to hold go to net 5 (retrospective judgement) or are accepted (section 4 below) |
| `:538–550` candidates paragraph | the M question now lives in the gate. The advisory asks A / D / R only |
| `orchestration.md:42` (kernel block → `kernel.md:95`) | "The cue leg asks … whether a staged definition surface has no staged cue" becomes the two rules |
| `orchestration.md:129` hook table, last column | "the walk is left to the digest and the retrospective" becomes "the walk is left to the retrospective; session start names a missing hook" |
| `orchestration.md:623–624` | "reconciliation cues still waiting for a human verdict" stays true. Check the wording only |
| `thing.md` kernel block (→ `kernel.md:28`) | "`subject` … not counted toward fan-in" becomes "not counted as a dependant" (fan-in is no longer a concept) |
| `session-memory.md:226–228` (the close's Raise step) | delete "Raise a cue for any reasoned-from modification … still unraised". The gate raises |
| `retrospective.md:131` scan 4 | its work list is "every cue still `open`". The "reasoned-from modification since the last retrospective that no cue covers" clause goes |
| `retrospective.md:94` | "raises cues for what it modified" becomes "files the cues the gate raised" |
| `AGENTS.md:101` | "reconciliation cues (open or unraised — …)" becomes "open reconciliation cues" |
| `AGENTS.md:126`, `:203`, `:281` | read and check only. They name cues, not the sweep |
| `templates/prompts/dispatch-loop.md:138–155` | "the pre-commit `candidates` leg tells you, and `mdllm cues` will keep telling every session after you" becomes "the gate tells you". The rest stands |
| `templates/prompts/session-end-continuity.md:28, 148–157` | drop "raise a cue for any reasoned-from thing this session modified that no cue covers". Keep answer / leave open |
| `templates/prompts/detect-conflicts.md:72–80` | "`mdllm cues` lists nothing unraised" becomes "no cue is open" |
| `docs/toolbox.md:111` (authored *when* line) | `cues`: "to see every open cue in full". The `--raise` clause narrows to `--staged`. The generated argparse block regenerates with `mdllm docs .` |
| `docs/estate-mechanics.md:118–121` | "`cues` keeps it unavoidable — a modified reasoned-from thing stays in every session-start digest" becomes "the gate makes it unavoidable at the commit; an open cue stays in every digest" |
| `docs/glossary.md:66–67` | read and check only; the rows are still true |
| `.claude/commands/orient.md:41`, `.github/prompts/orient.prompt.md:32`, `templates/commands/orient.md:41`, `templates/copilot-prompts/orient.prompt.md:32`, `templates/perplexity-bundle/SKILL.md.template:92` | read and check only. They name "reconciliation cues", which stay |

Things that describe the sweep historically keep their history. These are
`cue-carrier`, `closed-loop-operating-state`,
`framework-retrospective-2026-10`, `a-preserved-question-is-not-a-done-walk`,
`framework-agent-closes-settled-cues-2026-09-13`, the 2026-10-05 decisions
and `evidence/archive-into-git-evidence-2026-12-10.md`. They are records of
what was true; the walk at Phase 4 marks them `consistent` unless one
states the sweep as current practice.

## 2. What the gate changes to

The gate keeps everything it does today: the git `pre-commit` leg, the
harness's earlier refusal, failing closed, the git gate's report/block
mode, the rate bound (a cue created today or staged in the delta covers;
`touchpoints.py:858`), the prefilled checklist, and the unattended
raise-and-file. What changes is **when it asks**. `staged_report`
(`touchpoints.py:807–875`) owes a cue for a path in the delta when
**either** rule holds.

### Rule 1 — a claim moved: a definition surface loses or replaces a line

Scope: the eight `DEFINITION_SURFACE_TYPES` (`touchpoints.py:112`), state
`M` or `R` with content change. `_authored_change` (:681) is replaced by
`_claim_moved(before, after)`:

1. Read both sides as today: `HEAD:<rel>` against the staged blob (index
   view) or the worktree file (harness view).
2. Normalise CRLF. Split off the frontmatter. Collapse managed generated
   blocks with `_without_generated` (:666), which is unchanged.
3. Compare **body lines** with `difflib.SequenceMatcher(None, before,
   after, autojunk=False)` after `rstrip()` on each line and dropping
   blank lines.
4. Any `delete` or `replace` opcode means **owed**. A re-wrapped
   paragraph counts as replaced. That is deliberate: the evidence showed
   one word can carry a meaning change (`eval-cycle` 2026-11-13), and a
   reflow costs one walk.
5. An `insert` opcode means owed **only if** an inserted line falls inside
   a `<!-- kernel -->` … `<!-- /kernel -->` span of the after-text (reuse
   `kernel_gen.KERNEL_RE`, `kernel_gen.py:22`). An addition to the kernel
   is an operative rule for every session. Anywhere else, a pure addition
   (new section, dated note, log entry) does not ask.
6. Frontmatter does not count for rule 1, with one exception:
   `workflow-definition`, whose stages and transitions *are* its claims
   and live in frontmatter. For that type, frontmatter outside the
   disposition keys (`reckon.py:741–744`) goes through the same
   lose-or-replace comparison. A status change on any type is rule 2's.

`_walkable` (:673) stays for rule 2's no-op check and the close.
`reckon.without_disposition` is unchanged.

### Rule 2 — a thing closed: a referenced thing settles or withdraws under live work

Scope: **any** type except `cue` and `index`, state `M` or `R`.

1. Prior status from the HEAD scan. `cmd_candidates` already builds it
   with `scan(root, RepositoryView.commit(root))` (:199). The gate reuses
   that pattern once per commit, only when the delta has an `M` or `R`.
2. Owed if the thing was **live** at HEAD and is **not live** in the
   candidate. Live is `not is_terminal(schema, meta) or is_in_force(meta)`
   (`model.py:144`, `:212`), the definition `archive.live_referrers` uses
   (`archive.py:89–102`). A withdrawing status (`reckon.WITHDRAWING`,
   `reckon.py:745`) always counts as not live.
3. **And** at least one live thing in the candidate still points at it.
   That is either a structural reference (`archive.live_referrers(corpus)`
   on the staged corpus) or a live thing whose body names its id (the
   literal tier of `_dependants`, :705, filtered by the same liveness).
   Exclude the thing itself, cues, indexes, and anything closing in the
   same commit. If the author removed the last reference in the same
   commit, nothing is owed: the walk happened.
4. The checklist written by `--staged --raise` is exactly those live
   referrers. The cue body says "closed under live work: does each still
   read it as live?"

This replaces the old general fan-in path. It catches all four 2026-12-07
plan closures, because closures were written as a status change plus a
dated note. A bookkeeping filter would have dropped them.

### Rule 3 — an unattended run's own maintenance: not built, because it is subsumed

The investigation suggested exempting an unattended run's edits to the
thing it maintains. Recognising "the thing it maintains" would need a
declaration (a field, a list) that someone has to manage, which is
exactly what the ruling forbids. It is also unnecessary. The daily
self-cue in the regulated workspace is on a `plan` reached only through
fan-in, so with fan-in gone neither rule asks about its daily rewrite. An
unattended run that *does* rewrite a definition surface's claim, or
closes a referenced thing, is exactly what should still be filed. The
dispatcher tick's `MDLLM_UNATTENDED=1` (`tools/dispatch/tick.ps1:96`)
keeps its meaning: the gate tells the run to raise and file, never to
answer.

### What the gate still never asks

- **Additions (`A`).** As today (`_modifications_since` docstring,
  `touchpoints.py:358–366`).
- **Deletions (`D`).** `mdllm archive` removes only a finished thing no
  live thing references (`archive.py:117–160`). Any other deletion that
  is still referenced is a validate Error.
- **Generated-block-only and disposition-only changes.** As today.
- The `candidates` advisory keeps asking the A / D / R questions at the
  boundary. It is advisory and never blocking, and it is unchanged apart
  from losing its M line.

## 3. The 3-edge path

The gate never checked fan-in. Fan-in things never blocked
(`change-reconciliation.md:104–108`; `touchpoints.py:856`). Only the
sweep listed them: 39 of today's 93 and 91 of the 352 historical cues, of
which 9 were `inflection`.

- **Replaced by rule 2.** The real fan-in catches were all closures under
  live work, and rule 2 asks those for any type, with or without 3 edges.
- **Knowingly dropped.** A data thing with many inbound edges whose
  *content* is rewritten while it stays live: a register row changed, a
  plan's scope rewritten. The record shows these produced restatement
  findings only when the thing also closed. The one real post-hoc finding
  the narrowing drops (`closed-loop-operating-state` 2026-09-24) had
  already been routed to the next build. If such a thing matters enough
  to be reasoned from by content, it is a `decision` or a `specification`
  in waiting, and the framework's answer is to make it one, not to watch
  its edge count.

## 4. What is knowingly lost, and why it is acceptable

With the sweep gone, a change that never meets the gate is never listed
afterwards.

| Path around the gate | Today | After | Why acceptable, or what covers it |
|---|---|---|---|
| `git commit --no-verify` | listed by the sweep | not listed | The kernel forbids it (`kernel.md:66`). An agent may not use it; an operator who does has chosen to. The retrospective's backward pass remains for the operator's own hand. |
| Clone without hooks | listed | not listed | Session start already says so loudly on every run (`session.py:377–410`: "Mechanical validation is NOT enforced at the commit boundary … Run `mdllm install-hook .`"), and `doctor` FAILs (`doctor.py:141`). A missing hook is announced at the moment it matters, not reconstructed later. |
| Another vendor's harness | the git hook covers every hand since 2026-12-02 | unchanged | The gate is git's, not the harness's. |
| A workspace whose git gate is `report` (every workspace today; all 16 undeclared) | the hook prints a report-only line, the commit lands, and the sweep lists it later | the report-only line is the only trace | **The one real gap.** In attended Claude Code and Codex sessions the harness's earlier refusal is not governed by the git gate (`change-reconciliation.md:228–229`), so agent commits there are still stopped. What lands unwalked is the operator's own hand-commits and runs in harnesses without the adapter. See open question 1. |

### The pointer — decided: not built

The option was a commit-message trailer (`Walked: <cue-id>`) written or
accepted by the gate, possibly with a cheap backstop reading it.

**Decision: no trailer, and no backstop.** Reasons:

1. **It duplicates what git already holds.** The gate is satisfied when
   the cue is in the same commit as the change, or created the same day.
   The commit that changes the subject therefore *adds* the cue file, and
   `git show --stat <sha>` already names both. The archive register keeps
   the cue's id and path (`things/_archive.yaml`), so the link survives
   archiving without any new field. The sweep's bug was that it read
   cover from the working tree instead of from the commit. A trailer
   would fix a reader that is being retired.
2. **It needs a new hook leg to manage.** The `pre-commit` hook cannot
   write the message. A trailer means a `prepare-commit-msg` or
   `commit-msg` rewrite, its fail-closed path, and its tests. It also
   adds a second record of the same fact that can disagree with the
   first. That is new functionality to dispel a creation problem: the
   ruling's exact objection.
3. **A backstop that reads it is a sweep.** Any reader that walks commits
   looking for changes without a pointer is the retired mechanism under
   a new name, and it inherits the report-only gap without closing it.

**If a backstop is ever felt** (deploy-when-felt), it needs no pointer.
Cover is computable from git alone: the commit that changed the subject
added a cue file whose `subject` names it, or a cue with that subject was
added the same day. Nothing to store and nothing to manage. Recorded here
so nobody builds the trailer to get it.

## 5. Effects on workspaces

- **The change reaches every workspace at once, not at its next refresh.**
  Workspace hooks run the framework root's live tool
  (`touchpoints.py:1070–1075`, `MDLLM_ROUTE="../../tools/mdllm.py"`). The
  spec and prompt text arrives by `domain-refresh` as usual.
- **The regulated workspace's daily self-cue stops.** Its subject is a
  plan reached by fan-in, which no rule asks about. Its 9 open cues stay
  open and listed until answered. All 9 can be answered once, by citation
  of the ruling decision (Phase 0), in that workspace's own session. That
  is a step for that workspace's session, not this build.
- **Open cues elsewhere are unaffected.** Three workspaces hold 17 open
  cues between them today (9, 7 and 1). They stay listed until walked.
- **Fewer refusals in report-only workspaces.** Fewer report-only lines,
  about 44% fewer asks, and no "modified-and-unraised" lines at session
  start.
- **The board** loses its "cue owed" marker per repository and keeps the
  open-cue count.

## 6. Build plan

Tests first. Each phase is its own commit (or commits), and the gate
walks its own spec changes.

### Phase 0 — Record the ruling
- [x] Write the decision `cue-at-creation-2026-12-12` (`type: decision`,
      `status: made`) with Janosh's words above. It `references`
      `unattended-cue-carrier-2026-09-12` (the listing half retired, the
      rest standing) and `informs` this plan. Committing it is its own
      walk.

### Phase 1 — Tests (red)
- [x] Rule 1:
  - [x] A body line replaced in a `specification` is owed.
  - [x] A body line deleted is owed.
  - [x] A pure addition outside a kernel block is not owed.
  - [x] An addition inside a `<!-- kernel -->` span is owed.
  - [x] A one-word replacement is owed.
  - [x] A re-wrapped paragraph is owed.
  - [x] A frontmatter-only change to an `insight` (link note,
        `verified`) is not owed.
  - [x] A `workflow-definition` stage removed from frontmatter is owed.
  - [x] Keep `:504` generated-block-only and `:541` disposition-only.
- [x] Rule 2:
  - [x] A `plan` moving `in-progress → completed` while a live plan
        `references` it is owed, and the checklist names that plan.
  - [x] The same with the live referrer naming it only in its body is
        owed.
  - [x] The same with no live referrer is not owed.
  - [x] The same with the referrer's link removed in the same commit is
        not owed.
  - [x] A `decision` `made → superseded` under a live citer is owed.
  - [x] An `insight` `active → dismissed` under a live referrer is owed.
  - [x] A thing referenced only by finished things is not owed.
- [x] `:399` becomes "a fan-in data thing whose content changes is not
      asked; the same thing closing under live work is".
- [x] Unattended (`MDLLM_UNATTENDED=1`): rule 2 still owes, and the text
      says raise and file (`:471` pattern).
- [x] Session start lists only open cues. The digest has no
      "modified-and-unraised", and `mdllm cues .` has no "Unraised"
      section, no `--since` and no bare `--raise` (argparse rejects it).
- [x] Delete the sweep tests listed in section 1.
- [x] Replay check (an acceptance script under `evidence/`, not a unit
      test). For every answered cue at the root, live plus the 352
      archived and read with `git show <archived_from>:<path>`, take the
      commit that added the cue file and its parent. Apply rules 1 and 2
      to the cue's subject across that pair, and report kept, dropped,
      and the named catches. *Landed as `evidence/cue-at-creation-replay.py`;
      it imports the gate's rule functions, so it runs from Phase 2 on.*
- [x] *Added at build (the 2026-12-13 ruling):* the git-gate suites pin
      `block` as the undeclared default in a workspace, and `report` only
      where a workspace declares it (`test_git_gate_report_only.py`,
      `test_docs_commit_legs.py`).

### Phase 2 — The gate's two rules
- [x] `_claim_moved` replaces `_authored_change` in `staged_report`.
- [x] Rule 2 in `staged_report`: one HEAD scan when needed,
      `live_referrers` plus the live literal tier, and the closing-status
      test.
- [x] `staged_text` and `CUE_STAGED_BODY` name which rule asked ("a line
      lost or replaced" / "closed under live work"), so the walker knows
      what to read for.
- [x] Phase 1's gate tests pass, and the existing `--staged` /
      `--message` / report-only suites stay green.
- [x] *Settled at build:* the plan's liveness (`not is_terminal or
      is_in_force`) would have made a `stable` specification and a
      `promoted` insight count as closed, so rule 2 would have asked of
      every spec reaching `stable` and every promotion the reckoning makes —
      and `test_cues.py`'s disposition test (`:541`, kept by this plan)
      promotes an insight under live referrers and must owe nothing.
      `is_live` therefore also counts the settled state of an operative type
      (`archive.OPERATIVE_TYPES`: in force by type) and a `promoted` insight
      (its claim carries on in `promoted_to`) as live. A withdrawing status
      is never live. The body-name tier of rule 2 matches the id as a whole
      word, so `cue-carrier` is not found inside
      `unattended-cue-carrier-2026-09-12`.
- [x] *Settled at build:* the `pre-commit` leg's refusal line says "a
      claim moved or a thing closed with no cue on record" (was "a
      definition surface changes …"); the generated commit-legs block in
      `docs/toolbox.md` follows.

### Phase 3 — Retire the sweep
- [x] Remove the code in section 1. Add `open_cues`. Move the window
      helper to `archive.py` for `_archive_lines` alone.
- [x] Rewrite `_cue_lines`, `cmd_cues`, the `cli.py` help and arguments,
      and `board/build.py`.
- [x] Drop the M line from `cmd_candidates`.
- [x] The full suite is green, and `mdllm validate .` has 0 Errors.
      *(The full suite runs once at the end, Phase 5; the touched suites
      ran green here.)*
- [x] *The 2026-12-13 ruling, applied:* `GIT_GATE_DEFAULT_ELSEWHERE` is
      `block`; `git_gate_mode`'s docstring, the `cues` help and the
      generated commit-legs block say so. A workspace may still declare
      `report`.

### Phase 4 — Specs, kernel, prompts, docs
- [x] Apply the table in section 1, then version-bump
      `change-reconciliation.md` (a draft spec: minor) and the others as
      touched.
- [x] `mdllm kernel` (orchestration and thing kernel blocks changed),
      then `mdllm domain-kernel .` and `mdllm docs .`.
- [x] `mdllm coherence` is clean.
- [x] Walk the prose residue: `docs/framework-map.md`, and the
      descriptions in the AGENTS.md routing table and spec catalog.
- [x] *Found at the walk:* the generated git-gate sentence in
      `docs/toolbox.md` read "the framework root uses `block` and every
      other repository uses `block`" once the defaults matched; the
      generator now writes one sentence when they are equal. Four records
      stated the retired behaviour as current and gained a dated note
      (insert-only, so the gate owes nothing for them):
      `unattended-cue-carrier-2026-09-12`,
      `the-walk-runs-on-detection-the-ruling-is-the-residue-2026-10-05`,
      `the-gate-is-git-the-harness-is-convenience-2026-12-02`,
      `inflection-candidates-are-computable`. The projected copies of the
      end-session and retrospective commands (`.claude/commands/`,
      `.github/prompts/`) moved with their templates. The gate raised nine
      cues for this commit; each was walked and answered in it.

### Phase 5 — Landing
- [x] Walk once by hand the three changes the sweep found genuinely
      unchecked (`operator-seat-and-harness-native-onramp`,
      `run-eval-cycle-0-polar-baseline-2026-10`,
      `scaffold-declares-visibility`). Settle each with a commit, or note
      it in this plan as let go.
      *Walked 2026-12-13, all consistent, nothing to revise:*
      - `operator-seat-and-harness-native-onramp` (5e84b4e, the 2026-12-08
        rename of the first hour to `docs/quick-setup.md`): its declared
        dependant `first-hour-guide` was rewritten in the same commit;
        `response-depth-control` (cancelled) and
        `feels-automatic-is-persistence-of-the-question` (dismissed) are
        closed; `evidence-and-eval-backlog` does not restate the guide.
      - `scaffold-declares-visibility` (same commit, the docs-walk line now
        names `quick-setup.md`): `public-docs-face-build` names
        `first-hour.md` only inside a dated account of an earlier build, and
        `scaffold-carries-the-universal-workflow` is completed and folded
        into it; both hold as history.
      - `run-eval-cycle-0-polar-baseline-2026-10` (bc8b98c, the reflection
        written): its two informing decisions record dated amendments, and
        `evidence-and-eval-backlog` cites the run at its version 1.2. None
        states the reflection as owed.
- [x] Run the replay script and record its numbers here.
      *`evidence/cue-at-creation-replay.py`, run 2026-12-13 at 5d7c9f4:*
      354 answered cues (352 archived, 2 live); 352 classifiable (208 by the
      gate-era pair, the commit that added the cue and its parent; 144 by
      the `raised_at` pair), 2 not. **Kept 188 of 352 (53%)**: rule 1 158,
      rule 2 30; dropped 164. Of the 101 `inflection` verdicts, 85 are kept.
      Every known catch is kept by the expected rule: standing-watch
      2026-09-26, 2026-10-15 and 2026-12-05 and operator-guide 2026-09-22
      (rule 1); the 2026-12-07 closures of `coherence-mechanism-build`,
      `floor-structure-residue`, `session-start-hardening` and `cue-carrier`
      (rule 2). Of the 2026-12-02 git-gate family, the seven spec cues are
      kept by rule 1; the eighth, on the decision
      `the-gate-is-git-the-harness-is-convenience-2026-12-02`, is dropped:
      that commit (4d8da05) only *added* a dated correction to the decision
      body, which rule 1 does not owe by design, and its five revised
      dependants were the author's own propagation in the same commit, where
      the sibling spec cues were kept. `closed-loop-operating-state`
      2026-09-24 is dropped, as expected.
      *Against the expected volume:* the plan expected about 170 of 306
      (56%). The replay classifies all 352 because it pairs each cue with
      the commit that added it where the subject changed there, which the
      investigation's 306 did not; the kept share, 53% against 56%, is
      within reading distance, so this is not a finding that changes the
      rules. The 16 dropped `inflection` verdicts are listed in the replay's
      output; the 2026-12-02 decision above is the only one among them
      the investigation named as a catch, apart from the expected drop.
- [x] Apply the operator's answer to open question 1.
      *Applied in Phase 3 (`GIT_GATE_DEFAULT_ELSEWHERE = "block"`) and
      Phase 4 (the specs, the toolbox's generated sentence, the
      `precommit.py` docstring).* Acceptance 5 holds: `git diff 94994f3 --
      things/_archive.yaml` is empty. `mdllm validate .` has 0 Errors and
      0 Warnings. Session start at the root lists two open cues
      (`cue-peer-loops-2026-12-07`, `cue-substrate-native-a2a-2026-12-07`)
      and no baseline.
- [ ] Release and CHANGELOG: Janosh's act.

## 7. Acceptance checks

1. **Session start at the root shows only open cues.** Today that is
   `cue-peer-loops-2026-12-07` and `cue-substrate-native-a2a-2026-12-07`.
   There is no "modified-and-unraised" and no baseline date in the line.
2. **Archiving answered cues changes nothing at session start.** In a
   fixture, archive every answered cue, and the digest's cue line is
   byte-identical before and after.
3. **The replay keeps the known real catches**:
   - standing-watch 2026-09-26, 2026-10-15 and 2026-12-05 (rule 1);
   - operator-guide 2026-09-22 (rule 1);
   - the 2026-12-02 git-gate family (rule 1);
   - the 2026-12-07 closures of `coherence-mechanism-build`,
     `floor-structure-residue`, `session-start-hardening` and
     `cue-carrier` (rule 2).

   The only known catch it drops is `closed-loop-operating-state`
   2026-09-24. Expected volume is about 170 of 306 classifiable cues kept
   (about 44% fewer). A materially different number is a finding to
   explain before landing, not a threshold to tune.
4. **The daily self-cue does not recur.** A fixture shaped like the
   regulated workspace's intake plan (a fan-in plan rewritten by an
   unattended commit) owes nothing.
5. **Nothing was added to `things/_archive.yaml`.** Its row shape is
   unchanged, as the ruling requires.
6. **The gate still fails closed** in every case the existing suites pin.

## 8. Open questions for the operator

**Ruled 2026-12-13 (question 1):** *"Definitely blocking now. I think it's
the only way that makes sense."* The undeclared git gate is `block` in every
repository; a workspace may still declare `options: {git_gate: report}`.
Recorded in `cue-at-creation-2026-12-12` and applied in Phase 3.

1. **Should workspaces block on the gate once this lands?** Today every
   workspace only *reports* a missing walk and lets the commit through.
   Until now the sweep caught those later; after this plan, nothing
   does. The report-only phase was meant to count the would-be refusals
   and tune them before blocking, and this narrowing *is* that tuning.
   My recommendation: make `block` the default for every repository in
   the same release. A workspace that needs to can still declare
   `report`. The other choice is to keep `report` and accept that a
   hand-made commit in a workspace that skips its walk leaves no trace
   after the commit line.
