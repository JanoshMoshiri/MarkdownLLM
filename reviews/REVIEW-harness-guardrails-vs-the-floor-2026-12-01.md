---
id: review-harness-guardrails-vs-the-floor-2026-12-01
type: artifact
status: evolving
authorship: model-session
version: 1.0
created: 2026-12-01
origin: synthesised
exposed: false
tags: [review, harness, guardrails, hooks, permissions, sandbox, claude-code, codex, floor, ci, signing, field-research, model-authored]
informed_by:
  - id: conformance-roadmap
    commit: 758b3428130aa147f6b3344ee68d2c8002d58252
  - id: orchestration-specification
    commit: 758b3428130aa147f6b3344ee68d2c8002d58252
  - id: review-critical-comparison-2026-10-17-claude
    commit: 758b3428130aa147f6b3344ee68d2c8002d58252
linked_things:
  - id: conformance-roadmap
    relation: informs
    notes: "Asked by the operator on 2026-12-01: where a harness's safety checks intercept, and how that differs from the floor's record-level checks. Bears on Phase 1 (out of reach is CI; the signed seat) and on which guarantees the roadmap should not try to rebuild."
  - id: orchestration-specification
    relation: references
    notes: "The Hard Hooks table shows the pre-commit gate is delivered by Claude Code and Codex PreToolUse adapters. This review notes what that inherits from the harness layer."
  - id: change-reconciliation-specification
    relation: references
    notes: "The commit gate that refuses a definition-surface change until its walk is recorded."
  - id: standing-watch-specification
    relation: references
    notes: "The watcher reads committed state at the remote ref. Validating there before waking is drafted as Phase 1's first check and is not built yet."
  - id: review-critical-comparison-2026-10-17-claude
    relation: complements
    notes: "That review compared the framework against memory systems and prior art. This one compares it against the harnesses' own control planes."
---
# Harness guardrails act on the session; the floor acts on the record

## Summary

Claude Code and Codex CLI both intercept at every turn of the loop: prompt submit, before each tool call, at the permission decision, after the tool, at stop, compaction, and session start and end. They do it with hooks, rules, modes, an OS sandbox, a model classifier or reviewer, and admin-managed policy. The operator's framing holds for hooks and classifiers. They act on the model's inputs and proposed actions, they mostly last for one session, and they leave little attributable record. Three corrections apply. First, the harness layer is not only semantic. The sandbox is enforced by the operating system, permission rules are deterministic pattern matches, and managed policy outlives any session. Second, the floor is not wholly vendor-neutral. Its commit gate is itself delivered by the two harnesses' `PreToolUse` adapters, and its git pre-commit hook can be skipped with `--no-verify`. Only the CI run on push is out of the agent's reach. Third, the two layers guard different things. The harness can stop `rm -rf`, an exfiltrating `curl` or an unreviewed push before it happens, and the floor cannot. The floor can refuse an inconsistent record and re-check it on another machine and under another vendor, and the harness cannot. Neither layer proves that the record is true of the world, or who approved what, until signed approvals land.

## How this was researched

Only public sources were used: Anthropic's Claude Code and Agent SDK documentation, and OpenAI's Codex documentation and open-source repository. On 2026-12-01 the Codex pages at `developers.openai.com/codex/...` returned a 308 permanent redirect to `learn.chatgpt.com/docs/...`. Both URLs are listed. No leaked or unofficial source was used. Claims marked **[inferred]** are reasoning from the documents, not something the documents state. Both harnesses change weekly; the Claude Code pages cite version gates as recent as v2.1.302. Read every row as true on 2026-12-01.

## The interception map: Claude Code

| Point in the loop | Mechanism | Block | Modify | Inject / answer | Source |
|---|---|---|---|---|---|
| Session start, resume, compaction | `SessionStart` hook, plus `Setup` for init and maintenance runs | No | No | Injects `additionalContext` (10,000-character cap per value) | [hooks][cc-hooks] |
| Instructions loaded | `InstructionsLoaded` hook when `CLAUDE.md` or rules load | No | No | Observe only | [hooks][cc-hooks] |
| User prompt submitted, before the model sees it | `UserPromptSubmit`, `UserPromptExpansion` | Yes (exit 2 or `decision: block`) | No | Injects context. A blocked prompt never reaches the model | [hooks][cc-hooks] |
| Model proposes a tool call | `PreToolUse` hook: `permissionDecision` allow, deny or ask, and `updatedInput` rewrites the arguments | Yes | Yes | Injects context | [hooks][cc-hooks] |
| Permission decision | Rules are evaluated deny, then ask, then allow. "The first match in that order determines the outcome" | Yes | No | Then the permission mode applies, then the auto-mode classifier, then the user prompt or the SDK's `canUseTool` callback | [permissions][cc-perm], [SDK permissions][sdk-perm] |
| Permission dialog | `PermissionRequest` hook answers it instead of the user. `PermissionDenied` fires on an auto-mode denial and can return `retry` | Deny via its `decision` | No | **The harness answers in the user's place** | [hooks][cc-hooks] |
| Tool executes | Sandbox for Bash, PowerShell and Monitor: filesystem writes limited to the working directory, network through a proxy with an allow-list. Off by default. Seatbelt on macOS, bubblewrap on Linux and WSL2, "unsandboxed" on native Windows | OS-enforced | No | — | [sandboxing][cc-sbx] |
| After the tool runs | `PostToolUse`, `PostToolUseFailure`, `PostToolBatch` | Only `PostToolBatch` can stop the loop before the next model call | No | Injects context. The side effect has already happened | [hooks][cc-hooks] |
| Turn ends | `Stop` hook | Yes: blocking forces the model to continue | No | The reason is fed back to the model | [hooks][cc-hooks] |
| Subagent and tasks | `SubagentStart`, `SubagentStop`, `TaskCreated`, `TaskCompleted`, `TeammateIdle` | Yes, except `SubagentStart` | No | Injects context | [hooks][cc-hooks] |
| Context compaction | `PreCompact`, `PostCompact` | `PreCompact` can block | No | — | [hooks][cc-hooks] |
| Config or model change mid-session | `ConfigChange` (cannot block `policy_settings`), `PreModelSwitch` | Yes | No | — | [hooks][cc-hooks] |
| Session ends | `SessionEnd` | No | No | Observe only | [hooks][cc-hooks] |
| Across sessions | Managed settings (`allowManagedPermissionRulesOnly`, `allowManagedHooksOnly`, `disableBypassPermissionsMode`, `disableAutoMode`, sandbox `enabled` and `failIfUnavailable`) | A managed deny "can't be overridden" | — | Organisation policy | [permissions → managed][cc-perm], [hooks][cc-hooks], [sandboxing][cc-sbx] |
| Auto mode | A separate classifier model reviews actions not settled by rules. It sees user messages, tool calls and `CLAUDE.md`. "Tool results are stripped" | Yes | No | The blocked reason goes back to the model | [permission modes][cc-modes] |

The permission modes, in increasing autonomy, are `default`, `acceptEdits`, `plan`, `auto`, `dontAsk` and `bypassPermissions`. "Deny rules block in every mode, including `bypassPermissions`" ([permission modes][cc-modes]). A hook's `allow` "doesn't skip the deny-rule and ask-rule steps" ([SDK permissions][sdk-perm]).

## The interception map: Codex CLI

| Point in the loop | Mechanism | Block | Modify | Inject / answer | Source |
|---|---|---|---|---|---|
| Session or subagent start, after compaction | `SessionStart`, `SubagentStart` hooks | `continue: false` only after compaction | No | Injects context | [hooks][cx-hooks] |
| User prompt submitted | `UserPromptSubmit` | Yes | No | Injects context | [hooks][cx-hooks] |
| Each model request | `PreModelRequest`, `PostModelRequest` | No: "diagnostic only" | No | No | [hooks][cx-hooks] |
| Model proposes a tool call | `PreToolUse`: shell, `apply_patch`, MCP and local function tools. Hosted tools such as web search are not covered | Yes (deny) | Yes (rewrites input) | Injects context | [hooks][cx-hooks] |
| Command classification | Rules (`prefix_rule` in Starlark), decisions `allow`, `prompt` and `forbidden`, strictest wins. Marked experimental | `forbidden` blocks | No | **`allow` runs the command "outside the sandbox without prompting"** | [rules][cx-rules], [execpolicy README][cx-execpolicy] |
| Approval decision | `approval_policy` (`on-request`, `never`, a `granular` table; `untrusted` is retired). `PermissionRequest` hook can allow or deny. Optional `approvals_reviewer = "auto_review"`, which fails closed | Yes | No (the hook cannot rewrite) | **The harness or a reviewer model answers in the user's place** | [approvals & security][cx-appr], [hooks][cx-hooks] |
| Tool executes | `sandbox_mode`: `read-only`, `workspace-write` or `danger-full-access`. Network off by default. `.git`, `.agents`, `.codex` and `.aws` are read-only under `workspace-write`. Seatbelt on macOS, `bwrap` plus `seccomp` on Linux, a native sandbox on Windows | OS-enforced | No | — | [approvals & security][cx-appr], [sandboxing][cx-sbx] |
| After the tool runs | `PostToolUse` | "Can block with feedback that replaces the result, but can't undo side effects" | Replaces the result the model sees | Injects context | [hooks][cx-hooks] |
| Turn or subagent stops | `Stop`, `SubagentStop` | Yes: the `reason` becomes a new prompt | No | Yes | [hooks][cx-hooks] |
| Compaction, interrupt | `PreCompact`, `PostCompact`, `Interrupt` | Compaction can be stopped. An interrupt cannot be prevented | No | — | [hooks][cx-hooks] |
| Session ends | `SessionEnd` | "Advisory only" | No | No | [hooks][cx-hooks] |
| Across sessions | `requirements.toml`: `allowed_approval_policies`, `allow_managed_hooks_only`, restrictive `prefix_rule` entries, `allowed_approvals_reviewers` | Yes | — | Organisation policy | [approvals & security][cx-appr], [config.md][cx-config], [rules][cx-rules] |

Codex hooks are trust-gated by hash. A changed hook is skipped until it is re-trusted, and `--dangerously-bypass-hook-trust` skips that check for one run ([hooks][cx-hooks]). Codex's own documentation calls tool hooks "a useful guardrail, not a complete enforcement boundary" ([hooks][cx-hooks]).

## Testing the operator's framing

**"Harness checks act on the model's inputs and outputs."** Mostly yes. Every hook in both maps sits on a message or on a proposed tool call, and both harnesses can rewrite a proposed call (`updatedInput` in Claude Code, input rewriting in Codex `PreToolUse`). Two mechanisms are an exception: the sandbox acts on the operating-system process, not on the model's output. Neither harness documents a hook that changes model output text before it is shown. Claude Code's `MessageDisplay` fires while assistant text is displayed but cannot block ([hooks][cc-hooks]).

**"Sometimes with the harness answering instead of the model."** Partly. The documents show the harness answering in place of the **user**, not the model. `PermissionRequest` hooks, Claude Code's auto-mode classifier and Codex's `auto_review` all settle an approval the user would otherwise give. Separately, `Stop` hooks in both harnesses can reject the model's "I'm done" and feed a reason back as a new prompt, which steers the model without answering for it. A `UserPromptSubmit` block means the model never sees the prompt.

**"That's semantic."** Hooks and classifiers are. The rest is not. Permission rules and Codex rules are deterministic pattern matches over command text, and both vendors warn that such matching is fragile. Claude Code says Bash argument patterns "are fragile" and points to the sandbox for "enforcement that doesn't depend on the command text" ([permissions][cc-perm]). The sandbox is a kernel-level boundary. The honest description is a stack of controls: a semantic layer (classifier, reviewer, hooks with judgement), a syntactic layer (rules) and an OS layer (sandbox).

**"Session-scoped."** Hooks and modes are session-scoped. Approvals and policy are not. Claude Code's "Yes, and don't ask again" persists "Permanently per repository and command" for Bash, but only "Until session end" for file edits ([permissions][cc-perm]). Codex's TUI allow-list writes `~/.codex/rules/default.rules` for future runs ([rules][cx-rules]). Managed settings and `requirements.toml` persist across every session on the machine. Scoped to one machine and one vendor, then, but not to one session.

**"The floor's checks act on the committed record, are vendor-neutral and persist after the session."** True of the git pre-commit validation and of CI, with two qualifications. (a) The commit gate is delivered by the "Claude Code and Codex `PreToolUse` adapters where installed and active" (`orchestration.md` → Hard Hooks). It therefore inherits the harness layer's properties: it fires only in a harness that has the adapter, and it is a hook, which Claude Code by default lets through on error or timeout ([hooks][cc-hooks]). This repository's installed Claude Code adapter (`.claude/settings.json`, `PreToolUse` on `Bash|PowerShell`) sets no `onFailure`. When it finds no Python that can import `yaml`, it prints an empty line and exits 0, so the commit proceeds. The gate fails open when its runtime is missing, the same default the harness documents. The git pre-commit hook and CI remain behind it. (b) The git pre-commit hook "can be bypassed with the `--no-verify` option" ([githooks][git-hooks]), and hooks live in `$GIT_DIR/hooks` or `core.hooksPath` rather than in the commits that are fetched ([githooks][git-hooks]). So the local floor is a convention the agent is asked to keep ("never `--no-verify`"). It is not a boundary. The only layer out of the agent's reach is CI on push, and that is only as strong as branch protection. On GitHub, admins bypass protections unless "Do not allow bypassing the above settings" is enabled ([protected branches][gh-prot]).

## The comparison

| | Harness hooks | Harness rules and modes | Harness sandbox | Harness classifier / reviewer | Floor: git pre-commit | Floor: commit gate | Floor: CI on push | Floor: watcher at remote ref | Floor: signed approvals (coming) |
|---|---|---|---|---|---|---|---|---|---|
| **Acts on** | Prompts, proposed tool calls, tool results, turn end | Command text and tool names | OS processes: file writes, network | Proposed actions plus the conversation, without tool results ([cc][cc-modes]) | The staged record (structure, references, schema) | A staged definition-surface change and whether its walk is recorded | The pushed record, re-run on a clean machine | Committed state at the remote ref, not the worktree | Who approved a commit, verifiable by git ([verify-commit][git-vc], [protected branches][gh-prot]) |
| **When** | Each loop event, in-session | Each tool call | Each sandboxed command | Each unsettled action | `git commit` | The agent's `git commit` via `PreToolUse` | After push | Before waking the other seat | At push or merge (planned) |
| **Who can bypass** | The user (`disableAllHooks`, unless managed), an error or timeout by default in Claude Code ([cc][cc-hooks]), `--dangerously-bypass-hook-trust` in Codex ([cx][cx-hooks]) | The user changes mode or rules. Managed denies cannot be overridden ([cc][cc-perm]) | `dangerouslyDisableSandbox` retry, `excludedCommands` ([cc][cc-sbx]); a Codex `allow` rule ([cx][cx-rules]); `danger-full-access` | User approval of a blocked action; admins can disable it | Anyone with `--no-verify` | Any harness without the adapter, or a human at a plain terminal | Repository admins, unless protection forbids it ([gh][gh-prot]) | Not built yet as a validator: the first check is drafted as an expected failure (`conformance-roadmap`, Phase 1) | Holder of the signing key; branch protection setting |
| **Record left** | None unless the hook writes one | "Don't ask again" stored in settings or `default.rules`, with no approver identity ([cc][cc-perm], [cx][cx-rules]). OpenTelemetry `tool_decision` events carry the decision and its source, but **telemetry is off by default** in both ([cc][cc-otel], [cx][cx-adv]) | None durable **[inferred]** | `/permissions` → Recently blocked list, in-session ([cc][cc-modes]) | The commit itself, or nothing if refused | The cue and its walk, committed | The CI run log on the host | A commit pin per wake (designed) | A cryptographic signature on the commit |
| **Local session record** | Claude Code transcripts and checkpoints are swept "about 30 days" after last use by default ([checkpointing][cc-ckpt]). Codex keeps `history.jsonl` under `CODEX_HOME` unless `persistence = "none"` ([cx][cx-adv]) | | | | | | | | |
| **Travels across vendors or machines** | No: config format and events differ per harness | No | No | No | Yes, if the hook is installed in each clone | Only where an adapter exists (Claude Code, Codex today) | Yes: runs on the host's runners regardless of who pushed | Yes: reads git, not a session | Yes: any git can verify it |

## Where they overlap

- **Before a commit.** A harness `PreToolUse` hook on `git commit` and the floor's gate are the same mechanism. The floor uses the harness hook as its delivery route. A team could equally express the gate as a git hook alone. It would then be vendor-neutral but skippable with `--no-verify`.
- **Protecting `.git`.** Codex makes `.git` read-only under `workspace-write` ([cx][cx-appr]). Claude Code treats `.git` as a protected path that `bypassPermissions` will still write ([permissions][cc-perm]). The harness can stop an agent from rewriting hooks or history in its own session. The floor cannot. **[inferred]** That makes the harness the guard of the floor's own local machinery.
- **Unattended runs.** Claude Code's `dontAsk` and `denyInsteadOfPrompting` ([cc][cc-perm]) and Codex's `approval_policy = "never"` keep a headless run moving by refusing or never asking. The floor's rule that an unattended run "raises and files, never answers" is the record-level counterpart: it defers the ruling into a committed cue instead of an in-session refusal.
- **Push as the exit.** Claude Code's auto mode allows "pushing to any branch of the repository being worked on, subject to the blocked list and the remote's own branch protection" ([permission modes][cc-modes]). Both layers defer to the same out-of-reach authority, the remote's protection, at the same moment.

## What neither provides

1. **Prevention of external, irreversible effects that never touch the record.** The floor sees only what is committed. A sent message, a spent credit, a dropped production table or an exfiltrated secret leaves nothing for it to refuse. The harness can block these, but only probabilistically through a classifier ("does not guarantee safety", [permission modes][cc-modes]) or deterministically through a sandbox that is off by default in Claude Code and absent on native Windows ([sandboxing][cc-sbx]).
2. **Attributed approval.** Neither harness records *who* approved an action in a form that survives the machine. The floor today records *that* a walk or ruling happened, in a commit whose author field anyone can set. Signed approvals would close the gap for the record. Nothing closes it for the in-session approvals that never reach git.
3. **Truth of the record.** Validation proves the record is well-formed and self-consistent. CI proves it was checked out of reach. Neither proves that a decision record describes what actually happened. AGENTS.md principle 8 already says this: git holds accepted state, "not a claim that the record is true of the outside world".
4. **Proof that instructions were read and applied.** Hook injection proves bytes were delivered. The floor's `--assert-head` proves "byte currency only, not receipt, reading, application, or adherence" (AGENTS.md → Read Boundary). The harness documents make the same admission from the other side: conversational boundaries "can be lost if context compaction removes them" ([permission modes][cc-modes]).
5. **Survival of a stated limit across compaction.** A "don't push" in conversation is advisory in Claude Code's auto mode and "a deny rule is the more reliable option" ([permission modes][cc-modes]). The floor does not hold conversational limits either. Only a rule file, managed policy or a committed decision holds them.
6. **A guarantee against the operator.** Admins can bypass branch protection by default ([gh][gh-prot]), users can disable non-managed hooks, and the floor's local layer yields to `--no-verify`. Every layer ends at a human with the authority to switch it off. That is by design, and it is why the operator's signature, not a check, is the planned top of the stack.

## Being fair to the harnesses

They are doing a different job: keeping an autonomous process from harming the machine, the network and the user *during* the session, for every user, on every project, with no shared schema. For that job the in-loop position is the right one. Only a pre-execution check can stop an action whose consequence cannot be recovered. The floor cannot do that and should not try. Both vendors are candid about the limits: Codex hooks are "not a complete enforcement boundary"; auto mode "does not guarantee safety"; the sandbox's default "still allows reading credential files". The framework's own documents warn against overclaiming in the same way. On this evidence the defensible statement is narrow. The floor adds a record-level, cross-session and partly vendor-neutral check that the harnesses do not offer. It depends on the harnesses, and on the remote's protection, for the parts of the guarantee it cannot give itself.

## Sources

Claude Code and Agent SDK (Anthropic):
- [cc-hooks]: https://code.claude.com/docs/en/hooks
- [cc-perm]: https://code.claude.com/docs/en/permissions
- [cc-modes]: https://code.claude.com/docs/en/permission-modes
- [cc-sbx]: https://code.claude.com/docs/en/sandboxing
- [cc-otel]: https://code.claude.com/docs/en/monitoring-usage
- [cc-ckpt]: https://code.claude.com/docs/en/checkpointing
- [sdk-perm]: https://code.claude.com/docs/en/agent-sdk/permissions

Codex (OpenAI). `developers.openai.com/codex/...` redirected (308) to `learn.chatgpt.com/docs/...` on 2026-12-01:
- [cx-hooks]: https://learn.chatgpt.com/docs/hooks
- [cx-appr]: https://learn.chatgpt.com/docs/agent-approvals-security (from https://developers.openai.com/codex/agent-approvals-security)
- [cx-sbx]: https://learn.chatgpt.com/docs/sandboxing
- [cx-rules]: https://learn.chatgpt.com/docs/agent-configuration/rules.md (from https://developers.openai.com/codex/rules.md)
- [cx-adv]: https://learn.chatgpt.com/docs/config-file/config-advanced (from https://developers.openai.com/codex/config-advanced)
- [cx-execpolicy]: https://github.com/openai/codex/blob/main/codex-rs/execpolicy/README.md
- [cx-config]: https://github.com/openai/codex/blob/main/docs/config.md

Git and GitHub:
- [git-hooks]: https://git-scm.com/docs/githooks
- [git-vc]: https://git-scm.com/docs/git-verify-commit
- [gh-prot]: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches

In this repository: `orchestration.md` (Hard Hooks table, `pre-commit:gate` row), `change-reconciliation.md`, `standing-watch.md`, `things/plans/conformance-roadmap.md` (Phase 1, the signed seat), `AGENTS.md` (principles 7 and 8, the Read Boundary).

[cc-hooks]: https://code.claude.com/docs/en/hooks
[cc-perm]: https://code.claude.com/docs/en/permissions
[cc-modes]: https://code.claude.com/docs/en/permission-modes
[cc-sbx]: https://code.claude.com/docs/en/sandboxing
[cc-otel]: https://code.claude.com/docs/en/monitoring-usage
[cc-ckpt]: https://code.claude.com/docs/en/checkpointing
[sdk-perm]: https://code.claude.com/docs/en/agent-sdk/permissions
[cx-hooks]: https://learn.chatgpt.com/docs/hooks
[cx-appr]: https://learn.chatgpt.com/docs/agent-approvals-security
[cx-sbx]: https://learn.chatgpt.com/docs/sandboxing
[cx-rules]: https://learn.chatgpt.com/docs/agent-configuration/rules.md
[cx-adv]: https://learn.chatgpt.com/docs/config-file/config-advanced
[cx-execpolicy]: https://github.com/openai/codex/blob/main/codex-rs/execpolicy/README.md
[cx-config]: https://github.com/openai/codex/blob/main/docs/config.md
[git-hooks]: https://git-scm.com/docs/githooks
[git-vc]: https://git-scm.com/docs/git-verify-commit
[gh-prot]: https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-protected-branches/about-protected-branches
