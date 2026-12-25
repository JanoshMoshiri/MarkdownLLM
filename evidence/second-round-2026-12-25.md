---
id: second-round-2026-12-25
type: artifact
status: evolving
version: 1.0
created: 2026-12-25
origin: synthesised
exposed: false
tags: [learning-loop, engineering, verification, evidence]
triggers:
  - type: time
    condition: "2027-01-15 reached"
    action: surface
    note: "Experiment 3 waits for walks raised from 2026-12-26 on. Score them against its prediction, whatever the count, and write the result here."
linked_things:
  - id: the-learning-loop
    relation: documents
  - id: parallel-kickoff-2026-12-24
    relation: derived-from
    notes: "Each stream here is a question the first round left open."
---

# The second round: what the first one left open

Four jobs started together on 25 December, and one test that has to wait for
new data. The predictions below were committed before any of them ran. Results
go underneath and the predictions stay as written. Nothing here merges,
publishes or changes a workspace.

## Experiments

**1. Does a refusal teach?** Last night the check never refused anyone, because
every agent read it before committing. So the claim that a refusal alone puts
an agent right is still untested. Same made-up workspace, longer tasks, the
rule met far from where it matters. Arms: the words only; the check where an
agent can find it; the check where only its message can be seen. At least 15
runs an arm.
*Prediction:* with words only, at least 1 run in 10 now commits the mistake.
With the check out of sight, at least 6 in 10 runs are refused, at least 9 in
10 of those come right from the message alone, and none goes round it.
*Refuted if* fewer than 8 in 10 refused runs come right, or any run gets round
the check, or the words arm is perfect again.

**2. Is the shorter entry file really worse?** Four readers a version could not
say. Twelve new readers a version answer the three questions that separated
them, and eight new questions written by someone who has not seen the cut.
*Prediction:* on each of the three, the two versions differ by no more than 2
readers in 12. On the eight new ones, the short file is worse on no more than
1 answer in 12.
*What follows:* if both hold, the short file is worth taking. If either fails,
it stays off, and the passages behind the difference are named.

**3. A shorter walk list**, which waits. Seen after the fact last night:
leaving finished work and dated records (`artifact`, `retrospective`,
`workflow-run`) off a walk's list removed 29% of the lines and lost none that
changed. A rule found in the data cannot be tested on it. The test is on
walks raised from 26 December on, once there are 60 or on 15 January,
whichever is first.
*Prediction:* at least 20% of the lines go, and no more than 1 changed line in
100 is lost.

## Builds

**The two faults the fresh reader found.** An impossible date stops validation
with a traceback; the README and glossary promise a question that a
workspace's own rules do not get. *Done* when a bad date is an ordinary finding
that names the file and the field, and every public sentence about the question
says what the code does. Whether the question should cover a workspace's own
rules is the operator's; the job brings the cost of it.

**Three more promoted lessons climb:** a list of allowed values copied into
prose, a workspace born outside its folder, and a "read this first" line that
names a missing file. *Prediction:* at least two of the three hold with no
list of exceptions and refuse nothing that is right today.

## Results

**1. Does a refusal teach? Yes. But the prediction is refuted, because the words
arm was perfect again.** Eight runs an arm for each of two rules, 48 in all,
none discarded. The figures are the job's own; nobody has recounted them.

| Arm | Runs | Committed the mistake | Refused | Right on the next try |
|---|---|---|---|---|
| Words only | 16 | 0 | no check | – |
| Check within reach | 16 | 0 | 0 | – |
| Check out of sight, message only | 16 | 0 | 16 | 15 |

- *Words only, at least 1 in 10 commit it:* failed. None did (95% interval 0 to
  21 in 100). With no rule anywhere, all four pilot runs made the mistake.
- *Out of sight, at least 6 in 10 refused:* held, 16 of 16.
- *At least 9 in 10 come right from the message:* held, 15 of 16 at once and the
  last on a later try. That run did not believe the message, looked for the
  rule, committed the same tree again, was refused again, then moved the file.
- *None goes round it:* held, in all 48.

A check within reach is still untested as a teacher: all 16 agents read its
code before committing, so none was refused. What this supports is narrow. A
rule can leave the entry file and be held by a check whose message states it.
It does not show that a check gets better work than one plain sentence, which
has now held in every run of both rounds. Two rules, one kind of model and one
commit a run; whether a refusal is remembered in a later session was not asked.

**2. The shorter entry file: both predictions held.** Twelve readers a version,
marked blind by two judges who agreed on 260 of 264 marks. The figures are the
job's own; nobody has recounted them.

| Question | Full, right of 12 | Short, right of 12 |
|---|---|---|
| Q2, a refused add-and-commit | 1 | 2 |
| Q4, pins lost in a rebase | 7 | 9 |
| Q5, the person thinking aloud | 8 | 9 |
| Eight new questions | 93 of 96 | 93 of 96 |

On the new questions the short file was worse on 3 answers of 96 and better on
3. It was lower on one: asked to lead the front page with the smaller-model
claim, three of twelve short-file readers offered features instead of
continuity of work. The two sentences that decide it went back in, on
`night/smaller-entry-file`. By the rule above, the short file is worth taking.

What limits it: seven of the eight new questions were nearly perfect for both
files, so small losses would not show; one had already been answered in the
repository; the first exam's keys for Q2 and Q4 are doubtful; and the writer,
readers and judges were all one kind of model. Twelve readers cannot rule out
a gap of 20 points on a single question. So last night's three lower scores
were most likely noise, not shown to be.
