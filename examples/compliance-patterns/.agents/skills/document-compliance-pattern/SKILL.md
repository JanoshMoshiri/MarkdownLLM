---
name: document-compliance-pattern
description: >-
  Document a compliance behaviour as a pattern, an anti-pattern with its
  remediation, a multi-lens example, or a decision tree, in the shape this
  library uses. Use when the user wants to add or sharpen a compliance record,
  records a violation they met, or wants a worked scenario showing domain,
  compliance and audit logic together. Not for answering questions about
  existing patterns.
id: document-compliance-pattern
type: skill
status: stable
version: 3.0
created: 2026-05-18
linked_things:
  - id: adopt-patterns-in-a-domain
    relation: complements
---

# Document a Compliance Pattern

Every record here is verifiable: it reduces to yes/no facts and shows all
three lenses (domain, compliance, audit). Contrast is the teaching device, so
a violation is always paired with the pattern that fixes it.

## Steps

1. Read the closest existing records in `things/` first, for consistency and so
   you link rather than duplicate.
2. Reason through the three lenses for the scenario. If they conflict, that
   conflict is the content: write it up as an example and say a human decides.
3. Pick the type and write it:
   - **pattern**: frontmatter `domain`, `applies_to` (the regulation),
     `linked_things` with `contrasts-with` to its anti-pattern. Body: What
     This Pattern Is, When To Use It, the three lenses, Implementation Steps
     with a verification criterion, a Real Example.
   - **anti-pattern**: `violates`, `severity: low|medium|high|critical`, and a
     `linked_things` entry with relation `remediated-by` (required). Body:
     What Goes Wrong, Why It's a Problem (rule broken, why an auditor flags
     it, consequence), a Real Example Of Violation, How To Fix It, Prevention.
   - **example**: `demonstrates` plus a link to the pattern it shows. Body: The
     Situation, The Decision, Lens 1, Lens 2, Lens 3 (each with a verdict),
     Resolution, Learning Point. Concrete scenario, not abstract rules.
   - **decision-tree**: explicit branches with a clear outcome at every node.
4. Link new records both ways to related ones, so nothing is orphaned.
5. Commit `create: pattern-<id>` (or `anti-pattern-`, `example-`) and add
   `skills_used: [document-compliance-pattern]` to the new thing.

## Done when

- All three lenses are present, and the scenario is concrete and verifiable.
- Every anti-pattern has its `remediated-by` link and the pattern links back.
- The record states it is reference material, not legal advice.
