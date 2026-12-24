---
id: operator-interventions-2026-12-24
type: artifact
status: evolving
version: 1.0
created: 2026-12-24
origin: synthesised
exposed: false
skills_used: [orient]
tags: [engineering, autonomy, learning-loop, verification, operator-attention]
linked_things:
  - id: autonomous-engineering-environment
    relation: documents
  - id: agents-see-their-own-work-2026-12-23
    relation: complements
  - id: eval-cycle
    relation: references
---

# What did the operator have to do when the work ran in parallel?

The [engineering plan](../things/plans/autonomous-engineering-environment.md)
asks how ten jobs can progress without someone coordinating them all day.
Here the operator spent part of the evening moving between sessions to
establish what had started, what had stopped and who needed a decision.
The jobs were real, varied and interdependent. This was an observation
of coordination work, not the planned trial of ten independent deliveries.

## The sample

From 15:45:00 on 23 December to 01:33:32 on 24 December 2026, end
exclusive, London time. Include the afternoon setup. The private review
covers 76 human-origin messages across 16 local Claude conversations,
48 from desktop and 28 from mobile. Each row has a source location,
time, one primary classification, a reason and a possible change. Match
to the private file `intervention-review.html` by row number. Its SHA-256
is `a40c55b6997689e1f5cc3b31d10f9879d7ae9c85392b137e112d0a1f772f443c`.
The original messages, run identifiers and review stay on the operator's
machine. This record describes only the shape of the work.

Exclude automatic handoffs, child messages, tool output, compaction and
controls. Three standard retry texts are included because of their recorded
role. Who typed them is uncertain. Six messages in the reviewing harness
and two visible direct cloud messages are described separately in the
private review. Cloud coverage is incomplete. These counts concern local
messages, including questions the operator initiated. They cannot tell us
how often an agent interrupted the operator or how many minutes were lost.

| Primary classification | Messages | What to preserve or test |
|---|---:|---|
| New direction | 14 | Defining an outcome, a new experiment or a priority |
| Human decision | 13 | Judgement, explicit permission and stop conditions |
| Mixed | 20 | Keep the choice and try removing the work of preparing or carrying it |
| Routine | 22 | 10 status, 4 recovery, 3 routing, 2 proof, 2 dispatch, 1 capacity |
| Technical constraint or retry | 7 | Find where the host actually requires a person |

One reviewer classified these with hindsight. The 29 routine or technical
messages are candidates to examine. Counting them as savings would assume
the very thing we need to test. Some retries required a foreground action.
Some status requests were the operator choosing to inspect progress.

## Three observations that change the order of work

1. **Recovery happened at two levels.** Six workers under three parents
   hit the same limit. Child activity returned before the three continuation
   messages (rows 40–42). One had saved evidence seconds before stopping.
   A parent could still owe a review or the next stage. A global “resumed”
   could lose that obligation. A global “stopped” could duplicate the work.
2. **A launch has several witnesses.** Three approved cloud attempts met
   a foreground or reload refusal. Each had a retry (67, 69, 76), a request
   acknowledgement and then a separate start receipt. A different session
   still had an obsolete account of the first job (68). The operator could
   see the start by moving between records. A start says nothing about the
   result, independent acceptance or release.
3. **An earlier answer could remove part of a later question.** One
   execution constraint had already been given (32) when a local route
   returned as an option (58, 62). Another job had a review hold (37)
   before the operator explicitly released it (60). Treating both as
   permission to proceed would erase the reason for the hold. Paying for
   a resource (61) and judging an example (48) also belonged to the person.

## First experiment · what could have been known at the time?

This is a retrospective test of evidence availability. The cases were
known when the prediction was written. It borrows the single change and
advance prediction from the [evaluation cycle](../things/workflows/eval-cycle.md).
It makes no claim about behaviour in repeated fresh agent trials.

**Baseline.** Read structured events in the initiating conversation only.
**Change.** Add correlated execution evidence to that same read. Use
the desktop parent and task identifiers for a cloud start, and the
parent's own worker identities for local activity. Keep the job, source
window, prompts, approvals, checks and cutoffs fixed. Use recorded event
times. Ignore undated journal results for timing. Do not infer a fact from
a later answer, an unrelated worker or the absence of a record.

**Prediction committed before running the comparison.**

- At 60 seconds after each acknowledged cloud request, the additional
  read should establish three starts where the request alone establishes
  none. Immediately before each retry it must still show the refusal.
  At row 68 it should resolve the disputed start from the owning job.
- Just before each of rows 40–42 the added evidence should establish
  post-limit activity for all six affected workers across three parents.
  Require a later tool call or a substantive assistant response from
  the same worker. Distinguish the two. Count a parent taking up the
  result separately and leave it unknown without corresponding evidence.
- Withhold a receipt, move it beyond the cutoff, change either identity,
  duplicate it and supply conflicting child identities. A false start,
  wrong match, duplicate count, invented acceptance or inferred permission
  rejects the read. An unknown is a legitimate result.

A pass earns a small prospective trial. It authorises no action. If a
required signal is missing, specify exactly which source cannot answer
before adding any new record.
