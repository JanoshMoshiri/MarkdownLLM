"""Derived indexes merge without a hand: the mdllm-index driver + the
pre-commit merge leg.

Before this, every merge of an agent branch conflicted in `things/_index/*`
and was settled by hand: take one side, rebuild twice, stage. Now
`.gitattributes` names `merge=mdllm-index` for the indexes, `install-hook`
registers that driver (keep one side) in local git config, and the
pre-commit hook regenerates the deployed indexes from the staged merge result
while MERGE_HEAD exists. The drift check itself is unchanged: an index that
is stale on an ordinary commit still refuses.

The cases commit for real, through the hooks `install-hook` writes, in a
scratch workspace. Network is never touched.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from markdownllm.indexes import INDEX_FILES, rebuild_indexes  # noqa: E402
from markdownllm.scaffold import (  # noqa: E402
    MERGE_DRIVER, MERGE_DRIVER_COMMAND, install_hook, uninstall_hook)

from corpus_harness import (  # noqa: E402
    _git_supports_hook_run, _sync_git, thing_text, write)

FW_ROOT = Path(__file__).resolve().parents[2]
MDLLM = FW_ROOT / "tools" / "mdllm.py"
SIGNALS = list(INDEX_FILES)

pytestmark = pytest.mark.skipif(
    not _git_supports_hook_run(),
    reason="git too old to run the installed hooks reliably")

ATTRIBUTES = "things/_index/*.md merge=mdllm-index\n"


def _git(root: Path, *args: str) -> subprocess.CompletedProcess:
    result = _sync_git(root, *args)
    assert result.returncode == 0, (args, result.stdout, result.stderr)
    return result


def _run(root: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *args], cwd=root, capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=300)


def _out(result: subprocess.CompletedProcess) -> str:
    return (result.stdout or "") + (result.stderr or "")


def _index_check(root: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(MDLLM), "index", str(root), "check"],
        capture_output=True, text=True, encoding="utf-8", errors="replace")


def _note(note_id: str, links: list[str]) -> str:
    meta = {"id": note_id, "type": "note", "status": "active",
            "created": "2026-12-01"}
    if links:
        meta["linked_things"] = [{"id": t, "relation": "references"}
                                 for t in links]
    return thing_text(yaml.safe_dump(meta, sort_keys=False),
                      body=f"# {note_id}\n\nBody.\n")


def _add_note(root: Path, note_id: str, links: list[str]) -> None:
    """Change things AND their indexes, then commit through the floor — what
    every agent branch does."""
    write(root, f"things/{note_id}.md", _note(note_id, links))
    rebuild_indexes(root, SIGNALS)
    _git(root, "add", "-A")
    done = _run(root, "commit", "-q", "-m", f"create: {note_id}")
    assert done.returncode == 0, _out(done)


@pytest.fixture
def workspace(tmp_path: Path) -> Path:
    root = tmp_path / "domain" / "scratch-workspace"
    root.mkdir(parents=True)
    _git(root, "init", "-q", "-b", "main")
    _git(root, "config", "user.email", "fixture@example.com")
    _git(root, "config", "user.name", "fixture")
    write(root, "AGENTS.md", "---\nname: scratch\n---\n\n# Scratch workspace\n")
    write(root, ".gitattributes", ATTRIBUTES)
    write(root, "things/_schema.yaml", yaml.safe_dump({
        "schema_version": 1, "domain": "merge-scratch",
        "types": {"note": {"statuses": ["active", "archived"],
                           "terminal_statuses": ["archived"]}},
    }, sort_keys=False))
    write(root, "things/anchor.md", _note("anchor", []))
    rebuild_indexes(root, SIGNALS)  # all four deployed
    install_hook(root)
    _git(root, "add", "-A")
    seeded = _run(root, "commit", "-q", "-m", "create: the scratch workspace")
    assert seeded.returncode == 0, _out(seeded)
    return root


def _diverge(root: Path) -> None:
    """Two branches that each add a thing and rebuild every index."""
    _git(root, "checkout", "-q", "-b", "agent")
    _add_note(root, "from-agent", ["anchor"])
    _git(root, "checkout", "-q", "main")
    _add_note(root, "from-main", ["anchor"])


def test_install_registers_the_driver_in_local_config(workspace):
    got = _git(workspace, "config", "--local", "--get",
               f"merge.{MERGE_DRIVER}.driver").stdout.strip()
    assert got == MERGE_DRIVER_COMMAND
    attr = _git(workspace, "check-attr", "merge",
                "things/_index/schema.md").stdout
    assert attr.strip().endswith(f"merge: {MERGE_DRIVER}")


def test_without_the_driver_the_indexes_still_conflict(workspace):
    # The premise: this is the conflict every merge used to hit.
    _git(workspace, "config", "--local", "--remove-section",
         f"merge.{MERGE_DRIVER}")
    _diverge(workspace)
    merged = _run(workspace, "merge", "--no-ff", "--no-commit", "agent")
    assert merged.returncode != 0
    assert "CONFLICT" in _out(merged) and "things/_index/" in _out(merged)
    _run(workspace, "merge", "--abort")


def test_a_no_commit_merge_has_no_conflict_and_commits_fresh_indexes(workspace):
    _diverge(workspace)
    merged = _run(workspace, "merge", "--no-ff", "--no-commit", "agent")
    assert merged.returncode == 0, _out(merged)
    assert "CONFLICT" not in _out(merged)
    done = _run(workspace, "commit", "-q", "-m", "merge: agent")
    assert done.returncode == 0, _out(done)

    # The merge commit carries indexes equal to a fresh rebuild …
    check = _index_check(workspace)
    assert check.returncode == 0, _out(check)
    assert "DRIFT" not in _out(check)
    relationships = (workspace / "things/_index/relationships.md").read_text(
        encoding="utf-8")
    assert "from-agent --references--> anchor" in relationships
    assert "from-main --references--> anchor" in relationships
    # … and nothing was left behind unstaged.
    status = _git(workspace, "status", "--porcelain").stdout
    assert status.strip() == "", status
    # A rebuild of the committed state changes no body (only stamps).
    rebuild_indexes(workspace, SIGNALS)
    diff = _git(workspace, "diff", "-U0", "--", "things/_index").stdout
    changed = [ln for ln in diff.splitlines()
               if ln[:1] in "+-" and not ln.startswith(("+++", "---"))]
    assert all(ln[1:].startswith(("generated:", "generated_from:", "created:"))
               for ln in changed), changed


def test_a_merge_whose_other_files_conflict_regenerates_on_commit(workspace):
    _git(workspace, "checkout", "-q", "-b", "agent")
    write(workspace, "things/anchor.md",
          _note("anchor", []).replace("Body.", "Agent body."))
    _add_note(workspace, "from-agent", ["anchor"])
    _git(workspace, "checkout", "-q", "main")
    write(workspace, "things/anchor.md",
          _note("anchor", []).replace("Body.", "Main body."))
    _add_note(workspace, "from-main", ["anchor"])

    merged = _run(workspace, "merge", "--no-ff", "agent")
    assert merged.returncode != 0
    conflicts = _git(workspace, "diff", "--name-only",
                     "--diff-filter=U").stdout.split()
    assert conflicts == ["things/anchor.md"], conflicts  # never the indexes
    write(workspace, "things/anchor.md",
          _note("anchor", []).replace("Body.", "Merged body."))
    _git(workspace, "add", "things/anchor.md")
    done = _run(workspace, "commit", "-q", "--no-edit")
    assert done.returncode == 0, _out(done)
    check = _index_check(workspace)
    assert check.returncode == 0, _out(check)


def test_the_drift_check_still_refuses_a_stale_index(workspace):
    # An auto-committed merge runs no commit hook at all (git's own rule), so
    # it can land the kept side stale — and the very next ordinary commit is
    # refused by the unchanged drift check until the index is rebuilt.
    _diverge(workspace)
    merged = _run(workspace, "merge", "--no-ff", "-m", "merge: agent", "agent")
    assert merged.returncode == 0, _out(merged)
    assert _index_check(workspace).returncode == 1
    write(workspace, "things/later.md", _note("later", []))
    _git(workspace, "add", "-A")
    refused = _run(workspace, "commit", "-q", "-m", "create: later")
    assert refused.returncode != 0
    assert "DRIFT" in _out(refused) or "coherence" in _out(refused)
    rebuild_indexes(workspace, SIGNALS)
    _git(workspace, "add", "-A")
    done = _run(workspace, "commit", "-q", "-m", "create: later")
    assert done.returncode == 0, _out(done)


def test_one_rebuild_converges_over_an_unparseable_index(workspace):
    # Why the hand procedure rebuilt twice: index things are things, so the
    # schema index counts their own fields, and a conflict-marked index file
    # did not parse on the first pass. The rebuild now repeats to a fixed point.
    schema = workspace / "things/_index/schema.md"
    schema.write_text("<<<<<<< ours\nnot frontmatter\n=======\n>>>>>>> theirs\n",
                      encoding="utf-8")
    rebuild_indexes(workspace, SIGNALS)
    check = _index_check(workspace)
    assert check.returncode == 0, _out(check)


def test_staged_rebuild_never_deploys_an_index(workspace):
    (workspace / "things/_index/provenance.md").unlink()
    _git(workspace, "add", "-A")
    write(workspace, "things/extra.md", _note("extra", ["anchor"]))
    _git(workspace, "add", "-A")
    written = rebuild_indexes(workspace, SIGNALS, staged=True)
    assert "provenance" not in written
    assert not (workspace / "things/_index/provenance.md").exists()
    assert {"schema", "relationships"} <= set(written)
    staged = _git(workspace, "diff", "--cached", "--name-only").stdout
    assert "things/_index/relationships.md" in staged


def test_uninstall_removes_only_our_driver(workspace, tmp_path):
    uninstall_hook(workspace)
    gone = _run(workspace, "config", "--local", "--get",
                f"merge.{MERGE_DRIVER}.driver")
    assert gone.returncode != 0
    # An operator's own driver under the same name is never replaced.
    _git(workspace, "config", "--local", f"merge.{MERGE_DRIVER}.driver",
         "cat %B > %A")
    install_hook(workspace)
    kept = _git(workspace, "config", "--local", "--get",
                f"merge.{MERGE_DRIVER}.driver").stdout.strip()
    assert kept == "cat %B > %A"
    uninstall_hook(workspace)
    kept = _git(workspace, "config", "--local", "--get",
                f"merge.{MERGE_DRIVER}.driver").stdout.strip()
    assert kept == "cat %B > %A"
