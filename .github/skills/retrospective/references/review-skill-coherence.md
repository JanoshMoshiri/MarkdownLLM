# Review Skill Coherence

## Purpose

The memory layer has a quality loop at two cadences — session-end forces a
disposition on every standing insight, the retrospective triages the
population. The operating layer has none. Layer 3 is audited at every commit;
Layers 1 and 2 are audited when a named inflection happens to walk through
them, which for a skill is almost never.

And the way a skill degrades is precisely the way a change-time walk cannot
catch: **it drifts by standing still.** Nobody edits it wrongly — the domain's
practice moves around it. Practice lives in the commit stream, not the graph;
it is not a thing with edges, so no blast radius ever includes a skill.

This is the pass that reads them. It is the sibling of
`review-schema-coherence`: same cadence, same shape, one layer up.

**Where the floor already answered, do not re-answer.** `mdllm coherence`
raises a Warning for any type, status, or frontmatter field a skill instructs
that the schema does not declare. Those are facts; take them as given and
spend the judgement here on what no check can read — whether the skill still
describes what the domain *does*.

## Reasoning Template

### 1. Reconstruct enacted practice from the commit stream

Read `git log` over `things/` since the last retrospective **before** opening
a single skill file. The order matters: reading the skills first anchors you
to the written process and you will then read the commits as confirmation of
it. Ask of the commits alone:

- Which thing types were actually created, and at which statuses?
- What sequence do commits fall into — is there a repeated shape (intake →
  work → verify → file) nobody has written down?
- Which declared steps have no commit anywhere that enacted them?
- What did sessions do *instead* of what the skills say?

Write that down as a paragraph before proceeding. It is the yardstick.

### 2. Read each skill against it

For each file in `skills/`, and for the authored sections of `AGENTS.md`:

- **Does it describe what happens?** Not "is it well written" — is it *true*
  of the period you just reconstructed?
- **Does it describe something that never happens?** Vocabulary, steps, or
  ceremonies with no trace in the commit stream.
- **Does the period contain work the skill has no account of?** The gap in
  the other direction, and the harder one to see.
- **Does it contradict a sibling?** The estate's sharpest instance had a
  specification skill and a write skill giving different status vocabularies
  for the same type, in two files a session is required to read together.

### 3. Force a disposition on every skill — no file left unruled

This is the brake. A review that produces observations without dispositions
is the insight backlog rotting, one layer up.

| Disposition | When | What it costs you |
|---|---|---|
| **confirm-current** | It is true of the period, and you checked rather than assumed | Name the commits that confirm it |
| **update** | True in outline, wrong in detail | The edit, in this session |
| **park** | Describes a capability the domain has stopped exercising, and may resume | A dated note in the file saying so, and why |
| **retire** | Describes a capability the domain does not have and will not | `status: deprecated`, and a note naming what replaced it |

"Leave it alone" is not a disposition. If nothing needs to change, the answer
is **confirm-current with its evidence**, which is a different claim.

### 4. The written process gets the question asked both ways

A written process is the surface most likely to be dead — it describes a
process rather than a surface, so nothing touches it by contact. It lives in a
`workflow-definition` thing, or in a skill that describes a process (a
workspace born before skills-as-skills may still carry the old `workflow`
role skill until `mdllm skills migrate` converts it). Ask both halves, and do
not let the first answer stand in for the second:

- **(a) Is the written process enacted?** If no commit in the period followed
  it, that is dead vocabulary. Park or retire it honestly rather than leaving
  a fiction in the operating layer.
- **(b) Has a de facto process emerged?** The ad-hoc ebb and flow of a working
  workspace *is* a workflow; it is just unwritten. If step 1 found a repeated
  shape, it deserves codifying.

Where (b) is answered yes, the repeatable stage graph belongs in a
`workflow-definition` thing, where runs can point at it and the floor can
enforce membership and transitions; a stage may name the skill that does its
work (`stages[].skill`). One finite piece of work is not a process: it is a
done file (`thing.md` → Done Files), and it ends.

### 5. Carry the residue

Anything you could not rule on is an open-loop thing, not a note in the
retrospective body. Dispositions land as edits and commits in this session;
what remains goes to the orient view.

## Output Format

```
Skill coherence review — [domain], [period]:
  Practice reconstructed from [n] commits over things/: [one paragraph]
  Floor findings taken as given: [n vocabulary Warnings, or none]

  skills/[file] — [confirm-current | update | park | retire]
    Evidence: [the commits, or their absence]
    Action: [none | the edit made | the status change made]
  ... one row per skill, plus AGENTS.md ...

  Workflow skill, both ways:
    (a) enacted? [yes, by <commits> | no — dead vocabulary]
    (b) de facto process? [none observed | <shape>, worth a workflow-definition]

  Unruled, carried forward: [open-loop things created]
```

Dispositions feed the retrospective's "What Should Change"; the reconstructed
practice usually feeds "Patterns We Noticed". Acting on a disposition is a
normal write operation and is never applied silently.
