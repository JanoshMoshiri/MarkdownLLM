---
id: the-framework-ships-skills-for-its-own-operations-2026-12-17
type: decision
status: made
version: 1.0
created: 2026-12-17
session: 2026-12-17
decided_by: Janosh Moshiri (operator)
confidence: high
origin: stated
tags: [skills, substrate, rituals, a2a, refresh]
informed_by:
  - id: the-substrate-carries-no-skills-2026-12-16
    commit: c3c8082583d87a45bbf42669692582eb9bc06ec2
linked_things:
  - id: the-substrate-carries-no-skills-2026-12-16
    relation: supersedes
    notes: "Keeps its point for workspace procedures; drops it for the framework's own operations."
  - id: skills-as-skills
    relation: informs
---

# Decision: The Framework Ships Skills For Its Own Operations

## Ruling

The framework ships Agent Skills for its own operations: the procedures a
workspace performs because it is a MarkdownLLM workspace (orient, end the
session, retrospective, the board, the done flow, walking a cue, refreshing,
agent-to-agent turns). A workspace's own procedures remain the workspace's;
the framework never ships those.

1. **Managed.** Refresh keeps framework skills current, as it keeps the
   generated AGENTS.md blocks current. A workspace that wants something
   different writes its own skill alongside.
2. **No prefix**, so `/end-session` and `/retrospective` stay as typed.
   Refresh updates only the names the framework ships, and never overwrites
   a copy it cannot prove it wrote — a hand-edited copy, or a workspace's
   own skill under a shipped name, is reported, not replaced.
3. **Agent-to-agent is in every workspace**, as one skill, `mdllm-a2a` —
   agent-to-agent communication through the substrate, across machines,
   with no MCP server. It carries the prefix because `a2a` is a generic name
   other skills will use.
4. **The old forms retire.** Once the skills replace them and the slash
   names are confirmed working in each harness, the slash commands, their
   Copilot twins and the bound-prompt files are archived out of main.

## Why

The 2026-12-16 ruling was right for workspace procedures and was already
being broken, under other names, for the framework's own: `/orient`,
`/end-session`, `/retrospective`, `/watch` and the board shipped to every
workspace as commands, Codex's watch as a skill, done-flow as a template.
Claude Code already loads a described command exactly as it loads a skill.
The line was in the wrong place. Front load does not decide it: a skill
costs its description per session whichever route installs it (the
2026-12-17 inventory measured roughly +300 to +400 tokens for the set).
Ownership does — the framework's machinery should behave the same in every
workspace.

Janosh, on the prefix: he types `/end-session` and `/retrospective` often,
and framework skills should look like every other skill. Workspace skills
already carry the workspace's name as their prefix, and no workspace had a
skill under a name the framework would ship (checked 2026-12-17). On A2A:
"I think for it to be A2A, there's going to be other skills out there that
are called A2A. And I wouldn't want that to clash." On why A2A is in every
workspace: it is the capability that sets the substrate apart —
agent-to-agent between machines without an MCP server.
