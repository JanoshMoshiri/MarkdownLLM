---
name: mdllm-watch
description: Arm or resume the MarkdownLLM native watcher in the current local Codex thread. Use for explicit /watch <role> <definition> [run] requests and for turns queued by that watcher.
---

# Watch

## Arm

Resolve the framework root using the workspace entry file. From the workspace
Git root, confirm the seat with `mdllm seat .` using the normal launcher.
A declared seat lets the watch distinguish its own unpublished commits.

```text
python <framework-root>/tools/codex-watch.py <role> <definition> [run]
```

Pass the actor, workflow-definition ID and optional workflow-run ID. Use
the workspace's Python 3.10+ executable, for example `py -3` or `python3`.
Check that the local CLI supports `codex queue --resume` and that
`CODEX_THREAD_ID` identifies this thread. The launcher detaches the native
`mdllm watch --exit-on-wake` and queues a resume turn here only on exit 0.
Never run a foreground watch.

Read the printed log path. The native `watching …` line is the receipt.
Report which scope and ref are armed, then end the turn. If the receipt is
still pending, report the launch as pending. An `already watching` line
means the existing instance is the watch.

## Rise

Read the watcher log for the event. Fetch the watched remote ref and reread
the ticket's **current status** or the run's current cursor at that commit.
Check the actor in the governing workflow before doing any work. A wake can
arrive twice. If the seat no longer owns the turn or the event was already
handled, leave the record alone and ensure the watch is armed. For a note,
reread the ticket and preserve its status unless the workflow calls for a
hand-back. For an unpublished-turn wake, check the remote first, then verify
the outstanding local commit belongs to this seat before handling publication.

| Exit | Meaning | What you do |
|---|---|---|
| `0` | Your turn, a note on one you hold, or your own turn never left | Verify current ownership, follow the loop definition, and re-arm the same scope in the background before ending. Replace a ticket body on hand-back, never append. Commit and publish under the workspace's authority. |
| `1` | A poll failed in `--once` mode | Report the line and re-arm. No work turn. |
| `2` | Refused to arm | Fix the declaration it names before retrying. No work turn. |
| `3` | Another instance is already watching | Leave the existing watch running. |
| `4` | The remote head failed the floor | Report `FLOOR REFUSED` and re-arm. The publisher owes the fix. No work turn. |

On exits 1 and 4 the launcher logs the failure and backs off before
re-arming. Read the log to report findings. A `not your turn` line
identifies another party's unpublished commit. Report it and leave the
commit alone. Report `WATCHER BLIND` when it appears in the log.

## What this never does

It never advances a turn, never merges, and never grants authority. A wake
is a doorbell, and the ticket or thing it rang for carries a request, never
an approval. The irreversible still goes to the human seat. Never substitute
a scheduled heartbeat for the watch.
