"""Floor-only domain refresh — the mechanical half of domain-refresh.md.

Reports the version delta and unseen CHANGELOG entries; regenerates the
domain-kernel managed blocks as the migration rail; `--seal` bumps
`framework_version_seen` after the agent confirms semantic adoption.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

from .yaml_loader import load_version_sentinel

from .domain_kernel import (add_missing_workflows_block, apply_domain_kernel,
                            build_domain_kernel_blocks, domain_kernel_status,
                            kernel_source_check, set_kernel_source)
from .model import parse_frontmatter
from .repo import version_lt

def _changelog_versions_since(changelog: Path, seen: str) -> list[str]:
    """Heading lines (`## [x.y.z] - date`) in CHANGELOG.md newer than `seen`."""
    if not changelog.is_file():
        return []
    out = []
    for line in changelog.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^## \[([0-9][^\]]*)\] - (.+)$", line.strip())
        if m and (not seen or version_lt(seen, m.group(1))):
            out.append(f"v{m.group(1)} ({m.group(2)})")
    return out


def cmd_refresh(args) -> int:
    """Floor-only domain refresh (review #7, Option A): the MECHANICAL half of
    domain-refresh.md. Reports the version delta and the CHANGELOG entries the
    domain has not yet seen, so the agent does the SEMANTIC adoption rather than
    diffing by hand. With --seal, bumps `framework_version_seen` AFTER the agent
    confirms adoption. Never rewrites the workspace's own skills — that is
    semantic, and stays the agent's job (the floor/agent split); the
    framework's managed skills it keeps current, and only copies it can
    prove it wrote."""
    domain = Path(args.path).resolve()
    agents = domain / "AGENTS.md"
    if not agents.is_file():
        sys.exit(f"mdllm: {domain} has no AGENTS.md — not a domain")
    try:
        text = agents.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        sys.exit(f"mdllm: refresh cannot read AGENTS.md as UTF-8 — {exc}")
    meta, _, agents_error = parse_frontmatter(text, source=agents)
    if agents_error:
        sys.exit(f"mdllm: refresh refused invalid AGENTS.md frontmatter — "
                 f"{agents_error}")
    fr = (meta or {}).get("framework_root")
    if not fr:
        sys.exit("mdllm: AGENTS.md has no framework_root — not a wired domain")
    froot = (domain / fr).resolve()
    sentinel = froot / ".markdownllm"
    if not sentinel.is_file():
        sys.exit(f"mdllm: framework_root `{fr}` does not resolve to a framework "
                 f"(.markdownllm not found at {sentinel})")
    try:
        sentinel_data = load_version_sentinel(
            sentinel.read_text(encoding="utf-8"), source=sentinel)
    except (OSError, UnicodeError, yaml.YAMLError) as exc:
        sys.exit(f"mdllm: refresh refused invalid/unreadable {sentinel} — {exc}")
    fv = str(sentinel_data.get("version"))
    seen = str(meta.get("framework_version_seen", "")) if meta else ""

    print(f"## Domain Refresh — {domain.name}\n")
    print(f"  framework_root : {froot}")
    print(f"  framework      : {fv}")
    print(f"  last seen      : {seen or '<unset — treat as fully stale>'}")

    # Framework skills (`the-framework-ships-skills-for-its-own-operations-
    # 2026-12-17`): managed, so they are kept current on every refresh —
    # installed when missing, updated only where the copy is provably the
    # framework's, a clash reported and left. Then the harness copies follow.
    managed_changed = _refresh_framework_skills(domain, froot, args.path)

    if seen == fv:
        print("\nUp to date. Nothing to refresh." if not managed_changed else
              "\nFramework version current; framework skills refreshed — "
              "commit skills/ and the harness copies.")
        return 0

    deltas = _changelog_versions_since(froot / 'CHANGELOG.md', seen)
    if deltas:
        print("\n  Versions not yet absorbed (semantic adoption is the agent's job):")
        for d in deltas:
            print(f"    - {d}")
        print("\n  Read those CHANGELOG entries + foundational spec versions, adopt new "
              "capabilities into domain skills/AGENTS.md, then re-run with --seal.")
    else:
        print("\n  Framework is ahead but no newer CHANGELOG entries parsed — verify by hand.")

    # Migration rail: regenerate the domain-kernel managed blocks so framework
    # improvements to the generated operative sections land as part of absorbing
    # the new version. Mechanical and idempotent — only the managed blocks change.
    present, _ = domain_kernel_status(text, build_domain_kernel_blocks(domain, meta or {}))
    state, why = kernel_source_check(domain, meta or {})
    if present and state != "ok":
        print(f"\n  domain-kernel blocks left as they are — {state}: {why}")
    elif present:
        text, added = add_missing_workflows_block(text)
        if added:
            agents.write_text(text, encoding="utf-8", newline="\n")
            print("\n  added the `workflows` block (workflows-emerge-from-use): the "
                  "entry file now names the workflow to follow per type")
        new_ag, written, _ = apply_domain_kernel(
            text, build_domain_kernel_blocks(domain, meta or {}))
        if written:
            new_ag = set_kernel_source(new_ag, domain, meta or {})
        if new_ag != text:
            agents.write_text(new_ag, encoding="utf-8", newline="\n")
            text = new_ag  # keep --seal's regex operating on the fresh text
            print(f"\n  regenerated domain-kernel blocks: {', '.join(written)} "
                  f"(commit AGENTS.md)")
        else:
            print("\n  domain-kernel blocks already in sync.")

    # Skills (skills-as-skills Phase 4): report, never convert. A workspace
    # still on the older `skills/*.skill.md` layout is told how far it is from
    # the standard shape and which command moves it; the moving is a separate,
    # deliberate `mdllm skills migrate --apply`, and dissolving role skills is
    # the workspace agent's semantic work.
    try:
        from .skills import plan_migration, sync_skills
        plan = plan_migration(domain)
        if plan.moves or plan.specification:
            print(f"\n  skills not yet in standard shape: {len(plan.moves)} to move"
                  + (f", {len(plan.specification)} specification file(s) to fold "
                     f"into AGENTS.md" if plan.specification else "")
                  + (f", {len(plan.role_skills)} role skill(s) to dissolve"
                     if plan.role_skills else "")
                  + f" — run `mdllm skills migrate {args.path}` (a dry run), "
                    f"then `--apply`")
        else:
            drift = sync_skills(domain, check=True)
            if drift.changed:
                print("\n  skill copies out of date — run `mdllm skills sync "
                      f"{args.path}` and commit the copies")
    except Exception as exc:  # the report must never break a refresh
        print(f"\n  skills: could not read the layout ({exc})")

    if args.seal:
        if "framework_version_seen:" in text:
            new = re.sub(r"(?m)^(framework_version_seen:).*$",
                         rf"\g<1> {fv}", text, count=1)
        else:
            new = re.sub(r"(?m)^(framework_root:.*)$",
                         rf"\1\nframework_version_seen: {fv}", text, count=1)
        agents.write_text(new, encoding="utf-8", newline="\n")
        print(f"\nsealed: framework_version_seen → {fv} "
              f"(commit the domain AGENTS.md to record the refresh)")
    return 0


# The ritual prompts that moved into framework skills' `references/` on
# 2026-12-17. A workspace born earlier still has its own copies in prompts/;
# refresh names them, never deletes them (a workspace's file is its own).
MOVED_PROMPTS = {
    "session-orientation.md": "orient", "domain-velocity.md": "orient",
    "evaluate-triggers.md": "orient", "surface-attention.md": "orient",
    "session-end-continuity.md": "end-session",
    "detect-conflicts.md": "retrospective",
    "review-schema-coherence.md": "retrospective",
    "review-skill-coherence.md": "retrospective",
}


def _refresh_framework_skills(domain: Path, froot: Path, path_arg: str) -> bool:
    try:
        from .skills import (manage_framework_skills, print_managed_report,
                             sync_skills, regenerate_inventory)
        report = manage_framework_skills(domain, froot / "templates")
        if report.installed or report.updated or report.clashes:
            print()
        print_managed_report(report, path_arg)
        synced = sync_skills(domain)
        for rel in synced.removed:
            print(f"  retired shortcut removed (sync wrote it): {rel}")
        for rel in synced.left:
            print(f"  left alone (not provably written by sync): {rel}")
        if report.changed or synced.changed:
            regenerate_inventory(domain)
        for name, skill in MOVED_PROMPTS.items():
            if (domain / "prompts" / name).is_file():
                print(f"  prompts/{name} now ships inside the `{skill}` skill "
                      f"(references/); this copy is no longer read by the "
                      f"rituals — delete it unless it carries the workspace's "
                      f"own edits")
        return report.changed or synced.changed
    except Exception as exc:  # the report must never break a refresh
        print(f"\n  framework skills: could not refresh them ({exc})")
        return False
