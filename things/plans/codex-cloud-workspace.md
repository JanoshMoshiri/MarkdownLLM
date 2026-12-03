---
id: codex-cloud-workspace
type: plan
status: paused
version: 1.3
created: 2026-09-24
priority: high
tags: [adapters, bootstrap, cloud, publication]
linked_things:
  - id: cowork-adapter
    relation: references
  - id: framework-discovery-specification
    relation: implements
  - id: git-workflow-specification
    relation: implements
  - id: interface-specification
    relation: implements
  - id: codex-cloud-conversational-launcher
    relation: references
    notes: "Folded in 2026-12-03 and completed. Its Gate 0 (the live test of this route) and Gate 1 (the operator's choice of next intervention) sit under this plan's live-run acceptance, in Folded In 2026-12-03; its conditional launcher boxes come with them."
---

# Codex Cloud workspace

The operator approved building a reusable cloud bootstrap and conversational
configuration route on 2026-09-24, after reviewing the distinction between
Codex Cloud settings and the separate Agents API. The runtime must accept the
domain checkout the host already owns and materialise the public substrate
around it. Exposure: no; this is framework implementation state, not a fact
another domain needs to import.

## Built

- Adapter-owned files/settings through a neutral CloudWorkspacePort and
  `mdllm cloud configure/check/prepare`; Codex lifecycle binding remains separate.
- Strict JSON manifest; exact public-framework pin; temporary clone with
  isolation/collision checks; pinned private runtime; fresh/cached preparation.
- Shared Git-floor installation and domain validation; the session gate remains
  deferred until the working agent actually emits its contract. Setup writes
  no attestation and never substitutes log output for model receipt.
- Clone-local PR publication restraint; it can only reduce standing authority,
  never enable a send or rewrite the domain's AGENTS.md.
- A discoverable `configure-codex-cloud` skill, generated settings guide and
  a private preview path for reviewing an unpublished build.
- Linux fixtures exercise the real shell bootstrap, Git floor, fresh setup,
  cached maintenance, selected-HEAD/index preservation and strict session gate.
- Version 2 estate manifest assembles separately versioned reference domains,
  writable domains and ordinary code repositories around the host checkout.
  The framework excludes code Markdown from its corpus. Each extra repository
  has a declared GitHub URL, branch or commit, access intention, credential
  variable and publication policy. Existing version 1 bundles still read.
- Exact-repository credential helper takes a persistent environment variable
  name, never a token value in the manifest or Git config. Agent-time remote
  reads can be probed; setup-only secrets are not treated as agent credentials.
  Optional private boundary terms are installed only into ignored domain files.
- The primary clone's `mdllm.sync=observe` preserves Codex's selected HEAD;
  `mdllm.publication=pr` uses its host PR path. Secondary manual publication
  is distinct; `declared` defers to the owning domain's literal autopush rule.
  `cloud start` syncs before delivering the chosen domain's contract; `cloud
  start` also runs full triggers/imports coverage, and `cloud status` reports
  local drafts, history and cached publication comparisons. A local branch
  guard refuses automatic sends from a secondary checkout other than the
  manifest branch; declared automatic publication requires the remote default.
- A cloud diagnostic found that host checkout access did not become ordinary
  shell Git authentication for two private remotes. The fixture and claim
  boundary are recorded in `evidence/codex-cloud-git-boundary-2026-09-27.md`.

The implementation and user-facing instructions are in
`adapters/codex-cloud.md`. No VM, environment settings or GitHub repository has
been changed by the build. Public framework publication remains a separate
release event under the root's `autopush: false` policy.

## Remaining acceptance

- [ ] Authorised framework release: reconcile/version/changelog/publish, then
  regenerate a deployable bundle at the published commit.
- [ ] Adopt the generated files in the selected primary repository and publish
  them under that repository's policy; inspect its lifecycle adapter currency
  independently. Choose secondary repository roles and credentials explicitly.
- [ ] Configure the actual cloud environment and observe a fresh task plus a
  cache resume. Record setup execution, working-agent Tier-0 receipt, Git hook
  enforcement, project trust and lifecycle execution as separate facts.

The route is built and fixture-tested, not yet a live cloud compatibility claim.

## Folded In 2026-12-03

On the operator's approval of 2026-12-03, `codex-cloud-conversational-launcher`
is carried here and completed. Nothing was dropped. Its gates are this plan's
third acceptance box seen from the operator's side: the live run that box
asks for *is* Gate 0, and Gate 1 is what that run is read for.

**The desired experience (operator, 2026-09-27):** Cowork-like — start a
Cloud task, ask to spin up a workspace, then load other workspaces or
ordinary code repositories as the work requires, without a separate setup
script per workspace. On 2026-09-27 the operator chose to test the existing
primary-workspace route (this plan's) first. The launcher is a possible next
shape, not approved for implementation.

**Candidate shape, subject to live evidence.** One reusable launcher
repository and Cloud environment provide the host's required primary
checkout. A checked-in skill and bootstrap run in the *working agent* phase,
fetch an immutable published substrate pin, and assemble requested workspace
and code repositories as independent clones. Further repositories are
admitted mid-task only through an explicit, inspectable operation that checks
identity, revision, credentials, history, clean state and per-repository
publication policy. Each workspace receives its own floor and complete
session contract; ordinary code keeps its own hooks. This moves workspace
selection out of environment settings; it does not remove the one-time Cloud
environment or GitHub authorisation. The host's native diff/PR route belongs
to the launcher repository, not to a secondary clone, so a secondary
workspace's result needs its own reviewed Git publication path. Native shell
Git access to private secondary repositories must be proved in the setup and
agent phases independently (the 2026-09-27 diagnostic above found it did not
carry over); otherwise a scoped agent-phase credential is required.
Agent-phase network policy, cache lifetime and credential exposure are design
inputs, not assumed capabilities. No token belongs in a prompt, manifest or
committed URL.

### Gate 0 — test the current shape before deciding

- [ ] Run a real primary-workspace Cloud task, including a fresh setup and
      a cached maintenance run, and record what the host actually selects,
      what the model receives, which hooks fire, and whether the primary
      result can use the Codex PR route. (This is the third box above.)
- [ ] Probe remote Git reads in the *working agent* for the primary
      workspace and at least one additional private workspace or code
      repository; do not infer them from the connector or the setup log.
- [ ] Check secondary publication and local debt separately from the
      primary PR.
- [ ] Record the friction in changing the manifest, adding a repository,
      selecting the working workspace and handling credentials. Separate a
      fixture pass from a live Cloud result. This evidence review comes
      before any launcher implementation.

### Gate 1 — the operator chooses the next intervention

- [ ] After the live test, compare three options against the observed
      friction, and record which one solves the manual-setup problem without
      weakening workspace isolation, Git authority, contract delivery or
      publication visibility (a prompt-driven feel alone is not evidence):
      1. Keep each workspace as a primary-repository environment, with the
         existing `configure-codex-cloud` skill doing the occasional settings
         work; each primary keeps its native PR path.
      2. One launcher environment with task-time assembly, accepting a
         distinct publication mechanism for every secondary writable
         repository.
      3. A hybrid: primary environments where native PRs matter, plus a
         launcher for read-heavy or cross-workspace work.

### If the launcher is chosen (acceptance questions until Gate 1 is ruled)

- [ ] Specify the one-time environment boundary: primary launcher checkout,
      agent internet policy, repository authorisation and credential
      lifetime.
- [ ] Design a task-time `load` operation for workspaces and code
      repositories, including repeated loads, changed pins, dirty clones and
      failure recovery.
- [ ] Keep the primary/secondary publication distinction explicit; test a
      secondary commit through to remote receipt or a visible publication
      debt.
- [ ] Run a live Cloud task on a primary workspace plus an additional
      workspace or code repository and compare its operator steps, safety
      and reliability with the current adapter.

The reconciliation cues that name the launcher stay pointed at it; their
walks are records of what it was when they ran.

## Disposition 2026-10-20 (the reckoning)

**Paused.** The release half of box 1 happened — 3.49.0, published 2026-10-18 with the pin refreshed; the adoption and cloud-environment halves are the operator's, in a private workspace. Resumes when a cloud task is next run.

## Log

- 2026-12-03: `codex-cloud-conversational-launcher` folded in on the
  operator's approval — its candidate shape, Gate 0 (under the live-run box),
  Gate 1 and the four conditional launcher boxes, under Folded In 2026-12-03.
  Status (paused) unchanged.
