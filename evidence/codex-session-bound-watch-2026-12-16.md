---
id: codex-session-bound-watch-2026-12-16
type: artifact
status: evolving
version: 1.0
created: 2026-12-17
origin: synthesised
tags: [evidence, standing-watch, codex, harness-binding, wake, a2a]
linked_things:
  - id: standing-watch-specification
    relation: informs
    notes: "The evidence behind the spec's Codex row in Harness bindings. The spec states the binding; this record holds what was seen."
  - id: peer-loops
    relation: informs
    notes: "The plan's set-aside Codex resume loop returns in wake-driven form; this is the record it rests on."
---

# Codex Session-Bound Watch — Evidence, 2026-12-16 to 2026-12-17

A record of how a Codex seat came to arm its watch in the background, and
what happened in the first day. Read back from that Codex session's logs and
the private workspace's ticket history by a Claude Code session on
2026-12-17, relayed by the operator. One machine (Windows), one Codex
thread, one ticket lane. The other seat is not named here.

## How it arose

Nothing told Codex to do this. Codex had no memories folder and an empty
global `AGENTS.md`; the workspace's specs, skills and prompts said nothing
about a background watch; `standing-watch.md` (0.14) described Codex as
operator-relayed, a foreground blocking watch held in the session.

On 2026-12-16 at 15:56 the operator said "make sure the watcher is bound to
the session". At 15:57 Codex wrote its own script in its temp folder:

- a hidden PowerShell process runs the ordinary `mdllm watch` for the
  ticket in hand;
- when the other seat hands back, it runs
  `codex queue --thread <its own thread> --resume`, which starts a new turn
  in the same chat with a ready-made prompt;
- a PID file stops it starting twice, and Codex re-arms it each turn.

It launched or re-armed the watcher 13 times in the period. It arrived the
same afternoon as an unrelated change to the workspace's done file, but came
from the operator's request, not that change.

## What was seen

| Measure | Before (7–15 Dec) | After (16–17 Dec) |
|---|---|---|
| Codex pickup after a hand-back, median | 2 min (106 hand-backs) | 3 min (11 hand-backs) |
| Wakes with no human relay | — | 10, from 16 Dec 16:27 to 17 Dec 15:22 |
| Other seat's pickup, median | 21 min (one stall of ~20 h) | one stall of 12.8 h (Codex handed back 23:05) |

- **Speed did not improve.** Codex was already answering in about two
  minutes; the gain is that nobody has to keep the session watching.
- **The operator does less.** On 15 Dec they had to explain binding, ask
  what the watcher was doing, and ask whether a running watch spends
  credits. Since the change their messages are "keep it bound", plus one
  check at 18:49 because no spinner was visible.
- **The session is free while it waits.** It no longer sits in a spinning
  turn.

## Faults

- One wake was delivered twice, both at 17:12. Hence the spec's rule that a
  woken turn re-reads the ticket's status before acting.
- On 17 Dec a hand-back at 11:54 was not acted on for about three hours.
  Cause not traced.

## Limits

- All seats in that workspace commit as git user `codex`, including the
  Claude Code seat, so part of the 7–14 Dec baseline may come from a Claude
  seat. The ticket first names Codex on 15 Dec.
- One day of evidence after the change, one machine, one thread.
- The script lived only in that thread's temp folder. When the thread ends,
  the behaviour goes with it unless a new session reads the spec's row and
  arms it the same way.
