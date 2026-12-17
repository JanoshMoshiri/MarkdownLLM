---
id: operator-seat-and-harness-native-onramp
type: plan
status: paused
version: 1.8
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
    notes: "Phase 5 gives it the persona it lacks. The file moved from docs/first-hour.md to docs/quick-setup.md on 2026-12-08; the id stays first-hour-guide because ten historical cues and a review pin it as their subject."
  - id: a-surface-without-a-floor-accumulates-repairs-not-progress
    relation: informs
    notes: "Why nothing here is an application: every phase is a skill, a string change or a guide — forms the floor can read."
  - id: claude-code-cloud-first-session-2026-09-24
    relation: references
    notes: "Phase 3 route evidence for Claude Code on the web, and the clone defects Phase 2's silent bootstrap must survive."
  - id: response-depth-control
    relation: supersedes
    notes: "Folded in 2026-12-07 where it serves the first session: D1 as the newcomer's default, 'show me why' as the only dial the first session needs, the consequence override, and its Phase 4 walk of first-hour. The persistent selector and the projection contract are not carried — see The Fold below."
triggers:
  - type: time
    condition: "2026-12-14 reached"
    action: "Answered (a) and (c) 2026-12-07 by the operator: onboarding takes the user through the simple one-sentence create, then a couple of lines saying it can be extended; first-hour.md was rewritten to it the same day (plan 1.6). Still ask (b) by this date. Earlier: one chase, merged 2026-12-07 from two triggers that fired on the same date (2026-11-30) and both waited on the operator. Ask in one line, by this date: (a) the operator's ruling, pending since 2026-12-05, on whether onboarding is re-centred on the one-sentence scaffold flow (one plain sentence to an agent, which does the rest) — not decided by any agent; (b) whether the eval backlog has released this plan's slot (the eval programme was ruled to continue on 2026-12-05, continuity-across-surfaces-is-the-purpose-2026-11-23 v1.1); (c) the operator's own account of how scaffolding a workspace goes, which Phase 5 waits on — first-hour.md is not rewritten without it. Earlier, chase (a/c): Asked once more 2026-11-06 at the close; the operator: 'Not now'. Asked again at this date, in one line; first-hour.md is not rewritten without the account. Earlier: Paused with the plan 2026-10-17: the account is still owed, and asked for again when the slot comes back. Earlier: acted 2026-10-08 at the-reckoning Phase 3's close: Phase 5 still has no account recorded, so the operator was asked for it in one line. If none is recorded by this date, ask once more in one line; never rewrite first-hour.md without it. Earlier: answered 2026-09-23: the operator put this arc first (birth arc — onramp, guided scaffold, first-hour rewrite as one piece) ahead of the eval evening. It starts from his own account of how scaffolding a domain actually goes, which he said he would give. If Phase 5 still has no account recorded, ask for it in one line — do not rewrite first-hour.md without it. Earlier, chase (b): Asked 2026-11-06 at the close whether the eval backlog had released the slot; the operator: 'Not yet, keep it paused'. Ask again at this date. Earlier: Answered 2026-10-17 by the operator at the session close: the eval backlog takes the onramp's slot. Neither the Codex cloud route's first-hand record nor Phase 2's silent bootstrap had moved since 2026-09-26; the plan is paused. Ask at this date whether the eval backlog has released the slot. Earlier: re-dated 2026-09-26 after its first answer (onramp first — see Sequencing). Chase: has the Codex cloud route produced a first-hand record, and has Phase 2's silent bootstrap been started for any route? If neither moved, surface the wait plainly and ask whether the eval backlog should take the slot instead."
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

## The ruling that centres this plan (2026-12-07)

The account Phase 5 waited for since 2026-09-22 arrived as a ruling. The
operator, on what onboarding should be: it should **"take the user through
the simple create and then explain in a couple lines that it can be
extended"**. Behind it, his own practice: he starts a workspace with one
plain sentence to an agent — the shape of "create a legal workspace for a UK
Ltd: contracts, NDAs" — and the agent does the rest: scaffold, schema, first
records.

So the flow every phase now serves is four beats:

1. **The sentence.** The operator opens the harness and says, in their own
   words, the workspace they want.
2. **The create.** The agent runs the birth (`scaffold`), writes the semantic
   half (types and statuses, the entry file — no skills of the workspace's
   own at birth since `skills-as-skills-2026-12-13`; the framework's own
   arrive with scaffold since
   `the-framework-ships-skills-for-its-own-operations-2026-12-17`) and the first
   records, committing as it goes; it asks only what it cannot know.
3. **The look.** The operator looks at what was made — the entry file, the
   schema, the records, the log — and corrects it in words.
4. **A couple of lines on extension.** More record types, workflows, linking
   workspaces — named and linked, not taught.

Anything the newcomer meets before the sentence that is not the install is a
regression against this ruling; anything taught before the look is too
early. The manual material (the floor demonstration, one whole session,
footnotes) stays, below the opening.

### Order of the remaining work, re-read against the flow

- **Phase 5 — landed 2026-12-07** as the first-hour rewrite: the opening is
  the four beats; the older walkthrough is kept below it. README's Get
  started aligned to the same sentence.
- **Phase 6 (new) — close the gaps between the sentence and the tool.** The
  next build. Listed below from a read of `scaffold` and the entry contract
  against every claim the new opening makes.
- **Phase 2 — the intent sentence** is the same flow's second day: "I want
  to work on X today" opens an existing workspace the way the birth sentence
  opens a new one. Unchanged in substance.
- **Phase 4 — the seat rendering** is what the operator sees at beat 3 and
  every day after; it now carries the folded depth control (below).
- **Phase 3 — routes** decides where the sentence can be said; unchanged.
- **Phase 1 — Explorer vocabulary** and **Phase 0 — Desktop freeze** do not
  serve the flow directly; they stay listed, last.

**2026-12-08, the operator — renamed and cut.** "First hour" goes: nobody
wants to spend an hour on this. The guide is now *The 20-Minute Setup* at
`docs/quick-setup.md` — the minutes live in the title, never the file name,
so the name cannot lie when the timing changes. The steps are install, open
the folder, one plain sentence, leave the agent to build; the newcomer is
never told to say "read AGENTS.md" except as the one fallback line for an
agent that does not pick it up on its own. Agents are named by vendor (Claude,
Codex, Gemini, GLM, Kimi), marked tested or expected per the README's
evidence. The floor demonstration, the whole-session tour and the footnotes
are cut — this supersedes the 2026-12-07 line above that kept the manual
material below the opening; one sentence keeps the differentiator. The guide
ends on the moment that sold it to him: describe a process you do, have the
agent turn it into a workflow, then have it walk you through it — then two
lines that it can be extended. The twenty minutes are the newcomer's own
time; the agent's unattended build is longer and the guide says so (a
one-sentence legal workspace took about 75 minutes, measured from its
transcript).

The plan remains `paused` in frontmatter: the ruling directed the onboarding
text, and it landed under the existing delegation; it did not release the
slot the eval backlog holds (the 2026-10-17 ruling). Whether Phase 6 starts
now is the operator's call at the next chase.

## The fold — response-depth-control (2026-12-07)

`response-depth-control` is folded into this plan where it serves the first
session, and cancelled as a separate plan. Carried here:

- **D1 is the default everywhere, a newcomer's first session included** —
  the report after the create is the conclusion: what was made, what needs
  the operator. The first-hour opening says so in plain words ("its reports
  stay short").
- **The per-turn ask is the only dial the first session needs** — "why did
  you set it up this way?" reaches the agent's working with no
  configuration (its Phase 2, the free selector). The first-hour opening
  names it.
- **The consequence override holds at every depth** — anything consequential
  or irreversible is stated in full however short the report.
- **Its Phase 4 walk** — first-hour describes the dial as part of the first
  session, not an advanced feature — is done by the same rewrite.

Not carried, and why: the projection contract in `interface.md` (its Phase 1)
and the persistent operator-local selector (its Phase 3) serve the steady
state, not arrival, and its own Phase 0 said a persistent setting is wanted
only if the per-turn ask proves insufficient. Its five open questions stay
recorded in its own file; if the per-turn ask is felt as insufficient on a
live seat, they reopen as a new plan from that evidence.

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
- [ ] Depth (folded from `response-depth-control`, 2026-12-07): the seat
      renders the conclusion by default; "why?" reaches the working per
      turn; a consequential or irreversible call is stated in full at every
      depth. No setting, no second rendering.

### Phase 5 — The persona

- [x] `first-hour.md` gains the domain-expert newcomer: the four seat ideas,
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
      *Landed 2026-12-07 from his account (the ruling above), first-hour
      v2.0: the opening is install once, open the harness, one sentence,
      watch the create, look at what was made, then a couple of lines that it
      can be extended. The four ideas survive as a footnote; the floor
      demonstration and the whole session stay below the opening. The
      2026-09-22 divergences are answered: design-before-birth is gone (the
      agent births, then fills the semantic half), and minutes 0–15 of
      developer onboarding are reduced to the install link. The session gate
      a newborn carries stays the agent's to meet, not the newcomer's to
      learn.*

### Phase 6 — Close the gaps between the sentence and the tool (next build)

Read 2026-12-07 against `scaffold` (`tools/markdownllm/scaffold.py`), the
entry contract and `domain-specification-guide.md`. Every claim the new
first-hour opening makes is true today; these are the places where it is true
only because the agent fills a gap by judgement, or where the operator's
described flow goes further than the tool.

- [ ] **The harness question.** `scaffold --harness` is never defaulted, and
      in an agent's non-interactive shell an omitted selection refuses — so
      the one sentence always costs a question ("which tool will you work
      in?") unless the agent names its own harness. Whether the agent may
      name the harness it is running in, as the operator's choice, is a
      ruling for the operator, not a build.
- [ ] **The semantic half has no script.** `scaffold` prints "still yours"
      (types, schema, skills, first things) and the domain guide's Step 3
      describes it; nothing turns *one sentence* into that half the same way
      twice. Candidate: a bound prompt (`templates/prompts/`) — sentence in;
      schema, entry file and two seed records out; ask only
      what cannot be inferred — following how `/orient` and `/end-session`
      are bound.
- [ ] **The newborn's session gate.** A scaffolded workspace is born
      `session_gate: strict`: the agent's second commit (the semantic half)
      needs `mdllm session-start` in the new folder first. `scaffold` prints
      it; the bound prompt above should carry it so the create never stalls
      on a refused commit in front of a newcomer.
- [ ] **No execution record of the sentence.** The operator's own births are
      the evidence that the flow works for him; no newcomer run is recorded.
      Record the first one (route, sentence, questions asked, what was made,
      anything that stalled) before any public claim beyond the first-hour
      text.
- [ ] **The install is still a terminal step.** The sentence is the whole of
      the create, not of the install. An agent-run install belongs with
      Phase 2's silent bootstrap, not here; first-hour says so in a
      footnote.

## Gates — the human's, listed, never worked around

- Publication of any skill, plugin or adapter.
- Trust grants for any route that runs Git on the operator's behalf.
- The Perplexity route claim.

## Stop condition

Phases 1–6 done or gated. This plan does not resume Desktop work, the
white-label increment, or Explorer hosting; those are dispositioned by the
decision it implements and stay where they are.
