---
id: explorer-publication-readiness
type: plan
status: blocked
version: 1.2
created: 2026-08-27
priority: high
tags: [explorer, release, publication, windows, review, cleanup, uat]
linked_things:
  - id: explorer-publication-position
    relation: derived-from
  - id: markdownllm-explorer-comprehensive-review-2026-08-27
    relation: references
  - id: markdownllm-explorer-windows-distribution
    relation: references
  - id: markdownllm-explorer-comprehensive-review-remediation-2026-08-27
    relation: references
  - id: explorer-ui-increment-2026-08
    relation: references
    notes: "The increment this plan now gates: 0.3.0, accepted, trace green, lifecycle proven unsigned."
  - id: an-attestation-bound-to-a-whole-tree-hash-is-terminal-by-construction
    relation: informs
    notes: "Signing reseals the bundle. The signed build is a tree change, so the seal must follow it and nothing may follow the seal."
  - id: explorer-macos-and-navigation-sprint-2026-09
    relation: references
    notes: "Folded in 2026-12-03 and completed. Its open steps (I0, I4–I7), the 0.4.3 native-verification block by the same Smart App Control policy, and the Mac acceptance with the partner are carried under Folded In 2026-12-03. Its acceptance matrix, risk table and build evidence stay in that file."
disposition: keep-active
disposition_reason: "Blocked on the operator's own act — authorised Authenticode signing credentials and an RFC 3161 timestamp service — while Explorer is parked (2026-09-02). Not a stall: a wait with a named owner. Look again if Explorer is un-parked."
settles_when: 2027-01-18
---

# Explorer publication readiness

## Position at 2026-08-28

The candidate this plan gates is no longer 0.2.0. The 0.3.0 interface increment
landed, was accepted by the operator, and the trace passes at 70 of 70, sealed
at subject `51aac9bd`. The Windows installer was rebuilt on 0.3.0 bytes and the
**full lifecycle now passes** under identity-isolated verification — bundle,
install, launch, upgrade and uninstall, with the substrate byte-identical.

That is a material change to this plan's blocker. On 0.2.0 the unsigned
uninstaller was blocked before process start by Smart App Control, so the
lifecycle could not even be observed. It can now. What remains is *only* the
signature: the artefacts are unsigned, and a machine whose policy is stricter
than this one will still refuse them.

Also settled since v1.1: the changelog and the framework version decision, which
this plan deferred to the release boundary, are done — 3.37.0, with the sentinel
moved in all three places the floor requires together.

**One blocker, one shape:** an Authenticode certificate. It is a purchased,
identity-verified credential, not a change anyone can make to this repository.
The build route already signs the frozen application, the generated uninstaller
and the setup, with SHA-256 digests and RFC 3161 timestamping, failing closed on
partial inputs. Three routes were put to the operator — Azure Trusted Signing,
an OV certificate, or an EV certificate — and the choice is his.

Three human dispositions also stand open (`FR-RUN-004`, `FR-RUN-005`,
`FR-RUN-006`): the operator exercised those journeys on the 0.2.0 installed
application, and no 0.3.0 installer existed when he gave acceptance. Installing
the 0.3.0 setup settles all three.


This plan is the single carrier for publishing the current in-repository
Windows preview. It closes only when the reviewed release candidate, its
installer and the public claims all describe the same state.

## Current position

- [x] Standalone read-only Explorer implemented using Clean Architecture
  boundaries.
- [x] Native per-user Windows installer, shortcuts and tray lifecycle built.
- [x] Public installation and user guides use a generated fictional estate.
- [x] The stale evidence-seal blocker from the comprehensive review was
  corrected and the full technical trace was resealed on the corrected tree.
- [x] Operator acceptance is recorded; the installation and user guides are
  reconciled to the accepted product and current publication claim.
- [x] Operator performs and records the human-owned UAT dispositions: 30
  accepted and zero pending.
- [x] Correct or explicitly disposition the active upgrade/uninstall shutdown
  race identified by the comprehensive review.
- [x] Expand the retained adapter-swap evidence to all four declared ports, or
  narrow the requirement with explicit authority.
- [x] Reconcile the remaining non-blocking review findings selected for this
  release.
- [x] Before repository publication, resolve the two current baseline floor
  regression failures: the scaffold test's stale 12-item expectation after a
  ninth prompt was added, and the assemble test's environment-sensitive
  substring check against global Git configuration.
- [x] Run the documented release clean-up and prove ignored construction
  output is absent from the tracked release surface.
- [x] Rebuild the unsigned candidate from the final source, record its hash and
  retain it only as a local signing input.
- [x] Implement a fail-closed signed build for the frozen application,
  generated uninstaller and setup.
- [ ] Supply authorised Authenticode signing credentials and an HTTPS RFC 3161
  timestamp service, then build the signed release installer.
- [ ] Execute active install, upgrade and uninstall against the signed release
  bytes, reseal the seven dependent technical requirements and record the final
  signed hash.
- [x] At the final signed release boundary, generate the complete changelog
  from the unpushed commit range and make the framework version decision.
- [x] Preserve push and publication as a separate explicit operator act; no
  publication was performed in this session.

## Release claim

The truthful claim is **operator-accepted Windows preview candidate;
publication blocked on signing and signed-byte native verification**. The
source, reproducible packaging recipe and signing hooks are tracked. The
unsigned build is not a release asset.

## Done when

The final candidate passes framework and Explorer validation, all technical
blockers and human UAT items have explicit dispositions, the clean-up check is
complete, and the signed installer distributed to users is byte-identical to
the installer that completed the native lifecycle verification.

## Blocker evidence

The current subject is
`sha256:faab2f2cd91daea6dd0d39e358d506795d8e085a69cda7e6a1021820b74628ad`.
The unsigned setup candidate is 10,509,386 bytes with SHA-256
`a963d146e40e9813c522b2f87bb67dde4e48a3aa14f3d5a3516b3dd27ddf4c27`.
Windows Code Integrity event 3077 blocked the generated unsigned uninstaller
under policy `0283ac0f-fff1-49ae-ada1-8a933130cad6`; the operator's installed
Explorer was deliberately left untouched. Full detail is retained in the
review-remediation artifact and `windows-publication-gate.json`.

## Folded In 2026-12-03

On the operator's approval of 2026-12-03, the unfinished work of
`explorer-macos-and-navigation-sprint-2026-09` is carried here and that plan
is completed. Nothing was dropped. The current candidate is **0.4.3**; the
sprint's 0.4.0 and 0.4.1 evidence is historical for those exact bytes.

### Both platforms now wait on the same signature

The sprint's last Windows step hit this plan's blocker. The 0.4.3 browser
and targeted HTTP/security checks pass, including an observed browser
request for the packaged favicon (`explorer/tests/evidence/appearance-0.4.3.json`).
Native verification could not start: Windows Smart App Control rejected the
isolated verification installer with WinError 4551 (Code Integrity event
3077), the same policy block recorded under Blocker evidence above. The
installed 0.4.2 copy is unchanged; the versioned shortcut-icon routing is
built but awaits a permitted native installer run. Neither native acceptance
nor an installed upgrade is claimed for 0.4.3.

- [ ] Run the 0.4.3 native install / upgrade / shortcut-icon verification
      once a signed (or otherwise permitted) installer exists — the same act
      as this plan's signed-lifecycle box above.

### Mac acceptance with the partner (sprint I0, I4–I6)

The partner already runs the substrate and at least two workspaces on a Mac.
The route is the tracked `tools/open-explorer.sh` launcher, run by the
agent from the framework root (operator selection 2026-09-01). A Mac trial
reported a failure on 2026-09-05; the exact error and Mac/Python profile
were never captured, so the incident is not causally closed. The 0.4.1
correction fixed one definite Mac bug (`fcntl.fcntl` returns a bytes buffer)
and removed the inactivity lease; its record is
`explorer/tests/evidence/maintenance-0.4.1.json`, which leaves actual Mac
execution unclaimed.

- [ ] **I0.** If the corrected candidate does not start on the partner's
      Mac, retain its real diagnostic and return the run to modelling; do
      not patch by guesswork. Capture the exact error and the Mac, Python
      and CPU profile first.
- [ ] **I4.** Exercise the `F_GETPATH` final-path check's normal,
      symlink/rebinding and unavailable-path vectors on macOS; retain
      Windows and non-macOS behaviour. (The native Mac test must stay
      skipped on Windows, never reported as a Mac pass.)
- [ ] **I5.** Run the unit, contract, architecture, HTTP, safety and
      browser suites for the candidate being handed over. The traceability
      verifier deliberately did not reuse the 0.3.0 evidence index, so the
      full browser, performance, Windows-native and human acceptance seal
      is release evidence debt for the new subject, not a passed claim.
- [ ] **I6.** The partner can ask Claude Code to open Explorer; the agent
      runs the tracked launcher against the existing substrate without
      editing workspace files.
- [ ] **I6.** Every populated first-level `things/` folder appears in Memory
      for an agreed workspace, and at least one formerly omitted group opens.
- [ ] **I6.** From a file opened in the left tree while Memory is selected,
      a related reference and a valid rendered Markdown link each open their
      target visibly.
- [ ] **I6.** Refresh and browser back/forward preserve the expected reader
      surface.
- [ ] **I6.** Overview, Skills, Git history, Settings and quit/relaunch
      still work.
- [ ] **I6.** More than thirty minutes without browser/API activity leaves
      the same session usable; explicit stop and relaunch work on the actual
      Mac (the lease was removed 2026-09-05; Explorer stays up until stopped).
- [ ] **I6.** Before/after estate and Git observations show no
      Explorer-authored writes.
- [ ] **I6.** The partner reports the candidate usable or names a
      reproducible failing journey.

### Native Mac packaging — non-blocking lane (sprint I7)

- [ ] Decide whether the partner actually needs a double-click `.app` after
      using the launcher route.
- [ ] If yes, design and build `.app`/DMG on a Mac (menu-bar lifecycle,
      single instance, `.icns`) and verify its full install / upgrade /
      uninstall lifecycle.
- [ ] If public distribution is required, obtain Developer ID authority,
      sign, notarize and staple the exact accepted native candidate. An
      unsigned or unnotarized native bundle is not called publishable —
      the Mac twin of this plan's Authenticode wait.

**Evidence left in the folded plan, by pointer:** the Memory-discovery and
related-navigation contracts, the macOS delivery contract, the build
verification of 2026-09-01 (implementation `8c7d30a`, 166 tests, 21 of 21
safety mutations killed, the 0.4.0 wheel and Windows installer hashes), the
acceptance matrix, the assumptions and dispositions table and the risk table
all stay in `explorer-macos-and-navigation-sprint-2026-09`. Read it before
running I6.

## Log

- 2026-12-03: `explorer-macos-and-navigation-sprint-2026-09` folded in on the
  operator's approval — its open steps (I0, I4–I7), the 0.4.3 Smart App
  Control block and the Mac acceptance with the partner, under Folded In
  2026-12-03. Disposition and `settles_when` unchanged.
