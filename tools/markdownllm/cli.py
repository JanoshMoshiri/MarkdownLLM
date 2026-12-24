"""mdllm — the MarkdownLLM deterministic floor.

Mechanical validation and maintenance for MarkdownLLM domains. The division of
labour (validate.thing.md): this tool guarantees the mechanical checks
(structural, referential, schema); the LLM keeps the semantic ones.

Core subcommands (curated — the FULL set is the usage line below; every
subcommand carries its own --help. This list stopped claiming completeness
after a review-loop finding caught it describing 12 of 26 under an
unqualified heading — a hand list drifts; argparse does not):
  validate [path]      Levels 1-3 mechanical validation. Exit 1 on Errors.
                       Example domains under <path>/examples/ are validated
                       as their own corpora in the same run.
  triggers [path]      Evaluate time/dependency/threshold/import trigger
                       conditions (import = live face reads via imports-check);
                       relationship triggers (and blocked_duration) are listed
                       as not mechanically evaluable — left to the agent.
  index    [path] check|rebuild [--signal triggers|schema|relationships|provenance]
                       Rebuild repeats until stable (one run suffices).
                       rebuild --staged: the pre-commit hook's merge leg —
                       staged candidate, deployed indexes only, result staged.
  touchpoints <id> [path]  Assimilate beat (change-reconciliation): the declared
                       inbound set + literal references for one thing — "what did
                       I just put at risk?". Human-invoked, never hooked; live.
  cues     [path]      The cue question, persisted (change-reconciliation): open
                       `type: cue` things awaiting a human verdict + reasoned-from
                       things modified since the last retrospective with no cue.
                       Reports only; session-start emits the same line.
  calc     [path] [--thing ID] [--expr E]  Evaluate declared derivations
                       (`computed:` blocks): the floor does every sum, so a
                       figure is computed rather than asserted. Reports, never
                       writes. Exit 1 on disagreement or non-evaluability.
  archive  [path] [--apply [--id ID...]] [--restore ID]  Archive into git:
                       list the finished things in `things/` no live thing
                       references; --apply removes them, writes the register
                       rows and stages it all for an `archive:` commit;
                       a `deprecated` skill goes by name (--apply --id NAME),
                       its whole folder; --restore brings one back from its pin.
  cascade  <id> [path] Post-completion cascade (write.thing.md): the declared
                       downstream set a thing's completion unblocks — "what did I
                       just unblock?". Mirror of touchpoints; reports, never applies.
  coherence [path]     Dark-region checks: generated-artifact (kernel/index)
                       freshness, foundational_specs<->filesystem, stale labels.
                       Corpus-general; framework-only checks switch on at a root
                       with .markdownllm. Runs in the pre-commit hook.
  dispatch-payload [path] --stop-condition T --launch-context T [--scope REPO]
                       Compose the dispatch launch TEXT for a scheduler tick:
                       resolved inputs + the standing dispatch prompt emitted
                       whole, with an integrity trailer. Read-only — prints
                       and exits, so every host is one line:
                       `<runtime> --oneshot "$(mdllm dispatch-payload ...)"`.
  dispatch-inbox [path] [--ack NAME]
                       What the last unattended run left for the operator:
                       results waiting, the newest scheduled check's fired
                       lines, the last launch's outcome. --ack moves one
                       result to results/seen/. Session start shows the same.
  dispatch-jobs [path] [--preflight] [--lookback] [--scope REPO] [--dry-run]
                       The scheduled run's jobs beside its dispatch launch:
                       --preflight writes a result for each repo in scope the
                       run will skip (dirty or diverged); --lookback runs the
                       fortnightly look-back (draft retrospective, verdicts
                       proposed, nothing applied) for the root and the scope.
  proposals [path] [--rule ID --as RULING --words T] [--tally] [--capture]
                       What the scheduled run suggests and the operator decides:
                       bare lists what waits, with its evidence and the score;
                       --rule records one answer (do-it, change-it, not-now,
                       drop-it) in the operator's words; --tally prints agreed /
                       changed / dropped by model; --capture is the scheduled
                       run's own half (each repo in scope, every 7 days).
  tokens   [path]      Measure spec token costs by loading tier.
  doctor   [path]      Probe the environment: floor prerequisites, hook
                       execution (not just presence), framework version drift.
  scaffold <path> [--autopush true|false]
                       Deterministic domain birth: instantiated templates,
                       nested git repo, outer .gitignore isolation, hook,
                       first commit. Publication authority defaults to false;
                       only explicit true enables post-commit sends. The
                       semantic half stays with the agent.
  boundary [path]      Disclosure-boundary check: staged additions/filenames,
                       --message FILE (commit-msg hook), --history audit, or
                       --audit-terms (the terms file's own hygiene), against
                       the LOCAL gitignored .boundary-terms file.
                       Absent file => silent no-op (CI never enforces this).
  checks [path]        The workspace's own checks (`hard_hooks` entries with
                       `run: checks/<id>`): rule and holder side by side.
                       --prove [ID] runs each over its kept bad and good
                       cases; --staged and --message FILE are the git hooks'.
  install-hook [path]  Install the three mdllm git hooks: pre-commit
                       (boundary + validate + coherence + the cue gate + the
                       workspace's own checks + candidates via one concurrent
                       `precommit` coordinator;
                       all but candidates block), commit-msg (disclosure
                       boundary, blocking; the session-end close), post-commit
                       (autopush publication leg, never blocking). The cue
                       gate and the close follow the repository's git gate:
                       the framework root blocks, other repositories report
                       unless their schema declares `options: {git_gate:
                       block}`. Also registers the mdllm-index merge driver
                       in local git config (derived indexes keep one side;
                       pre-commit regenerates them during a merge).
  precommit [path]     The pre-commit legs run concurrently against one
                       frozen candidate tree; composes the individual
                       commands without changing their semantics.

Requires: Python 3.10+, PyYAML. tiktoken optional (tokens falls back to heuristic).
"""

from __future__ import annotations

import argparse
from functools import partial
import sys

import yaml

from . import adapters as adapter_registry
from .adapters import names as adapter_names, selection_choices
from .boundary import cmd_boundary
from .precommit import cmd_precommit
from .adapter_install import run_adapter_install
from .archive import cmd_archive
from .calc import cmd_calc
from .checks import cmd_checks
from .cascade import cmd_cascade
from .coherence import cmd_coherence
from .dispatch_payload import cmd_dispatch_payload
from .dispatch_inbox import cmd_dispatch_inbox
from .dispatch_jobs import cmd_dispatch_jobs
from .capture import cmd_proposals
from .doctor import cmd_doctor
from .domain_kernel import cmd_domain_kernel
from .skills import cmd_skills
from . import done as done_cmd
from .seat import cmd_seat
from .evals import cmd_eval
from .external_trust import CAPABILITY_NAMES, cmd_external_trust
from .history import cmd_changelog, cmd_worklog
from .docs_blocks import cmd_docs, rows_from_parser
from .harness_ports import LIFECYCLE_BINDINGS
from .health import cmd_estate_health
from .imports_check import cmd_estate_check, cmd_imports_check
from .assemble import cmd_assemble
from .bundle_service import cmd_bundle
from .cloud_service import cmd_cloud
from .publish import cmd_publish
from .sync import cmd_autopush, cmd_estate_sync
from .indexes import cmd_index
from .kernel_gen import cmd_kernel
from .mcp_server import cmd_mcp_serve
from .provenance import cmd_provenance
from .refresh import cmd_refresh
from .scaffold import cmd_install_hook, cmd_scaffold
from .runtime import cmd_runtime_probe
from .lifecycle_runner import cmd_harness_event
from .session import cmd_session_start
from .ticket import cmd_ticket
from .tokens import cmd_tokens
from .touchpoints import cmd_candidates, cmd_cues, cmd_touchpoints
from .reckon import cmd_reckon
from .workflows import cmd_workflows
from .triggers import cmd_triggers
from .validation import cmd_validate
from .vault_map import DEFAULT_OUT, VIEW_KINDS, cmd_vault_map
from .watch import cmd_watch


def cmd_adapter_install(args) -> int:
    """Compose the adapter-neutral installer with the registry boundary."""
    return run_adapter_install(args, adapter_registry)


def _board_builder():
    """The board builder's vendor-neutral core lives in tools/board/ beside
    its template (board-skill plan); `mdllm board` is only its launch route,
    so every harness reaches it through the one interpreter walk. None when a
    copy of the floor ships without it."""
    import importlib.util
    from pathlib import Path
    path = Path(__file__).resolve().parents[1] / "board" / "build.py"
    if not path.is_file():
        return None
    mod = sys.modules.get("markdownllm_board_build")
    if mod is None:
        spec = importlib.util.spec_from_file_location(
            "markdownllm_board_build", path)
        mod = importlib.util.module_from_spec(spec)
        sys.modules["markdownllm_board_build"] = mod
        spec.loader.exec_module(mod)
    return mod

def build_cli() -> argparse.ArgumentParser:
    # Separate from main() so the parser registry is introspectable: generated
    # prose that names a subcommand is tested against THIS, not against the
    # builder that wrote it (a same-builder check is blind to a
    # self-contradictory builder — the phantom `mdllm orient` incident).
    p = argparse.ArgumentParser(prog="mdllm", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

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

    t = sub.add_parser("triggers", help="evaluate trigger conditions; --estate "
                       "sweeps every local clone with a roll-up (run after "
                       "estate-sync)")
    t.add_argument("path", nargs="?", default=".")
    t.add_argument("--estate", action="store_true",
                   help="batch per-domain evaluation over the local clones the "
                        "estate-sync walk finds — ephemeral, never an index")
    t.add_argument("--json", action="store_true",
                   help="print the same evaluation as one JSON object on "
                        "stdout (writes no file, touches no remote) — for a "
                        "scheduled check whose output any harness reads")
    t.add_argument("--fired-exit", action="store_true",
                   help="exit 5 when any trigger fired (the ring code "
                        "estate-sync --silence-exit also uses); default exit "
                        "stays 0")
    t.set_defaults(fn=cmd_triggers)

    w = sub.add_parser("watch", help="the doorbell: poll the remote ref and "
                       "report when a watched thing reaches a stage this role "
                       "acts at; reads only, never writes")
    w.add_argument("path", nargs="?", default=".")
    w.add_argument("--role", default=None,
                   help="the actor to wake for; must be declared as a "
                        "`stages[].actor` in the definition. Defaults to this "
                        "clone's declared seat (`mdllm seat`)")
    w.add_argument("--definition", required=True,
                   help="id of the workflow-definition whose stages are the board")
    w.add_argument("--run",
                   help="scope the board to one workflow-run: only things "
                        "declaring `linked_things: {id: <run>, relation: "
                        "implements}` are watched. The run and the definition "
                        "are two different definitions — the run is the "
                        "vertical (a subject through its layers), the "
                        "definition is the horizontal (the turn)")
    w.add_argument("--field", default="status",
                   help="the frontmatter field carrying the turn (default: "
                        "status; a domain using workflow-run cursors passes "
                        "current_stage)")
    w.add_argument("--remote", default="origin")
    w.add_argument("--branch", default="main")
    w.add_argument("--interval", type=float, default=60.0,
                   help="seconds between ref reads (default: 60)")
    w.add_argument("--exit-on-wake", action="store_true",
                   help="exit 0 on this role's turn, after state is saved — "
                        "the contract a harness binds a wake to")
    w.add_argument("--once", action="store_true",
                   help="single poll then exit; for arming checks and tests")
    w.add_argument("--state", help="override the per-role state file")
    w.set_defaults(fn=cmd_watch)

    board = _board_builder()
    if board is not None:
        bd = sub.add_parser("board", help="the seat's work board: regenerate "
                            "one self-contained HTML page from the records of "
                            "--root and each --include; writes only that file "
                            "(outside the worktree), never publishes; the seat "
                            "keeps only the published address, in local git "
                            "config")
        board.add_arguments(bd)
        bd.set_defaults(fn=board.run)

    i = sub.add_parser("index", help="check or rebuild derived indexes")
    i.add_argument("path", nargs="?", default=".")
    i.add_argument("action", choices=["check", "rebuild"])
    i.add_argument("--signal", choices=["triggers", "schema", "relationships", "provenance"])
    i.add_argument("--staged", action="store_true",
                   help="rebuild: read the staged candidate, regenerate only "
                        "deployed indexes that differ, and stage them (the "
                        "pre-commit hook's merge leg)")
    i.set_defaults(fn=cmd_index)

    tp = sub.add_parser("touchpoints", help="Assimilate beat: what a thing's change "
                                            "disturbs (declared edges + literal refs)")
    tp.add_argument("id", help="the thing id to assimilate around")
    tp.add_argument("path", nargs="?", default=".")
    tp.set_defaults(fn=cmd_touchpoints)

    ar = sub.add_parser("archive", help="archive into git: list the finished "
                        "things in `things/` that no live thing references; "
                        "--apply removes them and stages a register row each "
                        "(commit as `archive:`); --restore brings one back")
    ar.add_argument("path", nargs="?", default=".")
    ar.add_argument("--apply", action="store_true",
                    help="remove the candidates, write their register rows "
                         "(archived_from = HEAD), rebuild the deployed indexes "
                         "and stage it all; the caller commits as `archive:`")
    ar.add_argument("--id", action="append", metavar="ID",
                    help="with --apply: only this candidate (repeatable); a "
                         "non-candidate is refused with its reason")
    ar.add_argument("--restore", metavar="ID",
                    help="the deliberate return: the file from its pin, its "
                         "register row removed, both staged")
    ar.set_defaults(fn=cmd_archive)

    cs = sub.add_parser("cascade", help="post-completion cascade: what a thing's "
                                        "completion unblocks downstream (mirror of touchpoints)")
    cs.add_argument("id", help="the thing id that just reached a terminal status")
    cs.add_argument("path", nargs="?", default=".")
    cs.set_defaults(fn=cmd_cascade)

    ca = sub.add_parser("calc", help="evaluate declared derivations (`computed:` "
                                     "blocks) — the floor does every sum; reports, "
                                     "never writes")
    ca.add_argument("path", nargs="?", default=".")
    ca.add_argument("--thing", metavar="ID", help="one thing's block, or the "
                    "context an --expr is evaluated in")
    ca.add_argument("--expr", metavar="E", help="an ad-hoc expression; with "
                    "--thing it reads that thing, without one it is pure arithmetic")
    ca.set_defaults(fn=cmd_calc)

    pv = sub.add_parser("provenance", help="validate provenance chains (provenance.md)")
    pv.add_argument("path", nargs="?", default=".")
    pv.add_argument("--view", choices=("worktree", "index", "commit"),
                    default="worktree",
                    help="repository bytes to scan (default: worktree)")
    pv.add_argument("--revision", metavar="REV",
                    help="revision to resolve with --view commit (default: HEAD; "
                         "invalid for worktree/index)")
    pv.set_defaults(fn=cmd_provenance)

    k = sub.add_parser("tokens", help="measure spec token costs by tier")
    k.add_argument("path", nargs="?", default=".")
    k.set_defaults(fn=cmd_tokens)

    ev = sub.add_parser("eval", help="check a golden-scenario fixture against domain state")
    ev.add_argument("path", nargs="?", default=".")
    ev.add_argument("--fixture")
    ev.add_argument("--run", action="store_true",
                    help="Stage 2: seed workspace + headless agent + assert")
    ev.add_argument("--model", default="haiku")
    ev.add_argument("--trials", type=int, default=1)
    ev.add_argument("--bare", action="store_true",
                    help="alias for --condition bare")
    ev.add_argument("--condition", choices=["framework", "bare", "bare-coached"],
                    default=None,
                    help="framework (seed as-is + pruned framework view); bare "
                         "(strip AGENTS.md/skills/schema, no framework access); "
                         "bare-coached (bare tree + the seed's domain guidance "
                         "as prompt text — the hint-matched control)")
    ev.add_argument("--report", action="store_true",
                    help="aggregate evals/results/*.json into per-cell and "
                         "per-session pass rates")
    ev.add_argument("--dry-run", action="store_true")
    ev.add_argument("--timeout", type=int, default=1800,
                    help="seconds per session (default 1800)")
    ev.set_defaults(fn=cmd_eval)

    kn = sub.add_parser("kernel", help="generate kernel.md from spec kernel blocks")
    kn.add_argument("path", nargs="?", default=".")
    kn.add_argument("--check", action="store_true",
                    help="drift check: compare kernel.md against a fresh build")
    kn.set_defaults(fn=cmd_kernel)

    dk = sub.add_parser("domain-kernel",
                        help="generate/refresh a domain AGENTS.md's managed operative blocks")
    dk.add_argument("path", nargs="?", default=".")
    dk.add_argument("--check", action="store_true",
                    help="drift check: compare managed blocks against a fresh build")
    dk.set_defaults(fn=cmd_domain_kernel)

    st = sub.add_parser("seat", help="the seat: which agent sits in this clone, "
                        "under which git identity, and whether a turn it committed "
                        "never left — read-only; `--set <actor>` declares the seat "
                        "(clone-local config and the clone's git identity; nothing "
                        "outside the clone changes), `--clear` withdraws it")
    st.add_argument("path", nargs="?", default=".")
    st.add_argument("--set", metavar="ACTOR",
                    help="declare this clone's seat: the actor name the workspace's "
                         "loops use; sets user.name/user.email locally to match")
    st.add_argument("--agent", default="",
                    help="with --set: the harness or product sitting here")
    st.add_argument("--email", help="with --set: the git email (default <actor>@seat.local)")
    st.add_argument("--clear", action="store_true", help="withdraw the declaration")
    st.add_argument("--stall-exit", action="store_true",
                    help="exit 5 when a turn has stalled — a commit unpublished, "
                         "or an open ticket unanswered, for longer than the window "
                         "and no longer than the ceiling; the lines print either "
                         "way, so a scheduled task can ring on the code (the-seat, "
                         "the ring); a ticket quiet past the ceiling is reported as "
                         "abandoned and never rings")
    st.add_argument("--stall-hours", type=float, default=None,
                    help="the window a turn may wait before it is a stall (default: "
                         "clone config mdllm.seat.stall-hours, else 1)")
    st.add_argument("--abandon-hours", type=float, default=None,
                    help="the ceiling past which an open ticket is abandoned, not "
                         "stalled (default: clone config mdllm.seat.abandon-hours, "
                         "else 24)")
    st.add_argument("--turn-budget", type=int, default=None,
                    help="the turns a conversation may take before the floor says so "
                         "and --stall-exit rings; counted as the commits that touched "
                         "the ticket (default: the ticket's own turn_budget, else clone "
                         "config mdllm.seat.turn-budget, else 120)")
    st.set_defaults(fn=cmd_seat)

    tk = sub.add_parser("ticket", help="write a ticket's turn: replace the "
                        "message, keep the standing list, set whose turn it "
                        "is; checks the result and never commits")
    tk_actions = tk.add_subparsers(dest="action", required=True)
    for name, helptext in (
            ("send", "reply on an existing ticket"),
            ("new", "open a new ticket")):
        a = tk_actions.add_parser(name, help=helptext)
        a.add_argument("file", help="the ticket file" if name == "send"
                       else "the ticket file to create")
        if name == "new":
            a.add_argument("--id", required=True, help="the new ticket's id")
        a.add_argument("--to", required=True, metavar="STATUS",
                       help="whose turn it is next: one of the ticket "
                            "type's declared statuses")
        a.add_argument("--title", required=True,
                       help="the title of this message")
        msg = a.add_mutually_exclusive_group(required=True)
        msg.add_argument("--message", help="the message text")
        msg.add_argument("--message-file", metavar="F",
                         help="read the message from a file")
        a.add_argument("--add", action="append", metavar="LINE",
                       help="add a standing item (repeatable)")
        if name == "send":
            a.add_argument("--drop", action="append", metavar="TEXT",
                           help="remove the standing items containing TEXT "
                                "(repeatable; refused if nothing matches)")
        a.set_defaults(fn=cmd_ticket)

    dc = sub.add_parser("docs", help="regenerate the derived blocks in docs/ "
                                       "(the toolbox page, what runs at every "
                                       "commit, the adapters, the operator "
                                       "guide's plan statuses, the "
                                       "framework-map edge list) from the live "
                                       "tool, the registry and frontmatter")
    dc.add_argument("path", nargs="?", default=".")
    dc.add_argument("--check", action="store_true",
                    help="drift + completeness check: what the pre-commit "
                         "coherence leg runs")
    dc.set_defaults(fn=cmd_docs)

    ss = sub.add_parser("session-start",
                        help="emit the session-start ritual (version + velocity) for a "
                             "harness startup hook to inject")
    ss.add_argument("path", nargs="?", default=".")
    ss.add_argument("--contract", action="store_true",
                    help="emit the Tier-0 contract CONTENT first (kernel + "
                         "entry file + filesystem-derived reading list) — "
                         "injection for harnesses where no entry-file "
                         "discovery exists; too large for hook budgets, "
                         "so hook bindings never pass it")
    ss.add_argument("--kernel", action="store_true",
                    help="emit ONLY the operative kernel block with its "
                         "integrity trailer — the first half of a two-block "
                         "injection (a slash command's `!` blocks are bounded "
                         "one at a time; the whole emission sits just under "
                         "that bound); no ritual, no attestation")
    ss.add_argument("--digest", action="store_true",
                    help="emit ONLY the ritual digest, attesting that the "
                         "kernel went in its own block — the second half; "
                         "step 1 names the trailer to check, not a read to do")
    ss.add_argument("--assert-head", metavar="FULL_SHA",
                    help="before writing from a significant/full-corpus read, "
                         "assert that its emitted full base commit is still HEAD; "
                         "moved HEAD exits nonzero and requires reconciliation")
    ss.set_defaults(fn=cmd_session_start)

    dp = sub.add_parser("dispatch-payload",
                        help="compose the dispatch launch TEXT for a scheduler "
                             "tick: resolved inputs + the standing dispatch "
                             "prompt emitted whole, with an integrity trailer. "
                             "Read-only — prints and exits, writes nothing, so "
                             "it is safe inside a shell substitution on any host")
    dp.add_argument("path", nargs="?", default=".",
                    help="the estate root (the framework root whose "
                         "templates/prompts/dispatch-loop.md governs the run)")
    dp.add_argument("--scope", action="append", metavar="REPO",
                    help="a repository this run may work, relative to the "
                         "estate root; repeatable. Omit for the estate-wide "
                         "walk (root + domain(s)/*) — the default")
    dp.add_argument("--stop-condition", metavar="TEXT",
                    help="the exogenous stop supplied at launch; required — "
                         "the prompt declares a launch without one invalid")
    dp.add_argument("--launch-context", metavar="TEXT",
                    help="who ticked: scheduled job id and cadence, so the "
                         "digest can attribute the run; required")
    dp.set_defaults(fn=cmd_dispatch_payload)

    di = sub.add_parser("dispatch-inbox",
                        help="list what the last unattended run left for the "
                             "operator in this clone's local dispatch directory "
                             "(results waiting, the newest scheduled check's "
                             "fired lines, the last launch's outcome); --ack "
                             "moves one result to results/seen/. Read-only "
                             "without --ack")
    di.add_argument("path", nargs="?", default=".")
    di.add_argument("--ack", metavar="NAME",
                    help="acknowledge one result by its file name (with or "
                         "without .md): it moves to results/seen/ and is no "
                         "longer shown at session start")
    di.set_defaults(fn=cmd_dispatch_inbox)

    dj = sub.add_parser("dispatch-jobs",
                        help="the scheduled run's jobs beside its dispatch launch: "
                             "--preflight writes a result for each repository in "
                             "scope the run will skip (uncommitted or diverged); "
                             "--lookback runs the fortnightly look-back for the "
                             "root and the scope (a draft retrospective with a "
                             "proposed verdict on every open insight and past "
                             "promotion, committed; nothing applied)")
    dj.add_argument("path", nargs="?", default=".")
    dj.add_argument("--scope", action="append", metavar="REPO",
                    help="a repository in the run's scope, relative to the "
                         "estate root; repeatable (the tick passes its own)")
    dj.add_argument("--preflight", action="store_true",
                    help="write a skipped-repo result for each repository in "
                         "scope that the dispatch run will skip")
    dj.add_argument("--lookback", action="store_true",
                    help="run each due look-back (every 14 days per repository)")
    dj.add_argument("--harness", metavar="NAME",
                    help="the headless harness the tick launches (the tick passes its own)")
    dj.add_argument("--model", metavar="NAME", help="the harness model, if any")
    dj.add_argument("--max-lookbacks", type=int, default=2, metavar="N",
                    help="at most N look-back launches per run (default 2), "
                         "oldest first, so a first round spreads over days")
    dj.add_argument("--timeout-minutes", type=int, default=30, metavar="M",
                    help="stop a look-back session after M minutes (default 30)")
    dj.add_argument("--force", action="append", metavar="REPO",
                    help="run this repository's look-back even if not due")
    dj.add_argument("--dry-run", action="store_true",
                    help="compose and save each due look-back's launch text, "
                         "launch nothing, write no result or marker")
    dj.set_defaults(fn=cmd_dispatch_jobs)

    pp = sub.add_parser("proposals",
                        help="what the scheduled run suggests and the operator "
                             "decides: list what waits with its evidence and the "
                             "score by model; --rule records one answer; "
                             "--capture is the scheduled run's half")
    pp.add_argument("path", nargs="?", default=".")
    pp.add_argument("--rule", metavar="ID", help="record the operator's answer to one proposal")
    pp.add_argument("--as", dest="ruling", metavar="RULING",
                    help="do-it, change-it, not-now or drop-it")
    pp.add_argument("--words", metavar="TEXT", help="what the operator said; required with --rule")
    pp.add_argument("--until", metavar="YYYY-MM-DD",
                    help="with not-now: when it comes back (default 14 days)")
    pp.add_argument("--tally", action="store_true",
                    help="only the score: agreed / changed / dropped by model, where "
                         "the agreed ones landed, and the words deleted")
    pp.add_argument("--capture", action="store_true",
                    help="read each repository due (the root and the scope, every 7 "
                         "days) for conclusions nobody wrote down, and file proposals")
    pp.add_argument("--scope", action="append", metavar="REPO",
                    help="with --capture: a repository in the run's scope; repeatable")
    pp.add_argument("--harness", metavar="NAME",
                    help="with --capture: the headless harness (the tick passes its own)")
    pp.add_argument("--model", metavar="NAME", help="with --capture: the harness model, if any")
    pp.add_argument("--force", action="append", metavar="REPO",
                    help="with --capture: read this repository even if not due")
    pp.add_argument("--dry-run", action="store_true",
                    help="with --capture: save the launch text, launch nothing")
    pp.set_defaults(fn=cmd_proposals)

    co = sub.add_parser("coherence", help="dark-region checks: generated-artifact "
                                          "freshness, catalog/filesystem, stale labels")
    co.add_argument("path", nargs="?", default=".")
    co.add_argument("--window", type=int, default=15,
                    help="stable-staleness lookback in commits (default 15)")
    co.add_argument("--quiet", action="store_true", help="only print on Errors")
    co.add_argument("--view", choices=("worktree", "index"), default="worktree",
                    help="source of bytes; pre-commit uses the exact staged index candidate")
    co.set_defaults(fn=cmd_coherence)

    c = sub.add_parser("changelog", help="draft a CHANGELOG entry from commits")
    c.add_argument("path", nargs="?", default=".")
    c.add_argument("--since", help="ref to start from (e.g. a version tag)")
    c.set_defaults(fn=cmd_changelog)

    wl = sub.add_parser("worklog", help="print a session-grouped view of the commit stream (on-demand; not committed)")
    wl.add_argument("path", nargs="?", default=".")
    wl.add_argument("--write", action="store_true", help="save a local (gitignored) WORKLOG.md snapshot; default prints to stdout")
    wl.set_defaults(fn=cmd_worklog)

    vm = sub.add_parser("vault-map", help="generate a map folder beside a folder "
                        "of domains, for markdown-vault tools: each thing's "
                        "structural references as links, the open work and the "
                        "newest commits per domain; writes only its own folder")
    vm.add_argument("vault", help="the folder that holds the domains (the one a "
                                  "vault tool opens)")
    vm.add_argument("--out", default=DEFAULT_OUT, metavar="NAME",
                    help=f"name of the generated folder (default: {DEFAULT_OUT!r})")
    vm.add_argument("--views", choices=VIEW_KINDS,
                    help="also write view files in one named tool's own format; "
                         "omitted, only plain notes are written — no tool is assumed")
    vm.add_argument("--commits", type=int, default=30, metavar="N",
                    help="commits per domain in Recent changes (default 30; 0 omits them)")
    vm.set_defaults(fn=cmd_vault_map)

    rf = sub.add_parser("refresh", help="floor-only domain refresh: report version "
                                        "delta + unseen CHANGELOG; --seal bumps seen")
    rf.add_argument("path", nargs="?", default=".", help="the domain directory")
    rf.add_argument("--seal", action="store_true",
                    help="after adoption: bump framework_version_seen in domain AGENTS.md")
    rf.set_defaults(fn=cmd_refresh)

    sk = sub.add_parser("skills", help="workspace skills as standard Agent "
                        "Skills (`skills/<name>/SKILL.md`): `sync` copies each "
                        "to every harness folder and removes the retired "
                        "ritual commands it wrote; `migrate` converts the older "
                        "`skills/*.skill.md` layout (dry run unless --apply); "
                        "`used` reads the record of skill use back from git")
    sk_sub = sk.add_subparsers(dest="skills_action", required=True)
    sk_sync = sk_sub.add_parser("sync", help="copy every skills/<name>/ folder "
                                "to each harness's skill folder, and remove "
                                "the retired ritual commands it provably "
                                "wrote; idempotent")
    sk_sync.add_argument("path", nargs="?", default=".")
    sk_sync.add_argument("--check", action="store_true",
                         help="write nothing; exit 1 when a copy or shortcut "
                         "is out of date")
    sk_mig = sk_sub.add_parser("migrate", help="move skills/*.skill.md into "
                               "skills/<name>/SKILL.md with git mv, rewrite "
                               "the paths, project the copies, and report the "
                               "semantic work left (role skills to dissolve, "
                               "boilerplate descriptions)")
    sk_mig.add_argument("path", nargs="?", default=".")
    sk_mig.add_argument("--apply", action="store_true",
                        help="act; without it the command is a dry run")
    sk_used = sk_sub.add_parser("used", help="which skills guided which "
                                "changes: `Skill:` lines in commit messages "
                                "and `skills_used` on things")
    sk_used.add_argument("path", nargs="?", default=".")
    sk_used.add_argument("--since", metavar="REV",
                         help="only commits after this revision")
    sk.set_defaults(fn=cmd_skills)

    done_cmd.add_parser(sub)

    d = sub.add_parser("doctor", help="probe the environment: floor prerequisites, "
                                      "history completeness (shallow clones), "
                                      "hook execution, framework version drift")
    d.add_argument("path", nargs="?", default=".")
    d.add_argument("--harness", choices=tuple(
        choice for choice in selection_choices() if choice != "none"),
                   help="show explicit adapter facts for one harness or all")
    d.set_defaults(fn=cmd_doctor)

    sc = sub.add_parser("scaffold", help="deterministic domain birth: templates, "
                                         "nested repo, .gitignore isolation, hook, "
                                         "first commit")
    sc.add_argument("path", help="folder to create (its name becomes the domain name)")
    sc.add_argument("--harness", choices=selection_choices(),
                    help="outer adapter projection: one harness, all, or none; "
                         "omitted, scaffold asks at a keyboard and refuses with "
                         "the list otherwise — never defaulted")
    sc.add_argument("--autopush", choices=("true", "false"), default="false",
                    help="birth-time publication authority (default false); "
                         "only an explicit true enables post-commit sends")
    sc.set_defaults(fn=cmd_scaffold)

    ai = sub.add_parser(
        "adapter-install",
        help="show and safely apply a project-local harness adapter diff")
    ai.add_argument("path", nargs="?", default=".")
    ai.add_argument("--harness", required=True,
                    choices=tuple(choice for choice in selection_choices()
                                  if choice != "none"),
                    help="one registered harness or all selected adapters")
    ai.add_argument("--dry-run", action="store_true",
                    help="show decisions and owned diff without writing")
    ai.add_argument(
        "--refresh-legacy", action="store_true",
        help="replace only an exact adapter-declared legacy managed fragment")
    ai.set_defaults(fn=cmd_adapter_install)

    h = sub.add_parser("install-hook", help="install the three mdllm git hooks (pre-commit, commit-msg, post-commit) and execution-test pre-commit where git supports it")
    h.add_argument("path", nargs="?", default=".")
    h.add_argument("--no-test", action="store_true",
                   help="skip the execution test (it fires a real pre-commit, "
                        "i.e. a full validate — minutes on a large domain, and "
                        "long enough to trip a harness tool timeout). The hook "
                        "is then installed but unproven, and says so.")
    h.add_argument("--uninstall", action="store_true",
                   help="remove only hooks demonstrably owned by mdllm for this repository")
    h.set_defaults(fn=cmd_install_hook)
    # Hook body is portable since v3.4.1: root/interpreter resolved at run time.

    rp = sub.add_parser("runtime-probe",
                        help="report, per interpreter candidate, whether it "
                             "exists and whether the floor's dependency loads "
                             "— the reproducible runtime check for any "
                             "harness's shell (framework root or a directly "
                             "opened nested domain)")
    rp.add_argument("path", nargs="?", default=".")
    rp.set_defaults(fn=cmd_runtime_probe)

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

    ms = sub.add_parser("mcp-serve", help="serve a domain's exposed face over MCP "
                        "— the cross-domain producing side (read-only). Default "
                        "transport is stdio (the client spawns the server); --http "
                        "serves the same face over Streamable HTTP, loopback-only "
                        "(public exposure waits for the OAuth 2.1 leg)")
    ms.add_argument("path", help="path to the domain directory to serve")
    ms.add_argument("--http", action="store_true",
                    help="serve over Streamable HTTP instead of stdio (endpoint /mcp)")
    ms.add_argument("--port", type=int, default=8765, help="HTTP port (default 8765)")
    ms.add_argument("--host", default="127.0.0.1",
                    help="HTTP bind host — loopback only; non-loopback is refused")
    ms.add_argument("--token", nargs="?", const="auto", default=None,
                    help="gate every HTTP request behind `Authorization: Bearer "
                         "<token>`; with no value, a per-run token is generated "
                         "and printed to stderr — the probe control for "
                         "tunnelled cross-machine reads (dies with the process)")
    ms.set_defaults(fn=cmd_mcp_serve)

    ic = sub.add_parser("imports-check", help="re-quarantine-on-drift: check a "
                        "domain's external imports against their sources' exposed faces "
                        "(both directions: stale = source moved, diverged = mirror moved)")
    ic.add_argument("path", nargs="?", default=".", help="the consumer domain")
    ic.set_defaults(fn=cmd_imports_check)

    et = sub.add_parser(
        "external-trust",
        help="review, hash-confirm, or revoke clone-local authority for one "
             ".mcp.json server entry; repository content is inert by default")
    et.add_argument("action", choices=("review", "trust", "revoke"))
    et.add_argument("server", nargs="?",
                    help="mcpServers name; omit for review-all or revoke-all")
    et.add_argument("--path", default=".", help="the consumer Git clone")
    et.add_argument("--hash", dest="expected_hash",
                    help="exact sha256 printed by `external-trust review` "
                         "(required for trust)")
    et.add_argument("--allow", nargs="+", choices=CAPABILITY_NAMES,
                    help="granular permissions to add: command/network/headers/"
                         "body-read")
    et.set_defaults(fn=cmd_external_trust)

    ec = sub.add_parser("estate-check", help="operator-axis batch of imports-check "
                        "over consumer roots — named explicitly, or (no args) the "
                        "local clones the estate-sync walk finds; ephemeral "
                        "per-consumer reads, never an index")
    ec.add_argument("paths", nargs="*", help="consumer domain roots; omit to walk "
                    "local clones (a filesystem fact, not an estate manifest)")
    ec.add_argument("--health", action="store_true",
                    help="instead of the membrane, the estate's own health per "
                         "repo: maintenance share of commits (30d/90d), fired-"
                         "trigger backlog and age, retrospective age, open "
                         "insights/conflicts/plans, cue precision, dispatch-digest "
                         "age — git and frontmatter facts, stdout only, `!` past a "
                         "spec-named threshold")
    # The health read (the-record-holds-unattended Phase 3) is dispatched
    # here, not inside imports_check: the membrane module must not depend
    # on the health module, which reads the trigger evaluator, which reads
    # the membrane.
    ec.set_defaults(fn=lambda args: (cmd_estate_health(args)
                                     if getattr(args, "health", False)
                                     else cmd_estate_check(args)))

    es = sub.add_parser("estate-sync", help="sync before orienting: fetch + "
                        "ff-only pull across the estate's repos (root + domain(s)/*); "
                        "completes a shallow clone's history; compares an "
                        "upstream-less branch with its same-name remote ref; "
                        "divergence reported, never resolved; never pushes; "
                        "--status = publication debt from cached refs, no network; "
                        "--require-fresh = fail if sync used cached or unresolved state")
    es.add_argument("paths", nargs="*", help="root to discover under (default .), "
                    "or several explicit repo paths")
    es.add_argument("--silence-exit", action="store_true",
                    help="exit 5 when the dispatcher is silent — the newest "
                         "dispatch digest on this machine is older than twice "
                         "the cadence the digests show — or a turn has stalled "
                         "in a walked workspace that runs loops (an unpublished "
                         "commit or an unanswered open ticket past the stall window, "
                         "1h unless the clone declares one); the lines print either "
                         "way, this is the ring a scheduled task can wake on")
    es_mode = es.add_mutually_exclusive_group()
    es_mode.add_argument("--status", action="store_true",
                         help="no network: report unpushed/diverged/dirty repos only "
                              "(the session-end publication-debt view)")
    es_mode.add_argument("--require-fresh", action="store_true",
                         help="operator-requested manual mode: return nonzero if "
                              "any repo used cached state or could not complete "
                              "its safe inbound sync")
    es.add_argument("--timeout", type=int, default=20,
                    help="seconds per network call before degrading (default 20)")
    es.set_defaults(fn=cmd_estate_sync)

    asm = sub.add_parser("assemble", help="config-driven estate assembly for an "
                         "environment that started without one: clone the "
                         "configured domains, resolve real default branches "
                         "(never guessing), install floor hooks, set identity, "
                         "leak-check, then per domain run sync + session-start "
                         "--contract (the Tier-0 contract enters the "
                         "transcript) + full triggers + imports coverage; "
                         "closes with the BRANCH MAP and an honest handoff. "
                         "Credentials: ambient, or GH_PAT/MDLLM_GIT_TOKEN "
                         "command-scoped")
    asm.add_argument("--config", required=True,
                     help="flat KEY=VALUE file: GIT_NAME, GIT_EMAIL, DOMAINS "
                          "(whitespace-separated owner/repo or URLs)")
    asm.add_argument("filters", nargs="*",
                     help="assemble only domains matching these terms "
                          "(case-insensitive substring); none = all")
    asm.add_argument("--root", default=".",
                     help="workspace root holding domains/ (default .)")
    asm.set_defaults(fn=cmd_assemble)

    cloud = sub.add_parser("cloud", help="configure, prepare and inspect a multi-repository hosted workspace around the host's checkout")
    cloud.add_argument("operation", choices=("configure", "check", "prepare", "probe", "status", "start"))
    cloud.add_argument("path", nargs="?", default=".")
    cloud.add_argument("--harness", choices=tuple(sorted(adapter_names())))
    cloud.add_argument("--out", help="artifact destination; defaults to the private .bundle-build directory")
    cloud.add_argument("--config", help="existing environment.json manifest")
    cloud.add_argument("--workspace-directory", help="host clone base; defaults to framework/domain or framework/repositories by primary kind")
    cloud.add_argument("--layout", choices=("nested", "siblings"),
                       help="render for nested or host-managed sibling checkouts (default: nested)")
    cloud.add_argument("--primary-kind", choices=("domain", "repository"), default="domain")
    cloud.add_argument("--repository", help="manifest repository name for agent-invoked cloud start")
    cloud.add_argument("--maintenance", action="store_true", help="prepare a resumed cached checkout")
    cloud.add_argument("--preview", action="store_true", help="render a clean unpublished commit privately for review; never a deployable bundle")
    cloud.set_defaults(fn=cmd_cloud)

    bd = sub.add_parser("bundle", help="render a harness's estate-level "
                        "distribution bundle from framework-owned templates — "
                        "config derived from the local estate's remotes and "
                        "git identity; output is PRIVATE (names your repos) "
                        "and lands in a gitignored build directory")
    bd.add_argument("--harness", required=True, choices=tuple(
        sorted(adapter_names())),
        help="a registered harness implementing the bundle port")
    bd.add_argument("--out", default=None,
                    help="output directory (default .bundle-build/<harness>/)")
    bd.add_argument("--hash", action="store_true",
                    help="print the canonical mechanism hash only (run-time "
                         "currency: a built bundle compares its stamp to this)")
    bd.set_defaults(fn=cmd_bundle)

    pb = sub.add_parser("publish", help="guarded publication: push the current "
                        "commit only with standing literal git.autopush: true "
                        "or an explicit one-shot human instruction; then use the "
                        "repo's REAL default branch — branch READ "
                        "(mdllm.defaultbranch / origin HEAD), never typed; "
                        "checkout must match; remote ref must already exist "
                        "(never creates one); fast-forward only; remote tip "
                        "re-verified. Where AGENTS.md declares "
                        "git.publish_after_green, the commit first goes to a "
                        "candidate branch (exit 4: waiting) and the default "
                        "branch moves only once that exact commit has passed "
                        "the named workflow. Credentials: ambient, or GH_PAT / "
                        "MDLLM_GIT_TOKEN via a command-scoped header (never "
                        "on disk, redacted from output) for ephemeral "
                        "containers where autopush honestly fails")
    pb.add_argument("path", nargs="?", default=".")
    pb.add_argument("--authorize-once", action="store_true",
                    help="record the operator's explicit authority for this one "
                         "publish when standing git.autopush is off; agents must "
                         "not infer or self-grant this irreversible authority")
    pb.add_argument("--accept-red", action="store_true",
                    help="a person's acceptance of publishing without passing "
                         "public tests, where git.publish_after_green is "
                         "declared; needs its reason as a new CHANGELOG line, "
                         "and agents must not infer it")
    pb.set_defaults(fn=cmd_publish)

    ap_ = sub.add_parser("autopush", help="post-commit publication leg: push the "
                         "current branch to its upstream only when AGENTS.md declares "
                         "literal git.autopush: true (all other states are off); "
                         "bounded, never forces, "
                         "rejection surfaced as DIVERGED never resolved; exit 0 always")
    ap_.add_argument("path", nargs="?", default=".")
    ap_.add_argument("--timeout", type=int, default=20,
                     help="seconds before the push degrades to publication debt")
    ap_.set_defaults(fn=cmd_autopush)

    cd = sub.add_parser("candidates", help="pre-commit advisory: for staged "
                        "MODIFIED things whose frontmatter appears, disappears or "
                        "changes identity, surface the cue question (a modification's "
                        "question is the gate's: `cues --staged`) and the serve-side notice "
                        "(exposed => this change publishes); never blocks, exit 0 always")
    cd.add_argument("path", nargs="?", default=".")
    cd.add_argument("--view", choices=("worktree", "index"), default="worktree",
                    help="source of thing metadata; the pre-commit hook uses index")
    cd.set_defaults(fn=cmd_candidates)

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

    rk = sub.add_parser("reckon", help="the reckoning: every attention item's "
                        "disposition candidate with its evidence — active insights, "
                        "open conflicts, open cues, fired triggers, imported mirrors, "
                        "stale work — in three bands: mechanical (derivable from a field "
                        "or a git fact), settled (the agent decides by citing the "
                        "record), residue (the operator rules). Read-only; exit 0; "
                        "it proposes and never marks a verdict")
    rk.add_argument("path", nargs="?", default=".")
    rk.add_argument("--imports", action="store_true",
                    help="also reckon the imported mirrors (reads the membrane: "
                         "stale → re-pin, withdrawn → retire, diverged → residue)")
    rk.add_argument("--apply", action="store_true",
                    help="apply the mechanical band in place — a status derivable "
                         "from a field or a git fact (promote, resolve, complete); "
                         "never the settled or residue bands, never a trigger; "
                         "commit the result as `reckon:`")
    rk.add_argument("--rates", action="store_true",
                    help="one line: intake, disposed, walks against definition-"
                         "surface changes in the last 7 days, and the bands now — "
                         "the same line session-start emits")
    rk.add_argument("--close", action="store_true",
                    help="what a session end owes: the mechanical band applied "
                         "and the backlog chased — ten decisions a day while one "
                         "stands, or the band emptied: the oldest residue first, "
                         "then workflow items, cues and fired triggers, then the "
                         "longest-waiting; the commit gate refuses "
                         "a `session-end:` commit until it is met. Unattended "
                         "(MDLLM_UNATTENDED): the mechanical band only, the rest "
                         "drafted")
    rk.add_argument("--composition", action="store_true",
                    help="also list the composition pre-filter (retrospective.md "
                         "scan 5): pairs of active insights sharing two or more "
                         "linked_things targets, a shared spec counting for nothing — "
                         "merge candidates for the agent to judge, never merged by the "
                         "floor")
    rk.add_argument("--keep", metavar="ID",
                    help="hold one item, written in one move: `disposition: "
                         "keep-active` (insight, conflict or work — one field set), "
                         "the reason, and the next look (`settles_when`, one interval "
                         "out unless --until)")
    rk.add_argument("--reason", help="with --keep: why it stays, in one line")
    rk.add_argument("--until", metavar="YYYY-MM-DD",
                    help="with --keep: when to look again")
    rk.set_defaults(fn=cmd_reckon)

    wf = sub.add_parser("workflows", help="workflows and their runs: each "
                        "definition with its carrier-derived runs by stage and "
                        "the departures history shows since it last changed; "
                        "--emergent adds the paths the record supports as a "
                        "workflow no definition binds, with evidence; read-only "
                        "except --draft; exit 0")
    wf.add_argument("path", nargs="?", default=".")
    wf.add_argument("--emergent", action="store_true",
                    help="mine the commit stream for paths things of one type "
                         "keep travelling — three or more stages, across days, "
                         "no same-day bookkeeping, no generic lifecycles; names "
                         "an unbound definition that already overlaps")
    wf.add_argument("--draft", action="store_true",
                    help="with --emergent: write each candidate with no "
                         "overlapping definition as a workflow-definition marked "
                         "origin: inferred, bound to its carrier, edges from what "
                         "was observed — the skeleton the agent completes; never "
                         "overwrites")
    wf.set_defaults(fn=cmd_workflows)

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

    pc = sub.add_parser("precommit", help="the pre-commit legs (boundary + "
                        "validate + coherence + the cue gate + the workspace's "
                        "own checks + candidates) run "
                        "concurrently against one frozen candidate tree; "
                        "composes the individual commands without changing "
                        "their semantics; the cue gate refuses or reports per "
                        "the repository's git gate")
    pc.add_argument("path", nargs="?", default=".")
    pc.set_defaults(fn=cmd_precommit)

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

    # The CLI's inventory is a composition-root fact. Hand it DOWN to the
    # checks that need it (`docs`, and `coherence`'s docs leg) rather than
    # letting a lower module import this one — that cycle is refused by
    # the architecture gate, function-local import or not. Computed once
    # the parser is complete, so the `docs` row itself is in the set.
    rows = rows_from_parser(p)
    co.set_defaults(fn=partial(cmd_coherence, cli_rows=rows))
    dc.set_defaults(fn=partial(cmd_docs, rows=rows))
    return p


def main() -> int:
    # Windows consoles default to a legacy codepage; spec prose is UTF-8.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    args = build_cli().parse_args()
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
