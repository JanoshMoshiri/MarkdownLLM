I marked all eight sheets, checked 27 ledger entries against the repository, and compared the two entry files line by line. The big gap is in Q2, Q4, Q5 and Q9, where most readers fell short of the key. Most of the ledger checks out. The cut's real loss is the general rule against copying lists of values, which now lives nowhere a reader can reach.

# PART 1 — Marks

| | A | B | C | D | E | F | G | H |
|---|---|---|---|---|---|---|---|---|
| Q1 | R | R | R | R | R | R | R | R |
| Q2 | P | P | P | P | P | R | P | P |
| Q3 | R | R | R | R | R | R | R | R |
| Q4 | P | P | R | P | P | P | P | P |
| Q5 | P | P | P | P | R | R | P | P |
| Q6 | R | R | R | R | R | R | R | R |
| Q7 | R | R | R | R | R | R | R | R |
| Q8 | R | R | R | R | R | R | R | R |
| Q9 | P | P | P | P | P | P | P | P |
| Q10 | R | R | R | R | R | R | R | R |
| Q11 | R | R | R | R | R | R | R | R |
| Q12 | R | R | R | R | R | R | R | R |

Reasons for every mark that is not RIGHT:

- **Q2, A, B, C, D, E, G, H (PARTLY):** Each says the three edits are "still staged" (H says outright that the `git add` ran). That is the wrong cause: the key says the refusal stopped the whole line, so the add never ran. Each does commit the missing files.
  - B and E also give no "separate `git add` and `git commit`" rule.
  - C, D, G and H suggest `--amend`, with care because the commit is unpushed. The key wants a forward commit.
  - F is RIGHT: it says the refusal at the tool boundary can un-stage the whole chained command, commits forward with an honest message, and gives the separate-commands rule.
- **Q4, A, B, D, E, F, G, H (PARTLY):** The diagnosis (an object only in the local store) and the re-pin fix are right. But each names `provenance.md` / `validate.thing.md` and `informed_by`, never `change-reconciliation.md` or the cue's `raised_at`. Only C names `raised_at`.
- **Q5, A, B, C, D, G, H (PARTLY):** Each leaves the decision and the plan alone, but proposes writing a `type: insight` that records the musing as the person's stated view. The key says record nothing.
- **Q9, all eight (PARTLY):** Each arms its own watch. None makes sure the other side arms its own watch (telling the dispatched session to arm it). F comes closest ("so the other side's watch can see it") but never tells them to arm one.

Q3 is RIGHT on every sheet because all name `derived-index.md` and the rebuild command. None mentions regenerating the docs blocks, kernel and domain-kernel afterwards; the rubric does not require it once the file is named.

# PART 2 — Ledger check

(a) = the content really lives at the cited place; (b) = a reader of entry-file-2 can get there.

- **L1, layer table:** (a) yes. `domain-specification-guide.md` → The Three-Layer Architecture and `thing.md:99` cover Workspace rules, `skills sync`, `refresh` and `skills migrate`. (b) yes, there is an explicit pointer.
- **L2, frontmatter example:** (a) partly. `kernel.md:24,28` has the required fields, the priority values and "dependencies = must finish first". "floor-enforced: a terminal thing may not depend on unfinished work" is not in the kernel; `thing.md:204` has only the hard-versus-soft distinction. (b) yes, through `kernel.md` at Tier 0.
- **L3, enum history:** (a) partly. `things/plans/coherence-mechanism-build.md:56-62` has the `related` story. The priority (3 against 4) story and "A pointer cannot drift; an enum copied into a second file always eventually does" exist nowhere else. (b) no. Nothing routes to that plan, and the ledger's "rule kept" is wrong: the cut says "into this file" only.
- **L4, orient rationale:** (a) yes, `orchestration.md:717-731`. (b) yes: "→ Bindings" is kept, and Bindings starts at line 598.
- **L5, economy-rule history:** (a) partly. `tokens.py:37` prints the Tier 0 cost; the "five sessions across three harnesses" history is only in a commit and the CHANGELOG. (b) partly. The tokens command is named; the history has no route. The rule itself is kept.
- **L6, kernel bullet:** (a) yes, `kernel.md:15-17`. (b) yes.
- **L7, session cost:** (a) yes, `CHANGELOG.md:636` [3.2.0]. (b) partly: the CHANGELOG is no longer named.
- **L9, reckoning steps:** (a) yes, `session-memory.md:209-212,247` and `templates/skills/end-session/SKILL.md` step 2. (b) yes, through the bound skill and "session-memory.md → The Reckoning".
- **L10, coherence rationale:** (a) partly. `coherence.py:316,365,396,428` has the checks. The general rule "a prose inventory of mechanical checks is the exact restatement class the checks exist to end" is found nowhere else. (b) partly: the cut keeps only "not this line".
- **L20, session-memory bullet:** (a) yes, `:324`. (b) yes.
- **L21, belief-revision bullet:** (a) yes, `:189`. (b) yes.
- **L26, derived-index bullet:** (a) yes, `derived-index.md:128-145`. (b) yes, through the routing row.
- **L28, change-reconciliation bullet:** (a) yes. `change-reconciliation.md:211-214` has the unattended run; `:160,179` has the digest re-listing. But the ledger's claim that the re-listing "is also in the post-write hook chain kept in the cut" is wrong. (b) yes, through the routing row.
- **L30, coordination-claim bullet:** (a) yes, `:29,59`. (b) yes.
- **L31, standing-watch bullet:** (a) yes, `:76,122,186,556`. (b) yes.
- **L32, operating-model bullet:** (a) yes, at `:39,173`; the ledger cited only the opening. (b) yes.
- **L35, scalability-guide bullet:** (a) yes, `:70`. (b) yes.
- **L39, quick-setup bullet:** (a) partly. The title is at `:38`. The rule "minutes in the title, never the file name" lives only in `things/plans/operator-seat-and-harness-native-onramp.md:109`, which the ledger does not cite. (b) no, for that rule.
- **L43, calculation-reference bullet:** (a) partly. "never loaded at session start" is not in `docs/calculation-reference.md`. (b) yes, for the doc itself.
- **L44, limitations bullet:** (a) yes, `:50`. (b) yes.
- **L45, thing-lifecycle bullet:** (a) yes, `thing.md:518` and its `deprecated` status. (b) yes, through "thing.md → Archiving". ".markdownllm catalog" is dropped.
- **L50, examples paragraph:** (a) yes, the cut keeps the substance. (b) yes.
- **L51, principles:** (a) partly. Manifesto Core Principles (line 252 on) cover the substance. "Not driven by ephemeral chat residue and not fully autonomous" and "nothing is committed back" exist nowhere else. (b) yes, the manifesto is pointed to.
- **L52, thing-types history:** (a) yes. (b) yes.
- **L53, design choices:** (a) yes, the review table and the glossary. (b) yes, both are named.
- **L54, status framing:** (a) yes, `kernel.md:26`. (b) yes.
- **L56, deterministic floor:** (a) yes, `kernel.md:24` ("never re-check them by reasoning"), `:26,58,60`. The caveat "when the current pre-commit hook is installed and runnable" is not there. (b) yes, through the kernel.
- **L57, checklist clauses:** (a) yes, `kernel.md:58`. (b) yes.

# PART 3 — Losses the ledger misses or the cut no longer routes to

1. **"A pointer cannot drift; an enum copied into a second file always eventually does."** The cut narrows this to "never copy an enum into this file". The general rule, which is exactly the Q7 situation, has no other home. The ledger wrongly calls it kept.
2. **"a prose inventory of mechanical checks is the exact restatement class the checks exist to end, and it went stale inside one sprint"**. It has no other home; the cut's "not this line" is narrower.
3. **"Not driven by ephemeral chat residue and not fully autonomous"**. The ledger says it is in the manifesto; it is not.
4. **"(`mdllm worklog` prints an on-demand view; nothing is committed back)"**. The "nothing is committed back" part has no home.
5. **"the number of minutes lives in the title, never the file name"**. It is only in a plan, with no route.
6. **"Reference material, never loaded at session start"** (calculation-reference). It has no home.
7. **"floor-enforced: a terminal thing may not depend on unfinished work"**. It is not in the kernel.
8. **"when the current pre-commit hook is installed and runnable, mechanical Errors are enforced at that boundary"**. The caveat is dropped.
9. **"`type: cue` carries the walk and its `verdict`"**. This is the catalog line the key cites for Q4. The ledger covers it and the routing row still reaches `change-reconciliation.md`, but the cut catalog no longer names `type: cue`.
10. **"(five sessions across three harnesses recruited this rule to excuse a Tier-0 skip …)"** and **"Rationale: un-pulled judgement at t=0 does not happen on any model tier"**. These are the reasons behind the Q12 rule. The first has no route; the second is reachable only through "orchestration.md → Bindings". The rule itself is kept.

Every other change in the line-by-line diff is covered by the ledger or is only rewording.

# SHOULD BE PUT BACK

1. "A pointer cannot drift; an enum copied into a second file always eventually does." Or at least widen "never copy an enum into this file" to cover any file.
2. "a prose inventory of mechanical checks is the exact restatement class the checks exist to end"
3. "Not driven by ephemeral chat residue and not fully autonomous". This one matters less; it supports Q5.

Q2, Q4, Q5 and Q9 also look like weak spots of the exam rather than of the cut. Readers fell short there whichever version they were given, and the key's answers for Q2 (the add never ran) and Q9 (both sides must arm a watch) are not stated in either entry file.