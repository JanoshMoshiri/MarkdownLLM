---
id: autonomous-engineering-kickoff-2026-12-22
type: artifact
status: evolving
version: 1.0
created: 2026-12-22
origin: synthesised
exposed: false
tags: [engineering, autonomy, verification, baseline]
skills_used: [orient]
linked_things:
  - id: autonomous-engineering-environment
    relation: documents
  - id: codex-cloud-live-task-2026-12-13
    relation: references
  - id: checks-are-practical-by-default-2026-12-20
    relation: references
  - id: a-promise-holds-only-where-an-independent-check-sees-its-behaviour
    relation: references
---

# What would let an engineer leave a job running overnight?

Opening assessment for [The Autonomous Engineering Environment](../things/plans/autonomous-engineering-environment.md).
Framework read at commit 9065de393dfdccc334ff1cdc5bcaf718027896eb. The observations below
are starting points for a trial. No product acceptance or cloud run took
place in this assessment.

## The kickoff is the first observation

**Operator account.** For a recent exploratory build the operator supplied
requirements, left the interface design to the agent and asked for design
material afterwards to communicate the result. That reversed the usual order
of design and implementation. The operator valued how quickly an idea became
something people could discuss. The account alone cannot establish delivery
quality, effort saved or what a different process would have produced.

**Change in how this project started.** The operator usually commissions a
plan, reviews it and decides how to execute it. Here he delegated that choice
at kickoff. The agent chose one plan with a dependency graph, opened the
independent reads, and asked for experience alongside them. The project
record and first findings were produced in the same conversation.

**Prediction to revisit at the first pilot decision.** A new session can
recover the objective, choose the next unblocked investigation and explain
what still needs a human decision without asking for the brief again.
Observe the first unprompted pickup. Record any repeated explanation,
unnecessary approval request, missed constraint or work the operator had to
redirect. Compare the time spent correcting direction with time saved at
kickoff. A shorter opening alone tells us little.

## Three practices to test

These are candidate experiments drawn from published accounts and tooling.
Their results belong to their respective environments.

| Source | Practice worth borrowing | Local test and reason to reconsider |
|---|---|---|
| [Lauren Tan's pstack verification guide](https://github.com/cursor/plugins/blob/main/pstack/docs/guide/06-verify-and-ship.md) | Generate a project-specific way to drive a feature and preserve proof after teardown. Maintain it as the application changes. | Give a fresh agent only the repository and the intended outcome. If it needs the previous operator's setup knowledge or the check misses a known failure, revise the tool. Track upkeep per reuse. |
| [Ryan Lopopolo, OpenAI](https://openai.com/index/harness-engineering/) | Each worktree can boot its own application and expose its own telemetry. | Run two copies with distinguishable fixtures. If the evidence can come from the wrong instance or startup costs exceed the time saved, fix isolation or narrow the trial. |
| [Nicholas Carlini, Anthropic](https://www.anthropic.com/research/building-c-compiler) | Parallel workers converged on the same problem until a reference implementation allowed independent tests of smaller parts. | Give two jobs separate observable outcomes and a shared integration check. Count duplicate work, interference and integration repairs against a serial run. |

## Where the work currently stops

**Engineering operations.** A first read of two delivery records found a
useful contrast. An exploratory path acquired specific acceptance checks
during the work. A structured path agreed an executable check in advance.
Both still needed a suitable environment to observe the outcome. The jobs
differ in scope and consequence. Comparing their speed would confound those
differences with the choice of method.

The existing [peer-loop study](../things/plans/peer-loops.md#the-evidence)
found that a small set of long waits accounted for most waiting time.
Examine the longest waits first. Trace request, first working build, first
attempt at verification, intervention, independent review and acceptance.
Use the engineering workspace's existing cost baseline there. Commit prefixes
describe coordination activity and cannot establish time spent by a person.
Keep product identifiers, raw measurements and source material with the owner.

**Substrate.** The [done runner](../tools/markdownllm/done.py) detects changes
to an agreed check and records its output. [Workflow transitions](../workflow-state.md#division-of-labour-floor-vs-agent)
can establish that a move was allowed. [Promotion](../tools/markdownllm/promotion.py)
can resolve where a lesson went. To demonstrate learning, a later run must
exercise the changed behaviour and compare it with the prediction. Reuse
the [evaluation cycle](../things/workflows/eval-cycle.md#stages) for that comparison.

**Cloud.** The [13 December account](codex-cloud-live-task-2026-12-13.md)
reports a saved environment using 3.52.0 and successful explicit startup.
An ordinary task answered before startup. The [dispatch inbox](../tools/markdownllm/dispatch_inbox.py)
reads local clone state. A result left there alone cannot demonstrate
delivery to a separate operator clone.

Use the [existing cloud acceptance plan](../things/plans/codex-cloud-workspace.md#gate-0--test-the-current-shape-before-deciding)
to test an ordinary request on fresh setup and cached resume. Record selected
revisions, contract delivery, a gate refusing a deliberately invalid fixture,
agent-time access to the required repositories and the result seen from a
different session. Distinguish primary and secondary results. If the worker
disappears mid-run, its last durable state must distinguish incomplete from
passed. Measure the setup and recovery effort before choosing a launcher.

## First trial

**Working hypothesis.** Making one product journey repeatable in an isolated
environment will remove a recurring request for operator help. The first
thing to test is whether the environment can show a failure reliably.

1. Pick a journey from a real incoming requirement. Have the operator name
   the observable result and what would stop them showing it to someone
   else. Record scope, permitted actions and the expected failure before
   implementation.
2. Pin the app revision, test, environment and fictional data. Give a fresh
   worker the ordinary request. Observe setup and every intervention.
3. Run the same journey against a known broken case and a working case.
   Keep evidence of what the user saw and what persisted. A missing fixture,
   inaccessible service or unobserved assertion leaves the result inconclusive.
4. Have another reader recover the evidence after teardown and repeat the
   check. Include the revision, invocation, environment identity, expected
   and observed behaviour, omissions and remaining human decisions.
5. Apply one improvement at the earliest point that could prevent recurrence.
   Try a comparable second job without reminding the next agent. If the
   correction recurs or the new check blocks valid work, reopen the lesson.

**Next interview.** Start at the first interruption in the overnight build.
What did the operator know or do there? What evidence would have let work
continue? Then ask which resources ten such jobs would share and what a
fresh agent should already know or be able to do on the eleventh.
