"""Disclosure-boundary check (boundary-disclosure-check plan).

A repo declares, in a LOCAL gitignored file (`.boundary-terms`), terms that
must never cross its disclosure boundary — client names, personal names,
internal identifiers. The floor blocks any commit whose staged content,
staged filenames, or commit message contains one.

The invariant this module must never violate: the framework ships the
CAPABILITY, never the VOCABULARY. No terms, no hashed terms (short-string
hashes are dictionary-recoverable), no match counts in committed artifacts.
Findings print to the console only. Enforcement is local by construction —
where no terms file exists (every fresh clone, all CI), the check no-ops
silently. Unlike every other floor check, this one must NOT be hardened
rightward into CI: the knowledge it checks against is exactly the knowledge
that must not be published.

A linked git worktree is the same clone, not a fresh one. The terms file is
gitignored, so `git worktree add` never copies it, and until 2026-12-20 the
check was silently off in every worktree — the place parallel agent writers
are sent to work. A worktree now reads the main checkout's terms file
(`terms_files`), and a file of its own is read in addition, never instead:
an empty one in a worktree once made the check pass against nothing. Where
`.git` is a file but the main checkout cannot be found, the check says so in
one line rather than skipping silently.

`--message` also asks the workspace's own `commit-msg` checks (checks.py): the
installed commit-msg hook calls this command, and its body cannot change
without every workspace reporting drift.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

from .checks import refuse_message
from .repository_view import RepositoryView, RepositoryViewError

TERMS_FILE = ".boundary-terms"


def _git_lines(root: Path, args: list[str]) -> list[str] | None:
    """Non-empty stdout lines of a git command, or None when git could not
    run or exited non-zero."""
    try:
        out = subprocess.run(
            ["git", *args], cwd=root, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=20)
    except (OSError, subprocess.SubprocessError):
        return None
    if out.returncode != 0:
        return None
    return [ln.strip() for ln in out.stdout.splitlines() if ln.strip()]


def locate_main_checkout(root: Path) -> tuple[Path | None, str | None]:
    """`(main checkout, note)` for `root`.

    The main checkout is returned when `root` is the top of a linked git
    worktree whose main checkout git can name. The note is a one-line,
    console-ready explanation for the one case that used to be silent: `.git`
    is a file — so this is a linked worktree or a submodule — and yet the
    main checkout could not be found (git cannot resolve the link, the main
    checkout was moved or deleted). Both are None everywhere else: a main
    checkout, a plain clone, a submodule's own working tree (its git dir is
    its common dir: no other checkout shares it), a worktree of a bare
    repository (it has no checkout to read from).

    The main checkout is read from `git worktree list --porcelain` — its
    first entry is the main worktree — rather than derived from the common
    dir's name, so a main checkout that is itself a submodule (its common dir
    sits under `.git/modules/…`) is still found. A main checkout made with
    `--separate-git-dir` leaves git no path back to it; that case gets the
    note."""
    if not (root / ".git").is_file():
        return None, None
    note = (f"boundary: NOTE — {root} is a linked checkout (its .git is a "
            f"file) but its main checkout could not be found; only a "
            f"{TERMS_FILE} in this checkout itself is read")
    dirs = _git_lines(root, ["rev-parse", "--git-dir", "--git-common-dir"])
    if dirs is None or len(dirs) != 2:
        return None, note
    git_dir, common = ((root / ln).resolve() for ln in dirs)
    if git_dir == common:
        return None, None
    listing = _git_lines(root, ["worktree", "list", "--porcelain"])
    if not listing or not listing[0].startswith("worktree "):
        return None, note
    if len(listing) > 1 and listing[1] == "bare":
        return None, None
    main = Path(listing[0][len("worktree "):]).resolve()
    if main == root.resolve():
        return None, None
    # A main checkout made with `--separate-git-dir` records no path back to
    # itself, and git then lists the git dir as the main worktree: that is
    # not a checkout, so it cannot be read from — say so.
    if main == common or not main.is_dir():
        return None, note
    return main, None


def _main_checkout(root: Path) -> Path | None:
    """The main checkout's root when `root` is the top of a linked git
    worktree; None anywhere else, and when git cannot say."""
    return locate_main_checkout(root)[0]


def terms_files(root: Path) -> list[Path]:
    """Every local terms file this root is checked against, in reading order.

    `<root>/.boundary-terms` where it exists, and — where `root` is a linked
    git worktree — the main checkout's as well. A worktree's own file is read
    IN ADDITION to the main checkout's, never instead of it: a worktree is
    never checked against fewer terms than the main checkout holds (an empty
    file in a worktree once made the check pass with nothing to check
    against). Empty when neither exists — every fresh clone, all CI."""
    found: list[Path] = []
    own = root / TERMS_FILE
    if own.is_file():
        found.append(own)
    main = _main_checkout(root)
    if main is not None:
        shared = main / TERMS_FILE
        if shared.is_file() and all(
                shared.resolve() != p.resolve() for p in found):
            found.append(shared)
    return found


def terms_file(root: Path) -> Path | None:
    """The first terms file `terms_files` reads, or None when there is none.
    Kept for callers that need one path to name; checking reads them all."""
    found = terms_files(root)
    return found[0] if found else None


def terms_write_target(root: Path) -> Path | None:
    """The one terms file a writer (scaffold) adds a new name to.

    In a linked worktree that is the main checkout's file — created there if
    it does not exist yet — never a worktree-local copy, which would shadow
    nothing now but would split one clone's vocabulary in two. None when
    `root` is a linked checkout whose main checkout cannot be found: the
    caller must say so rather than write a file nobody else reads."""
    if not (root / ".git").is_file():
        return root / TERMS_FILE
    main, note = locate_main_checkout(root)
    if main is not None:
        return main / TERMS_FILE
    if note is not None:
        return None
    return root / TERMS_FILE


def _parse_terms(path: Path) -> list[tuple[int, str, str | None]]:
    terms: list[tuple[int, str, str | None]] = []
    for n, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if "==>" in line:
            term, _, repl = line.partition("==>")
            terms.append((n, term.strip(), repl.strip() or None))
        else:
            terms.append((n, line, None))
    return terms


def load_sourced_terms(
        root: Path) -> list[tuple[Path, int, str, str | None]] | None:
    """Every entry of every file `terms_files` reads, each carrying the file
    and the 1-based line it was read from. None when no file exists."""
    paths = terms_files(root)
    if not paths:
        return None
    return [(path, n, term, repl)
            for path in paths for n, term, repl in _parse_terms(path)]


def load_located_terms(
        root: Path) -> list[tuple[int, str, str | None]] | None:
    """`load_terms`, but each entry carries the 1-based line it was read from.

    The line number is what lets `--audit-terms` name an offending entry
    without printing it: the operator opens the local file at that line. See
    `term_audit_findings`. Where more than one file is read (a worktree's own
    plus the main checkout's), `load_sourced_terms` also names the file.
    """
    sourced = load_sourced_terms(root)
    if sourced is None:
        return None
    return [(n, term, repl) for _p, n, term, repl in sourced]


def load_terms(root: Path) -> list[tuple[str, str | None]] | None:
    """Parse the local terms file. Returns None when absent (=> no-op).

    Line format: `term`, or `term ==> approved replacement`, `#` comments.
    Terms match case-insensitively as literal substrings.
    """
    located = load_located_terms(root)
    if located is None:
        return None
    return [(term, repl) for _n, term, repl in located]


def scan_text(text: str, terms: list[tuple[str, str | None]],
              label: str) -> list[str]:
    """Return console-ready finding lines for every term match in `text`.
    `label` locates the surface (a filename, 'commit message', a rev)."""
    findings: list[str] = []
    for n, line in enumerate(text.splitlines(), 1):
        low = line.lower()
        for term, repl in terms:
            if term.lower() in low:
                hint = f" — use {repl!r}" if repl else ""
                findings.append(
                    f"{label}:{n}: contains boundary term {term!r}{hint}")
    return findings


def _git(root: Path, args: list[str]) -> str:
    out = subprocess.run(["git", *args], cwd=root, capture_output=True,
                         text=True, encoding="utf-8", errors="replace")
    return out.stdout if out.returncode == 0 and out.stdout else ""


def self_guard(root: Path, view: RepositoryView | None = None) -> str | None:
    """The terms file must never itself be tracked — the mechanism protecting
    the boundary must not become the leak."""
    candidate = view or RepositoryView.index(root)
    if candidate.exists(TERMS_FILE):
        return (f"{TERMS_FILE} is TRACKED — it must stay local. "
                f"`git rm --cached {TERMS_FILE}` and add it to .gitignore.")
    return None


def _empty_tree(root: Path) -> str:
    made = subprocess.run(
        ["git", "mktree"], cwd=root, input="", capture_output=True,
        text=True, encoding="utf-8", errors="replace")
    if made.returncode != 0 or not made.stdout.strip():
        raise RepositoryViewError("could not construct Git's empty tree")
    return made.stdout.strip()


def staged_findings(
        root: Path, terms: list[tuple[str, str | None]],
        view: RepositoryView | None = None) -> list[str]:
    """Scan staged ADDITIONS (the boundary is the crossing, not the archive)
    plus staged filenames."""
    findings: list[str] = []
    candidate = view or RepositoryView.index(root)
    assert candidate.tree_sha is not None
    head = subprocess.run(
        ["git", "rev-parse", "--verify", "-q", "HEAD"], cwd=root,
        capture_output=True, text=True, encoding="utf-8", errors="replace")
    base = head.stdout.strip() if head.returncode == 0 else _empty_tree(root)
    diff_prefix = [base, candidate.tree_sha, "--"]
    for name in _git(root, ["diff", "--name-only", *diff_prefix]).splitlines():
        low = name.lower()
        for term, repl in terms:
            if term.lower() in low:
                hint = f" — use {repl!r}" if repl else ""
                findings.append(
                    f"{name}: filename contains boundary term {term!r}{hint}")
    diff = _git(root, ["diff", "--unified=0", "--no-color", *diff_prefix])
    current = "?"
    for line in diff.splitlines():
        if line.startswith("+++ b/"):
            current = line[6:]
        elif line.startswith("+") and not line.startswith("+++"):
            low = line.lower()
            for term, repl in terms:
                if term.lower() in low:
                    hint = f" — use {repl!r}" if repl else ""
                    findings.append(f"{current}: staged addition contains "
                                    f"boundary term {term!r}{hint}")
    return findings


def history_findings(root: Path,
                     terms: list[tuple[str, str | None]]) -> list[str]:
    """Full-archive audit: every commit message and every blob at every rev.
    Console-only, for the operator's pre-publication ritual."""
    findings: list[str] = []
    msgs = _git(root, ["log", "--all", "--format=%h%x00%B%x01"])
    for entry in msgs.split("\x01"):
        if "\x00" not in entry:
            continue
        sha, _, body = entry.partition("\x00")
        findings.extend(scan_text(body, terms, f"commit {sha.strip()}"))
    revs = _git(root, ["rev-list", "--all"]).split()
    for term, repl in terms:
        hits = subprocess.run(
            ["git", "grep", "-il", "-F", term, *revs],
            cwd=root, capture_output=True, text=True,
            encoding="utf-8", errors="replace")
        locs = [l for l in hits.stdout.splitlines() if l.strip()]
        if locs:
            hint = f" — use {repl!r}" if repl else ""
            findings.append(f"history: term {term!r} appears in "
                            f"{len(locs)} rev:path location(s){hint} "
                            f"(first: {locs[0]})")
    return findings


def term_audit_findings(root: Path,
                        located: list[tuple[int, str, str | None]]) -> list[str]:
    """Entries that occur in this repository's OWN tracked content.

    A term in a repo's own tracked tree is not a private identifier. Either it
    is noise — and it is making the staged and history legs permanently red,
    which trains the operator to ignore them — or it is a leak that is already
    committed. Both are actionable, which is what makes this a check and not a
    warning.

    Why an invariant and not a state-once-and-derive promotion: the list this
    reasons over must never be committed, so the floor cannot own it. It can
    own a property OF it. (`a-control-that-must-stay-local-has-no-floor`.)

    Reports by **line number in the local file, never by term.** The staged and
    message legs print a term because they are refusing a specific edit and the
    operator needs to see which word to change. This leg is different: a hit
    means the word is already in tracked content, so naming it in output adds
    exposure without adding information the operator cannot get by opening the
    file at the line named.
    """
    findings: list[str] = []
    for entry in located:
        if len(entry) == 4:           # (file, line, term, repl) — sourced
            source, lineno, term, _repl = entry
            label = (TERMS_FILE if Path(source).parent.resolve() == root.resolve()
                     else str(source))
        else:
            lineno, term, _repl = entry
            label = TERMS_FILE
        hits = subprocess.run(
            ["git", "grep", "-I", "-l", "-i", "-F", "-e", term, "HEAD"],
            cwd=root, capture_output=True, text=True,
            encoding="utf-8", errors="replace")
        if hits.returncode not in (0, 1):
            findings.append(
                f"{label}:{lineno}: could not be audited — `git grep` "
                f"failed (rc {hits.returncode}); this is 'could not look', "
                f"not 'clean'")
            continue
        paths = [l.split(":", 1)[1] for l in hits.stdout.splitlines()
                 if ":" in l]
        if paths:
            findings.append(
                f"{label}:{lineno}: this entry occurs in "
                f"{len(paths)} tracked file(s) — first: {paths[0]}. Either "
                f"noise (remove it) or an already-committed leak (act on it). "
                f"The term is deliberately not printed.")
    return findings


def cmd_boundary(args) -> int:
    code = _boundary(args)
    message = getattr(args, "message", None)
    if message and refuse_message(Path(args.path).resolve(), Path(message)):
        if code == 0:
            # The installed hook blames the boundary for any refusal here,
            # and its bytes are not changed for this.
            print("(The hook's next line names the disclosure boundary. That "
                  "is not the reason: the check above is.)")
        return 1
    return code


def _boundary(args) -> int:
    root = Path(args.path).resolve()
    located = load_sourced_terms(root)
    terms = None if located is None else [(t, r) for _p, _n, t, r in located]
    quiet = getattr(args, "quiet", False)
    _main, note = locate_main_checkout(root)
    if note is not None:
        # Printed even under --quiet: the hook runs quiet, and the point is
        # that this case is no longer silent.
        print(note)
    if terms is None:
        if not quiet:
            print(f"boundary: no {TERMS_FILE} — skipped (capability present, "
                  f"vocabulary is local-only)")
        return 0
    findings: list[str] = []
    if getattr(args, "audit_terms", False):
        guard = self_guard(root)
        if guard:
            findings.append(guard)
        findings.extend(term_audit_findings(root, located))
        if findings:
            print(f"boundary: {len(findings)} terms-file finding(s) — "
                  f"each entry below is either noise or an already-committed "
                  f"leak:")
            for f in findings:
                print(f"  - {f}")
            return 1
        if not quiet:
            print(f"boundary: terms file clean ({len(located)} entries, none "
                  f"present in tracked content)")
        return 0
    if getattr(args, "message", None):
        try:
            guard = self_guard(root)
        except RepositoryViewError as exc:
            print(f"boundary: BLOCKED — staged candidate could not be frozen: {exc}")
            return 1
        if guard:
            findings.append(guard)
        text = Path(args.message).read_text(encoding="utf-8", errors="replace")
        findings.extend(scan_text(text, terms, "commit message"))
    elif getattr(args, "history", False):
        try:
            guard = self_guard(root)
        except RepositoryViewError as exc:
            print(f"boundary: BLOCKED — staged candidate could not be frozen: {exc}")
            return 1
        if guard:
            findings.append(guard)
        findings.extend(history_findings(root, terms))
    else:
        try:
            view = RepositoryView.index(root)
            guard = self_guard(root, view)
            if guard:
                findings.append(guard)
            findings.extend(staged_findings(root, terms, view))
        except RepositoryViewError as exc:
            print(f"boundary: BLOCKED — staged candidate could not be frozen: {exc}")
            return 1
    if findings:
        print("boundary: BLOCKED — content crosses the disclosure boundary:")
        for f in findings:
            print(f"  - {f}")
        wheres = [TERMS_FILE if source.parent == root
                  else f"{source} (the main checkout's; this is a linked "
                       f"worktree)"
                  for source in terms_files(root)] or [TERMS_FILE]
        print(f"  (false positive? edit {' or '.join(wheres)} — local, "
              f"never committed)")
        return 1
    if not quiet:
        print("boundary: clean")
    return 0
