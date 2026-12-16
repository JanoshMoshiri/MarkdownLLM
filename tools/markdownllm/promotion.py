"""Where a promoted insight went: reading and resolving `promoted_to`.

An insight's `promoted_to` names what its claim was folded into
(`thing.md` → promoted_to; `session-memory.md` → Where A Promotion Lands).
Each entry is a thing id — a specification, decision, skill or any other
thing — or a file in the workspace that is not a thing, named by its path
from the workspace root: `AGENTS.md` for a line of the entry file, or (in the
framework root) a template. Either may be followed by `#section`. The
canonical form is a YAML list; a single string, or a string of entries joined by `;` (the form
workspaces wrote before the list was specified), reads the same way.

Resolution is deliberately shallow. A thing entry resolves when its id is
known (live or archived); its `#section` is the reader's pointer and is not
checked. A file entry resolves when the file exists and, given `#section`,
has a heading whose slug is the section — a rewrite of the entry file can
strand a section silently, and nothing else would notice.
"""

from __future__ import annotations

import re

_HEADING_RE = re.compile(r"^#{1,6}\s+(.+?)\s*#*\s*$")


def promotion_targets(value) -> list[str]:
    """`promoted_to` as a list of entries, whatever form it was written in."""
    if value is None:
        return []
    raw = value if isinstance(value, list) else [value]
    out: list[str] = []
    for item in raw:
        if item is None:
            continue
        for part in str(item).split(";"):
            part = part.strip()
            if part:
                out.append(part)
    return out


def split_target(entry: str) -> tuple[str, str | None]:
    """`id#section` → (`id`, `section`); a bare id has no section."""
    base, sep, anchor = entry.partition("#")
    return base.strip(), (anchor.strip() or None) if sep else None


def heading_slug(text: str) -> str:
    """The anchor a heading is linked by: lower case, punctuation dropped,
    spaces to hyphens (the GitHub rule, which is what workspaces wrote)."""
    text = re.sub(r"[`*_]", "", text.strip().lower())
    text = re.sub(r"[^\w\s-]", "", text)
    return re.sub(r"\s", "-", text)


def heading_slugs(markdown: str) -> set[str]:
    slugs: set[str] = set()
    in_fence = False
    for line in markdown.splitlines():
        if line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = _HEADING_RE.match(line)
        if m:
            slugs.add(heading_slug(m.group(1)))
    return slugs


def is_file_target(base: str) -> bool:
    """A file in the workspace rather than a thing id. Ids are kebab-case, so
    a `/` or a `.md` ending can only be a path."""
    return "/" in base or base.lower().endswith(".md")


def unresolved_targets(value, known_ids, read_file) -> list[str]:
    """The entries of `promoted_to` that name nothing this workspace holds.

    `read_file(relative_path)` returns a workspace file's text, or None when
    there is no such file; it is called at most once per file."""
    texts: dict[str, str | None] = {}
    slugs: dict[str, set[str]] = {}
    missing: list[str] = []
    for entry in promotion_targets(value):
        base, anchor = split_target(entry)
        if is_file_target(base):
            parts = base.replace("\\", "/").split("/")
            if base.startswith(("/", "\\")) or ":" in base or ".." in parts:
                missing.append(entry)  # inside the workspace only
                continue
            if base not in texts:
                texts[base] = read_file(base)
            text = texts[base]
            if text is None:
                missing.append(entry)
                continue
            if anchor is None:
                continue
            if base not in slugs:
                slugs[base] = heading_slugs(text)
            if anchor.lower() not in slugs[base]:
                missing.append(entry)
        elif base not in known_ids:
            missing.append(entry)
    return missing
