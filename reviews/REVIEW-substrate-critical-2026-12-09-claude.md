---
id: review-substrate-critical-2026-12-09-claude
type: artifact
status: evolving
authorship: model-session
version: 1.0
created: 2026-12-09
origin: synthesised
exposed: false
tags: [review, critical, cold-read, trajectory, complexity, evals, adoption, model-authored]
informed_by:
  - id: evidence-and-eval-backlog
    commit: dda869122e852c4530264f4e211473b786360fb5
linked_things:
  - id: evidence-and-eval-backlog
    relation: informs
    notes: "Asked by the operator on 2026-12-09: a cold, critical read of where the substrate is and where it is heading. Findings 2 and the first two next moves bear on this plan."
---

# Critical Review Of The Substrate — Where It Is, Where It Is Heading (2026-12-09)

*Cold read by a model session. Nothing in `reviews/` was opened before the
draft was complete; afterwards only the file names were read, to mark
repeats. Nothing else in the repository was changed.*

**Read pinned to** `dda869122e852c4530264f4e211473b786360fb5` (framework 3.52.0),
re-asserted with `session-start --assert-head` before writing.
**Read:** README, AGENTS.md, the emitted kernel, `docs/quick-setup.md`,
`docs/limitations.md`, the outlines and sampled sections of eight specs, the
plan table, the eval backlog and the cycle 0 run record, the tool's help and
module sizes, and the git log since 2026-09-09. The specs were sampled, not
audited. The numbers below were counted at the pin by shell commands; the
classifications are mine.
**Not done:** no private workspace was opened, no eval was run, and no
transcript was read. The test suite was started and had not finished after
about five minutes; its result is not part of this review.

## Verdict

The mechanism is real, the honesty of the public face is unusually good, and
the project is pointed inward. In the last ninety days most of the effort
went into the framework keeping its own record consistent, and almost none
into the two things its own limitations page says are unknown: whether the
structure beats a plain notes folder, and whether anyone but the author can
run it. Both have been ranked first since June and neither has moved. The
risk is not that the framework is wrong. It is that it becomes a very
thoroughly reconciled record of its own construction.

## 1. What this is, and whether the public face says so

It is a record-keeping discipline for one operator and their agents: markdown
files with typed frontmatter in git, a Python checker that refuses malformed
or dangling records at commit, and a rule that changing a record others
depend on raises a persistent question over its dependants. Around that core
sit a session-start digest, session-end rituals, decision records pinned to
commits, and a growing layer for agents taking turns across machines.

The README says most of this truthfully. "What is claimed, and what isn't"
(`README.md:208-229`) and `docs/limitations.md` are the best pages in the
repository. Three places where the face runs ahead of the default:

- **The demo shows a refusal a new workspace does not get.** The sample
  session reads "The commit was refused: seven records rely on it"
  (`README.md:56`). The gate blocks only at the framework root; every other
  repository reports unless its schema opts in (`tools/markdownllm/cli.py:766`,
  `docs/toolbox.md:169`). The prose is careful ("wherever the gate is set to
  block"); the demo and "Nothing a later session relies on changes silently"
  (`README.md:30`) are not. A newcomer's first workspace will print a line and
  commit.
- **"Production-ready"** is answered with "runs daily across more than a dozen
  private workspaces" (`README.md:266`). True, and all one author's. The
  sentence that matters is thirty lines up under "Not yet shown".
- **The tagline** ("The record that becomes what training is for a model")
  tells a stranger nothing. The bold line under it does the work.

## 2. The central claim

Principle 9 claims that a record kept this way lets an agent arrive knowing
where the work got to, and that this is what no surveyed system supplies.

**What supports it.** Daily use by the author. Two recorded instances of a
session predicting the operator's choice from the record. The framework's
own history, which is legible. A field survey showing others do not attempt
the same thing.

**What does not.** There is no comparison. The eval record holds one cell:
one small model, the framework condition, a five-session heat-load
calculation fixture, five clean trials, 72.5% to 97.7% with a pooled 85.1%
(run record, "Variance"). Its own reflection says it establishes no
comparison and no causal role for the framework. The losses are arithmetic
and clause-reading errors carried forward. That measures whether a small
model recomputes figures correctly across sessions. It is a long way from
"knows what is open, what was decided and why".

**Is the programme on course? No, for three reasons.**

- **The notes-folder arm was withdrawn.** The 2026-11-08 ruling removed
  structure-against-bare along with the model-tier question (run record,
  "The cycles after it"). The remaining cycles ablate surfaces inside the
  framework. They can show which part matters, never whether the whole beats
  the cheap alternative. The README still lists that comparison as the thing
  not yet shown, and `docs/limitations.md` calls it "designed and not yet
  run". Nothing on the schedule runs it.
- **The baseline cannot detect modest effects.** A standard deviation of 9.5
  points at n=5 means only a large effect separates. The reflection says so.
  Cycle 1 will most likely return "no visible difference", which will read
  as a finding and is not one.
- **Pace.** The backlog was created on 2026-06-27 with "every review ranked
  this first and none of it moved". Twenty-four weeks later there is one
  baseline cell. 44 of the last 347 commits mention the eval; most of them
  repair the runner.

**What would falsify the claim:** a notes folder with a hand-kept "where we
are" file doing as well on re-establishing open work after a gap; or a
non-author's workspace degrading into unanswered cues and stale status
within a month. Neither test exists.

## 3. Complexity budget

Counted at the pin:

| | |
|---|---|
| Specs and guides at the root and in `docs/` | about 37 files; the tiered specs alone are 148,975 tokens |
| Tier 0, every session | 14,596 tokens; AGENTS.md is 9,500 of them |
| Tool | 45 subcommands, 61 modules, 30,476 lines; tests 74 files, 28,374 lines |
| Coined words in the glossary | about 48 |
| Records under `things/` | 686, of which 343 are cues |
| Releases | 3.26 to 3.52 since August |

Principle 4 is "minimal core, emergent detail". The core is still small. The
periphery is not, and "deploy when felt" has in practice meant "felt by the
framework's own development".

**Where mechanism has outgrown need:**

- **The cue.** Half of all records are cues. 243 of 341 answered cues (71%)
  were ruled "not an inflection", close to the 78% the limitations page
  reported at 173. The narrowing has been a waiting card since October.
  94 cues were raised in the first nine days of December. Most are answered
  by the agent citing an earlier ruling. That is a mechanism mostly
  processing its own output.
- **The indexes.** `things/_index` was touched 843 times in ninety days and
  holds 288 KB of generated text. This week needed a custom merge driver so
  agent branches stop conflicting in it (`dda8691`). A cache that needs a
  merge driver at 700 records is costing more than rescanning 700 files.
- **AGENTS.md as a history book.** A large share of its 9,500 tokens is dated
  narrative about why a line changed. Every session pays for it. The entry
  file should be rules and routes; the stories belong in the changelog.
- **Draft specs that block commits.** `change-reconciliation.md` is at 1.13
  and `draft`, and it is the gate. `standing-watch.md` is `draft` at 0.13 and
  about 7,000 words. Status no longer tells a reader what is load-bearing.
- **The agent-to-agent layer.** `watch`, `seat`, `ticket`, `dispatch-payload`,
  `cloud`, `harness-event`, plus `peer-loops` (10,304 words, 56 open boxes,
  9 done). The operator's own words in that plan are "I feel like I'm
  babysitting my loop too much". It serves a multi-seat setup that only the author
  runs.

**Cut, merge or freeze:**

- *Freeze:* `standing-watch.md`, `operating-model.md`, `coordination-claim.md`,
  `thing-lifecycle.md`, the `peer-loops` plan, and the `cloud`, `mcp-serve`,
  `vault-map`, `bundle`, `publish` and `external-trust` subcommands. No new
  work until a second operator asks for one of them.
- *Move out:* `explorer/` (8,569 lines, parked) and `integrations/openclaw/`
  into their own repositories. They widen the public surface for no reader.
- *Merge:* `read.thing.md`, `write.thing.md` and `validate.thing.md` into
  `thing.md`; `example-things.md` and `reasoning-lenses.md` into the domain
  guide. Collapse `touchpoints`, `cascade` and `candidates` under `cues`.
- *Narrow:* raise a cue only when the diff touches a line a dependant
  cites, or the frontmatter fields dependants read. Target under 30%
  "not an inflection".
- *Halve:* AGENTS.md, to about 4,500 tokens.

## 4. Trajectory

File touches by area, 2026-09-09 to the pin (347 commits):

| Area | Touches |
|---|---|
| `things/_index` + `things/cues` | 1,246 |
| `tools/markdownllm` + tests | 385 |
| `things/plans` | 254 |
| Root specs | 211 |
| `evals/` | 160 |
| `docs/` | 138 |

Onboarding words ("onramp", "setup", "scaffold") appear in 19 commit
subjects; "cue", "gate", "reckon", "seat", "ticket", "watch" and "index" in
well over 100. The plan for the non-author route
(`operator-seat-and-harness-native-onramp`) is paused with 22 boxes open and
1 done. `cold-test-condition-a`, a one-sitting test of the public face, has
been `not-started` since 2026-10-22.

**Circular or sprawling:**

- The conformance roadmap: 9,529 words written from 2026-11-18, cancelled
  2026-12-03 with 44 boxes open. Two weeks of planning for two built items.
- `peer-loops`: designed, re-cut after the operator stepped back, still
  mostly open.
- `substrate-review-consolidated-remedy-2026-08-20`: 55 open boxes, paused.
- Sixteen plans marked `completed` still carry unticked boxes. The checkbox is
  not the record of completion, and nothing says what is.
- Reviews. There are 29 files in `reviews/`. Commissioning a review is the
  most reliable habit in the record, and acting on the top finding is the
  least: the eval backlog says so about itself.

The 2026-12-03 ruling to drop unfelt work is the right instinct. It was
applied to one plan.

## 5. Adoption

Could a non-author use this? One has, and lost ninety minutes to vocabulary
(`docs/limitations.md`). The 20-minute setup is a real improvement: one
sentence, then leave it. But no stranger has gone from the public repository
to a validated commit on record.

**The single biggest barrier is that the framework is still shaped as the
author's estate.** A newcomer clones the whole specification repository,
with its 686 internal records, 29 reviews and 45 subcommands, and makes
their workspace inside it. The install is ten lines of pinned-commit and
checksum shell. The product a stranger wants is `pip install`, one command,
and a folder of their own. Everything else is second to that.

## 6. Risks

- **The floor's correctness.** The mechanical checks look sound and well
  tested by volume. The weak point is the gate's meaning: it checks that a
  cue exists, not that the walk was done. A resolved conflict in the record
  says exactly this. With agents closing 71% of cues as non-events, the
  operator is trusting the agent's reading at the one place the framework
  says a model must not settle things alone.
- **Windows and tooling.** Three CI red streaks from line endings, a
  PowerShell launcher, a bash launcher, an interpreter probe, and an eval
  trial voided by a CRLF hash. The author's main machine is the fragile
  platform, and each fix is bespoke.
- **Single operator.** Every ruling, every eval evening, every release is
  one person. The record documents this well and does nothing to reduce it.
- **Harness dependence.** The blocking hooks, `/orient` and the choice
  prompts are Claude Code features. Three of five registered adapters bind
  session start only. "Vendor agnostic by contract" is accurate, and in
  practice the full experience exists on one product, whose 10,000-character
  hook cap already forced a redesign.
- **Privacy.** The public repository carries the framework's entire working
  record, and the disclosure check depends on a local, ignored terms file.
  It was absent in this worktree, so the check was a silent no-op for this
  commit. A fresh clone or an agent worktree commits unguarded. The record
  also contains operator quotes and personal detail about early
  onboarding, harmless today and still more than a public
  framework needs.

## 7. Next moves, ranked

1. **Put a stranger through the public repository.** Run
   `cold-test-condition-a`, then one human who is not the author: install,
   one sentence, a week of use, no coaching. *Done:* a committed record of
   where they stopped and what they asked. Everything about adoption is
   guesswork until this exists.
2. **Restore the notes-folder arm and change the fixture.** One comparison:
   the framework against a plain folder with a hand-kept status file, on a
   task that scores re-establishment of open work after a gap, at n of 10 or
   more. *Done:* a number on the README under "Shown" or "Not shown". Stop
   ablating until the whole has been shown to matter.
3. **Narrow the cue and settle what the gate promises.** *Done:* under 30%
   "not an inflection" over the next 100 cues, and a new workspace either
   blocks by default or the README demo shows a report.
4. **Split the product from the workshop.** A pip-installable tool, a small
   public repository of specs and guides, and the framework's own plans,
   cues, insights and reviews moved to a private workspace that uses the
   tool like any other. *Done:* a newcomer's clone contains nothing about
   the framework's own history, and the privacy risk above is gone with it.
5. **Halve Tier 0.** *Done:* `mdllm tokens` reports Tier 0 under 8,000.

## Three things to stop

1. **Stop commissioning reviews.** There are 29. The top finding has been
   the same since June. The next review should be a stranger's.
2. **Stop building for the second seat.** Freeze the watch, ticket, seat and
   peer-loop work until someone other than the author runs two seats.
3. **Stop writing the history into the rules.** Dated accounts of why a line
   changed go in commits and the changelog, never in AGENTS.md, spec bodies
   or help text.

## Repeats

Read from file names in `reviews/` only, after the draft: earlier reviews
cover a critical comparison with the field (2026-10-17), a documentation
audit (2026-10-20), a holistic substrate review (2026-10-21) and a substrate
examination (2026-10-24). Findings 2 and 5 almost certainly repeat them; the
eval backlog says every review since June ranked evidence first. I did not
open them, so I cannot say which of the rest is new.
