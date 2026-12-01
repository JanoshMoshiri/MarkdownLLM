"""Shared corpus-construction and CLI-invocation harness for floor tests.

Extracted from test_mdllm.py (floor-structure-residue item 4, sprint 2) so
the monolith can be decomposed: every test file builds corpora, invokes the
CLI, and reads findings through these helpers instead of importing them from
another test file.
"""

import datetime as _dt
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

# Fixtures that age must be dated RELATIVE to the run, never literally.
# Several floor sensors key on elapsed time — quarantine fires an Info at
# >30 days unverified — so a hardcoded `created` turns any "no findings"
# assertion into a time bomb: green in review, red in CI weeks later with a
# diff that implicates the code rather than the fixture. One did exactly
# that on 2026-08-16, thirty-one days after the date it was written with.
RECENT = (_dt.date.today() - _dt.timedelta(days=1)).isoformat()

# The other cure for the same defect, for fixtures that keep literal dates:
# pin the floor's "today" (markdownllm/clock.py, `MDLLM_TODAY`) to a fixed
# day near them, so every age rule the tool applies measures from that day,
# not from the calendar. Fixture dates in this suite sit in 2026-01..08; this
# day is after them and inside every interval the rules use (30/60/120 days)
# for the 2026-08-01 fixtures. Git commit dates stay real — they are always
# later than the pin, so a commit a test makes reads as "touched today", which
# is what it is. (floor-tests-are-calendar-proof; on 2026-11-29 a fixture
# dated 2026-08-01 aged past the reckoning's 120-day promotion rule.)
FIXED_TODAY = "2026-08-15"


def pin_today(monkeypatch, day: str = FIXED_TODAY) -> _dt.date:
    """Fix the floor's today for one test; returns it as a date."""
    from markdownllm.clock import TODAY_ENV
    monkeypatch.setenv(TODAY_ENV, day)
    return _dt.date.fromisoformat(day)

import mdllm  # noqa: E402

# Tests that commit (scaffold's nested repo, hook execution) must not depend
# on the machine's global git identity — CI runners and sandboxes have none.
# (portability-claims-need-execution-tests, applied to the test suite itself.)
for _k in ("GIT_AUTHOR_NAME", "GIT_COMMITTER_NAME"):
    os.environ.setdefault(_k, "floor-tests")
for _k in ("GIT_AUTHOR_EMAIL", "GIT_COMMITTER_EMAIL"):
    os.environ.setdefault(_k, "floor-tests@local")


def _git_supports_hook_run() -> bool:
    import re as _re
    import subprocess as _sp
    out = _sp.run(["git", "--version"], capture_output=True, text=True)
    m = _re.search(r"(\d+)\.(\d+)", out.stdout or "")
    return bool(m) and (int(m.group(1)), int(m.group(2))) >= (2, 36)


def thing_text(fm: str, body: str = "# Title\n\nBody text.\n") -> str:
    return f"---\n{fm.strip()}\n---\n\n{body}"


def write(root: Path, rel: str, text: str) -> Path:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


def scan(root: Path):
    corpus, findings = mdllm.scan(root)
    return corpus, findings


def all_findings(root: Path):
    corpus, findings = scan(root)
    for t in corpus.things:
        findings.extend(mdllm.validate_level1(t, corpus.schema))
    findings.extend(mdllm.validate_level2(corpus))
    findings.extend(mdllm.validate_level3(corpus))
    return findings


def messages(findings, severity=None):
    return [f.message for f in findings if severity in (None, f.severity)]


GOOD = """\
id: alpha
type: task
status: in-progress
created: 2026-06-01
"""


def _ns(**kw):
    from types import SimpleNamespace
    return SimpleNamespace(**kw)


def _git_repo(tmp_path):
    import subprocess
    subprocess.run(["git", "init", "-q"], cwd=tmp_path, check=True)
    subprocess.run(["git", "config", "user.email", "t@t"], cwd=tmp_path, check=True)
    subprocess.run(["git", "config", "user.name", "t"], cwd=tmp_path, check=True)


def _git_commit(root, msg):
    import subprocess as sp
    sp.run(["git", "add", "-A"], cwd=root, check=True)
    sp.run(["git", "commit", "-q", "-m", msg], cwd=root, check=True)


def _git_short(root):
    import subprocess as sp
    return sp.run(["git", "rev-parse", "--short", "HEAD"], cwd=root,
                  capture_output=True, text=True).stdout.strip()


def _sync_git(cwd, *args):
    import subprocess
    return subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t",
                           *args], cwd=cwd, capture_output=True, text=True)


def _trust_mcp_entry(consumer, server, entry):
    """Tests that exercise a route grant the exact clone-local declaration.

    The security regression tests live in test_external_trust.py; the legacy
    membrane tests below are trusted-happy-path tests and say so explicitly.
    """
    import subprocess as sp
    if not (consumer / ".git").exists():
        sp.run(["git", "init", "-q"], cwd=consumer, check=True)
    decision = mdllm.LocalExternalTrustPolicy().evaluate(consumer, server, entry)
    mdllm.grant_external_trust(
        consumer, server, entry,
        [p.value for p in mdllm.required_capabilities(entry)],
        decision.entry_hash)


def _consumer_with_import(con, source_domain, source_id, pin, server_cfg,
                          body="# Imported Spec\n\nQuarantined.\n"):
    import json
    write(con, ".mcp.json", json.dumps({"mcpServers": {source_domain: server_cfg}}))
    write(con, "things/imported.md", thing_text(
        f"id: imported-spec\ntype: external-spec\nstatus: ingested\ncreated: 2026-06-02\n"
        f"origin: external\nverified: false\nsource_domain: {source_domain}\n"
        f"source_id: {source_id}\nsource_commit: {pin}",
        body))
    _trust_mcp_entry(con, source_domain, server_cfg)
