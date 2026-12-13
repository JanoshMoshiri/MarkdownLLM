---
id: codex-cloud-live-task-2026-12-13
type: artifact
status: stable
version: 1.0
created: 2026-12-13
origin: stated
tags: [codex, codex-cloud, execution-evidence, relayed, cloud-start]
linked_things:
  - id: codex-cloud-git-boundary-2026-09-27
    relation: extends
    notes: "That record had a diagnostic terminal and Linux fixtures only; this one records the first saved environment running the workspace and framework together."
---

# Codex Cloud — a saved environment runs the workspace and framework (2026-12-13)

**Relayed, not first-hand.** The facts below come from the Codex seat's ticket
of 2026-12-13, passed to the session that wrote this record. The ticket itself
lives outside this repository. Nothing here was observed by the writing
session.

## What was reported

| Fact | Reported |
|---|---|
| Environment | A saved Codex Cloud environment, pinned to framework 3.52.0. |
| Layout | The workspace and the framework are mounted side by side, the sibling layout from `05750ec` (released in 3.52.0). |
| Startup | `mdllm cloud start` worked when the agent invoked it. |
| Automatic startup | Not yet. An ordinary task answered before any startup ran. Startup runs when the agent is told to run it, not on its own. |

## What this does and does not show

It shows that the Cloud distribution edge (`mdllm cloud`, part of the `codex`
adapter) can assemble a working workspace in a live Codex Cloud task, and that
the startup command works when it is called. It does not show automatic
startup, receipt of the contract on an ordinary task, commit hooks, private Git
access or publication from the cloud. Those remain open, as in
`adapters/codex-cloud.md`.
