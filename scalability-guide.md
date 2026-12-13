---
id: scalability-guide
type: guide
status: evolving
version: 1.6
created: 2026-05-17
linked_things:
  - id: thing-specification
    relation: extends
  - id: read-thing-specification
    relation: informs
  - id: write-thing-specification
    relation: informs
  - id: thing-lifecycle-specification
    relation: complements
  - id: derived-index-specification
    relation: complements
  - id: example-things-specification
    relation: references
  - id: scale-measurement-2026-12-13
    relation: derived-from
    notes: "The measured curves this guide's numbers now come from (2026-12-13). Until then the guide's 200–300 / 1,000 figures were illustrative prose from its first commit, relabelled 'measured' in October."
---

# Scalability Guide

When you start with this framework, everything is simple: you have a few things, the agent reads them all, reasons holistically, and responds. But as your system grows—from dozens to hundreds to thousands of things—you need a strategy for keeping that reasoning efficient.

This guide explores the philosophy and practice of scaling this framework to handle complex systems without losing the elegance that makes it powerful.

## The Problem: What Grows With Scale

Nothing breaks at a particular size. Measured on 2026-12-13
(`evidence/scale-measurement-2026-12-13.md`), the tool ran every command
against live workspaces of up to 994 things and synthetic ones from 250 to
10,000. What grows is not one cost but three, and they arrive in this order:

1. **What a person has to rule on.** Stalled work, conflicts, reconciliation
   cues, fired triggers and records past their exit wait for a ruling, and the
   reckoning closes at most ten a day. A workspace of 329 things that had not
   been tended held about 400 such items; one of 994 that had been tended held
   far fewer. This queue depends on how a workspace is run more than on its
   size, and it is the limit real workspaces met first.
2. **What the agent can hold.** Reading every record's frontmatter (Level 1)
   measured 280–385 tokens a record, so it fills a 200k-token context at
   about 600 things and a 1M-token context at about 3,000. The session-start
   digest grows too: about 6k tokens at 1,000 things, about 31k at 10,000.
3. **How long the machine takes.** Felt mainly at the commit. On a heavily
   loaded laptop, a commit's checks took about a minute at 1,000 things and
   several minutes at 2,500. Most of that growth comes from one check that
   spawns git per verified import, which is a code fix rather than a design
   limit; without it, validation took about 15 s at 1,000 and about 100 s at
   10,000 on the same machine. The absolute seconds are inflated by the load;
   the ratios are the reliable part.

**The root problem:** Treating all information as equally important, all the time.

## The Scaling Principle: Attention Through Abstraction

The solution mirrors how any efficient reasoning system handles complexity: **load at the right level of detail for the task at hand.**

Not everything needs full context all the time. A broad question ("What's overdue?") needs metadata across many things. A deep question ("What's blocking this project?") needs relationships for a subset. A specific question ("What should I do about this?") needs the full narrative of one or two things.

This gives you three actionable rules:

1. **Match loading depth to query scope** — Broad queries get metadata. Connection queries get relationships. Deep queries get full context. Never load everything at full depth for a broad question.
2. **Let the agent choose the level** — The read/write specs already define tiered loading (Level 1: metadata, Level 2: relationships, Level 3: full context). The agent picks the appropriate level based on what you're asking.
3. **Compress completed work** — Things that are done don't need to occupy the same space as things that are active. Summarise them. The detail is still in git history if you ever need it.

These three rules carry a workspace as it grows without changing the data structure, the file format, or the framework architecture. The sizes in this guide are signals, not thresholds: watch the ruling queue and the agent's context first (above), and read the cost section before reading everything at once stops fitting.

## Three Approaches to Scaling

### Approach 1: Contextual Loading (Practical Now)

**The idea:** Don't load everything. Load contextually by domain, time period, or theme.

**Example:**

Instead of: "Show me everything across all my projects"

Do this: "What's due this month?" → Load things with `due_date` in current month

Or: "Show me my health goals" → Load things tagged `health`

Or: "What's my situation with project X?" → Load project X and its linked things

**Implementation:**
- Prompts guide the agent to ask: "What domain/time/theme should I focus on?"
- User specifies context
- The agent loads only the relevant subset at the appropriate level
- The agent processes that subset holistically

**Pros:**
- Works immediately with no new tooling
- Natural and intuitive
- Teaches the system to think contextually

**Cons:**
- User has to manually specify context
- For complex queries ("Show me everything blocking my critical path"), context is ambiguous

**When to use:** Starting point, and enough for as long as the slice a question needs fits comfortably in the agent's context.

### Approach 2: Incremental Summarization (Medium Scale)

**The idea:** Things that have been "settled" or "completed" get pre-summarized. The agent uses summaries for overview, then drills into detail.

**Example:**

```yaml
---
id: q1-retrospective
type: summary
summarizes: [completed-project-a, completed-project-b, completed-project-c]
created: 2026-05-17
---

# Q1 2026 Retrospective

## Projects Completed (3)
- Project A: shipped on time, 5 people, $200k budget
- Project B: shipped late due to feedback iterations, 3 people, $80k
- Project C: cancelled mid-project due to strategic shift, 2 people, sunk cost $30k

## Key Learnings
- Feedback loops need defined windows
- Strategic alignment should happen earlier
- Resource allocation worked well for A, needs rework for B

## What It Unblocked
- Q2 product roadmap
- 2 people now available for Q2 initiatives
```

**How the agent uses it:**
- Load "What happened in Q1?" → Load 1 summary file instead of 3 detailed project files
- Load "Tell me about completed projects" → Load summary, then drill into full project files if needed
- Load "What resources are available?" → Summaries answer the question; no need to read full things

**Implementation:**
- Create summary things manually or ask the agent to generate them
- Summaries live in the same repo alongside regular things
- Prompts recognize `type: summary` and treat it specially

**Pros:**
- Explicit, human-readable summaries
- Natural stopping points (end of quarter, project completion)
- Lets you curate what matters
- Still uses the same data structure (just thing files)

**Cons:**
- Summaries go stale; require maintenance
- Need to decide when to summarize
- Adds another layer of files to manage

**When to use:** When finished work starts to clutter current queries — at whatever size that happens.

> **Note on `type: summary` vs archiving:** Summary things are an informal, manually-maintained mechanism — you decide when to write one and what it covers. Archiving is the formal outflow: a finished thing that nothing live references leaves the tree into git, automatically at the reckoning's close (`thing.md` → Archiving). It replaced `thing-lifecycle.md`'s stub design (deprecated 2026-12-10). Use summary things to condense what is still live; archiving removes what is finished.

### Approach 3: Full Tiered System (Long Term)

**The idea:** Formalize three abstraction levels—metadata, relationships, full context—as first-class parts of the system. Different prompts or query types load different levels.

**How it works:**

**Level 1: Metadata Map**
- All things, metadata only (YAML frontmatter stripped of body)
- Fast scan of the entire landscape
- "Broad question" queries use this

**Level 2: Relationship Graph**
- All things with metadata + linked_things + dependencies + blocks
- No narrative body, but full connection information
- "Connection" and "path" queries use this

**Level 3: Deep Dive**
- Full thing files for specific things
- Narrative body + all metadata
- "Detail" queries use this

**Example workflow:**

```
User: "I'm feeling overwhelmed. What should I focus on?"

Agent:
1. Load Level 1 (all things, metadata only)
2. Analyze: "You have 23 in-progress, 8 blocked, 15 urgent"
3. Return: "Your system is overloaded. Let's focus on unblocking the 8 blockers first."

User: "Which blockers are easiest to solve?"

Agent:
1. Load Level 2 for the 8 blocked things and their dependencies
2. Trace back: "5 are blocked on decisions, 2 on external approval, 1 on technical blocker"
3. Return: "The decision blockers are quickest if you can decide. Want me to show you those decisions?"

User: "Yes, show me the decisions"

Agent:
1. Load Level 3 for those 5 specific things
2. Read full narrative to understand the decision context
3. Present the decisions with full context
```

**Implementation:**
- Structured in thing.md (already done)
- Prompts are aware of levels and choose them strategically
- As you use the system at scale, this becomes natural

**Pros:**
- The most scalable of the three approaches. The tool has run against live workspaces up to 994 things and synthetic ones to 10,000; the loading pattern itself has not been compared across sizes
- Elegant: same files, different loading patterns
- Evolves naturally from Approach 1

**Cons:**
- Requires more sophisticated prompting initially
- Needs data discipline (your metadata has to be consistent)
- Overkill for small systems

**When to use:** When reading every record's frontmatter would take a large share of the agent's context (at measured frontmatter sizes, about 600 things fills a 200k-token context), across multiple domains or complex dependencies, or when you're building this as long-term personal infrastructure.

## Scaling Reflexive Behaviour: Derived Indexes

The three approaches above scale the agent reasoning *within* the domain — responding to
queries. A second cost appears when the agent reasons *about* the domain: evaluating every
thing's triggers at session start, scanning every relationship for contradictions, auditing
every frontmatter field for vocabulary drift. Each of these is an O(all things) scan, and
unlike a user query — which is naturally scoped — these reflexive scans want to cover the
*whole* domain every time they run. At 50 things that is fine. At 300 it is a tax on every
session.

The lever is the **derived index** (`derived-index.md`): a regenerable file under
`things/_index/` that aggregates one signal — all active triggers, all edges, all emergent
fields — so the reflexive behaviour reads the aggregate instead of re-scanning every thing.
The index is maintained incrementally on `post-write` (when the agent is already looking at
the changed thing) and is fully rebuildable from the things at any time. This converts an
O(all things) read into an O(index) read, keeping reflexive behaviour roughly flat as the
domain grows.

Like summaries (Approach 2), indexes are **deploy-when-felt**: a small domain doesn't need
them, and adding them early is pure overhead and an extra surface to keep honest. Reach for
an index when a reflexive scan at session start starts to cost noticeably — in practice past
~100–150 active things, or whenever you want a reflexive behaviour to run every session
rather than on demand.

> **Doesn't this contradict "don't build indexing"?** (See the Key Principle below.) No —
> and the distinction matters. The principle forbids an opaque query/search/database layer
> that becomes the thing the agent reasons over *instead of* the data, hiding state and
> breaking transparency. A derived index is the opposite: a transparent, git-committed,
> regenerable markdown file that holds no information not already in the things, and that
> only *directs attention* — it tells the agent which things and which signal to look at,
> then the agent reasons over the actual things. It is a map back to the data, not a
> replacement for it. The reconciliation is recorded as an insight,
> `derived-index-is-attention-cache-not-search-layer`.

## When You Hit the Limits

You'll know it's time to scale when:

1. **The queue** — The session-start digest lists more waiting rulings than you close; at ten a day through the reckoning, the backlog stops shrinking
2. **Context** — Broad questions make the agent read more than it can hold, or the digest itself grows long
3. **Slowness** — Commits or session starts take long enough that you notice
4. **Patterns** — You start wanting summaries or snapshots for historical reference
5. **Complexity** — You have multiple domains and queries often ask across them

These aren't hard thresholds—they're signals that your system has grown and optimization is worth it.

## Cost and Performance Trade-offs

Tiered loading reduces cost — it does not eliminate it. Here's what to expect at realistic scale:

**Metadata-only loading (Level 1):** A thing's YAML frontmatter measured **280–385 tokens** on 2026-12-13 across four live workspaces (`evidence/scale-measurement-2026-12-13.md`); on 2026-06-12 it measured ~100–200 (tiktoken o200k_base, per-domain averages 96–204). Frontmatter grew as records gained links, provenance and dispositions. At the 2026-12-13 sizes, Level 1 alone is roughly 56,000–77,000 tokens at 200 things and fills a 200k-token context at about 600. Re-measure on your own corpus rather than trusting either figure, and expect derived indexes (`derived-index.md`) to become attractive well before that point.

**Session cost:** A typical session that scans metadata, loads relationships for a subset, then deep-dives into 3-5 things might consume 25,000-50,000 tokens at 200-thing scale. At current pricing, this is pennies to tens of pennies per session — but it compounds across daily use.

**The framework's design choice:** This framework deliberately avoids indexing, search, or database layers. The LLM reasons directly over the data. This preserves transparency (no hidden state), portability (no infrastructure), and coherence (the agent sees what it reasons about). The trade-off is that cost scales linearly with domain size, even with tiering. Indexing would make cost sub-linear but would break the principle that the agent's context *is* the data.

**What this means for domain authors:** Size alone is not the question. Plan for tiered loading (Approach 1 is sufficient) once reading everything no longer fits the agent's context comfortably. Watch the ruling queue sooner than the record count: a workspace whose waiting rulings outgrow ten a day needs tending — archiving finished work, narrowing triggers — before it needs anything structural. If a domain's questions are queries in the database sense (joins, aggregates over many records, sub-second answers), it needs infrastructure this framework intentionally does not provide, at any size.

## Recommendation: Start Simple, Evolve Naturally

**Today:** Use Approach 1 (contextual loading). Your prompts already support this. As you use the system:
- Notice what context you ask for repeatedly ("Show me work things," "What's due this week")
- That's information about your mental model
- You'll feel it when Approach 1 isn't enough

**Tomorrow:** When you feel friction, start creating summary things (Approach 2). They're just thing files; no new infrastructure required.

**Months later:** If you're using this heavily, you naturally move toward Approach 3—loading metadata only for "What's my situation?" queries, loading relationships for "What blocks what?" queries, loading full context only for deep work.

The system doesn't force you to scale. You scale when the benefit is obvious and the friction matters.

## Key Principle

**Scale through abstraction, not through search or indexing.**

Don't build database functionality. Don't add query languages. Load at the right level of abstraction, let the agent's natural reasoning do the work, and let summaries emerge as your system grows.

*Caveat — derived indexes are not the indexing this forbids.* This principle rules out an opaque query layer the agent reasons over instead of the data. A derived index (`derived-index.md`) is a transparent, regenerable map *back to* the data that only directs attention; the agent still reasons over the actual things. See the "Scaling Reflexive Behaviour" section above for the full reconciliation.

This keeps the framework simple while still enabling complex systems.

---

**Questions?**

- How do I know which level to load for my query? See `read.thing.md` and `write.thing.md` for guidance.
- Can I use summaries with my existing domain? Yes. Create a thing with `type: summary` and it works.
- Should I architect for Approach 3 from day one? No. Start with Approach 1, migrate as needed.
- What if I want to stay small forever? Great. Approach 1 works indefinitely while everything fits in the agent's context.
