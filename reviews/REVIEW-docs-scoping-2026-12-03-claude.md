---
id: review-docs-scoping-2026-12-03-claude
type: artifact
status: evolving
authorship: model-session
version: 1.0
created: 2026-12-03
origin: synthesised
exposed: false
tags: [review, documentation, derivation, drift, readme, glossary, operator-guide, framework-map, model-authored]
informed_by:
  - id: public-docs-face-build
    commit: e4ceeca676772770c429da2052256e2f7100b0e6
linked_things:
  - id: public-docs-face-build
    relation: informs
    notes: "Asked by the operator on 2026-12-03. Every statement in the human-facing docs is marked generate / check / keep-written, with what is wrong today. Its seven proposed phases become the plan's continuation."
---

# Docs Scoping — What The Tool Can Generate, Check, Or Leave Written (2026-12-03)

*Read-only scoping by a model session at commit `e4ceeca`. Nothing was
changed while it was written. Recorded so the docs plan's phases rest on a
committed source, not on a scratch file.*

**Read pinned to** `e4ceeca676772770c429da2052256e2f7100b0e6` (framework 3.51.0).
**Scope:** README.md, CONTRIBUTING.md, every file under `docs/`, and the
*descriptions* in AGENTS.md's spec catalog and Tier-2 routing table. The
specs themselves were not audited. Nothing under `domain/` was opened.
**Nothing in the repository was changed.** Read-only commands only
(`docs --check`, `coherence`, `touchpoints`, `boundary --audit-terms`,
`--help`, `git show`/`log`); the throwaway check scripts live in this
scratchpad folder.

Words used below, once each:

- **floor** — the checks `mdllm` runs at every commit (the git hooks).
- **managed block** — a section between `<!-- generated:NAME -->` markers
  that `mdllm docs` rewrites; the commit is refused if it has drifted.
- **walk** — reading every record that depends on a changed one, and
  recording whether each still holds.
- **generate / check / keep written** — as in the brief: derive it from an
  authority the tool already reads; leave it hand-written but have the tool
  catch disagreement; or leave it as judgement no authority owns.

---

## 0. What is already generated or checked today (don't rebuild)

`mdllm docs --check` passes at the pin ("3 block(s), 44 subcommands");
`mdllm coherence` reports only Info.

| Surface | Today | Where |
|---|---|---|
| Operator guide toolbox table | **Generated** from argparse (name, usage, one-line help) | `docs_blocks.py` `toolbox` |
| Operator guide "When you'd type each one" lines | **Checked** both ways: one line per subcommand, no ghosts | `_toolbox_findings` |
| Framework map edge list | **Generated** from spec frontmatter | `spec-edges` block |
| Framework map View 2 | **Checked**: every root/`docs/` spec has a node; a `(status)` tag matches frontmatter | `_view2_findings` |
| Framework map View 3 | **Checked**: `cli` subgraph nodes = subcommands | `_view3_findings` |
| Framework map "N mechanical subcommands" | **Checked** (Warning; first match only) | `coherence.py:834-846` |
| README install block | **Generated** from the newest `release:` commit + installer hashes | `install` block |
| AGENTS.md "Thing Types" | **Generated** | `types` block |
| AGENTS.md catalog `(type, status)` pairs | **Checked** against frontmatter; listed file must exist | `_catalog_annotation_findings` |
| AGENTS.md Tier-2 routing | **Checked** one way: every Tier-2 spec in `TIERS` has a row; routed files exist | `_tier2_routing_findings` |
| README, CONTRIBUTING, CLAUDE.md, non-spec `docs/*.md` | **Dated** (Info): last touched ≥ 2 minor versions ago | `_perimeter_currency_findings` |
| Root CLAUDE.md wrapper wording | **Tested** (pytest, not the floor) against both installers | `test_scaffold_harness_selection.py` |

**Not checked by anything today:** relative links and anchors in README,
CONTRIBUTING and `docs/`; command and flag names in prose; the glossary's
"Defined in" column; Views 1, 4 and 5 of the map; all four estate-mechanics
diagrams; every diagram's `accDescr` text; the README compatibility table;
status words that name a plan; restated constants (hours, quotas, caps);
`docs/calculation-reference.md` (no frontmatter, so it is outside the floor,
the map and the catalog).

**A constraint found while scoping.** A wording check is not on offer: the
retired-vocabulary check was built (v3.17.2) and reverted (v3.17.3) because
it could only stay quiet with a hand-kept allow list
(`mechanical-coherence-checks-backlog`, the "Retired-vocabulary reappearance
check" entry). Outward "domain" → "workspace" is the same class, so the
wording rulings stay a hand pass below. Every check proposed in Part 3 is
keyed to one source the tool already reads and needs no allow list. New
checks are owned by `mechanical-coherence-checks-backlog`, so each one still
goes through that backlog's gate.

---

## 1. Wrong today

Severity: **N** = would mislead a newcomer · **A** = would mislead an agent ·
**C** = cosmetic.

1. **The commit gate is described as refusing everywhere.**
   README.md:181-183 and :218-221; docs/limitations.md:65-66 and :82-88;
   docs/glossary.md:60 (walk gate row); docs/index.html:15.
   *Says:* a change to something other records rely on is refused until its
   walk is recorded.
   *True since 4d8da05 (2026-12-03, yesterday):* git's hooks refuse only at
   the framework root, or in a workspace that declares
   `options: {git_gate: block}`. Every other workspace gets a
   `mdllm (report-only):` line and the commit lands. Claude Code's and
   Codex's harness gate still refuses earlier.
   *Authority:* `mdllm cues --help` and `mdllm precommit --help` (both in the
   generated table, operator-guide.md:235 and :250); `git_gate_mode` in
   `tools/markdownllm/touchpoints.py`; commit 4d8da05.
   *Why it was missed:* that commit's walk updated operator-guide and
   estate-mechanics, because they link the changed specs. The glossary and
   limitations declare no edge to `change-reconciliation.md` (confirmed:
   `mdllm touchpoints change-reconciliation-specification .` lists
   estate-mechanics and no other guide). README and index.html are outside
   the floor, so no walk can ever reach them. **N.**

2. **The adapter list names three adapters; five are registered.**
   docs/framework-map.md:463-485, :498-511, :532-535 (View 4 and its notes);
   docs/operator-guide.md:327-343 ("Harness adapters").
   *Says:* the registry is Claude Code and Codex (project-bound) plus Cowork,
   "the run-time-bound adapter".
   *True:* the registry holds claude-code, codex, cowork, openclaw and
   perplexity. OpenClaw and Perplexity are both run-time-bound.
   *Authority:* `_REGISTRY` in `tools/markdownllm/adapters/__init__.py`;
   `adapters/openclaw.py:3`, `adapters/perplexity.py:3`;
   `mdllm adapter-install --help` choices. **A.**

3. **View 2 says every extension spec extends thing.md.**
   docs/framework-map.md:165 (band label "each extends thing.md"), :202
   (`ext -->|extends| THING`), :209-213 (the note), :144-148 (accDescr).
   *True:* `universal-workflow.md` declares only `implements → workflow-state.md`;
   `operating-model.md` declares `extends → universal-workflow.md,
   workflow-state.md`. Neither extends thing.md, so the page's own
   "navigation rule" (start at thing.md, follow one extends edge) cannot
   reach them.
   *Authority:* their frontmatter, already printed by the generated edge
   list on the same page (:250, :262). **A.**

4. **Estate-mechanics diagram 1 draws the wrong pre-commit floor.**
   docs/estate-mechanics.md:80-98.
   *Says:* the blocking floor is validate then coherence; the cue sits in
   "Advisories — never blocking"; commit-msg is the disclosure boundary only.
   *True:* pre-commit runs five legs — boundary, validate, coherence, the cue
   gate (blocks at the root and under `block`), and candidates (never
   blocks). Commit-msg also asks the session-end close. The page's own prose
   at :104-108 is right; the drawing was not updated.
   *Authority:* `_LEGS` in `tools/markdownllm/precommit.py:48-74`;
   `mdllm precommit --help`; the `install-hook` line, operator-guide.md:302. **A.**

5. **The glossary's "seat" row merges two different things.**
   docs/glossary.md:94.
   *Says:* a seat is who sits in a clone "plus an advisory claim with a lease
   when two agents contend", defined in `coordination-claim.md`.
   *True:* a seat is the declared actor of a clone (`mdllm seat`). The lease
   is coordination-claim's `held_by`/`held_until`, a separate mechanism;
   `coordination-claim.md` never uses the word "seat", and
   standing-watch.md:372 notes a ticket carries no `held_by`.
   *Authority:* `mdllm seat --help`; coordination-claim.md; standing-watch.md:372. **A.**

6. **The glossary says "substrate" is defined in README.md.**
   docs/glossary.md:51.
   *True:* README.md has not used the word since the 2026-10-21 rewrite
   (4dab5f7). The row was written one commit earlier (43aaca0), when the
   README used it three times. The page that defines it is
   docs/estate-mechanics.md:159 ("The substrate — the framework itself").
   A one-day drift. **N.**

7. **View 3's accessible description omits 7 of 44 subcommands.**
   docs/framework-map.md:279-299. It sorts subcommands into "enforcing" and
   "generating" and leaves out runtime-probe, watch, cloud, reckon,
   workflows, seat and ticket. *Authority:* `mdllm --help`. **C**
   (screen-reader text; the drawing itself is complete and gated).

8. **The operator guide dates itself to v3.4.** docs/operator-guide.md:37
   (title "Working In A Domain Since v3") and :44 ("covers what changed
   between v2.9 and v3.4"); AGENTS.md:138 ("what the v3 experience is") and
   :213 ("since v3"). *True:* the framework is 3.51.0 and the guide covers
   seats, tickets, the reckoning and vault-map. *Authority:* `.markdownllm`
   `version: 3.51.0`. **N** (low).

9. **The `coherence` line says this guide's blocks are checked everywhere.**
   docs/operator-guide.md:289 ("Corpus-general (…managed blocks — including
   this guide's…)"). *True:* the docs blocks are checked only at a framework
   root. *Authority:* `coherence.py:723-739` (`docs_block_findings` sits
   inside the `.markdownllm` branch). **A** (low).

10. **First hour lists three of six harness names.** docs/first-hour.md:118-120
    says `--harness` takes claude, codex, cowork, all or none. *True:* it also
    takes claude-code, openclaw and perplexity. *Authority:*
    `mdllm scaffold --help`. **C.**

11. **First hour credits only Claude Code with the gate.**
    docs/first-hour.md:163-164 "(Claude Code does)". *True:* Codex projects the
    same gate since e4b639f (2026-11-06), and git's hooks ask it for every
    hand since bce490b. *Authority:* operator-guide.md:360-361;
    `mdllm cues --help`. **C.**

12. **The README compatibility table is short a row.** README.md:165-173 has no
    Perplexity row, though Perplexity is a registered adapter. The Cowork row
    says "live verification open" where its plan is `paused`. *Authority:*
    adapter registry; `things/plans/cowork-adapter.md` `status: paused`. **N**
    (low). The plan gives this table to the vendor plan's Phase 7. That plan
    is `completed` (2026-09-18), so the deferred question ("should this table
    ever be hand-written again?") is now due.

13. **"Five specifications", four named.** docs/estate-mechanics.md:44-47
    names git-workflow, change-reconciliation, retrospective, orchestration and
    one decision. **C.**

14. **Two record counts on one page.** docs/limitations.md:46 says "roughly 560
    records", :55 says "about 555" (scalability-guide.md:203 says 555). **C.**

15. **Retired role words.** docs/estate-mechanics.md:109 "the driver rules",
    :33 and :231 "the human" as the role; docs/limitations.md:61-62, :85, :87;
    AGENTS.md:201 "the driver ruling". *Authority:*
    `documentation-rulings-2026-10-20`, decision 4 ("operator"; driver, human
    and expert retire as role names). **C.**

16. **Outward "domain" and "estate".** Counted outside code, frontmatter and
    generated blocks: operator-guide 50 "domain" / 12 "estate";
    estate-mechanics 14 / 5 (its H1 is still "Estate Mechanics", though the
    site nav already says "Several Workspaces"); CONTRIBUTING 10; framework-map
    10; calculation-reference 4. README, first-hour, limitations and glossary
    are clean. *Authority:* `documentation-rulings-2026-10-20`, decision 3. **N**
    (it is the vocabulary wall the first non-author operator hit).

17. **The map says it is derived and hand-drawn.** docs/framework-map.md:31-32
    "five views … each derived from the repo itself" against :601 "This map is
    hand-drawn". **C.**

18. **Toolbox when-lines out of order, and one line swallowed.**
    docs/operator-guide.md:284 (`cloud` after `bundle`), :314-321 (`reckon`,
    `workflows`, `touchpoints`, `ticket` out of place); :323 "Requires Python
    3.10+…" has no blank line before it, so the Pages build renders it inside
    the `worklog` bullet. **C.**

### Where the 2026-10-20 rulings were not carried out

- **Ruling 3 (workspace outward):** done in README, first-hour, limitations,
  glossary. Not done in operator-guide, estate-mechanics, CONTRIBUTING,
  framework-map, calculation-reference (item 16).
- **Ruling 4 (operator):** not done in estate-mechanics, limitations, or the
  AGENTS.md catalog line for change-reconciliation (item 15).
- **Ruling 1, package 5 (README to about 150 lines):** partly. 435 → 241
  lines; 205 without the generated install block.
- **Ruling 1, package 9 (outward floor mechanised):** only the install pin
  was built (b7df283, "packages 2 and 9"). The audit's "status lines and
  counts derived or gated" were not.
- **Ruling 2 (install pin generated):** done, and in sync at 3.51.0.
- **Audit target "docs/plans/ moves to things/":** not done. Both files are
  still there; the site excludes them, the public repository does not.

---

## 2. Per doc

Counts are per block: a paragraph, a list, a table, a code block or a
diagram making one claim. Headings are not counted. "(n exist)" means n of
them are already generated or checked today.

**README.md** — 30 blocks: **generate 2 (1 exist) · check 6 · keep 22.**
Generate: the install block (exists) and the compatibility table's row set
(from the adapter registry; the status words come from plan status and the
evidence links stay written). Check: the prerequisites line (Python 3.10,
from install.sh), the installer paragraph (PyYAML 6.0.3), the launcher
paths, the read-next links, the slash-command names in the session example,
the layout tree against scaffold's birth paths. Keep: the lead, who it is
for, the session and record examples, the claims, the FAQ. Wrong today:
items 1, 12. **Biggest win:** stop restating the gate. Link to one source
(Phase 1); the README is outside the floor, so no walk can ever correct it.

**CONTRIBUTING.md** — 18 blocks: **generate 0 · check 3 · keep 15.** The
three checked blocks are the lists that name commands, flags and paths
(floor steps, canonical sources, setting up a workspace). Every one is
correct today. Wrong today: item 16 (10 × "domain"). **Biggest win:** the
command/flag and link checks (Phase 3) guard its eight instructions for free.

**docs/first-hour.md** — 27 blocks: **generate 0 · check 8 · keep 19.**
Nearly every block a newcomer acts on names a command, a path, a flag or a
glossary anchor: the doctor verdict "FLOOR ACTIVE", the launchers, the
example record path, the scaffold usage, the validate demonstration, the
close's numbers, the autopush default, `.boundary-terms`. All correct today
except items 10 and 11. **Biggest win:** delete the inline harness list and
point to the generated `scaffold` usage. Delete beats derive.

**docs/operator-guide.md** — 55 blocks: **generate 10 (1 exist) · check 7
(1 exist) · keep 38.** Generated: the toolbox (exists). Generate next: the
nine-block "Harness adapters" narrative, which should become one block built
from the registry. Checked: the when-lines (exist); the "no longer carry"
table's command names; the hook-cap paragraph (:95-98, numbers true today:
the cap is 10,000 and kernel.md is 22,932 bytes); the requirements line; and
three status paragraphs (Explorer, onramp, Desktop), which should read
status from the records. Keep: the eight scenarios, the membrane, the
machine axis, "what is still yours", the probe ladder. Wrong today: items 2,
8, 9, 16, 18. At 54 KB it is now the largest page on the site; the plan
recorded 25 KB as the largest when it was written. **Biggest win:** generate
the adapter section. It is the largest hand-kept capability narrative left,
and it is wrong today.

**docs/estate-mechanics.md** — 21 blocks: **generate 0 · check 2 · keep 19.**
Check: diagram 1 against `_LEGS`, and the "Commit" row of the boundary table
against the same legs. The 60-day and 30-day cadence figures are restated
from retrospective.md, which is prose too, so they stay written. Wrong today:
items 4, 13, 15, 16, plus dated framing ("after v3.26.0", "observed live on
2026-08-17", "v3.24–v3.26"). **Biggest win:** check diagram 1 against
`_LEGS`. It is the one drawing an agent would act on.

**docs/framework-map.md** — 28 blocks: **generate 1 (1 exist) · check 5 (3
exist) · keep 22.** Generated: the edge list. Checked today: View 1's count,
View 2's nodes and tags, View 3's nodes. Add: View 2's drawn edges against
frontmatter, View 3's accDescr against the subcommand list, and View 4's
nodes against the adapter registry. Wrong today: items 2, 3, 7, 17. **Biggest
win:** check that View 2's drawn edges exist in frontmatter. It fixes item 3,
and the rule that makes it fail is one the map already states ("If the map
and the frontmatter disagree, the frontmatter wins").

**docs/glossary.md** — 47 rows and 3 paragraphs: **generate 0 · check 47
cells (one check over the "Defined in" column) · keep 50** (every plain-name
and prior-art cell, plus the paragraphs). The anchors are sound today, and
first-hour's six links to them resolve. Wrong today: items 1, 5, 6.
**Biggest win:** a check that each row's "Defined in" file exists and uses
the word. It fails today on exactly the two wrong rows.

**docs/limitations.md** — 10 blocks: **generate 0 · check 1 · keep 9.** The
competitor facts are dated on purpose and belong to the evidence plan. The
one checkable figure is the cue precision (":161-163, 173 cues, 78%"), which
`estate-check --health` now computes. Wrong today: items 1, 14, 15. **Biggest
win:** replace the gate's mechanics in "Why not CLAUDE.md" with a link, and
declare an edge to change-reconciliation so the next gate change walks it.

**docs/calculation-reference.md** — 30 blocks: **generate 0 · check 7 · keep
23.** Check: the function table against `calc.FUNCTIONS` (it matches today:
sum, count, avg, min, max, abs, round); the operator line against `_BINOPS`
(matches: + - * /); four command examples; the strict-mode paragraph.
Nothing is wrong today. But it has no frontmatter, so it sits outside
validate, View 2 and the catalog, and it was last walked at 3.33.0.
**Biggest win:** give it frontmatter. It then joins the floor, the map check
and the catalog check with no new code.

**docs/index.html** (the site front door) — 3 paragraphs, all keep. One is
wrong today (item 1, ":15 … cannot land until").

**docs/plans/** (2 files, off the site) — the audit said move them out of
`docs/`. One is an archived history with no frontmatter. The other is a
`type: specification` draft that View 3 routes three subcommands to, yet
it sits outside the catalog, `TIERS` and View 2. See Part 4.

**AGENTS.md catalog (33 bullets) and Tier-2 routing (26 rows)** — **generate
0 · check 59 cells (all exist: annotations and routed files) · keep 59
descriptions.** One check is missing: that every `.markdownllm` spec and
every `docs/` guide has a catalog bullet. All do today, so it would be a
guard. Wrong today: items 8 and 15 (":138, :201, :213"). :215 carries a
history parenthetical ("born frontmatter-less…") that belongs in the record.

---

## 3. Proposed order of work

Seven phases of about one session each. Phases 1–3 remove every item marked
**A** or **N** except the wording (item 16). Phases 4–6 are wording and
shape. Phase 7 is a decision, not a build. Each check named here goes in
the docs leg (`docs_blocks.docs_block_findings`), so `mdllm docs --check`
and the pre-commit coherence leg share it. Each is keyed to one source and
needs no allow list.

### Phase 1 — The gate, told once (fixes item 1, 4, 11)

- **Generate:** a "What runs at every commit" block from `precommit._LEGS`
  plus the git-gate rule: leg, blocks or not, follows `git_gate` or not.
  Home: the operator guide, beside `install-hook`. The glossary's walk-gate
  row links to it. When workspaces later flip to `block`, regenerating is
  the whole edit.
- **Check:** estate-mechanics diagram 1 names every blocking leg of `_LEGS`
  in its pre-commit subgraph.
- **Declare:** add `linked_things` from glossary and limitations to
  `change-reconciliation-specification` (and orchestration), so the next
  gate change makes them walk dependants. This uses an existing field, not
  a new mechanism.
- **Stays written (fixed by hand):** README:181-183 and :218-221,
  limitations:65-66 and :82-88, glossary:60, index.html:15,
  first-hour:163-164. Each says the conditional truth in one sentence or
  links to the block.
- **Done when:** the diagram check reports 2 missing legs (boundary, cues)
  on e4ceeca and none after; `mdllm touchpoints
  change-reconciliation-specification .` lists glossary and limitations
  (it lists neither today); a test asserts the block names every `_LEGS` entry.

### Phase 2 — The map and the adapters (fixes items 2, 3, 7)

- **Check:** View 4 has a node naming every registered adapter (the View 3
  pattern, keyed to `_REGISTRY`).
- **Check:** every View 2 edge whose label is a declared relation exists in
  frontmatter, and an edge drawn from a subgraph applies to each member.
  Labels that are not relations ("applies", "defines", "operates on") are
  conceptual and not checked. That is a rule about the label, not a list.
- **Check:** View 3's accDescr names every subcommand. This is the plan's
  routed "accDescr drift check" in a completeness form (no diff scope).
  The backlog has to accept it.
- **Generate:** the operator guide's adapter list from the registry: name,
  aliases, lifecycle moments, and the binding shape if it can be read from
  the empty-render signal the map already names. If it cannot, the shape
  stays written and the completeness check covers it.
- **Stays written:** View 4's drawing and notes; the evidence-level claims
  (which build was verified on which surface).
- **Done when:** `mdllm docs . --check` reports on e4ceeca 2 missing View 4
  adapters (openclaw, perplexity), 3 `ext` members without
  `extends → thing.md` (universal-workflow, operating-model,
  reasoning-lenses), and 7 subcommands missing from the accDescr. After the
  phase it reports none. The fix for item 3 is to move those three nodes to
  a band whose label is true. The check does not grow an exception.

### Phase 3 — Guard the newcomer path (fixes items 5, 6, 10)

- **Check:** every relative link and anchor in README, CONTRIBUTING and
  `docs/*.md` resolves in the candidate tree (it passes today).
- **Check:** every `mdllm <sub>` and `--flag` named outside generated blocks
  exists in argparse, nested subparsers included (`ticket send --add`).
  It passes today.
- **Check:** every glossary row's "Defined in" file exists and uses the
  row's word, or the spec word the row names in italics. A dash means
  "nowhere".
- **Stays written (fixed by hand):** the substrate row now points at
  estate-mechanics; the seat row is split into seat and claim. First hour's
  harness list is deleted in favour of a pointer to the generated
  `scaffold` usage.
- **Done when:** the glossary check reports 2 rows on e4ceeca (substrate,
  seat) and none after. The link and flag checks each get a seeded-fixture
  test (break a link, rename a flag) that is red before the check exists
  and green after.

### Phase 4 — The wording rulings, by hand (fixes items 13–17 outside the operator guide)

- **No standing check.** See Part 0: the wording-check class was built and
  reverted.
- **Edit:** CONTRIBUTING, estate-mechanics (H1 included; "driver" and "the
  human" become "operator"), framework-map's outward prose,
  calculation-reference, limitations, AGENTS.md:201. Also the small fixes
  in items 13, 14, 17. The operator guide's body waits for Phase 5.
- **Done when:** a one-off read-only count (`wordcount.py` in this
  scratchpad, run once, not installed) shows 0 outward "domain", "estate"
  and "driver" in those files, outside code and frontmatter. Today it shows
  CONTRIBUTING 10, estate-mechanics 14/5/1, framework-map 10/2,
  calculation-reference 4.

### Phase 5 — The operator guide to its shape (items 8, 9, 16, 18; audit package 8, the guide's half)

- **Move:** the generated toolbox and its when-lines to their own page
  (one change to the `DOCS_BLOCKS` registry).
- **Generate:** a "Where the named plans stand" block. Every plan or
  decision id the guide names in backticks is listed with its status from
  frontmatter, and the prose stops saying "paused", "parked" or "frozen".
  This settles operator-guide:179, which says "parked" while the plan says
  `blocked`.
- **Delete restated constants:** the when-lines for seat, estate-sync and
  reckon restate argparse defaults (1 hour, 24 hours, 120 turns, ten a day,
  four for you). They are correct today and are exactly the copies that
  drift. Either the generated table gains a defaults column taken from
  argparse, or the lines point to `--help`. The same goes for the hook-cap
  numbers at :95-98.
- **Stays written:** the scenarios, retitled and freed of the
  "v2.9 → v3.4" frame. Dated history (v3.4.0 sentinel, the 2026-08-18/19
  baselines) moves to links into CHANGELOG and evidence. Then the "domain"
  rename of the body.
- **Done when:** `mdllm docs --check` passes with the toolbox on its new
  page; a test asserts the status block reads `explorer-publication-readiness:
  blocked`; the guide drops from 54 KB to under 25 KB, the plan's own
  benchmark for the largest page in `docs/`.

### Phase 6 — README compatibility table, calculation reference, catalog (item 12)

- **Answer the plan's deferred question** (it is due). Derive the row set
  from the adapter registry, plus a written "designed for" tail (Copilot,
  Cursor, Windsurf, Gemini CLI). The status word comes from the owning
  plan's status; evidence links stay written. Check: every registered
  adapter has a row.
- **Calculation reference:** add frontmatter (`type: guide`), add a View 2
  node and an AGENTS.md catalog bullet. Check the function table against
  `calc.FUNCTIONS` and the operators against `_BINOPS`.
- **AGENTS.md:** add the catalog completeness check (guard); fix :138 and
  :213.
- **Done when:** the row check reports 1 missing row (perplexity) on
  e4ceeca and none after. Adding the frontmatter makes View 2's existing
  check fail until the node is drawn, so the phase cannot half-land.

### Phase 7 — The plan's Phase 4: the size and entry gap (a decision)

- Measured at the pin: orchestration.md 59 KB (48 KB when the plan named
  it), the manifesto 48 KB, domain-specification-guide 45 KB.
- **Decide:** a derived human digest generated from the kernel blocks
  (`every-reader-class-needs-its-own-kernel`), decomposition, or decline.
  This is a spec decision, not a docs build.
- **Done when:** a decision record exists and the plan's Phase 4 box is
  ticked.

---

## 4. What I could not settle

- **Possible private names in public files.** docs/plans/domain-kernel-hardening.md:128-129,
  :159 and :161 carry a folder name under `domain/` that looks like a private
  workspace. docs/plans/mcp-domain-server.md:244-245 carries two more. Both
  files are in the public repository, though off the site.
  `mdllm boundary --audit-terms .` reports none of its findings in `docs/`,
  but I could not open `domain/` to confirm. Worth the operator's look
  before anything else in `docs/plans/` moves.
- **Is `docs/plans/mcp-domain-server.md` a spec?** It is `type: specification`,
  `status: draft`. View 3 routes `mcp-serve`, `imports-check` and
  `estate-check` to it, and thing.md and provenance.md cite it. It is outside
  `.markdownllm`, `TIERS`, the catalog and View 2, because `spec_set` reads
  only the root and `docs/` directly. A design record kept on purpose, or an
  uncatalogued spec?
- **"The largest live workspace is about 555 records"** (limitations.md:55,
  scalability-guide.md:203, AGENTS.md:276). The framework root's own
  `things/` holds 611 records at the pin (498 on 2026-10-20), and
  `validate .` checks 714. If the framework counts as a live workspace, the
  figure is stale. I could not check the private workspaces.
- **Limitations' measurements:** ":46-47, validate takes about 27 seconds at
  roughly 560 records" and ":161-163, 173 cues, 78% not an inflection".
  There is no authority to check either against, and I could not tell
  whether the cue trigger has been narrowed since.
- **README.md:103 and first-hour.md:39** name Cowork as a tool that works
  "today". The README's own table (:171) says its live verification is
  open, and its plan is `paused`. Misleading, or fair because Cowork
  sessions do run in practice?
- **operator-guide.md:179** says Explorer is "parked". The plan it cites,
  `explorer-publication-readiness`, is `blocked`. In plain English that is
  not clearly wrong; a generated status (Phase 5) would remove the question.
- **glossary.md:95 "turn"** is defined only as publication (git-workflow.md:40).
  The seat and ticket text also uses "turn" for one message on a ticket
  ("turn budget, 120 turns"). Is one row enough?
- **operator-guide.md:118** "Spec: `validate.thing.md` v2.0" — the spec is
  at 3.6. Is that a pointer to the version that introduced the division of
  labour, or a stale version?
- **first-hour.md:139** "an Error naming the file, the field and the legal
  values". Validate names the record's id rather than its file, and it is a
  Warning when the type is undeclared. True for a scaffolded workspace with
  declared types.
- **limitations.md:122** "Reread 2026-11-08" cites a review created
  2026-11-09.
- **README.md:232-234** "more than a dozen private workspaces": I could not
  check without opening `domain/`.
- **AGENTS.md:203:** is the dispatcher's per-repo claim still the live
  deployment the catalog line describes?
- **Out of scope, but seen:** AGENTS.md:166 (the post-write hard hook) says
  the gate runs "where the harness projects the pre-commit moment (Claude
  Code)". Since bce490b and e4b639f it runs in git for every hand and in
  Codex too. AGENTS.md:101 still restates three character counts two lines
  before :103 says restated numbers drift (audit finding 6; package 6, next
  arc).
