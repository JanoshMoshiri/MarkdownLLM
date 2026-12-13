"""skills-as-skills, Phases 1-4 — the projection, the inventory, the record
of use, the scaffold and the migration.

`test_skills_as_skills_phase1.py` pins the floor's checks (written first, as
strict xfails). This file pins the commands built around them:

- `mdllm skills sync` copies each `skills/<name>/` folder to every harness
  destination a registered adapter declares, refreshes the ritual command
  shortcuts in the same pass, removes a copy only when it was generated, and
  `--check` exits 1 on any drift;
- AGENTS.md's tier-routing block lists standard skills by name and
  description, and keeps the older layout's line byte for byte;
- `mdllm skills migrate` is a dry run unless `--apply`, moves with `git mv`
  so history follows, and reports — never fixes — the semantic work;
- `mdllm skills used` reads `Skill:` commit lines and `skills_used` back.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import mdllm  # noqa: E402
from markdownllm import skills as sk  # noqa: E402
from markdownllm.domain_kernel import _skills_routing, standard_skills  # noqa: E402

from corpus_harness import _git_commit, _git_repo, _ns, thing_text, write  # noqa: E402

DESC = ("Log a defect found in the software as a bug record. Use when a test "
        "or a user report shows the system doing something it should not.")
COPY_DIRS = (".agents/skills", ".claude/skills", ".github/skills")


def _skill(root: Path, name: str = "log-a-bug", desc: str = DESC,
           extra: dict | None = None) -> Path:
    meta = {"name": name, "description": desc, **(extra or {})}
    return write(root, f"skills/{name}/SKILL.md",
                 thing_text(yaml.safe_dump(meta, sort_keys=False),
                            body="# Log a bug\n\n1. Write it up.\n"))


# ------------------------------------------------------------- projection


class TestSync:
    def test_the_destinations_are_every_registered_adapters(self):
        assert sk.skill_copy_dirs() == COPY_DIRS

    def test_sync_copies_the_whole_folder_to_every_destination(self, tmp_path):
        _skill(tmp_path)
        write(tmp_path, "skills/log-a-bug/references/form.md", "# Form\n")
        report = sk.sync_skills(tmp_path)
        assert sorted(report.written) == [f"{d}/log-a-bug/" for d in COPY_DIRS]
        for d in COPY_DIRS:
            for rel in ("SKILL.md", "references/form.md"):
                assert ((tmp_path / d / "log-a-bug" / rel).read_bytes()
                        == (tmp_path / "skills/log-a-bug" / rel).read_bytes())

    def test_sync_is_idempotent_and_check_reports_drift(self, tmp_path):
        _skill(tmp_path)
        assert sk.sync_skills(tmp_path, check=True).stale
        sk.sync_skills(tmp_path)
        assert not sk.sync_skills(tmp_path).changed
        assert not sk.sync_skills(tmp_path, check=True).changed
        write(tmp_path, ".claude/skills/log-a-bug/SKILL.md", "edited\n")
        assert sk.sync_skills(tmp_path, check=True).stale == [
            ".claude/skills/log-a-bug/"]

    def test_a_file_the_source_dropped_leaves_the_copy(self, tmp_path):
        _skill(tmp_path)
        write(tmp_path, "skills/log-a-bug/notes.md", "x\n")
        sk.sync_skills(tmp_path)
        (tmp_path / "skills/log-a-bug/notes.md").unlink()
        sk.sync_skills(tmp_path)
        assert not (tmp_path / ".agents/skills/log-a-bug/notes.md").exists()

    def test_a_generated_copy_goes_with_its_source_a_hand_made_one_stays(
            self, tmp_path):
        _git_repo(tmp_path)
        _skill(tmp_path)
        sk.sync_skills(tmp_path)
        write(tmp_path, ".claude/skills/hand-made/SKILL.md", "mine\n")
        _git_commit(tmp_path, "skills")
        subprocess.run(["git", "rm", "-rq", "skills/log-a-bug"],
                       cwd=tmp_path, check=True)
        report = sk.sync_skills(tmp_path)
        assert sorted(report.removed) == [f"{d}/log-a-bug/" for d in COPY_DIRS]
        assert report.left == [".claude/skills/hand-made/"]
        assert (tmp_path / ".claude/skills/hand-made/SKILL.md").is_file()

    def test_sync_refreshes_the_command_shortcuts_it_finds(self, tmp_path):
        """The gap found in design: shortcuts were written once, at scaffold,
        and nothing refreshed or checked them in a workspace."""
        fw = tmp_path / "fw"
        write(fw, ".markdownllm", "version: 9.9.9\n")
        write(fw, "templates/commands/orient.md", "Run orient for [domain].\n")
        ws = fw  # the framework root is itself a workspace of the framework
        write(ws, ".claude/commands/orient.md", "an older orient\n")
        assert ".claude/commands/orient.md" in sk.sync_skills(ws, check=True).stale
        sk.sync_skills(ws)
        assert (ws / ".claude/commands/orient.md").read_text(
            encoding="utf-8") == "Run orient for fw.\n"
        assert not sk.sync_skills(ws, check=True).changed

    def test_a_shortcut_folder_the_workspace_lacks_is_not_created(self, tmp_path):
        write(tmp_path, ".markdownllm", "version: 9.9.9\n")
        write(tmp_path, "templates/commands/orient.md", "x\n")
        sk.sync_skills(tmp_path)
        assert not (tmp_path / ".claude/commands").exists()

    def test_the_cli_check_exits_one_on_drift(self, tmp_path, capsys):
        _skill(tmp_path)
        args = _ns(path=str(tmp_path), skills_action="sync", check=True)
        assert sk.cmd_skills(args) == 1
        sk.cmd_skills(_ns(path=str(tmp_path), skills_action="sync", check=False))
        assert sk.cmd_skills(args) == 0


# -------------------------------------------------------------- inventory


class TestInventory:
    def test_standard_skills_are_listed_by_name_and_description(self, tmp_path):
        _skill(tmp_path)
        _skill(tmp_path, "reconcile-a-statement",
               "Reconcile a statement.\n  Use when one arrives.")
        rows = standard_skills(tmp_path)
        assert rows == [("log-a-bug", DESC),
                        ("reconcile-a-statement",
                         "Reconcile a statement. Use when one arrives.")]
        block = _skills_routing([], rows)
        assert f"- `log-a-bug` — {DESC}" in block

    def test_the_older_layout_line_is_kept_byte_for_byte(self):
        block = _skills_routing(["d-write.thing.skill.md"], [])
        assert block == (
            "**Domain skills — the specification and write skills are "
            "required reading before any write (kernel, `write.thing` — not "
            "discretionary); load the read and workflow skills per session "
            "intent:** `skills/d-write.thing.skill.md`\n\n")

    def test_no_skills_says_skills_come_when_needed(self):
        assert "none yet" in _skills_routing([], [])


# ---------------------------------------------------------- record of use


class TestRecordOfUse:
    def test_skill_lines_and_skills_used_are_read_back(self, tmp_path):
        _git_repo(tmp_path)
        write(tmp_path, "things/_schema.yaml", "schema_version: 1\n")
        _skill(tmp_path)
        write(tmp_path, "things/bug-1.md", thing_text(yaml.safe_dump(
            {"id": "bug-1", "type": "insight", "status": "active",
             "created": "2026-12-13", "skills_used": ["log-a-bug"]})))
        _git_commit(tmp_path, "bug: one\n\nSkill: log-a-bug, record-a-decision")
        commits, things = sk.skills_used_record(tmp_path)
        assert commits["log-a-bug"] == 1 and commits["record-a-decision"] == 1
        assert things == {"log-a-bug": ["bug-1"]}

    def test_a_prose_mention_is_not_a_record(self, tmp_path):
        _git_repo(tmp_path)
        write(tmp_path, "a.md", "x\n")
        _git_commit(tmp_path, "docs\n\nThe skill: log-a-bug was discussed")
        commits, _ = sk.skills_used_record(tmp_path)
        assert not commits


# ------------------------------------------------- scaffold and template


FW_ROOT = Path(mdllm.__file__).resolve().parents[1]


class TestScaffold:
    def test_a_new_workspace_starts_with_no_skills_and_the_rules_in_agents(
            self, tmp_path, capsys):
        _git_repo(tmp_path)
        target = tmp_path / "skills-birth"
        assert mdllm.cmd_scaffold(_ns(path=str(target), harness="all")) == 0
        out = capsys.readouterr().out
        assert not (target / "skills").exists()
        assert not list(target.rglob("*.skill.md"))
        agents = (target / "AGENTS.md").read_text(encoding="utf-8")
        for heading in ("## Purpose, Persona and Expertise",
                        "## Workspace Rules", "## Skills"):
            assert heading in agents
        assert "Skills Directory" not in agents
        assert "skills/<name>/SKILL.md" in out

    def test_the_role_skill_templates_are_retired(self):
        assert not list((FW_ROOT / "templates").glob("domain-*.skill.md.template"))
        assert (FW_ROOT / "templates/skill/SKILL.md.template").is_file()

    def test_a_skill_born_from_the_template_and_synced_is_clean(self, tmp_path):
        """Scaffold, add one skill from the shipped template, sync: the floor
        is silent — the workspace shape the live re-run uses."""
        _git_repo(tmp_path)
        target = tmp_path / "one-skill"
        assert mdllm.cmd_scaffold(_ns(path=str(target), harness="claude")) == 0
        text = (FW_ROOT / "templates/skill/SKILL.md.template").read_text(
            encoding="utf-8")
        text = (text.replace("[skill-name]", "log-a-bug")
                    .replace("[ISO-date]", "2026-12-13"))
        write(target, "skills/log-a-bug/SKILL.md", text)
        sk.sync_skills(target)
        corpus, findings = mdllm.scan(target)
        for t in corpus.things:
            findings.extend(mdllm.validate_level1(t, corpus.schema))
        findings.extend(mdllm.validate_level2(corpus))
        findings.extend(mdllm.validate_level3(corpus))
        assert [f for f in findings if f.severity == "Error"] == []
        assert any(t.id == "log-a-bug" for t in corpus.things)


# ------------------------------------------------------- Phase 3: stages


def _definition(root: Path, stages: list, carrier: dict | None = None) -> None:
    meta = {"id": "bug-loop", "type": "workflow-definition", "status": "draft",
            "created": "2026-12-13", "stages": stages}
    if carrier:
        meta["carrier"] = carrier
    write(root, "things/workflows/bug-loop.md",
          thing_text(yaml.safe_dump(meta, sort_keys=False), body="# Bug loop\n"))


STAGES = [{"id": "triage", "to": ["fix"], "skill": "log-a-bug"},
          {"id": "fix", "to": ["done"]},
          {"id": "done", "to": []}]


class TestStageSkill:
    def test_the_digest_names_the_current_stages_skill_for_a_run(self, tmp_path):
        from markdownllm.session import _orient_forward
        _skill(tmp_path)
        _definition(tmp_path, STAGES)
        write(tmp_path, "things/runs/run-1.md", thing_text(
            "id: run-1\ntype: workflow-run\nstatus: active\ncreated: 2026-12-13\n"
            "definition: bug-loop\ncurrent_stage: triage"))
        lines = "\n".join(_orient_forward(tmp_path))
        assert "`run-1` (workflow-run, active) — at `triage`, skill `log-a-bug`" in lines

    def test_a_stage_without_a_skill_adds_nothing(self, tmp_path):
        from markdownllm.session import _orient_forward
        _definition(tmp_path, STAGES)
        write(tmp_path, "things/runs/run-2.md", thing_text(
            "id: run-2\ntype: workflow-run\nstatus: active\ncreated: 2026-12-13\n"
            "definition: bug-loop\ncurrent_stage: fix"))
        lines = _orient_forward(tmp_path)
        assert "    - `run-2` (workflow-run, active)" in lines

    def test_a_carrier_bound_thing_is_named_through_the_map(self, tmp_path):
        from markdownllm.session import _orient_forward
        _skill(tmp_path)
        write(tmp_path, "things/_schema.yaml", yaml.safe_dump({"types": {
            "bug": {"statuses": ["new", "fixing", "closed"],
                    "terminal": ["closed"]}}}))
        _definition(tmp_path, STAGES,
                    carrier={"type": "bug", "map": {"new": "triage", "fixing": "fix",
                                                    "closed": "done"}})
        write(tmp_path, "things/bugs/bug-1.md", thing_text(
            "id: bug-1\ntype: bug\nstatus: new\ncreated: 2026-12-13"))
        lines = "\n".join(_orient_forward(tmp_path))
        assert "`bug-1` (bug, new) — at `triage`, skill `log-a-bug`" in lines

    def test_the_workflows_block_names_a_stages_skill(self, tmp_path):
        from markdownllm.domain_kernel import _dk_workflows
        _definition(tmp_path, STAGES, carrier={"type": "bug"})
        block = _dk_workflows(tmp_path, {})
        assert "triage (skill `log-a-bug`) → fix → done" in block

    def test_an_unresolved_stage_skill_is_an_error(self, tmp_path):
        _definition(tmp_path, STAGES)
        corpus, _ = mdllm.scan(tmp_path)
        findings = mdllm.validate_level2(corpus)
        assert any(f.severity == "Error" and "log-a-bug" in f.message
                   for f in findings)
