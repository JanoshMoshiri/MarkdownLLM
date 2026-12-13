"""skills-as-skills, Phase 0 — the floor checks Phase 1 must build, written first.

The plan (`things/plans/skills-as-skills.md`, section 2 and section 7's
"Floor checks") says what the floor must do once a workspace skill is a
standard Agent Skill folder, `skills/<name>/SKILL.md`, whose frontmatter may
also carry the framework fields. Nothing in `tools/markdownllm/` changes in
the commit that adds this file.

Every case the floor cannot do yet is `xfail(strict=True)`. It fails today;
the moment Phase 1 builds the behaviour it XPASSes, strict mode turns that
into a failure, and the builder removes the marker. The suite stays green
in between. The few cases that already hold (a resolving reference is
silent, `.claude` is already excluded) run as ordinary tests, so the build
cannot lose them.

What the checks expect (plan section 2 and the 2026-12-13 rulings):

- `name` == folder name == `id`; `name` matches the kebab pattern and is at
  most 64 characters. A mismatch is an Error: it breaks load-by-name.
- `description` present and at most 1024 characters (Error); no two skills
  share a description (Warning).
- `allowed-tools` present: a Warning, because in Claude Code it pre-approves
  tools (`agents-cannot-self-install-permission-bearing-hooks`).
- A plain third-party `SKILL.md` carrying only `name` and `description` is a
  valid workspace skill: `id` is read from `name`, `type: skill` is implied by
  the location, and the floor raises no Error (ruling: "outside skills work
  as they are").
- Copies at `.claude/skills/`, `.agents/skills/` and `.github/skills/` are
  byte-identical to the source; a stale or missing copy is an Error where the
  git gate blocks, naming `mdllm skills sync`.
- `.agents` and `.github` are skipped by the corpus walk, as `.claude`
  already is, so a copy never becomes a duplicate id.
- `stages[].skill` on a workflow definition resolves to an existing skill
  (Error otherwise).
- `skills_used: [...]` on a thing resolves each entry to a skill by name
  (ruling Q5).

Phase 0's live evidence that motivates the shape:
`evidence/skills-as-skills-phase0-2026-12-13.md`.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from markdownllm.model import (  # noqa: E402
    DEFAULT_EXCLUDES, SEV_ERROR, SEV_WARNING)

from corpus_harness import all_findings, scan, thing_text, write  # noqa: E402


PHASE1 = pytest.mark.xfail(strict=True, reason="skills-as-skills Phase 1")

COPY_DIRS = (".claude/skills", ".agents/skills", ".github/skills")

SCHEMA = {"schema_version": 1, "domain": "skills-scratch",
          "options": {"git_gate": "block"}}

BUG_DESCRIPTION = (
    "Log a defect found in the software as a bug record with reproduction "
    "steps, severity and the evidence. Use when a test, a user report or a "
    "failed check shows the system doing something it should not.")


def _full(name: str = "log-a-bug", **overrides) -> dict:
    """A skill carrying the full framework frontmatter (plan section 2)."""
    meta = {
        "name": name,
        "description": BUG_DESCRIPTION,
        "id": name,
        "type": "skill",
        "status": "draft",
        "version": 0.1,
        "created": "2026-12-13",
        "linked_things": [{"id": "a-note", "relation": "references"}],
    }
    meta.update(overrides)
    return {k: v for k, v in meta.items() if v is not None}


def _plain(name: str = "reconcile-a-statement",
           description: str = ("Reconcile a bank or card statement against "
                               "the ledger. Use when a statement arrives and "
                               "its lines need matching.")) -> dict:
    """An unmodified third-party skill: `name` and `description` only."""
    return {"name": name, "description": description}


def _skill_text(meta: dict) -> str:
    return thing_text(yaml.safe_dump(meta, sort_keys=False),
                      body="# A skill\n\n1. Do the one job.\n")


def _workspace(tmp_path: Path, *skills: tuple[str, dict],
               copies: tuple[str, ...] = (), extra: tuple[dict, ...] = ()):
    """Write a scratch workspace: schema, one note, the skills, any copies.

    `skills` are (folder, frontmatter) pairs, so a test can make the folder
    and the name disagree.
    """
    write(tmp_path, "_schema.yaml", yaml.safe_dump(SCHEMA, sort_keys=False))
    write(tmp_path, "things/a-note.md", thing_text(yaml.safe_dump(
        {"id": "a-note", "type": "insight", "status": "active",
         "created": "2026-12-13"}, sort_keys=False)))
    for folder, meta in skills:
        text = _skill_text(meta)
        write(tmp_path, f"skills/{folder}/SKILL.md", text)
        for d in copies:
            write(tmp_path, f"{d}/{folder}/SKILL.md", text)
    for meta in extra:
        write(tmp_path, f"things/{meta['id']}.md",
              thing_text(yaml.safe_dump(meta, sort_keys=False)))
    return tmp_path


def _about(findings, needle: str, severity=None):
    return [f for f in findings
            if needle in (f.message + " " + str(getattr(f, "thing", "")))
            and severity in (None, f.severity)]


def _errors(findings):
    return [f for f in findings if f.severity == SEV_ERROR]


# --------------------------------------------------------------------------
# Name, folder and id are one identity
# --------------------------------------------------------------------------

class TestOneIdentity:
    @PHASE1
    def test_a_skill_md_is_not_measured_against_its_file_stem(self, tmp_path):
        """`validation.py` compares `id` to the stem; for SKILL.md the folder
        is the name. Today every SKILL.md draws "does not match filename"."""
        root = _workspace(tmp_path, ("log-a-bug", _full()),
                          copies=COPY_DIRS)
        assert _about(all_findings(root), "does not match filename") == []

    @PHASE1
    def test_name_differing_from_folder_is_an_error(self, tmp_path):
        root = _workspace(tmp_path, ("log-a-bug", _full(name="log-bug",
                                                        id="log-a-bug")),
                          copies=COPY_DIRS)
        assert _about(all_findings(root), "log-bug", SEV_ERROR)

    @PHASE1
    def test_id_differing_from_name_is_an_error(self, tmp_path):
        root = _workspace(tmp_path, ("log-a-bug", _full(id="bug-logger")),
                          copies=COPY_DIRS)
        # Today the only Error naming it is the duplicate id the walked
        # `.agents`/`.github` copies cause; that is not this check.
        hits = [f for f in _about(all_findings(root), "bug-logger", SEV_ERROR)
                if "duplicate id" not in f.message]
        assert hits

    @PHASE1
    def test_a_name_outside_the_standard_pattern_is_an_error(self, tmp_path):
        root = _workspace(tmp_path, ("log-a-bug", _full(name="Log A Bug",
                                                        id="log-a-bug")),
                          copies=COPY_DIRS)
        assert _about(all_findings(root), "Log A Bug", SEV_ERROR)

    @PHASE1
    def test_a_name_over_64_characters_is_an_error(self, tmp_path):
        long = "-".join(["skill"] * 13)  # 77 characters
        root = _workspace(tmp_path, (long, _full(name=long)),
                          copies=COPY_DIRS)
        assert _about(all_findings(root), "64", SEV_ERROR)


# --------------------------------------------------------------------------
# Descriptions: presence, length, duplicates (ruling Q4: no quality judging)
# --------------------------------------------------------------------------

class TestDescriptions:
    @PHASE1
    def test_a_missing_description_is_an_error(self, tmp_path):
        root = _workspace(tmp_path, ("log-a-bug", _full(description=None)),
                          copies=COPY_DIRS)
        assert _about(all_findings(root), "description", SEV_ERROR)

    @PHASE1
    def test_a_description_over_1024_characters_is_an_error(self, tmp_path):
        root = _workspace(tmp_path,
                          ("log-a-bug", _full(description="x " * 520)),
                          copies=COPY_DIRS)
        assert _about(all_findings(root), "1024", SEV_ERROR)

    @PHASE1
    def test_two_skills_sharing_a_description_is_a_warning(self, tmp_path):
        root = _workspace(
            tmp_path,
            ("log-a-bug", _full()),
            ("file-a-defect", _full(name="file-a-defect")),
            copies=COPY_DIRS)
        assert _about(all_findings(root), "description", SEV_WARNING)

    @PHASE1
    def test_allowed_tools_is_a_warning_naming_the_operator(self, tmp_path):
        root = _workspace(tmp_path,
                          ("log-a-bug", _full(**{"allowed-tools": "Bash"})),
                          copies=COPY_DIRS)
        assert _about(all_findings(root), "allowed-tools", SEV_WARNING)


# --------------------------------------------------------------------------
# Outside skills work as they are (ruling 2026-12-13)
# --------------------------------------------------------------------------

class TestPlainThirdPartySkill:
    def test_a_name_and_description_skill_draws_no_error(self, tmp_path):
        """Holds today, but only because the floor does not see the file at
        all: a frontmatter with no `id` is not walked as a thing. The next
        test is the one that fails until Phase 1 reads it as a skill."""
        root = _workspace(tmp_path, ("reconcile-a-statement", _plain()),
                          copies=COPY_DIRS)
        assert _errors(all_findings(root)) == []

    @PHASE1
    def test_its_id_is_read_from_name_and_its_type_is_skill(self, tmp_path):
        root = _workspace(tmp_path, ("reconcile-a-statement", _plain()),
                          copies=COPY_DIRS)
        corpus, _ = scan(root)
        found = [t for t in corpus.things if t.id == "reconcile-a-statement"]
        assert len(found) == 1
        assert str(found[0].meta.get("type", "skill")) == "skill"

    @PHASE1
    def test_a_link_to_it_by_name_resolves(self, tmp_path):
        note = {"id": "a-run-note", "type": "insight", "status": "active",
                "created": "2026-12-13",
                "linked_things": [{"id": "reconcile-a-statement",
                                   "relation": "references"}]}
        root = _workspace(tmp_path, ("reconcile-a-statement", _plain()),
                          copies=COPY_DIRS, extra=(note,))
        assert _errors(all_findings(root)) == []


# --------------------------------------------------------------------------
# The harness copies: current, present, and outside the corpus walk
# --------------------------------------------------------------------------

class TestCopies:
    @PHASE1
    def test_agents_and_github_are_excluded_from_the_walk(self):
        assert {".agents", ".github"} <= set(DEFAULT_EXCLUDES)

    def test_claude_is_already_excluded(self):
        """Holds today; kept so the build cannot lose it."""
        assert ".claude" in DEFAULT_EXCLUDES

    @PHASE1
    def test_current_copies_in_every_harness_folder_draw_no_error(
            self, tmp_path):
        """Today the `.agents` and `.github` copies are walked as things and
        each one is a duplicate id."""
        root = _workspace(tmp_path, ("log-a-bug", _full()),
                          copies=COPY_DIRS)
        assert _errors(all_findings(root)) == []

    @PHASE1
    @pytest.mark.parametrize("stale", COPY_DIRS)
    def test_a_copy_differing_from_its_source_is_an_error(
            self, tmp_path, stale):
        root = _workspace(tmp_path, ("log-a-bug", _full()),
                          copies=COPY_DIRS)
        write(root, f"{stale}/log-a-bug/SKILL.md",
              _skill_text(_full(description="An older description.")))
        hits = _about(all_findings(root), "skills sync", SEV_ERROR)
        assert hits and any(stale.split("/")[0] in f.message for f in hits)

    @PHASE1
    @pytest.mark.parametrize("missing", COPY_DIRS)
    def test_a_source_without_its_copy_is_an_error(self, tmp_path, missing):
        root = _workspace(tmp_path, ("log-a-bug", _full()),
                          copies=tuple(d for d in COPY_DIRS if d != missing))
        hits = _about(all_findings(root), "skills sync", SEV_ERROR)
        assert hits and any(missing.split("/")[0] in f.message for f in hits)


# --------------------------------------------------------------------------
# References to skills by name: workflow stages and the record of use
# --------------------------------------------------------------------------

def _definition(skill):
    return {"id": "bug-loop", "type": "workflow-definition", "status": "draft",
            "created": "2026-12-13",
            "stages": [{"id": "triage", "to": ["fixed"], "skill": skill},
                       {"id": "fixed", "to": []}]}


class TestReferencesByName:
    @PHASE1
    def test_a_stage_naming_a_missing_skill_is_an_error(self, tmp_path):
        root = _workspace(tmp_path, ("log-a-bug", _full()),
                          copies=COPY_DIRS,
                          extra=(_definition("no-such-skill"),))
        assert _about(all_findings(root), "no-such-skill", SEV_ERROR)

    @PHASE1
    def test_a_stage_list_naming_a_missing_skill_is_an_error(self, tmp_path):
        root = _workspace(tmp_path, ("log-a-bug", _full()),
                          copies=COPY_DIRS,
                          extra=(_definition(["log-a-bug", "no-such-skill"]),))
        assert _about(all_findings(root), "no-such-skill", SEV_ERROR)

    def test_a_stage_naming_an_existing_skill_is_silent(self, tmp_path):
        root = _workspace(tmp_path, ("log-a-bug", _full()),
                          extra=(_definition("log-a-bug"),))
        assert _about(all_findings(root), "triage", SEV_ERROR) == []

    @PHASE1
    def test_skills_used_naming_a_missing_skill_is_flagged(self, tmp_path):
        note = {"id": "bug-export-crash", "type": "insight",
                "status": "active", "created": "2026-12-13",
                "skills_used": ["log-a-bug", "no-such-skill"]}
        root = _workspace(tmp_path, ("log-a-bug", _full()),
                          copies=COPY_DIRS, extra=(note,))
        hits = _about(all_findings(root), "no-such-skill")
        assert hits and all(f.severity in (SEV_ERROR, SEV_WARNING)
                            for f in hits)

    def test_skills_used_naming_a_plain_skill_resolves(self, tmp_path):
        """Resolution is by `name`, so a third-party skill with no `id`
        resolves too. Holds today only because nothing reads `skills_used`
        yet; kept so the build cannot make it an Error."""
        note = {"id": "recon-2026-11", "type": "insight", "status": "active",
                "created": "2026-12-13",
                "skills_used": ["reconcile-a-statement"]}
        root = _workspace(tmp_path, ("reconcile-a-statement", _plain()),
                          copies=COPY_DIRS, extra=(note,))
        assert _errors(all_findings(root)) == []
