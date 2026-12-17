"""Workspace skills as standard Agent Skills — the skills-as-skills plan.

A workspace skill is a folder, `skills/<name>/SKILL.md`, in the shape every
harness already loads by itself (agentskills.io): `name` and `description`
are the standard's, and the framework fields (`id`, `type`, `status`,
`version`, `linked_things`) are optional enrichment in the same frontmatter.
A plain skill imported unchanged from another vendor is a valid workspace
skill: the scan reads its `id` from `name` and its `type` from its location
(operator ruling 2026-12-13, `skills-as-skills-2026-12-13`).

This module owns four things and nothing else:

- **the floor's skill checks** — name, folder and id are one identity;
  description presence, length and duplicates (never quality — ruling Q4);
  `allowed-tools` is flagged for the operator; the harness copies are
  current; `stages[].skill` and `skills_used` resolve by name;
- **the projection** — `mdllm skills sync` copies each skill folder byte for
  byte to every destination a registered adapter declares
  (`SkillProjectionPort`), and refreshes the ritual command shortcuts in the
  same pass, so neither drifts unseen;
- **the migration** — `mdllm skills migrate` moves the older
  `skills/<file>.skill.md` layout into folders with `git mv`, and reports
  (never fixes) what is semantic: the role skills to dissolve, boilerplate
  descriptions, `allowed-tools`;
- **the record of use read back** — `mdllm skills used` reads `skills_used`
  from things and `Skill:` lines from commit messages. Git is the only store.

Phase 0's live evidence for the shape: `skills-as-skills-phase0-2026-12-13`.
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath

from .model import (
    ID_RE, SEV_ERROR, SEV_INFO, SEV_WARNING, SKILL_FILE, SKILLS_DIR,
    TERMINAL_STATUSES,
    Corpus, Finding, Thing, is_skill_file, parse_frontmatter, stage_skills,
)

NAME_MAX = 64
DESCRIPTION_MAX = 1024
SYNC_COMMAND = "mdllm skills sync"
RECORD_FIELD = "skills_used"
# A commit whose change is not a thing names the skills that guided it on its
# own line: `Skill: log-a-bug` or `Skill: log-a-bug, record-a-decision`.
COMMIT_SKILL_RE = re.compile(r"(?m)^Skill:[ \t]*(.+?)[ \t]*$")

# The four role skills the 2026-12-13 ruling dissolves: recognised by the
# `mode` the retired templates set, or by the ids they generated.
# A role skill is named for its role in the retired four-file layout:
# `<domain>-read.thing`, `-write.thing`, `-workflow` (and `-specification`,
# which is `type: specification` and folded into AGENTS.md). `mode:` is no
# test — a workspace's own task skills carry `mode: workflow` too.
ROLE_STEM_RE = re.compile(r"-(read[.-]thing|write[.-]thing|workflow)$")
ROLE_ID_RE = re.compile(
    r"-(read-thing-skill|write-thing-skill|workflow-skill|specification)$")
# The retired templates' description shapes — boilerplate, not a choice a
# harness can make by. Reported by `migrate`, never by the floor (ruling Q4).
BOILERPLATE_RES = (
    re.compile(r"^how to read, analy[sz]e,? and reason about\b", re.I),
    re.compile(r"^how to create, update,? and manage\b", re.I),
    re.compile(r"^processes and orchestration patterns for\b", re.I),
    re.compile(r"^philosophy, principles,? and reasoning patterns for\b", re.I),
)


# ------------------------------------------------------------------ helpers


def skill_copy_dirs() -> tuple[str, ...]:
    """Every destination a registered adapter declares, sorted. Copies go to
    all of them, not only the selected harness's (ruling Q2)."""
    from . import adapters
    from .harness_ports import SkillProjectionPort
    out: set[str] = set()
    for name in adapters.names():
        adapter = adapters.get(name)
        if isinstance(adapter, SkillProjectionPort):
            out.update(str(d).strip("/") for d in adapter.skill_destinations())
    return tuple(sorted(out))


def _one_line(text: object) -> str:
    return " ".join(str(text or "").split())


def run_stage_skills(corpus: Corpus, run: Thing) -> tuple[str, list[str]] | None:
    """For a run — a `workflow-run`, or a thing of a type a definition binds
    as its carrier (`workflow-state.md` → Carrier Binding) — its current stage
    and the skill(s) that stage names, or None when there is nothing to say.

    The digest uses it to say which skill the next step wants, so the
    session that resumes the run loads it without being told twice."""
    typ = str(run.meta.get("type"))
    definitions = [t for t in corpus.things
                   if str(t.meta.get("type")) == "workflow-definition"]
    defn, stage_id = None, None
    if typ == "workflow-run":
        defn_id = run.meta.get("definition")
        stage_id = run.meta.get("current_stage")
        defn = next((t for t in definitions if t.id == defn_id), None)
    else:
        for d in definitions:
            carrier = d.meta.get("carrier")
            if not isinstance(carrier, dict):
                continue
            bound = carrier.get("type")
            bound = [bound] if isinstance(bound, str) else (bound or [])
            if typ in [str(b) for b in bound]:
                status = str(run.meta.get("status"))
                mapping = carrier.get("map") if isinstance(carrier.get("map"), dict) else {}
                defn, stage_id = d, mapping.get(status, status)
                break
    if defn is None or stage_id is None:
        return None
    for stage in defn.meta.get("stages") or []:
        if isinstance(stage, dict) and str(stage.get("id")) == str(stage_id):
            names = stage_skills(stage) or []
            return (str(stage_id), names) if names else None
    return None


def recorded_skills(meta: dict) -> list[str] | None:
    """A thing's `skills_used` as a list; None when the shape is wrong."""
    value = meta.get(RECORD_FIELD)
    if value is None:
        return []
    if isinstance(value, list) and all(isinstance(s, str) for s in value):
        return [s.strip() for s in value if s.strip()]
    return None


def skill_names(corpus: Corpus) -> set[str]:
    """Every name a reference may resolve to: each `type: skill` thing's id
    (a SKILL.md's id is its name) and each SKILL.md's `name`."""
    names: set[str] = set()
    for t in corpus.things:
        if str(t.meta.get("type")) == "skill" and t.id:
            names.add(t.id)
        if is_skill_file(t.path) and isinstance(t.meta.get("name"), str):
            names.add(t.meta["name"])
    return names


def _is_source(t: Thing, corpus: Corpus) -> bool:
    if not is_skill_file(t.path):
        return False
    try:
        rel = t.path.relative_to(corpus.root)
    except ValueError:
        return False
    return len(rel.parts) == 3 and rel.parts[0] == SKILLS_DIR


def _gate_severity(corpus: Corpus) -> str:
    options = (corpus.schema or {}).get("options") if isinstance(
        corpus.schema, dict) else None
    gate = options.get("git_gate") if isinstance(options, dict) else None
    return SEV_WARNING if gate == "report" else SEV_ERROR


# ------------------------------------------------------------------ level 1


def skill_level1_findings(t: Thing) -> list[Finding]:
    """The per-file checks on a `skills/<name>/SKILL.md` (plan section 2)."""
    f: list[Finding] = []
    meta = t.meta
    label = t.id or t.path.parent.name
    folder = t.path.parent.name
    name = meta.get("name")
    if not isinstance(name, str) or not name.strip():
        f.append(Finding(SEV_ERROR, label,
                 f"skill has no `name` — a standard SKILL.md names itself, "
                 f"and the name must equal its folder `{folder}`"))
    else:
        if not ID_RE.match(name):
            f.append(Finding(SEV_ERROR, label,
                     f"skill `name` {name!r} is not lowercase-hyphenated "
                     f"(the Agent Skills pattern `^[a-z0-9]+(-[a-z0-9]+)*$`) "
                     f"— a harness cannot load it by name"))
        if len(name) > NAME_MAX:
            f.append(Finding(SEV_ERROR, label,
                     f"skill `name` is {len(name)} characters; the standard "
                     f"allows at most {NAME_MAX}"))
        if name != folder:
            f.append(Finding(SEV_ERROR, label,
                     f"skill `name` `{name}` differs from its folder "
                     f"`skills/{folder}/` — name, folder and id are one "
                     f"identity, and a mismatch breaks load-by-name"))
        if "id" not in t.implied and t.id is not None and t.id != name:
            f.append(Finding(SEV_ERROR, label,
                     f"skill `id` `{t.id}` differs from its `name` `{name}` — "
                     f"one identity resolves `Skill(\"…\")`, a link and a "
                     f"workflow stage alike; set `id: {name}` or drop `id`"))
    desc = meta.get("description")
    if not isinstance(desc, str) or not desc.strip():
        f.append(Finding(SEV_ERROR, label,
                 "skill has no `description` — it is the only thing a harness "
                 "sees before it chooses a skill"))
    elif len(desc) > DESCRIPTION_MAX:
        f.append(Finding(SEV_ERROR, label,
                 f"skill `description` is {len(desc)} characters; the "
                 f"standard allows at most {DESCRIPTION_MAX}"))
    if "allowed-tools" in meta:
        f.append(Finding(SEV_WARNING, label,
                 "skill carries `allowed-tools` — a harness that honours it "
                 "pre-approves those tools, so it is permission-bearing: the "
                 "operator sets it, not an agent "
                 "(agents-cannot-self-install-permission-bearing-hooks)"))
    return f


# ------------------------------------------------------------ corpus level


def _files_under(corpus: Corpus, rel_dir: str) -> dict[str, PurePosixPath]:
    """{path relative to rel_dir: logical repository path} for every file
    under a corpus-relative directory, read from the corpus's view."""
    view = corpus.view
    logical_dir = PurePosixPath(corpus.repository_path(rel_dir))
    out: dict[str, PurePosixPath] = {}
    if view is None:
        return out
    if not view.immutable:
        base = view.root.joinpath(*logical_dir.parts)
        if not base.is_dir():
            return out
        for dirpath, dirnames, filenames in os.walk(base):
            dirnames[:] = [d for d in dirnames if d != "__pycache__"]
            for fn in filenames:
                full = Path(dirpath, fn)
                rel = full.relative_to(base).as_posix()
                out[rel] = logical_dir / rel
        return out
    prefix = logical_dir.as_posix().rstrip("/") + "/"
    for p in view.list_paths():
        s = p.as_posix()
        if s.startswith(prefix):
            out[s[len(prefix):]] = p
    return out


def _copy_findings(corpus: Corpus, sources: list[Thing]) -> list[Finding]:
    f: list[Finding] = []
    view = corpus.view
    if view is None or not sources:
        return f
    sev = _gate_severity(corpus)
    dests = skill_copy_dirs()
    for t in sources:
        folder = t.path.parent.name
        label = t.id or folder
        if t.meta.get("status") == "deprecated":
            continue  # retired: sync no longer projects it, so no copy is owed
        src = _files_under(corpus, f"{SKILLS_DIR}/{folder}")
        for dest in dests:
            copy_dir = f"{dest}/{folder}"
            got = _files_under(corpus, copy_dir)
            if not got:
                f.append(Finding(sev, label,
                         f"has no harness copy at `{copy_dir}/` — run "
                         f"`{SYNC_COMMAND}` and commit the copies"))
                continue
            stale = sorted(
                rel for rel, logical in src.items()
                if rel not in got
                or view.read_bytes(got[rel]) != view.read_bytes(logical))
            extra = sorted(set(got) - set(src))
            if stale or extra:
                bits = []
                if stale:
                    bits.append("differs from its source: " + ", ".join(
                        f"`{copy_dir}/{r}`" for r in stale[:3]))
                if extra:
                    bits.append("carries files its source does not: " + ", ".join(
                        f"`{copy_dir}/{r}`" for r in extra[:3]))
                f.append(Finding(sev, label,
                         f"harness copy `{copy_dir}/` " + "; ".join(bits)
                         + f" — run `{SYNC_COMMAND}` and commit the copies"))
    return f


def _archived_skill_info(corpus: Corpus, name: str):
    """(row, pointer text) when `name` is a skill archived into git, else None.
    The same pointer as an archived `linked_things` reference: where git
    holds it and how to read it, restoring only if live work relies on it."""
    row = corpus.archived.get(name)
    if row is None or row.type != "skill":
        return None
    sha = row.archived_from[:12]
    return row, (f"archived skill `{name}` (in git at {sha}) — read it with "
                 f"`git show {sha}:{corpus.repository_path(row.path)}`; "
                 f"`mdllm archive --restore {name}` only if live work relies "
                 f"on it")


def skill_corpus_findings(corpus: Corpus) -> list[Finding]:
    """Corpus-wide skill checks: duplicate descriptions, the harness copies,
    and every reference that names a skill."""
    f: list[Finding] = []
    sources = [t for t in corpus.things if _is_source(t, corpus)]

    # A `skills/<name>/SKILL.md` without frontmatter is not a skill at all.
    for rel in corpus.skipped:
        parts = PurePosixPath(Path(rel).as_posix()).parts
        if len(parts) == 3 and parts[0] == SKILLS_DIR and parts[2] == SKILL_FILE:
            f.append(Finding(SEV_ERROR, PurePosixPath(*parts).as_posix(),
                     "is not a skill: a standard SKILL.md opens with "
                     "frontmatter carrying `name` and `description`"))

    by_desc: dict[str, list[str]] = {}
    for t in sources:
        desc = t.meta.get("description")
        if isinstance(desc, str) and desc.strip():
            by_desc.setdefault(_one_line(desc).casefold(), []).append(
                t.id or t.path.parent.name)
    for ids in by_desc.values():
        if len(ids) > 1:
            for sid in ids:
                others = ", ".join(f"`{o}`" for o in ids if o != sid)
                f.append(Finding(SEV_WARNING, sid,
                         f"shares its `description` with {others} — a harness "
                         f"choosing by description cannot tell them apart"))

    f.extend(_copy_findings(corpus, sources))

    known = skill_names(corpus)
    for t in corpus.things:
        name = t.id or t.path.name
        if str(t.meta.get("type")) == "workflow-definition":
            for stage in t.meta.get("stages") or []:
                if not isinstance(stage, dict):
                    continue
                sid = stage.get("id")
                named = stage_skills(stage)
                if named is None:
                    f.append(Finding(SEV_ERROR, name,
                             f"stage `{sid}`: `skill` must be one skill name "
                             f"or a list of them"))
                    continue
                retired = str(t.meta.get("status")) in TERMINAL_STATUSES
                for s in named:
                    if s not in known:
                        gone = _archived_skill_info(corpus, s)
                        if gone is not None and retired:
                            # a retired workflow's stage is history
                            f.append(Finding(SEV_INFO, name,
                                     f"stage `{sid}` references {gone[1]}"))
                            continue
                        if gone is not None:
                            f.append(Finding(SEV_ERROR, name,
                                     f"stage `{sid}` of a live workflow references "
                                     f"{gone[1]} — a live stage cannot point "
                                     f"at a skill that left the workspace; "
                                     f"restore it or name a live skill"))
                            continue
                        f.append(Finding(SEV_ERROR, name,
                                 f"stage `{sid}` names skill `{s}`, and no "
                                 f"`skills/{s}/SKILL.md` exists — a stage "
                                 f"pointing at nothing is a broken reference"))
        used = recorded_skills(t.meta)
        if used is None:
            f.append(Finding(SEV_ERROR, name,
                     f"`{RECORD_FIELD}` must be a list of skill names"))
            continue
        for s in used:
            if s not in known:
                gone = _archived_skill_info(corpus, s)
                if gone is not None:
                    f.append(Finding(SEV_INFO, name,
                             f"`{RECORD_FIELD}` references {gone[1]}"))
                    continue
                f.append(Finding(SEV_WARNING, name,
                         f"`{RECORD_FIELD}` names `{s}`, which is not a skill "
                         f"in this workspace (`skills/{s}/SKILL.md`) — record "
                         f"the workspace's own skills, or add this one"))
    return f


# --------------------------------------------------------------- projection


@dataclass
class SyncReport:
    written: list[str] = field(default_factory=list)
    removed: list[str] = field(default_factory=list)
    stale: list[str] = field(default_factory=list)   # --check: would write
    orphans: list[str] = field(default_factory=list)  # would remove
    left: list[str] = field(default_factory=list)     # hand-made, untouched
    notes: list[str] = field(default_factory=list)

    @property
    def changed(self) -> bool:
        return bool(self.written or self.removed or self.stale or self.orphans)


def _source_folders(root: Path) -> list[Path]:
    """Every skill folder sync projects. At the framework root (it carries
    `.markdownllm`) the framework's own skills are sourced from their
    templates, so the root runs the same skills every workspace does without
    a second copy in the tree; a root `skills/` folder of the same name wins."""
    found: dict[str, Path] = {}
    if (root / ".markdownllm").is_file():
        found.update(framework_skills(root / "templates"))
    base = root / SKILLS_DIR
    if base.is_dir():
        found.update({p.name: p for p in base.iterdir()
                      if p.is_dir() and (p / SKILL_FILE).is_file()})
    return [found[n] for n in sorted(found)]


def _tree_bytes(folder: Path) -> dict[str, bytes]:
    out: dict[str, bytes] = {}
    for dirpath, dirnames, filenames in os.walk(folder):
        dirnames[:] = [d for d in dirnames if d != "__pycache__"]
        for fn in filenames:
            full = Path(dirpath, fn)
            out[full.relative_to(folder).as_posix()] = full.read_bytes()
    return out


def _git(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=root, capture_output=True)


def _was_generated(root: Path, name: str, copy: dict[str, bytes]) -> bool:
    """A copy whose source is gone was generated if its SKILL.md matches a
    committed state of `skills/<name>/SKILL.md` — git is the manifest."""
    body = copy.get(SKILL_FILE)
    if body is None:
        return False
    rel = f"{SKILLS_DIR}/{name}/{SKILL_FILE}"
    log = _git(root, "log", "-n", "20", "--format=%H", "--", rel)
    if log.returncode != 0:
        return False
    norm = body.replace(b"\r\n", b"\n")
    for sha in log.stdout.decode().split():
        for rev in (sha, f"{sha}^"):
            shown = _git(root, "show", f"{rev}:{rel}")
            if shown.returncode == 0 and shown.stdout.replace(b"\r\n", b"\n") == norm:
                return True
    return False


def _framework_templates(root: Path) -> Path | None:
    """The framework's templates folder as seen from this workspace."""
    if (root / ".markdownllm").is_file():
        return root / "templates"
    agents = root / "AGENTS.md"
    if not agents.is_file():
        return None
    meta, _, err = parse_frontmatter(agents.read_text(encoding="utf-8"))
    fr = (meta or {}).get("framework_root") if not err else None
    if not fr:
        return None
    templates = (root / str(fr)).resolve() / "templates"
    return templates if templates.is_dir() else None


def _render_shortcut(text: str, root: Path, templates: Path) -> bytes:
    """Scaffold's placeholder substitution, minus the date (a shortcut must
    render the same on every run, or the drift check would always fire)."""
    name = root.name
    title = " ".join(w.capitalize() for w in name.split("-"))
    try:
        rel_fw = Path(os.path.relpath(templates.parent, root)).as_posix()
    except ValueError:
        rel_fw = templates.parent.as_posix()
    text = (text.replace("[domain]", name).replace("[Domain Name]", title)
                .replace("[Domain]", title).replace("[framework-root]", rel_fw))
    return text.replace("\r\n", "\n").encode("utf-8")


def shortcut_projection(root: Path) -> dict[str, bytes]:
    """{relpath: expected bytes} for every ritual shortcut a registered
    adapter projects into a folder this workspace already has — the
    adapters it was born with. Empty when the framework cannot be found."""
    from . import adapters
    from .harness_ports import ShortcutPort
    templates = _framework_templates(root)
    if templates is None:
        return {}
    out: dict[str, bytes] = {}
    for name in adapters.names():
        adapter = adapters.get(name)
        if not isinstance(adapter, ShortcutPort):
            continue
        for relpath, src in adapter.shortcut_sources(templates).items():
            if not (root / relpath).parent.is_dir():
                continue
            out[relpath] = _render_shortcut(
                Path(src).read_text(encoding="utf-8"), root, templates)
    return out


def _is_deprecated(files: dict[str, bytes]) -> bool:
    body = files.get(SKILL_FILE)
    if body is None:
        return False
    meta, _, err = parse_frontmatter(body.decode("utf-8", errors="replace"))
    return not err and (meta or {}).get("status") == "deprecated"


def retired_shortcuts() -> dict[str, str]:
    """{workspace relpath: framework template relpath} for every shortcut a
    registered adapter once projected and no longer does."""
    from . import adapters
    from .harness_ports import RetiredShortcutPort
    out: dict[str, str] = {}
    for name in adapters.names():
        adapter = adapters.get(name)
        if isinstance(adapter, RetiredShortcutPort):
            out.update(adapter.retired_shortcuts())
    return out


def _template_history(froot: Path, rel: str) -> list[str]:
    """Every committed text of a framework file, newest first (the deleting
    commit's parent included, so a retired template still proves its copies)."""
    log = _git(froot, "log", "-n", str(FRAMEWORK_HISTORY_DEPTH),
               "--format=%H", "--", rel)
    if log.returncode != 0:
        return []
    out: list[str] = []
    for sha in log.stdout.decode().split():
        for rev in (sha, f"{sha}^"):
            shown = _git(froot, "show", f"{rev}:{rel}")
            if shown.returncode == 0:
                text = shown.stdout.decode("utf-8", "replace")
                if text not in out:
                    out.append(text)
    current = froot / rel
    if current.is_file():
        out.insert(0, current.read_text(encoding="utf-8"))
    return out


def _prune_retired_shortcuts(root: Path, report: SyncReport, check: bool) -> None:
    """Remove each retired ritual command, prompt twin or Codex watch skill
    that sync provably wrote: its bytes match a rendered committed state of
    its template. A copy that matches none is hand-made — left, reported."""
    templates = _framework_templates(root)
    for relpath, template_rel in sorted(retired_shortcuts().items()):
        path = root / relpath
        if not path.is_file():
            continue
        if templates is None:
            report.left.append(relpath)
            continue
        have = path.read_bytes().replace(b"\r\n", b"\n")
        texts = _template_history(templates.parent, template_rel)
        if not any(_render_shortcut(t, root, templates) == have for t in texts):
            report.left.append(relpath)
            continue
        if check:
            report.orphans.append(relpath)
            continue
        path.unlink()
        report.removed.append(relpath)
        parent = path.parent
        while parent != root and parent.is_dir() and not any(parent.iterdir()):
            parent.rmdir()
            parent = parent.parent


def sync_skills(root: Path, check: bool = False) -> SyncReport:
    """Copy every skill folder to every harness destination; refresh the
    ritual shortcuts; remove the retired ones sync wrote. With `check`,
    report what would change and write nothing. Idempotent."""
    root = Path(root).resolve()
    report = SyncReport()
    _prune_retired_shortcuts(root, report, check)
    retired = retired_shortcuts()
    all_sources = {p.name: _tree_bytes(p) for p in _source_folders(root)}
    deprecated = {n for n, files in all_sources.items() if _is_deprecated(files)}
    sources = {n: f for n, f in all_sources.items() if n not in deprecated}
    for dest in skill_copy_dirs():
        dest_root = root / dest
        for name in sorted(deprecated):
            target = dest_root / name
            if not target.is_dir():
                continue
            have = _tree_bytes(target)
            rel = f"{dest}/{name}/"
            # Owned only if it is still what sync wrote: the current source,
            # or a committed state of it. Anything else is hand-made.
            if have == all_sources[name] or _was_generated(root, name, have):
                if check:
                    report.orphans.append(rel)
                else:
                    shutil.rmtree(target)
                    report.removed.append(rel)
            else:
                report.left.append(rel)
        for name, files in sources.items():
            target = dest_root / name
            have = _tree_bytes(target) if target.is_dir() else {}
            if have == files:
                continue
            rel = f"{dest}/{name}/"
            if check:
                report.stale.append(rel)
                continue
            for extra in sorted(set(have) - set(files)):
                (target / extra).unlink()
            for relfile, data in files.items():
                out = target / relfile
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_bytes(data)
            report.written.append(rel)
        if not dest_root.is_dir():
            continue
        for copy in sorted(p for p in dest_root.iterdir() if p.is_dir()):
            if copy.name in all_sources:
                continue
            if any(r.startswith(f"{dest}/{copy.name}/") for r in retired):
                continue  # a retired shortcut, judged above
            rel = f"{dest}/{copy.name}/"
            if _was_generated(root, copy.name, _tree_bytes(copy)):
                if check:
                    report.orphans.append(rel)
                else:
                    shutil.rmtree(copy)
                    report.removed.append(rel)
            else:
                report.left.append(rel)
    for relpath, data in shortcut_projection(root).items():
        path = root / relpath
        have = path.read_bytes().replace(b"\r\n", b"\n") if path.is_file() else None
        if have == data:
            continue
        if check:
            report.stale.append(relpath)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            report.written.append(relpath)
    if _framework_templates(root) is None:
        report.notes.append("framework templates not found (no `.markdownllm` "
                            "here and no `framework_root` in AGENTS.md): "
                            "command shortcuts not checked")
    return report


# ---------------------------------------------------------- framework skills
#
# The framework ships Agent Skills for its own operations — orient, the end
# of a session, the retrospective, the board, the done flow, walking a cue,
# refreshing, agent-to-agent turns (`the-framework-ships-skills-for-its-own-
# operations-2026-12-17`, superseding `the-substrate-carries-no-skills-
# 2026-12-16`). Each folder under `templates/skills/` is one MANAGED skill:
# scaffold installs every one into `skills/<name>/`, and refresh keeps each
# current — but only a copy it can prove it wrote. A copy that matches the
# current or any committed state of its framework template is the
# framework's; anything else (hand-edited, or the workspace's own skill under
# a shipped name) is the workspace's, left alone and reported as a clash.
# Git is the manifest, as `_was_generated` reads it for harness copies.

FRAMEWORK_HISTORY_DEPTH = 200


def framework_skills(templates: Path | None) -> dict[str, Path]:
    """name -> template folder, for every skill the framework ships."""
    base = Path(templates) / "skills" if templates else None
    if base is None or not base.is_dir():
        return {}
    return {p.name: p for p in sorted(base.iterdir())
            if (p / "SKILL.md").is_file()}


def _norm(files: dict[str, bytes]) -> dict[str, bytes]:
    return {k: v.replace(b"\r\n", b"\n") for k, v in files.items()}


def _framework_tree_history(templates: Path, name: str) -> list[dict[str, bytes]]:
    """Every committed state of `templates/skills/<name>/` in the framework
    repository, newest first, each as {relpath: bytes}. Empty when the
    framework is not a git checkout (nothing beyond the current tree can be
    proved then)."""
    froot = Path(templates).parent
    try:
        rel = Path(templates, "skills", name).resolve().relative_to(
            froot.resolve()).as_posix()
    except ValueError:
        return []
    log = _git(froot, "log", "-n", str(FRAMEWORK_HISTORY_DEPTH),
               "--format=%H", "--", rel)
    if log.returncode != 0:
        return []
    out: list[dict[str, bytes]] = []
    seen: set[str] = set()
    for sha in log.stdout.decode().split():
        for rev in (sha, f"{sha}^"):
            listed = _git(froot, "ls-tree", "-r", "--name-only", rev, "--",
                          rel + "/")
            if listed.returncode != 0:
                continue
            paths = [p for p in listed.stdout.decode("utf-8").splitlines() if p]
            if not paths:
                continue
            tree: dict[str, bytes] = {}
            for p in paths:
                shown = _git(froot, "show", f"{rev}:{p}")
                if shown.returncode != 0:
                    tree = {}
                    break
                tree[p[len(rel) + 1:]] = shown.stdout
            key = repr(sorted(_norm(tree).items()))
            if tree and key not in seen:
                seen.add(key)
                out.append(_norm(tree))
    return out


def framework_wrote(templates: Path, name: str, copy: dict[str, bytes]) -> bool:
    """True when a workspace copy is provably the framework's: byte for byte
    (line endings aside) the current template or any committed state of it."""
    have = _norm(copy)
    if have == _norm(_tree_bytes(Path(templates) / "skills" / name)):
        return True
    return any(have == old for old in _framework_tree_history(templates, name))


@dataclass
class ManagedReport:
    installed: list[str] = field(default_factory=list)
    updated: list[str] = field(default_factory=list)
    clashes: list[str] = field(default_factory=list)

    @property
    def changed(self) -> bool:
        return bool(self.installed or self.updated)


def manage_framework_skills(root: Path, templates: Path | None,
                            check: bool = False) -> ManagedReport:
    """Install or update every framework skill in `skills/<name>/`.

    Updates only the names the framework ships; overwrites a copy only when
    `framework_wrote` proves it; never deletes a workspace skill. With
    `check`, reports what it would do and writes nothing."""
    report = ManagedReport()
    root = Path(root)
    for name, src in framework_skills(templates).items():
        want = _tree_bytes(src)
        dest = root / SKILLS_DIR / name
        if not dest.exists():
            report.installed.append(name)
            if not check:
                _write_tree(dest, want)
            continue
        have = _tree_bytes(dest) if dest.is_dir() else {}
        if _norm(have) == _norm(want):
            continue
        if not framework_wrote(templates, name, have):
            report.clashes.append(name)
            continue
        report.updated.append(name)
        if not check:
            for extra in sorted(set(have) - set(want)):
                (dest / extra).unlink()
            _write_tree(dest, want)
    return report


def _write_tree(dest: Path, files: dict[str, bytes]) -> None:
    for rel, data in files.items():
        out = dest / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(data)


def print_managed_report(report: ManagedReport, path: str) -> None:
    for name in report.installed:
        print(f"  framework skill installed: skills/{name}/")
    for name in report.updated:
        print(f"  framework skill updated: skills/{name}/")
    for name in report.clashes:
        print(f"  framework skill clash: skills/{name}/ is not a copy the "
              f"framework wrote (hand-edited, or the workspace's own skill "
              f"under a shipped name) — left alone; keep it as the "
              f"workspace's, or delete it and re-run `mdllm refresh {path}` "
              f"to take the framework's")


# ---------------------------------------------------------------- migration


@dataclass
class MigrationPlan:
    moves: list[tuple[str, str, str]] = field(default_factory=list)  # old, new, name
    renamed: list[tuple[str, str]] = field(default_factory=list)  # old id → name
    id_rewrites: dict[str, int] = field(default_factory=dict)  # file → count
    nested: list[str] = field(default_factory=list)
    rewrites: dict[str, int] = field(default_factory=dict)  # file → count
    role_skills: list[str] = field(default_factory=list)
    specification: list[str] = field(default_factory=list)
    boilerplate: list[str] = field(default_factory=list)
    over_limit: list[str] = field(default_factory=list)
    allowed_tools: list[str] = field(default_factory=list)
    stage_markers: list[str] = field(default_factory=list)
    conflicts: list[str] = field(default_factory=list)


def _kebab(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def _set_name_first(text: str, name: str) -> str:
    """Put `name: <name>` and `description` at the top of the frontmatter;
    every other line stays as written."""
    m = re.match(r"^---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(\r?\n|$)", text, re.DOTALL)
    if not m:
        return text
    lines = m.group(1).splitlines()
    out: list[str] = []
    desc: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        key = re.match(r"^([A-Za-z_][\w-]*):", line)
        block = [line]
        j = i + 1
        while j < len(lines) and (lines[j].startswith((" ", "\t")) or not lines[j].strip()):
            block.append(lines[j])
            j += 1
        if key and key.group(1) == "name":
            pass  # replaced below
        elif key and key.group(1) == "description":
            desc = block
        else:
            out.extend(block)
        i = j
    head = [f"name: {name}"] + desc
    return "---\n" + "\n".join(head + out) + "\n---\n" + text[m.end():]


def plan_migration(root: Path) -> MigrationPlan:
    root = Path(root).resolve()
    plan = MigrationPlan()
    base = root / SKILLS_DIR
    flat = sorted(base.glob("*.skill.md")) if base.is_dir() else []
    for path in flat:
        rel = f"{SKILLS_DIR}/{path.name}"
        meta, _, err = parse_frontmatter(path.read_text(encoding="utf-8"))
        if err or not isinstance(meta, dict):
            plan.conflicts.append(f"`{rel}`: frontmatter unreadable ({err}) — "
                                  f"left in place")
            continue
        typ = str(meta.get("type", ""))
        tid = str(meta.get("id") or "")
        if typ == "specification":
            plan.specification.append(rel)
            continue
        if typ != "skill":
            plan.conflicts.append(f"`{rel}` is `type: {typ or '?'}`, not a "
                                  f"skill — left in place")
            continue
        # The name is the file's own stem, kebab-cased: `x-bug-logging.skill.md`
        # becomes `x-bug-logging`, not the `-skill`-suffixed id the retired
        # templates minted. The id moves with it (name == folder == id), and
        # every reference to the old id is rewritten with the paths.
        stem = path.name[:-len(".skill.md")]
        name = _kebab(stem)
        if tid and name != tid:
            plan.renamed.append((tid, name))
        if len(name) > NAME_MAX:
            plan.conflicts.append(f"`{rel}`: name `{name}` is over {NAME_MAX} "
                                  f"characters — rename it by hand")
            continue
        new = f"{SKILLS_DIR}/{name}/{SKILL_FILE}"
        if (root / new).exists():
            plan.conflicts.append(f"`{rel}`: `{new}` already exists — left in place")
            continue
        plan.moves.append((rel, new, name))
        desc = _one_line(meta.get("description"))
        if ROLE_STEM_RE.search(stem) or ROLE_ID_RE.search(tid):
            plan.role_skills.append(name)
        if any(rx.search(desc) for rx in BOILERPLATE_RES):
            plan.boilerplate.append(f"{name}: \"{desc}\"")
        if len(desc) > DESCRIPTION_MAX:
            plan.over_limit.append(f"{name}: {len(desc)} characters")
        if "allowed-tools" in meta:
            plan.allowed_tools.append(name)
    # Paths named in tracked markdown (AGENTS.md's inventory, links in prose),
    # and references to a renamed id (linked_things, dependencies, prose).
    if plan.moves:
        for md in _tracked_markdown(root):
            text = md.read_text(encoding="utf-8", errors="replace")
            count = sum(text.count(old) + len(_bare_re(old).findall(text))
                        for old, _, _ in plan.moves)
            if count:
                plan.rewrites[md.relative_to(root).as_posix()] = count
            ids = sum(len(_id_re(old).findall(text)) for old, _ in plan.renamed)
            if ids:
                plan.id_rewrites[md.relative_to(root).as_posix()] = ids
    # A SKILL.md deeper than skills/<name>/ is no harness's location and not
    # the floor's skill source: report it, leave it where it is.
    if base.is_dir():
        for deep in sorted(base.glob("*/*/**/SKILL.md")):
            plan.nested.append(deep.relative_to(root).as_posix())
    for md in _tracked_markdown(root):
        text = md.read_text(encoding="utf-8", errors="replace")
        for m in re.finditer(r"—\s*skill:\s*`?([a-z0-9-]+)`?", text):
            plan.stage_markers.append(
                f"{md.relative_to(root).as_posix()}: `skill: {m.group(1)}`")
    return plan


def _bare_re(old_path: str) -> re.Pattern:
    """The old file named without its `skills/` folder — the inventory tables
    and prose of the older layout name skills by file name alone."""
    name = old_path.rsplit("/", 1)[-1]
    return re.compile(r"(?<![\w./-])" + re.escape(name) + r"(?![\w-])")


def _id_re(old_id: str) -> re.Pattern:
    """An id as a whole token — not a prefix of a longer id, not inside a path
    segment the path rewrite already handles."""
    return re.compile(r"(?<![\w./-])" + re.escape(old_id) + r"(?![\w-])")


def _tracked_markdown(root: Path) -> list[Path]:
    res = _git(root, "ls-files", "-z", "--", "*.md")
    if res.returncode != 0:
        return sorted(p for p in root.rglob("*.md") if ".git" not in p.parts)
    return [root / p for p in res.stdout.decode("utf-8").split("\0")
            if p and (root / p).is_file()]


def apply_migration(root: Path, plan: MigrationPlan) -> list[str]:
    """`git mv` each file into its folder (history follows), set `name`,
    rewrite the old paths in tracked markdown. Returns what it did."""
    root = Path(root).resolve()
    done: list[str] = []
    for old, new, name in plan.moves:
        (root / new).parent.mkdir(parents=True, exist_ok=True)
        moved = _git(root, "mv", old, new)
        if moved.returncode != 0:
            os.replace(root / old, root / new)
        path = root / new
        text = path.read_text(encoding="utf-8")
        path.write_text(_set_name_first(text, name), encoding="utf-8",
                        newline="\n")
        done.append(f"{old} → {new}")
    moved_to = {new for _, new, _ in plan.moves}
    for rel in sorted(set(plan.rewrites) | set(plan.id_rewrites)):
        # A file that moved is rewritten at its new path.
        target = next((n for o, n, _ in plan.moves if o == rel), rel)
        path = root / target
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        new_text = text
        for old, new, _ in plan.moves:
            new_text = new_text.replace(old, new)
            new_text = _bare_re(old).sub(new, new_text)
        for old_id, name in plan.renamed:
            new_text = _id_re(old_id).sub(name, new_text)
        if new_text != text:
            path.write_text(new_text, encoding="utf-8", newline="\n")
            done.append(f"rewrote {'its own frontmatter' if target in moved_to else 'references'} in {target}")
    return done


# --------------------------------------------------------------- record of use


def skills_used_record(root: Path, since: str | None = None
                       ) -> tuple[Counter, dict[str, list[str]]]:
    """(commits naming each skill on a `Skill:` line, things carrying each in
    `skills_used`). Both read from git and the tree; nothing else stores it."""
    from .model import scan
    commits: Counter = Counter()
    args = ["log", "--format=%H%x00%B%x1e"]
    if since:
        args.append(f"{since}..HEAD")
    res = _git(Path(root), *args)
    if res.returncode == 0:
        for entry in res.stdout.decode("utf-8", "replace").split("\x1e"):
            if "\x00" not in entry:
                continue
            _, body = entry.split("\x00", 1)
            for m in COMMIT_SKILL_RE.finditer(body):
                for s in re.split(r"[,\s]+", m.group(1)):
                    if s:
                        commits[s.strip("`")] += 1
    corpus, _ = scan(Path(root))
    things: dict[str, list[str]] = {}
    for t in corpus.things:
        for s in recorded_skills(t.meta) or []:
            things.setdefault(s, []).append(t.id or t.path.name)
    return commits, things


# ----------------------------------------------------------------- commands


def cmd_skills(args) -> int:
    root = Path(args.path).resolve()
    action = args.skills_action
    if action == "sync":
        report = sync_skills(root, check=args.check)
        for label, items in (("written", report.written),
                             ("removed (sync wrote it; its source is gone or retired)", report.removed),
                             ("out of date", report.stale),
                             ("would remove (generated, source gone)", report.orphans),
                             ("left alone (not provably written by sync)", report.left)):
            for item in items:
                print(f"  {label}: {item}")
        for note in report.notes:
            print(f"  note: {note}")
        n = len(_source_folders(root))
        if args.check:
            if report.stale or report.orphans:
                print(f"skills sync: OUT OF DATE — run `{SYNC_COMMAND} "
                      f"{args.path}` and commit")
                return 1
            print(f"skills sync: current ({n} skill(s), "
                  f"{len(skill_copy_dirs())} harness folder(s), shortcuts)")
            return 0
        # The inventory is part of the same step: AGENTS.md's tier-routing
        # block lists every skill by name and description, so a skill added
        # without it would be refused at the commit for a drifted block.
        regenerate_inventory(root)
        print(f"skills sync: {n} skill(s) → "
              + ", ".join(f"{d}/" for d in skill_copy_dirs())
              + (" — commit the copies" if report.changed else " — already current"))
        return 0
    if action == "migrate":
        plan = plan_migration(root)
        print(f"## Skills migration — {root.name} "
              f"({'apply' if args.apply else 'dry run'})\n")
        if not plan.moves:
            print("  No `skills/*.skill.md` skills to move.")
        for old, new, _ in plan.moves:
            print(f"  move: {old} → {new}")
        for old, new in plan.renamed:
            print(f"  id: `{old}` → `{new}` (name == folder == id)")
        for rel, count in plan.rewrites.items():
            print(f"  rewrite {count} path(s) in {rel}")
        for rel, count in plan.id_rewrites.items():
            print(f"  rewrite {count} id reference(s) in {rel}")
        print("\n### Reported, not fixed — semantic work for the workspace's "
              "own agent")
        for name in plan.role_skills:
            print(f"  role skill to dissolve: {name} — every-time rules into "
                  f"AGENTS.md, task procedures into small skills, the workflow "
                  f"into workflow definitions (ruling 2026-12-13)")
        for rel in plan.specification:
            print(f"  specification to fold into AGENTS.md (purpose, persona, "
                  f"what the expert agent is for): {rel}")
        for line in plan.boilerplate:
            print(f"  boilerplate description (a harness cannot choose by it): {line}")
        for line in plan.over_limit:
            print(f"  description over the {DESCRIPTION_MAX}-character limit: {line}")
        for name in plan.allowed_tools:
            print(f"  carries `allowed-tools` (permission-bearing — the "
                  f"operator's): {name}")
        for line in plan.stage_markers:
            print(f"  prose stage marker to move into `stages[].skill`: {line}")
        for rel in plan.nested:
            print(f"  skill below skills/<name>/ — no harness finds it there and "
                  f"the floor does not read it as a skill; move it up or keep it "
                  f"as a seat's own: {rel}")
        for line in plan.conflicts:
            print(f"  not moved: {line}")
        if not (plan.role_skills or plan.specification or plan.boilerplate
                or plan.over_limit or plan.allowed_tools or plan.stage_markers
                or plan.nested or plan.conflicts):
            print("  nothing — the skills need no semantic work the tool can see")
        if not args.apply:
            print("\n  Dry run — nothing written. Re-run with `--apply`, then "
                  "commit: `refresh: skills become standard Agent Skills`.")
            return 0
        for line in apply_migration(root, plan):
            print(f"  done: {line}")
        report = sync_skills(root)
        for item in report.written:
            print(f"  done: wrote {item}")
        regenerate_inventory(root)
        print("\n  Applied. Review the diff, run `mdllm validate`, and commit "
              "with the move map.")
        return 0
    if action == "used":
        commits, things = skills_used_record(root, getattr(args, "since", None))
        names = sorted(set(commits) | set(things))
        if not names:
            print("skills used: no `Skill:` commit lines and no `skills_used` "
                  "fields recorded yet")
            return 0
        print("## Skills used (git is the record)\n")
        for s in names:
            carried = things.get(s, [])
            print(f"  {s}: {commits.get(s, 0)} commit(s)"
                  + (f"; carried by {', '.join(carried)}" if carried else ""))
        return 0
    print(f"mdllm: unknown skills action {action!r}", file=sys.stderr)
    return 2


def regenerate_inventory(root: Path) -> None:
    """Refresh AGENTS.md's managed blocks when the workspace has them, so
    its skill inventory names the moved skills."""
    from .domain_kernel import (apply_domain_kernel, build_domain_kernel_blocks,
                                kernel_source_check, set_kernel_source)
    agents = root / "AGENTS.md"
    if not agents.is_file():
        return
    text = agents.read_text(encoding="utf-8")
    meta, _, err = parse_frontmatter(text)
    if err:
        return
    state, why = kernel_source_check(root, meta or {})
    if state != "ok":
        print(f"  AGENTS.md inventory not regenerated — {state}: {why}")
        return
    new, written, _ = apply_domain_kernel(
        text, build_domain_kernel_blocks(root, meta or {}))
    if written:
        new = set_kernel_source(new, root, meta or {})
    if new != text:
        agents.write_text(new, encoding="utf-8", newline="\n")
        print("  done: regenerated AGENTS.md's managed blocks (the skill inventory)")

