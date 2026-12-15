---
name: adopt-patterns-in-a-domain
description: >-
  Walk a domain builder through using this library to make their own regulated
  workspace compliant by design: identify the regulations, study the matching
  patterns, and grow their own pattern records. Use when someone is building
  or auditing a workspace under GDPR, HIPAA, financial or similar rules and
  asks how to apply these patterns to it. Not for documenting a single new
  pattern here.
id: adopt-patterns-in-a-domain
type: skill
status: stable
version: 3.0
created: 2026-05-18
linked_things:
  - id: document-compliance-pattern
    relation: complements
---

# Adopt Patterns in a Domain

The builder's own workspace is where compliance lives; this library is the
reference they copy reasoning from. Patterns are adapted, never pasted as
legal advice.

## Steps

1. **Name the constraints.** Which regulations apply, and which decisions in
   the builder's workspace repeat (data classification, retention, access,
   residency, subject requests)?
2. **Study the matching records** in `things/`: for each, state the domain,
   compliance and audit logic, and what the violating twin looks like.
3. **Write the constraints into their AGENTS.md** (*Purpose, Persona and
   Expertise*, and *Workspace Rules* for anything that must hold on every
   write), and name the three lenses as the way they reason.
4. **Add their own records** in their `things/`: patterns for compliant
   behaviour, anti-patterns with remediation, decision trees for recurring
   choices. Create a pattern only for a verifiable, repeating behaviour; a
   one-off or purely subjective call is not a pattern.
5. **Resolve conflicts explicitly.** Where domain logic says yes and
   compliance says no, document all three lenses as an example, record how it
   was decided and who decided, and escalate to a human expert if unsure.
6. **Review periodically.** Are patterns applied consistently, have edge cases
   changed them, do the lenses still align? Git history is the audit trail.

## Done when

- The builder's AGENTS.md names their constraints and lenses.
- Their first patterns and anti-patterns exist, linked, and validate.
- Open lens conflicts are recorded, not hidden.
