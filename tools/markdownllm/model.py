"""The core model: what a thing is, mechanically.

Thing/Finding/Corpus, frontmatter parsing, corpus scanning, and the constants
that define the universal vocabulary (reserved statuses, core fields,
severities). Its only inward dependency is the repository read port; everything
else imports the model.
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath

try:
    import yaml
except ImportError:
    sys.exit("mdllm: PyYAML is required "
             "(python -m pip install PyYAML==6.0.3)")

from .repository_view import RepositoryView
from .structural_refs import structural_field_names
from .yaml_loader import load_yaml, load_yaml_mapping

# ---------------------------------------------------------------- constants

# Statuses for framework-reserved/internal types. Domains cannot redefine these.
RESERVED_STATUSES = {
    "specification": ["draft", "evolving", "stable", "deprecated"],
    "guide": ["draft", "evolving", "stable", "deprecated"],
    "manifesto": ["draft", "evolving", "stable", "deprecated"],
    "skill": ["draft", "evolving", "stable", "deprecated"],
    "prompt": ["draft", "evolving", "stable", "deprecated"],
    "insight": ["active", "promoted", "dismissed"],
    "continuity-brief": ["live"],
    "conflict": ["open", "resolved"],
    "retrospective": ["draft", "complete"],
    "index": ["live", "stale"],
    "decision": ["made", "superseded"],
    "workflow-definition": ["draft", "evolving", "stable", "deprecated"],
    "workflow-run": ["active", "paused", "completed", "abandoned"],
    # The cue carrier (change-reconciliation.md → The Cue Persists;
    # unattended-cue-carrier-2026-09-12): the cue question, persisted. Open
    # until its walk is recorded; the commit gate is the single point one is
    # raised (touchpoints.py `cues --staged`, cue-at-creation-2026-12-12) and
    # `cues` lists the open ones; the floor checks the receipt's shape
    # (validation.py), never the verdict.
    "cue": ["open", "answered"],
}

# The two answers a cue can carry. `not-inflection` is a decision — saying no
# to a named question — where not being asked was drift.
CUE_VERDICTS = ("inflection", "not-inflection")

# The universal default workflow vocabulary — applies when no domain schema
# declares a vocabulary for the thing's type.
DEFAULT_STATUSES = ["not-started", "in-progress", "blocked", "paused", "completed", "cancelled"]
TERMINAL_STATUSES = {"completed", "cancelled", "met", "reconciled", "closed", "filed",
                     "resolved", "dismissed", "deprecated", "abandoned"}

# Terminal statuses for the framework-reserved types. The tool owns these
# vocabularies (RESERVED_STATUSES above), so it owns which of their values
# mean "settled" — a domain cannot redeclare a reserved type, and therefore
# cannot fix these itself.
RESERVED_TERMINAL = {
    "specification": {"stable", "deprecated"},
    "guide": {"stable", "deprecated"},
    "manifesto": {"stable", "deprecated"},
    "skill": {"stable", "deprecated"},
    "prompt": {"stable", "deprecated"},
    "workflow-definition": {"stable", "deprecated"},
    "workflow-run": {"completed", "abandoned"},
    "insight": {"promoted", "dismissed"},
    "conflict": {"resolved"},
    "retrospective": {"complete"},
    "decision": {"made", "superseded"},
    "index": {"live", "stale"},
    "continuity-brief": {"live"},
    "cue": {"answered"},
}

# In-force statuses for the framework-reserved types — the settled values
# that still govern, so the archive never removes them (thing.md ->
# Archiving, the hold rule). Tool-owned for the same reason as
# RESERVED_TERMINAL: a domain cannot redeclare a reserved type. A `decision`
# at `made` is in force (operator ruling 2026-12-11: a decision that has been
# made is kept, because it is what has been decided); it leaves the tree only
# once `superseded`. Other reserved types are absent on purpose: the operative
# ones (specification, skill, ...) are held by the archive's OPERATIVE_TYPES
# refusal, and the rest have no in-force reading yet.
RESERVED_IN_FORCE = {
    "decision": {"made"},
}


def terminal_statuses_for(schema: dict | None, typ: str | None) -> set[str]:
    """The statuses that mean "settled" for one type — not forward work.

    "Settled" is wider than "finished": it covers both end-of-life states
    (`superseded`, `retired`) and in-force steady states (a signed SOP at
    `approved-current`, a `record-pointer` at `live`). Neither is a loop the
    next session has to close, and counting them as such overstates the work
    outstanding — badly, in domains whose vocabulary is mostly steady-state.

    Resolution order:

    0. `RESERVED_TERMINAL`, for framework-reserved types — the tool owns those
       vocabularies, so a domain cannot override their settled set either.
    1. A domain's own declaration, per type, in `_schema.yaml`:

           types:
             review:
               statuses: [open, actioned, superseded]
               terminal_statuses: [actioned, superseded]

       A declaration REPLACES the universal set for that type rather than
       adding to it — explicit beats implicit, and a domain that has thought
       about its own lifecycle should not inherit surprises. Values outside
       the type's own `statuses` are ignored here; `validate` reports them.
    2. `TERMINAL_STATUSES`, the universal default.

    A type that declares nothing behaves exactly as it did before this
    existed, so no domain changes behaviour until it opts in.
    """
    typ = str(typ) if typ is not None else ""
    # Reserved types first: a domain cannot redeclare their vocabulary, so it
    # cannot redeclare which of their values are settled either. Checking the
    # schema first would let a domain silently override the tool here.
    if typ in RESERVED_TERMINAL:
        return set(RESERVED_TERMINAL[typ])
    if isinstance(schema, dict):
        types = schema.get("types")
        if isinstance(types, dict):
            spec = types.get(typ)
            if isinstance(spec, dict) and isinstance(spec.get("terminal_statuses"), list):
                declared = {str(s) for s in spec["terminal_statuses"]}
                vocab = spec.get("statuses")
                if isinstance(vocab, list):
                    declared &= {str(s) for s in vocab}
                return declared
    return set(TERMINAL_STATUSES)


def is_terminal(schema: dict | None, meta: dict | None) -> bool:
    """Has this thing reached a settled state for its own type?

    Every status check that means "is this still forward work?" goes through
    here, so the answer is consistent across orientation, triggers and
    cascade — and so a domain only has to declare its lifecycle once.
    """
    if not isinstance(meta, dict):
        return False
    status = str(meta.get("status", ""))
    return status in terminal_statuses_for(schema, meta.get("type"))


def in_force_statuses_for(schema: dict | None, typ: str | None) -> set[str]:
    """The settled statuses that mean "in force" for one domain type — a
    record that still governs (a signed SOP at `approved-current`, a policy
    at `active`), as opposed to one that is merely finished.

    `terminal_statuses_for` deliberately folds both into "settled", which is
    right for orientation (neither is a loop to close) and wrong for the
    archive: a finished record leaves the tree, an in-force one must not
    (thing.md → Archiving, the hold rule). Resolution order:

    0. Framework-reserved types: `RESERVED_IN_FORCE` (today `decision` at
       `made`), else the empty set — the archive keeps its operative-type
       refusal for the rest. Tool-owned: a domain `in_force` on a reserved
       type is ignored (and `validate` says so), exactly as its
       `terminal_statuses` would be.
    1. A domain's own declaration, per type, in `_schema.yaml`:

           types:
             sop:
               statuses: [draft, approved-current, superseded, retired]
               terminal_statuses: [approved-current, superseded, retired]
               in_force: [approved-current]

       A declaration REPLACES the default. Values outside the type's
       terminal set are ignored here; `validate` reports them.
    2. The safe default: the type's terminal statuses minus the universal
       `TERMINAL_STATUSES`. A status a domain added to its settled set that
       the tool does not already know as closed-out is presumed in force.
       The failure mode is over-holding only — a finished record kept in the
       tree, never an in-force one removed. For a type that declares no
       `terminal_statuses` this is empty, so nothing changes.
    """
    typ = str(typ) if typ is not None else ""
    if typ in RESERVED_TERMINAL:
        return set(RESERVED_IN_FORCE.get(typ, ()))
    terminal = terminal_statuses_for(schema, typ)
    if isinstance(schema, dict):
        types = schema.get("types")
        if isinstance(types, dict):
            spec = types.get(typ)
            if isinstance(spec, dict) and isinstance(spec.get("in_force"), list):
                return {str(s) for s in spec["in_force"]} & terminal
    return terminal - TERMINAL_STATUSES


def declares_in_force(schema: dict | None, typ: str | None) -> bool:
    """Does this domain type carry an explicit `in_force` declaration?"""
    typ = str(typ) if typ is not None else ""
    if typ in RESERVED_TERMINAL or not isinstance(schema, dict):
        return False
    types = schema.get("types")
    spec = types.get(typ) if isinstance(types, dict) else None
    return isinstance(spec, dict) and isinstance(spec.get("in_force"), list)


def is_in_force(thing_or_type, status: str | None = None,
                schema: dict | None = None) -> bool:
    """Is this record in force — settled, and still governing?

    `thing_or_type` is a `Thing`, a frontmatter dict, or a type name. With a
    thing or dict, `status` defaults to the thing's own; with a type name it
    must be given. The one place the archive, its register check and any
    later reader ask the question (see `in_force_statuses_for`).
    """
    if isinstance(thing_or_type, dict):
        meta = thing_or_type
    elif hasattr(thing_or_type, "meta") and isinstance(getattr(thing_or_type, "meta"), dict):
        meta = thing_or_type.meta
    else:
        meta = None
    if meta is not None:
        typ = meta.get("type")
        if status is None:
            status = meta.get("status")
    else:
        typ = thing_or_type
    if status is None:
        return False
    return str(status) in in_force_statuses_for(schema, typ)


def valid_statuses_for(typ: str, schema: dict | None) -> tuple[list[str] | None, bool]:
    """Returns (allowed_statuses, declared). declared=False means default vocabulary.

    Lives here, beside `terminal_statuses_for`, because it is the same
    resolution — the tool's reserved vocabulary first, then the domain's own
    declaration, then the universal default — and it now has two readers:
    `validate` (adjudicating a thing's own status) and `coherence`
    (adjudicating a status a skill's prose *instructs*). A second copy would
    be the restatement class the floor exists to end.
    """
    if typ in RESERVED_STATUSES:
        return RESERVED_STATUSES[typ], True
    if schema:
        tdef = (schema.get("types") or {}).get(typ)
        if isinstance(tdef, dict) and isinstance(tdef.get("statuses"), list):
            return [str(s) for s in tdef["statuses"]], True
    return DEFAULT_STATUSES, False


def declared_type_names(schema: dict | None) -> set[str] | None:
    """Every type a thing in this corpus may carry, or None when unknowable.

    The domain's own declarations plus the framework-reserved set. None means
    the corpus declares no types at all, so there is no authority to key to
    and every reader must stay silent rather than invent one.
    """
    if not isinstance(schema, dict):
        return None
    declared = schema.get("types")
    if not isinstance(declared, dict) or not declared:
        return None
    return {str(t) for t in declared} | set(RESERVED_STATUSES)


def origin_is_external(meta: dict | None) -> bool:
    """The quarantine-class membership test, spelled once.

    Three modules spelled this predicate three ways — one normalised
    surrounding whitespace, two compared raw — so a single stray character
    made a thing quarantined for arithmetic and invisible to the provenance
    and membrane checks (substrate-totality-residue sibling). Every check
    that means "is this thing of external origin?" goes through here.
    """
    if not isinstance(meta, dict):
        return False
    return str(meta.get("origin", "") or "").strip() == "external"

# Universal frontmatter fields the floor itself reads and understands — the
# built-in half of the field vocabulary (the CORE_FIELDS<->known_fields split
# mirrors RESERVED_STATUSES<->_schema.yaml `types`: the tool owns the universal
# set; each domain owns its emergent extension). Every field listed here is
# read somewhere in the floor (level 1-2 structure, triggers, workflow state,
# provenance) or written onto a generated index/kernel thing. A domain's
# `known_fields` in _schema.yaml extends this set; an in-use field in neither
# is a typo or an unregistered field, which the field-registration check
# (validate_level3) surfaces.
#
# Two admission criteria, and only two:
#   1. The tool learns to read a new structural field.
#   2. The FRAMEWORK ships the field into a domain as part of a reserved
#      type's contract — a domain must never be made to register the
#      framework's own vocabulary in its schema (that would be the framework
#      reaching into domain schemas: coupling, and a per-domain edit for every
#      framework change). The prompt contract below is this case.
# Registering the framework's own emergent fields by the same discipline
# domains follow.
CORE_FIELDS = {
    # identity & lifecycle (level 1)
    "id", "type", "status", "created", "due_date", "review_date",
    # workflow-run cursor (structural reference fields are supplied once by
    # structural_field_names() below)
    "current_stage", "stages", "definition_commit",
    # carrier binding (workflow-state.md → Carrier Binding): the thing type a
    # definition's work travels through — tool-read (validation, `mdllm
    # workflows`) and framework-shipped with the reserved type (criteria 1+2)
    "carrier",
    # the reckoning (session-memory.md → The Reckoning): an attention item's
    # look-again date — read by `mdllm reckon` and written by `reckon --keep`
    # into every workspace that holds an item, so it is the tool's field, not
    # a domain's (criteria 1+2). Unadmitted until the first `--keep`, on
    # 2026-10-08, took five unknown-field warnings at the framework root.
    "settles_when",
    # advisory coordination claim (coordination-claim.md) — read and respected
    # by convention, not by the tool; SHIPPED by the framework into every
    # domain as part of the `workflow-run` frontmatter contract
    # (workflow-state.md), which is criterion 2, the same ground as the prompt
    # contract below. Unadmitted until 2026-08-23, when the framework's own
    # sprint runs took the warning for using the framework's own reserved
    # convention — the third instance of this class after the ingestion triple
    # and the prompt fields.
    "held_by", "held_until",
    # declared derivations (calc.py) — how a figure in this thing was reached,
    # evaluated by `mdllm calc` and re-checked by `validate`. Tool-read and
    # framework-shipped, so a domain never registers it (criterion 2, the same
    # ground as the ingestion triple and the prompt contract below).
    "computed",
    # provenance (provenance.md) — `verified_by` names the human verifier on a
    # `verified: true` flip (ALCOA attributable; verified-flip-enforcement plan);
    # the source triple is the cross-domain import pin `imports-check` reads
    "origin", "verified", "verified_by",
    "source_domain", "source_id", "source_commit",
    # ingestion triple (provenance.md → Ingestion Is Not Import) — the
    # outside-the-estate pin `imports-check` reports as `ingested` with the
    # clock. Tool-read since v3.23.0; unregistered until v3.24.0, so a domain
    # adopting the framework's own mandated fields was flagged for them.
    "source_system", "source_ref", "source_checked", "source_hash",
    # insight-lifecycle disposition (session-memory.md) — the orphan check READS
    # `disposition: keep-active` to honour a deliberately-kept standing/parked
    # insight, so these are tool-read and belong in CORE (unlike promoted_to,
    # which the tool only records).
    "disposition", "disposition_reason",
    # the cue carrier (change-reconciliation.md → The Cue Persists) — the
    # receipt fields on a `type: cue` thing. `subject` arrives through the
    # reference registry below; `raised_at` is a commit pin, and the pin
    # registry is not folded into CORE_FIELDS (`definition_commit` is listed
    # here by hand for the same reason), so it is named here too.
    "raised_at", "raised_by", "verdict", "verdict_reason",
    # cross-domain interface (mcp-serve exposure — docs/plans/mcp-domain-server.md)
    "exposed",
    # generated-artifact frontmatter (index / kernel things)
    "index_of", "generated", "generated_from", "coverage", "framework_version",
    # reserved `type: prompt` contract (orchestration.md) — read by the agent,
    # not the tool, but SHIPPED by the framework into every domain that adopts
    # the reasoning prompts (criterion 2 above). Unregistered until v3.24.0,
    # which flagged a domain 24 times for the framework's own field names.
    "inputs", "outputs", "bound_to",
    # thing.md's Recommended vocabulary (criterion 2 again — "a domain must
    # never be made to register the framework's own vocabulary"). Unadmitted
    # until the ninth review (2026-08-09) caught the framework root itself
    # forced to register them in its own _schema.yaml.
    "priority", "tags", "confidence", "version",
    # Agent Skills (skills-as-skills plan; agentskills.io) — a workspace skill
    # is a standard `skills/<name>/SKILL.md`, and the standard's own fields
    # are read by the floor (`name`, `description`, `allowed-tools`) or
    # carried unchanged from a skill imported from another vendor (operator
    # ruling 2026-12-13: "outside skills work as they are"), so a domain is
    # never made to register them (criteria 1+2).
    "name", "description", "license", "compatibility", "metadata",
    "allowed-tools",
    # the record of skill use (ruling Q5, `skills-as-skills-2026-12-13`): the
    # skills that guided this thing's change, each resolved by name
    "skills_used",
} | structural_field_names()


def declared_field_names(schema: dict | None) -> set[str] | None:
    """Every frontmatter key this corpus admits, or None when it has not opted in.

    Field registration is opt-in: a domain that declares no `known_fields`
    list has no field authority, and None says exactly that — "could not
    look", never "nothing wrong". CORE_FIELDS (the tool's universal set) plus
    the domain's registrations plus every type's `required_fields`, which are
    admitted by being required.
    """
    if not isinstance(schema, dict):
        return None
    known = schema.get("known_fields")
    if not isinstance(known, list):
        return None
    allow = set(CORE_FIELDS) | {str(k) for k in known}
    for tdef in (schema.get("types") or {}).values():
        if isinstance(tdef, dict):
            allow |= {str(r) for r in (tdef.get("required_fields") or [])}
    return allow


# `.agents` and `.github` hold the harness copies of each workspace skill
# (`.agents/skills/`, `.github/skills/`, skills-as-skills plan): a copy
# carries its source's id, so walking it would make every skill a duplicate.
# `.claude` was already here for the same family of projections.
DEFAULT_EXCLUDES = {".git", ".claude", ".codex", ".agents", ".github",
                    "node_modules", "templates", "examples",
                    "domain", "domains", "tools", "adapters", "evals", "outputs",
                    "deliverables"}
NON_THING_FILES = {"AGENTS.md", "CLAUDE.md", "README.md", "CONTRIBUTING.md",
                   "CHANGELOG.md", "LICENSE"}

# The workspace's own checks (checks.py). Its cases are kept mistakes and may
# hold frontmatter, so nothing under this top-level folder is a thing. Not in
# DEFAULT_EXCLUDES, which drops the name at any depth: `things/checks/` is a
# workspace's to use.
CHECKS_DIR = "checks"

ID_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
ISO_RE = re.compile(r"^\d{4}-\d{2}-\d{2}([T ]\d{2}:\d{2}(:\d{2})?(Z|[+-]\d{2}:?\d{2})?)?$")

SEV_ERROR, SEV_WARNING, SEV_INFO = "Error", "Warning", "Info"

# ---------------------------------------------------------------- core model


@dataclass
class Thing:
    path: Path
    meta: dict
    body: str
    # Exact decoded source from the selected repository view.  Provenance-
    # bearing egress can compare the bytes it parsed with the bytes it stamps.
    source_text: str | None = None
    # Frontmatter keys the scan supplied rather than read: a standard
    # `skills/<name>/SKILL.md` that carries only `name` and `description` is
    # read with `id` from `name` and `type: skill` from its location
    # (skills-as-skills ruling 2026-12-13). Never written back to the file.
    implied: tuple[str, ...] = ()

    @property
    def id(self) -> str | None:
        v = self.meta.get("id")
        return str(v) if v is not None else None


@dataclass
class Finding:
    severity: str
    thing: str  # id or relative path
    message: str


@dataclass(frozen=True)
class ArchivedThing:
    """One row of the archive register: a finished thing whose file left the
    tree in an `archive:` commit, and the commit that last held it.

    The register is the staged half of an archive (archive-into-git): the
    pre-commit floor cannot read the commit message, so the fact that a file
    was archived — not lost — travels as a row in the candidate tree. Every
    reader that resolves an id consults it, and reads the thing as finished
    at its last status.
    """

    id: str
    type: str
    status: str
    path: str            # corpus-relative POSIX path the file last had
    archived_from: str   # full SHA of the last commit holding the file
    archived: str        # ISO date the archive was applied

    @property
    def meta(self) -> dict:
        return {"id": self.id, "type": self.type, "status": self.status,
                "archived_from": self.archived_from}


@dataclass
class Corpus:
    root: Path
    things: list[Thing] = field(default_factory=list)
    schema: dict | None = None
    skipped: list[Path] = field(default_factory=list)
    view: RepositoryView | None = None
    # Corpus root within the repository view. ``.`` is the common whole-repo
    # case; examples and other separately-scoped corpora use a logical prefix.
    view_prefix: PurePosixPath = PurePosixPath(".")
    # The archive register (things/_archive.yaml), read from the same view as
    # the things: {id: row}. Empty when the corpus has archived nothing.
    archived: dict[str, ArchivedThing] = field(default_factory=dict)

    def by_id(self) -> dict[str, Thing]:
        out: dict[str, Thing] = {}
        for t in self.things:
            if t.id and t.id not in out:
                out[t.id] = t
        return out

    def archived_stub(self, thing_id: str) -> Thing | None:
        """An archived id as a frontmatter-only Thing at its last status, for
        readers that ask "is this finished?" of an id (triggers, cascade, the
        reckoning). None when the id is not archived. The body is empty: the
        record itself is read from git at `archived_from`."""
        row = self.archived.get(thing_id)
        if row is None:
            return None
        return Thing(path=self.root.joinpath(*PurePosixPath(row.path).parts),
                     meta=dict(row.meta), body="")

    def repository_path(self, corpus_relative: str) -> str:
        """A corpus-relative POSIX path as the owning repository names it
        (what `git show <sha>:<path>` needs) — they differ for a nested corpus."""
        if self.view_prefix == PurePosixPath("."):
            return corpus_relative
        return (self.view_prefix / corpus_relative).as_posix()

    def by_id_with_archived(self) -> dict[str, Thing]:
        """`by_id` plus a stub for every archived id not live in the tree."""
        out = self.by_id()
        for thing_id in self.archived:
            if thing_id not in out:
                stub = self.archived_stub(thing_id)
                if stub is not None:
                    out[thing_id] = stub
        return out


SKILLS_DIR = "skills"
SKILL_FILE = "SKILL.md"


def stage_skills(stage: object) -> list[str] | None:
    """A stage's `skill:` as a list of names; None when the shape is wrong.

    One name or a list of names, modelled on `stages[].actor`."""
    if not isinstance(stage, dict) or "skill" not in stage:
        return []
    declared = stage.get("skill")
    if isinstance(declared, str):
        return [declared.strip()] if declared.strip() else []
    if isinstance(declared, list) and all(isinstance(s, str) for s in declared):
        return [s.strip() for s in declared if s.strip()]
    return None


def is_skill_source(relative: PurePosixPath | Path) -> bool:
    """`skills/<name>/SKILL.md`, corpus-relative: a standard Agent Skill's
    source (skills-as-skills plan). The harness copies live elsewhere."""
    parts = tuple(PurePosixPath(Path(relative).as_posix()).parts)
    return (len(parts) == 3 and parts[0] == SKILLS_DIR
            and parts[2] == SKILL_FILE)


def is_skill_file(path: Path) -> bool:
    """The same test from an absolute path, for readers holding a Thing."""
    p = Path(path)
    return p.name == SKILL_FILE and p.parent.parent.name == SKILLS_DIR


def parse_frontmatter(
    text: str, source: str | Path = "<frontmatter>"
) -> tuple[dict | None, str, str | None]:
    """Returns (meta, body, parse_error)."""
    if not text.startswith("---"):
        return None, text, None
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", text, re.DOTALL)
    if not m:
        return None, text, "unterminated frontmatter block"
    try:
        meta = load_yaml(m.group(1), source=source)
    except yaml.YAMLError as e:
        return None, m.group(2), f"YAML parse error: {e}"
    if not isinstance(meta, dict):
        return None, m.group(2), "frontmatter is not a YAML mapping"
    # YAML 1.1 parses a bare `on:` key as boolean True — so every trigger that
    # filled its `on:` field arrived at the floor with the field apparently
    # missing, and `tr.get("on")` readers silently saw None. Dependency
    # triggers could therefore NEVER fire, and relationship triggers were
    # reported as unfilled when they weren't (found 2026-08-01 by the
    # cohesiveness sensors' own self-test). Normalize once, at the single
    # entry point every reader shares.
    trigs = meta.get("triggers")
    if isinstance(trigs, list):
        for tr in trigs:
            if isinstance(tr, dict) and True in tr and "on" not in tr:
                tr["on"] = tr.pop(True)
    return meta, m.group(2), None


def _view_prefix(root: Path, view: RepositoryView) -> PurePosixPath:
    requested = Path(root).resolve()
    try:
        relative = requested.relative_to(view.root)
    except ValueError as exc:
        raise ValueError(
            f"scan root {requested} is outside repository view root {view.root}"
        ) from exc
    return PurePosixPath(relative.as_posix())


def _in_view(prefix: PurePosixPath, relative: PurePosixPath) -> PurePosixPath:
    return relative if prefix == PurePosixPath(".") else prefix / relative


# The corpus schema is looked for at the root first, then under things/. Both
# the loader and anything that must NAME the authority read this one tuple, so
# a generated block cannot cite a path the loader did not use — the framework
# root keeps its schema at the root, every domain keeps it under things/, and
# a hardcoded citation was wrong for one of them.
SCHEMA_CANDIDATES = (PurePosixPath("_schema.yaml"),
                     PurePosixPath("things/_schema.yaml"))


def schema_source(root: Path, view: RepositoryView | None = None) -> str | None:
    """Relative posix path of the schema `load_schema` would read, or None."""
    selected = view or RepositoryView.worktree(root)
    prefix = _view_prefix(root, selected)
    for candidate in SCHEMA_CANDIDATES:
        if selected.exists(_in_view(prefix, candidate)):
            return candidate.as_posix()
    return None


def load_schema(root: Path, view: RepositoryView | None = None) -> dict | None:
    selected = view or RepositoryView.worktree(root)
    prefix = _view_prefix(root, selected)
    for candidate in SCHEMA_CANDIDATES:
        logical = _in_view(prefix, candidate)
        if selected.exists(logical):
            return load_yaml_mapping(
                selected.read_text(logical), source=logical.as_posix())
    return None


# The archive register: one row per thing archived into git, sorted by id, a
# flow mapping per line so two branches archiving different things merge as
# lines (`.gitattributes` names `merge=union` for it). YAML, not markdown, so
# the corpus scan never reads it as a thing.
ARCHIVE_REGISTER = PurePosixPath("things/_archive.yaml")
ARCHIVE_SUBJECT = ARCHIVE_REGISTER.as_posix()
ARCHIVE_ROW_FIELDS = ("id", "type", "status", "path", "archived_from", "archived")
_FULL_SHA = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")


def parse_archive_register(text: str, source: str = ARCHIVE_SUBJECT
                           ) -> tuple[dict[str, ArchivedThing], list[Finding]]:
    """Rows and shape findings. A malformed row is an Error and is left out,
    so the ids it named read as unknown — loud, never silently archived."""
    rows: dict[str, ArchivedThing] = {}
    findings: list[Finding] = []
    try:
        data = load_yaml(text, source=source) if text.strip() else {}
    except yaml.YAMLError as e:
        return rows, [Finding(SEV_ERROR, source, f"archive register unparseable: {e}")]
    if data is None:
        data = {}
    if not isinstance(data, dict) or not isinstance(data.get("archived", []), list):
        return rows, [Finding(SEV_ERROR, source,
                              "archive register must be a mapping whose `archived` "
                              "is a list of rows")]
    for i, raw in enumerate(data.get("archived") or []):
        label = f"archive register row {i + 1}"
        if not isinstance(raw, dict):
            findings.append(Finding(SEV_ERROR, source, f"{label} is not a mapping"))
            continue
        values = {k: ("" if raw.get(k) is None else str(raw.get(k)).strip())
                  for k in ARCHIVE_ROW_FIELDS}
        missing = [k for k in ARCHIVE_ROW_FIELDS if not values[k]]
        extra = sorted(str(k) for k in raw if k not in ARCHIVE_ROW_FIELDS)
        if missing:
            findings.append(Finding(SEV_ERROR, source,
                                    f"{label} (`{values['id'] or '?'}`) lacks "
                                    + ", ".join(f"`{k}`" for k in missing)))
            continue
        if extra:
            findings.append(Finding(SEV_ERROR, source,
                                    f"{label} (`{values['id']}`) carries unknown "
                                    f"field(s) {', '.join(extra)}"))
            continue
        if not ID_RE.match(values["id"]):
            findings.append(Finding(SEV_ERROR, source,
                                    f"{label}: `{values['id']}` is not a kebab-case id"))
            continue
        if not _FULL_SHA.match(values["archived_from"].lower()):
            findings.append(Finding(SEV_ERROR, source,
                                    f"{label} (`{values['id']}`): `archived_from` must "
                                    "be a full commit id read from `git rev-parse` — "
                                    "never typed"))
            continue
        path = PurePosixPath(values["path"])
        # A retired skill is archived whole: its row names the folder's
        # SKILL.md, and restore brings back the folder that holds it.
        is_skill_row = (len(path.parts) == 3 and path.parts[0] == SKILLS_DIR
                        and path.parts[2] == SKILL_FILE)
        if (path.is_absolute() or ".." in path.parts or not path.parts
                or not (is_skill_row or (path.parts[0] == "things"
                                         and path.suffix == ".md"))):
            findings.append(Finding(SEV_ERROR, source,
                                    f"{label} (`{values['id']}`): `path` must be a "
                                    "`things/…/*.md` path, or a retired skill's "
                                    "`skills/<name>/SKILL.md`, relative to the "
                                    "corpus root"))
            continue
        if not ISO_RE.match(values["archived"]):
            findings.append(Finding(SEV_ERROR, source,
                                    f"{label} (`{values['id']}`): `archived` must be "
                                    "an ISO date"))
            continue
        if values["id"] in rows:
            findings.append(Finding(SEV_ERROR, source,
                                    f"`{values['id']}` is archived twice — keep one row "
                                    "(two branches archived it; the later pin wins)"))
            continue
        values["archived_from"] = values["archived_from"].lower()
        rows[values["id"]] = ArchivedThing(**values)
    return rows, findings


def render_archive_register(rows) -> str:
    """The register's bytes: a header and one sorted flow-mapping row per id.
    Values are JSON-quoted where YAML could misread them, and JSON strings are
    valid YAML double-quoted scalars."""
    import json

    def scalar(k: str, v: str) -> str:
        if k == "archived" and re.fullmatch(r"\d{4}-\d{2}-\d{2}", v):
            return v
        plain = (k in ("id", "type", "status")
                 and re.fullmatch(r"[a-z][a-z0-9-]*", v)
                 and v not in {"yes", "no", "on", "off", "true", "false",
                               "null", "y", "n"})
        return v if plain else json.dumps(v)

    lines = [
        "# Archive register — finished things whose files left the tree in an",
        "# `archive:` commit; git holds each at `archived_from`, the last commit",
        "# that held it (archive-into-git; thing.md → Archiving). Written by",
        "# `mdllm archive --apply`, a row removed by `mdllm archive --restore <id>`.",
        "# A reference to an id here is fine; an id in neither the tree nor here",
        "# is still an Error. Never type a pin: it is read from `git rev-parse`.",
        "archived:",
    ]
    ordered = sorted(rows, key=lambda r: r.id)
    if not ordered:
        lines[-1] = "archived: []"
    for r in ordered:
        lines.append("  - {" + ", ".join(
            f"{k}: {scalar(k, str(getattr(r, k)))}" for k in ARCHIVE_ROW_FIELDS) + "}")
    return "\n".join(lines) + "\n"


def load_archive_register(root: Path, view: RepositoryView | None = None
                          ) -> tuple[dict[str, ArchivedThing], list[Finding]]:
    selected = view or RepositoryView.worktree(root)
    logical = _in_view(_view_prefix(Path(root).resolve(), selected), ARCHIVE_REGISTER)
    if not selected.exists(logical):
        return {}, []
    try:
        text = selected.read_text(logical)
    except UnicodeDecodeError as e:
        return {}, [Finding(SEV_ERROR, ARCHIVE_SUBJECT, f"archive register unreadable: {e}")]
    return parse_archive_register(text)


def scan(root: Path, view: RepositoryView | None = None) -> tuple[Corpus, list[Finding]]:
    """Scan things and their schema from one explicit repository view.

    Worktree remains the default for CLI compatibility.  Deterministic callers
    can pass an index snapshot or immutable commit; no ambient file reads then
    leak into that claim.
    """
    selected = view or RepositoryView.worktree(root)
    requested_root = Path(root).resolve()
    prefix = _view_prefix(requested_root, selected)
    corpus = Corpus(root=requested_root, view=selected, view_prefix=prefix)
    findings: list[Finding] = []
    try:
        corpus.schema = load_schema(requested_root, selected)
    except yaml.YAMLError as e:
        # An unparseable schema must be a finding, not a crash — otherwise
        # one bad edit to _schema.yaml takes the whole floor down with it.
        corpus.schema = None
        findings.append(Finding(SEV_ERROR, "_schema.yaml",
                                f"schema unparseable — validating without it: {e}"))
    corpus.archived, archive_findings = load_archive_register(requested_root, selected)
    findings.extend(archive_findings)
    excludes = set(DEFAULT_EXCLUDES)
    if corpus.schema and isinstance(corpus.schema.get("exclude"), list):
        excludes |= set(corpus.schema["exclude"])

    # Select first, then batch-read: on INDEX/COMMIT views a per-file read
    # spawns git per blob, and the framework root's pre-commit validate ran
    # 300s that way (2026-08-21). prefetch() turns the whole corpus read into
    # two git spawns; worktree views no-op.
    wanted: list[tuple[PurePosixPath, Path]] = []
    for logical in selected.iter_paths(suffix=".md"):
        try:
            relative = (logical if prefix == PurePosixPath(".")
                        else logical.relative_to(prefix))
        except ValueError:
            continue
        rel = Path(*relative.parts)
        if rel.parts[0] == CHECKS_DIR or any(part in excludes
                                             for part in rel.parts):
            continue
        if logical.name in NON_THING_FILES:
            continue
        wanted.append((logical, rel))
    selected.prefetch(logical for logical, _ in wanted)
    for logical, rel in wanted:
        relative = (logical if prefix == PurePosixPath(".")
                    else logical.relative_to(prefix))
        text = selected.read_text(logical)
        meta, body, err = parse_frontmatter(text, source=rel)
        if err:
            findings.append(Finding(SEV_ERROR, str(rel), err))
            continue
        if meta is None:
            corpus.skipped.append(rel)  # not a thing — no frontmatter
            continue
        implied: tuple[str, ...] = ()
        if is_skill_source(relative):
            # A standard Agent Skill is a skill by its location, whatever
            # else its frontmatter carries: `id` from `name`, `type: skill`.
            implied = tuple(k for k, v in (("id", meta.get("name")),
                                           ("type", "skill"))
                            if k not in meta and v is not None)
            for k in implied:
                meta[k] = (str(meta.get("name")) if k == "id" else "skill")
        if not any(k in meta for k in ("id", "type", "status")):
            corpus.skipped.append(rel)  # frontmatter, but not thing-shaped
            continue
        path = requested_root.joinpath(*relative.parts)
        corpus.things.append(Thing(path=path, meta=meta, body=body,
                                   source_text=text, implied=implied))
    return corpus, findings
