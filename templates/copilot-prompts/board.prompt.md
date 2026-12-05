---
mode: agent
description: Board — regenerate this seat's work board from its own records (a derived view, never edited); reports where the page is and the address the seat keeps
---

Rebuild this seat's work board from its records. The board is a derived
view: it is regenerated every time, and a card moves only when its record's
status changes (board-skill plan).

1. From the workspace root, through the launch route the entry file names,
   run `mdllm board --root .`, adding one `--include <repo>` for each other
   repository this seat covers (none for a seat that covers only itself) and
   `--title <text>` if the operator named the board.
2. This harness has no artifact tool, so build only. Tell the operator the
   `board-file:` path from the output so they can open it in a browser, and
   the `board-address:` line if an address is stored.
3. Do not upload the page anywhere and do not record an address you did not
   receive. If the operator publishes it and gives you the id and URL, store
   them in the seat with
   `mdllm board --root . --record-address <id> --url <url>`; that writes
   local git config only, never a file or a commit.
