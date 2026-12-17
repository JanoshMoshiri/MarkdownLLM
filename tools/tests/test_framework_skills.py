"""The framework's own skills are managed (ruling
`the-framework-ships-skills-for-its-own-operations-2026-12-17`): scaffold
installs every one, refresh keeps each current only where the copy is
provably the framework's, and the retired ritual commands are pruned only
where sync wrote them."""

import argparse
import importlib.util
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import mdllm  # noqa: E402
from markdownllm import skills as skills_mod  # noqa: E402
from markdownllm.model import parse_frontmatter  # noqa: E402

from test_scaffold_harness_selection import (  # noqa: E402,F401
    _restore_framework_boundary_terms, _scaffold)

_ROOT = Path(mdllm.__file__).resolve().parents[1]
SHIPPED = ["board", "done-flow", "end-session", "mdllm-a2a", "orient",
           "refresh", "retrospective", "walk-cue"]
RETIRED_FORMS = (".claude/commands", ".github/prompts",
                 ".agents/skills/mdllm-watch")


def _git(root: Path, *args: str) -> str:
    env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t",
               GIT_COMMITTER_NAME="t", GIT_COMMITTER_EMAIL="t@t")
    return subprocess.run(["git", *args], cwd=root, env=env, check=True,
                          capture_output=True, text=True).stdout


def _write(root: Path, rel: str, text: str) -> Path:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8", newline="\n")
    return p


def _skill_text(name: str, body: str) -> str:
    return (f"---\nname: {name}\ndescription: Use when testing {name}.\n"
            f"---\n\n# {name}\n\n{body}\n")


def _framework(tmp_path: Path) -> Path:
    """A framework repo whose `x` skill has two committed versions."""
    fw = tmp_path / "fw"
    _write(fw, ".markdownllm", "version: 9.9.9\n")
    _write(fw, "templates/skills/x/SKILL.md", _skill_text("x", "v1"))
    _git(fw, "init", "-q", "-b", "main")
    _git(fw, "add", "-A")
    _git(fw, "commit", "-qm", "v1")
    _write(fw, "templates/skills/x/SKILL.md", _skill_text("x", "v2"))
    _write(fw, "templates/skills/x/references/step.md", "# Step\n")
    _git(fw, "add", "-A")
    _git(fw, "commit", "-qm", "v2")
    return fw


# ------------------------------------------------------------- the sources


def test_every_shipped_skill_is_a_valid_standard_skill():
    shipped = skills_mod.framework_skills(_ROOT / "templates")
    assert sorted(shipped) == SHIPPED
    for name, folder in shipped.items():
        meta, body, err = parse_frontmatter(
            (folder / "SKILL.md").read_text(encoding="utf-8"))
        assert not err, name
        assert meta["name"] == meta["id"] == name == folder.name
        assert meta["type"] == "skill"
        assert 0 < len(" ".join(str(meta["description"]).split())) <= 1024
        assert "allowed-tools" not in meta, name
        assert body.strip(), name


def test_a2a_says_what_it_is_not():
    meta, _, _ = parse_frontmatter(
        (_ROOT / "templates/skills/mdllm-a2a/SKILL.md").read_text(encoding="utf-8"))
    desc = " ".join(meta["description"].split())
    assert "no MCP" in desc and "through git" in desc
    assert "Not Google's Agent2Agent (A2A) protocol" in desc


def test_ritual_references_have_no_frontmatter():
    """A reference is plain markdown: with an id it would collide with the
    workspace's older `prompts/` copy of the same prompt."""
    refs = sorted((_ROOT / "templates/skills").glob("*/references/*.md"))
    assert {p.parent.parent.name for p in refs} == {
        "orient", "end-session", "retrospective"}
    for p in refs:
        assert not p.read_text(encoding="utf-8").startswith("---"), p


# ------------------------------------------------------------- scaffold


def test_scaffold_installs_every_framework_skill_and_no_retired_form(tmp_path):
    target = _scaffold(tmp_path / "parent", harness_marker="all")
    for name in SHIPPED:
        src = target / "skills" / name / "SKILL.md"
        meta, _, err = parse_frontmatter(src.read_text(encoding="utf-8"))
        assert not err and meta["name"] == name
        for dest in (".claude/skills", ".agents/skills", ".github/skills"):
            assert (target / dest / name / "SKILL.md").is_file()
    for rel in RETIRED_FORMS:
        assert not (target / rel).exists(), rel
    assert sorted(p.name for p in (target / "prompts").glob("*.md")) == [
        "cascade-completion.md", "dispatch-loop.md"]
    assert not skills_mod.sync_skills(target, check=True).changed
    agents = (target / "AGENTS.md").read_text(encoding="utf-8")
    assert "`orient`" in agents and "`mdllm-a2a`" in agents


# ------------------------------------------------------------- managed


def test_refresh_updates_a_copy_the_framework_wrote(tmp_path):
    fw = _framework(tmp_path)
    ws = tmp_path / "ws"
    _write(ws, "skills/x/SKILL.md", _skill_text("x", "v1"))  # the old version
    report = skills_mod.manage_framework_skills(ws, fw / "templates")
    assert report.updated == ["x"] and not report.clashes
    assert "v2" in (ws / "skills/x/SKILL.md").read_text(encoding="utf-8")
    assert (ws / "skills/x/references/step.md").is_file()
    again = skills_mod.manage_framework_skills(ws, fw / "templates")
    assert not again.changed and not again.clashes


def test_refresh_installs_a_missing_framework_skill(tmp_path):
    fw = _framework(tmp_path)
    ws = tmp_path / "ws"
    ws.mkdir()
    report = skills_mod.manage_framework_skills(ws, fw / "templates",
                                                check=True)
    assert report.installed == ["x"] and not (ws / "skills/x").exists()
    skills_mod.manage_framework_skills(ws, fw / "templates")
    assert (ws / "skills/x/SKILL.md").is_file()


def test_refresh_leaves_a_hand_edited_copy_and_reports_it(tmp_path, capsys):
    fw = _framework(tmp_path)
    ws = tmp_path / "ws"
    edited = _skill_text("x", "v1 plus the workspace's own step")
    _write(ws, "skills/x/SKILL.md", edited)
    report = skills_mod.manage_framework_skills(ws, fw / "templates")
    assert report.clashes == ["x"] and not report.updated
    assert (ws / "skills/x/SKILL.md").read_text(encoding="utf-8") == edited
    skills_mod.print_managed_report(report, ".")
    assert "framework skill clash: skills/x/" in capsys.readouterr().out


def test_refresh_leaves_a_workspace_skill_under_a_shipped_name(tmp_path):
    fw = _framework(tmp_path)
    ws = tmp_path / "ws"
    own = ("---\nname: x\ndescription: The workspace's own x, nothing to do "
           "with the framework's.\n---\n\n# Ours\n")
    _write(ws, "skills/x/SKILL.md", own)
    report = skills_mod.manage_framework_skills(ws, fw / "templates")
    assert report.clashes == ["x"]
    assert (ws / "skills/x/SKILL.md").read_text(encoding="utf-8") == own


def test_refresh_command_reinstalls_and_reports(tmp_path, capsys):
    import shutil
    target = _scaffold(tmp_path / "parent", harness_marker="claude")
    shutil.rmtree(target / "skills/orient")
    _write(target, "skills/board/SKILL.md", _skill_text("board", "ours"))
    text = (target / "AGENTS.md").read_text(encoding="utf-8")
    text = re.sub(r"(?m)^framework_version_seen:.*$",
                  "framework_version_seen: 0.0.1", text)
    (target / "AGENTS.md").write_text(text, encoding="utf-8", newline="\n")
    capsys.readouterr()
    mdllm.cmd_refresh(argparse.Namespace(path=str(target), seal=False))
    out = capsys.readouterr().out
    assert "framework skill installed: skills/orient/" in out
    assert "framework skill clash: skills/board/" in out
    assert (target / ".claude/skills/orient/SKILL.md").is_file()
    assert "ours" in (target / "skills/board/SKILL.md").read_text(encoding="utf-8")


# ------------------------------------------------------------- retirement


def test_retired_commands_are_pruned_only_where_sync_wrote_them(tmp_path):
    fw = tmp_path / "fw"
    _write(fw, ".markdownllm", "version: 9.9.9\n")
    _write(fw, "templates/commands/orient.md", "Run orient for [domain].\n")
    _write(fw, "templates/commands/end-session.md", "End it.\n")
    _git(fw, "init", "-q", "-b", "main")
    _git(fw, "add", "-A")
    _git(fw, "commit", "-qm", "commands")
    _git(fw, "rm", "-rq", "templates/commands")
    _git(fw, "commit", "-qm", "retire commands")
    ws = fw  # the framework root is itself a workspace of the framework
    _write(ws, ".claude/commands/orient.md", "Run orient for fw.\n")  # sync's
    _write(ws, ".claude/commands/end-session.md", "End it, our way.\n")  # edited
    _write(ws, ".claude/commands/ours.md", "A workspace command.\n")
    check = skills_mod.sync_skills(ws, check=True)
    assert ".claude/commands/orient.md" in check.orphans
    assert (ws / ".claude/commands/orient.md").is_file()
    report = skills_mod.sync_skills(ws)
    assert ".claude/commands/orient.md" in report.removed
    assert ".claude/commands/end-session.md" in report.left
    assert not (ws / ".claude/commands/orient.md").exists()
    assert (ws / ".claude/commands/end-session.md").is_file()
    assert (ws / ".claude/commands/ours.md").is_file()


def test_the_framework_root_projects_its_own_skills():
    """The root runs the skills every workspace runs, sourced from the
    templates, with no retired form left beside them."""
    for name in SHIPPED:
        src = _ROOT / "templates/skills" / name
        for dest in (".claude/skills", ".agents/skills", ".github/skills"):
            copy = _ROOT / dest / name
            assert skills_mod._tree_bytes(copy) == skills_mod._tree_bytes(src), \
                f"{dest}/{name}"
    for rel in RETIRED_FORMS:
        assert not (_ROOT / rel).exists(), rel


# ------------------------------------------------------------- codex watch


def _codex_watch():
    spec = importlib.util.spec_from_file_location(
        "codex_watch", _ROOT / "tools" / "codex-watch.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_codex_watcher_runs_from_the_a2a_skill(tmp_path):
    body = (_ROOT / "templates/skills/mdllm-a2a/SKILL.md").read_text(
        encoding="utf-8")
    assert "tools/codex-watch.py <role> <definition> [run]" in body
    assert (_ROOT / "tools" / "codex-watch.py").is_file()
    module = _codex_watch()
    args = argparse.Namespace(role="reviewer", definition="spec-loop", run=None)
    message = module.wake_message(args, "codex-x.log")
    assert "Read the mdllm-a2a skill" in message
    command = module.native_command(args)
    assert "watch" in command and "--exit-on-wake" in command
    # A Codex workspace gets the skill through the ordinary skill sync.
    target = _scaffold(tmp_path / "parent", harness_marker="codex")
    assert (target / ".agents/skills/mdllm-a2a/SKILL.md").read_bytes() == \
        (_ROOT / "templates/skills/mdllm-a2a/SKILL.md").read_bytes()
    assert not (target / ".agents/skills/mdllm-watch").exists()


def test_the_codex_watcher_refuses_a_missing_thread(tmp_path):
    env = {k: v for k, v in os.environ.items() if k != "CODEX_THREAD_ID"}
    run = subprocess.run(
        [sys.executable, str(_ROOT / "tools" / "codex-watch.py"),
         "reviewer", "spec-loop"], cwd=tmp_path, env=env,
        capture_output=True, text=True)
    assert run.returncode == 2
    assert "CODEX_THREAD_ID" in run.stderr
