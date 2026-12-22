# Run from the repository root; the existing research environment is used.
$ErrorActionPreference = 'Stop'
$root = (Get-Location).Path
$python = Join-Path $root '.venv/Scripts/python.exe'
$probe = Join-Path $PSScriptRoot 'probe_joint_support.py'
$log = [System.Collections.Generic.List[string]]::new()
function Invoke-Checked {
    param([string]$Label, [string]$Exe, [string[]]$Arguments)
    $log.Add("===== $Label =====")
    & $Exe @Arguments 2>&1 | ForEach-Object { $log.Add("$_"); Write-Host "$_" }
    $code = $LASTEXITCODE
    $log.Add("Exit code: $code")
    if ($code -ne 0) { throw "$Label failed ($code)." }
}
try {
    if (-not (Test-Path -LiteralPath 'pyproject.toml')) { throw 'Run from repository root.' }
    $status = @(& git status --porcelain)
    if ($LASTEXITCODE -ne 0 -or $status.Count -ne 0) { throw 'Working tree is not clean.' }
    Invoke-Checked 'Output excluded from Git' 'git' @('check-ignore','--','artifacts/research/feasibility/joint-support-profile.json')
    Invoke-Checked 'Synthetic support checks' $python @($probe,'--selftest')
    Invoke-Checked 'Cross-source empirical support' $python @($probe)
    Invoke-Checked 'Git status after' 'git' @('status','--short','--branch')
} catch {
    $log.Add("STOP: $($_.Exception.Message)")
    throw
} finally {
    $log -join "`r`n" | Set-Clipboard
    Write-Host 'Report copied to clipboard.'
}
