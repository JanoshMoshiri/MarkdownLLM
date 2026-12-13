"""Domain-kernel managed blocks — the generated operative sections of a
domain's AGENTS.md.

The domain entry file (AGENTS.md) is the harness-loaded surface. Its
operative sections are generated into managed `<!-- generated:NAME -->`
blocks so the session-start imperative is never buried and cannot accumulate
residue across refreshes — the same drift-safe-by-construction property as
derived indexes and kernel.md. The generator owns ONLY the managed blocks;
frontmatter and authored identity outside them are preserved verbatim.
Anchor vocabulary follows orchestration.md. Opt-in: a domain whose AGENTS.md
has no managed blocks is left untouched and still boots by interpretation.
"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

from .model import (RESERVED_STATUSES, load_schema, parse_frontmatter,
                    schema_source)
from .repo import TIERS, framework_version, version_lt
from .repository_view import RepositoryView

DOMAIN_KERNEL_BLOCKS = ("standing-truth", "session-start", "tier-routing",
                        "types", "workflows", "hooks", "floor")

_FRAMEWORK_HARD_HOOKS = (
    "- `post-write:commit` — commit every created/modified frontmatter `.md` to the "
    "owning repo before completing the response. Anchor: `git-fs` (validation via the "
    "pre-commit hook) + `interpretation` (the commit act itself). The post-commit hook "
    "then publishes the validated commit (`mdllm autopush`) only when this domain declares "
    "literal `git: autopush: true` — absence/malformed/false are off; rejection is divergence surfaced, never "
    "forced (`autopush-moves-the-deliberate-act`).\n"
    "- `session-start:version-check` — performed in **Session Start** above. "
    "Anchor: `interpretation` by default, hardened to `harness-session` where "
    "an adapter binds it.\n"
    # Anchor label below matches orchestration.md (the authority): interpretation
    # by default, hardened to harness-session only where an adapter binds it.
    # A tenth-review finding caught this string saying `harness-session` while
    # the same file's Session Start step 0 said `interpretation` — two blocks of
    # the one file every domain boots from disagreeing on the primary axis.
    "- `session-start:estate-sync` — sync before orienting, performed in **Session "
    "Start** step 0 above: fetch + ff-only pull, bounded; divergence and dirty trees "
    "reported, never resolved; never pushes. Anchor: `interpretation` by default, "
    "hardened to `harness-session` where an adapter binds it.\n"
    "- `pre-domain-scaffold:isolate` — new domains are born via `mdllm scaffold`. "
    "Anchor: `git-fs`.\n"
    "- `pre-commit:gate` — where the harness projects it, a commit "
    "that changes a definition surface is refused until its walk is on record: "
    "`mdllm cues . --staged --raise` prefills the dependants as a checklist; walk "
    "them within the four bounds (definition surfaces, one hop, restatement-level "
    "edits, attended), ask the operator through the native choice prompt only for "
    "what you may not settle, commit again with the cue and the revisions "
    "(`change-reconciliation.md` → The Walk Runs On Detection). Anchor: "
    "`harness-session` where an adapter binds it; elsewhere `interpretation` via "
    "the `candidates` advisory.")


def _gen_block_re(name: str) -> "re.Pattern":
    return re.compile(
        r"(<!--\s*generated:" + re.escape(name) + r"\s*-->[ \t]*\n)"
        r"(.*?)"
        r"(\n[ \t]*<!--\s*/generated:" + re.escape(name) + r"\s*-->)",
        re.DOTALL)


def _dk_standing_truth(domain: Path, meta: dict,
                       view: RepositoryView | None = None) -> str:
    return (
        "You predict the next move — the next token, sentence, or action — from the "
        "stream of what comes next. You cannot predict its *consequence* the same way. "
        "Consequence is recoverable only in retrospect, by reasoning back over moves "
        "already made; it is not forecastable forward. Being asked to consider "
        "consequences does not change this: you can reason about them, you cannot "
        "foresee them. So when a move's consequence could not be recovered after the "
        "fact — anything that deletes, sends, spends, or otherwise cannot be taken back "
        "— that judgement belongs to the human and to the structure, not to a prediction "
        "of yours. Reach for the structure; defer the irreversible. This is orientation, "
        "not a hook the floor enforces. Full reasoning: "
        "`{framework_root}/things/insights/consequence-is-recoverable-only-in-retrospect.md`.")


def _dk_session_start(domain: Path, meta: dict,
                      view: RepositoryView | None = None) -> str:
    return (
        "**Run this before responding to the user's first request — the live request "
        "will pull you toward itself; resist until these are done.**\n\n"
        "0. **Estate sync** — `session-start:estate-sync` (anchor `interpretation`; "
        "an adapter may have run it already). If this domain is worked from more "
        "than one machine, run `python {framework_root}/tools/mdllm.py estate-sync .` "
        "*before* anything below — orientation and velocity read `git log`, and the "
        "log is only whole after the fetch. Fast-forwards are taken silently; "
        "DIVERGED/dirty are reported for the operator, never resolved; offline "
        "degrades to an advisory line. The sync walk never pushes — publication "
        "is the post-commit autopush leg (`autopush-moves-the-deliberate-act`), "
        "not a sync concern.\n"
        "1. Load `{framework_root}/kernel.md` — the operative kernel (rules without "
        "rationale). The hard hooks it carries are always active.\n"
        "2. Read the **open loops (forward)** the orientation generates — non-terminal "
        "work things + open conflicts, computed from the graph (`mdllm session-start`). "
        "Backward history is the commit stream (velocity); insight "
        "liveness is a graph property — see session-memory.md. (continuity.md is retired.)\n"
        "   For a full-corpus or otherwise significant read, pin the full "
        "`commit:<sha>` base emitted by `mdllm session-start`; immediately before "
        "writing its conclusions run `mdllm session-start . --assert-head <sha>`. "
        "Moved HEAD is a reconciliation stop, never permission to apply a mixed "
        "snapshot. This checks byte currency, not model reading or adherence.\n"
        "3. **Version check** — `session-start:version-check` (anchor "
        "`interpretation` by default, `harness-session` where an adapter binds "
        "it — your duty in an adapterless harness, not the environment's). "
        "Read `{framework_root}/.markdownllm` `version`; compare to `framework_version_seen` "
        "in this file's frontmatter. On mismatch: surface it, run "
        "`python {framework_root}/tools/mdllm.py validate .`, then offer "
        "`{framework_root}/domain-refresh.md`.\n"
        "4. **Orientation** — `session-orientation`: summarise what changed since last "
        "session (new things, status transitions) and run the scoped insight-staleness "
        "check (live insights — `active`, with a live inbound edge — × things changed "
        "since they were last touched).\n"
        "5. **Velocity** — `domain-velocity`, the counterpart to orientation: read `git log` "
        "over `things/` for what *should* have moved and hasn't (stalls, churn, untouched "
        "commitments). One line if the domain is healthy.\n"
        "6. **Triggers + attention** — `evaluate-triggers` then `surface-attention` (which "
        "consumes orientation's snapshot): scan things (or `things/_index/triggers.md` at "
        "scale) for fired conditions and order what needs the user.\n"
        "7. Then await intent.")


def _routed_names(domain: Path, subdir: str, suffix: str,
                  view: RepositoryView | None) -> list[str]:
    if view is None:
        folder = domain / subdir
        return (sorted(p.name for p in folder.glob(f"*{suffix}"))
                if folder.is_dir() else [])
    relative = domain.resolve().relative_to(view.root)
    prefix = "" if relative == Path(".") else relative.as_posix().rstrip("/") + "/"
    wanted = f"{prefix}{subdir}/"
    return sorted(p.name for p in view.list_paths(suffix=suffix)
                  if p.as_posix().startswith(wanted)
                  and "/" not in p.as_posix()[len(wanted):])


def routed_skills(domain: Path, view: RepositoryView | None = None) -> list[str]:
    """The skill filenames the tier-routing block routes — THE source any
    derived reading list must share (a-handoff-list-replaces-the-contract-
    it-points-at: derived from one source, a named file cannot go missing)."""
    return _routed_names(domain, "skills", ".skill.md", view)


def standard_skills(domain: Path, view: RepositoryView | None = None
                    ) -> list[tuple[str, str]]:
    """(name, description) for every `skills/<name>/SKILL.md` — the skill
    inventory as a harness shows it, by name and description (skills-as-
    skills plan, section 3). The folder names the skill; a description that
    cannot be read is shown as missing, never guessed."""
    rows: list[tuple[str, str]] = []
    if view is None:
        base = domain / "skills"
        files = (sorted(base.glob("*/SKILL.md")) if base.is_dir() else [])
        texts = [(p.parent.name, p.read_text(encoding="utf-8", errors="replace"))
                 for p in files]
    else:
        relative = domain.resolve().relative_to(view.root)
        prefix = "" if relative == Path(".") else relative.as_posix().rstrip("/") + "/"
        wanted = f"{prefix}skills/"
        texts = []
        for p in view.list_paths(suffix="SKILL.md"):
            rest = p.as_posix()[len(wanted):] if p.as_posix().startswith(wanted) else ""
            if rest.count("/") == 1:
                texts.append((rest.split("/")[0], view.read_text(p)))
    for folder, text in sorted(texts):
        meta, _, err = parse_frontmatter(text)
        desc = (meta or {}).get("description") if not err else None
        rows.append((folder, " ".join(str(desc).split()) if desc else
                     "_(no description — the floor reports it)_"))
    return rows


def routed_prompts(domain: Path, view: RepositoryView | None = None) -> list[str]:
    """The prompt filenames the tier-routing block routes; same rule."""
    return _routed_names(domain, "prompts", ".md", view)


def _skills_routing(legacy: list[str], standard: list[tuple[str, str]]) -> str:
    """The skill lines of the tier-routing block. A workspace still in the
    older layout keeps its line byte for byte until it migrates (`mdllm
    skills migrate`); standard skills are listed by name and description,
    the menu a harness shows by itself (skills-as-skills plan)."""
    out = ""
    if legacy:
        out += ("**Domain skills — the specification and write skills are "
                "required reading before any write (kernel, `write.thing` — "
                "not discretionary); load the read and workflow skills per "
                "session intent:** "
                + " · ".join(f"`skills/{s}`" for s in legacy) + "\n\n")
    if standard:
        out += ("**Workspace skills — standard Agent Skills "
                "(`skills/<name>/SKILL.md`, copied to each harness's own "
                "folder by `mdllm skills sync`). Load the one a task matches "
                "by its description, or the one a workflow stage names, "
                "before acting:**\n"
                + "\n".join(f"- `{n}` — {d}" for n, d in standard) + "\n\n")
    if not legacy and not standard:
        out += ("**Workspace skills:** _(none yet — a skill comes when the "
                "work needs one: `skills/<name>/SKILL.md` with a `name` and a "
                "`description` that says when to use it, then `mdllm skills "
                "sync`)_\n\n")
    return out


def _dk_tier_routing(domain: Path, meta: dict,
                     view: RepositoryView | None = None) -> str:
    t1 = TIERS["Tier 1 (full specs, load individually on demand)"]
    t2 = TIERS["Tier 2 (on demand)"]
    skills = routed_skills(domain, view)
    # prompts/ is routed here for the same reason skills are: a reading list
    # derived from this block is the only reading list a handoff can honestly
    # carry, and until 2026-08-09 the prompts were delivered (scaffold) and
    # named (Session Start) but routed nowhere — so every derived list
    # omitted them, invisibly (substrate sweep B1; field evidence 2026-08-08:
    # a bootstrap handoff inherited the omission and four session-start steps
    # ran without their instructions).
    prompts = routed_prompts(domain, view)
    t1_specs = " · ".join(f"`{{framework_root}}/{n}`" for n in t1)
    standard = standard_skills(domain, view)
    prompts_line = (" · ".join(f"`prompts/{p}`" for p in prompts)
                    if prompts else
                    "_(none on disk — `mdllm scaffold` delivers them; a domain "
                    "born earlier backfills per domain-refresh.md)_")
    t2_specs = " · ".join(f"`{{framework_root}}/{n}`" for n in t2)
    return (
        "**Tier 0 — always:** `AGENTS.md` (this file) · `{framework_root}/kernel.md`\n\n"
        "**Tier 1 — load a full spec only when the kernel doesn't settle it:** "
        + t1_specs + "\n\n"
        + _skills_routing(skills, standard) +
        "**Domain prompts — the Session Start block above names when each "
        "runs; any reading list derived from this file must carry them:** "
        + prompts_line + "\n\n"
        "**Tier 2 — on demand:** " + t2_specs)


def _dk_types(domain: Path, meta: dict,
              view: RepositoryView | None = None) -> str:
    """Generated from the corpus schema — the schema is the authority on the
    type vocabulary, and the 2026-08-01 estate sweep found the authored
    §Thing Types list lagging it in most active domains (the harness-loaded
    surface was the least-checked). Repeated drift promotes a fact into the
    floor: the list is now derived, so it cannot disagree with the schema.

    Two things this block does NOT do, both deliberate. It never cites a
    schema path it did not read (`schema_source` supplies the real one — the
    framework root's schema is at the root, a domain's is under things/), and
    it never renders descriptions for the *reserved* types: those are the
    tool's own vocabulary, `kernel.md` already names the set and routes each
    to its owning spec, and rendering them here would have drifted every
    estate domain's managed block at once."""
    try:
        schema = load_schema(domain, view)
    except Exception:
        schema = None
    try:
        source = schema_source(domain, view)
    except Exception:
        source = None
    source = source or "things/_schema.yaml"
    types = (schema or {}).get("types") or {}
    reserved = ", ".join(f"`{t}`" for t in sorted(RESERVED_STATUSES))
    if not types:
        return (f"No domain types declared yet — `{source}` is the "
                "authority when they land. Framework-reserved types are built "
                "into the tool: " + reserved + ".")
    lines = [f"**Declared domain types** (from `{source}` — the "
             "authority; regenerate on schema change):"]
    for typ in sorted(types):
        tdef = types[typ] if isinstance(types[typ], dict) else {}
        statuses = tdef.get("statuses")
        req = tdef.get("required_fields")
        desc = tdef.get("description")
        bits = []
        if isinstance(statuses, list) and statuses:
            bits.append("statuses: " + " / ".join(str(s) for s in statuses))
        if isinstance(req, list) and req:
            bits.append("required: " + ", ".join(str(r) for r in req))
        row = f"- `{typ}`"
        # An optional per-type `description:` — the schema documenting its own
        # vocabulary, beside `statuses:` and `required_fields:`. Absent in every
        # existing domain, so this rendering is byte-stable for all of them.
        if isinstance(desc, str) and desc.strip():
            row += " — " + desc.strip()
            if bits:
                row += " (" + " · ".join(bits) + ")"
        elif bits:
            row += " — " + " · ".join(bits)
        lines.append(row)
    lines.append("")
    lines.append("Framework-reserved types (built into the tool, no declaration "
                 "needed): " + reserved + ".")
    return "\n".join(lines)


def _dk_hooks(domain: Path, meta: dict,
              view: RepositoryView | None = None) -> str:
    parts = ["**Framework hard hooks (always active by config; anchor decides "
             "enforcement):**\n" + _FRAMEWORK_HARD_HOOKS]
    dh = meta.get("hard_hooks") or []
    if isinstance(dh, list):
        lines = []
        for h in dh:
            if not isinstance(h, dict):
                continue
            action = str(h.get("action", "")).rstrip()
            if action and not action.endswith((".", "!", "?")):
                action += "."
            lines.append(f"- `{h.get('hook', '?')}` — {action} "
                         f"Anchor: `{h.get('anchor', 'interpretation')}`.")
        if lines:
            parts.append("**Domain hard hooks:**\n" + "\n".join(lines))
    parts.append(
        "**Deliberate rituals — you invoke these; they never fire automatically:**\n"
        "- Session end → `session-end-continuity` (extract insights, disposition the "
        "standing insights and open conflicts, detect contradictions, manage open-loop "
        "things). Invoke via `/end-session` or natural "
        "language *when you judge the session worth harvesting* — the operator decides "
        "when a session is worth it, not the floor.\n"
        "- Retrospective → the reflexive scans `retrospective.md` binds to the ritual "
        "(conflict scan + whole-set triage, change-driven reconciliation, insight "
        "consolidation + conditions-met, schema + skill coherence), via "
        "`/retrospective`, when writing a `type: retrospective`.")
    return "\n\n".join(parts)


def _dk_floor(domain: Path, meta: dict,
              view: RepositoryView | None = None) -> str:
    return (
        "Structure (`id`/`type`/`status`/`created`), reference integrity, and schema "
        "conformance are owned by `python {framework_root}/tools/mdllm.py validate .` and "
        "enforced by the git pre-commit hook — never re-perform them by reasoning. Your "
        "validation duty is semantic only (metadata–narrative consistency, scope, "
        "staleness, duplicates); see `{framework_root}/validate.thing.md`.")


def _definition_texts(domain: Path, view: RepositoryView | None) -> list[tuple[str, str]]:
    """(repo-relative path, text) of every things/ file whose head declares
    `type: workflow-definition` — a cheap read, no history and no full scan,
    so the session-start path stays inside its budget."""
    out: list[tuple[str, str]] = []
    if view is None:
        base = domain / "things"
        if not base.is_dir():
            return out
        for p in sorted(base.rglob("*.md")):
            try:
                text = p.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            if re.search(r"^type:\s*workflow-definition\s*$", text[:1500], re.M):
                out.append((p.relative_to(domain).as_posix(), text))
        return out
    relative = domain.resolve().relative_to(view.root)
    prefix = "" if relative == Path(".") else relative.as_posix().rstrip("/") + "/"
    for p in view.list_paths(suffix=".md"):
        s = p.as_posix()
        if not s.startswith(f"{prefix}things/"):
            continue
        try:
            text = view.read_text(p)
        except Exception:
            continue
        if re.search(r"^type:\s*workflow-definition\s*$", text[:1500], re.M):
            out.append((s[len(prefix):], text))
    return out


def _dk_workflows(domain: Path, meta: dict,
                  view: RepositoryView | None = None) -> str:
    """The follow (workflow-state.md → Workflows Emerge From Use): per bound
    type, the workflow to follow and its stages, so following does not depend
    on the agent remembering to look. Generated from the definitions' own
    `carrier` and `stages`, which are the authority; a definition that binds
    nothing is not listed, a deprecated one is not in force."""
    from .workflows import carrier_types
    rows: list[str] = []
    for rel, text in _definition_texts(domain, view):
        fm, _, err = parse_frontmatter(text)
        if err or not isinstance(fm, dict):
            continue
        if str(fm.get("status")) == "deprecated" or not fm.get("id"):
            continue
        if str(fm.get("origin", "")).strip() == "external":
            continue
        types = carrier_types(fm)
        if not types:
            continue
        from .model import stage_skills
        stages = []
        for s in fm.get("stages") or []:
            if not (isinstance(s, dict) and isinstance(s.get("id"), str)):
                continue
            # A stage that names its skill (stages[].skill) says so here, so
            # following the workflow loads the right procedure; a stage
            # without one renders exactly as before.
            names = stage_skills(s) or []
            stages.append(s["id"] + (f" (skill {', '.join(f'`{n}`' for n in names)})"
                                     if names else ""))
        kind = "inferred from use" if str(fm.get("origin")) == "inferred" else "authored"
        rows.append(f"- {', '.join(f'`{t}`' for t in types)} → `{fm['id']}` "
                    f"({kind}) — {' → '.join(stages)} · `{rel}`")
    head = ("**Workflows in force.** Every thing of a type below is a run of the "
            "named workflow; its stage is its status. Before you change one's "
            "status, read the workflow's stage steps and follow them. A move the "
            "workflow does not declare is a departure: for an inferred workflow, "
            "revise it or name the slip; for an authored one, it is the "
            "operator's (`workflow-state.md` → Workflows Emerge From Use).")
    if not rows:
        return (head + "\n\nNone bound yet. When the record shows a path things of "
                "one type keep travelling, the agent writes it (`mdllm workflows "
                "--emergent`) and it appears here.")
    return head + "\n\n" + "\n".join(sorted(rows))


_DK_BUILDERS = {
    "standing-truth": _dk_standing_truth,
    "session-start": _dk_session_start,
    "tier-routing": _dk_tier_routing,
    "types": _dk_types,
    "workflows": _dk_workflows,
    "hooks": _dk_hooks,
    "floor": _dk_floor,
}


def build_domain_kernel_blocks(
    domain: Path, meta: dict, view: RepositoryView | None = None
) -> dict:
    """Canonical body for each managed block — the single source the generator
    writes and the drift check compares against, so the two cannot disagree."""
    return {name: _DK_BUILDERS[name](domain, meta, view)
            for name in DOMAIN_KERNEL_BLOCKS}


def domain_kernel_status(text: str, blocks: dict) -> tuple[list, list]:
    """(present_block_names, drifted_block_names) for an AGENTS.md text."""
    present, drifted = [], []
    for name, body in blocks.items():
        m = _gen_block_re(name).search(text)
        if not m:
            continue
        present.append(name)
        if m.group(2).strip() != body.strip():
            drifted.append(name)
    return present, drifted


WORKFLOWS_SECTION = (
    "## Workflows in This Domain\n\n"
    "<!-- generated:workflows -->\n"
    "_(managed by `mdllm domain-kernel` — do not hand-edit)_\n"
    "<!-- /generated:workflows -->\n\n")


def add_missing_workflows_block(text: str) -> tuple[str, bool]:
    """The one-time migration (workflows-emerge-from-use Phase 4): a
    kernel-shaped entry file that predates the `workflows` block gains its
    section and marker after the `types` block, so the follow reaches every
    workspace on its next refresh without anyone remembering to add it.
    Idempotent; a file with no `types` block is left alone."""
    if _gen_block_re("workflows").search(text):
        return text, False
    m = re.search(r"<!-- /generated:types -->\n", text)
    if not m:
        return text, False
    at = m.end()
    return text[:at] + "\n" + WORKFLOWS_SECTION + text[at:].lstrip("\n"), True


# ------------------------------------------------------------- the guard
# The generated blocks are written by whichever clone regenerates them. Two
# clones on different frameworks therefore rewrite one block in turns — the
# live record of 2026-10-07/08 shows fifteen rewrites of a workspace's hook
# list by a clone on the published release against a clone on the next one,
# blocking commits and expiring session gates until both reached the same
# version. So the entry file records which framework commit generated its
# blocks, and a clone whose framework is behind that commit — by version,
# or by ancestry when the framework is a git clone — refuses to regenerate
# and reads the difference as *behind*, never as drift
# (seats-are-declared-and-a-conversation-is-a-work-item-2026-10-15).

KERNEL_FROM_FIELD = "framework_kernel_from"


def _framework_root(domain: Path, meta: dict) -> Path | None:
    if (domain / ".markdownllm").is_file():
        return domain
    fr = meta.get("framework_root")
    if not fr:
        return None
    root = (domain / str(fr)).resolve()
    return root if (root / ".markdownllm").is_file() else None


def pin_behind(domain: Path, meta: dict) -> tuple[str, str]:
    """(seen, running) when the domain's `framework_version_seen` pin is
    behind the framework this clone runs; ("", "") otherwise.

    The pin governs drift (the-record-holds-unattended Phase 1a): a domain
    that declared 3.34 and has not refreshed is coherent AT 3.34 until it
    bumps the pin, however far the framework beside it has moved. Before this
    helper the blocks were compared against the running framework alone, so
    every release the operator did not attend became debt on every paused
    workspace — four one-line commits refused for it on 2026-10-25. Debt is
    paid once, at the bump (`mdllm refresh . --seal`), which is a change with
    its cue. The framework root itself never has a pin.
    """
    meta = meta or {}
    root = _framework_root(domain, meta)
    if root is None or root == domain:
        return "", ""
    seen = str(meta.get("framework_version_seen") or "").strip()
    running = framework_version(root)
    if seen and running != "unknown" and version_lt(seen, running):
        return seen, running
    return "", ""


def framework_head(root: Path) -> str:
    """The framework clone's HEAD, full sha, or "" when it is not a git
    repository (a bundle, a bare copy) — the guard then falls back to the
    version string alone."""
    try:
        r = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root,
                           capture_output=True, text=True, timeout=20)
    except Exception:
        return ""
    return r.stdout.strip().lower() if r.returncode == 0 and r.stdout.strip() else ""


def _is_ancestor(root: Path, older: str, newer: str) -> bool | None:
    try:
        r = subprocess.run(["git", "merge-base", "--is-ancestor", older, newer],
                           cwd=root, capture_output=True, timeout=20)
    except Exception:
        return None
    if r.returncode == 0:
        return True
    if r.returncode == 1:
        return False
    return None  # an unknown object, or no git: cannot say


def kernel_source_check(domain: Path, meta: dict) -> tuple[str, str]:
    """May THIS clone's framework regenerate the workspace's blocks?

    ('ok', '') — yes: same source, or this framework descends from it, or
    nothing recorded yet.
    ('behind', why) — no: the blocks were generated by a newer framework
    than this clone runs (by `framework_version_seen` against the running
    version, or by commit ancestry).
    ('unknown', why) — no: generated by a framework commit this clone's
    framework does not have (unpushed on another machine, or not fetched).
    ('diverged', why) — no: neither descends from the other.
    """
    meta = meta or {}
    root = _framework_root(domain, meta)
    if root is None or root == domain:
        return "ok", ""
    running = framework_version(root)
    seen = str(meta.get("framework_version_seen") or "")
    if seen and running != "unknown" and version_lt(running, seen):
        return ("behind", f"this workspace adopted framework {seen}; this clone's "
                          f"framework is {running} — refresh this clone's framework "
                          "before regenerating; the blocks stand as the newer "
                          "framework wrote them")
    recorded = str(meta.get(KERNEL_FROM_FIELD) or "").strip().lower()
    head = framework_head(root)
    if not recorded or not head or recorded == head:
        return "ok", ""
    if _is_ancestor(root, recorded, head):
        return "ok", ""
    behind = _is_ancestor(root, head, recorded)
    if behind:
        return ("behind", f"the blocks were generated at framework commit "
                          f"{recorded[:7]}, which this clone's framework ({head[:7]}) "
                          "precedes — pull the framework before regenerating; the "
                          "blocks stand as the newer framework wrote them")
    if behind is None:
        return ("unknown", f"the blocks were generated at framework commit "
                           f"{recorded[:7]}, which this clone's framework does not "
                           "have (unpublished elsewhere, or not fetched) — fetch the "
                           "framework before regenerating; the blocks stand")
    return ("diverged", f"the blocks were generated at framework commit "
                        f"{recorded[:7]} and this clone's framework is at {head[:7]}; "
                        "neither descends from the other — reconcile the framework "
                        "clones before regenerating; the blocks stand")


def set_kernel_source(text: str, domain: Path, meta: dict) -> str:
    """Record the generating framework commit in the entry file's
    frontmatter; the text unchanged when the framework is not a git clone."""
    root = _framework_root(domain or Path("."), meta or {})
    head = framework_head(root) if root is not None and root != domain else ""
    if not head or not text.startswith("---\n"):
        return text
    end = text.find("\n---", 4)
    if end == -1:
        return text
    lines = text[4:end].split("\n")
    for i, ln in enumerate(lines):
        if ln.startswith(KERNEL_FROM_FIELD + ":"):
            lines[i] = f"{KERNEL_FROM_FIELD}: {head}"
            break
    else:
        lines.append(f"{KERNEL_FROM_FIELD}: {head}")
    return "---\n" + "\n".join(lines) + text[end:]


def apply_domain_kernel(text: str, blocks: dict) -> tuple[str, list, list]:
    """Splice canonical bodies into the managed blocks. Returns (new_text,
    written, missing). Everything outside the blocks is preserved verbatim."""
    written, missing = [], []
    out = text
    for name, body in blocks.items():
        rx = _gen_block_re(name)
        if not rx.search(out):
            missing.append(name)
            continue
        out = rx.sub(lambda m: m.group(1) + body + m.group(3), out, count=1)
        written.append(name)
    return out, written, missing


def cmd_domain_kernel(args) -> int:
    """Generate/refresh the managed operative blocks in a domain's AGENTS.md."""
    domain = Path(args.path).resolve()
    agents = domain / "AGENTS.md"
    if not agents.is_file():
        sys.exit(f"mdllm: no AGENTS.md in {domain}")
    text = agents.read_text(encoding="utf-8")
    meta, _, err = parse_frontmatter(text)
    if err:
        sys.exit(f"mdllm: AGENTS.md frontmatter error — {err}")
    blocks = build_domain_kernel_blocks(domain, meta or {})
    state, why = kernel_source_check(domain, meta or {})

    if args.check:
        present, drifted = domain_kernel_status(text, blocks)
        if not present:
            print(f"domain-kernel: no managed blocks in {agents.name} — not kernel-shaped "
                  f"(opt-in; nothing to check)")
            return 0
        if drifted and state != "ok":
            print(f"domain-kernel: {state.upper()} — {why}\n  (the blocks differ from "
                  "what this clone would write, which is not drift)")
            return 0
        seen, running = pin_behind(domain, meta or {}) if drifted else ("", "")
        if seen:
            print(f"domain-kernel: PIN-BEHIND — the blocks stand at framework {seen}; "
                  f"this clone runs {running}\n  (not drift until the pin moves: "
                  f"`mdllm refresh {args.path}` regenerates them, `--seal` after "
                  "adoption records the bump)")
            return 0
        if drifted:
            print("domain-kernel: DRIFT — managed blocks differ from a fresh build: "
                  + ", ".join(drifted)
                  + f"\n  run `mdllm domain-kernel {args.path}` and commit the result")
            return 1
        print(f"domain-kernel: in sync ({len(present)} block(s))")
        return 0

    if state != "ok":
        print(f"domain-kernel: refused — {state}: {why}")
        return 1
    new_text, written, missing = apply_domain_kernel(text, blocks)
    if written:
        new_text = set_kernel_source(new_text, domain, meta or {})
    if not written:
        print(f"domain-kernel: no `<!-- generated:NAME -->` blocks found in {agents.name}.\n"
              f"  Add the managed blocks (see templates/AGENTS.md.template) where you want "
              f"the generated operative sections, then re-run. Authored content outside the "
              f"blocks is always preserved.")
        return 1
    if new_text != text:
        agents.write_text(new_text, encoding="utf-8", newline="\n")
    print(f"domain-kernel: wrote {len(written)} block(s) into {agents.name}: "
          + ", ".join(written))
    if missing:
        print("  blocks not present (skipped): " + ", ".join(missing))
    return 0
