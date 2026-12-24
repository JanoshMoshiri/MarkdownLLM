# MarkdownLLM

*The record that becomes what training is for a model — kept in files you can read and correct, rather than weights no one can open.*

[The guides as a site](https://janoshmoshiri.github.io/MarkdownLLM/) · [20-minute setup](docs/quick-setup.md) · [Glossary](docs/glossary.md) · [Limitations](docs/limitations.md)

## What it is

MarkdownLLM is a cross-vendor, cross-platform framework for creating expert AI
agents. You define the job, from developing software and keeping accounts to
assisting with legal work. The agent builds its own workspace, and what it
learns and what you decide are kept as records it reasons from next time.

The agent's memory lives in Markdown files you can read and edit. Git keeps
the history, so you can reconstruct the workspace as it was and trace the
decisions that shaped it.

Every time a memory file is saved, a checker runs and the memories affected
by that change are updated with it, so the structure of the system is upheld
automatically.

## Who it's for

For anyone keeping records an agent will reason from for longer than anyone
will remember writing them: a regulated quality system, a set of procedures, a
body of decisions, a personal finance ledger. No expertise is needed at the
door — what the framework asks of you is the standing to say "this is true in
my workspace", and the checker supplies the record-keeping discipline.

## What a session looks like

```text
you    › /orient
agent  › Rules and today's state loaded. Two things matter: the refund policy
         changed last week, and the Q3 report is due in nine days.
you    › Raise the refund approval limit to £400.
agent  › Edited the rule. The commit was refused: seven records rely on it.
         I walked them — five still hold, I revised one (a worked example), and
         one needs you: does the new limit apply to refunds already queued?
you    › No, queued refunds keep the old limit.
agent  › Recorded your ruling and committed the change, its walk and the answer.
you    › /end-session
```

## What a record looks like

```markdown
---
id: refund-approval-limit
type: rule              # the workspace's own types, declared in _schema.yaml
status: current
created: 2026-04-01
linked_things:
  - id: finance-policy-2026
    relation: derived-from
---

# Refund approval limit

Support may refund up to £250 without a manager. Above that, the refund
waits for the finance lead's approval.
```

## How it's laid out

```text
MarkdownLLM/                 the framework: specifications, the mdllm tool, the floor
└── domains/                 the folder name is fixed; each workspace inside is yours
    └── your-workspace/      its own git repository, ignored by the framework's
        ├── AGENTS.md        the agent's entry contract
        ├── skills/          standard Agent Skills, one job each; the framework's own arrive at birth
        └── things/          the records
```

The framework and each workspace version independently. You create workspaces
from the framework folder, then open a workspace's own folder in your agent tool
and work there.

## Get started

You need git, Python 3.10 or later, and an agent tool that can read and write
files. It works with any agent that reads `AGENTS.md` — Claude, Codex, GLM and
Gemini (in Google Antigravity) are tested; Kimi is expected to work and not yet
tested.

<!-- generated:install -->

The newest release is **3.61.0**, commit `21d0488d16eb`. Fetch exactly
that commit, check the installer's bytes, then run it:

```bash
# macOS / Linux
RELEASE_COMMIT=21d0488d16eb81b51c9262604ab5d756f68b645f
INSTALLER_SHA256=911ea6a4ee6d02f567399b7aa21801ac6c55bbb00bfe90e899445e64bb148f28
git init MarkdownLLM
git -C MarkdownLLM config core.autocrlf false
git -C MarkdownLLM remote add origin https://github.com/JanoshMoshiri/MarkdownLLM.git
git -C MarkdownLLM fetch --depth 1 origin "$RELEASE_COMMIT:refs/remotes/origin/verified-release"
git -C MarkdownLLM checkout --detach "$RELEASE_COMMIT"
test "$(git -C MarkdownLLM rev-parse HEAD)" = "$RELEASE_COMMIT"
cd MarkdownLLM
printf '%s  install.sh\n' "$INSTALLER_SHA256" | sha256sum -c -
./install.sh
```

```powershell
# Windows (PowerShell 7+)
$ReleaseCommit = '21d0488d16eb81b51c9262604ab5d756f68b645f'
$InstallerSha256 = '4c9d58ece06daaef52dfef941e53c3bd42e6290326ea2903a2044bce53e8386f'
git init MarkdownLLM
git -C MarkdownLLM config core.autocrlf false
git -C MarkdownLLM remote add origin https://github.com/JanoshMoshiri/MarkdownLLM.git
git -C MarkdownLLM fetch --depth 1 origin "${ReleaseCommit}:refs/remotes/origin/verified-release"
git -C MarkdownLLM checkout --detach $ReleaseCommit
if ((git -C MarkdownLLM rev-parse HEAD) -ne $ReleaseCommit) { throw 'release commit mismatch' }
Set-Location MarkdownLLM
if ((Get-FileHash ./install.ps1 -Algorithm SHA256).Hash.ToLowerInvariant() -ne $InstallerSha256) { throw 'installer hash mismatch' }
./install.ps1
```

<!-- /generated:install -->

The installer checks prerequisites, installs PyYAML 6.0.3 and the git hooks, and
verifies the result with `mdllm doctor`. The pin above is written by `mdllm
docs` from the newest `release:` commit and checked at every commit, so it moves
with each release. The trust roots are this repository's identity and TLS, git,
and the package sources the installer offers to use with your consent; releases
are not yet signed.

Then open the `MarkdownLLM` folder in your agent tool and say what you want, in
one sentence:

> "Create a legal workspace for a UK Ltd: contracts, NDAs."

The agent creates the workspace — its folder and history, the kinds of record
it keeps, a first record or two — asking only what it cannot know, such as
which agent tool you use. Look at what it made, then open the new workspace's
folder and work there. It can be extended later with more record types,
workflows and links between workspaces. In Claude Code, start each session with `/orient` and
end it with `/end-session`. **[The 20-minute setup](docs/quick-setup.md)** walks
through it, and ends on turning a process you do into a workflow.

## Which agent tools work

The contract is plain files plus git, so it is portable by design — but whether
a product finds the entry file and runs the hooks is measured per product, not
assumed.

<!-- generated:compat -->

| Adapter | Also spelled | Lifecycle moments it binds | Binding shape |
|---|---|---|---|
| `antigravity` | — | `session-start`, `post-write`, `pre-commit` | project-bound |
| `claude-code` | `claude` | `session-start`, `post-write`, `pre-commit`, `pre-write` | project-bound |
| `codex` | — | `session-start`, `post-write`, `pre-commit` | project-bound |
| `cowork` | — | `session-start` | run-time-bound |
| `openclaw` | — | `session-start` | run-time-bound |
| `perplexity` | — | `session-start` | run-time-bound |

These are the adapters the tool registers, read from its registry. Registration means an adapter meets the framework's build-time contracts; it is not a compatibility claim. What each has been shown to do, on which product, is the evidence below.

<!-- /generated:compat -->

### What each adapter has been shown to do

- **`antigravity`** — Google Antigravity: the `agy` CLI 1.6.0 and the 2.0
  desktop app, Windows 11. Probes showed both run the workspace
  `.agents/hooks.json` on every event, inject session-start context, and obey
  a commit denial. Two recorded sessions, both on Windows. In the CLI:
  orient, a definition change refused and then walked, and the close. In the
  desktop app: orient, a write that broke the floor refused, and the close.
  Not yet shown: Linux or macOS.
  [CLI session](evidence/antigravity-adapter-live-session-2026-12-20.md) ·
  [desktop session](evidence/antigravity-adapter-desktop-session-2026-12-21.md) ·
  [hook probes](evidence/antigravity-cli-hook-probes-2026-12-18.md).
- **`claude-code`** — Claude Code CLI and desktop. Verified: entry file,
  lifecycle hooks, adapter-free floor; `/orient` accepted on 2.1.283.
  [Root dispatch](evidence/claude-phase6-no-adapter-and-root-2026-08-16.md) ·
  [no-adapter probe](evidence/claude-no-adapter-entry-probe-2026-08-17.md) ·
  [session start](things/plans/session-start-hardening.md).
  Claude Code on the web: one first-hand session on the framework root; the
  entry file and the session-start hook worked with no setup, and the shallow,
  hookless cloud clone it found is now repaired at session start. The
  disclosure-boundary file stays local, so that check does not run there
  ([first session](evidence/claude-code-cloud-first-session-2026-09-24.md)).
- **`codex`** — Codex CLI: verified on 0.147.0, Windows 11
  ([live dispatch](evidence/codex-cli-live-dispatch-2026-08-14.md) ·
  [acceptance](evidence/codex-phase6-post-6r-acceptance-2026-08-16.md)).
  Codex desktop: verified on the named builds, framework and nested
  workspaces ([operator acceptance](evidence/codex-gate-7-0b-qms-operator-acceptance-2026-08-18.md)).
  Codex Cloud, through `mdllm cloud`: a saved environment pinned to 3.52.0
  mounts the workspace and the framework side by side, and `cloud start`
  works when the agent runs it. Startup does not yet run on its own: an
  ordinary task answered before it
  ([live task, relayed](evidence/codex-cloud-live-task-2026-12-13.md) ·
  [adapter](adapters/codex-cloud.md)).
- **`cowork`** — Cowork. One run in a remote cloud sandbox, graded partial:
  the skill started, the floor blocked bad commits and publication was
  guarded, but the contract arrived cut short and its receipt was not proven.
  The local transport has not been run; the work is paused.
  [Remote evidence](evidence/cowork-remote-phase5-evidence-2026-08-19.md)
- **`openclaw`** — OpenClaw. Adapter built and accepted locally; package not
  yet published. [Integration](integrations/openclaw/README.md)
- **`perplexity`** — Perplexity. Adapter registered; no execution record yet.

Designed for, with no adapter and no execution record yet: Copilot, Cursor,
Windsurf, Gemini CLI.

Nothing without filesystem access — a chat window, a bare API call — can run
it. On Windows run the tool as `tools/mdllm.ps1`, elsewhere as
`sh tools/mdllm.sh`. Per-tool setup is in the [toolbox](docs/toolbox.md#harness-adapters).

## What is claimed, and what isn't

- **Shown:** typed records validated at every commit; a change to what other
  records rely on stopped at the commit, wherever the repository's gate is set
  to block, until a recorded question names every dependant
  ([what runs at every commit](docs/toolbox.md#what-runs-at-every-commit)),
  and that question held open at each session start until it is answered;
  decisions pinned to the commits they rest on; a workspace's whole history
  readable in git. The framework runs itself this way. Shown in two recorded
  instances: that a session reading the record predicts its operator's choice
  better than a session without it
  ([the insight](things/insights/the-record-answers-the-direction-question-first.md)).
- **New, and shown once:** a mistake that keeps coming back can become a check
  the workspace keeps, and the written rule it replaces is deleted. A
  scheduled run suggests these from the record; you decide on each one. One
  lesson has gone the whole way so far
  ([what it showed](things/plans/the-learning-loop.md#what-the-first-climb-showed-2026-12-24)).
- **Under test, one surface at a time:** which parts of the structure do the
  work — the computed "where did we get to" at session start, the status on
  every record, the change gate — and which are ceremony. The
  [eval record](things/artifacts/eval-record-2026.md) has the honest reading
  so far, and no conclusion is drawn until the cycles run. The older claim
  that this lets a *smaller* model match a larger one is a corollary, set
  aside as the claim to prove on 2026-11-08
  ([the ruling](things/decisions/the-eval-question-is-which-surfaces-carry-the-weight-2026-11-08.md)).
- **Not yet shown:** use by anyone outside the author's own workspaces, and
  coherence held over months measured against a plain notes folder. That
  comparison was withdrawn from the eval programme on 2026-11-08, so nothing
  is scheduled to show it.

## Read next

| | |
|---|---|
| [20-minute setup](docs/quick-setup.md) | install, one sentence, your first workspace and a workflow |
| [Glossary](docs/glossary.md) | every coined word, its plain name, its prior art |
| [Limitations](docs/limitations.md) | what it is not built for, what has been measured, and what the other memory systems do |
| [Operator guide](docs/operator-guide.md) | the steady state: what the tooling carries for you, and what is still yours |
| [Toolbox](docs/toolbox.md) | every subcommand, what runs at every commit, the harness adapters |
| [Several workspaces](docs/estate-mechanics.md) | sync, publication and change across repositories |
| [Framework map](docs/framework-map.md) | the specifications and how they connect |
| [AGENTS.md](AGENTS.md) | the agent's entry contract — the spec catalog and the principles live there |
| [CHANGELOG](CHANGELOG.md) · [reviews](reviews/) · [evidence](evidence/) | what shipped, what was reviewed, what was verified |

## FAQ

**Why not just a `CLAUDE.md` and a notes folder?** A notes folder costs less;
[limitations](docs/limitations.md) says what this adds. The folder fails one specific way:
when a rule changes, nothing knows which notes relied on it, and the agent reads
whichever it opens. Here the commit that changes the rule asks which notes
relied on it, and where the workspace's gate is set to block it waits until a
recorded question names every one of them
([what runs at every commit](docs/toolbox.md#what-runs-at-every-commit));
the agent walks them, you rule on what it may not settle, and the question
stays open at every session start until it is answered.

**Do I need to understand the specs?** No. They are written for the agent. You
need to know your own workspace.

**Why markdown and git?** Agents and people can both read and diff them, and
git keeps every accepted change with its reason.

**Why "MarkdownLLM"?** Markup pointed text at a parser; markdown pointed it back
at a person; the LLM is the first machine that reads it the way a person does.

**Is it production-ready?** It runs daily across more than a dozen private
workspaces — regulated compliance, finance and life operations among them — on
several machines. Each specification carries its own maturity (`draft`,
`evolving`, `stable`); `examples/` are small validated demonstrations, not
production load.

## Contributing · Licence

See [CONTRIBUTING.md](CONTRIBUTING.md). MIT licence — see [LICENSE](LICENSE).
Copyright (c) 2026 Janosh Moshiri.
