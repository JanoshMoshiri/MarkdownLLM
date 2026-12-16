"""The done-flow skill is an offered template: scaffold installs it into a new
workspace, refresh only names it for an existing one, `skills add` copies it."""

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import mdllm  # noqa: E402
from markdownllm import skills as skills_mod  # noqa: E402
from markdownllm.model import parse_frontmatter  # noqa: E402

from test_scaffold_harness_selection import (  # noqa: E402,F401
    _restore_framework_boundary_terms, _scaffold)

_ROOT = Path(mdllm.__file__).resolve().parents[1]


def _make(tmp_path: Path) -> Path:
    return _scaffold(tmp_path / "parent", harness_marker="claude")


def test_template_is_a_valid_skill():
    meta, body, err = parse_frontmatter(
        (_ROOT / "templates/skills/done-flow/SKILL.md").read_text(encoding="utf-8"))
    assert not err
    assert meta["name"] == meta["id"] == "done-flow"
    assert meta["type"] == "skill"
    assert 0 < len(str(meta["description"])) <= 1024
    assert "thing.md" in body


def test_scaffold_installs_and_syncs_done_flow(tmp_path):
    target = _make(tmp_path)
    src = target / "skills/done-flow/SKILL.md"
    assert src.is_file()
    meta, _, err = parse_frontmatter(src.read_text(encoding="utf-8"))
    assert not err and meta["name"] == "done-flow"
    assert (target / ".claude/skills/done-flow/SKILL.md").is_file()
    assert not skills_mod.sync_skills(target, check=True).changed


def test_kernel_has_no_when_rule():
    kernel = (_ROOT / "kernel.md").read_text(encoding="utf-8")
    assert "**When:**" not in kernel
    assert "too big for this sitting" not in kernel
    assert "mdllm done agree" in kernel and "--dry-run" in kernel
    assert "too big for this sitting" not in (_ROOT / "thing.md").read_text(encoding="utf-8")


def _refresh(target: Path, capsys) -> str:
    text = (target / "AGENTS.md").read_text(encoding="utf-8")
    text = re.sub(r"(?m)^framework_version_seen:.*$",
                  "framework_version_seen: 0.0.1", text)
    (target / "AGENTS.md").write_text(text, encoding="utf-8", newline="\n")
    capsys.readouterr()
    mdllm.cmd_refresh(argparse.Namespace(path=str(target), seal=False))
    return capsys.readouterr().out


def test_refresh_offers_when_missing_and_is_silent_when_present(tmp_path, capsys):
    target = _make(tmp_path)
    assert "skill offered" not in _refresh(target, capsys)
    import shutil
    shutil.rmtree(target / "skills/done-flow")
    out = _refresh(target, capsys)
    assert "skill offered: `done-flow`" in out
    assert "mdllm skills add done-flow" in out
    assert not (target / "skills/done-flow").exists()  # never installed silently


def test_skills_add_copies_and_refuses_overwrite(tmp_path):
    import shutil
    import pytest
    target = _make(tmp_path)
    shutil.rmtree(target / "skills/done-flow")
    ns = argparse.Namespace(skills_action="add", name="done-flow",
                            path=str(target))
    assert skills_mod.cmd_skills(ns) == 0
    assert (target / "skills/done-flow/SKILL.md").is_file()
    assert (target / ".claude/skills/done-flow/SKILL.md").is_file()
    with pytest.raises(SystemExit):
        skills_mod.cmd_skills(ns)
