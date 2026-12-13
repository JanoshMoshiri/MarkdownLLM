"""Replay the gate's two rules over every answered cue at the framework root.

Acceptance check 3 of `things/plans/cue-at-creation.md` (an acceptance
script, not a unit test). For every answered cue — the live ones and the
ones archived into git (`things/_archive.yaml`, read with
`git show <archived_from>:<path>`) — take the commit pair the cue was raised
for and ask the gate's two rules of the cue's subject across that pair:

- rule 1, a claim moved: the subject is a definition surface and a body line
  was lost or replaced (or a line added inside a kernel block);
- rule 2, a thing closed: the subject was live before and is not after, while
  a live thing after still points at it.

The pair is the commit that added the cue file and its parent, when the
subject changed in that commit (the gate era: the cue rides with the
change). Otherwise it is the cue's `raised_at` commit and its parent, when the
subject changed there (the sweep era: `cues --raise` pinned the modifying
commit). A cue whose subject changed in neither pair is unclassifiable and is
reported as such.

Run from the framework root:
    .venv/Scripts/python.exe evidence/cue-at-creation-replay.py
"""

from __future__ import annotations

import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import yaml  # noqa: E402

from markdownllm.model import load_schema, scan  # noqa: E402
from markdownllm.repository_view import RepositoryView  # noqa: E402
from markdownllm.touchpoints import (  # noqa: E402
    DEFINITION_SURFACE_TYPES, claim_moved, closed_under_live_work, is_live)

# The known real catches the plan names (section 7, acceptance 3), as
# (subject, cue created) — and the one known drop.
KNOWN_CATCHES = [
    ("standing-watch-specification", "2026-09-26", 1),
    ("standing-watch-specification", "2026-10-15", 1),
    ("standing-watch-specification", "2026-12-05", 1),
    ("operator-guide", "2026-09-22", 1),
    ("coherence-mechanism-build", "2026-12-07", 2),
    ("floor-structure-residue", "2026-12-07", 2),
    ("session-start-hardening", "2026-12-07", 2),
    ("cue-carrier", "2026-12-07", 2),
]
KNOWN_DROP = ("closed-loop-operating-state", "2026-09-24")
GIT_GATE_FAMILY_DAY = "2026-12-02"


def git(*args: str, check: bool = False) -> str | None:
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True)
    if r.returncode != 0:
        if check:
            raise RuntimeError(r.stderr.decode("utf-8", "replace"))
        return None
    return r.stdout.decode("utf-8", "replace").replace("\r\n", "\n")


def frontmatter(text: str) -> dict:
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---", 4)
    if end == -1:
        return {}
    try:
        meta = yaml.safe_load(text[4:end]) or {}
    except yaml.YAMLError:
        return {}
    return meta if isinstance(meta, dict) else {}


def answered_cues() -> list[dict]:
    out = []
    for p in sorted((ROOT / "things").rglob("*.md")):
        text = p.read_text(encoding="utf-8", errors="replace").replace("\r\n", "\n")
        meta = frontmatter(text)
        if meta.get("type") == "cue" and meta.get("status") == "answered":
            out.append({"meta": meta, "path": p.relative_to(ROOT).as_posix(),
                        "where": "live"})
    register = yaml.safe_load((ROOT / "things" / "_archive.yaml").read_text(
        encoding="utf-8")) or {}
    for row in register.get("archived") or []:
        if row.get("type") != "cue":
            continue
        text = git("show", f"{row['archived_from']}:{row['path']}")
        if text is None:
            continue
        meta = frontmatter(text)
        if meta.get("status") == "answered":
            out.append({"meta": meta, "path": row["path"], "where": "archived"})
    return out


_added: dict[str, str | None] = {}


def adding_commit(path: str) -> str | None:
    if path not in _added:
        log = git("log", "--diff-filter=A", "--format=%H", "--", path) or ""
        shas = log.split()
        _added[path] = shas[-1] if shas else None
    return _added[path]


def subject_path(subject: str, sha: str) -> str | None:
    hits = git("grep", "-l", "-E", f"^id: {re.escape(subject)}\\s*$", sha,
               "--", "*.md") or ""
    paths = [h.split(":", 1)[1] for h in hits.splitlines() if ":" in h]
    paths = [p for p in paths if not p.startswith(("examples/", "domain/",
                                                   "templates/", "tools/"))]
    return sorted(paths, key=len)[0] if paths else None


def side(sha: str, path: str | None) -> str | None:
    return git("show", f"{sha}:{path}") if path else None


_schemas: dict[str, dict | None] = {}
_corpora: dict[str, object] = {}


def schema_at(sha: str):
    if sha not in _schemas:
        try:
            _schemas[sha] = load_schema(ROOT, RepositoryView.commit(ROOT, sha))
        except Exception:
            _schemas[sha] = None
    return _schemas[sha]


def corpus_at(sha: str):
    if sha not in _corpora:
        _corpora[sha], _ = scan(ROOT, RepositoryView.commit(ROOT, sha))
    return _corpora[sha]


def pair_for(cue: dict) -> tuple[str, str, str] | None:
    """(parent, commit, era) where the subject changed, or None."""
    subject = str(cue["meta"].get("subject") or "")
    candidates = []
    added = adding_commit(cue["path"])
    if added:
        candidates.append((added, "gate-era"))
    pin = str(cue["meta"].get("raised_at") or "").strip()
    if pin:
        full = git("rev-parse", "--verify", "-q", f"{pin}^{{commit}}")
        if full:
            candidates.append((full.strip(), "raised_at"))
    for sha, era in candidates:
        parent = git("rev-parse", "--verify", "-q", f"{sha}^")
        if not parent:
            continue
        parent = parent.strip()
        before_path = subject_path(subject, parent)
        after_path = subject_path(subject, sha)
        if before_path is None or after_path is None:
            continue
        if side(parent, before_path) != side(sha, after_path):
            return parent, sha, era
    return None


def classify(cue: dict) -> dict:
    subject = str(cue["meta"].get("subject") or "")
    rec = {"subject": subject, "created": str(cue["meta"].get("created") or ""),
           "verdict": str(cue["meta"].get("verdict") or ""), "rule": None,
           "era": None, "id": str(cue["meta"].get("id") or "")}
    pair = pair_for(cue)
    if pair is None:
        rec["era"] = "unclassifiable"
        return rec
    parent, sha, era = pair
    rec["era"] = era
    before = side(parent, subject_path(subject, parent)) or ""
    after = side(sha, subject_path(subject, sha)) or ""
    after_meta, before_meta = frontmatter(after), frontmatter(before)
    typ = str(after_meta.get("type") or before_meta.get("type") or "")
    if typ in DEFINITION_SURFACE_TYPES and claim_moved(before, after, typ):
        rec["rule"] = 1
        return rec
    if typ in {"cue", "index"}:
        return rec
    if is_live(schema_at(parent), before_meta) and not is_live(schema_at(sha), after_meta):
        corpus = corpus_at(sha)
        thing = next((t for t in corpus.things if t.id == subject), None)
        if thing is not None and closed_under_live_work(corpus, thing, before_meta):
            rec["rule"] = 2
    return rec


def main() -> int:
    cues = answered_cues()
    recs = [classify(c) for c in cues]
    eras = Counter(r["era"] for r in recs)
    classifiable = [r for r in recs if r["era"] != "unclassifiable"]
    kept = [r for r in classifiable if r["rule"]]
    by_rule = Counter(r["rule"] for r in kept)
    inflection = [r for r in classifiable if r["verdict"] == "inflection"]
    print("# Cue-at-creation replay")
    print(f"- answered cues: {len(cues)} "
          f"({sum(1 for c in cues if c['where'] == 'archived')} archived, "
          f"{sum(1 for c in cues if c['where'] == 'live')} live)")
    print(f"- classifiable: {len(classifiable)} "
          f"(gate-era pair {eras['gate-era']}, raised_at pair {eras['raised_at']}); "
          f"unclassifiable: {eras['unclassifiable']}")
    print(f"- kept: {len(kept)} of {len(classifiable)} "
          f"({100 * len(kept) / max(1, len(classifiable)):.0f}%) — rule 1: "
          f"{by_rule[1]}, rule 2: {by_rule[2]}; dropped: "
          f"{len(classifiable) - len(kept)}")
    print(f"- inflection verdicts among the classifiable: {len(inflection)}, "
          f"kept {sum(1 for r in inflection if r['rule'])}")
    print("\n## Known catches")
    for subject, day, rule in KNOWN_CATCHES:
        hits = [r for r in recs if r["subject"] == subject and r["created"] == day]
        if not hits:
            print(f"- `{subject}` {day}: NO CUE FOUND")
            continue
        for r in hits:
            got = (f"kept by rule {r['rule']}" if r["rule"] else
                   f"DROPPED ({r['era']})")
            flag = "" if r["rule"] == rule else f" — expected rule {rule}"
            print(f"- `{subject}` {day} ({r['id']}): {got}{flag}")
    print(f"\n## The {GIT_GATE_FAMILY_DAY} family (inflection verdicts that day)")
    for r in recs:
        if r["created"] == GIT_GATE_FAMILY_DAY and r["verdict"] == "inflection":
            got = f"kept by rule {r['rule']}" if r["rule"] else f"DROPPED ({r['era']})"
            print(f"- `{r['subject']}` ({r['id']}): {got}")
    print("\n## The known drop")
    for r in recs:
        if (r["subject"], r["created"]) == KNOWN_DROP:
            got = f"kept by rule {r['rule']}" if r["rule"] else f"dropped ({r['era']})"
            print(f"- `{r['subject']}` {r['created']} ({r['id']}): {got}")
    print("\n## Dropped inflection verdicts")
    for r in sorted(inflection, key=lambda r: (r["created"], r["subject"])):
        if not r["rule"]:
            print(f"- {r['created']} `{r['subject']}` ({r['id']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
