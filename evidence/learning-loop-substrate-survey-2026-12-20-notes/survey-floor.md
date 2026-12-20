# Survey — the deterministic floor against the verification principle

Read-only survey. Bytes read at `a698563f58075b1052bd953c37d6510e7bf096bb`
(`git rev-parse HEAD` in the worktree confirmed this; HEAD did not move).
Worktree: `C:/Users/Jamos/Projects/MarkdownLLM/.claude/worktrees/awesome-cannon-157669`.

Principle applied: a promise holds only where a mechanism observes its
**behaviour**, with errors that do not overlap the author's, grounded in
outcomes, and **out of the author's reach** (reference frozen, unchangeable
by the checked agent — `done.py`'s pattern). Corollaries: a freely consulted
proxy check becomes the target; generate what can be generated; a check that
fails open is not a check.

Check classes used below: **D** derivation / rebuild-compare · **B** executed
behaviour · **P** presence · **S** self-judgement (the checked agent supplies
the verdict) · **F** fresh judgement (someone else judges) · **O** operator.

---

## 0. The cross-cutting finding: the checker itself is inside the author's reach

These sit underneath every row in the table; any per-check fix that ignores
them is a fix to a lock whose key is on the agent's side of the door.

| # | Fact | Where | Consequence |
|---|---|---|---|
| X1 | The git hooks run the **working-tree** tool: the installed hook embeds `MDLLM_ROUTE="tools/mdllm.py"` relative to `$ROOT` (verified in `C:/Users/Jamos/Projects/MarkdownLLM/.git/hooks/pre-commit:7` and `commit-msg:7`). Not HEAD's tool, not even the staged tool. | `tools/markdownllm/hook_contract.py:178-186`, `:385-399` (`hook_mdllm_route`) | An agent that edits `validation.py`/`touchpoints.py`/`coherence.py` (staged or not) is judged by its own edit **in the same commit**. Nothing freezes the checker. Domain workspaces run the framework root's live tool (`MDLLM_ROUTE="../../tools/mdllm.py"`, comment at `touchpoints.py:927-932`), so one framework-root edit changes every workspace's gate instantly. |
| X2 | Floor code is not a cue surface. `DEFINITION_SURFACE_TYPES` is a set of thing *types*; `.py`, `_schema.yaml`, `.markdownllm`, `.claude/settings.json`, CI YAML are not things, so changing them never asks for a walk. | `touchpoints.py:113-115`, `:676-679` | A check and its test can be edited together in one commit with no cue, no gate, no review. |
| X3 | The floor's self-tests are not run at commit. The pre-commit legs are boundary/validate/coherence/cues/candidates only; pytest runs in CI (`.github/workflows/validate.yml` "Floor self-tests") — and the framework root is never pushed except by the operator's release act. Tests are unfrozen, agent-written, editable in the same commit as the code they test. | `precommit.py:50-77`; `tools/tests/README.md` (full suite is a "verify-stage gate", ~37 min serial) | "Could an agent edit a check and its test in one commit unnoticed?" — **yes**, locally, until the next push; and CI then only proves the edited test agrees with the edited code. Nothing holds a test at agreed bytes the way `done.py` does. |
| X4 | Every git hook is bypassable by the hand it judges: `git commit --no-verify`, deleting/overwriting `.git/hooks/*` (untracked, local), or setting `core.hooksPath`. The harness `PreToolUse` gate matches `\bgit\b[^\n;&|]*\bcommit\b` and runs **only `cues --staged`**; it does not refuse `--no-verify`. `.claude/settings.json` (the harness hooks) is repo content the agent can edit. | `lifecycle_runner.py:396`, `:410-430`; `harness_ports.py:187-192`; `.claude/settings.json` | The commit-time gates are a convention the agent may decline. Nothing downstream re-asks: see X5. |
| X5 | CI re-runs validate/provenance/kernel/index/coherence on the **worktree view of the pushed commit**, so every *change-time* check is structurally blind there: the cue gate is not run at all; the release walk compares the candidate CHANGELOG to HEAD, which in CI *is* the release commit, so it never sees a cut; workflow transitions fire only for `RepositoryView.index` (`validation.py:697-700`), so CI never checks them; boundary is local by design. | `.github/workflows/validate.yml`; `release_walk.py:140-147`; `validation.py:680-700` | A `--no-verify` commit that skips a walk, a release walk or a legal transition is never caught by anything, ever. There is no outside sampler of the change-time gates. |
| X6 | Gate-loosening switches live in agent-editable files and most are read from the **candidate**, not HEAD: `options.quarantine: strict`, `options.computed: strict`, `options.session_gate` (all `corpus.schema` = candidate). Only `git_gate` is read from HEAD (`touchpoints.py:945-984`) — the right pattern — but `_schema.yaml` is not a thing, so the commit that flips `git_gate: report` asks for no cue; the gate's off-switch is one ungated commit away. | `validation.py:1023`, `:1366`, `:1559`; `touchpoints.py:966-982` | Severity downgrades land in the same commit as the defect they excuse. |
| X7 | `MDLLM_UNATTENDED` (the dispatcher's flag) is an ordinary environment variable. Set in the agent's own shell, it makes the session-end close `met` once the mechanical band is applied, regardless of the decision quota. | `touchpoints.py:339`, `:876`; `reckon.py:1072` | The agent can declare itself unattended to clear the close. |
| X8 | In a git worktree the disclosure-boundary check is a **silent no-op**: `.boundary-terms` is gitignored and lives only in the main checkout (confirmed: absent in this worktree, present at `C:/Users/Jamos/Projects/MarkdownLLM/.boundary-terms`). Absent ⇒ `cmd_boundary` returns 0 without a word. Memory records that parallel writers are told to use worktrees. | `boundary.py:11-14`, `:52-62`, `:209-218` | The privacy gate is off in exactly the setting the estate now uses for agent writers. Fails open, silently. |

---

## 1. Per-check table

Columns: **Check** (file:line) · **What** · **Class** · **Inputs — who supplies; can the checked agent change them in the same commit?** · **Missing runtime/inputs → open or closed?** · **Consulted?** (can the agent run it freely while working) · **Change the principle implies**.

### 1a. Pre-commit composition and hooks

| Check | What | Class | Inputs / same-commit reach | Fails | Consulted | Implied change |
|---|---|---|---|---|---|---|
| Pre-commit hook body — `hook_contract.py:178-232` | Freezes `git write-tree`, runs `mdllm precommit`, CAS on the index tree | D (orchestration) | The hook bytes are local, untracked (`.git/hooks`); the tool is the working tree (X1). Agent can rewrite both. | **Closed** when no PyYAML interpreter or no `mdllm.py` (`:190-194`) | n/a | **Freeze the checker**: run the floor from a pinned, out-of-reach copy (HEAD's `tools/` via `git show`/a sealed release, or a hash-pinned install) rather than `$ROOT/tools/mdllm.py`; refuse when the floor code itself is in the delta unless a separate, operator-attested path is used. |
| Commit-msg hook — `hook_contract.py:251-279` | Boundary on message; session-end close | P + D | Same as above; message is agent's | **Closed** on no floor (`:265-269`) | yes | As above. |
| Post-commit autopush — `hook_contract.py:233-250` | Publication | — | `git: autopush` in AGENTS.md | Open by design (`exit 0`) | — | nothing (not a check). |
| `precommit` coordinator — `precommit.py:236-289` | Runs 5 legs concurrently, combines exits | D | Leg list `_LEGS` (`:50-77`) is working-tree code | **Closed** on freeze failure (`:242-246`) and gate-mode read failure (`:194-201`) | yes (`mdllm precommit`) | Freeze; also add **pytest of the floor (focused set for touched modules)** as a leg whenever `tools/` is in the delta, run against tests at **HEAD's bytes**, not the candidate's (the done-file guard applied to the floor). |
| Harness commit gate — `lifecycle_runner.py:396`, `:570-660`; binding `harness_ports.py:187-192` | `cues --staged` before a `git commit` tool call | P (convenience copy of the cue gate) | Regex over the command line; `.claude/settings.json` is repo-editable | **Closed** on runner error (`:636-656`); **open** for any spelling the regex misses (alias, script, subprocess) — backed only by the git hook | yes | Refuse `--no-verify` / `-n` / `core.hooksPath=` in the command; otherwise nothing — git is the gate. |
| Harness write gate (done guard) — `lifecycle_runner.py:657-662`; `done.py:326-389` | Refuses agent Write/Edit of guarded test files / agreed block | B-adjacent (protects a frozen reference) | Matcher is `Write|Edit|MultiEdit` only — **Bash/PowerShell edits are not intercepted** (`.claude/settings.json` matcher) | **Open** on any guard error (exit 3 → allowed, `lifecycle_runner.py:657-662`; JSON parse error → allow, `done.py:330-333`) | yes | Accept as convenience (backstop is `done run`), but extend the matcher to shell tools or rely explicitly on the backstop. |

### 1b. Validation (`validate`, pre-commit leg + CI + post-write feedback)

| Check | What | Class | Inputs / same-commit reach | Fails | Consulted | Implied change |
|---|---|---|---|---|---|---|
| Level 1 required fields, id, status vocab, ISO dates — `validation.py:57-100` | Frontmatter shape | D | Agent writes thing; schema `_schema.yaml` is agent-editable in the same commit (status vocab can be widened alongside the use) | Closed (Error) | yes | Read the **schema from HEAD** for vocabulary judgements of candidate things (as `git_gate_mode` does), so a vocabulary change takes effect one commit later and is visible. |
| Cue receipt shape — `validation.py:108-129` | Answered cue has `verdict ∈ CUE_VERDICTS` and non-empty `verdict_reason`; open cue has none | **P + S** | **Agent writes the cue, the verdict and the reason** in the same commit as the change it covers. No check that the walk checklist (`- [ ]` lines from `touchpoints.py:851`) was ticked, that named revisions exist, or that the reason refers to the dependants. | Closed (Error) | yes | **Outside sampler / fresh judgement**: a verdict written by the changing agent is self-judgement by construction. Either (a) require a verdict from a different seat/model on a sampled fraction of cues (separate commit, different author identity), or (b) at minimum mechanise what can be mechanised: every `- [ ]` ticked, each walked dependant either touched in the same commit or named with a reason. |
| Status / structural shape / triggers — `validation.py:130-170` | Trigger completeness etc. | D | Agent | Closed / Warning | yes | nothing. |
| Level 2 referential — `validation.py:177-405` | Links resolve, dependency cycles, terminal-on-unfinished | D | Agent | Closed | yes | nothing — sound. |
| Done-file shape — `done.py:194-241` (via `validation.py:408`) | `test_of_done` block shape; `agreed` is a full SHA; sections present; `closed_as` | **P** | Agent | Closed / Warning | yes | **Add a behaviour check**: a done file closing `closed_as: finished` must have a PASS evidence log written by `done run` at a commit whose tree matches the closing commit's guarded files (today closing requires nothing — no check reads `evidence/done-runs/`). Sign or hash the evidence log so a hand-written log is distinguishable. |
| Promotion findings — `validation.py:423-460` | promotion shape | P | Agent | — | yes | nothing (not in scope of principle). |
| Workflow pins resolve — `validation.py:467-575` | `definition_commit` resolves | D | Agent transcribes SHA | Closed | yes | nothing. |
| Workflow transitions — `validation.py:680-830` | Old→new cursor legal under **HEAD's** definition | **D, out of reach** (good) | Governing definition read from HEAD (`:687-692`): a definition edit cannot authorise its own transition | **Open** in any non-index view (`:697-700`) ⇒ CI never checks; open if HEAD unreadable | yes | Keep; this and `git_gate_mode` are the in-tree exemplars of the principle. Add a CI leg that validates each pushed commit as `index`-equivalent against its parent, so `--no-verify` cannot skip it. |
| Version sync — `validation.py:852-890` | `.markdownllm`, AGENTS.md frontmatter, latest CHANGELOG agree | D over three authored copies | Agent edits all three | Closed | yes | **Generate** two of the three from one source (e.g. sentinel from the release commit). |
| Level 3 — `validation.py:891-995` | semantic-adjacent mechanical checks | D | Agent | mixed | yes | nothing. |
| Quarantine / verified flip — `validation.py:1007-1165` | `origin: external` + `verified: true` must not be born verified; must name `verified_by` | **P + S** | **Agent can write `verified: true, verified_by: <operator>`** in a second commit; the check admits forgeability (`:1013-1016`). Strict mode read from **candidate** schema (`:1023`). | Warning by default (passes) | yes | **Operator act out of reach**: the flip must carry something the agent cannot mint (the operator's signed commit, or a flip made through a tool that refuses in-session like `done agree` tries to — see below); read `strict` from HEAD. |
| Conflict age / retrospective cadence — `validation.py:1166-1295` | Info signals from git | D | git log | **Silent** when history truncated (clone-depth warns, `:1321-1336`) | yes | nothing (advisory). |
| Derivation (`computed:`) — `validation.py:1338-1394`; `calc.py` | Asserted figure equals its declared derivation | D | **Both the figure and the derivation are the agent's**, same commit; strict read from candidate (`:1366`) | Warning default; non-evaluable = Warning | yes | **Generate** the figure from the derivation (store the expression, render the value) so there is no asserted copy to disagree; read `strict` from HEAD. |
| Ticket body shape — `validation.py:1403-1460` | One message + `## Standing` | P | Agent | Closed | yes | nothing. |
| Structural pins resolve — `structural_pins.py` (via `validation.py:1316`) | Every local pin names an existing commit | D (git ODB is same-builder) | Agent transcribes | **Says "could not look"** where git can't be consulted | yes | Sound as far as it goes; note it proves *a* commit exists, not that the cited content was what the agent read there. |
| Archive register — `validation.py:1317` | archived ids consistent | D | Agent | Closed | yes | nothing. |
| Clone depth — `validation.py:1321-1336` | Warn when history truncated | D | env | Warning | yes | nothing. |
| Session gate — `validation.py:1538-1658` | Fresh `mdllm-attest` (≤ window) with matching contract fingerprint | **P** | Attestation written by `mdllm session-start`, which **the agent runs itself**; mode read from **candidate** schema (`:1559`). Proves emission, not reading — said so in its own docstring. | Opt-in; **open** when undeclared, when not a repo, at unborn HEAD | yes | Accept as presence (its claim is honest). If it is to carry more, it needs a behaviour probe (e.g. a question only answerable from the kernel), which is an eval, not a floor check. Read mode from HEAD. |

### 1c. Coherence (pre-commit leg + CI)

| Check | What | Class | Inputs / reach | Fails | Consulted | Implied change |
|---|---|---|---|---|---|---|
| Stable-staleness / unused vocab / zero-run definitions — `coherence.py:629-690` | Info proxies | D | Agent | Info | yes | nothing. |
| Template residue / template sources — `coherence.py:171-300` | Placeholders left; skill templates ↔ deployed copies | D | Agent | Error/Info | yes | nothing. |
| Derived-index drift — `coherence.py:663`; `indexes.py:142-177` | Stored index body == rebuild | **D** | Generated; agent can **delete the index file** and the check goes silent (`:159-160`, opt-in) | Open when not deployed | yes | Sound; better still **generate on read** (do not commit `things/_index/` at all) — removes the drift surface and the merge-driver special case. |
| Domain-kernel drift — `coherence.py:668-713`; `domain_kernel.py` | Managed `<!-- generated -->` blocks == fresh build | **D** | Generated; but downgraded to Info when the AGENTS.md **framework pin** is behind (`:690-708`) — the pin is agent-editable | Info escape | yes | Sound; keep the pin bump as a recorded act. |
| Skill vocabulary — `coherence.py:722`; `skill_vocabulary.py` | Skill instructs types/statuses the schema lacks | D | Agent edits both | Warning | yes | nothing. |
| Catalog annotations — `coherence.py:316-362` | AGENTS.md bullet `(type, status)` == spec frontmatter | **D over a hand copy** | Agent edits both | Error; **"could not look" = Warning (passes)** if the heading moves or bullets stop parsing (`:325-336`) | yes | **Generate** the annotation pair (keep the description authored) — the docstring says "checked, not generated"; the principle says generate. And make "could not look" an Error. |
| Catalog completeness — `coherence.py:365-393` | Every named spec has a bullet | D | Agent | Error; heading missing ⇒ Warning | yes | Generate the bullet list skeleton; description stays authored. |
| Tier-2 routing — `coherence.py:396-440` | Every Tier-2 TIERS spec has a routing row | D | `TIERS` is **hand-written code** (`repo.py`), AGENTS.md is hand prose | Error; marker missing ⇒ Warning (passes) | yes | Generate `TIERS` from a frontmatter field on each spec (or vice versa), then generate the routing table's file column. |
| Docs blocks — `coherence.py:735`; `docs_blocks.py:1347-1460` | Generated docs blocks == build; authored halves complete | D + P | Generated / agent | Error for drift; "could not be built/read" ⇒ Warning (`docs_blocks.py:1361-1374`) | yes | Sound for blocks; "could not look" should block. |
| Sentinel / foundational_specs ↔ disk — `coherence.py:765-791` | Listed specs exist | D | Agent | Error | yes | nothing. |
| TIERS ↔ foundational_specs (both directions) — `coherence.py:793-815` | Two hand lists agree | D over two hand copies | Agent edits both | **Warning only** | yes | **Generate** one from the other. |
| Example staleness — `coherence.py:817-830` | `framework_version_seen` == sentinel | **P** (re-pin quiets it) | Agent re-pins without walking | Warning | yes | The re-pin is the walk's receipt — self-judgement. Outside sampler or accept as advisory. |
| Index-signal enumeration — `coherence.py:575-612` | Prose that enumerates index signals names them all | D over prose | Agent | Warning | yes | **Generate** the enumeration. |
| Perimeter currency — `coherence.py:484-552` | Perimeter file not >2 minors behind (from git) | D (from git, no marker) | git | Info | yes | Good pattern; Info only. |
| **Release walk** — `coherence.py:846-856`; `release_walk.py:132-174` | A newly cut `## [X.Y.Z]` carries `### Walked set` naming every perimeter file with a verdict word | **P + S** | **Agent writes the verdicts**, same commit. `contradiction` is an accepted verdict — a set of all-`contradiction` passes (`:48`, `:162-173`). Perimeter excludes any top-level `.md` that has a `type:` (`:110-114`) — **adding frontmatter to README in the release commit removes it from the walk**. | **Open** when no HEAD, no CHANGELOG at HEAD, or `git show` fails (`:120-145`); invisible in CI (X5) | yes | (1) Read the perimeter from **HEAD's** tree, not the candidate's (so a file can't leave the walk in the release commit). (2) Refuse `contradiction` unless a revision to that file is in the commit (it is a finding, not a pass). (3) **Outside sampler**: a different seat checks a sample of "consistent" verdicts against the release diff before the release is pushed (the release is the operator's act, so this is the natural point). (4) Fail closed if HEAD CHANGELOG cannot be read but a CHANGELOG exists. |
| Kernel drift — `coherence.py:858-870`; `kernel_gen.py` | `kernel.md` body == build from spec `<!-- kernel -->` blocks | **D** | Generated | Error when missing | yes | Sound. (Could be generated at emission instead of committed, but the committed copy is what the hook channel reads; keep.) |

### 1d. The cue machinery (`touchpoints.py`) and the close (`reckon.py`)

| Check | What | Class | Inputs / reach | Fails | Consulted | Implied change |
|---|---|---|---|---|---|---|
| **Cue gate — rule 1, claim moved** — `touchpoints.py:361-373`, `:382-394`, `:415-433`, `:676-690` | A definition-surface thing that **loses or replaces** a body line (or gains one inside `<!-- kernel -->`) needs a cue | D (detection) | Detection is sound as code, but: (a) **type read from the candidate** (`:677`) — retyping `specification`→a non-surface type in the same commit escapes rule 1; (b) **pure additions never ask** (`:366-368`) — a contradicting new sentence is invisible; (c) non-things never ask (X2) | Closed on `GateCannotLook` (exit 2, `:891-903`) | yes (`cues --staged`) | Read the subject's **type from HEAD**; treat any change to `tools/`, `_schema.yaml`, `.markdownllm`, CI and hook config as a definition surface (they are the checker). |
| **Cue gate — coverage** — `touchpoints.py:680-682` | Owed subject is covered if **any cue with that `subject` was `created` today, or is in the delta** | **P** | **Agent writes the cue**; coverage reads only `subject` + `created` + path. **Status, verdict, ticked lines are not read** — an `open`, unmarked, freshly raised cue covers. `created` is an authored field: any cue whose `created` says today covers that subject all day, including one the agent re-dates. | Closed when it cannot look | yes | This is the single biggest Goodhart surface: the gate the agent is told to satisfy is satisfied by a file `--raise` writes for it (`:906-918`). Minimum: covered only by a cue that is `answered` with every checklist line ticked (mechanical); `created` taken from git (first commit date), not frontmatter. Principle-level: verdicts need a non-author reader on a sample (see validation cue-shape row). |
| Cue gate — rule 2, closed under live work — `touchpoints.py:481-520` | A thing live at HEAD, not live in candidate, still referenced by a live thing | D | Prior schema from HEAD (good, `:695-699`); liveness of referrers from candidate | Closed | yes | Sound. |
| `--raise` — `touchpoints.py:831-858` | Writes the cue skeleton with the dependant checklist | D (assimilation by floor) | Floor writes it — but the agent may delete lines | n/a | yes | Record the raised checklist's hash in the cue (or regenerate it at check time) so a pruned walk list is detectable — the walked set is agent-editable today. |
| Session-end close — `touchpoints.py:862-889`; `reckon.py:990-1078` | `session-end:` commit refused until mechanical band applied and ≥10 disposition decisions today (or backlog empty) | **P (count)** | Decisions = `+` lines matching `_DECISION_LINE` in today's diffs (`reckon.py:990-1035`) — **a count of disposition edits, not of decisions**; trivially churned (e.g. `review_date` bumps). `MDLLM_UNATTENDED` clears it (X7). Only asked when the subject starts `session-end:` — any other subject skips it. | **Open** when git can't be read: `quota_met = True` (`reckon.py:1066`) — explicitly "a close that cannot count opens"; closed on exception (`touchpoints.py:877-886`) | yes | The quota is a proxy target by construction. Either drop the count and make the close's residue an operator prompt (operator class, honest), or sample closes after the fact. Ignore `MDLLM_UNATTENDED` unless the process proves it is the dispatcher (e.g. a token only the dispatcher holds). Fail closed when it cannot count. |
| Git gate mode — `touchpoints.py:945-984` | `block`/`report` read from **HEAD** schema | D, **out of reach for one commit** (good) | `_schema.yaml` flip needs no cue (X2/X6) | Closed on unreadable/unknown (`:973-975`, `:983`) | — | Make `_schema.yaml` (at least `options:`) a cue surface; better, make `report` require an operator-attested commit. |
| Candidates advisory — `touchpoints.py:156-290` | Classify staged Markdown | — | — | never blocks | yes | nothing. |

### 1e. Other gating / certifying surfaces

| Check | What | Class | Inputs / reach | Fails | Consulted | Implied change |
|---|---|---|---|---|---|---|
| Boundary — `boundary.py:104-273` | Staged content/paths/message contain no local term | D against a local list | `.boundary-terms` is local, untracked, **agent-editable** (delete a line, delete the file) | **Open, silently** when the file is absent (by design) — and it is absent in every worktree (X8) | yes (`--audit-terms`) | Keep local by design, but **fail loudly** in a repo that has ever had terms (e.g. a marker in `.git/` recording that terms exist; resolve terms via `git rev-parse --git-common-dir` so worktrees share the main checkout's file). |
| Provenance — `provenance.py` (`cmd_provenance`) | `informed_by` pins reachable, inputs present, no unverified external pinned; drift Info | **P** (declared inputs exist) | `informed_by` is self-declared; says nothing about whether the decision used the input. **Not a pre-commit leg** — CI and on-demand only. | Error/Warning | yes | Behaviour is out of a floor's reach here (whether reasoning used an input). Accept as presence; add it to pre-commit if it is meant to hold at the boundary (structural pins partly cover). |
| Indexes `index check` — `indexes.py` | Same as drift row | D | — | — | yes | Generate on read. |
| Kernel `kernel --check` — `kernel_gen.py` | Same as kernel drift | D | — | — | yes | nothing. |
| Imports / estate-check — `imports_check.py` | Mirror vs source face via MCP: stale / diverged | **D against an outside source** (good — the source is out of the consumer's reach) | Source is another workspace | **Unreachable ⇒ `unreachable`**, never `fresh` (honest) | yes | Sound; report-only, so it certifies nothing. |
| External trust — `external_trust.py` | `.mcp.json` entries approved per clone by hash | D (hash pin, clone-local store in git dir) | Approval store is in `.git/markdownllm/` — agent can run the approve command itself | Refuses unapproved | yes | Same pattern as `done agree`: approval is attributed, not authenticated. Operator act. |
| `done run` — `done.py:498-535` | Runs the agreed command from the agreed commit; refuses on drift of block/section/guards | **B + out of reach** — the reference pattern | Command from `agreed` commit; guards diffed against it (`:244-288`) | **Closed** on drift (exit 2); drift lists "could not be compared" as a problem (`:279-283`) | yes (by design) | Gaps even here: (1) **`mdllm done agree --by <operator>` can be run by the agent in-session** — it prints a warning and records (`done.py:1012-1031`); the agreement is attributed, not authenticated, so the agent can re-agree an edited test. (2) Guards are author-listed: helpers the command imports (conftest, fixtures) are unguarded unless named. (3) Evidence logs are plain files the agent commits; nothing ties a closure to a PASS log (see done-shape row). |
| `done check` — `done.py:984-995` | Drift report | D | — | — | yes | nothing. |
| Doctor — `doctor.py` | Hooks installed and byte-current; runtime; version drift | D | The expected bytes come from the **working-tree** `hook_contract.py`; agent edits both | Advisory | yes | Compare installed hooks against HEAD's (or a released) contract, not the working tree's. |
| Health — `health.py` | Estate figures from git/frontmatter | D | Classifies `AGENTS.md` and `things/cues/` as **maintenance** (`:35-39`) | Advisory | yes | Note only: cue writes count as maintenance, so a cue-heavy period reads as low authored work. |
| Runtime probe / harness-event integrity — `runtime.py`, `lifecycle_runner.py` | Interpreter resolution; adapter hash `sha256:…` per projection | D | `.claude/settings.json` editable | Gate closed / write gate open | — | nothing beyond X4. |
| Eval harness — `evals.py` (`test_eval_integrity`, `test_eval_launch_pinning`) | Golden scenarios; trials pinned | B (executed against seeded workspaces) | Fixtures and assertions in-repo, agent-editable | — | yes | Out of scope for the floor, but it is the only **behaviour** check in the system; its fixtures need the done-file freeze (agreed at a commit, refused on drift) more than anything else here. |

---

## 2. Surfaces checked by presence or by comparing hand copies that could be **generated**

1. **AGENTS.md spec-catalog annotations** `(type:, status:)` — `coherence.py:316-362`. Generate from frontmatter in a managed block; leave the description authored. The docstring's "checked, not generated" is the exact choice the principle reverses.
2. **Spec-catalog completeness** (bullet per spec) — `coherence.py:365-393`. Generate the bullet skeleton.
3. **`TIERS` map in `repo.py` ↔ `.markdownllm foundational_specs` ↔ Tier-2 routing table file column** — `coherence.py:396-440`, `:793-815`. Three hand lists of one fact. Generate two from one (a `tier:` frontmatter field on each spec is the natural source).
4. **Version triple** — `.markdownllm`, AGENTS.md frontmatter `version`, latest CHANGELOG heading — `validation.py:852-890`. One source.
5. **`computed:` asserted figures** — `validation.py:1338-1394`. Render the value from the expression; stop storing an asserted copy.
6. **Derived indexes `things/_index/*`** — committed generated files with a drift check and a merge driver (`hook_contract.py:197-205`). Generate on read; then delete the drift check and the merge special case.
7. **Index-signal enumeration prose** — `coherence.py:575-612`. Generated block.
8. **Example `framework_version_seen`** — `coherence.py:817-830`. Not generatable as a walk receipt, but the version itself could be stamped by the tool that runs the example walk.
9. **The cue's walk checklist** is generated (`touchpoints.py:851`) but **not re-derived at check time** — regenerate and compare, so the walked set cannot be pruned.
10. **Release-walk perimeter** — already derived, but from the **candidate** (`release_walk.py:95-117`); derive from HEAD.
11. **Hook currency (doctor)** — expected bytes should be derived from HEAD/release, not the working tree.
12. **Toolbox "authored line per subcommand" completeness** (`docs_blocks.py:707`) — the completeness half is already mechanical; nothing more to generate (the lines are judgement).

---

## 3. Things the planners are likely to have missed

1. **X1 — the checker is the working tree.** Every row's "out of the author's reach" fails at the root: the hook executes `$ROOT/tools/mdllm.py`, unstaged edits included. And domain workspaces run the framework root's live tool. The done-file pattern freezes *the test*; nothing freezes *the floor*.
2. **X2/X3 — floor code and floor tests change together with no cue and no gate.** The plan's "freeze the reference" needs a concrete carrier for `tools/` itself: a test-of-done-like agreement over `tools/tests` (agreed at a commit by the operator, refused on drift), run at commit when `tools/` is in the delta.
3. **Cue coverage reads only `subject` + `created`.** An open, unmarked cue — the very file `--raise` writes — satisfies the gate (`touchpoints.py:680-682`). The validation shape check only fires for `answered`. So "the walk is on record" is, mechanically, "a file with the right subject is staged".
4. **Retyping escapes rule 1**; **additions never ask**; **`_schema.yaml` and `.markdownllm` are not surfaces** — so the gate's own off-switch (`git_gate: report`) and every strictness option are one ungated commit away, and three of them take effect in the same commit (read from the candidate).
5. **CI cannot see any change-time gate** (cues, release walk, transitions). `--no-verify` is therefore undetectable after the fact. There is no outside sampler anywhere in the floor.
6. **The release walk accepts `contradiction` as a pass**, and a README can leave the perimeter by gaining frontmatter in the release commit.
7. **`MDLLM_UNATTENDED` is a self-declared exemption** honoured by the close.
8. **The boundary is silently off in worktrees** — the estate's recommended setting for parallel agents.
9. **The reference pattern has its own hole:** `mdllm done agree --by <name>` runs in-session; the agreement is attributed, not authenticated, so an agent can edit a test, commit, and re-agree. The write gate does not see Bash. If `done.py` is to be the model, its agreement act needs to be outside the agent's reach (an operator-signed commit, a hardware/OS prompt, or a seat the agent does not hold).
10. **"Could not look" is a Warning in coherence and docs** (`coherence.py:325-336`, `:405-420`; `docs_blocks.py:1361-1374`) — moving a heading switches a check off and the commit passes. The floor's own doctrine ("could not look, not nothing wrong") is honoured in words and not in severity.
11. **The close quota is a count of disposition-line edits** — the cleanest example in the codebase of a consultable proxy that becomes the target.
12. **Nothing checks that a finished done file was ever run**: `closed_as: finished` needs no PASS log; evidence logs are hand-committable plain text.

---

## 4. Ranking (worst violation first)

1. X1 checker in the working tree (`hook_contract.py:178-186`, `:385-399`) — the reference is in reach for every check at once.
2. Cue coverage by presence of any same-subject cue, open or not, dated by an authored field (`touchpoints.py:680-682`) + verdict self-written (`validation.py:108-129`).
3. X2/X3 floor code + tests unfrozen, uncued, untested at commit (`touchpoints.py:113-115`; `precommit.py:50-77`).
4. X4/X5 hooks bypassable and CI blind to every change-time gate (`lifecycle_runner.py:396`; `validation.py:697-700`; `release_walk.py:140-147`).
5. X6 strictness/gate switches read from the candidate or flipped ungated (`validation.py:1023`, `:1366`, `:1559`; `touchpoints.py:945-984` + X2).
6. Release walk: self-judged verdicts, `contradiction` passes, candidate-derived perimeter (`release_walk.py:48`, `:95-117`, `:162-173`).
7. Session-end close: count proxy, fails open on no-count, `MDLLM_UNATTENDED` self-exemption (`reckon.py:1066-1072`, `:990-1035`; `touchpoints.py:876`).
8. Boundary silently off in worktrees (`boundary.py:52-62`, `:209-218`).
9. `done agree` runnable by the agent; no PASS-log requirement for closure (`done.py:1012-1031`, `:194-241`).
10. Quarantine verified-flip forgeable; strict from candidate (`validation.py:1007-1030`).
11. "Could not look" as Warning (`coherence.py:325-336`, `:405-420`; `docs_blocks.py:1361-1374`).
12. Hand-copy comparisons that should be generated (catalog, TIERS, version triple, computed figures, indexes).
