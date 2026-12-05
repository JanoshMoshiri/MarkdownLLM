"""Codex Cloud distribution edge; separate from project lifecycle hooks."""
from __future__ import annotations

import json
import shlex
from pathlib import Path, PurePosixPath
from ..cloud_bootstrap import framework_path, primary_spec, repo_name


def settings(config) -> dict[str, str]:
    if config.get("layout") == "siblings":
        base = PurePosixPath(config["workspace_directory"])
        primary = base / repo_name(primary_spec(config)["repo"])
        framework = framework_path(config, primary)
        start_args = [str(framework / ".venv/bin/python"), str(framework / "tools/mdllm.py"),
                      "cloud", "start", str(primary)]
        if primary_spec(config)["kind"] == "repository":
            start_args += ["--repository", "<domain-name>"]
        return {
            "repository": primary_spec(config)["repo"],
            "framework_repository": config["framework_repo"],
            "framework_commit": config["framework_commit"],
            "install_script": f"cd {shlex.quote(str(primary))} && bash .codex/cloud/bootstrap.sh",
            "start_command": shlex.join(start_args),
            "start_skill": "START.md",
        }
    return {
        "repository": primary_spec(config)["repo"],
        "workspace_directory": config["workspace_directory"],
        "setup_mode": "Manual",
        "setup_command": "bash .codex/cloud/bootstrap.sh",
        "maintenance_command": "bash .codex/cloud/bootstrap.sh maintenance",
        "agent_internet": "Enable GitHub HTTPS for agent-time probe, fetch or publication; setup already has network",
    }


def artifacts(source_root: Path, config) -> dict[str, bytes]:
    templates = source_root / "templates" / "codex-cloud"
    result = {
        ".codex/cloud/environment.json": (json.dumps(config, indent=2) + "\n").encode(),
        ".codex/cloud/bootstrap.py": (source_root / "tools/markdownllm/cloud_bootstrap.py").read_text(encoding="utf-8").encode(),
        ".agents/skills/configure-codex-cloud/SKILL.md": (source_root / ".agents/skills/configure-codex-cloud/SKILL.md").read_text(encoding="utf-8").encode(),
    }
    files = [
        ("bootstrap.sh.template", ".codex/cloud/bootstrap.sh"),
    ]
    if config.get("layout") == "siblings":
        files += [("SETUP-siblings.md.template", ".codex/cloud/SETUP.md"),
                  ("START.md.template", ".codex/cloud/START.md")]
    else:
        files.append(("SETUP.md.template", ".codex/cloud/SETUP.md"))
    for source, target in files:
        text = (templates / source).read_text(encoding="utf-8")
        for key, value in settings(config).items():
            text = text.replace("{{" + key + "}}", value)
        result[target] = text.encode("utf-8")
    return result
