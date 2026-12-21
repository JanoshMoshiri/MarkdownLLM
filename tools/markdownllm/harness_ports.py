"""Adapter ports — the inward application contract of
vendor-harness-adapter-foundation.

Status: accepted and consumed. Drafted in Phase 2A, challenged and corrected
against the official Codex lifecycle shape in the Codex-owned Phase 2B
(evidence/codex-port-challenge-2026-08-11.md), and consumed by the adapter
registry (markdownllm/adapters/) since the Phase 2C extraction. Scaffold and
doctor speak to these ports; vendor config shapes live only in the adapters.

Design constraints these types encode (plan: "Narrow adapter ports"):

- **The lifecycle contract is inward-owned and vendor-neutral.** Intents name
  framework acts (estate-sync, session-start, validate) and ordering; they
  never name a vendor event, config key, or file format. How a harness
  guarantees the ordering is its adapter's problem. A handler array is not an
  ordering primitive: adapters for concurrently launched handlers must enter
  the neutral ordered runner through one managed handler.
- **Small interfaces, not a harness god-object.** Render produces new-project
  artifacts; Inspect reads existing ones without changing them; capabilities
  are data, so an adapter that cannot honour one is a report, not an
  exception. (The Probe port and the Install/Merge service are deliberately
  NOT drafted here: probing earns its shape from Phase 3's diagnostic work
  and merging from Phase 5's install command — drafting them now would be
  designing from zero consumers.)
- **Inspection is read-only.** An InspectionReport carries what was found —
  including local extensions and content the adapter does not own — and no
  method on any port mutates an existing file. Phase 5 owns mutation.

Vocabulary note: `LIFECYCLE_INTENTS` here must stay equal to the frozen
literal in tools/tests/test_adapter_contract.py — the test asserts it, so a
drift between the draft and the Phase 0 freeze fails loudly.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from types import MappingProxyType
from typing import Literal, Mapping, Protocol, runtime_checkable

DOMAIN_ROOT_ARG = "{domain_root}"
HANDLER_TIMEOUT_SECONDS = 120
LAUNCH_RESOLUTION_SECONDS = 10
LIFECYCLE_APPLICATION_SECONDS = 105
LIFECYCLE_RUNNER_RESERVE_SECONDS = 5
LIFECYCLE_OUTPUT_CHARACTERS = 2200
LIFECYCLE_OUTPUT_RESERVE_CHARACTERS = 200
# The startup-context envelope. Claude Code caps a hook's `additionalContext`
# at 10,000 characters, measured per string, with no setting to raise it
# (code.claude.com/docs/en/hooks; measured 2026-10-17 — a longer string is
# swapped for a file path and a 2,000-character preview, which the model is
# not asked to read). The session-start digest measured ~5,000 and the
# estate-sync report ~1,700 the same day, and the 2,200-character envelope
# above cut the digest mid-bullet on every line (session-start-hardening
# Phase 6). 200 under the cap: the margin for a harness that counts UTF-16
# units where this counts code points. The kernel (~22,000) is still
# deferred on this channel — session.py reads MDLLM_LIFECYCLE_CHANNEL.
STARTUP_CONTEXT_CHARACTERS = 9_800


@dataclass(frozen=True)
class LifecycleStep:
    """One deterministic-floor invocation in an ordered lifecycle binding.

    ``argv`` is inward-owned command data, not a shell string.  Adapters map
    ``DOMAIN_ROOT_ARG`` to their stable repository-root expression and encode
    the result for their own shell/config format.

    ``protected_seconds`` and ``protected_characters`` are the minimum time
    and model-visible output budgets that preceding steps must leave for this
    step.  Neither is a hard per-step ceiling: the current step may inherit
    capacity unused by earlier steps, while the binding's total envelopes
    remain absolute.
    """

    operation: str
    argv: tuple[str, ...] = (DOMAIN_ROOT_ARG,)
    protected_seconds: int = 50
    protected_characters: int = 900

    def __post_init__(self) -> None:
        if self.protected_seconds <= 0:
            raise ValueError("protected step budget must be positive")
        if self.protected_characters <= 0:
            raise ValueError("protected step output budget must be positive")


@dataclass(frozen=True)
class LifecycleBinding:
    """Vendor-neutral policy for one lifecycle moment.

    Tuple order is authoritative. ``delivery`` tells an adapter whether the
    result belongs in startup context or post-action feedback. ``failure`` is
    deliberately non-enforcing: harness hooks surface failures, while the Git
    pre-commit hook remains the complete enforcement boundary. The one
    exception is ``gate`` delivery: its step speaks in exit codes (1 refuses,
    0 opens, anything else refuses too and is attested failed — a gate whose
    step cannot run fails closed), and the adapter translates a refusal into
    the harness's own deny envelope for the tool call it precedes.
    ``failure`` names what the harness *carrier* does when it finds no floor
    to run at all: it surfaces, loudly, and continues — for a gate, because
    the carrier cannot then tell a commit from a call that mentions one, and
    the git hook behind it refuses the commit (fail closed;
    the-gate-is-git-the-harness-is-convenience-2026-12-02). Until 2026-12-02
    a gate whose step failed opened ("a broken floor must not lock the
    repository"); that reading is reversed.
    """

    moment: str
    steps: tuple[LifecycleStep, ...]
    delivery: Literal["context", "feedback", "gate"]
    failure: Literal["surface-and-continue"] = "surface-and-continue"
    total_timeout_seconds: int = LIFECYCLE_APPLICATION_SECONDS
    runner_reserve_seconds: int = LIFECYCLE_RUNNER_RESERVE_SECONDS
    output_limit_characters: int = LIFECYCLE_OUTPUT_CHARACTERS
    output_reserve_characters: int = LIFECYCLE_OUTPUT_RESERVE_CHARACTERS

    def __post_init__(self) -> None:
        if not self.steps:
            raise ValueError("a lifecycle binding requires at least one step")
        if self.total_timeout_seconds <= 0:
            raise ValueError("total lifecycle budget must be positive")
        if self.runner_reserve_seconds < 0:
            raise ValueError("runner reserve must be non-negative")
        application = self.total_timeout_seconds - self.runner_reserve_seconds
        if application <= 0:
            raise ValueError("runner reserve must leave application time")
        protected = sum(step.protected_seconds for step in self.steps)
        if protected > application:
            raise ValueError(
                "protected step budgets exceed lifecycle application budget")
        if self.output_limit_characters <= 0:
            raise ValueError("total lifecycle output budget must be positive")
        if self.output_reserve_characters < 0:
            raise ValueError("output reserve must be non-negative")
        output = (self.output_limit_characters
                  - self.output_reserve_characters)
        if output <= 0:
            raise ValueError("output reserve must leave model-visible output")
        protected_output = sum(
            step.protected_characters for step in self.steps)
        if protected_output > output:
            raise ValueError(
                "protected step output budgets exceed lifecycle output budget")


# The application contract: complete ordered invocations per lifecycle moment.
# session-start's ordering is semantic — orientation reads the git log, and
# the log is only whole after the fetch. post-write is advisory feedback; the
# git pre-commit hook remains the complete enforcement boundary and is NOT a
# harness intent (it is git-fs anchored, adapter-independent). pre-commit is
# the gate (the-verdict-is-asked-where-the-change-lands-2026-10-05): the one
# delivery that may refuse the harness action it precedes — the agent's
# `git commit` while a definition surface changes with no cue on disk — so
# the cue verdict is asked through the harness's own prompt where the change
# lands. It guards the agent's tool call, and is convenience: since
# 2026-12-02 the git pre-commit hook asks the same cue question of the staged
# candidate and the commit-msg hook asks the close of a `session-end:`
# message, for every commit from any hand
# (the-gate-is-git-the-harness-is-convenience-2026-12-02). The harness gate
# refuses earlier, prefills the walk and names the native prompt.
LIFECYCLE_BINDINGS: tuple[LifecycleBinding, ...] = (
    # Output on a context delivery is allocated reader-first — the last
    # step is the one the model acts on, so it takes what it needs before
    # the estate-sync report takes the rest, never below each step's
    # protected share (lifecycle_runner.py → _labelled). 450 keeps the
    # sync report's heading, its counts line and the first attention lines
    # when a busy digest leaves it nothing else.
    LifecycleBinding(
        moment="session-start",
        steps=(LifecycleStep(
                   "estate-sync", protected_seconds=75,
                   protected_characters=450),
               LifecycleStep(
                   "session-start", protected_seconds=25,
                   protected_characters=6000)),
        delivery="context",
        output_limit_characters=STARTUP_CONTEXT_CHARACTERS,
    ),
    LifecycleBinding(
        moment="post-write",
        steps=(LifecycleStep(
            "validate", (DOMAIN_ROOT_ARG, "--quiet"), protected_seconds=100,
            protected_characters=1900),),
        delivery="feedback",
    ),
    LifecycleBinding(
        moment="pre-commit",
        steps=(LifecycleStep(
            "cues", (DOMAIN_ROOT_ARG, "--staged"), protected_seconds=100,
            protected_characters=1900),),
        delivery="gate",
    ),
    # The write gate (done-first-working-model, 2026-12-16): the agent may not
    # edit an agreed test of done — a guarded file, the agreed block, the
    # Test of done section, or the agreement itself. A gate, because it must
    # refuse before the write; harness-anchored on purpose, because the
    # boundary is against the agent's tool call and the person's own editor
    # must stay free to change the test. `mdllm done run` is the backstop
    # every hand meets: it reads the agreed command from the agreed commit
    # and refuses to record a pass on drift.
    LifecycleBinding(
        moment="pre-write",
        steps=(LifecycleStep(
            "done", ("guard", DOMAIN_ROOT_ARG), protected_seconds=30,
            protected_characters=1900),),
        delivery="gate",
    ),
)

# Phase 0 froze this compact view. Keep it as a derived, immutable compatibility
# surface; the bindings above own arguments and delivery semantics.
LIFECYCLE_INTENTS: Mapping[str, tuple[str, ...]] = MappingProxyType({
    binding.moment: tuple(step.operation for step in binding.steps)
    for binding in LIFECYCLE_BINDINGS
})


@dataclass(frozen=True)
class HarnessContext:
    """Pure mechanical input to a projection — no host or vendor state.

    ``framework_root_rel`` is POSIX-style and relative to the domain Git root.
    A renderer must emit every target-platform variant it supports regardless
    of the host doing the rendering; absolute paths and host inspection do not
    belong in this context.
    """

    framework_root_rel: str
    bindings: tuple[LifecycleBinding, ...] = LIFECYCLE_BINDINGS

    def binding(self, moment: str) -> LifecycleBinding:
        for item in self.bindings:
            if item.moment == moment:
                return item
        raise KeyError(moment)


@dataclass(frozen=True)
class AdapterCapabilities:
    """What one adapter implements. Unsupported is data, never an exception —
    Liskov: every adapter answers the same questions honestly."""
    harness: str                     # e.g. "claude-code" — display identity only
    lifecycle_moments: tuple[str, ...] = ()  # inward moments it binds mechanically
    notes: str = ""                  # display only; never a diagnostic status


@dataclass(frozen=True)
class ManagedFragment:
    """The adapter-owned portion found inside an existing config artifact.
    `current` compares against what the SAME adapter's renderer would emit
    now — currency is derived from the renderer, never hand-maintained."""
    path: str                        # repo-relative artifact path
    present: bool                    # managed fragment is present
    artifact_present: bool = True    # containing config artifact exists
    readable: bool | None = None     # None when artifact is absent
    valid: bool | None = None        # None when absent or unreadable
    current: bool | None = None      # None when fragment absent/unreadable/invalid
    # A non-current fragment that exactly matches an adapter-declared
    # historical form. Recognition data only: it makes `known-legacy`
    # distinguishable from arbitrary staleness so a later, explicitly
    # authorised refresh can act on certainty rather than resemblance.
    # Unknown staleness leaves this None and stays a refusal.
    legacy_id: str | None = None
    intents_realised: dict[str, tuple[str, ...]] = field(default_factory=dict)
    issues: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        if not self.artifact_present and (self.present or any(
                value is not None for value in
                (self.readable, self.valid, self.current))):
            raise ValueError("an absent artifact has no fragment or file facts")
        if not self.present and self.current is not None:
            raise ValueError("an absent managed fragment has no currency")
        if self.readable is False and any(
                value is not None for value in (self.valid, self.current)):
            raise ValueError("an unreadable fragment has no validity/currency")
        if self.valid is False and self.current is not None:
            raise ValueError("an invalid fragment has no currency")
        if self.legacy_id is not None and self.current is not False:
            raise ValueError(
                "a recognised legacy fragment is by definition not current")


@dataclass(frozen=True)
class InspectionReport:
    """Read-only findings about a domain's existing adapter artifacts.
    Everything the adapter does NOT own is reported, byte-preserved, in
    `operator_owned` — permissions, local hook extensions, unrelated vendor
    settings. Flattening any of it is a defect (requirement 5)."""
    harness: str
    fragments: tuple[ManagedFragment, ...] = ()
    operator_owned: tuple[str, ...] = ()     # descriptions, never rewrites
    extensions: tuple[str, ...] = ()         # local deviations inside managed
    #                                          fragments, e.g. an extra flag on
    #                                          a startup command — reported,
    #                                          never normalised
    findings: tuple[str, ...] = ()           # cross-fragment ambiguity/warnings


@runtime_checkable
class RenderPort(Protocol):
    """Purely project managed artifacts from a context.

    Returns repo-relative path -> exact bytes; it never reads or writes the
    filesystem. The same projection is therefore safe to call for a new
    project or to derive desired bytes for currency/merge comparison. Writing
    or merging them is a separate caller's act.
    """

    def capabilities(self) -> AdapterCapabilities: ...

    def render(self, context: HarnessContext) -> dict[str, bytes]: ...


@runtime_checkable
class InspectPort(Protocol):
    """Parse existing artifacts without changing them. Must succeed (with an
    honest report) on every expected estate shape: absent, unreadable,
    malformed, schema-invalid, standard, composite, and locally extended.
    ``context`` lets inspection derive currency from the same renderer instead
    of maintaining a second expected fragment."""

    def capabilities(self) -> AdapterCapabilities: ...

    def inspect(self, domain_root: Path,
                context: HarnessContext) -> InspectionReport: ...


# --------------------------------------------------------------------------
# Service-facing ports (v1.6 return item 1). Every method a shared service
# calls on an adapter is declared here — an adapter that implements only
# Render/Inspect must pass through scaffold and doctor untouched, never crash
# them. Services test each port with isinstance and skip what an adapter does
# not offer; absence is a valid answer, not an error (Interface Segregation).


@runtime_checkable
class CloudWorkspacePort(Protocol):
    """Files and UI settings for a host that already clones the domain.

    The renderer is pure; the service owns source pins and file ownership.
    No method configures an external environment or grants project trust.
    """

    def cloud_artifacts(self, source_root: Path, config: Mapping) -> dict[str, bytes]: ...

    def cloud_settings(self, config: Mapping) -> Mapping[str, str]: ...


@runtime_checkable
class BundlePort(Protocol):
    """Estate-level distribution bundle for a run-time-bound harness.

    Some harnesses bind through no project artifact at all: an
    account-level bundle assembles the workspace at session run time
    (cowork-adapter plan, "a third adapter class"). This port renders
    that bundle from framework-owned templates. The adapter owns the
    content and its canonical mechanism hash; the caller owns gathering
    the estate config, writing bytes, and keeping the output private —
    a rendered bundle names the operator's repositories, so it must
    never enter the framework repo.

    ``bundle_hash`` is the run-time currency anchor: it hashes the
    MECHANISM (the templates), not the operator config, so an installed
    bundle can ask the framework it just cloned "is my mechanism still
    what you would render?" and report drift honestly.
    """

    def capabilities(self) -> AdapterCapabilities: ...

    def bundle(self, templates_root: Path,
               config: Mapping[str, str]) -> dict[str, bytes]: ...

    def bundle_hash(self, templates_root: Path) -> str: ...


@runtime_checkable
class ShortcutPort(Protocol):
    """Deliberate-ritual shortcut projections — inert files the operator
    invokes by hand, a separate concern from lifecycle hooks. The adapter
    owns only WHERE each template belongs; the caller owns placeholder
    substitution and writing."""

    def shortcut_sources(self, templates_root: Path) -> Mapping[str, Path]: ...


@runtime_checkable
class RetiredShortcutPort(Protocol):
    """Shortcut projections an adapter once wrote and no longer does — the
    ritual commands and prompts that became framework skills
    (`the-framework-ships-skills-for-its-own-operations-2026-12-17`).

    {workspace relpath: framework-relative path of the template it was
    rendered from}. The neutral service removes a workspace copy only when it
    matches a committed state of that template (git is the manifest); a copy
    it cannot prove it wrote is left and reported."""

    def retired_shortcuts(self) -> Mapping[str, str]: ...


@runtime_checkable
class SkillProjectionPort(Protocol):
    """Where a harness discovers project skills (skills-as-skills plan).

    A workspace skill's source is `skills/<name>/SKILL.md`; the harness reads
    a copy of the whole folder under each destination this port names (for
    example a harness's own skill folder). The adapter owns only WHERE; the neutral
    service (`markdownllm.skills`) copies every skill folder byte for byte,
    and the floor refuses a copy that differs from its source. Copies go to
    every registered destination, not only the selected harness's (operator
    ruling 2026-12-13, `skills-as-skills-2026-12-13`): they are inert text,
    and a workspace opened in a second harness then works without a
    reinstall."""

    def skill_destinations(self) -> tuple[str, ...]: ...


@runtime_checkable
class ScaffoldNoticePort(Protocol):
    """One adapter-owned line for scaffold's completion output. Display data
    only — never consulted for any decision."""

    def scaffold_guidance(self) -> str: ...


@dataclass(frozen=True)
class DiagnosticPresentation:
    """Adapter-supplied display strings for the shared doctor advisory —
    data, not behaviour. The install decision, extension surfacing, and
    status glyphs are doctor's neutral logic; only the vendor wording lives
    in the adapter. Pinned until Phase 3 settles the diagnostic vocabulary."""
    installed: str
    absent: str


@runtime_checkable
class DiagnosticPresentationPort(Protocol):
    def diagnostic_presentation(self) -> DiagnosticPresentation: ...


@dataclass(frozen=True)
class LifecycleAdmission:
    """Adapter-owned admission result before neutral lifecycle execution."""

    allowed: bool
    text: str


@runtime_checkable
class LifecycleAdmissionPort(Protocol):
    """Refuse a lifecycle event before any ordered step runs.

    Admission is optional. It verifies a harness-specific binding while the
    lifecycle service remains vendor-neutral. A refusal is advisory output,
    not a replacement for the Git enforcement floor.
    """

    def admit_lifecycle(
            self, domain_root: Path, context: HarnessContext,
            moment: str) -> LifecycleAdmission: ...


@runtime_checkable
class LifecycleOutputPort(Protocol):
    """Translate one neutral lifecycle execution into harness stdout.

    The application service owns step execution and evidence; the adapter
    owns only the event-specific output envelope.  In particular, a harness
    whose post-action stdout is ignored can serialize its documented feedback
    channel without teaching the neutral runner that vendor schema.
    """

    def format_lifecycle_output(
            self, moment: str, text: str, passed: bool) -> str: ...


@runtime_checkable
class HookInputPort(Protocol):
    """Translate a harness's own gate hook input into the shape the neutral
    gate reads: ``{"tool_input": {"command": ...}, "cwd": ...}``.

    Optional. A harness whose shell hook already sends ``tool_input.command``
    (Claude Code, Codex) needs no translation. One that names the call
    differently (Antigravity: ``toolCall.args.CommandLine``) maps it here, and
    maps every other tool to an input the gate does not guard.
    """

    def normalize_hook_input(self, raw: str) -> str: ...
