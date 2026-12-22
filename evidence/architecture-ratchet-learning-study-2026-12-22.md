---
id: architecture-ratchet-learning-study-2026-12-22
type: artifact
status: evolving
version: 1.0
created: 2026-12-22
origin: synthesised
exposed: false
tags: [engineering, learning-loop, verification, architecture, research]
linked_things:
  - id: autonomous-engineering-environment
    relation: documents
  - id: autonomous-engineering-kickoff-2026-12-22
    relation: derived-from
  - id: trust-is-built-in-layers-and-ours-start-at-the-shape-of-a-thing
    relation: references
  - id: eval-cycle
    relation: references
---

# Can a correction reach the next engineer?

First investigation for [the engineering project](../things/plans/autonomous-engineering-environment.md).
The [prediction at kickoff](autonomous-engineering-kickoff-2026-12-22.md#did-a-previous-decision-reach-the-next-build)
has two parts. A rule must distinguish a good change from a bad one. A new
worker must also find and apply the better design without someone reminding
them. The historical replay supports the first within the cases tested.
The later worker received an explicit correction. Independent reuse is open.

## What the pioneers actually do

Lauren Tan describes a month with 3,000 pull requests in the
[Syntax interview](https://syntax.fm/show/1064/stop-writing-markdown-for-your-ai/transcript).
This is a self-report. The interview also describes selective reading and
considerable effort spent eliminating the conditions behind recurring defects.
Her [conference talk, from 02:07](https://ai.engineer/talks/O_zcc6Xl12g-all-code-is-slop-except-mine)
ranks code design, static checks, verification, written instructions and human
review by leverage. The count supplies no estimate for another product.

| Practice and primary source | What to borrow | Cost and reason to change course |
|---|---|---|
| [pstack correction method](https://github.com/cursor/plugins/blob/main/pstack/skills/correct/SKILL.md) and [architecture method](https://github.com/cursor/plugins/blob/main/pstack/skills/architect/SKILL.md) | Group repeated corrections. Compare designs from the caller's point of view. Remove an attractive wrong path where feasible. Replay a known mistake and a good alternative. | Changing an interface costs migrations and upkeep. If another valid caller becomes impossible, narrow the rule or reconsider the design. |
| [Tan on verification](https://github.com/cursor/plugins/blob/main/pstack/docs/guide/06-verify-and-ship.md) | Let the worker drive the real behaviour and retain proof a reviewer can inspect. During discovery, keep undecided product choices reversible. | Maintaining fixtures costs time. A demonstration that survives a deliberately broken result is weak evidence. |
| [Ryan Lopopolo on harness engineering](https://openai.com/index/harness-engineering/) | Put the intended repair in the failure message. Isolate each worker's application and diagnostics. | Measure startup and maintenance alongside operator interruptions. Two workers interfering with each other invalidates the isolation claim. |
| [Nicholas Carlini on parallel development](https://www.anthropic.com/engineering/building-c-compiler) | Give workers independently observable outcomes and a common reference for integration. | Partitioning costs effort. If workers repeatedly converge on the same fault, improve the reference or change the split before adding workers. |

## How the rule was tested

A worker requested an exception. The operator asked which aspect of the
proposed implementation was genuinely undesirable. This separated a sound
constraint on dependencies from a checker that also refused a legitimate
way to supply them. A smaller implementation became plausible once the
question concerned one caller. There was no timed comparison with taking
the exception. Effort saved remains unknown.

For each historical snapshot, hold the product files, proposed baseline and
target baseline fixed. Run the earlier checker, the revision after the ruling
and the version after integration. Use the same comparison as the pull request
gate. Check the native result against the committed baseline first. Synthetic
examples exercise nearby boundaries separately. Repeat the comparison.
Detailed results, identifiers and reproduction tools stay with the owner.

| Observation in the replay | Implication |
|---|---|
| The original proposal and its unchanged port both required an unresolved exception under every checker. | Changing the target alone did not solve the problem. |
| The older checker rejected the redesigned caller. The later checkers accepted it while continuing to reject the original proposal. | The rule now distinguishes a useful design from the original shortcut. |
| A small intermediary could still forward access to the whole implementation. A later revision rejected that example. | Test a plausible imitation of the intended fix, alongside the ideal example. |
| A subsequent worker used the improved design after an operator intervened. Existing direct dependencies remained. | Record assisted reuse, avoided growth and retirement of existing debt separately. |

The replay tests the structure that the checker can see. It cannot establish
interface breadth, correct runtime behaviour or independent judgement by an
agent. A local check that a ledger matches the files also answers a different
question from whether the target branch permits the newly listed entries.

## What should travel back to the pattern owner

**Candidate generalisation.** Compare each newly observed dependency with
the accepted set even if the net count is flat. Preserve a legitimate example
and a near miss. Report separately when a rule changes, when the product
removes a dependency and when evidence about a behaviour improves. A name
appearing in a test cannot prove that the relevant behaviour was exercised.

The owner can keep the product-specific checks and exact evidence private.
A general pattern can carry the former failure, the invariant, a synthetic
pair that another reader can run, the limits of the check and a prediction
for a separate job. Record a later result against that prediction before
promoting it. No upstream policy change follows automatically from this study.

## The next observation

Use one existing caller with a behavioural test and a known dependency.
Give a fresh worker only a normal outcome request and the intended target.
Keep the answer and this study out of its brief. Observe the first proposal
before offering a hint. Compare these outcomes separately.

- **Independent reuse.** The first proposal applies the design without a reminder.
- **Automatic recovery.** A failed check directs the worker to the repair.
- **Assisted reuse.** Someone has to supply the design again.
- **Inconclusive.** Missing access, incompatible base or an unavailable fixture prevents observation.

Record whether the worker could see the prior decision, which example it
used and when, model, elapsed time, operator time, and any unnecessary stop.
If implementation follows, prove the old dependency disappears without a
replacement exception. Rerun the behavioural test, the ordinary failure case
and the misleading intermediary. Preserve the before and after evidence.
A good proposal alone cannot establish delivery.

If the worker cannot find the decision, improve discovery on the target.
If it finds the rule but cannot apply it, change the example, interface or
diagnostic. If the check accepts the wrong behaviour, strengthen the check.
Try the resulting correction on a different job. The evaluation question is
whether the next worker needs less help at the same quality.
