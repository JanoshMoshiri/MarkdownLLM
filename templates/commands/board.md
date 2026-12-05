---
description: Board — regenerate this seat's work board from its own records and republish it to the address the seat keeps; `/board [--include <repo>]... [--title <text>]`. A derived view, never edited (board-skill plan).
allowed-tools: Bash(sh *), Bash(mdllm *), Bash(python *), Bash(pwsh *), Bash(powershell *)
---

**Why this is a command.** Every orchestration seat needs a board of the
work it has to look at, and the board is a derived view: it is rebuilt from
the records each time, and a card moves only when its record's status
changes. The builder (`mdllm board`, core in `tools/board/`) reads and writes
one file outside the worktree; it never publishes. Publishing is the
harness's act, so this command carries it. The seat keeps only the board's
address, in its clone-local git config (`mdllm.board.slug`,
`mdllm.board.url`), never the board and never in a commit.

Arguments: `$ARGUMENTS` — the seat's scope. `--root` is this workspace (the
default). Add one `--include <repo>` for each other repository this seat
covers: a hub seat passes the workspaces it oversees, a seat that covers
only its own repository passes none. `--title <text>` names the board.

## Build

From the workspace root, through the launch route the entry file names:

```
mdllm board --root . [--include <repo>]... [--title <text>]
```

Read the last two lines of its output:

- `board-file: <path>` — the page it wrote, inside the git dir (never
  tracked, never published by the builder).
- `board-address: slug=<id> url=<url>` — where this seat's board is already
  published; or `board-address: none (…)` — it has never been published from
  this clone.

A nonzero exit means a path in the scope is not a git repository: report the
line and stop.

## Publish — Claude Code (an artifact tool is present)

Publish the file as a **private** Claude artifact. Never share it or make it
public; sharing is the operator's act.

- **An address is stored:** republish to that slug (read its live version,
  then publish the new file over it as a new version, keeping its title).
  If the slug is no longer yours or no longer exists, say so and fall back
  to creating one, as below.
- **No address:** create a new private artifact from the file, titled with
  the board's title, then store its address in the seat:

  ```
  mdllm board --root . --record-address <slug> --url <url>
  ```

  That writes local git config only: no file changes and nothing to commit.

Then give the operator the link in one line, with the card count from the
first output line.

## Publish — a harness with no artifact tool

Build only. Tell the operator the `board-file:` path so they can open it in a
browser, and the stored address if there is one. Do not invent a publication
route, upload the page anywhere, or record an address you did not receive.
If the operator publishes it themselves and gives you the id and URL, store
them with `--record-address` as above.

## What this never does

It never edits a card: to move one, change its record and run `/board`
again. It never writes the board, its content or its address into the
repository, so a public repository's seats keep their boards private. It
never shares a board beyond the operator.
