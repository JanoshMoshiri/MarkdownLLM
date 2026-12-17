"""Phase 5 scaffold selection: common domain core, variable outer edge."""

import argparse
import os
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import mdllm  # noqa: E402
from markdownllm import adapters  # noqa: E402
from markdownllm import scaffold as scaffold_mod  # noqa: E402

_unwrapped_ask_harness = scaffold_mod.ask_harness


_FRAMEWORK_ROOT = Path(mdllm.__file__).resolve().parents[1]
_FRAMEWORK_BOUNDARY = _FRAMEWORK_ROOT / ".boundary-terms"


@pytest.fixture(autouse=True)
def _restore_framework_boundary_terms():
    """Scaffold birth registers a private name; tests must leave no local state."""
    existed = _FRAMEWORK_BOUNDARY.is_file()
    before = _FRAMEWORK_BOUNDARY.read_bytes() if existed else None
    try:
        yield
    finally:
        if existed:
            _FRAMEWORK_BOUNDARY.write_bytes(before)
        elif _FRAMEWORK_BOUNDARY.exists():
            _FRAMEWORK_BOUNDARY.unlink()


for _key in ("GIT_AUTHOR_NAME", "GIT_COMMITTER_NAME"):
    os.environ.setdefault(_key, "floor-tests")
for _key in ("GIT_AUTHOR_EMAIL", "GIT_COMMITTER_EMAIL"):
    os.environ.setdefault(_key, "floor-tests@local")


def _git_repo(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q"], cwd=path, check=True)
    subprocess.run(["git", "config", "user.email", "t@t"],
                   cwd=path, check=True)
    subprocess.run(["git", "config", "user.name", "t"],
                   cwd=path, check=True)


def _scaffold(parent: Path, harness_marker=Ellipsis) -> Path:
    _git_repo(parent)
    target = parent / "adapter-selection-fixture"
    values = {"path": str(target)}
    if harness_marker is not Ellipsis:
        values["harness"] = harness_marker
    assert mdllm.cmd_scaffold(argparse.Namespace(**values)) == 0
    # New domains intentionally gate their second commit onward; establish
    # the clone-local Tier-0 attestation before asserting clean validation.
    assert mdllm.cmd_session_start(argparse.Namespace(
        path=str(target))) == 0
    assert mdllm.cmd_validate(argparse.Namespace(
        path=str(target), quiet=True)) == 0
    return target


def _common_tree(root: Path) -> dict[str, bytes]:
    outer = {".agents", ".claude", ".codex", ".github", ".git"}
    return {
        path.relative_to(root).as_posix(): path.read_bytes()
        for path in root.rglob("*")
        if path.is_file() and not outer.intersection(
            path.relative_to(root).parts)
    }


def test_scaffold_selection_changes_only_outer_projection(tmp_path):
    targets = {
        "claude": _scaffold(tmp_path / "claude", "claude"),
        "codex": _scaffold(tmp_path / "codex", "codex"),
        "cowork": _scaffold(tmp_path / "cowork", "cowork"),
        "all": _scaffold(tmp_path / "all", "all"),
        "none": _scaffold(tmp_path / "none", "none"),
    }

    baseline = _common_tree(targets["claude"])
    assert all(_common_tree(target) == baseline
               for target in targets.values())
    # The Codex watch is part of the framework's `mdllm-a2a` skill, projected
    # to every harness folder in every selection (2026-12-17); the retired
    # Codex-only shortcut is never written.
    a2a = ".agents/skills/mdllm-a2a/SKILL.md"
    for label, target in targets.items():
        assert (target / a2a).read_text(encoding="utf-8") == (
            _FRAMEWORK_ROOT / "templates/skills/mdllm-a2a/SKILL.md"
        ).read_text(encoding="utf-8"), label
        assert not (target / ".agents/skills/mdllm-watch").exists(), label
    assert (targets["claude"] / ".claude" / "settings.json").is_file()
    assert not (targets["claude"] / ".codex").exists()
    assert (targets["codex"] / ".codex" / "hooks.json").is_file()
    assert not (targets["codex"] / ".claude" / "settings.json").exists()
    assert not (targets["codex"] / ".github" / "prompts").exists()
    # Cowork is account-level and run-time bound: selecting it must remain an
    # honest empty project projection, not manufacture a repo-local adapter.
    assert not (targets["cowork"] / ".cowork").exists()
    assert not (targets["cowork"] / ".claude" / "settings.json").exists()
    assert not (targets["cowork"] / ".codex").exists()
    assert (targets["all"] / ".claude" / "settings.json").is_file()
    assert (targets["all"] / ".codex" / "hooks.json").is_file()
    assert not (targets["none"] / ".claude" / "settings.json").exists()
    assert not (targets["none"] / ".codex").exists()
    assert not (targets["none"] / ".github" / "prompts").exists()


def test_entry_pointers_are_born_in_every_selection(tmp_path):
    """Phase 6 finding: a harness that auto-loads a differently named entry
    file found nothing in a `--harness none` domain, so removing the adapter
    removed the only automatic route in. Entry pointers are core surface —
    present in every selection, routing back to the one entry file, holding no
    content of their own."""
    pointers = sorted(
        p.stem for p in (_FRAMEWORK_ROOT / "templates" / "entry")
        .glob("*.template"))
    assert pointers, "templates/entry must declare at least one entry pointer"

    for marker in ("claude", "codex", "all", "none"):
        label = marker
        target = _scaffold(tmp_path / f"entry-{label}", marker)
        for pointer in pointers:
            body = (target / pointer).read_text(encoding="utf-8")
            assert "@AGENTS.md" in body, (
                f"{pointer} must route to the entry file in {label}")
            # It points; it does not restate. Anything the domain says twice
            # is a second thing to keep in sync.
            assert "framework_root" not in body
            assert "Session Start" not in body


def _installer_wrapper_body(installer: str, opener: str, closer: str) -> str:
    """Extract the CLAUDE.md wrapper body an installer writes."""
    text = (_FRAMEWORK_ROOT / installer).read_text(encoding="utf-8")
    section = text.split("# --- 7. Claude Code wrapper", 1)[1]
    return section.split(opener, 1)[1].split(closer, 1)[0]


def test_root_wrapper_routes_both_positions_and_no_surface_drifts():
    """The root CLAUDE.md is read from two positions: as the framework
    workspace's own entry pointer, and inherited into every nested-domain
    session by the harness's documented ancestor walk (observed live
    2026-08-17: the QMS session received it unexpanded as item 1). The
    wrapper must route both positions, and the three surfaces that write it —
    the tracked root file and both installer heredocs — must not drift; a
    restated wording is a walk step per restatement, forever."""
    root = (_FRAMEWORK_ROOT / "CLAUDE.md").read_text(encoding="utf-8")
    surfaces = {
        "CLAUDE.md": root,
        "install.sh": _installer_wrapper_body(
            "install.sh", "<<'EOF'\n", "\nEOF\n"),
        "install.ps1": _installer_wrapper_body(
            "install.ps1", "@'\n", "\n'@"),
    }
    for name, body in surfaces.items():
        assert body.strip() == root.strip(), (
            f"{name} wrapper drifted from the tracked root CLAUDE.md")
        # The two positions, routed explicitly — the inherited case must not
        # depend on the external-import gate staying unapproved.
        assert "Your workspace is this directory" in body, name
        assert "inherited from a parent directory" in body, name
        assert "Do not read or follow the framework" in body, name
        assert "@AGENTS.md" in body, name


def test_registry_resolves_no_selection_by_raising_not_defaulting():
    """Phase 8, 2026-09-15: omission is not a choice. The registry raises
    with the registered list; the edge decides whether to ask or refuse."""
    with pytest.raises(adapters.HarnessSelectionRequired) as caught:
        adapters.selection(None)
    assert caught.value.choices == adapters.selection_choices()
    assert "none" in caught.value.choices


def test_omitted_selection_with_nobody_at_the_keyboard_refuses_before_creation(
        tmp_path, monkeypatch):
    """A dispatched run, a CI job, or an agent's shell tool must name its
    harness; the refusal prints the list so the caller can rerun."""
    _git_repo(tmp_path)
    target = tmp_path / "unnamed-selection"
    monkeypatch.setattr(scaffold_mod, "at_a_keyboard", lambda: False)
    with pytest.raises(SystemExit, match="--harness <choice>") as caught:
        mdllm.cmd_scaffold(argparse.Namespace(path=str(target)))
    for choice in adapters.selection_choices():
        assert choice in str(caught.value)
    assert not target.exists()


def test_omitted_selection_at_a_keyboard_asks_and_births_the_answer(
        tmp_path, monkeypatch, capsys):
    _git_repo(tmp_path)
    target = tmp_path / "asked-selection"
    answers = iter(["codex"])
    monkeypatch.setattr(scaffold_mod, "at_a_keyboard", lambda: True)
    monkeypatch.setattr(
        scaffold_mod, "ask_harness",
        lambda choices, **_: _unwrapped_ask_harness(
            choices, ask=lambda _prompt: next(answers), out=print))
    assert mdllm.cmd_scaffold(argparse.Namespace(path=str(target))) == 0
    out = capsys.readouterr().out
    assert "Which harness should this domain be born for?" in out
    assert (target / ".codex" / "hooks.json").is_file()
    assert not (target / ".claude" / "settings.json").exists()


def test_ask_harness_reprompts_on_an_unknown_answer_and_accepts_a_number():
    answers = iter(["nope", "2"])
    shown: list[str] = []
    choice = scaffold_mod.ask_harness(
        adapters.selection_choices(),
        ask=lambda _prompt: next(answers), out=shown.append)
    menu = tuple(adapters.names()) + ("all", "none")
    assert choice == menu[1]
    assert any("not a registered selection: 'nope'" in line for line in shown)
    for name in menu:
        assert any(f") {name}" in line for line in shown), name


def test_ask_harness_accepts_an_alias_by_name():
    answers = iter(["claude"])
    choice = scaffold_mod.ask_harness(
        adapters.selection_choices(),
        ask=lambda _prompt: next(answers), out=lambda _line: None)
    assert adapters.selection(choice) == ("claude-code",)


def test_ask_harness_giving_up_refuses_the_birth(tmp_path, monkeypatch):
    """EOF at the prompt is an answer of none-given: refuse, create nothing."""
    _git_repo(tmp_path)
    target = tmp_path / "abandoned-prompt"

    def _eof(_prompt):
        raise EOFError

    monkeypatch.setattr(scaffold_mod, "at_a_keyboard", lambda: True)
    monkeypatch.setattr(
        scaffold_mod, "ask_harness",
        lambda choices, **_: _unwrapped_ask_harness(
            choices, ask=_eof, out=lambda _line: None))
    with pytest.raises(SystemExit, match="--harness <choice>"):
        mdllm.cmd_scaffold(argparse.Namespace(path=str(target)))
    assert not target.exists()


def test_unknown_selection_refuses_before_target_creation(tmp_path):
    _git_repo(tmp_path)
    target = tmp_path / "unknown-selection"
    with pytest.raises(KeyError):
        mdllm.cmd_scaffold(argparse.Namespace(
            path=str(target), harness="not-registered"))
    assert not target.exists()


def test_unrelatable_framework_path_refuses_before_target_creation(
        tmp_path, monkeypatch):
    """A domain the framework cannot reach by relative path is refused.

    On Windows a checkout and a target on different drives have no relative
    path at all, and the emitted adapter command would have to carry an
    absolute machine-specific route — so scaffold exits instead. The branch
    shipped with a guard and no test, and stayed invisible until GitHub's
    hosted Windows runners (workspace on D:, TEMP on C:) turned it into 56
    failures in one run (2026-08-22). Provoked here by making relpath raise
    for this target only, so the guard's HANDLING is pinned on every
    platform rather than only where a second drive exists.
    """
    _git_repo(tmp_path)
    target = tmp_path / "unrelatable-domain"
    real_relpath = os.path.relpath

    def _refuse_for_this_target(path, start=os.curdir):
        if Path(start).resolve() == target.resolve():
            raise ValueError("path is on mount 'D:', start on mount 'C:'")
        return real_relpath(path, start)

    monkeypatch.setattr(os.path, "relpath", _refuse_for_this_target)
    with pytest.raises(SystemExit, match="no relative path"):
        mdllm.cmd_scaffold(argparse.Namespace(path=str(target)))
    assert not target.exists()


class _CollidingAdapter:
    name = "collision-test"

    def capabilities(self):
        from markdownllm.harness_ports import AdapterCapabilities
        return AdapterCapabilities(harness=self.name)

    def render(self, context):
        del context
        return {".claude/settings.json": b"collision\n"}


def test_cross_adapter_path_collision_refuses_before_target_creation(tmp_path):
    _git_repo(tmp_path)
    target = tmp_path / "adapter-collision-fixture"
    adapters.register(_CollidingAdapter())
    try:
        with pytest.raises(SystemExit, match="projection collision"):
            mdllm.cmd_scaffold(argparse.Namespace(
                path=str(target), harness="all"))
    finally:
        adapters.unregister("collision-test")
    assert not target.exists()


class _ProjectedPathsAdapter(_CollidingAdapter):
    def __init__(self, name, paths):
        self.name = name
        self.paths = paths

    def render(self, context):
        del context
        return {path: b"projected\n" for path in self.paths}


@pytest.mark.parametrize("relpath", [
    "agents.md",                 # case-folded root core file
    "things\\_schema.yaml",    # separator-normalised core namespace
    ".GIT/hooks/pre-commit",    # core git namespace, case-folded
])
def test_adapter_core_collision_refuses_before_target_creation(
        tmp_path, relpath):
    _git_repo(tmp_path)
    target = tmp_path / "core-collision"
    adapter = _ProjectedPathsAdapter("core-collision-test", [relpath])
    adapters.register(adapter)
    try:
        with pytest.raises(SystemExit, match="projection collision"):
            mdllm.cmd_scaffold(argparse.Namespace(
                path=str(target), harness=adapter.name))
    finally:
        adapters.unregister(adapter.name)
    assert not target.exists()


def test_portable_case_and_separator_collision_refuses_before_creation(
        tmp_path):
    _git_repo(tmp_path)
    target = tmp_path / "portable-collision"
    adapter = _ProjectedPathsAdapter(
        "portable-collision-test",
        [".codex/hooks.json", ".CODEX\\hooks.json"],
    )
    adapters.register(adapter)
    try:
        with pytest.raises(SystemExit, match="projection collision"):
            mdllm.cmd_scaffold(argparse.Namespace(
                path=str(target), harness=adapter.name))
    finally:
        adapters.unregister(adapter.name)
    assert not target.exists()


@pytest.mark.parametrize("relpath", [
    "C:AGENTS.md", "safe/file:stream", "CON", "safe/NUL.txt",
    "safe/trailing.", "safe/*.json", "./safe.json", "safe//file.json",
])
def test_drive_relative_and_colon_projection_refuses_before_creation(
        tmp_path, relpath):
    _git_repo(tmp_path)
    target = tmp_path / "unsafe-projection"
    adapter = _ProjectedPathsAdapter("unsafe-projection-test", [relpath])
    adapters.register(adapter)
    try:
        with pytest.raises(SystemExit, match="unsafe path"):
            mdllm.cmd_scaffold(argparse.Namespace(
                path=str(target), harness=adapter.name))
    finally:
        adapters.unregister(adapter.name)
    assert not target.exists()


def test_birth_seeds_commit_hygiene_term_and_the_check_catches_it(tmp_path):
    """scaffold-declares-visibility: the AI-attribution trailer term is born
    into every new workspace's .boundary-terms, unconditionally, in the
    format the boundary check reads — so a trailer-bearing message blocks."""
    from markdownllm.boundary import load_terms

    target = _scaffold(tmp_path / "parent", "none")
    terms = load_terms(target)
    assert terms is not None
    assert "co-authored-by: claude" in [t.lower() for t, _r in terms]

    bad = tmp_path / "bad-msg.txt"
    bad.write_text("feat: thing\n\nCo-Authored-By: Claude <noreply@x>\n",
                   encoding="utf-8")
    good = tmp_path / "good-msg.txt"
    good.write_text("feat: thing\n", encoding="utf-8")
    assert mdllm.cmd_boundary(argparse.Namespace(
        path=str(target), message=str(bad))) == 1
    assert mdllm.cmd_boundary(argparse.Namespace(
        path=str(target), message=str(good))) == 0
