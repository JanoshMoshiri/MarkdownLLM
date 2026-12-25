<#
The dispatcher's tick — one command a scheduler runs on the machine that holds
the substrate (dispatcher-ticks-headless-on-the-substrate-machine-2026-09-23).

It composes the launch with `mdllm dispatch-payload` (the standing prompt,
the scope, the stop condition, the launch context — emitted whole, never
pointed at) and hands it to a harness's headless mode. No application need be
open: the harness must be installed, signed in under the task's user, and
pre-trusted for the tools the run uses. That trust is the operator's grant and
is passed here as -HarnessArgs; the defaults below are a proposal, not a policy.

  .\tools\dispatch\tick.ps1 -Scope domain/<name>
  .\tools\dispatch\tick.ps1 -Scope domain/a,domain/b -Harness codex
  .\tools\dispatch\tick.ps1 -DryRun            # print the command, launch nothing

Register it (the operator's act — one hand-registered task is an install; a
second seat owes the generated, doctor-checked entry the design named):

  schtasks /Create /TN "MarkdownLLM dispatch tick" /SC DAILY /ST 08:00 /RL LIMITED ^
    /TR "powershell.exe -NoProfile -ExecutionPolicy Bypass -File C:\Users\<user>\Projects\MarkdownLLM\tools\dispatch\tick.ps1 -Scope domain/<name>"

Every launch is marked unattended (MDLLM_UNATTENDED=1): the commit gate then
tells the run to raise and file the cue question, never to ask a human who is
not there (the-walk-runs-on-detection-the-ruling-is-the-residue-2026-10-05).

Beside the launch, two jobs (`mdllm dispatch-jobs`, tools/markdownllm/dispatch_jobs.py),
each reporting through the return path session start reads:
  before it, --preflight writes a result naming each repo in scope the run will
  skip (uncommitted, diverged, or missing a launch setting it declares), so a
  skip is never only a line in this log;
  after it, --lookback runs each due fortnightly look-back (the root and the
  scope): a draft retrospective with a proposed verdict on every open insight
  and past promotion, committed, nothing applied. -SkipLookback turns it off.
A third, `mdllm proposals --capture` (tools/markdownllm/capture.py), runs last so it
can read the look-back's verdicts: every 7 days per repo it looks for conclusions
nobody wrote down and files proposals the operator is asked about at session start.
It writes to no repository. -SkipCapture turns it off.
Neither can stop the launch or change the tick's exit code: each runs in a
shell of its own, and a crash is a line in the log.

Guards, in order: one tick at a time per clone (a pid lock under .git/, a
stale lock is taken); every launch carries a stop condition (the prompt
refuses one without); the run's output is logged under .git/mdllm-dispatch/,
per clone, never committed. The digest the run writes is the repo's, per
dispatch-digest-home-2026-08-29.
#>
param(
    [string[]]$Scope = @(),
    [ValidateSet('claude', 'codex')][string]$Harness = 'claude',
    [string]$StopCondition = 'queue drained, or 25 minutes of work, whichever comes first',
    [string]$Name = 'windows-task',
    [string]$Model,       # Claude only — an alias ('opus') or full name ('claude-opus-5-5');
                          # ignored if -HarnessArgs overrides the default launch outright.
    [string[]]$HarnessArgs,
    [switch]$SkipLookback,
    [switch]$SkipCapture,
    [switch]$DryRun
)
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$stamp = Get-Date -Format 'yyyy-MM-ddTHH-mm-ss'
$logDir = Join-Path $root '.git\mdllm-dispatch'
New-Item -ItemType Directory -Force $logDir | Out-Null
$log = Join-Path $logDir "$stamp.log"
$lock = Join-Path $logDir 'tick.pid'

# One tick at a time. A lock whose process is gone is stale and is taken.
if (Test-Path $lock) {
    $pid0 = Get-Content $lock -ErrorAction SilentlyContinue
    if ($pid0 -and (Get-Process -Id $pid0 -ErrorAction SilentlyContinue)) {
        "tick: another tick is running (pid $pid0) — refusing; exit 3" | Tee-Object -FilePath $log -Append
        exit 3
    }
}
Set-Content $lock $PID

# One of the jobs beside the launch, in a child shell. mdllm.ps1 sets its own
# ErrorActionPreference to Stop, so called in this process its first stderr
# line crossing `2>&1` ended the tick under Windows PowerShell 5.1, whatever
# this script's own preference said: a preflight that crashed took the daily
# launch with it. Nothing here throws, and nothing here sets the exit code.
function Invoke-DispatchJob([string]$Label, [string]$Command, [string[]]$JobArgs) {
    $ErrorActionPreference = 'Continue'
    try {
        $shell = (Get-Process -Id $PID).Path
        & $shell -NoProfile -NonInteractive -ExecutionPolicy Bypass -File (Join-Path $root 'tools\mdllm.ps1') `
            $Command $root @JobArgs 2>&1 | ForEach-Object { "$_" } | Tee-Object -FilePath $log -Append
        "$Label ended: exit $LASTEXITCODE" | Tee-Object -FilePath $log -Append
    }
    catch {
        "$Label ended: could not run - $_" | Tee-Object -FilePath $log -Append -ErrorAction SilentlyContinue
    }
}

try {
    $context = "$Name@$env:COMPUTERNAME"
    $scopeArgs = @()
    foreach ($s in $Scope) { $scopeArgs += @('--scope', $s) }
    "tick $stamp  context=$context  scope=$(if ($Scope) { $Scope -join ',' } else { '(estate-wide walk)' })" | Tee-Object -FilePath $log -Append
    # A repo the run will skip is named through the return path, not only here:
    # first, so a launch refused below (every repo in scope left out) is told too.
    if (-not $DryRun) { Invoke-DispatchJob 'preflight' 'dispatch-jobs' (@('--preflight') + $scopeArgs) }
    $payload = Join-Path $logDir "$stamp.payload.md"
    Push-Location $root
    try {
        & (Join-Path $root 'tools\mdllm.ps1') dispatch-payload . @scopeArgs `
            --stop-condition $StopCondition --launch-context $context | Set-Content -Path $payload -Encoding utf8
        if ($LASTEXITCODE -ne 0) {
            "dispatch-payload refused this launch (exit $LASTEXITCODE): nothing launched; the preflight's results say why" | Tee-Object -FilePath $log -Append
            throw "dispatch-payload exited $LASTEXITCODE"
        }
    }
    finally { Pop-Location }

    # The harness command. Both read the whole launch text as their prompt and
    # exit when the run ends; neither needs an application open.
    if (-not $HarnessArgs) {
        $HarnessArgs = switch ($Harness) {
            # Claude Code: headless print mode. The tools a dispatch run needs
            # (git, the floor, file edits) are pre-trusted here — review before
            # registering; widen or narrow to taste.
            'claude' {
                $a = @('-p', '--output-format', 'text', '--permission-mode', 'acceptEdits',
                       '--allowedTools', 'Bash(git:*)', 'Bash(python:*)', 'Bash(*mdllm*)', 'Edit', 'Write', 'Read', 'Glob', 'Grep')
                if ($Model) { $a += @('--model', $Model) }
                $a
            }
            # Codex: one non-interactive turn in the estate root.
            'codex'  { @('exec', '--cd', $root, '--full-auto') }
        }
    }
    $cmdline = "$Harness $($HarnessArgs -join ' ')  < $payload"
    "launch: $cmdline" | Tee-Object -FilePath $log -Append
    if ($DryRun) { "dry run — payload at $payload, nothing launched" | Tee-Object -FilePath $log -Append; exit 0 }

    # No human at this seat: the commit gate (`mdllm cues --staged`) reads
    # this and says raise-and-file instead of ask.
    $env:MDLLM_UNATTENDED = '1'
    Push-Location $root
    try {
        $text = Get-Content $payload -Raw
        # A harness may write to stderr and still finish well. Under 'Stop',
        # Windows PowerShell 5.1 turns the first stderr line that crosses
        # `2>&1` into a terminating error: the script died here, the closing
        # line below was never written, and the task exited 1 after a run
        # that had worked (every working run from 2026-11-06 to 2026-12-20).
        # So stderr is plain text for the length of the launch, and the
        # harness's own exit code is what the tick reports.
        $ErrorActionPreference = 'Continue'
        $global:LASTEXITCODE = 127   # what stands if the harness cannot be started at all
        if ($Harness -eq 'codex') {
            & $Harness @HarnessArgs $text 2>&1 | ForEach-Object { "$_" } | Tee-Object -FilePath $log -Append
        } else {
            $text | & $Harness @HarnessArgs 2>&1 | ForEach-Object { "$_" } | Tee-Object -FilePath $log -Append
        }
        $code = $LASTEXITCODE
    }
    finally { $ErrorActionPreference = 'Stop'; Pop-Location }
    "tick ended: $Harness exited $code" | Tee-Object -FilePath $log -Append

    # The fortnightly look-back, after the dispatch run has committed its own
    # work. Its outcome reaches session start as a result file; the tick's
    # exit stays the dispatch harness's.
    if (-not ($SkipLookback -and $SkipCapture)) {
        $lbModel = $Model
        if (-not $lbModel -and $HarnessArgs) {
            $i = [array]::IndexOf($HarnessArgs, '--model')
            if ($i -ge 0 -and $i + 1 -lt $HarnessArgs.Count) { $lbModel = $HarnessArgs[$i + 1] }
        }
        $lbArgs = @('--harness', $Harness)
        if ($lbModel) { $lbArgs += @('--model', $lbModel) }
        if (-not $SkipLookback) {
            Invoke-DispatchJob 'look-back' 'dispatch-jobs' (@('--lookback') + $lbArgs + $scopeArgs)
        }
        if (-not $SkipCapture) {
            Invoke-DispatchJob 'capture' 'proposals' (@('--capture') + $lbArgs + $scopeArgs)
        }
    }
    exit $code
}
finally {
    Remove-Item $lock -ErrorAction SilentlyContinue
}
