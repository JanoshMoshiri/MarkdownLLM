---
id: drop-what-was-not-felt-2026-12-03
type: decision
status: made
version: 1.2
created: 2026-12-03
session: 2026-12-03
decided_by: human
confidence: high
origin: stated
exposed: false
tags: [roadmap, conformance, metabolism, deploy-when-felt, clearing, publication, authority, peer-loops, consolidation, board, amended]
informed_by:
  - id: conformance-roadmap
    commit: e4ceeca676772770c429da2052256e2f7100b0e6
  - id: every-spec-stays-and-gauges-come-before-clearing-2026-11-23
    commit: e4ceeca676772770c429da2052256e2f7100b0e6
  - id: conformance-phases-publish-themselves-2026-12-01
    commit: e4ceeca676772770c429da2052256e2f7100b0e6
  - id: peer-loops
    commit: e4ceeca676772770c429da2052256e2f7100b0e6
linked_things:
  - id: every-spec-stays-and-gauges-come-before-clearing-2026-11-23
    relation: supersedes
    notes: "That ruling held that nothing in the record is cleared by hand until the gauges exist to clear it. It was the conformance roadmap's bet, dated for review on 2027-01-31. The work it rested on is dropped, so the bet goes with it."
  - id: conformance-phases-publish-themselves-2026-12-01
    relation: supersedes
    notes: "The standing grant for conformance phase work to push the framework root so CI could run. With the phases gone it ends. Pushing the framework root is the operator's word only again."
  - id: the-remaining-phase-0-rulings-2026-11-26
    relation: supersedes
    notes: "Added 2026-12-03 on the operator's ruling. Its 2027-01-31 bet and rule 11, guidance retired by the gauges and never by hand, contradict point 6 here; its order of work names phases that no longer exist."
  - id: out-of-reach-is-ci-now-signing-ends-phase-1-2026-12-01
    relation: supersedes
    notes: "Added 2026-12-03 on the operator's ruling. It reasons from the ended push grant and orders a cancelled phase. The signed seat it carried is back in peer-loops Phase 5, unscheduled."
  - id: conformance-roadmap
    relation: informs
    notes: "Cancelled by this ruling, not parked. Phase 1 items 1 and 2 stay built."
  - id: peer-loops
    relation: informs
    notes: "The alert for a loop that goes quiet or runs past its budget is felt, so it returns to that plan as an item in its own right. The operator's signed seat returns there too, unscheduled."
---

# Drop What Was Not Felt

## Context

The conformance roadmap (`conformance-roadmap`) had ordered the framework's
forward work since 2026-11-18. Two of its pieces were built, both in
Phase 1: the watcher refuses a remote head that fails the floor (`c630d1f`),
and the git gate asks the cue question and the session-end close for every
hand (`bce490b`, `4d8da05`), reporting in the workspaces and blocking at the
framework root. The rest was planned and not built. Item 3's acceptance
check had been drafted and was waiting for approval.

On 2026-11-23 the operator had ruled that nothing in the accumulated record
is cleared by hand until the gauges exist to clear it
(`every-spec-stays-and-gauges-come-before-clearing-2026-11-23`, point 4). On
2026-11-26 that bet was dated for review on 2027-01-31. On 2026-12-01 a
standing grant let conformance phase work push the framework root so its
CI could run (`conformance-phases-publish-themselves-2026-12-01`).

On 2026-12-03, in chat, the operator dropped the conformance plan entirely,
and said it is not to be parked:

> "When the pain comes and when you feel it, it's the time to scope it."

On the earlier ruling:

> "I think we should change the ruling that I made before, because that
> ruling was based on some work that's now been dropped. And that piece
> that's important, we should pull out."

"The ruling I made before" is the 2026-11-23 decision above. "The piece
that's important" is the alarm for when an agent-to-agent loop goes quiet
or runs past its budget. `peer-loops` had moved it into conformance
Phase 6.

## Decision

1. **Drop what wasn't felt.** A plan, phase or item whose problem nobody
   has felt is dropped. It is not parked, and nothing waits to resume it.
   *(Amended later the same day for every plan but the conformance
   roadmap — see Amendment 2026-12-03 below.)*
2. **Scope it fresh when the pain comes.** If a dropped piece's problem is
   felt later, it is scoped then, from that pain, in its own plan. Nobody
   picks up the old text and carries on.
3. **Built pieces that fix a felt problem stay.** Dropping a plan does not
   unbuild what it built.
4. **The conformance roadmap is cancelled.** Phase 1 items 1 and 2 stay
   built. Item 3's drafted check, never approved, is deleted
   (`tools/tests/test_conformance_phase1_remote_backstop.py`). Everything
   else in the plan is dropped.
5. **The felt piece is pulled out.** The alert for an agent-to-agent loop
   that goes quiet or runs past its budget goes back to `peer-loops` as an
   item of that plan, with no pointer to conformance.
6. **Clearing by hand is allowed.** This supersedes
   `every-spec-stays-and-gauges-come-before-clearing-2026-11-23`. The record
   is no longer held as a test for gauges that will not be built.
7. **The conformance publication grant ends.** This supersedes
   `conformance-phases-publish-themselves-2026-12-01`. Pushing the
   framework root goes back to the operator's word only. Agents commit and
   stop.

## Consequences

- `conformance-roadmap`: status `cancelled`, its two triggers removed, a
  dated note at the top of the body; the rest is kept as history.
- `peer-loops`: the loop alert is its own item. Phase 5, the operator's
  signed seat, returns there unscheduled, and whether it is felt is decided
  when `peer-loops` itself is trimmed.
- Six plans held `keep-active` under the superseded ruling's point 4
  (`closed-loop-operating-state`, `estate-workflow-derivation`,
  `substrate-native-a2a`, `the-record-holds-unattended`, `the-seat`,
  `workflows-emerge-from-use`). Their hold reasons now say the ruling is
  superseded. Whether each plan is felt is read when it is trimmed.

## Not Decided Here

- **The rest of the superseded ruling.** It also said that the eval gates
  nothing, that every specification stays, and that tested specifications
  are told apart from hypothesised ones. Those points fall with it as a
  record; none is re-ruled here, and no specification is dropped by this
  decision.
- **The other decisions made under the roadmap** stay `made` and are left
  for the operator to read:
  `the-entry-file-opens-with-what-the-domain-is-for-2026-11-23`,
  `continuity-across-surfaces-is-the-purpose-2026-11-23`,
  `the-gate-is-git-the-harness-is-convenience-2026-12-02`.

## Later The Same Day

On 2026-12-03 the operator ruled on the two decisions this record had left
`made` and owed: "let's just change the ruling straight away because we can
see that things have moved on." Both are superseded by this decision:
`the-remaining-phase-0-rulings-2026-11-26` (its 2027-01-31 bet and rule 11
contradict point 6) and `out-of-reach-is-ci-now-signing-ends-phase-1-2026-12-01`
(it reasons from the ended grant and orders a cancelled phase).

## Amendment 2026-12-03 — Consolidate, Do Not Drop

Later on 2026-12-03 the operator corrected how points 1 and 2 were being
read. They had been applied as "drop the plans that are stale or off the
priorities he had named". He said not to drop them: "I don't want to lose
any of them." The priorities he had given were "just the things in my head
at that time", not a cut list. And he named the way forward: "What I want is
to work systematically through the work that's on the board." Consolidating
plans that carry the same work is fine.

So, from this amendment on:

1. **The conformance cancellation stands.** Point 4 is unchanged: the
   conformance roadmap is cancelled, its built pieces stay built, and so
   do points 3 and 5–7.
2. **No other plan is dropped for being stale or for being off the named
   priorities.** Not being felt yet, or not being on the list in someone's
   head that day, is not a reason to lose the work.
3. **Plans are consolidated without loss.** Where two plans carry the same
   work, one is the carrier. The merged plan is not deleted: it gets
   `status: completed`, a version bump and one dated Log line naming its
   carrier. The carrier gets every open box, wait and useful evidence
   pointer as a new section, with a link back; long evidence may stay in
   the old file behind a pointer. The four folds approved the same day
   (`7326abc`, `c4c7533`, `2615f08`, `4e826f5`) follow this rule.
4. **The work is walked systematically from the board.** What to do next is
   read from the board, item by item, not from a list held in mind on one
   day.

Points 1 and 2 above keep their text as the record of what was first
ruled. For any plan other than the conformance roadmap they are read
through this amendment.

**Not re-ruled here.** The closes in `6b3ec02` (eight plans completed, and
`the-seat` and `substrate-native-a2a` folded into `peer-loops`) were made
under the first reading and stand as made. The items their Log lines list
as dropped are still in those plans' bodies as unchecked boxes, so nothing
is lost. Whether any of them goes back on the board is read when the board
is walked.
