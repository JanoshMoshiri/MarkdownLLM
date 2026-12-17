"""Phase 1 of the ``cowork-adapter`` plan: contract emission.

``session-start --contract`` injects the Tier-0 contract CONTENT — the
operative kernel, the entry file, and a reading list derived from the
filesystem at emission time — ahead of orientation. Injection, not
instruction: in a harness with no entry-file discovery, "go read the
contract" loses to the live request (field evidence 2026-08-08), and the
session gate's attestation would otherwise vouch for ritual, not contract.

Pinned here:

- the derived list cannot be short — a file added under ``skills/`` or
  ``prompts/`` appears with no other change (the 2026-08-08 authored-list
  failure made structural);
- emission is bounded with MARKED elision naming the on-disk path;
- the attestation records real contract emission with a third token the
  gate ignores (token 0 stays the freshness fact old attestations carry);
- the plain path is CHANNEL-AWARE (session-start-hardening Phase 2): on a
  direct channel it emits the kernel whole with an integrity trailer; on
  the runner channel (``MDLLM_LIFECYCLE_CHANNEL`` set — hook budgets are
  two orders of magnitude too small for a kernel) it defers loudly with
  the kernel's line count and digest, never a marked-but-partial kernel;
- the attestation carries a kernel token (whole/deferred/elided/absent);
  the gate surfaces ``elided`` as a non-blocking Warning in both modes.

Run: python -m pytest tools/tests/test_contract_emission.py -q
"""

import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import mdllm  # noqa: E402
from markdownllm.session import (  # noqa: E402
    CONTRACT_SECTION_CHARACTERS, SESSION_EVIDENCE_LEVELS,
    _emit_contract,
)


def _ns(**kw):
    import argparse
    defaults = {"contract": False}
    defaults.update(kw)
    return argparse.Namespace(**defaults)


def _git_repo(p: Path) -> None:
    p.mkdir(parents=True, exist_ok=True)
    subprocess.run(["git", "init", "-q"], cwd=p, check=True)
    subprocess.run(["git", "config", "user.email", "t@t"], cwd=p, check=True)
    subprocess.run(["git", "config", "user.name", "t"], cwd=p, check=True)


@pytest.fixture(scope="module")
def pristine(tmp_path_factory) -> Path:
    """One scaffolded domain reused by read-only tests."""
    parent = tmp_path_factory.mktemp("emission")
    _git_repo(parent)
    target = parent / "emission-domain"
    assert mdllm.cmd_scaffold(_ns(path=str(target), harness="claude")) == 0
    return target


@pytest.fixture()
def mutable(tmp_path) -> Path:
    """A scaffolded domain the test may mutate."""
    _git_repo(tmp_path)
    target = tmp_path / "emission-domain"
    assert mdllm.cmd_scaffold(_ns(path=str(target), harness="claude")) == 0
    return target


FW_ROOT = Path(mdllm.__file__).resolve().parents[1]


# ----------------------------------------------------------------- emission

def test_contract_precedes_orientation_and_carries_both_files(
        pristine, capsys):
    assert mdllm.cmd_session_start(
        _ns(path=str(pristine), contract=True)) == 0
    out = capsys.readouterr().out

    contract_at = out.index("MarkdownLLM — Tier-0 Contract (emitted)")
    kernel_at = out.index("Framework Operative Kernel")     # kernel CONTENT
    entry_at = out.index("## The entry file — `AGENTS.md`")
    ritual_at = out.index("MarkdownLLM — Session Start")
    assert contract_at < kernel_at < entry_at < ritual_at
    # The entry file arrives as content, not as a pointer: the scaffolded
    # AGENTS.md body is present verbatim past its heading.
    agents_body = (pristine / "AGENTS.md").read_text(encoding="utf-8")
    assert agents_body[-400:] in out
    # Step 1 stops instructing a read that emission already performed.
    assert "Already emitted above" in out


def test_plain_session_start_emits_kernel_on_direct_channel(
        pristine, capsys, monkeypatch):
    """Emission, not instruction: a direct CLI run (manual, Codex, any
    unbudgeted transcript channel) carries the kernel whole with the
    integrity trailer, and step 1 stops instructing the read."""
    monkeypatch.delenv("MDLLM_LIFECYCLE_CHANNEL", raising=False)
    assert mdllm.cmd_session_start(_ns(path=str(pristine))) == 0
    out = capsys.readouterr().out
    assert "Tier-0 Contract" not in out          # --contract stays its own mode
    assert "Framework Operative Kernel" in out   # kernel CONTENT landed
    assert "[kernel emitted whole —" in out      # integrity trailer present
    assert "Already emitted above" in out        # step 1 is not an instruction


def test_runner_channel_defers_kernel_loudly(pristine, capsys, monkeypatch):
    """The hook channel cannot carry the kernel (2,200-char budget); the
    runner marks itself and the emitter defers LOUDLY — line count and
    digest named so the follow-up read is checkable — rather than letting
    the structural bound cut the kernel mid-body (truncation marked is not
    landing)."""
    monkeypatch.setenv("MDLLM_LIFECYCLE_CHANNEL", "session-start")
    assert mdllm.cmd_session_start(_ns(path=str(pristine))) == 0
    out = capsys.readouterr().out
    assert out.startswith("# MarkdownLLM — Session Start")
    assert "## The operative kernel" not in out  # no partial kernel body
    assert "**Kernel NOT emitted** (hook channel budget)" in out
    assert "sha256" in out and "END TO END" in out


def test_kernel_mode_emits_only_the_kernel_block(pristine, capsys,
                                                 monkeypatch):
    """`--kernel` is the first half of a two-block injection (a slash
    command's `!` blocks are bounded one at a time, and the single emission
    sat 2.8k under that bound on 2026-10-17): the kernel with its trailer,
    no ritual, and no attestation — the ritual half attests."""
    monkeypatch.delenv("MDLLM_LIFECYCLE_CHANNEL", raising=False)
    assert mdllm.cmd_session_start(_ns(path=str(pristine), kernel=True)) == 0
    out = capsys.readouterr().out
    assert "Framework Operative Kernel" in out
    assert "[kernel emitted whole —" in out
    assert "MarkdownLLM — Session Start" not in out


def test_digest_mode_attests_a_separate_kernel(mutable, capsys, monkeypatch):
    """`--digest` is the second half: the ritual without the kernel body,
    step 1 naming the trailer to CHECK in the block before it (never a read
    to perform), and the attestation saying where the kernel went."""
    monkeypatch.delenv("MDLLM_LIFECYCLE_CHANNEL", raising=False)
    assert mdllm.cmd_session_start(_ns(path=str(mutable), digest=True)) == 0
    out = capsys.readouterr().out
    assert out.startswith("# MarkdownLLM — Session Start")
    assert "## The operative kernel" not in out
    assert "emitted in its own block" in out
    assert "sha256" in out and "integrity trailer" in out
    attest = _attest(mutable).strip()
    assert " kernel=separate" in attest
    assert " delivery=kernel-separate" in attest
    # A split emission is not a partial one: the strict gate stays clear.
    assert mdllm.cmd_validate(_ns(path=str(mutable), quiet=True)) == 0
    capsys.readouterr()


def test_split_modes_are_exclusive(pristine, capsys):
    assert mdllm.cmd_session_start(
        _ns(path=str(pristine), kernel=True, digest=True)) == 2
    assert mdllm.cmd_session_start(
        _ns(path=str(pristine), contract=True, digest=True)) == 2
    capsys.readouterr()


def test_derived_list_cannot_be_short(mutable, capsys):
    """A file landing under skills/ or prompts/ appears in the next emission
    with no other change — the list is derived, so it cannot drift."""
    (mutable / "prompts" / "zz-added-ritual.md").write_text(
        "# added after scaffold\n", encoding="utf-8")
    (mutable / "skills" / "zz-added").mkdir(parents=True)
    (mutable / "skills" / "zz-added" / "SKILL.md").write_text(
        "---\nname: zz-added\ndescription: Added after scaffold. Use when "
        "testing.\n---\n\n# added after scaffold\n", encoding="utf-8")

    assert mdllm.cmd_session_start(
        _ns(path=str(mutable), contract=True)) == 0
    out = capsys.readouterr().out
    assert "- `prompts/zz-added-ritual.md`" in out
    assert ("- `skills/zz-added/SKILL.md` — Added after scaffold. Use when "
            "testing.") in out
    # And every scaffold-delivered file is still there beside them.
    for existing in sorted(p.name for p in (mutable / "prompts").glob("*.md")):
        assert f"- `prompts/{existing}`" in out


def test_derived_list_shares_the_tier_routing_source(pristine, tmp_path):
    """The emission's list and the generated tier-routing block route the
    same files — one source, so a handoff derived from either cannot be
    short against the other."""
    from markdownllm.domain_kernel import (
        build_domain_kernel_blocks, routed_prompts, routed_skills,
        standard_skills)
    agents = (pristine / "AGENTS.md").read_text(encoding="utf-8")
    for skill in routed_skills(pristine):
        assert f"`skills/{skill}`" in agents
    for prompt in routed_prompts(pristine):
        assert f"`prompts/{prompt}`" in agents
    # A workspace is born with the framework's own skills (2026-12-17); the
    # block names each, and a skill added later is routed by the same source.
    born = [name for name, _ in standard_skills(pristine)]
    assert "done-flow" in born and "orient" in born and "mdllm-a2a" in born
    assert all(f"`{name}`" in agents for name in born)
    assert routed_prompts(pristine), "scaffold delivers prompts"
    (tmp_path / "skills" / "log-a-bug").mkdir(parents=True)
    (tmp_path / "skills" / "log-a-bug" / "SKILL.md").write_text(
        "---\nname: log-a-bug\ndescription: Log a bug.\n---\n\n# Log\n",
        encoding="utf-8")
    block = build_domain_kernel_blocks(tmp_path, {})["tier-routing"]
    assert "`log-a-bug`" in block and "Log a bug." not in block


# ------------------------------------------------------------------ bounds

def test_emission_is_bounded_with_marked_elision(mutable, capsys):
    agents = mutable / "AGENTS.md"
    original = agents.read_text(encoding="utf-8")
    agents.write_text(original + "\nX" * (CONTRACT_SECTION_CHARACTERS * 2),
                      encoding="utf-8")

    assert mdllm.cmd_session_start(
        _ns(path=str(mutable), contract=True)) == 0
    out = capsys.readouterr().out
    assert "[contract elided:" in out
    assert "read `AGENTS.md` in full" in out
    # The bound is real: the emitted entry-file section cannot exceed the
    # section budget plus its marker.
    entry_section = out.split("## The entry file — `AGENTS.md`")[1] \
                       .split("## Derived reading list")[0]
    assert len(entry_section) < CONTRACT_SECTION_CHARACTERS + 400


def test_missing_kernel_is_stated_not_papered_over(tmp_path):
    # A bare directory outside any framework: entry file missing too. The
    # emitter degrades to honest MISSING sections rather than crashing —
    # a bootstrap must be able to show a broken position truthfully.
    lines = _emit_contract(tmp_path)
    text = "\n".join(lines)
    assert "## The entry file — MISSING" in text
    assert "nothing governs this position" in text


# ----------------------------------------------------------- root position

def test_framework_root_position_emits_root_contract():
    lines = _emit_contract(FW_ROOT)
    text = "\n".join(lines)
    assert "Framework Operative Kernel" in text
    # The root's AGENTS.md is the entry file at this position.
    root_agents = (FW_ROOT / "AGENTS.md").read_text(encoding="utf-8")
    assert root_agents[:200] in text


# -------------------------------------------------------------- attestation

def _attest(domain: Path) -> str:
    gd = subprocess.run(["git", "rev-parse", "--git-dir"], cwd=domain,
                        capture_output=True, text=True).stdout.strip()
    return ((domain / gd).resolve() / "mdllm-attest").read_text(
        encoding="utf-8")


def test_attestation_marks_real_emission_and_gate_accepts_both(
        mutable, capsys, monkeypatch):
    monkeypatch.delenv("MDLLM_LIFECYCLE_CHANNEL", raising=False)
    # Plain ritual on a direct channel: kernel landed whole and the operative
    # contract is fingerprinted, without claiming the model read or applied it.
    assert mdllm.cmd_session_start(_ns(path=str(mutable))) == 0
    capsys.readouterr()
    plain = _attest(mutable).strip()
    assert " kernel=whole:" in plain
    assert " contract=" in plain
    assert " evidence=emitted" in plain
    assert " delivery=kernel-whole" in plain

    # Full emission records its delivery form separately.
    assert mdllm.cmd_session_start(
        _ns(path=str(mutable), contract=True)) == 0
    capsys.readouterr()
    emitted = _attest(mutable).strip()
    assert " contract=" in emitted
    assert " kernel=whole:" in emitted
    assert " delivery=full-contract" in emitted

    # The scaffolded domain declares session_gate: strict; token 0 stays the
    # freshness fact, so both attestation forms clear it.
    assert mdllm.cmd_validate(_ns(path=str(mutable), quiet=True)) == 0
    capsys.readouterr()


def test_contract_emission_writes_receipt_copy(mutable, capsys, monkeypatch):
    """A harness may preview-truncate a large emission (the 76.4 KB → ~2 KB
    Cowork case); the full emission is also written inside the git dir and
    named in-band, so receipt is one file read on any harness."""
    monkeypatch.delenv("MDLLM_LIFECYCLE_CHANNEL", raising=False)
    assert mdllm.cmd_session_start(
        _ns(path=str(mutable), contract=True)) == 0
    out = capsys.readouterr().out
    assert "[receipt: this emission is also on disk at" in out
    gd = subprocess.run(["git", "rev-parse", "--git-dir"], cwd=mutable,
                        capture_output=True, text=True).stdout.strip()
    copy = (mutable / gd).resolve() / "mdllm-contract-emission.md"
    assert copy.is_file()
    saved = copy.read_text(encoding="utf-8")
    assert "Framework Operative Kernel" in saved
    assert "MarkdownLLM — Session Start" in saved


def test_receipt_copy_contains_bytes_elided_from_the_transcript(
        mutable, capsys, monkeypatch):
    monkeypatch.delenv("MDLLM_LIFECYCLE_CHANNEL", raising=False)
    sentinel = "TAIL-ONLY-IN-FULL-RECEIPT"
    agents = mutable / "AGENTS.md"
    agents.write_text(
        agents.read_text(encoding="utf-8")
        + ("\nexpanded contract line" * CONTRACT_SECTION_CHARACTERS)
        + "\n" + sentinel + "\n",
        encoding="utf-8")
    assert mdllm.cmd_session_start(
        _ns(path=str(mutable), contract=True)) == 0
    out = capsys.readouterr().out
    assert "[contract elided:" in out
    assert sentinel not in out
    gd = subprocess.run(["git", "rev-parse", "--git-dir"], cwd=mutable,
                        capture_output=True, text=True).stdout.strip()
    saved = ((mutable / gd).resolve() / "mdllm-contract-emission.md").read_text(
        encoding="utf-8")
    assert sentinel in saved


def test_session_evidence_vocabulary_never_collapses_delivery_into_adherence():
    assert SESSION_EVIDENCE_LEVELS == (
        "emitted", "received-whole", "read-observed", "applied-evidence",
        "outcome-validated")


def test_runner_channel_attests_deferred_kernel(mutable, capsys, monkeypatch):
    monkeypatch.setenv("MDLLM_LIFECYCLE_CHANNEL", "session-start")
    assert mdllm.cmd_session_start(_ns(path=str(mutable))) == 0
    capsys.readouterr()
    assert " kernel=deferred" in _attest(mutable).strip()
    # Deferred is by design (the hook channel cannot carry the kernel) —
    # the strict gate stays clear.
    assert mdllm.cmd_validate(_ns(path=str(mutable), quiet=True)) == 0
    capsys.readouterr()


def test_elided_kernel_is_attested_and_warned_never_blocked(
        mutable, capsys, monkeypatch):
    """An emission whose kernel section hit the bound records kernel=elided,
    and the gate surfaces it as a WARNING in both modes — never a strict
    Error, because the remedy (read the named file in full) is evidence the
    floor cannot receive, and a commit-block the session cannot clear is a
    dead-end gate. The remote Cowork evidence (2026-08-19): a truncated
    emission cleared the timestamp-only gate unseen."""
    monkeypatch.delenv("MDLLM_LIFECYCLE_CHANNEL", raising=False)
    import markdownllm.session as session
    monkeypatch.setattr(session, "CONTRACT_SECTION_CHARACTERS", 200)
    assert mdllm.cmd_session_start(_ns(path=str(mutable))) == 0
    out = capsys.readouterr().out
    assert "[contract elided:" in out            # marked, naming the path
    assert "ELIDED" in out                       # step 1 says so loudly
    assert " kernel=elided" in _attest(mutable).strip()

    # The scaffolded domain declares strict; elided is a Warning, so the
    # exit code stays 0 (non-blocking) while the finding is printed.
    assert mdllm.cmd_validate(_ns(path=str(mutable), quiet=False)) == 0
    validate_out = capsys.readouterr().out
    assert "ELIDED kernel" in validate_out
