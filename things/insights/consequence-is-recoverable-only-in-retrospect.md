---
id: consequence-is-recoverable-only-in-retrospect
type: insight
status: promoted
promoted_to: llm-driven-systems-manifesto
version: 2.0
created: 2026-06-21
session: 2026-06-21
source: both
confidence: medium
origin: stated
tags: [safety, consequence, irreversibility, agentic-actions, harness, guardrails, deterministic-floor]
linked_things:
  - id: llm-driven-systems-manifesto
    relation: informs
  - id: agents-md-discovery-is-harness-dependent
    relation: extends
  - id: change-safety-is-defense-in-depth
    relation: complements
  - id: provenance-specification
    relation: complements
---

# An Unrecoverable Wrong Call Belongs to the Human

## The Insight

You can reason about consequences. Forecasting what an action will do is the same kind of reasoning as any other prediction, and the model does it. The trouble is with the forecast, not with the ability to make one:

- It is unchecked. Nothing tests it before the action runs.
- It is made with partial context. The model sees what it was shown.
- It can be steered. What the model reads (a file, a page, a message) can change what it concludes.

When a wrong call can be undone, none of this matters much: act, look at the result, put it right. When it cannot be undone (deleting, sending, spending, publishing), a wrong call costs someone else and cannot be fixed afterwards. That asymmetry is the reason the decision belongs to the human. The model asks; the person decides.

## What follows

- Prose is guidance. A line in `AGENTS.md` or a skill is read, weighed against everything else in context, and can be argued around or lost in compaction.
- Where a wrong call would be unrecoverable, a mechanism should hold the gate, not the model's restraint. The framework's own mechanisms are the pre-commit floor and, in a harness that offers one, a check before the action runs.
- Recoverability is the useful test, not how often the action goes well. An action that is fine nearly always, but cannot be undone the rest of the time, still wants the gate.
- A commit is not the risk. Git keeps the earlier state, so a commit can be undone. A force-push or a history rewrite is not like that, and neither is anything that leaves the repository.
- The model works through its harness, so a gate only holds if there is no other route to the same effect. That is a property of the harness or the operating system, not something markdown can guarantee.

## Open

How much to build is not settled. A clearance record (the action, why, what was considered) that the action refuses to run without is one possible design. It is not specified here, and nothing in the framework needs it until an agent has real, irreversible reach in a harness that can check it.

## Revised 2026-12-16

The operator reread the `AGENTS.md` block that carries this insight and judged it an overclaim: some truth in it, but it tried to state too much. The earlier text said the model predicts the next move but cannot foresee its consequence, and that consequence is recoverable only in retrospect. That was wrong. Forecasting a consequence is ordinary prediction, and the model can and does forecast outcomes.

What held was the conclusion: defer the irreversible to the human. The reasons were wrong and have been replaced by the three above. The `AGENTS.md` block, the generated block in workspace entry files and the manifesto's processor paragraph now say the same smaller thing. The earlier text is in git history. The id keeps its old wording only because other records cite it.
