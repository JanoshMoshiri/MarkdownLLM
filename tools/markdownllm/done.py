"""Done files: one finite piece of work, its agreed test, and its cost.

A done file is any thing that carries a `test_of_done` block (thing.md →
Done Files). It is a shape, not a type: a workspace keeps it as a `plan`, a
ticket or its own type, and the floor recognises it by the block. Four body
sections — Done looks like, Test of done, Plan, Fold-ins — and a terminal
status that says finished or handed over.

    test_of_done:
      command: "pytest tests/test_export.py -q"   # one runnable command
      guards: [tests/test_export.py]               # files the command reads
      agreed: <full commit sha>                    # absent = proposed
      agreed_by: <the person who agreed it>

The guard has one rule: **the agreed test is the bytes at the agreed
commit.** Three readers enforce it, from the strongest:

- `mdllm done run` reads the command from the agreed commit, checks the
  guarded files against it, and refuses to record a pass on drift. Editing
  the test cannot produce a passing record (every harness, every hand).
- The Claude Code `pre-write` gate refuses the agent's own Write/Edit of a
  guarded file, of the agreed block or of the Test of done section, and of
  the agreement itself. The human's editor is not a tool call, so the
  person can still change the test; the agent cannot.
- `mdllm done check` reports drift on demand.

The way out for the agent is `mdllm done flag`: a dated stop-and-flag record
in the done file, for the person to rule on.
"""

from __future__ import annotations

import datetime as dt
import glob
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

from .model import Finding, is_terminal, parse_frontmatter, scan
from .yaml_loader import load_yaml

FIELD = "test_of_done"
SECTIONS = ("Done looks like", "Test of done", "Plan", "Fold-ins")
CLOSED_AS = ("finished", "handed-over")
FLAG_SECTION = "Stop-and-flag"
ENV_ACTIVE = "MDLLM_DONE"
SELECTION_GIT_PATH = "markdownllm/active-done"
EVIDENCE_DIR = "evidence/done-runs"
RELOAD_MARKER = "Active done file:"
SHA_RE = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
EMIT_LIMIT = 2400

SEV_ERROR, SEV_WARNING, SEV_INFO = "Error", "Warning", "Info"


# ------------------------------------------------------------------ reading

def _git(root: Path, *args: str, input_text: str | None = None,
         timeout: int = 30) -> subprocess.CompletedProcess | None:
    try:
        return subprocess.run(["git", *args], cwd=root, capture_output=True,
                              text=True, encoding="utf-8", errors="replace",
                              input=input_text, timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return None


def block(meta: dict | None) -> dict | None:
    """The `test_of_done` mapping, or None when the thing carries none."""
    if not isinstance(meta, dict):
        return None
    value = meta.get(FIELD)
    return value if isinstance(value, dict) else None


def guards_of(test: dict | None) -> list[str]:
    raw = (test or {}).get("guards") or []
    if isinstance(raw, str):
        raw = [raw]
    return [str(g).strip().replace("\\", "/") for g in raw
            if isinstance(g, (str, int)) and str(g).strip()]


def section(body: str, title: str) -> str | None:
    """The text under one `## title` heading (case-insensitive), up to the
    next level-2 heading; None when the heading is absent."""
    lines = body.splitlines()
    want = title.strip().lower()
    start = None
    for i, line in enumerate(lines):
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if not m:
            continue
        if start is not None:
            return "\n".join(lines[start:i]).strip()
        if m.group(1).strip().lower().startswith(want):
            start = i + 1
    if start is None:
        return None
    return "\n".join(lines[start:]).strip()


def guarded_part(text: str) -> tuple[str, str]:
    """What the gate protects in a done file's text: the block (canonical
    JSON) and the Test of done section. Unparseable text protects nothing it
    can name, so it compares as itself."""
    meta, body, error = parse_frontmatter(text)
    if error or meta is None:
        return ("<unparsed>", text)
    test = block(meta)
    canon = json.dumps(test, sort_keys=True, default=str) if test else ""
    return (canon, (section(body, "Test of done") or "").strip())


def agreement(text: str) -> tuple[str, str]:
    meta, _, _ = parse_frontmatter(text)
    test = block(meta) or {}
    return (str(test.get("agreed") or ""), str(test.get("agreed_by") or ""))


@dataclass
class DoneFile:
    id: str
    path: Path          # absolute
    rel: str            # POSIX, relative to the workspace root
    meta: dict
    body: str
    open: bool

    @property
    def test(self) -> dict:
        return block(self.meta) or {}

    @property
    def agreed(self) -> str:
        return str(self.test.get("agreed") or "")


def done_files(root: Path, corpus=None) -> list[DoneFile]:
    root = Path(root).resolve()
    if corpus is None:
        corpus, _ = scan(root)
    out = []
    for t in corpus.things:
        if not t.id or block(t.meta) is None:
            continue
        try:
            rel = t.path.resolve().relative_to(root).as_posix()
        except ValueError:
            rel = t.path.as_posix()
        out.append(DoneFile(t.id, t.path.resolve(), rel, t.meta, t.body,
                            not is_terminal(corpus.schema, t.meta)))
    return sorted(out, key=lambda d: d.rel)


def _selection_file(root: Path) -> Path | None:
    r = _git(root, "rev-parse", "--git-path", SELECTION_GIT_PATH)
    if r is None or r.returncode != 0 or not r.stdout.strip():
        return None
    p = Path(r.stdout.strip())
    return p if p.is_absolute() else (root / p)


def active(root: Path, corpus=None) -> tuple[DoneFile | None, str]:
    """The active done file and how it was chosen. Order: the `MDLLM_DONE`
    environment variable, this worktree's selection (`mdllm done use`), then
    the one open done file when there is exactly one."""
    files = done_files(root, corpus)
    by_id = {d.id: d for d in files}
    named = os.environ.get(ENV_ACTIVE, "").strip()
    if named:
        return by_id.get(named), f"named by ${ENV_ACTIVE}"
    sel = _selection_file(Path(root).resolve())
    if sel is not None and sel.is_file():
        chosen = sel.read_text(encoding="utf-8").strip()
        if chosen:
            return by_id.get(chosen), "chosen for this worktree (`mdllm done use`)"
    open_files = [d for d in files if d.open]
    if len(open_files) == 1:
        return open_files[0], "the only open done file"
    if open_files:
        return None, (f"{len(open_files)} open done files and none chosen — "
                      "`mdllm done use <id>`")
    return None, "no open done file"


# ---------------------------------------------------------------- the floor

def shape_findings(corpus, exists=None) -> list[Finding]:
    """Validation of the done-file shape (level 2, from `validate`).
    ``exists`` answers whether a workspace-relative path is in the view
    being validated; the working directory when not given."""
    findings: list[Finding] = []
    root = Path(corpus.root)
    if exists is None:
        exists = lambda rel: (root / rel).exists()  # noqa: E731
    for t in corpus.things:
        raw = t.meta.get(FIELD) if isinstance(t.meta, dict) else None
        if raw is None or not t.id:
            continue
        if not isinstance(raw, dict):
            findings.append(Finding(SEV_ERROR, t.id,
                            f"`{FIELD}` must be a mapping with a `command`"))
            continue
        command = raw.get("command")
        if not isinstance(command, str) or not command.strip():
            findings.append(Finding(SEV_ERROR, t.id,
                            f"`{FIELD}.command` must be one runnable command"))
        agreed = raw.get("agreed")
        if agreed is not None and not SHA_RE.match(str(agreed).strip().lower()):
            findings.append(Finding(SEV_ERROR, t.id,
                            f"`{FIELD}.agreed` must be the full commit id the "
                            "test was agreed at (`mdllm done agree`)"))
        if agreed and not str(raw.get("agreed_by") or "").strip():
            findings.append(Finding(SEV_WARNING, t.id,
                            f"`{FIELD}.agreed` without `agreed_by` — name the "
                            "person who agreed the test"))
        for g in guards_of(raw):
            if not exists(g):
                findings.append(Finding(SEV_WARNING, t.id,
                                f"`{FIELD}.guards` names `{g}`, which is not "
                                "in the workspace"))
        missing = [s for s in SECTIONS if section(t.body, s) is None]
        if missing:
            findings.append(Finding(SEV_WARNING, t.id,
                            "done file without the section(s) "
                            + ", ".join(f"`## {s}`" for s in missing)))
        closed = t.meta.get("closed_as")
        if closed is not None and str(closed) not in CLOSED_AS:
            findings.append(Finding(SEV_ERROR, t.id,
                            f"`closed_as` must be one of {', '.join(CLOSED_AS)}"))
        if is_terminal(corpus.schema, t.meta) and closed is None:
            findings.append(Finding(SEV_WARNING, t.id,
                            "a closed done file says how it closed — "
                            "`closed_as: finished` or `closed_as: handed-over`"))
    return findings


def drift(root: Path, d: DoneFile) -> list[str]:
    """How the test of done now differs from the bytes at the agreed commit.
    Empty when it does not; a not-yet-agreed test has nothing to drift from."""
    if not d.agreed:
        return []
    root = Path(root).resolve()
    top = _git(root, "rev-parse", "--show-toplevel")
    if top is None or top.returncode != 0:
        return ["not inside a git repository — the agreement cannot be read"]
    toplevel = Path(top.stdout.strip()).resolve()
    repo_rel = d.path.relative_to(toplevel).as_posix()
    shown = _git(root, "show", f"{d.agreed}:{repo_rel}")
    if shown is None or shown.returncode != 0:
        return [f"the agreed commit {d.agreed[:12]} does not hold `{d.rel}` — "
                "agree the test again at a commit that does"]
    then = shown.stdout
    now = d.path.read_text(encoding="utf-8")
    problems = []
    then_block, then_section = guarded_part(then)
    now_block, now_section = guarded_part(now)
    then_meta = parse_frontmatter(then)[0] or {}
    then_test = dict(block(then_meta) or {})
    now_test = dict(d.test)
    for key in ("agreed", "agreed_by"):   # the agreement names itself
        then_test.pop(key, None)
        now_test.pop(key, None)
    if json.dumps(then_test, sort_keys=True, default=str) != json.dumps(
            now_test, sort_keys=True, default=str):
        problems.append(f"the `{FIELD}` block in `{d.rel}` differs from the "
                        f"agreed commit {d.agreed[:12]}")
    if then_section != now_section:
        problems.append(f"the Test of done section of `{d.rel}` differs from "
                        f"the agreed commit {d.agreed[:12]}")
    for g in guards_of(then_test):
        r = _git(toplevel, "diff", "--quiet", d.agreed, "--",
                 (root / g).resolve().relative_to(toplevel).as_posix())
        if r is None or r.returncode not in (0, 1):
            problems.append(f"guarded `{g}` could not be compared with the "
                            "agreed commit")
        elif r.returncode == 1:
            problems.append(f"guarded `{g}` differs from the agreed commit "
                            f"{d.agreed[:12]}")
    return problems


# ------------------------------------------------------------ the write gate

def _resulting_text(tool: str, tool_input: dict, current: str | None
                    ) -> str | None:
    """The file text a Write/Edit/MultiEdit would leave, or None when it
    cannot be computed (the gate then judges by path alone)."""
    if tool == "Write" or "content" in tool_input:
        content = tool_input.get("content")
        return content if isinstance(content, str) else None
    if current is None:
        return None
    edits = tool_input.get("edits")
    if not isinstance(edits, list):
        edits = [tool_input]
    text = current
    for e in edits:
        if not isinstance(e, dict):
            return None
        old, new = e.get("old_string"), e.get("new_string")
        if not isinstance(old, str) or not isinstance(new, str):
            return None
        text = (text.replace(old, new) if e.get("replace_all")
                else text.replace(old, new, 1))
    return text


def _done_candidates(root: Path) -> list[Path]:
    """Files that may carry a `test_of_done` block — `git grep`, not a corpus
    scan: the gate runs on every write and must stay cheap."""
    r = _git(root, "grep", "-l", "--untracked", "-e", f"^{FIELD}:", "--",
             "*.md")
    if r is None or r.returncode not in (0, 1):
        return []
    return [(root / line.strip()).resolve()
            for line in r.stdout.splitlines() if line.strip()]


def guard_decision(root: Path, hook_input: str) -> tuple[bool, str]:
    """(allowed, reason) for one Write/Edit tool call."""
    root = Path(root).resolve()
    try:
        data = json.loads(hook_input) if hook_input.strip() else {}
    except ValueError:
        return True, ""
    if not isinstance(data, dict):
        return True, ""
    tool = str(data.get("tool_name") or "")
    tool_input = data.get("tool_input")
    if not isinstance(tool_input, dict):
        return True, ""
    raw_path = tool_input.get("file_path") or tool_input.get("notebook_path")
    if not isinstance(raw_path, str) or not raw_path:
        return True, ""
    target = Path(raw_path)
    if not target.is_absolute():
        target = Path(str(data.get("cwd") or root)) / target
    target = target.resolve()

    current = None
    if target.is_file():
        try:
            current = target.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            current = None

    # A guarded file of any agreed, open done file is the agent's to read,
    # never to write.
    for path in _done_candidates(root):
        try:
            meta, _, err = parse_frontmatter(path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError):
            continue
        test = block(meta)
        if err or not test or not test.get("agreed"):
            continue
        status_meta = meta if isinstance(meta, dict) else {}
        if str(status_meta.get("closed_as") or ""):
            continue
        for g in guards_of(test):
            if root.joinpath(g).resolve() == target:
                return False, _refusal(
                    f"`{g}` is guarded by the agreed test of done of "
                    f"`{status_meta.get('id')}`")

    # The done file itself: the plan and fold-ins are the agent's; the
    # agreed block, the Test of done section and the agreement are not.
    after = _resulting_text(tool, tool_input, current)
    if after is None:
        return True, ""
    before_block, before_section = guarded_part(current or "")
    after_block, after_section = guarded_part(after)
    before_agreed = agreement(current or "")
    after_agreed = agreement(after)
    if after_agreed != before_agreed and (after_agreed[0] or before_agreed[0]):
        return False, _refusal(
            "agreeing a test of done is the person's act, not the agent's — "
            "they run `mdllm done agree` themselves")
    if before_agreed[0] and (before_block, before_section) != (
            after_block, after_section):
        return False, _refusal("this edit changes an agreed test of done")
    return True, ""


def _refusal(what: str) -> str:
    return (f"MarkdownLLM refused this write: {what}. The agreed test is the "
            "boundary; passing it by changing it is not done. If the test "
            "cannot be passed honestly, or is wrong, stop and flag it: "
            "`mdllm done flag . --reason \"<what is wrong and why>\"`, commit "
            "the flag, and tell the operator. Change the code, not the test.")


# ------------------------------------------------------------------ actions

def _now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc)


def _head(root: Path) -> str:
    r = _git(root, "rev-parse", "HEAD")
    return r.stdout.strip() if r is not None and r.returncode == 0 else ""


def _pick(root: Path, wanted: str | None) -> tuple[DoneFile | None, str]:
    if wanted:
        for d in done_files(root):
            if d.id == wanted:
                return d, "named"
        return None, f"no done file with id `{wanted}`"
    return active(root)


def _set_block_keys(text: str, updates: dict[str, str]) -> str:
    """Set keys inside the `test_of_done:` block, preserving everything else
    byte for byte. The block is a YAML mapping at two-space indent."""
    lines = text.split("\n")
    start = next((i for i, l in enumerate(lines)
                  if re.match(rf"^{FIELD}:\s*$", l)), None)
    if start is None:
        raise ValueError(f"no block-style `{FIELD}:` mapping to update")
    end = start + 1
    while end < len(lines) and (lines[end].startswith("  ")
                                or not lines[end].strip()):
        if lines[end].strip() == "---":
            break
        end += 1
    body = lines[start + 1:end]
    for key, value in updates.items():
        rendered = f"  {key}: {value}"
        idx = next((i for i, l in enumerate(body)
                    if re.match(rf"^  {key}:", l)), None)
        if idx is None:
            body.append(rendered)
        else:
            body[idx] = rendered
    return "\n".join(lines[:start + 1] + body + lines[end:])


def emit_lines(root: Path, corpus=None) -> list[str]:
    """What session start (startup, clear, compact) carries: the active done
    file, its test and its next step — so a cleared or compacted session
    restarts from the file, not from memory."""
    try:
        d, how = active(root, corpus)
    except Exception:
        return []
    if d is None:
        if how.startswith("no open"):
            return []
        return [f"- **{RELOAD_MARKER}** none — {how}."]
    test = d.test
    if d.agreed:
        state = (f"agreed at `{d.agreed[:12]}` by "
                 f"{test.get('agreed_by') or 'an unnamed person'} — guarded; "
                 "record a run with `mdllm done run .`")
    else:
        state = "PROPOSED, not agreed — agree it with the operator before the build"
    title = next((l[2:].strip() for l in d.body.splitlines()
                  if l.startswith("# ")), d.id)
    out = [f"- **{RELOAD_MARKER}** `{d.id}` — {title} (`{d.rel}`; {how}). "
           f"Read it in full before acting; work only its goal.",
           f"    - Test of done: `{test.get('command', '')}` — {state}."]
    plan = section(d.body, "Plan") or ""
    todo = [re.sub(r"^\s*(?:\d+\.|[-*])\s*\[ \]\s*", "", l).strip()
            for l in plan.splitlines() if re.search(r"\[ \]", l)]
    if todo:
        out.append(f"    - Next step: {todo[0]}"
                   + (f" (+{len(todo) - 1} more open)" if len(todo) > 1 else ""))
    folds = section(d.body, "Fold-ins") or ""
    fold_n = sum(1 for l in folds.splitlines() if re.match(r"^\s*[-*\d]", l))
    if fold_n:
        out.append(f"    - Fold-ins so far: {fold_n} — fold in only what "
                   "reaching done needs; anything else gets its own done file.")
    flags = section(d.body, FLAG_SECTION)
    if flags:
        out.append("    - **Stop-and-flag records are open** — the operator "
                   "rules on them before the test is touched.")
    text = "\n".join(out)
    if len(text) > EMIT_LIMIT:
        text = text[:EMIT_LIMIT - 40].rstrip() + f" … [cut; read `{d.rel}`]"
    return text.split("\n")


def _write_evidence(root: Path, d: DoneFile, stamp: str, text: str) -> Path:
    out = Path(root) / EVIDENCE_DIR / d.id / f"{stamp}.log"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8", newline="\n")
    return out


def run_test(root: Path, d: DoneFile, timeout: int = 3600) -> tuple[int, Path]:
    """Run the agreed command and keep its output as evidence. The command
    is read from the agreed commit, never the working copy; drift refuses."""
    root = Path(root).resolve()
    stamp = _now().strftime("%Y%m%dT%H%M%SZ")
    head = _head(root)
    header = [f"done file: {d.id} ({d.rel})", f"run at: {stamp}",
              f"HEAD: {head or 'unknown'}"]
    command = str(d.test.get("command") or "")
    if d.agreed:
        problems = drift(root, d)
        if problems:
            header += [f"agreed: {d.agreed}", "result: REFUSED — the test "
                       "drifted from its agreement", *[f"- {p}" for p in problems]]
            return 2, _write_evidence(root, d, stamp, "\n".join(header) + "\n")
        top = _git(root, "rev-parse", "--show-toplevel")
        repo_rel = d.path.relative_to(Path(top.stdout.strip()).resolve()).as_posix()
        shown = _git(root, "show", f"{d.agreed}:{repo_rel}")
        agreed_meta = parse_frontmatter(shown.stdout)[0] or {}
        command = str((block(agreed_meta) or {}).get("command") or command)
        header += [f"agreed: {d.agreed} by {d.test.get('agreed_by') or '?'}"]
    else:
        header += ["agreed: no — a proposed test; this run is not evidence of done"]
    header += [f"command: {command}"]
    try:
        proc = subprocess.run(command, shell=True, cwd=root,
                              capture_output=True, text=True,
                              encoding="utf-8", errors="replace",
                              timeout=timeout)
        code = proc.returncode
        output = (proc.stdout or "") + (proc.stderr or "")
    except subprocess.TimeoutExpired as exc:
        code = 124
        output = f"timed out after {timeout}s\n{exc.stdout or ''}"
    header += [f"exit: {code}", f"result: {'PASS' if code == 0 else 'FAIL'}",
               "", "--- output ---"]
    path = _write_evidence(root, d, stamp, "\n".join(header) + "\n" + output)
    return code, path


def flag(root: Path, d: DoneFile, reason: str) -> None:
    """Append a dated stop-and-flag record to the done file."""
    text = d.path.read_text(encoding="utf-8")
    entry = (f"- {_now().strftime('%Y-%m-%d %H:%M UTC')} at "
             f"`{_head(root)[:12] or 'no commit'}`: {reason.strip()} "
             "— awaiting the operator's ruling.")
    heading = f"## {FLAG_SECTION}"
    if heading in text:
        lines = text.rstrip("\n").split("\n")
        idx = lines.index(heading)
        end = idx + 1
        while end < len(lines) and not lines[end].startswith("## "):
            end += 1
        while end > idx + 1 and not lines[end - 1].strip():
            end -= 1
        lines.insert(end, entry)
        text = "\n".join(lines) + "\n"
    else:
        text = text.rstrip("\n") + f"\n\n{heading}\n\n{entry}\n"
    d.path.write_text(text, encoding="utf-8", newline="\n")


def _check_agreeable(root: Path, d: DoneFile) -> None:
    """The refusals single agree has: a commit to agree at, and the done file
    and its guards committed as they are."""
    root = Path(root).resolve()
    if not _head(root):
        raise ValueError("no commit to agree at")
    paths = [d.rel, *guards_of(d.test)]
    r = _git(root, "status", "--porcelain", "--", *paths)
    if r is None or r.returncode != 0:
        raise ValueError("git status failed")
    if r.stdout.strip():
        raise ValueError(f"{d.id}: commit the done file and its guarded "
                         "files first — the agreement names committed "
                         "bytes:\n" + r.stdout)


def covered(root: Path, d: DoneFile) -> list[tuple[int, DoneFile]]:
    """The tree one yes covers: `d`, then every proposed done file it reaches
    through `dependencies`, transitively, as (depth, file). A dependency that
    is not a done file is skipped and not followed; an already-agreed child is
    left as it is, though what it reaches is still followed."""
    by_id = {x.id: x for x in done_files(root)}
    out: list[tuple[int, DoneFile]] = [(0, d)]
    seen = {d.id}

    def walk(x: DoneFile, depth: int) -> None:
        for dep in x.meta.get("dependencies") or []:
            c = by_id.get(str(dep))
            if c is None or c.id in seen:
                continue
            seen.add(c.id)
            if not c.agreed:
                out.append((depth, c))
            walk(c, depth + 1)

    walk(d, 1)
    return out


def describe_tree(tree: list[tuple[int, DoneFile]]) -> list[str]:
    """What the operator says yes to: id, first lines of Done looks like, test."""
    lines = []
    for depth, x in tree:
        pad = "  " * depth
        looks = [l.strip() for l in (section(x.body, "Done looks like") or ""
                                     ).splitlines() if l.strip()][:3]
        lines.append(f"{pad}- {x.id}")
        lines += [f"{pad}    done looks like: {l}" for l in looks] or \
                 [f"{pad}    done looks like: (section missing)"]
        lines.append(f"{pad}    test: {x.test.get('command') or '(no command)'}")
    return lines


def agree_all(root: Path, d: DoneFile, by: str) -> tuple[str, list[DoneFile]]:
    """Agree `d` and every proposed child it reaches, all at HEAD with one
    `agreed_by`. Every file is checked first; one refusal agrees nothing."""
    root = Path(root).resolve()
    files = [x for _, x in covered(root, d)]
    for x in files:
        _check_agreeable(root, x)
    head = _head(root)
    for x in files:
        agree(root, x, by)
    return head, files


def agree(root: Path, d: DoneFile, by: str) -> str:
    """Record the agreement at HEAD. The done file and its guards must be
    committed as they are, so the agreed bytes are the committed bytes."""
    root = Path(root).resolve()
    _check_agreeable(root, d)
    head = _head(root)
    text = d.path.read_text(encoding="utf-8")
    text = _set_block_keys(text, {"agreed": head,
                                  "agreed_by": json.dumps(by.strip())})
    d.path.write_text(text, encoding="utf-8", newline="\n")
    return head


# --------------------------------------------------------------------- cost

HANDOFF_PREFIXES = ("ticket", "reply", "handoff", "handback", "relay", "turn",
                    "notify", "review", "revise", "advance")
COLD_GAP_MINUTES = 60      # a Claude Code subscription cache lives about an hour
COLD_MIN_WRITE = 50_000    # a re-write this large is the conversation, not a file
LONG_SESSION_TURNS = 1500


def claude_project_dir_name(path: Path) -> str:
    """Claude Code's transcript folder name for a project path: every
    character that is not a letter or digit becomes `-`."""
    return re.sub(r"[^A-Za-z0-9]", "-", str(Path(path).resolve()))


def _ts(value: str) -> dt.datetime | None:
    try:
        t = dt.datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=dt.timezone.utc)


@dataclass
class Session:
    file: str
    goal: str
    turns: int = 0
    context: list[int] = field(default_factory=list)
    cache_read: int = 0
    cache_write: int = 0
    fresh: int = 0
    output: int = 0
    cold: int = 0


def read_session(path: Path, ids: list[str], since: dt.datetime,
                 until: dt.datetime) -> Session:
    """Token counts per assistant turn (never prompt or reply text) and the
    goal the session worked: the id the reload line named, else the done id
    the transcript mentions most, else `unattributed`."""
    s = Session(file=path.name, goal="unattributed")
    marker_re = re.compile(re.escape(RELOAD_MARKER) + r"\*{0,2}\s*`([^`]+)`")
    marked: str | None = None
    counts = {i: 0 for i in ids}
    last: dt.datetime | None = None
    with open(path, encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            if marked is None:
                m = marker_re.search(line.replace('\\"', '"'))
                if m and m.group(1) in counts:
                    marked = m.group(1)
            for i in ids:
                if i in line:
                    counts[i] += line.count(i)
            if '"usage"' not in line:
                continue
            try:
                d = json.loads(line)
                u = d["message"]["usage"]
                t = _ts(d["timestamp"])
            except (ValueError, KeyError, TypeError):
                continue
            if t is None or not (since <= t < until):
                continue
            r = int(u.get("cache_read_input_tokens") or 0)
            w = int(u.get("cache_creation_input_tokens") or 0)
            i_ = int(u.get("input_tokens") or 0)
            s.turns += 1
            s.context.append(r + w + i_)
            s.cache_read += r
            s.cache_write += w
            s.fresh += i_
            s.output += int(u.get("output_tokens") or 0)
            if (last is not None and w > COLD_MIN_WRITE
                    and (t - last).total_seconds() / 60 > COLD_GAP_MINUTES):
                s.cold += 1
            last = t
    if marked:
        s.goal = marked
    elif counts and max(counts.values()) > 0:
        s.goal = max(counts, key=lambda k: (counts[k], k))
    return s


def session_summary(sessions: list[Session]) -> dict:
    import statistics  # only this report needs it; every hook loads this file
    if not sessions:
        return {"sessions": 0, "turns": 0}
    ctx = [c for s in sessions for c in s.context]
    total = sum(s.cache_read + s.cache_write + s.fresh + s.output
                for s in sessions)
    out = {
        "sessions": len(sessions),
        "turns": len(ctx),
        "turns_per_session_median": statistics.median(s.turns for s in sessions),
        "longest_session_turns": max(s.turns for s in sessions),
        f"sessions_over_{LONG_SESSION_TURNS}_turns": sum(
            s.turns > LONG_SESSION_TURNS for s in sessions),
        "tokens_total": total,
        "output_tokens": sum(s.output for s in sessions),
        "cold_cache_rewrites": sum(s.cold for s in sessions),
    }
    if ctx:
        ordered = sorted(ctx)
        out.update({
            "context_per_turn_mean": round(statistics.mean(ctx)),
            "context_per_turn_p90": ordered[min(len(ordered) - 1,
                                                int(len(ordered) * 0.9))],
            "context_per_turn_max": ordered[-1],
        })
    if total:
        out["cache_read_share_pct"] = round(
            100 * sum(s.cache_read for s in sessions) / total, 1)
    return out


def handoff_share(root: Path, since: dt.date, until: dt.date,
                  prefixes: tuple[str, ...] = HANDOFF_PREFIXES) -> dict:
    """Commits over `things/` in the window, and the share whose subject
    prefix (`prefix: …`) names a handoff rather than an outcome."""
    r = _git(root, "log", f"--since={since.isoformat()}",
             f"--until={(until + dt.timedelta(days=1)).isoformat()}",
             "--format=%s", "--", "things/")
    subjects = r.stdout.splitlines() if r is not None and r.returncode == 0 else []
    wanted = {p.lower() for p in prefixes}
    handoffs = sum(1 for s in subjects if ":" in s
                   and s.split(":", 1)[0].strip().lower() in wanted)
    return {"things_commits": len(subjects),
            "handoff_commits": handoffs,
            "handoff_commit_share_pct": (round(100 * handoffs / len(subjects))
                                         if subjects else 0)}


def _created(d: DoneFile) -> dt.date:
    value = d.meta.get("created")
    if isinstance(value, dt.date):
        return value
    try:
        return dt.date.fromisoformat(str(value))
    except ValueError:
        return dt.date.today()


def _closed_date(root: Path, d: DoneFile) -> dt.date:
    """The last commit that touched an already-closed done file; today when
    it is still open."""
    if d.open:
        return dt.date.today()
    r = _git(root, "log", "-1", "--format=%cs", "--", d.rel)
    try:
        return dt.date.fromisoformat(r.stdout.strip())
    except (AttributeError, ValueError):
        return dt.date.today()


def cost_report(root: Path, transcripts: Path | None = None,
                project_dirs: list[str] | None = None,
                only: str | None = None,
                prefixes: tuple[str, ...] = HANDOFF_PREFIXES) -> dict:
    root = Path(root).resolve()
    files = done_files(root)
    if only:
        files = [d for d in files if d.id == only]
    ids = [d.id for d in done_files(root)]
    base = Path(transcripts) if transcripts else (
        Path.home() / ".claude" / "projects")
    stem = claude_project_dir_name(root)
    folders = []
    if base.is_dir():
        for p in sorted(base.iterdir()):
            if not p.is_dir():
                continue
            if project_dirs:
                if any(k.lower() in p.name.lower() for k in project_dirs):
                    folders.append(p)
            elif p.name == stem or p.name.startswith(stem + "-"):
                folders.append(p)
    transcripts_found = [Path(f) for folder in folders
                         for f in glob.glob(str(folder / "*.jsonl"))]
    report = {"workspace": root.name, "transcript_folders": len(folders),
              "transcripts": len(transcripts_found), "done_files": {}}
    windows = {d.id: (_created(d), _closed_date(root, d)) for d in files}
    if not windows:
        return report
    earliest = min(w[0] for w in windows.values())
    latest = max(w[1] for w in windows.values())
    since = dt.datetime.combine(earliest, dt.time(), dt.timezone.utc)
    until = dt.datetime.combine(latest + dt.timedelta(days=1), dt.time(),
                                dt.timezone.utc)
    sessions = []
    for f in transcripts_found:
        if dt.datetime.fromtimestamp(f.stat().st_mtime, dt.timezone.utc) < since:
            continue
        s = read_session(f, ids, since, until)
        if s.turns:
            sessions.append(s)
    for d in files:
        start, end = windows[d.id]
        mine = [s for s in sessions if s.goal == d.id]
        entry = {"status": d.meta.get("status"),
                 "closed_as": d.meta.get("closed_as"),
                 "window": [start.isoformat(), end.isoformat()],
                 **session_summary(mine),
                 **handoff_share(root, start, end, prefixes)}
        report["done_files"][d.id] = entry
    rest = [s for s in sessions if s.goal not in report["done_files"]]
    report["unattributed"] = session_summary(rest)
    return report


def format_cost(report: dict) -> str:
    lines = [f"Cost per done file — {report['workspace']} "
             f"({report['transcripts']} transcripts in "
             f"{report['transcript_folders']} folder(s))", ""]
    keys = [("sessions", "sessions"), ("turns", "turns"),
            ("context_per_turn_mean", "ctx/turn mean"),
            ("context_per_turn_p90", "ctx/turn p90"),
            ("longest_session_turns", "longest session"),
            ("tokens_total", "tokens"), ("cold_cache_rewrites", "cold rewrites"),
            ("handoff_commit_share_pct", "handoff commits %")]
    for did, e in report["done_files"].items():
        lines.append(f"{did}  [{e.get('status')}"
                     + (f", {e['closed_as']}" if e.get("closed_as") else "")
                     + f"]  {e['window'][0]} → {e['window'][1]}")
        lines.append("    " + " · ".join(
            f"{label} {e[k]:,}" if isinstance(e.get(k), int) else
            f"{label} {e[k]}" for k, label in keys if k in e))
    u = report.get("unattributed") or {}
    if u.get("sessions"):
        lines += ["", f"unattributed: {u['sessions']} sessions, "
                  f"{u['turns']:,} turns, {u.get('tokens_total', 0):,} tokens "
                  "(no reload line and no done id in the transcript)"]
    return "\n".join(lines)


# ---------------------------------------------------------------------- CLI

def add_parser(sub) -> None:
    dn = sub.add_parser(
        "done", help="done files: show or choose the active one, check and "
        "run its agreed test of done (output kept as evidence), stop and "
        "flag, record the agreement, and report cost per done file")
    acts = dn.add_subparsers(dest="done_action", required=True)
    show = acts.add_parser("show", help="the active done file as session "
                           "start carries it")
    show.add_argument("path", nargs="?", default=".")
    use = acts.add_parser("use", help="choose this worktree's active done file")
    use.add_argument("path", nargs="?", default=".")
    use.add_argument("id", nargs="?")
    use.add_argument("--clear", action="store_true")
    for name, helptext in (
            ("check", "exit 1 when the test of done drifted from its "
                      "agreed commit"),
            ("run", "run the agreed command and keep its output under "
                    f"{EVIDENCE_DIR}/; refuses on drift"),
            ("flag", "stop and flag: record why the test cannot be passed "
                     "honestly, for the operator to rule on"),
            ("agree", "record the operator's agreement at HEAD, once they have "
                      "said yes (in chat or at a terminal); name them with "
                      "--by. Also agrees every proposed done file it lists "
                      "in dependencies, transitively; --dry-run shows them")):
        a = acts.add_parser(name, help=helptext)
        a.add_argument("path", nargs="?", default=".")
        a.add_argument("--id", help="a done file other than the active one")
        if name == "run":
            a.add_argument("--timeout", type=int, default=3600)
        if name == "flag":
            a.add_argument("--reason", required=True)
        if name == "agree":
            a.add_argument("--by",
                           help="the operator who agreed the test (required)")
            a.add_argument("--dry-run", action="store_true",
                           help="print the tree one yes covers (this done "
                           "file and its proposed children) and agree nothing")
    guard = acts.add_parser("guard", help="the pre-write gate: read a "
                            "harness hook input on stdin; exit 1 refuses")
    guard.add_argument("path", nargs="?", default=".")
    cost = acts.add_parser("cost", help="tokens, turns and context per done "
                           "file from session transcripts, plus the share "
                           "of handoff commits")
    cost.add_argument("path", nargs="?", default=".")
    cost.add_argument("--id")
    cost.add_argument("--transcripts", help="transcript root (default "
                      "~/.claude/projects)")
    cost.add_argument("--project", action="append", dest="projects",
                      help="match transcript folders by this text instead of "
                      "the workspace path (repeatable)")
    cost.add_argument("--handoff-prefixes",
                      help="comma-separated commit prefixes that mark a "
                      f"handoff (default: {','.join(HANDOFF_PREFIXES)})")
    cost.add_argument("--json", action="store_true")
    dn.set_defaults(fn=cmd_done)


def cmd_done(args) -> int:
    root = Path(args.path).resolve()
    action = args.done_action
    if action == "guard":
        raw = sys.stdin.read() if sys.stdin and not sys.stdin.isatty() else ""
        try:
            allowed, reason = guard_decision(root, raw)
        except Exception as exc:  # a guard bug must not read as a refusal
            print(f"mdllm done guard could not run: {type(exc).__name__}: "
                  f"{exc}", file=sys.stderr)
            return 3
        if not allowed:
            print(reason)
            return 1
        return 0
    if action == "show":
        lines = emit_lines(root)
        print("\n".join(lines) if lines else "no open done file")
        return 0
    if action == "use":
        sel = _selection_file(root)
        if sel is None:
            print("mdllm: not a git worktree")
            return 2
        if args.clear:
            if sel.exists():
                sel.unlink()
            print("active done file: cleared for this worktree")
            return 0
        if not args.id or args.id not in {d.id for d in done_files(root)}:
            print(f"mdllm: no done file with id `{args.id}`")
            return 2
        sel.parent.mkdir(parents=True, exist_ok=True)
        sel.write_text(args.id + "\n", encoding="utf-8")
        print(f"active done file for this worktree: {args.id}")
        return 0
    if action == "cost":
        prefixes = (tuple(p.strip() for p in args.handoff_prefixes.split(",")
                          if p.strip()) if args.handoff_prefixes
                    else HANDOFF_PREFIXES)
        report = cost_report(root, Path(args.transcripts) if args.transcripts
                             else None, args.projects, args.id, prefixes)
        print(json.dumps(report, indent=2, default=str) if args.json
              else format_cost(report))
        return 0

    d, how = _pick(root, getattr(args, "id", None))
    if d is None:
        print(f"mdllm: {how}")
        return 2
    if action == "check":
        if not d.agreed:
            print(f"{d.id}: test of done is proposed, not agreed — nothing "
                  "to guard yet")
            return 0
        problems = drift(root, d)
        if problems:
            print(f"{d.id}: the test of done drifted from its agreement:")
            print("\n".join(f"  - {p}" for p in problems))
            print("Restore it, or stop and flag (`mdllm done flag`).")
            return 1
        print(f"{d.id}: test of done as agreed at {d.agreed[:12]}")
        return 0
    if action == "run":
        code, path = run_test(root, d, args.timeout)
        rel = path.relative_to(root).as_posix()
        verdict = {0: "PASS", 2: "REFUSED (drift)"}.get(code, "FAIL")
        print(f"{d.id}: {verdict} — evidence at `{rel}`; commit it with the "
              "work it judges")
        return code
    if action == "flag":
        flag(root, d, args.reason)
        print(f"{d.id}: stop-and-flag recorded in `{d.rel}` — commit it and "
              "tell the operator; do not touch the test")
        return 0
    if action == "agree":
        tree = covered(root, d)
        if args.dry_run:
            print(f"one yes would agree {len(tree)} done file(s):")
            print("\n".join(describe_tree(tree)))
            return 0
        by = (args.by or "").strip()
        in_session = any(os.environ.get(k) for k in (
            "CLAUDECODE", "CODEX_SANDBOX", "CODEX_THREAD_ID"))
        if not by:
            if in_session:
                print("mdllm: agree a test of done only after the operator "
                      "has said yes in chat, and name them: "
                      "`mdllm done agree --by <operator>`.")
                return 1
            print("mdllm: --by <name> is required: who is agreeing the test")
            return 2
        if in_session:
            print("mdllm: recording the operator's yes. The commit records "
                  f"that {by} agreed, so a false agreement is visible in "
                  "git.")
        if len(tree) > 1:
            print(f"agreeing {len(tree)} done files in one yes:")
            print("\n".join(describe_tree(tree)))
        try:
            head, files = agree_all(root, d, by)
        except ValueError as exc:
            print(f"mdllm: {exc}")
            return 2
        print(f"{d.id}: test of done agreed at {head[:12]} by {by} — "
              "commit the done file")
        for x in files[1:]:
            print(f"{x.id}: agreed with it — commit it too")
        return 0
    return 2
