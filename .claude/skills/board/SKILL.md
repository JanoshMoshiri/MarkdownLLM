---
name: board
description: >-
  Rebuild this seat's work board from its records and publish it privately to
  the address the seat keeps. Use when the operator asks for the board or types
  /board, optionally with --include <repo> and --title <text>.
id: board
type: skill
status: draft
version: 1.0
created: 2026-12-17
---

# Board

The board is a derived view: rebuilt from the records each time, and a card
moves only when its record changes. The builder never publishes; publishing
is the harness's act. The seat keeps only the address, in clone-local git
config, never in a commit. `mdllm` below means the launch route the
workspace's AGENTS.md names.

## Build

```text
mdllm board --root . [--include <repo>]... [--title <text>]
```

Add one `--include` for each other repository this seat covers. Read the last
two output lines: `board-file: <path>` (the page) and `board-address: …` (the
stored slug and URL, or `none`). A nonzero exit means a path in the scope is
not a git repository: report it and stop.

## Publish, where an artifact tool exists

Publish the file as a **private** artifact; never share it. With a stored
address, republish to that slug as a new version, keeping its title (if the
slug is gone or not yours, say so and create one). With none, create one
titled with the board's title and store its address:

```text
mdllm board --root . --record-address <slug> --url <url>
```

Give the operator the link in one line, with the card count from the first
output line.

## Publish, where there is none

Build only. Give the operator the `board-file:` path and any stored address.
Do not upload the page anywhere or record an address you did not receive.

Never edit a card, and never write the board or its address into the
repository.
