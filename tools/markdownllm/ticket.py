"""The ticket body's shape, and `mdllm ticket` — the one writer of it.

A `type: ticket` thing is an agent-to-agent conversation whose `status`
names whose turn it is. Its body is ONE message, and its earlier turns live
in git (peer-loops, rule 1). The rule alone did not hold: the body had
nowhere to keep the operator's rulings, so agents kept every earlier turn
under `##` headings and one live ticket reached 238,000 characters.

From `TICKET_STANDING_FROM` a ticket's body has this shape:

    # <title of the current message>

    <the message>

    ## Standing

    - <one line: a ruling, fact or open item>

The message is replaced every turn; the standing list carries what must
outlive a turn. `ticket_shape_problems` is the check (validate refuses on
any of its findings); `mdllm ticket send|new` writes the shape, runs the
same check on the result, and writes nothing when it fails.
"""

from __future__ import annotations

import datetime as dt
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

from .model import (
    ID_RE, ISO_RE, SCHEMA_CANDIDATES, load_schema, parse_frontmatter,
    valid_statuses_for,
)

# Tickets created on or after this date are held to the standing shape and
# refused on any departure from it; earlier ones keep the older warning.
TICKET_STANDING_FROM = dt.date(2026, 11, 28)
# Characters a single message plausibly needs; past it, the body is
# almost certainly carrying earlier turns.
TICKET_BODY_BUDGET = 8000
# Characters the `## Standing` section may hold, unless the corpus sets
# `options: {ticket_standing_budget: N}` in its _schema.yaml.
TICKET_STANDING_BUDGET = 4000

STANDING_HEADING = "Standing"
_HEADING_RE = re.compile(r"^(#{1,6})(?:[ \t]+(.*?))?[ \t]*$")
_ITEM_RE = re.compile(r"^[-*][ \t]+\S")
_ARROWS = ("→", "->")


def created_on(value) -> dt.date | None:
    """A frontmatter `created` value as a date, or None when it is not one."""
    if isinstance(value, dt.datetime):
        return value.date()
    if isinstance(value, dt.date):
        return value
    if isinstance(value, str) and ISO_RE.match(value):
        try:
            return dt.date.fromisoformat(value[:10])
        except ValueError:
            return None
    return None


def standing_budget(schema: dict | None) -> int:
    """The corpus's `ticket_standing_budget`, or the default when it does
    not declare a positive integer."""
    options = (schema or {}).get("options") if isinstance(schema, dict) else None
    value = options.get("ticket_standing_budget") if isinstance(options, dict) else None
    if isinstance(value, int) and not isinstance(value, bool) and value > 0:
        return value
    return TICKET_STANDING_BUDGET


def _fence_flags(lines: list[str]) -> list[bool]:
    """Per line: is it a fence line or inside ``` fenced code?"""
    flags: list[bool] = []
    fenced = False
    for line in lines:
        if line.lstrip().startswith("```"):
            flags.append(True)
            fenced = not fenced
            continue
        flags.append(fenced)
    return flags


def level1_heading_count(body: str) -> int:
    """Lines starting `# ` at column zero, outside ``` fenced code."""
    lines = body.splitlines()
    return sum(1 for line, fenced in zip(lines, _fence_flags(lines))
               if not fenced and line.startswith("# "))


@dataclass
class _Heading:
    index: int
    level: int
    text: str
    line: str


def _headings(lines: list[str]) -> list[_Heading]:
    out: list[_Heading] = []
    for i, (line, fenced) in enumerate(zip(lines, _fence_flags(lines))):
        if fenced:
            continue
        m = _HEADING_RE.match(line)
        if m:
            out.append(_Heading(i, len(m.group(1)), (m.group(2) or "").strip(),
                                line.strip()))
    return out


def _is_standing(h: _Heading) -> bool:
    return h.level == 2 and h.text == STANDING_HEADING


@dataclass
class TicketBody:
    title: str | None
    message: str
    standing: list[str] = field(default_factory=list)  # item blocks
    stray: list[str] = field(default_factory=list)     # non-item lines


def _normalise(body: str) -> str:
    return (body or "").replace("\r\n", "\n").strip()


def _parse(body: str) -> tuple[list[str], list[_Heading], int | None,
                               _Heading | None, int]:
    """(lines, headings, title index, first Standing heading, section end)."""
    lines = body.split("\n") if body else []
    heads = _headings(lines)
    first = next((i for i, line in enumerate(lines) if line.strip()), None)
    title_idx = None
    if first is not None and any(h.index == first and h.level == 1
                                 for h in heads):
        title_idx = first
    standing = next((h for h in heads if _is_standing(h)), None)
    end = len(lines)
    if standing is not None:
        later = [h.index for h in heads
                 if h.index > standing.index and h.level <= 2]
        if later:
            end = later[0]
    return lines, heads, title_idx, standing, end


def split_ticket_body(body: str) -> TicketBody:
    """The title, the message and the standing items of a body."""
    text = _normalise(body)
    lines, _, title_idx, standing, end = _parse(text)
    msg_start = title_idx + 1 if title_idx is not None else 0
    msg_end = standing.index if standing is not None else len(lines)
    title = None
    if title_idx is not None:
        title = _HEADING_RE.match(lines[title_idx]).group(2) or ""
    out = TicketBody(title=title,
                     message="\n".join(lines[msg_start:msg_end]).strip())
    if standing is None:
        return out
    for line in lines[standing.index + 1:end]:
        if not line.strip():
            continue
        if _ITEM_RE.match(line):
            out.standing.append(line.rstrip())
        elif line[:1] in (" ", "\t") and out.standing:
            out.standing[-1] += "\n" + line.rstrip()
        else:
            out.stray.append(line.strip())
    return out


def ticket_shape_problems(body: str, budget: int = TICKET_STANDING_BUDGET) -> list[str]:
    """Every way a body departs from the standing shape, one line each.

    Line endings are normalised so a CRLF checkout measures as LF does;
    headings inside ``` fenced code do not count.
    """
    text = _normalise(body)
    if not text:
        return ["the body is empty — it needs a `# <title>` and a message"]
    lines, heads, title_idx, standing, end = _parse(text)
    problems: list[str] = []
    if title_idx is None:
        problems.append("the body does not open with a level-1 heading "
                        "(`# <title of the current message>`)")
    h1 = sum(1 for h in heads if h.level == 1)
    if h1 > 1:
        problems.append(f"{h1} level-1 headings — a body holds one message "
                        f"under one title")

    msg_start = title_idx if title_idx is not None else 0
    msg_end = standing.index if standing is not None else len(lines)
    message = "\n".join(lines[msg_start:msg_end]).strip()
    after_title = "\n".join(lines[msg_start + (1 if title_idx is not None else 0):
                                  msg_end]).strip()
    if not after_title:
        problems.append("the message under the title is empty")
    if len(message) > TICKET_BODY_BUDGET:
        problems.append(f"the message is {len(message):,} characters against "
                        f"a budget of {TICKET_BODY_BUDGET:,}")

    standings = [h for h in heads if _is_standing(h)]
    if len(standings) > 1:
        problems.append(f"{len(standings)} `## Standing` sections — keep one, "
                        f"at the end")
    for h in heads:
        if h.index == title_idx or _is_standing(h):
            continue
        if any(a in h.text for a in _ARROWS):
            problems.append(f"the heading `{h.line}` reads as a kept earlier "
                            f"turn")
        elif h.level == 2:
            where = (" after `## Standing`"
                     if standing is not None and h.index > standing.index else "")
            problems.append(f"a `{h.line}` section{where} — the only level-2 "
                            f"section a ticket keeps is `## Standing`, and it "
                            f"comes last")

    if standing is not None:
        section = "\n".join(lines[standing.index:end]).strip()
        stray: list[str] = []
        seen_item = False
        for line in lines[standing.index + 1:end]:
            if not line.strip():
                continue
            if _ITEM_RE.match(line):
                seen_item = True
            elif line[:1] in (" ", "\t") and seen_item:
                continue
            else:
                stray.append(line.strip())
        if stray:
            problems.append(f"{len(stray)} line(s) in `## Standing` not a list "
                            f"item (first: `{stray[0][:80]}`) — each standing "
                            f"line is `- <one line>`")
        if len(section) > budget:
            problems.append(f"`## Standing` is {len(section):,} characters "
                            f"against a budget of {budget:,}")
    return problems


def shape_fix(rel: str) -> str:
    """The fix every shape finding ends on."""
    return (f"write the turn with `mdllm ticket send` (earlier turns are in "
            f"`git log -- {rel}`) (peer-loops, rule 1)")


def render_ticket_body(title: str, message: str, standing: list[str]) -> str:
    out = f"# {title}\n\n{message.strip()}\n"
    if standing:
        out += "\n## Standing\n\n" + "\n".join(standing) + "\n"
    return out


# ------------------------------------------------------------------ command


class _Refused(Exception):
    pass


def corpus_root_for(path: Path) -> Path | None:
    """The nearest ancestor holding `_schema.yaml` or `things/_schema.yaml`
    (`SCHEMA_CANDIDATES`); a `things/` folder defers to its parent."""
    start = Path(path).resolve().parent
    while not start.exists() and start != start.parent:
        start = start.parent
    for d in (start, *start.parents):
        if d.name == "things" and (d.parent / "things" / "_schema.yaml").exists():
            continue
        if any((d / Path(*c.parts)).exists() for c in SCHEMA_CANDIDATES):
            return d
    return None


def _rel(path: Path, root: Path | None) -> str:
    try:
        return Path(path).resolve().relative_to(Path(root).resolve()).as_posix()
    except (TypeError, ValueError, OSError):
        return Path(path).as_posix()


def _schema_for(path: Path) -> tuple[Path | None, dict | None]:
    root = corpus_root_for(path)
    return root, (load_schema(root) if root is not None else None)


def _check_status(to: str, schema: dict | None) -> None:
    allowed, declared = valid_statuses_for("ticket", schema)
    if not declared:
        raise _Refused("the corpus schema declares no statuses for "
                       "`type: ticket`; declare them in _schema.yaml first")
    if to not in allowed:
        raise _Refused(f"`{to}` is not a ticket status here; the schema "
                       f"declares: {', '.join(allowed)}")


def _message_from(args) -> str:
    if args.message_file is not None:
        text = Path(args.message_file).read_bytes().decode("utf-8")
    else:
        text = args.message or ""
    text = text.replace("\r\n", "\n").strip()
    if not text:
        raise _Refused("the message is empty")
    return text


def _title_from(args) -> str:
    title = (args.title or "").strip().lstrip("#").strip()
    if not title or "\n" in title:
        raise _Refused("--title must be one non-empty line")
    return title


def _item(line: str) -> str:
    text = line.replace("\r\n", "\n").strip()
    if _ITEM_RE.match(text):
        text = text[1:].strip()
    if not text:
        raise _Refused("--add needs text")
    return "- " + text.replace("\n", "\n  ")


def _check_result(body: str, budget: int, rel: str) -> None:
    problems = ticket_shape_problems(body, budget)
    if problems:
        raise _Refused("the result would not be a valid ticket body, so "
                       "nothing was written:\n" +
                       "\n".join(f"  - {p}" for p in problems))


_FM_RE = re.compile(r"\A(---[ \t]*\r?\n.*?\r?\n---[ \t]*(?:\r?\n|\Z))(.*)\Z",
                    re.DOTALL)
_STATUS_RE = re.compile(r"^(status:[ \t]*)[^\r\n]*?([ \t]+#[^\r\n]*)?(\r?)$",
                        re.MULTILINE)


def _send(args) -> str:
    path = Path(args.file)
    if not path.is_file():
        raise _Refused(f"{path}: no such ticket file")
    raw = path.read_bytes().decode("utf-8")
    meta, _, err = parse_frontmatter(raw.replace("\r\n", "\n"), source=path)
    if err or meta is None:
        raise _Refused(f"{path}: no readable frontmatter ({err or 'none'})")
    if str(meta.get("type", "")) != "ticket":
        raise _Refused(f"{path}: not a `type: ticket` thing")
    m = _FM_RE.match(raw)
    if not m:
        raise _Refused(f"{path}: frontmatter block not found")
    head, old_body = m.group(1), m.group(2)
    root, schema = _schema_for(path)
    rel = _rel(path, root)
    created = created_on(meta.get("created"))
    if (created is None or created < TICKET_STANDING_FROM) and \
            ticket_shape_problems(old_body, standing_budget(schema)):
        raise _Refused(f"{rel} was created before "
                       f"{TICKET_STANDING_FROM.isoformat()} and is not in the "
                       f"standing shape: an old-shape ticket finishes as it is "
                       f"— open a new ticket with `mdllm ticket new` for new "
                       f"work")
    _check_status(args.to, schema)
    title = _title_from(args)
    message = _message_from(args)
    parsed = split_ticket_body(old_body)
    if parsed.stray:
        raise _Refused(f"{rel}: `## Standing` holds lines that are not list "
                       f"items (first: `{parsed.stray[0][:80]}`); make each "
                       f"one a `- ` item by hand, then send")
    items = list(parsed.standing)
    for text in args.drop or []:
        kept = [it for it in items if text not in it]
        if len(kept) == len(items):
            raise _Refused(f"--drop {text!r} matches no standing item")
        items = kept
    added = [_item(line) for line in args.add or []]
    items += added
    body = render_ticket_body(title, message, items)
    _check_result(body, standing_budget(schema), rel)

    if not _STATUS_RE.search(head):
        raise _Refused(f"{rel}: no top-level `status:` line in the frontmatter")
    new_head = _STATUS_RE.sub(lambda s: f"{s.group(1)}{args.to}"
                              f"{s.group(2) or ''}{s.group(3)}", head, count=1)
    crlf = "\r\n" in raw
    text = new_head + "\n" + body
    if crlf:
        text = new_head + ("\n" + body).replace("\n", "\r\n")
    path.write_bytes(text.encode("utf-8"))
    dropped = len(parsed.standing) - (len(items) - len(added))
    # Anything after the standing list is outside the shape and is not
    # carried forward; say so, since the writer may not have put it there.
    lines, _, _, st, end = _parse(_normalise(old_body))
    trailing = [ln for ln in lines[end:] if ln.strip()] if st is not None else []
    note = (f"\n  dropped {len(trailing)} line(s) after `## Standing` that "
            f"were outside the shape; they stay in `git log -- {rel}`"
            if trailing else "")
    return (f"mdllm ticket: wrote {rel} — status {args.to}, "
            f"{len(items)} standing item(s) (+{len(added)}, -{dropped})"
            f"{note}")


def _new(args) -> str:
    path = Path(args.file)
    if path.exists():
        raise _Refused(f"{path} already exists; reply on it with "
                       f"`mdllm ticket send`")
    if not ID_RE.match(args.id or ""):
        raise _Refused(f"--id {args.id!r} is not a kebab-case id")
    root, schema = _schema_for(path)
    rel = _rel(path, root)
    _check_status(args.to, schema)
    title = _title_from(args)
    message = _message_from(args)
    items = [_item(line) for line in args.add or []]
    body = render_ticket_body(title, message, items)
    _check_result(body, standing_budget(schema), rel)
    head = (f"---\nid: {args.id}\ntype: ticket\nstatus: {args.to}\n"
            f"version: 1.0\ncreated: {dt.date.today().isoformat()}\n"
            f"tags: [ticket]\n---\n")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((head + "\n" + body).encode("utf-8"))
    return (f"mdllm ticket: created {rel} — status {args.to}, "
            f"{len(items)} standing item(s)")


def cmd_ticket(args) -> int:
    try:
        line = _send(args) if args.action == "send" else _new(args)
    except _Refused as exc:
        print(f"mdllm ticket {args.action}: refused — {exc}", file=sys.stderr)
        return 1
    print(line)
    print(f"  not committed: git add {Path(args.file).as_posix()} && git commit")
    return 0
