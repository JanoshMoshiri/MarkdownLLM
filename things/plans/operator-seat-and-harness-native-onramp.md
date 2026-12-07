---
id: operator-seat-and-harness-native-onramp
type: plan
status: paused
version: 1.6
created: 2026-09-06
session: 2026-09-06
priority: high
tags: [onramp, seat, accessibility, adapters, explorer, vocabulary, cowork, claude-code, perplexity]
linked_things:
  - id: harness-native-onramp-supersedes-desktop
    relation: implements
    notes: "The decision this plan carries forward; ratified by the operator 2026-09-06."
  - id: the-onramp-is-the-operators-own-sentence
    relation: informs
    notes: "Governs every phase: the operator's sentence is the input; no substrate vocabulary reaches the seat; what the operator learns is the seat's four ideas."
  - id: an-attestation-bound-to-a-whole-tree-hash-is-terminal-by-construction
    relation: references
    notes: "Phase 1's Explorer increment reseals evidence last — the ordering that insight learned the hard way."
  - id: closed-loop-operating-state
    relation: references
    notes: "The seat is the loop's human half. The three triggers that fired 2026-09-06 all pointed at it; this plan is how someone other than the framework's author sits in it."
  - id: first-hour-guide
    relation: references
    notes: "Phase 5 gives it the persona it lacks."
  - id: a-surface-without-a-floor-accumulates-repairs-not-progress
    relation: informs
    notes: "Why nothing here is an application: every phase is a skill, a string change or a guide — forms the floor can read."
  - id: claude-code-cloud-first-session-2026-09-24
    relation: references
    notes: "Phase 3 route evidence for Claude Code on the web, and the clone defects Phase 2's silent bootstrap must survive."
triggers:
  - type: time
    condition: "2026-12-14 reached"
    action: "One chase, merged 2026-12-07 from two triggers that fired on the same date (2026-11-30) and both waited on the operator. Ask in one line, by this date: (a) the operator's ruling, pending since 2026-12-05, on whether onboarding is re-centred on the one-sentence scaffold flow (one plain sentence to an agent, which does the rest) — not decided by any agent; (b) whether the eval backlog has released this plan's slot (the eval programme was ruled to continue on 2026-12-05, continuity-across-surfaces-is-the-purpose-2026-11-23 v1.1); (c) the operator's own account of how scaffolding a workspace goes, which Phase 5 waits on — first-hour.md is not rewritten without it. Earlier, chase (a/c): Asked once more 2026-11-06 at the close; the operator: 'Not now'. Asked again at this date, in one line; first-hour.md is not rewritten without the account. Earlier: Paused with the plan 2026-10-17: the account is still owed, and asked for again when the slot comes back. Earlier: acted 2026-10-08 at the-reckoning Phase 3's close: Phase 5 still has no account recorded, so the operator was asked for it in one line. If none is recorded by this date, ask once more in one line; never rewrite first-hour.md without it. Earlier: answered 2026-09-23: the operator put this arc first (birth arc — onramp, guided scaffold, first-hour rewrite as one piece) ahead of the eval evening. It starts from his own account of how scaffolding a domain actually goes, which he said he would give. If Phase 5 still has no account recorded, ask for it in one line — do not rewrite first-hour.md without it. Earlier, chase (b): Asked 2026-11-06 at the close whether the eval backlog had released the slot; the operator: 'Not yet, keep it paused'. Ask again at this date. Earlier: Answered 2026-10-17 by the operator at the session close: the eval backlog takes the onramp's slot. Neither the Codex cloud route's first-hand record nor Phase 2's silent bootstrap had moved since 2026-09-26; the plan is paused. Ask at this date whether the eval backlog has released the slot. Earlier: re-dated 2026-09-26 after its first answer (onramp first — see Sequencing). Chase: has the Codex cloud route produced a first-hand record, and has Phase 2's silent bootstrap been started for any route? If neither moved, surface the wait plainly and ask whether the eval backlog should take the slot instead."
settles_when: 2026-12-14
disposition: keep-active
disposition_reason: "Paused 2026-10-17 on the operator's ruling at the session close: the eval backlog takes this plan's slot. Neither the Codex cloud route's first-hand record nor Phase 2's silent bootstrap had moved since 2026-09-26."
---

# Operator Seat and Harness-Native Onramp

Born 2026-09-06 from the reversal of the Desktop direction. The finding it
serves: a second onboarding session spent ninety minutes on steps that were
already mechanised, landed none of the substrate's vocabulary, and produced
the sentence that should have been the whole interaction — the domain by its
ordinary name, plus "today". This plan builds the translation from that
sentence to the machinery, and the rendering back.

Two constraints hold throughout. **Nothing here is an application** — every
phase is a skill, an adapter, a string change or a guide, and each lives in a
harness the operator already has. **Nothing here changes the substrate** —
domains stay ordinary Markdown/Git repositories, operable by any compatible
route, and no phase makes any of this mandatory for a valid Domain.

## Sequencing (2026-09-26)

The 2026-09-20 chase asked which goes first — this plan or the eval backlog.
The operator delegated the call to the framework agent ("do what you think is
best"). **Onramp first**, on three grounds: the operator is building the Codex
cloud route now, so the plan has a live consumer the backlog does not; the
first cloud session showed the silent bootstrap cannot be silent over a
degraded clone, and that prerequisite has just landed in the floor
(`clone_depth`, estate-sync repair); the eval backlog was unblocked on
2026-09-22 and loses nothing by waiting one chase. This is the agent's
sequencing judgement under delegated authority, overturnable by editing it.

## Phases

### Phase 0 — Record the freeze (product repository)

- [ ] The Desktop repository's README states: Engineering Preview, frozen at
      the issued 0.1.6 installer (`commit:e9b0032946fcabec721cf6b1c6ce48b7e2f386df`);
      the API-key route loads but does not send; setup-journey, discovery,
      registry-identity and subscription-route requirements retained as input
      to this plan. A write in that repository — a separate act.

### Phase 1 — Explorer vocabulary pass (0.4.3 → 0.4.4)

- [ ] Inventory the user-facing strings: "substrate", "source files", and
      their kin — the words the operator reported as impenetrable.
- [ ] Replace with ordinary words. Working proposal: "MarkdownLLM" or "the
      framework" where "substrate" appears as a source name; "files", or the
      domain's own name, for "source files". Keep "memories" and "skills" —
      those land.
- [ ] UI strings only. No behaviour, boundary, API or packaging change.
- [ ] Reseal evidence last, in one pass, against the finished tree.

### Phase 2 — The intent sentence

- [ ] Collect the trigger phrasings from real operator language — "I want to
      work on X today", "let's do X", "what's going on with X" — gathered,
      not invented.
- [ ] The skill resolves X to a domain repository, runs the bootstrap
      silently (clone-or-sync, refresh against the current framework,
      floor, session-start), and hands over to the seat rendering.
      *Prerequisite landed 2026-09-26:* a fresh harness clone is shallow and
      upstream-less; estate-sync now repairs both and doctor/session-start
      name what it could not — "silently" is safe only over a whole clone.
      Still open for every cloud route: `.boundary-terms` never arrive with
      a clone, so the disclosure boundary is off until the bootstrap
      supplies them from a secret.
      *Codex Cloud adapter, 2026-09-27:* the reviewed manifest can provision
      an ignored boundary file from an explicitly named persistent variable;
      Linux fixtures exercised it. Actual Codex Cloud agent delivery and cache
      handling remain for the first live task.
- [ ] Refresh is part of the sentence, never a separate step. The manual
      substrate update was the ninety minutes.

### Phase 3 — Routes

- [ ] Claude Code: skill or plugin; execution evidence recorded.
- [ ] Cowork: extend the existing `spin-up-domain` bootstrap skill; evidence
      recorded.
- [ ] Codex cloud: the route the operator is building (2026-09); the Claude
      Code cloud record is the template for its first-hand evidence —
      entry, lifecycle, runtime, and what the fresh clone lacks. The adapter
      now passes isolated multi-repository Git fixtures; the real route still
      needs its first working-agent run.
- [ ] Perplexity: probe first — can it receive the entry contract and
      operate Git on the operator's behalf? Record the result either way.
      No route claim until the probe earns it.
- [ ] Each route's row in `interface.md` updated from its evidence, never
      ahead of it.

### Phase 4 — The seat rendering

- [ ] Orientation in the operator's words: the domain's name, "today",
      "since you were last here", "needs your ruling" with the evidence
      pinned. The four trigger buckets stay apart — fired, upcoming,
      horizon, your judgement — because collapsing them manufactures strain.
- [ ] Zero substrate vocabulary on the seat: no domain, session, harness,
      refresh, kernel, tier, estate, floor.
- [ ] Rulings flow back as commits under the existing conventions. The
      operator never sees Git; the record is still Git.

### Phase 5 — The persona

- [ ] `first-hour.md` gains the domain-expert newcomer: the four seat ideas,
      in ten minutes, before any tool — the agent writes things down in
      files you can read; nothing is real until it is committed and you can
      always see what changed; the agent proposes and some things only you
      can rule on; what you rule on accumulates.
      *2026-09-22, the operator on the live guide: "I don't like the first
      hour file at all — it doesn't quite roll that way when you scaffold a
      domain, from my experience." Read against the tool, three divergences:
      the guide has the agent design before birth, where `scaffold` births
      first and then prints the semantic half; it never names the session
      gate a scaffolded domain is born with (`strict` — the next commit needs
      `session-start`); and minutes 0–15 are developer onboarding, the wall
      the 2026-09-06 partner session hit. The rewrite is written from his
      account, as the script of the route — not from this reading.
      Sequenced first on 2026-09-23, with the guided birth
      (`scaffold-carries-the-universal-workflow`) as one arc.*

## Gates — the human's, listed, never worked around

- Publication of any skill, plugin or adapter.
- Trust grants for any route that runs Git on the operator's behalf.
- The Perplexity route claim.

## Stop condition

Phases 1–5 done or gated. This plan does not resume Desktop work, the
white-label increment, or Explorer hosting; those are dispositioned by the
decision it implements and stay where they are.
