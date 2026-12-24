---
id: operator-interventions-2026-12-24
type: artifact
status: evolving
version: 1.1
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

## Replay result

**The availability prediction held. The effect on operator effort is
unknown.** Prediction at `commit:159d2ccc399851264363c76d7dea371b24f04860`.
All 76 source anchors matched the message role, session, time and identifier
prefix in the private review. Repeating the read produced the same output.

### Cloud starts

Pair a cloud tool call with its own response. The baseline looks for a
start notice naming that task in the initiating conversation. For the
added read, resolve the CLI session to one desktop parent and require a
native start event naming both that parent and task, with one distinct
child. Only use receipts whose entire timestamp second fits between the
request and the cutoff. The mapping is an identity lookup. It supplies
no progress data. Rows refer to the private review.

| Retry row | Before retry | Parent notice by 60 s | Native start by 60 s | First logged parent notice after start |
|---|---|---|---|---|
| 67 | Refused | None | Yes, about 4 s | 6 min 58 s |
| 69 | Refused | None | Yes, about 4 s | 10 min 16 s |
| 76 | Refused | None | Yes, about 3 s | Unobserved by end of sample |

Times use whole-second clock readings. These are event times. We cannot
tell when an interface displayed them or when someone read them. At the
status challenge in row 68, the first receipt already existed and the
initiating conversation had no start notice. This is one concrete question
the added read could have answered. A log that only the reviewer can see
does not help a worker on a different host.

The source scan also found a remote-control refusal and a rejected proposal.
Keep both failures in the history. Neither is one of the three paired
foreground refusals. The foreground refusals preceded the retries by
about 74, 878 and 2,080 seconds respectively. Those intervals overlap with
other work. **Even instant start reporting could not have removed those
three retries.** The host had yet to accept a request.

Eleven checks per launch passed (33 in all). Missing, future, prior,
wrong-parent, wrong-task, at-cutoff and ambiguous-second receipts could
not establish a start. A missing parent or missing request stayed unknown.
A duplicate counted once. Two distinct children raised a conflict.
The reader has no operation to grant authority, accept work or launch jobs.

### Local recovery

Match each limit event to the same worker file under the same parent, with
membership checked against the workflow journal. Ignore internal reasoning
events and undated results. Look for a fresh tool call or assistant response
strictly before the continuation. Check parent activity separately between
the limit and that message.

| Continuation row | Workers with a later tool call | First such calls, London | Parent text or calls before continuation |
|---|---:|---|---|
| 40 | 1 of 1 | 23:20:49 | None seen |
| 41 | 4 of 4 | 23:21:32 to 23:21:38 | None seen |
| 42 | 1 of 1 | 23:21:30 | None seen |

One worker first wrote text at 23:20:42. All six meet the stronger tool
criterion. A call establishes activity at that time. Whether the parents
would have continued unaided is unknown. Keep their pickup and any
acceptance checks open. There is no basis for counting three avoided nudges.

### Reproduction

On the original machine find `intervention-review.html` under the local
Codex visualizations directory and verify its digest above. Beside it,
`read_execution.py` runs the replay with no arguments. Its SHA-256 is
`8ac210445ff1068b8a9980deb06ff125437c67e7061d845d7a0a72de84a68e89`.
`execution-replay.txt` retains the private output with source lines.
Reproduction needs the original transcripts, desktop session mapping and
logs, which may rotate. The private reader is a research instrument.
It installs nothing. The published shape alone cannot reproduce the read.

## Next three jobs

**Prediction.** On three consecutive comparable jobs, an operator should
need zero follow-up questions to establish whether a cloud request started.
The historical review found one such question after acknowledgement. A
sample this small, with the final historical observation cut short, can
justify a larger test only. A genuine host action is still real work.

1. Use the same desktop route and existing job brief. Include refusals
   and holds in sequence. If no request is accepted, report that outcome
   separately and do not score it as a question avoided.
2. In the existing response, show the initiating job, last confirmed
   event and time, the child if known, and the next unresolved action.
   The reviewing agent can run the private reader with `--parent` and
   the initiating CLI identifier plus `--since` and a UTC time before
   the attempt. Bound the read with `--until` for a replay. Check once
   at the ordinary handoff or by 60 seconds after acknowledgement where
   available. Record if the agent cannot see the source or the operator
   never receives the update. No second tracker or background service.
3. Compare the parent-only and joined evidence at 60 seconds. For the
   first ten minutes after acknowledgement count repeat start questions,
   marking any shorter observation. Track pre-request retries and actual
   foreground actions separately. At job end check for a single child,
   returned proof, pickup by the owner and independent verification.
   Count preparation, reading, follow-up and maintenance time where
   observable. Unknown time stays unknown.
4. Stop on a false start, duplicate, lost hold, lost result or implied
   authority. Keep blocked and ambiguous cases visible. Advance only
   with fewer repeat questions, comparable coverage and no added burden.
   If evidence is available but the work persists, locate the remaining
   manual step before changing the next surface. Leave the other trials
   in the [plan](../things/plans/autonomous-engineering-environment.md#next-experiments).
