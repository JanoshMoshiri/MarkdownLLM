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
