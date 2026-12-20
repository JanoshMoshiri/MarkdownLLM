# Survey: the harness-facing mechanisms against the verification principle

Pinned view: `commit:a698563f58075b1052bd953c37d6510e7bf096bb` (HEAD checked at the start of the survey; it had not moved). The survey was read-only: nothing was edited, staged or committed.

**The principle being applied** (`evidence/verification-and-the-learning-loop-2026-12-20.md`): a promise holds only where a mechanism observes its BEHAVIOUR (not just its presence), with errors that do not overlap the author's, grounded in outcomes, and with a reference the checked agent cannot reach. Corollaries: a check consulted freely becomes a target; generate what can be generated; a check that fails open is not a check; a harness claim holds only as far as a re-runnable observed probe.

**Check classes used below:** derivation · executed behaviour · probe observed once · presence · self-judgement · fresh-judgement · operator · honour (none).

---

## 0. The one-paragraph picture

Every check in this band runs **code that sits in the checked agent's own working tree**. Most of them check **presence**: a cue exists, an attestation file exists, a `closed_as` value exists, a `--by` string exists. Rulings recorded as "the operator's" are **typed by the agent**. `done.py`, the reference pattern, freezes the *test bytes*, but the agent itself can perform the *agreement* and the *close*. So the frozen reference is real only in the middle of its lifecycle, not at either end. The harness gates enumerate tool names and git subcommands, which leaves holes. And the harness capability claims rest on probes from August against CLI builds that have since been superseded, with no mechanism that notices when a probe has gone stale.

---

## 1. Findings ranked by severity

### S1. The floor that gates commits runs from the author's own working tree
- **Where:** `.git/hooks/pre-commit:6-11,103` (`MDLLM="$ROOT/tools/mdllm.py"`, then `mdllm_python "$MDLLM" precommit`). The body comes from `tools/markdownllm/hook_contract.py:158`. The harness hooks do the same: `.claude/settings.json:17-60` call `$ROOT/./tools/mdllm.py harness-event …`.
- **What it promises:** "the git pre-commit hook is the complete enforcement boundary… for every hand" (`harness_ports.py:150-160`, `precommit.py:9-18`).
- **How it is checked:** executed behaviour, but the checker's code is the **working-tree** copy (not even the staged copy). At the framework root an agent can edit `tools/markdownllm/precommit.py`, `touchpoints.py` or `validation.py`, and the next commit is judged by the edited floor. CI (`.github/workflows/validate.yml`) also runs the commit's own code, so it inherits the same reach. `session._floor_status` (`session.py:371-419`) compares the installed hook bytes against `hook_contract.py`, which is itself in the tree.
- **Fails:** closed in form, open in substance.
- **Within the agent's reach:** yes, fully. Changes to `tools/markdownllm/*.py` are not a definition surface (`touchpoints.py:113`, `DEFINITION_SURFACE_TYPES` covers thing types only), so they owe no cue or walk.
- **What the principle implies:** run the gate from a **pinned floor outside the author's reach**: the last release commit (`refs/remotes/origin/verified-release`, already used in `README.md:97`), or an installed copy outside the worktree. A floor change then takes effect only after an operator re-pins it. This is `done.py`'s freeze applied to the floor itself. Also make changes under `tools/markdownllm/` a gated surface.
- **Planners likely missed this:** the evolution-loop and deterministic-floor discussion treats the floor as the independent checker. At the root it is not: it is co-authored by the agent it checks.

### S2. Merges, cherry-picks and rebases skip the floor entirely, and this is the worktree workflow
- **Where:** `hook_contract.py:302-306`. `HOOK_BODIES` installs only `pre-commit`, `commit-msg` and `post-commit`. There is no `pre-merge-commit`, `pre-push` or `post-rewrite`. The harness gate regex `lifecycle_runner.py:396` (`\bgit\b[^\n;&|]*\bcommit\b`) and the prefilter `adapters/claude_code.py:93` (`*git*commit*`) do not match `git merge`, `git cherry-pick`, `git rebase` or `git am`.
- **What it promises:** every commit meets boundary, validate, coherence and cues.
- **How it is checked:** none for these paths. A clean `git merge` runs `pre-merge-commit`, which is not installed. Cherry-pick and rebase run no pre-commit at all. The `MERGE_HEAD` branch in the pre-commit body (`.git/hooks/pre-commit:76-81`) covers only a conflicted merge concluded with `git commit`.
- **Fails:** open, silently.
- **Within the agent's reach:** these are the normal operations for landing worktree branches. Memory records cherry-picked worktree commits as a common practice, and this session is itself running in a worktree.
- **What the principle implies:** install `pre-merge-commit` and `post-rewrite` (re-validate HEAD and refuse or report), or better a `pre-push`/watch-side floor over every commit in a range. A floor that re-runs over `last-validated..HEAD` from the pinned floor (S1) catches every path, `--no-verify` included.

### S3. `--no-verify` (and plumbing) bypasses every git-side leg, and nothing downstream catches it in time
- **Where:** `kernel.md:58` ("Never `--no-verify`") is honour only. The Claude PreToolUse gate runs only the `cues --staged` step (`harness_ports.py:186-191`). It neither refuses nor notices `--no-verify`, so in Claude Code a `--no-verify` commit loses validate, boundary and coherence. `git commit-tree` plus `update-ref` bypasses everything.
- **Downstream:** CI runs only on push to `main` (`validate.yml:2-4`), and pushing at the root is the operator's release act, so a bypass is first seen at release. CI also has **no `cues` leg and no `boundary` leg** (compare `validate.yml` steps with `precommit.py:_LEGS`). The watcher's floor check (`watch.py:1019-1037`) runs `validate_corpus` only: no cues, coherence or boundary.
- **Fails:** open.
- **What the principle implies:** add a `--no-verify`/`-n` refusal to the harness gate (cheap). The real fix is the after-the-fact range re-check from S2/S1. Add the `cues` and `boundary` legs (where the boundary file exists) to CI and to the watcher.

### S4. Done files: the frozen test is real, but the agreement and the close are the agent's own acts
This is the reference pattern, so these gaps matter most.
- **(a) The agreement is self-performed.** `done.py:1010-1036`: inside a Claude or Codex session, `mdllm done agree --by <name>` succeeds; it only prints "a false agreement is visible in git". `agree()` (`done.py:626-636`) writes `agreed_by` as a free string. `kernel.md:30` and `templates/skills/done-flow/SKILL.md` step 3 tell the **agent** to run it. Class: honour (an operator yes in chat that no mechanism observes). **Contradiction:** the write-gate refusal text (`done.py:380-383`) says "agreeing a test of done is the person's act, not the agent's — they run `mdllm done agree` themselves". The CLI and the kernel say the opposite.
- **(b) Re-agreement is not refused.** `_check_agreeable` (`done.py:560-573`) checks only that the files are committed. An agent can change the guarded test through Bash, commit it (the floor does not report drift as an Error; `done.py:196-240` has no drift finding), and run `done agree --by …` again at the new HEAD. The "frozen" reference is then re-frozen at the agent's bytes.
- **(c) Closing opens the guard.** `guard_decision` skips any done file with `closed_as` set (`done.py:363-365`). Setting `closed_as` is not a guarded edit, so an agent can close the file first and then edit the guarded test freely.
- **(d) Closing requires no passing run.** `done run` writes `evidence/done-runs/<id>/<stamp>.log` (`done.py:492-498`), and **nothing reads it**: there is no other reference to `done-runs` in `tools/markdownllm/`. `closed_as: finished` is checked only for vocabulary (`done.py:232-239`). Done-flow step 7 ("Close") is honour. This is the exact "faking done" failure the done file exists to stop.
- **(e) The write gate covers only Write, Edit and MultiEdit** (`.claude/settings.json:52`, `claude_code.py:97`). Bash (`sed -i`, `Set-Content`), PowerShell, NotebookEdit and `mcp__terminal__run_in_terminal` all escape it. On a parse failure or a missing path it allows (`done.py:329-341`). With no interpreter it fails **open** by design (`lifecycle_runner.py:631-638`). Codex has no write gate at all (`things/plans/done-first-working-model.md:205`). The docstring "the agent cannot" (`done.py:21-24`) overclaims.
- **(f) The guards list is declared by the agent**, so helpers and conftest files the command imports can be left out of it.
- **What the principle implies:**
  - The agreement must come from outside the agent: the operator's harness choice-prompt answer read from the harness transcript (precedent: `done.py` already parses Claude transcripts for cost, `claude_project_dir_name`, `done.py:651`), or an operator-signed commit.
  - Refuse re-agreement of an agreed file without a fresh observed yes.
  - Make the floor refuse `closed_as: finished` unless a run record exists **at or after** the agreed commit whose guards match. Better: the floor re-runs the command itself, or verifies the log's hash against the agreed bytes.
  - Keep the guard on until the floor has verified the close.
  - Make drift a commit-time Error, not only an on-demand report.

### S5. Execution attestations, the "it really ran" evidence, are self-written and forgeable
- **Where:** `harness_diagnostics.py:197-257`. The JSON lives in `.git/mdllm-harness-attest/<harness>/<moment>.json`. `source` is a free string. Any shell can run `mdllm harness-event claude-code session-start . sha256:…` and mint a `passed` attestation whose source reads "claude-code-project-hook". `doctor` reports "real-event execution" from it (`harness_diagnostics.py:480-510`; `docs/toolbox.md:116,123`). The session-gate attestation (`session.py:622-685`, `.git/mdllm-attest`) is the same: the agent can satisfy it by running `session-start` and discarding the output. `session.py:453-463` honestly limits its claim to "emitted".
- **Class:** presence / self-report. The definition hash binds the attestation to the *definition*, not to the *harness having fired it*.
- **What the principle implies:** take the observation from the harness's own record. Claude Code's transcript holds hook output keyed by `session_id`, and the probe apparatus already correlates `transcript_path` (`evidence/probes/claude-dispatch/README.md`). Label the current attestations "self-reported" in doctor.

### S6. Operator rulings are recorded by the agent in the agent's words
- **Where:** `templates/skills/walk-cue/SKILL.md` steps 3-4 ("Record their answer in their words"; `verdict` set by the agent). `templates/skills/end-session/SKILL.md` step 2 and `templates/skills/orient/SKILL.md` "Let go" (`reckon --keep <id> --reason "<their words>"`). Ticket "Standing" lists that carry rulings (`ticket.py:1-24`).
- **Gate:** the cue gate checks **presence** of a cue raised today, not a walk: "rate is one walk per subject per day (a cue created today, or in the delta, covers)" (`touchpoints.py:330-333`). An open, unwalked cue satisfies it, and later changes to the same subject that day pass. The commit-msg close (`.git/hooks/commit-msg`, `cues --message`) checks that the close is *met*, whoever met it.
- **Class:** self-judgement (the walk), honour (rulings), presence (the gate).
- **What the principle implies:**
  - A ruling field should carry a pointer to the observed prompt and answer (transcript event id), checked by the floor.
  - Verdicts of `not-inflection` are candidates for a fresh-judgement or different-family reviewer. The two-seat loop is the one place the estate already has uncorrelated errors (Claude and Codex).
  - Require `status: answered` to cover, not just a raised cue.

### S7. Harness gates enumerate tool names, so new tools escape them
- **Where:** the matchers `Bash|PowerShell` (`settings.json:42`), `Write|Edit|MultiEdit` (`:52`) and PostToolUse `Write|Edit` (`:30`). Codex `^Bash$` (`adapters/codex.py:90`).
- **Escape routes:** `mcp__terminal__run_in_terminal`, NotebookEdit, any MCP shell, and commits from a script file (`bash land.sh` contains no `git … commit` text, so `gate_applies` returns False and the call is allowed silently; `lifecycle_runner.py:410-430,571-575`).
- **Fails:** open (silence is allow).
- **What the principle implies:** a gate that is a convenience is acceptable only if git behind it is complete, and S1 to S3 show it is not. Either invert the matcher (match all tools, prefilter by payload) or stop calling the harness gate a gate.

### S8. Harness capability claims are older than the builds they describe, and nothing notices
- **Where:** `evidence/harness-capability-evidence-matrix-2026-08-20.md`. Claude Code is verified on CLI **2.1.229/2.1.233** (August). The matrix itself says every surface is "not-tested for the current fingerprint/receipt definition".
- **No committed probe record exists for:** the PreToolUse commit gate (built 2026-10-05), the pre-write done gate (2026-12-16), or the deny-envelope semantics. `grep PreToolUse evidence/*.md` hits only the Antigravity record. The claims rest on unit tests that simulate the hook input plus live use.
- **README (authored, not generated) claims:**
  - `README.md:164` "Claude Code CLI **and desktop**. Verified…": the cited no-adapter record says the interactive desktop is *not* covered (`evidence/claude-no-adapter-entry-probe-2026-08-17.md:95`).
  - `README.md:82` "Claude, Codex and **GLM are tested**": no evidence record mentions GLM.
  - "`/orient` accepted on 2.1.283": a single observation, held in memory and not in `evidence/`.
- **What exists:** the probe apparatus (`evidence/probes/claude-dispatch/{install,probe}.py`) can be re-run. Nothing re-runs it, and nothing compares the installed harness version (`claude --version`, `codex --version`) with the build an evidence record names. No module reads the harness version (`grep` found none).
- **What the principle implies:** generate the README adapter rows from evidence frontmatter (build, date, probe id). Add a doctor and session-start line when the running harness build is newer than the newest probe record for a claimed capability. Re-run the dispatch probe on each harness upgrade, the way `done.py` re-runs a frozen test.

### S9. Test seams and repository options the agent can reach that loosen the gate
- **`MDLLM_TODAY`** (`clock.py:23-33`). Git hooks inherit the environment of `git commit`, so `MDLLM_TODAY=… git commit` moves the day the **real** gate sees: the cue window, the reckoning close and the age rules (`reckon.py`, `touchpoints.py`, `archive.py` and `model.py` import it). The docstring says "the seam is for tests", but nothing enforces that.
- **`options: {git_gate: report}`** (`touchpoints.py:945-970`). It is read from HEAD, so it cannot loosen its own commit, but a two-commit sequence (flip the option, then commit freely) does. Nothing requires an operator act for the flip, and `_schema.yaml` is not a definition surface. Same for `session_gate`.
- **`MDLLM_UNATTENDED`** (`touchpoints.py:339`, `reckon.py:1209`) only changes advisory text. "An unattended run never answers" (walk-cue, end-session and retrospective skills) is honour.
- **What the principle implies:** ignore `MDLLM_TODAY` unless running under the test harness (for example, require a pytest marker env var as well and refuse in a hook context). Make a loosening of `git_gate`/`session_gate` an operator-gated change, refused by the pinned floor unless the commit carries an observed operator yes.

### S10. Publication authority is typed by the agent
- **Where:** `publish.py:14-19,100-106`. `--authorize-once` is a flag any caller passes. `git.autopush: true` sits in the agent-editable AGENTS.md. A plain `git push` is ungated: there is no pre-push hook and no PreToolUse push rule.
- **Gate:** the post-commit leg fails open by design (`.git/hooks/post-commit:62-65`); that is correct for publication.
- **Class:** honour, plus the harness permission prompt (operator). AGENTS.md "Irreversible Actions" admits it "holds only as far as a mechanism enforces it".
- **What the principle implies:** an irreversible act needs an out-of-reach gate. Today that is only the harness permission mode, which is configuration the operator owns. Name it as such, and consider a PreToolUse rule that refuses `git push` and `mdllm publish --authorize-once` without an observed operator answer.

### S11. Skills, `skills_used`, and the bound-skill rituals
- **Derivation (good):** the skill copies are byte-projected and drift-checked at commit (`skills.py:252-290,575-670`). Vocabulary drift is checked against the schema (`skill_vocabulary.py`).
- **Self-report:** `skills_used` and `Skill:` commit lines (`skills.py:51-53,978-1006`) record use but do not observe it. The harness transcript holds the real Skill tool calls.
- **Honour:** invoking orient, end-session and retrospective. The orient skill's "kernel must end with its trailer… say so" (`templates/skills/orient/SKILL.md`) is self-judgement over output the agent may never request. The deferred kernel "read is owed" (`AGENTS.md` Tier 0; `session.py:823-855`) is checked by nothing.
- **What the principle implies:** cross-check `skills_used` against transcript Skill events. Make "kernel read this session" observable: a transcript event showing `session-start --kernel` output, or a cheap challenge only the read contract answers.

---

## 2. Mechanism-by-mechanism table

| # | Mechanism (file:line) | Promise | Check class | Fails | Agent can reach or skip | Principle implies |
|---|---|---|---|---|---|---|
| 1 | git pre-commit hook (`hook_contract.py:158`, installed `.git/hooks/pre-commit`) | every commit meets boundary/validate/coherence/cues | executed behaviour | closed (no Python → exit 1, `:68-71`; frozen-index CAS `:84-112`) | code in the worktree (S1); `--no-verify`; merge/cherry-pick/rebase skip it (S2); `MDLLM_TODAY` (S9); `git_gate: report` (S9); edit `.git/hooks` or `core.hooksPath` (reported at next session start only, `session.py:371-419`) | pinned floor; range re-check |
| 2 | commit-msg hook (`hook_contract.py:261`) | boundary on the message; session-end close met | executed behaviour + presence | closed | `--no-verify`; the close is met by the agent | observed operator answers |
| 3 | post-commit autopush (`hook_contract.py:230`) | publish where declared | executed | open (by design) | AGENTS.md `git.autopush` is editable | operator-owned authority |
| 4 | Claude SessionStart (`settings.json:17-27`; `harness_ports.py:162-175`) | estate-sync then digest; kernel deferred loudly | executed; output-received probed once (Aug, 2.1.229) | open (advisory; `exit 0`) | runs automatically; the kernel read it defers is honour | observe the read; re-probe on upgrade |
| 5 | Claude PostToolUse validate (`settings.json:28-38`) | advisory feedback | executed | open (advisory, `claude_code.py:388-398`) | Bash writes skip it | fine as advisory; say so |
| 6 | Claude PreToolUse commit gate (`settings.json:40-50`; `lifecycle_runner.py:560-705`) | refuse commit of a definition surface with no cue | presence (cue raised today) | closed when the floor errors (`:619-630`); **open** with no Python (systemMessage, `claude_code.py:443-458`) and on any non-matching command | regex/prefilter holes (S2, S7); does not see `--no-verify`; worktree code | treat as convenience; match all tools |
| 7 | Claude PreToolUse write gate (`settings.json:52-60`; `done.py:326-386`) | agent cannot edit an agreed test | executed on Write/Edit/MultiEdit only | **open** on parse failure, a missing interpreter (`lifecycle_runner.py:631-638`) or a closed done file | Bash/PowerShell/MCP writes; close-then-edit (S4c) | see S4 |
| 8 | execution attestations (`harness_diagnostics.py:197-257`) | a real event fired | self-report | n/a | forgeable via `harness-event` | harness-transcript observation |
| 9 | session gate attestation (`session.py:622-685`; `validation.py:1538`) | contract emitted this session | presence (honestly labelled "emitted") | warn at root (`_schema.yaml:24-27`), strict where declared | agent runs `session-start` and ignores the output | add a read-observed level |
| 10 | `--assert-head` significant-read pin (`session.py:729-745`) | conclusions are drawn from one commit | derivation **when run** | closed when run | opt-in; nothing requires it before writing | require the pin in a review artifact's frontmatter and verify it at commit |
| 11 | cue gate rule set (`touchpoints.py:315-360,627-727`) | walk on detection | presence | closed | raise ≠ walk; one-per-day window; `git_gate: report` | require answered; out-of-reach reviewer for not-inflection |
| 12 | reckon close (`reckon.py`; commit-msg) | owed items decided, residue to operator | presence + honour | closed | `--keep --reason` typed by the agent | observed operator answer |
| 13 | done run / check / agree / guard (`done.py`) | agreed test frozen; pass recorded honestly | derivation (bytes at commit) + executed (`run`) | run refuses on drift | self-agree, re-agree, close-unverified, run log unread (S4) | S4 remedies |
| 14 | skills sync / coherence (`skills.py`) | copies current; names resolve | derivation | closed | — | good |
| 15 | skill vocabulary drift (`skill_vocabulary.py`) | skills do not instruct undeclared vocabulary | derivation | closed | — | good, generated reference |
| 16 | `skills_used` / `Skill:` (`skills.py:978`) | record of which skill guided a change | self-report | n/a | free text | transcript cross-check |
| 17 | seat (`seat.py:1-50`) | commits say who sat | self-declared (honest: "only the agent can know") | n/a | any clone can claim any seat | sign commits per seat, or bind the seat to a harness id |
| 18 | ticket (`ticket.py`) | one message per body; status = addressee | derivation (shape) | closed (`ticket_body: strict`) | turn authorship not checked; Standing rulings honour | author-seat check on turn flips |
| 19 | watch (`watch.py:1019-1037`) | wake only on a valid remote head | executed (validate only) at the remote ref, out of the worktree (good) | refuses (exit 4) | missing cues/coherence/boundary legs | add the legs; this is the natural place for the range re-check |
| 20 | estate-sync (`sync.py`) | ff-only, never push | executed | degrades to advisory | — | fine |
| 21 | publish (`publish.py`) | push only with authority, real branch, ff | guards executed; authority = honour | closed on guards | `--authorize-once` typed by the agent; raw `git push` | S10 |
| 22 | refresh (`refresh.py:1-5`) | absorb framework changes | derivation (blocks) + self-judgement (`--seal` "after the agent confirms semantic adoption") | — | seal is self-declared | seal needs an adoption check (managed-block currency plus a skills sync check is derivable) |
| 23 | dispatch payload (`dispatch_payload.py:1-25`) | emit, never point; all inputs supplied | derivation | refuses loudly | — | good |
| 24 | cloud bootstrap/workspace (`cloud_*.py`) | pinned framework commit; host checkout | derivation (`cloud_workspace.py:21-24` checks HEAD == `framework_commit`) | closed | — | good; "setup logs are not evidence of contract receipt" is honest |
| 25 | MCP server (`mcp_server.py:1-14`) | read-only; loopback only | executed (refuses a routable bind) | closed | — | good |
| 26 | adapter install / inspect (`adapter_install.py`, `claude_code.py:561-830`) | managed fragment current | derivation (byte compare) | refuses ambiguous input | settings.json is agent-editable; legacy projections accepted | fine; trust reported "unknown" honestly (`claude_code.py:358-384`) |
| 27 | runtime probe (`runtime.py`; hook resolver) | the interpreter can import yaml | executed | — | — | good; the probe imports the real dependency |
| 28 | CI (`validate.yml`) | floor self-tests + validate/provenance/kernel/index/coherence | executed | closed | runs the commit's own code; push-to-main only; no cues/boundary legs | pinned-floor job; add legs |

---

## 3. Instructions in AGENTS.md and kernel.md that rely on the honour system

These are instructed and not mechanised, or mechanised only as presence:

1. `post-write:commit`: "commit … before completing the response" (`AGENTS.md`, On Output). Nothing checks for uncommitted frontmatter edits at turn end. The Claude Code Stop hook is unused.
2. Tier 0: the deferred kernel "read … is owed before acting on domain state". Unobserved.
3. `orient`: "invoked the moment intent first touches domain state". Explicit only.
4. `end-session`: "at the end of any session where a domain was discussed". Explicit only; only the `session-end:` commit is gated.
5. `significant-read:pin`: run `--assert-head` before writing. Opt-in.
6. "Determine session intent before loading specs" / Tier 1 and Tier 2 routing. Honour.
7. "Never re-perform those checks by reasoning" (`kernel.md:24,60`). Honour.
8. "Never `--no-verify`" (`kernel.md:58`). Honour (S3).
9. "Never type a commit id; read it from `git rev-parse`" (`kernel.md:58`; walk-cue "Pin `raised_at` … never by hand"). Partly mechanised: done agree reads HEAD itself; for cues, unknown.
10. Irreversible actions: "ask, and use a gate where the workspace has one". Honour plus harness permissions (S10).
11. Done files: "the operator agrees it — a yes in chat is enough — and the agent records it" (`kernel.md:30`). Honour (S4a).
12. "Closed = terminal status + `closed_as`" with no proof of passing. Honour (S4d).
13. Walk "within the four bounds"; "ask the operator only for the residue". Self-judgement.
14. "Status reflects reality … *you* check truthfulness" (Validation Checklist). Self-judgement.
15. "Version incremented if substantive change to a stable spec". Self-judgement.
16. "An unattended run … never answers" (skills, `change-reconciliation`). Honour (S9).
17. `harness-event`: "Never by hand" (`docs/toolbox.md:123`). Honour, and forgeable (S5).
18. `pre-domain-scaffold:isolate`: "born only through `mdllm scaffold`". The tool does the sequence; using the tool is honour. The floor does refuse domain files in the framework repo via `boundary`/`.gitignore`, so this one is partly mechanised.
19. Refresh `--seal` "after the agent confirms semantic adoption". Self-judgement.
20. Seat "declared by the agent arriving". Self-declared.
21. Codex choice-tool use for rulings. Honour.
22. Conformance-roadmap "rule 2: the builder does not touch the acceptance check" (`tools/tests/test_conformance_phase1_watcher_floor.py:4-6`). Honour; the done write gate could enforce it, but only in Claude Code and only for Write/Edit.

---

## 4. What the planners will likely have missed

1. **The floor is not out of the author's reach at the root** (S1). The plan treats the floor as the frozen checker; there, it is code the agent edits, and floor-code changes owe no cue.
2. **The worktree landing path skips the floor** (S2). Merge, cherry-pick and rebase run no pre-commit hook, and the PreToolUse regex misses them too.
3. **`done.py` has holes at both ends** (S4): the agent agrees, the agent can re-agree, closing removes the guard, and the run log is never read. The reference pattern therefore needs its own fix before it is copied elsewhere.
4. **The contradiction in `done.py` itself:** the refusal text says the agreement is "the person's act", while the CLI, the kernel and the skill tell the agent to perform it.
5. **"Executed" in doctor means "a file the agent could write says so"** (S5).
6. **A test seam reaches the production gate** (`MDLLM_TODAY`, S9).
7. **CI and the watcher lack the cue and boundary legs** (S3), so the after-the-fact checkers miss exactly the gate the plan relies on.
8. **No mechanism notices that the harness has upgraded past its evidence** (S8). Authored README rows overclaim (desktop, GLM).
9. **An independent observer already exists:** the harness transcript, which `done.py` already parses for cost. It is the natural out-of-reach witness for operator yeses, Skill use, the kernel read and hook execution. Reusing it adds no new trust root.
10. **The two-seat Claude↔Codex loop** is the estate's only existing source of *uncorrelated* errors. Nothing routes self-judged verdicts (cue `not-inflection`, refresh seal, done close) to it.
