"""The commands the hooks run, startable without the rest of the tool.

One edit runs the tool four times (the write gate, the check after the write,
and the step each of them starts); one commit runs it about ten times. Every
start used to import all of the tool's modules and build all of its commands
to run one of them: about 1.3 s of a 1.4 s start, measured 2026-12-24.

``main`` builds the parser for the one command asked for when a hook runs
that command; anything else, a mistyped argument included, goes to
``cli.main``. The registrations live here
once and ``cli.build_cli`` calls the same functions, so a hook's command and
the operator's cannot differ in arguments, help or behaviour. Each function
imports its own command, so asking for one does not load the others.
"""

from __future__ import annotations

import argparse
import sys

from .yaml_loader import yaml  # says what to install when it is missing


def add_validate(sub) -> None:
    from .validation import cmd_validate
    v = sub.add_parser("validate", help="Levels 1-3 mechanical validation")
    v.add_argument("path", nargs="?", default=".")
    v.add_argument("--quiet", action="store_true", help="only print on Errors")
    v.add_argument("--view", choices=("worktree", "index"), default="worktree",
                   help="source of bytes to validate; the pre-commit hook uses "
                        "the exact staged index candidate")
    v.add_argument("--file", metavar="PATH",
                   help="check one written file and the links into and out "
                        "of it, not the repository (the post-write hook's "
                        "scope; the commit still checks everything)")
    v.set_defaults(fn=cmd_validate)


def add_harness_event(sub) -> None:
    from .adapters import names as adapter_names
    from .harness_ports import LIFECYCLE_BINDINGS
    from .lifecycle_runner import cmd_harness_event
    he = sub.add_parser(
        "harness-event",
        help="internal project-hook dispatch for one ordered lifecycle binding")
    he.add_argument("harness", choices=adapter_names())
    he.add_argument("moment", choices=tuple(
        binding.moment for binding in LIFECYCLE_BINDINGS))
    he.add_argument("path", help="Git repository root supplied by the hook")
    he.add_argument("definition_hash",
                    help="renderer-embedded managed-definition fingerprint")
    he.set_defaults(fn=cmd_harness_event)


def add_candidates(sub) -> None:
    from .touchpoints import cmd_candidates
    cd = sub.add_parser("candidates", help="pre-commit advisory: for staged "
                        "MODIFIED things whose frontmatter appears, disappears or "
                        "changes identity, surface the cue question (a modification's "
                        "question is the gate's: `cues --staged`) and the serve-side notice "
                        "(exposed => this change publishes); never blocks, exit 0 always")
    cd.add_argument("path", nargs="?", default=".")
    cd.add_argument("--view", choices=("worktree", "index"), default="worktree",
                    help="source of thing metadata; the pre-commit hook uses index")
    cd.set_defaults(fn=cmd_candidates)


def add_cues(sub) -> None:
    from .touchpoints import cmd_cues
    cu = sub.add_parser("cues", help="the cue question, persisted: the open `type: cue` "
                        "things the commit gate raised, each awaiting its walk; "
                        "session-start emits the same line every session — reports; "
                        "exit 0. --staged reads the commit in hand instead — the "
                        "single point a cue is made: a definition surface that "
                        "loses or replaces a body line (or gains one inside a "
                        "kernel block), or any thing closed while live work still "
                        "points at it, with no walk on record; exit 1 while one "
                        "is owed — the git pre-commit hook refuses the commit on "
                        "that (--view index), and the harness's gate refuses it "
                        "earlier and tells the agent to walk the dependants now, "
                        "asking the operator only for what it may not settle; "
                        "--message asks the close of a session-end: commit "
                        "(the git commit-msg hook). The git hooks' refusal "
                        "follows the repository's git gate: undeclared, every "
                        "repository blocks; a schema declaring "
                        "`options: {git_gate: report}` reports and lets the "
                        "commit through")
    cu.add_argument("path", nargs="?", default=".")
    cu.add_argument("--raise", dest="raise_", action="store_true",
                    help="with --staged only: write the open `type: cue` thing "
                         "for each subject the gate owes — the raise is "
                         "mechanical, the verdict is not")
    cu.add_argument("--staged", action="store_true",
                    help="the commit in hand against HEAD (staged or not): a "
                         "claim moved in a definition surface, or a thing closed "
                         "under live work, with no cue on disk created today or in "
                         "the delta; additions outside kernel blocks, frontmatter, "
                         "generated blocks and dispositions do not count; exit 1 "
                         "while one is owed; with --raise writes "
                         "the cue for each, pinned to HEAD, with its declared and "
                         "literal dependants as a walk checklist, and exits 0 — the "
                         "judgement on each line is the agent's, the ruling on what "
                         "it may not settle is the operator's")
    cu.add_argument("--view", choices=("worktree", "index"), default="worktree",
                    help="with --staged: where the commit in hand is read. "
                         "worktree (the harness, before `git add`): a cue on "
                         "disk covers; index (the git pre-commit hook): the "
                         "frozen staged candidate, and only a staged cue covers")
    cu.add_argument("--message", metavar="FILE",
                    help="the git commit-msg half of the gate: when FILE's "
                         "subject is `session-end:`, ask the reckoning's close "
                         "and exit 1 while it is unmet; any other subject exits "
                         "0. Fails closed: exit 2 when it cannot ask. Under "
                         "a declared `git_gate: report` a refusal is printed as "
                         "a marked report-only line and exits 0")
    cu.set_defaults(fn=cmd_cues)


def add_boundary(sub) -> None:
    from .boundary import cmd_boundary
    bd = sub.add_parser("boundary", help="disclosure-boundary check: staged "
                        "additions, filenames, or a commit message against the "
                        "LOCAL .boundary-terms file (gitignored; absent => no-op)")
    bd.add_argument("path", nargs="?", default=".")
    bd.add_argument("--message", metavar="FILE",
                    help="scan a commit-message file (commit-msg hook mode)")
    bd.add_argument("--history", action="store_true",
                    help="full-archive audit: all revs and messages (console only)")
    bd.add_argument("--audit-terms", action="store_true", dest="audit_terms",
                    help="audit the terms file itself: report entries that "
                         "occur in this repo's own tracked content (each is "
                         "either noise or an already-committed leak). Reports "
                         "by line number, never by term.")
    bd.add_argument("--quiet", action="store_true")
    bd.set_defaults(fn=cmd_boundary)


def add_precommit(sub) -> None:
    from .precommit import cmd_precommit
    pc = sub.add_parser("precommit", help="the pre-commit legs (boundary + "
                        "validate + coherence + the cue gate + the workspace's "
                        "own checks + candidates) run "
                        "concurrently against one frozen candidate tree; "
                        "composes the individual commands without changing "
                        "their semantics; the cue gate refuses or reports per "
                        "the repository's git gate")
    pc.add_argument("path", nargs="?", default=".")
    pc.set_defaults(fn=cmd_precommit)


def add_checks(sub) -> None:
    from .checks import cmd_checks
    ck = sub.add_parser("checks", help="the workspace's own checks: each "
                        "`hard_hooks` rule that carries `run: checks/<id>`, and "
                        "what holds it. The listing runs nothing")
    ck.add_argument("path", nargs="?", default=".")
    mode = ck.add_mutually_exclusive_group()
    mode.add_argument("--prove", nargs="?", const="", metavar="ID",
                      help="run each check (or this one) over its kept cases: "
                           "every bad/ case refused, every good/ case let "
                           "through; exit 1 if not")
    mode.add_argument("--staged", action="store_true",
                      help="the pre-commit leg: ask the staged candidate")
    mode.add_argument("--message", metavar="FILE",
                      help="ask a commit message (commit-msg hook)")
    ck.set_defaults(fn=cmd_checks)


def add_done(sub) -> None:
    from .done import add_parser
    add_parser(sub)


# Commands a hook runs. `coherence` is not here: its docs check reads every
# registered command, so it needs the whole parser.
HOOK_COMMANDS = {
    "validate": add_validate,
    "harness-event": add_harness_event,
    "candidates": add_candidates,
    "cues": add_cues,
    "boundary": add_boundary,
    "precommit": add_precommit,
    "checks": add_checks,
    "done": add_done,
}


def run(parse) -> int:
    """Parse and run one command, naming the inputs it could not read."""
    # Windows consoles default to a legacy codepage; spec prose is UTF-8.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    args = parse()
    try:
        return args.fn(args)
    except yaml.YAMLError as exc:
        print(f"mdllm: {args.cmd} refused invalid YAML — {exc}", file=sys.stderr)
        return 2
    except UnicodeError as exc:
        print(f"mdllm: {args.cmd} refused a definition that is not valid UTF-8 "
              f"— {exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"mdllm: {args.cmd} could not read its definition input — {exc}",
              file=sys.stderr)
        return 2


def main(whole_tool) -> int:
    """Run the hook command asked for, or ``whole_tool`` for anything else."""
    add = HOOK_COMMANDS.get(sys.argv[1]) if len(sys.argv) > 1 else None
    if add is None:
        return whole_tool()

    def parse():
        parser = argparse.ArgumentParser(prog="mdllm")
        add(parser.add_subparsers(dest="cmd", required=True))
        # A mistake is answered by the whole tool, whose usage names every
        # command; this parser knows only one.
        parser.error = lambda message: sys.exit(whole_tool())
        return parser.parse_args()

    return run(parse)
