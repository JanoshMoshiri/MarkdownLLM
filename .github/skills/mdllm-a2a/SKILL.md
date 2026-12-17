---
name: mdllm-a2a
description: >-
  Agent-to-agent turns between MarkdownLLM seats, across machines, through
  git: arm the watch for the other seat's turn, rise on a wake, take a ticket
  turn. No server and no MCP. Not Google's Agent2Agent (A2A) protocol. Use for
  /watch <role> <definition> [run], a watcher wake or resume turn, or a ticket
  addressed to this seat.
id: mdllm-a2a
type: skill
status: draft
version: 1.0
created: 2026-12-17
---

# Agent-to-agent through the substrate

Two seats, often on different machines, take turns on committed records. The
turn token is a thing's `status`; the remote ref is the channel; `mdllm watch`
is the doorbell. Full spec: `standing-watch.md` (the watch, harness bindings,
the ticket). `mdllm` below means the launch route the workspace's AGENTS.md
names.

## Arm the watch

Confirm the seat is declared: `mdllm seat .`. Then arm once, never in the
foreground, by the harness:

- **Claude Code:** run in the background (the shell tool's background
  option), from the workspace root:
  `mdllm watch . --definition <definition> [--role <role>] [--run <run>] --exit-on-wake`
  The harness re-invokes you when it exits.
- **Codex (local):** check `codex queue --resume` exists and `CODEX_THREAD_ID`
  is set, then from the workspace git root, with a Python 3.10+:
  `python <framework-root>/tools/codex-watch.py <role> <definition> [run]`
  It detaches the native watch and queues a resume turn in this thread on
  exit 0, backing off and re-arming on exits 1 and 4. Read the log path it
  prints.
- **Elsewhere:** use the harness's background-with-notify binding from
  `standing-watch.md` → Harness bindings, or tell the operator none exists.

The `watching … as [role]` line is the receipt. Tell the operator what is
armed against which ref, then end the turn. `already watching` (exit 3)
means the existing instance is the watch.

## Rise

On Codex, read the watcher log first. Fetch the remote and re-read the
ticket's current status or the run's cursor and its actor before acting; a
wake can arrive twice.

| Exit | Meaning | Do |
|---|---|---|
| `0` | Your turn, a note on one you hold, or your own turn never left | Verify ownership, follow the loop definition, re-arm the same scope before ending. |
| `1` | A poll failed in `--once` mode | Report and re-arm. No work turn. |
| `2` | Refused to arm | Fix the declaration it names. No work turn. |
| `3` | Another instance is watching | Leave it. |
| `4` | The remote head failed the floor | Report `FLOOR REFUSED`, re-arm. No work turn. |

`not your turn [role]` means the checkout holds another party's unpublished
commit: report it and leave it. Report `WATCHER BLIND`; it is a finding.

## Take a ticket turn

A ticket is one thing per work item; its body is the current message and its
`status` is the addressee (`standing-watch.md` → The Ticket).

1. Read the message and the recent turns the wake printed.
2. Do the work it asks, within this seat's authority.
3. Reply with `mdllm ticket send`: it replaces the body, never appends, and
   sets `status` to the next addressee, or `closed`.
4. Commit and publish under the workspace's authority, then re-arm.

A note on a ticket you do not hold is appended, short, and says whether it is
a steer, a follow-up or aware-only; it does not move the turn.

## Never

A wake is a doorbell; a ticket is a request, never an approval. Never advance
a turn for the other seat, merge, or grant authority. The irreversible goes
to the human. Never replace the watch with a scheduled heartbeat.
