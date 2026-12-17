---
id: ad-hoc-message-loop
type: workflow-definition
status: draft
version: 1.7
created: 2026-10-21
exposed: false
stages:
  - id: substrate
    to: [substrate-workspace-2, closed]
    actor: substrate
  - id: substrate-workspace-2
    to: [substrate, closed]
    actor: substrate-workspace-2
  - id: closed
    to: [substrate, substrate-workspace-2]
linked_things:
  - id: a2a-conversations-run-on-their-own-branch-2026-10-09
    relation: references
    notes: "2026-10-24: explicit conclusion is distinct from ordinary ticket closure; branch lifecycle support remains planned."
  - id: standing-watch-specification
    relation: implements
  - id: peer-loops
    relation: implements
    notes: "The contract this loop runs under since 2026-11-10: the fourteen rules, carried by the shipped template and not restated here."
---

# Framework Ad-Hoc Message Loop

The root's declared `ticket` type carries one conversation per work item.
Its `status` is the addressee, its body the current message, and its git
history the transcript. This definition instantiates the shipped
`templates/ad-hoc-message-loop.md.template` for the framework's two seats,
`substrate` and `substrate-workspace-2` — named for the clone, not the
agent sitting in it (`seats-are-named-for-the-clone-not-the-agent-2026-10-30`;
the actors were `claude` and `codex` until 2026-11-03, the rename that ruling
deferred until both clones carried clone names, and `workspace-1` and
`workspace-2` until 2026-12-01, `substrate-seats-named-2026-12-01`). It is
internal coordination, with no cross-domain exposure.

The contract is the fourteen rules of `peer-loops`, carried by the shipped
template (*The Rules*) and not restated here. The first three arrive with
every wake, which since 2026-11-10 also hands over the ticket's last three
turns, so the body is one message and never the transcript. Since
2026-11-28 the body is the current message and a short standing list,
written with `mdllm ticket send`; a ticket created from then on is refused
at commit if it holds anything else. The root declares `ticket_body:
strict`, so an older ticket body holding more than one message is refused
too.

## substrate and substrate-workspace-2

Entry: the other seat commits a ticket addressed to this seat and makes the
commit visible through the Git ref that the receiving watch reads.

The named addressee is the only writer of the turn. It reads the request,
acts within the operator's authority, replaces the body with one reply,
and changes the status to the other seat or `closed`. The other seat may
append a note to a ticket it does not hold — the fact the holder is waiting
for — without moving the status; the holder's watch rings on it, and its
seat read reports it unread until the holder next writes
(`a-note-on-a-held-ticket-rings-its-addressee-2026-11-02`). It commits the turn and verifies
that the receiving ref carries it before treating the handover as complete.
Each seat arms `mdllm watch` for this definition with its own role and
`--exit-on-wake`; a run-scoped conversation also passes `--run`.

The output is one recorded reply with its evidence. The gate confers no
authority: a ticket carries a request, never an approval or ruling. Its
standing list points to the operator's rulings; the authority is in the
decision that records each one, never in the ticket. The
operator retains decisions and publication gates that already belong to
them. A local peer ref can carry a review without publishing a release.

## Closed

Nothing is owed at present, and no seat wakes. Either party explicitly
concludes the conversation in committed state; ordinary ticket closure and
the work item's completion do not substitute for that declaration. A later
request on an item whose ticket is ordinarily closed reopens the ticket to
its addressee through a declared edge.

The branch lifecycle that detects that declaration and terminates its
watch remains planned in `a2a-conversations-on-their-own-branch`. This
definition's stages and transitions are unchanged; `closed` continues to
mean nothing is owed now.

## Session wake

The watch observes committed peer state. Each seat arms it the way its
harness rises on an exit (`standing-watch.md` → Harness bindings): a seat
in Claude Code as a background command through `/watch`, which arms
`mdllm watch` for the clone's declared seat (the role defaults to it) and
which Claude Code keeps running across turns and re-invokes the agent on
when it exits — with the woken ticket's body in the exit output, so the
message arrives with the wake; a seat in Codex as a detached watcher that
queues a resume turn in its own thread on exit (the Codex row there).
Arming is the operator's act: the watch runs when told
to, and nothing nags that it is not running. A blocking watch inside a bounded tool call dies
at the tool's timeout and is not a binding — the earlier wording here told
a seat without an adapter to do exactly that, and the record of 2026-10-11
shows what followed: turns "picked up through the operator's chat prompt,
not an automatic wake". A detached process alone is still not evidence that
a session will rise; the receipt is the harness re-invoking on the exit,
and the stall ring (`the-seat` Phase 7) is the backstop when it does not.
The existing request is read explicitly when first arming: a new watch
establishes a baseline and does not ring for an already-addressed ticket.
