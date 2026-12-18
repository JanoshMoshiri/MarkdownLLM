---
id: shared-domain-failures-are-a-framework-signal-without-a-path
type: insight
status: active
version: 1.1
created: 2026-08-05
confidence: high
origin: stated
source: human
tags: [membrane, estate, upward-signal, diagnosis, porch]
linked_things:
  - id: divergence-is-an-unrouted-decision
    relation: references
    notes: "The unrouted decision here is a diagnosis: N domains routing the same divergence locally IS the evidence it was never theirs to route. The verdict 'framework problem, not domain problem' currently has no surface on which to form."
  - id: a-check-that-always-fires-teaches-the-operator-to-ignore-it
    relation: complements
    notes: "Same family, opposite direction: that insight is about signal travelling down (framework → operator) at the wrong moment; this one is about signal that cannot travel up (domains → framework) at all."
  - id: framework-upward-signal
    relation: references
    notes: "The plan that held this insight's buildable sketch. Folded in here 2026-12-03 and completed: the doctrine constraints, the sketch, the deploy trigger and its open phases now live in this body."
disposition: keep-active
disposition_reason: "Promotion is weighed at the retrospective, owed since 2026-10-17 and offered 2026-12-18; not decided at an orient-only close"
settles_when: 2027-01-08
---

# Shared domain failures are a framework signal with no path to the framework

## The Insight

When several domains hit the **same** problem independently, that coincidence
is itself a verdict: the problem is the substrate's, not any domain's. The
2026-08-05 re-sweep found the pattern three times in one week — the
`git: branch` config lie (fixed in three domains, then reborn in a newborn
because the scaffold default was never corrected), the empty disclosure
boundary (11 of 13 domains, inert), and the framework's own prompt-contract
fields flagging a domain 24 times. Every instance was handled *locally*,
sometimes repeatedly, until an estate-wide pass happened to see them
side-by-side.

The operator's retraction, stated 2026-08-05: the framework probably **does**
need a consume side — a way to receive problem information from its domains —
"if that information could have got to the substrate, there would have been a
clear verdict that something needed to be done, and it was a framework
problem, not a domain problem."

## Why this is not a new mechanism

The pieces exist. Domains can expose insights on their faces; the framework
can consume across the porch (the divergence primitive arrived exactly that
way, verified triple and all); `triggers --estate` and `estate-check` already
batch per-domain reads at the operator axis. What is missing is only the
**aggregation read**: nothing compares findings *across* faces to notice that
the same friction appears in N places. The re-sweep also showed the path
failing at both ends today — a `framework_promotion: candidate` sat 35 days
unrouted partly because it was never `exposed`, so no membrane path existed
even for a willing consumer.

Doctrine is untouched: producers still never learn their consumers; the
framework consuming domain faces is an ordinary consumer act; the direction
of the membrane stays a ruling. This is spec-when-foreseeable territory —
the sketch below (carried from [[framework-upward-signal]], folded in here
2026-12-03), and it deploys when felt.

## The felt evidence

Three independent rediscoveries of one defect class in a single week, each
paid for separately. The next one is the trigger.

## The sketch (folded in 2026-12-03 from `framework-upward-signal`)

On the operator's approval of 2026-12-03 the plan that held this insight's
buildable sketch was closed and its content moved here, so the why and the
how sit in one place. Nothing was dropped.

**Doctrine constraints — all standing rulings kept.**

- **Producers never learn consumers.** `who_i_know` stays empty; nothing
  here gives any workspace an outbound address book.
- **Consumption is the consumer's act.** The framework reading workspace
  faces is an ordinary porch consume — the divergence primitive already
  arrived that way, triple-pinned and human-verified.
- **Batching is never an index.** Whatever aggregates is ephemeral stdout at
  the operator axis, like `triggers --estate` — never a committed registry
  of workspace state in the framework repo.
- **Workspace names are workspace state.** The aggregate read happens
  locally; its committed residue, if any, uses role-descriptors.

**The sketch (spec-when-foreseeable; deploy-when-felt).**

1. **Workspaces offer frictions the way they already offer everything:
   exposed things.** A workspace that hits what it suspects is a substrate
   problem exposes the insight or conflict on its face — the existing
   `framework_promotion: candidate` convention, made routine rather than
   exceptional. The write-time exposure question (v3.27.0) is the natural
   prompt. Practice only; nothing to build.
2. **The estate read gains an aggregation line.** `estate-check` (or a
   sibling `--frictions` view) reads the faces it already reads and rolls
   up candidate/friction things across sources — "same tag or near-same
   title offered by two or more workspaces" is one advisory line, not a
   scoring engine.
3. **The verdict stays human.** The roll-up names the coincidence; routing
   it (framework fix / workspace fix / coincidence) is the operator's,
   recorded as a decision when taken. No auto-promotion is ever built.

**Deploy trigger (pre-agreed 2026-08-05).** The next
same-problem-in-N-workspaces rediscovery — one more instance of paying for
the same lesson twice — is the signal to build step 2. Step 1 needs no build.

**The trigger has fired, twice, and no build followed.** On 2026-08-08
`cowork-integrity-estate-sweep` found the same defect class independently in
three workspaces of one deployment in a day, recorded that the trigger fired,
and left un-parking to the operator. On 2026-08-27
`estate-retrospective-synthesis-2026-08` (Finding 7) recorded it again: a
framework defect found and routed upward in a workspace reached the substrate
only seventeen days later, by chance; that synthesis was itself the
aggregation read run once by hand, and it queued the verdict on whether such
a read becomes a standing beat. On 2026-10-20 the reckoning noted that part
of step 2's read now exists mechanically — `mdllm reckon` bands disposition
per workspace and the session-start digest carries the rate — so the
remaining gap is the upward route for a workspace-side finding.

**Still open, carried from the plan's phases:**

- [ ] Phase 0 — practice only: route the stranded candidate (the
      `observation-is-a-distribution` insight: expose it at its workspace,
      consume-or-decline at the framework) as the path's first deliberate
      exercise since the divergence import.
- [ ] Phase 1 — the aggregation line in the estate read, beyond what
      `reckon` already bands (build on the deploy trigger, not before; the
      operator's call whether the 2026-08-08 and 2026-08-27 firings count).
- [ ] Phase 2 — walk the dark region: `operator-guide` and
      `estate-mechanics` describe the upward path; `retrospective.md`'s
      estate radius cites it.
