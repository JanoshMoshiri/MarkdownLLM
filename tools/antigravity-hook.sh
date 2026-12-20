#!/bin/sh
# antigravity-hook.sh: the POSIX half of the Antigravity adapter's hook
# command (tools/markdownllm/adapters/antigravity.py).
#
# Antigravity runs a hook's one `command` string through `sh -c` here and
# `cmd /c` on Windows, so the rendered command cannot carry a pipe or a
# redirect: cmd would act on them. It hands over to this file instead, which
# may. Usage, as the adapter renders it:
#
#   sh <framework>/tools/antigravity-hook.sh <moment> <definition-hash>
#
# stdin is Antigravity's hook payload; stdout is Antigravity's hook output.
# It always exits 0: what it means is in what it prints.
#
# The commit gate (`pre-commit`) pays for the floor only when the payload
# looks like a commit, and fails closed: if the runner cannot run or exits
# with an error, the commit is denied with the remedy named. The neutral
# runner already denies when its own step errors; this covers the cases
# where the runner never starts. The git pre-commit hook asks the same
# question behind it.

MOMENT=${1:-}
HASH=${2:-}
SELF_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd) || SELF_DIR=""
INPUT=$(cat)

deny() {
  printf '%s\n' '{"decision":"deny","reason":"MarkdownLLM could not run its commit gate here ('"$1"'), so the commit is refused, not passed: a gate that cannot run fails closed. Run mdllm doctor . and mdllm runtime-probe . to find the cause, fix it, and commit again. The git pre-commit hook asks the same question behind this one."}'
  exit 0
}

notice() {
  case "$MOMENT" in
    session-start)
      printf '%s\n' '{"injectSteps":[{"systemMessage":{"systemMessage":"MarkdownLLM session-start could not run ('"$1"'). Run mdllm doctor . to find the cause; until then read AGENTS.md and kernel.md yourself."}}]}' ;;
    post-write)
      printf '%s\n' '{"overwriteResult":"The write completed. MarkdownLLM could not check it afterwards ('"$1"'); run mdllm validate . yourself."}' ;;
  esac
  exit 0
}

fail() {
  if [ "$MOMENT" = "pre-commit" ]; then deny "$1"; fi
  notice "$1"
}

if [ "$MOMENT" = "pre-commit" ]; then
  case "$INPUT" in
    *git*commit*) ;;
    *) exit 0 ;;
  esac
fi

ROOT=$(git rev-parse --show-toplevel 2>/dev/null) || ROOT=""
[ -n "$ROOT" ] || fail "no git repository"
[ -n "$SELF_DIR" ] && [ -f "$SELF_DIR/mdllm.sh" ] || fail "no framework runner"

OUT=$(printf '%s' "$INPUT" | sh "$SELF_DIR/mdllm.sh" harness-event antigravity \
  "$MOMENT" "$ROOT" "$HASH" 2>/dev/null)
STATUS=$?
[ "$STATUS" -eq 0 ] || fail "runner exit $STATUS"
[ -z "$OUT" ] || printf '%s\n' "$OUT"
exit 0
