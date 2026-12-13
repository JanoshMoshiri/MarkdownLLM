---
id: scale-measurement-2026-12-13
type: artifact
status: stable
version: 1.0
created: 2026-12-13
origin: synthesised
tags: [evidence, scale, performance, validate, session-start, decision-load, measurement]
linked_things:
  - id: scalability-guide
    relation: informs
    notes: "Replaces the guide's unmeasured '200–300 comfortable / near 1,000 reconsider' line with measured curves and the finding that a person's ruling queue is the first limit."
  - id: limitations-guide
    relation: informs
    notes: "The page's 'Measured' section cites this record."
  - id: archive-into-git-evidence-2026-12-10
    relation: references
    notes: "Its §3 timed the framework root at 89–686 records and concluded 'the felt cost is effort, not seconds'; this record extends that to real workspaces up to 994 things and synthetic ones to 10,000."
---

# How Big Can a Workspace Get? — Measurement, 2026-12-13

A read-only measurement run on 2026-12-13, prompted by an audit that found the
documented line — "comfortable to 200–300 things", "reconsider near 1,000",
"the largest live workspace is about 555" — had never been measured. The
200–300 and 1,000 figures were illustrative scenario prose in the scalability
guide's first commit (`f01cdb2`, 2026-05-17), relabelled "the range this guide
has measured" on 2026-10-20 (`43aaca0`). This record is the measurement.

Private workspaces are named A, B and C. The generator, timer and profile
scripts were run from a scratch directory and are not committed; the tables
below are the essential results.

## The short answer

Nothing in the tool breaks at 1,000 or at 10,000 things. The largest live
workspace holds 994 things and every command completes on it. Two things grow
with size:

1. **Waiting time**, felt mainly at the commit. Most of that growth comes from
   one check, not from the number of files as such (see Hot spots).
2. **The pile of items waiting for a person to rule on** — stalled work,
   conflicts, cues, fired triggers, records past their exit. This is the limit
   real workspaces hit first, and it depends on how a workspace is run more
   than on its size. The reckoning closes at most 10 a day (`CLOSE_QUOTA = 10`,
   `tools/markdownllm/reckon.py`).

## The machine, and how far to trust the seconds

- Intel i7-1185G7 (4 cores / 8 threads), 15.8 GB RAM, NVMe SSD; Windows 11 Pro
  10.0.26200; Python 3.12.13 with libyaml; git 2.53.0.windows.2.
- Tool measured: `tools/mdllm.py` pinned at commit `94994f3`.
- **The machine was heavily loaded** — another session's test suite, about 30
  `mdllm mcp-serve` processes, and antivirus scanning the scratch directory. A
  bare `mdllm --help` took 2.2–8.5 s (normally well under 1 s). **Read the
  absolute seconds as inflated, perhaps 3–10×. The ratios between sizes are
  the reliable part.**

## 1. Real workspaces (read-only clones)

| Workspace | Things now | Archived | Peak (sampled history) | Commits |
|---|---|---|---|---|
| A | 994 | 0 | 994 (still growing: 92 Aug, 336 Sep, 751 Oct, 865 Nov) | 3,707 |
| C | 420 | 61 | 473 | 172 |
| B | 329 | 57 | 374 | 438 |
| framework root | 309 | 393 | ~682 (2026-12-09, before the archive pass) | 1,265 |
| next largest | 234 | 30 | 257 | 251 |

The remaining eleven workspaces hold 0–126 things each. Peaks come from about
60 evenly spaced commits per repository, so a peak between samples can be
missed.

Command time, median of 3 runs, seconds (loaded machine):

| Workspace (things, verified imports) | validate | index check | cues | archive (dry) | triggers |
|---|---|---|---|---|---|
| root (309, 1) | 21.5 | 2.9 | 10.1 | 2.7 | 4.7 |
| B (329, 65) | **70.9** | 11.7 | 20.6 | 15.1 | 8.1 |
| C (420, 0) | 18.6 | 7.0 | 10.7 | 10.6 | 10.1 |
| A (994, 62) | **70.1** | 5.4 | 20.8 (1.1 GB peak) | 8.7 | 5.4 |

Workspace B, at 329 things, validates as slowly as A at 994: the cost tracks
verified imports and history depth, not record count.

What each workspace's session-start digest asks of a person:

| | things | digest | open loops | cues waiting | fired triggers | stalled >21 d | open conflicts | past their exit |
|---|---|---|---|---|---|---|---|---|
| root | 309 | 6.9k chars | 19 | 95 | 1 | 1 | 0 | 52 |
| B | 329 | **25.4k chars** | 51 | 133 | **103** | **40** | **22** | **106 + 10 to rule** |
| C | 420 | 7.8k chars | 10 | 11 | 2 | 5 | 0 | 15 |
| A | 994 | 10.7k chars | 95 | **339** | 13 | 6 | 1 | 8 |

B holds about 400 items waiting for a ruling — weeks of daily reckonings at 10
a day. A, three times larger, has far fewer fired triggers and conflicts.

## 2. Synthetic workspaces, 250 to 10,000 things

Built by a generator whose shapes were measured from 2,051 real things across
four workspaces: body length from the real distribution (median 3.5 KB), links
per thing from the real distribution (mean 4.5), 11% carrying time triggers,
10% imported records later marked human-verified, seven types. Each started
from `mdllm scaffold --harness none`, was committed in batches of 50 with edit
commits on top, and validated clean apart from the session gate. Up to 1,000
each figure is a median of 3 runs; from 2,500 a single run. Seconds, loaded
machine.

| N | floor (`--help`) | session-start | validate | validate without the verified-import check | cues | triggers | pre-commit hook |
|---|---|---|---|---|---|---|---|
| 250 | 7.4 | 30.7 (40 MB) | 38.8 | – | 7.7 | 5.0 | 28.8 |
| 500 | 3.5 | 17.1 (46 MB) | 27.3 | – | 5.5 | 3.9 | 31.8 |
| 1,000 | 2.2 | 27.9 (59 MB) | 57.5 | 14.8 | 12.0 | 6.1 | 56.0 |
| 2,500 | 2.7 | 71.4 (99 MB) | 467 | 178 (most contended run; noise) | 34.2 | 21.8 | 339 |
| 5,000 | 7.3 | 241 (168 MB) | 988 | 44 | 61.0 | 36.1 | not run |
| 10,000 | 6.2 | 373 (306 MB) | not run (est. 30–35 min) | 101 | 140.7 | 59.6 | not run |

The pre-commit hook took about as long as `validate` at every size measured:
its checks run concurrently and `validate` is the slowest.

Session-start emission (tokens ≈ characters ÷ 4):

| N | digest | kernel (fixed) | total emitted |
|---|---|---|---|
| 250 | 11.2k chars (~2.8k tokens) | 24.4k chars | 35k chars |
| 1,000 | 25.4k (~6.4k tokens) | same | 50k |
| 5,000 | 63.7k (~16k tokens) | same | 88k |
| 10,000 | 122.5k (~31k tokens) | same | 147k |

## 3. Hot spots (profiled at `94994f3`)

1. **`validation.py`, `quarantine_findings`** — for every imported record
   marked human-verified it spawns `git log -G` and then `git show` per
   candidate commit. On B it was 79% of `validate` (136 git spawns). This is
   the only cost found that grows faster than N. Stubbed out, `validate` took
   15 s at 1,000 and 101 s at 10,000. Batching it into one history walk is a
   code fix, not a design limit.
2. **`touchpoints.py`, `cues_report`** — `Path.resolve()` per (commit, path)
   pair; 8,308 calls, 11.8 s of a 32 s `cues` run on A. Session-start calls the
   same function. The neighbouring `_blob_pairs` holds both sides of every
   modification in memory (the 1.1 GB peak) and, on its 60 s timeout, returns
   `None`, silently keeping every candidate rather than failing.
3. **`archive.py`, `_rel`** — re-resolves paths per thing; 7.6 s on A.
4. **Three digest lists are uncapped** (fired triggers, upcoming, verified
   flips); at 10,000 the fired-triggers list alone is 636 lines.

Link checks did not appear in any profile; nothing grows quadratically through
links.

## 4. Two separate limits

**The machine.** Memory is never the constraint (306 MB at 10,000). Time is,
and it is felt at the commit: on this loaded laptop about 30 s at 250–500
things, about 1 minute at 1,000, about 6 minutes at 2,500, about 16 at 5,000.
With hot spot 1 batched, the commit would track the "without the
verified-import check" column.

**The person and the agent.**
- *Rulings.* At most 10 a day close through the reckoning. An untended
  workspace of 329 things already holds about 400.
- *The digest.* About 3k tokens at 250 things, 6k at 1,000, 31k at 10,000;
  real workspace B is already 25k characters, over the 10,000-character
  startup-hook channel.
- *Frontmatter.* Real things measured 280–385 tokens of frontmatter each
  (the guide's 2026-06-12 figure was 100–200). Reading all frontmatter
  (Level 1) fills a 200k-token context at about 600 things, a 1M context at
  about 3,000.

**Which bites first:**

| N | First limit |
|---|---|
| ≤ 500 | The person. An untended workspace already outruns 10 rulings a day. |
| ~1,000 | The person and the agent (all frontmatter no longer fits 200k), then the machine (commit ≈ 1 min). |
| 2,500 | The machine: a 5–8 minute commit. Fixable (hot spot 1). |
| 5,000–10,000 | The machine (session start 4–6 min) and the agent (16–31k-token digest). |

The synthetic workspaces' decision load grows with N only because the
generator gives every size the same status mix — an assumption, not evidence.
The real workspaces show the decision load follows how a workspace is run.
