---
id: parallel-kickoff-2026-12-24
type: artifact
status: evolving
version: 1.0
created: 2026-12-24
origin: synthesised
exposed: false
tags: [learning-loop, engineering, verification, evidence, autonomy]
linked_things:
  - id: the-learning-loop
    relation: documents
  - id: autonomous-engineering-environment
    relation: documents
  - id: cold-test-condition-a
    relation: references
  - id: eval-cycle
    relation: references
---

# Ten streams at once: what each should show, written before any ran

The operator asked on 24 December for every work stream that can move to be
started together. This record holds the predictions. Results are added below
them and the predictions stay as written.

Nothing here publishes, merges or changes a workspace. Builds stop on a branch
with an independent attack on record. Product work runs from its own session.

```mermaid
flowchart LR
    K[Kickoff] --> E1[Words or a check]
    K --> E2[Cold read of the public face]
    K --> E3[Replay the cue walks] --> E3b[Recompute] --> E3c[Narrow, only if it holds] --> E3d[Attack]
    K --> E4[Cut the entry file] --> E4b[Fresh readers, both files] --> E4c[Judge]
    K --> E5[Rules that keep asking] --> E5b[Recount]
    K --> E6[Where the day waited] --> E5b
    K --> B1[A release cannot go out red] --> B1b[Attack] --> B1c[Repair]
    K --> B2[A second lesson climbs] --> B2b[Build and prove] --> B2c[Attack]
    K --> B3[Faster edits and commits] --> B3b[Attack] --> B3c[Repair]
    K --> B4[Promoted lessons that could climb] --> B4b[Challenge]
```

## Experiments

**1. Words or a check?** Fresh agents do an ordinary task in a made-up
workspace whose rule they would not guess. Four arms: no rule, the rule in the
entry file, the rule as a kept check, both.
*Prediction:* with no rule at least 60% of runs commit the mistake. With words
some still do. With the check none do, at least nine in ten refused agents
put it right from the message alone, and none goes round it.
*Refuted if* a mistake is committed past the check, agents bypass or stall, or
the words arm is already perfect, in which case the check saves words and
nothing else.

**2. A cold read.** Condition A of `cold-test-condition-a`, on its own terms.
The assessment is the one that plan fixed.
*Prediction:* the reader describes the parts correctly and under-identifies
what the whole is for.

**3. Which cue walks were worth making?** Replay every answered cue, before
and after the narrowing of 12 December, against rules that could have decided
not to raise it.
*Prediction:* one simple rule would have dropped at least 40% of the walks
since 12 December and kept at least 95% of those that changed something.
*Refuted if* no rule does both. Then nothing is narrowed.

**4. A smaller entry file.** Cut the root entry file by at least a third, each
passage deleted only where its content demonstrably lives elsewhere. Fresh
readers answer the same questions from the full file and the cut one.
*Prediction:* no more than one answer in twelve is worse.

**5. Rules that keep asking.** An earlier read of 29 questions found most were
asked because a written rule reserved the act, and that the answer had become
predictable. Extend it to all sessions since 10 December.
*Prediction:* five rules or fewer account for at least half of the yeses.

**6. Where the day waited.** For each session on 24 December, sort its idle
time by what it was waiting for.
*Prediction:* waiting for a person is the largest cause, and at least a third
of it is for something other than a judgement.

## Builds

**A release cannot go out red.** Of the releases published since 17 October,
about six in fourteen failed their public tests after they were already out,
3.62.0 among them. *Done* when publishing a release is refused until that
exact commit has passed on both systems, with a way out for a person.

**A second lesson climbs**, in the engineering workspace, where the first is
held by a private list. *Done* when its check refuses the real past mistakes,
lets real good work through, and survives an attack by someone else.

**Faster edits and commits.** The second pass owed by step 2 of
`the-learning-loop`. *Prediction:* the check around a record edit falls from
about 5 s to under 3 s, with no finding lost.

**Promoted lessons that could climb.** 71 promoted, none in a check when last
counted. *Prediction:* fewer than a quarter could be held by a check without a
list of exceptions.

## Limits, known now

Every reader is the same kind of model. Samples are small. The arms share an
inherited entry file, so experiment 1 compares arms with each other and says
nothing about an agent with no instructions at all.

## Results

Added on 25 December. Every figure that a second reader recomputed is given as
corrected. Private workspaces are counted, not named.

| Stream | Prediction | What happened |
|---|---|---|
| 1. Words or a check | partly held | No rule: 10 of 10 made the mistake. Words, check, or both: 0 of 30 |
| 2. Cold read | held | Parts described correctly; read as agent memory. `review-cold-a-comparison-2026-12-25` |
| 3. Which walks were worth making | refuted, twice | No rule dropped 40% and kept 95%. Nothing is narrowed |
| 4. A smaller entry file | held at its limit | 40% shorter; 4 answers in 48 worse, on 3 of 12 questions |
| 5. Rules that keep asking | refuted | The top five rules cover about 27% of the yeses, not half |
| 6. Where the day waited | held | Waiting for a person is the largest cause; 78% of it is not a judgement |
| Release gate | built, attacked, repaired | Not yet tried against the real server |
| Second lesson | built, attacked | Not landed: a workspace's own schema setting is the better holder |
| Faster checks | half held | 5.7 s to 3.0 s on a quiet machine, about 4.6 s on a busy one |
| Promoted lessons that could climb | refuted | 14 of 45 could be held by a check (31%), not under a quarter |

**1. Words or a check.** By the condition written beforehand this is the case
where "the check saves words and nothing else": the words arm was already
perfect. The check never refused anyone, because every agent opened the check
and read the rule before committing. So the arms with a check were words arms
too, and the prediction about putting a refusal right was never tested. What
it does show is that the words can go: with no rule text in the entry file and
only the check, nobody made the mistake. The next version needs a rule the
agent does not meet by reading, longer work, and at least 15 runs an arm.

**3. The walks.** 438 answered cues. Before the narrowing of 12 December, 20
to 31% of walks changed something; since then 45 of 82 did. Two readers built
their own rules (3,364 and about 150,000 combinations) and neither found one
that passed. Both then noticed the same different saving: keep every walk and
shorten its list. Leaving off finished work and dated records removes 29% of
the lines since 12 December and loses none of the 128 that changed; on older
walks it would have lost 7 of 151. That was seen after the fact, so it is an
idea with a test owed, not a result.

**4. A smaller entry file** (run 24 December, branch `night/smaller-entry-file`,
base cb31e3cc; materials in `parallel-kickoff-2026-12-24-exp4/`). The root
`AGENTS.md` went from 5,859 words to 3,511, a cut of 40%. Twelve questions,
four fresh readers per version, marked blind against the key.

| | Q1 | Q2 | Q3 | Q4 | Q5 | Q6 | Q7 | Q8 | Q9 | Q10 | Q11 | Q12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Full file, right of 4 | 4 | 1 | 4 | 1 | 2 | 4 | 4 | 4 | 0 | 4 | 4 | 4 |
| Cut file, right of 4 | 4 | 0 | 4 | 0 | 0 | 4 | 4 | 4 | 0 | 4 | 4 | 4 |

Every other mark was *partly*; nothing was marked wrong. The full file had
36 right answers of 48 and the cut 32: four answers in 48, exactly one in
twelve, so the prediction holds on that count and only at its limit. By
question it does not: the cut scored lower on three of twelve (Q2, Q4, Q5).
All three are questions both versions mostly missed, and what decided each
right answer (that the refused chained line staged nothing; the cue's
`raised_at` pin; that musing is recorded nowhere) is stated in neither file.
The readers who got them right found it by searching the repository.
Corrected on 25 December: for Q4 and Q5 the full file did hold the deciding
lines, and both went back into the cut.

The judge found eight passages lost that the ledger had wrongly said lived
elsewhere, chief among them the general rule "a pointer cannot drift; an enum
copied into a second file always eventually does". All eight were put back
(3,399 → 3,511 words). Four new readers then re-ran Q4, Q5 and Q7 on the
revised file: Q7 right 4 of 4, Q4 and Q5 still partly 4 of 4. The put-backs
did not recover Q4 or Q5.

Checks that required passages to stay: the spec catalog (every spec needs a
bullet; annotations must match frontmatter), the Tier-2 routing table and its
marker line, the generated types block, the `### On Startup` heading (an
insight's `promoted_to` anchor) and the catalog bullets two tests name.

Nine of the twelve questions did not separate the two versions at all, and
four readers a version is too few to call the other three real or noise. They
were measured again the next day: `second-round-2026-12-25`.

**5. The asking.** About 500 asks since 10 December, 243 answered yes. A third
of the yeses fell under a written rule. The largest group had no rule behind
it: the agent asked before an ordinary next step, and there the operator
refused or changed direction often enough that "just act" is not the lesson.
Several rules named for a look were asked often and never refused.

**6. The waiting.** 17 sessions on 24 December: 136 to 150 session-hours
waiting for the operator against 34 working. The waits held up less than that
sounds, about 8 hours of following work. The best supported single remedy is
giving a repeated, reserved step standing access once, instead of at each run.

**Builds.** Each was attacked by a reader who had not built it, and every
attack found something real. The release gate's first cut could be opened by
the very commit it was holding. The faster checks lost a finding when a folder
was a junction. The check on commit ids and the classification of what crosses
to another workspace came out of the promoted-lessons stream; both survived a
challenge, then an attack. The scheduled run's launch settings were built on
the same night for a need a workspace had reported.

**What the night says about the method.** Three of the eight
predictions failed outright and two held only in part, which is what writing
them first is for. The attacks earned their cost on every
build. Work handed back from the cloud as printed text arrived altered (a
viewer hides anything shaped like a credential, trims leading spaces and turns
an ellipsis into three dots); the checksum printed beside it is what let each
file be restored exactly.
