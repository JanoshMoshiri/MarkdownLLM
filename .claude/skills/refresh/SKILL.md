---
name: refresh
description: >-
  Refresh this workspace from a newer framework: take in what changed, adopt
  what applies, seal the version. Use when the digest reports framework drift
  or the operator asks to refresh or update the workspace.
id: refresh
type: skill
status: draft
version: 1.0
created: 2026-12-17
---

# Refresh

The tool does the mechanical half; adopting what changed is yours. Full spec:
`domain-refresh.md` → The Refresh Algorithm. `mdllm` below means the launch
route the workspace's AGENTS.md names.

1. **Run** `mdllm refresh .`. It prints the versions not yet absorbed,
   regenerates the AGENTS.md managed blocks, installs or updates the
   framework's own skills, and reports skill copies out of date.
2. **Read its skill lines.** A framework skill it could not prove it wrote
   (hand-edited, or the workspace's own skill under that name) is reported as
   a clash and left alone: tell the operator, who decides whether to keep it.
3. **Read the CHANGELOG** entries it lists, and the foundational specs they
   name. Note new capabilities and breaking changes.
4. **Adopt** what applies: AGENTS.md references, the workspace's own skills,
   workflows. Run `mdllm skills sync .` after any skill change. A change of
   meaning in the workspace's own rules is the operator's to approve.
5. **Hardening, operator step:** `mdllm doctor . --harness <name>`; review
   `mdllm adapter-install . --harness <name> --dry-run` before any apply.
6. **Seal and commit:** `mdllm refresh . --seal`, then commit with
   `refresh: absorbed framework v<version> changes`.
