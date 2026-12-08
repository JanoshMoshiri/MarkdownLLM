---
id: scaffold-declares-visibility
type: plan
status: paused
version: 1.3
created: 2026-08-04
priority: medium
tags: [scaffold, boundary, disclosure, birth, visibility, floor]
linked_things:
  - id: boundary-disclosure-check
    relation: extends
    notes: "That plan built the check and shipped it into every domain. This one addresses what it could not: the check is armed by a LOCAL file the scaffold ships empty, so eleven domains ran an installed, inert control for weeks."
  - id: agents-drop-mechanical-birth-steps-not-semantic-ones
    relation: informs
    notes: "The same class again. Filling the terms file is a semantic step left to the operator at birth, and eleven of thirteen births skipped it — not through carelessness, but because nothing at birth asked."
  - id: hook-enforcement-has-three-anchors
    relation: references
    notes: "The precise diagnosis: the git-fs anchor was installed everywhere and starved of input everywhere, so enforcement silently degraded to the interpretation anchor — which is exactly as skippable as no hook at all."
  - id: repeated-drift-promotes-a-fact-into-the-floor
    relation: references
    notes: "Eleven of thirteen domains is well past the second occurrence. The promotion the operator ruled for is at BIRTH, not as a running sensor — see The Ruling below."
  - id: scaffold-carries-the-universal-workflow
    relation: references
    notes: "Folded in 2026-12-03 and completed. Its guided-birth phases are carried under Folded In 2026-12-03: both plans are scaffold's semantic half, a question asked once at birth instead of a file left to be discovered."
  - id: universal-workflow-methodology
    relation: references
    notes: "Came with scaffold-carries-the-universal-workflow: the methodology a newborn workspace should arrive specialised for, not discover later."
  - id: operating-model-specification
    relation: references
    notes: "Came with scaffold-carries-the-universal-workflow: the composition doctrine a newborn workspace should be able to reach from its first session."
---

# Scaffold Takes Visibility Into Account At Birth

## The finding (2026-08-04)

An AI-attribution trailer kept reaching commit messages across the estate
despite a standing rule against it and a commit-msg hook installed in all
thirteen domains. The cause was not the framework version and not old commits:

**Eleven of thirteen domains had a `.boundary-terms` containing zero active
terms** — the scaffold's comment-only stub, never filled in. The stub says so
in its own text (*"Empty = the boundary check no-ops"*), so every one of those
domains ran a fully installed, entirely inert disclosure boundary.

The evidence is an unusually clean natural experiment:

| Repo | Term loaded | Last trailer | Still committing |
|---|---|---|---|
| `code-architect` | yes | 2026-06-30 | yes, weeks after |
| the regulated deployment | yes | 2026-07-10 | yes, weeks after |
| an overview domain | **no** | **2026-08-04** | that same day |
| framework root | yes | never — 0 of 406 | — |

Where the vocabulary is loaded the trailer stops dead and stays stopped. Where
it is absent it continued to the day of the finding. Estate-wide: 122 of 502
commits carry it, and the only repo with a populated file has none.

## The ruling (operator, 2026-08-04)

**No running sensor.** A "boundary installed but inert" check was offered and
declined. An empty terms file is a legitimate state for a domain with nothing
to protect, so the check would be Info-level noise across most of the estate —
and the framework already knows what a check that fires on healthy state does
to an operator's attention.

**Birth is the right place.** The gap is not that inertness goes undetected
later; it is that nothing at birth ever asks what this domain's boundary
is. A question asked once, at scaffold time, replaces a sensor that would ask
forever.

**Visibility is the missing input.** The operator's own triage, recorded
because it is the design input this plan needs:

- **Public repos genuinely need a disclosure vocabulary** — the framework root
  is public, and it is the one repo where the boundary is load-bearing.
- ~~**Externally-audited repos need one too** — a QMS domain may be read by an
  auditor, which is a disclosure surface even though the repo is private.~~
  **Withdrawn same day — the premise was wrong.** See *An auditor is not a
  disclosure surface* below.
- **Private, single-party repos mostly do not** — several domains hold work
  that only ever reaches people already inside the confidence, and there is no
  boundary for a term to cross.

So the file's contents are not a constant: they are a function of who can see
the repo, and nothing at birth has ever captured that.

## An auditor is not a disclosure surface (operator, 2026-08-04)

The triage above originally counted an externally-audited repo as needing a
disclosure vocabulary. The operator withdrew that on the same day, and the
correction is worth more than the claim was:

> **An auditor is an *authorised* reader.** Reviewing a QMS requires exactly
> the identifiers a disclosure list would block — who signed a document, which
> project it belongs to, which legal entity it concerns, which partner or
> third party is involved. Blocking those terms in that repo would be blocking
> the audit.

The boundary governs **unauthorised** eyes. Visibility and authorisation are
different axes, and conflating them produces protection aimed at people who
are entitled to see. The regulated deployment therefore needs **no disclosure
vocabulary today**, and its single-term file is correct rather than a gap.

**What would change it:** the domain begins holding a genuinely different data
class — patient-identifiable data and questionnaire responses are the named
trigger — or it starts feeding a *disclosable package* whose readers are not
the auditor (`boundary-disclosure-check` anticipated that second case). Either
event earns the vocabulary; neither has happened.

## The distinction this surfaced — and why it does not become structure

`.boundary-terms` is doing **two different jobs** under one name, and they have
different scopes:

1. **Disclosure vocabulary** — names, clients, internal identifiers. Genuinely
   visibility-dependent; pointless in a private single-party repo.
2. **Commit hygiene** — the AI-attribution trailer. Wanted in *every* repo
   regardless of visibility, for reasons that have nothing to do with
   disclosure: it is noise in a permanent record.

Conflating them is why the second job went unserved for eleven domains — it was
riding in a file whose whole framing is "declare what must not leak", which
reads as *not applicable* to a private repo.

**The operator ruled against splitting the file (2026-08-04), and the reasoning
holds.** Job 2 has a population of exactly one — the attribution trailer — and
in the estate's whole history no other commit-hygiene term has ever been
wanted: *"everything else has always been disclosure-scoped."* Building a
structural separation for a category with one member is a mechanism where a
ruling suffices, and the framework already knows which of those is cheaper.

So the distinction stays **explanatory, not structural**. It is why the eleven
skips happened; it is not a thing to build. One list stands, and the entire fix
is that scaffold seeds the one line rather than leaving it to be noticed —
which on its own would have prevented every skip.

## What is actually left to build

After both rulings, the substance is small — and that is the finding, not a
disappointment. Most of what this plan started as was answered by reasoning
rather than by code.

**The one certain change — DONE 2026-12-03.** Scaffold seeds the commit-hygiene block into every
new `.boundary-terms`, unconditionally, no question asked and no visibility
input required. One line in the template. It would have prevented all eleven
skips on its own.

**The parked consideration.** Whether birth should capture the domain's
**visibility** at all — the operator raised it and asked that it not be
forgotten, while noting it is a different session's work. Its value is now
narrower than when this plan opened: only a genuinely public repo clearly needs
a disclosure vocabulary, private repos do not, and audited repos do not either
(authorised readers). Whether that leaves enough for scaffold to ask about is
itself the open question. If visibility is captured, the further question is
whether it belongs in AGENTS.md frontmatter as a declared fact other surfaces
can read, rather than only in a local gitignored file.

**Not to be built:** a file split (ruled against), and a running
inertness sensor (ruled against on 2026-08-04, before either).

## Interim state

The eleven stub files were given the commit-hygiene block by hand on
2026-08-04 and execution-tested: a trailer-bearing message is now blocked in
each, and a clean message still passes. That closes the immediate annoyance and
deliberately does **not** close this plan — a hand-applied fix across eleven
local files is precisely the birth-time gap restated, and the next domain
scaffolded will be born with the same empty stub.

**Known consequence, accepted:** `mdllm boundary --history` will now report
historical trailer commits in those repos (47 in one domain alone) and stay red
there. That is the same trap the framework root's own terms file documents from
2026-07-28. The staged and commit-message paths — the ones that block — are
unaffected; only the on-demand full-archive audit is noisy, and only about
history that cannot be changed without rewriting published commits.

## Disposition 2026-10-20 (the reckoning)

**Paused.** The ruling stands (birth is the right place; no running sensor) and the boundary-terms stub still ships empty; asking the question at birth is scaffold's semantic half — the onramp's, which is paused. No actor at the root.

## Folded In 2026-12-03

On the operator's approval of 2026-12-03, `scaffold-carries-the-universal-workflow`
is carried here and completed. Nothing was dropped. The two plans are one
finding seen twice: what a newborn workspace needs is *asked* at birth, not
left in a file for the operator to notice — the boundary terms above, and the
workflow below.

**The need (operator, 2026-08-25).** The methodology exists in the
substrate, exposed, but a workspace only benefits if it *arrives*. The
operator had been running the loop in his head because no workspace was born
with it as a declared, reflectable structure. Since the 2026-08-25 channel
correction the methodology is a spec (`universal-workflow.md`) that reaches
every workspace through the framework version and domain-refresh, so what
scaffold owes a newborn is not the spec but a **ready specialisation**: a
clean, workspace-shaped `workflow-definition` written in from birth. Today
`mdllm scaffold` instantiates a fixed template set (entry file, four skills,
prompts, generic `workflow-definition` / `workflow-run` skeletons) and
nothing delivers the methodology itself.

**The direction (operator, 2026-08-25), parked then, not dropped.** Larger
than a template drop: scaffold becomes a **guided workflow of its own** — a
walkthrough that asks the operator questions and has them define their
specialisation as they answer. The reason, in his words: *"I wrote the
framework, and even I'm forgetting it — somebody who doesn't know it will
forget quicker and see it less."* An unguided template repeats the failure.
The visibility question above is a natural question for the same walkthrough
to ask.

### Guided-birth phases

- [ ] **Design the guided birth.** Scaffold's semantic half becomes a
      walkthrough (likely a `workflow-definition` the scaffolding session
      runs): the questions that make an operator define their workspace's
      specialisation — stages renamed for their context, entry-tier rule,
      gate authorities, which shape (accumulative / repeatable) their first
      loops take. The deterministic half (`mdllm scaffold`) stays
      transactional and unprompting; the guidance is the agent's leg.
- [ ] **Template work.** Whichever shape wins: the template file(s),
      including instance guidance — how a workspace declares its specialised
      definitions `implements` against the atom, and where the two shapes
      and the entry-tier declaration belong.
- [ ] **Scaffold change + tests.** The transactional birth sequence gains
      the new step; focused tests; budgets unchanged.
- [ ] **Docs walk.** `quick-setup.md` (was `first-hour.md`) and `operator-guide.md` learn that a
      newborn workspace arrives with the methodology; `domain-refresh.md` if
      the import shape interacts with refresh.

Run this through `substrate-floor-development` when picked up — it is a
floor change and earns the full traversal. The cross-note in
`public-docs-face-build` (a declared visibility fact would serve its
selector question too) stands unchanged.

## Log

- 2026-12-03: `scaffold-carries-the-universal-workflow` folded in on the
  operator's approval — the need, the guided-birth direction and its four
  phases, under Folded In 2026-12-03. Status (paused) unchanged.
- 2026-12-03: **The one certain change landed.** `templates/boundary-terms.template`
  now carries the commit-hygiene term (`Co-Authored-By: Claude`) as an active
  line, so every new workspace is born with it, unconditionally. Test
  `test_birth_seeds_commit_hygiene_term_and_the_check_catches_it` scaffolds
  into a temp dir and confirms the term is seeded and that
  `mdllm boundary --message` blocks a trailer-bearing message. The visibility
  question and the guided birth stay open and paused.
