# C11: run from the project root. No package installation or tracked edits.
$ErrorActionPreference = 'Stop'
$root = (Get-Location).Path
$python = Join-Path $root '.venv/Scripts/python.exe'
$log = [System.Collections.Generic.List[string]]::new()
$times = [ordered]@{}
function Invoke-Checked {
    param([string]$Label, [string]$Exe, [string[]]$Arguments)
    $log.Add("===== $Label =====")
    $timer = [Diagnostics.Stopwatch]::StartNew()
    & $Exe @Arguments 2>&1 | ForEach-Object { $log.Add("$_"); Write-Host "$_" }
    $code = $LASTEXITCODE
    $timer.Stop()
    $times[$Label] = [Math]::Round($timer.Elapsed.TotalSeconds, 3)
    $log.Add("Exit code: $code")
    if ($code -ne 0) { throw "$Label failed ($code)." }
}
try {
    if (-not (Test-Path -LiteralPath 'pyproject.toml')) { throw 'Run from repository root.' }
    $status = @(& git status --porcelain)
    if ($LASTEXITCODE -ne 0 -or $status.Count -ne 0) { throw 'Working tree is not clean.' }
    $tracked = @(& git ls-files -- data/raw artifacts)
    if ($LASTEXITCODE -ne 0 -or $tracked.Count -ne 0) { throw 'Tracked data or artifacts.' }
    Invoke-Checked 'Git HEAD' 'git' @('rev-parse','HEAD')
    Invoke-Checked 'Dependencies' $python @('-m','pip','check')
    Invoke-Checked 'Ruff' $python @('-m','ruff','check','.')
    Invoke-Checked 'Formatting' $python @('-m','ruff','format','--check','.')
    Invoke-Checked 'Mypy' $python @('-m','mypy')
    Invoke-Checked 'Full test suite' $python @('-m','pytest','-q')
    Invoke-Checked 'Local resource footprint' $python @((Join-Path $PSScriptRoot 'profile_resources.py'))
    try {
        $ram = [int64](Get-CimInstance Win32_ComputerSystem -ErrorAction Stop).TotalPhysicalMemory
        $log.Add("Physical memory bytes: $ram")
    } catch { $log.Add('Physical memory bytes: unavailable') }
    $log.Add('===== Timings (seconds; current machine, no model training) =====')
    $log.Add(($times | ConvertTo-Json))
    Invoke-Checked 'Git diff check' 'git' @('diff','--check')
    Invoke-Checked 'Git status after' 'git' @('status','--short','--branch')
    if (@(& git status --porcelain).Count -ne 0) { throw 'Unexpected tracked changes.' }
} catch {
    $log.Add("STOP: $($_.Exception.Message)")
    throw
} finally {
    $reportPath = Join-Path $env:TEMP ('JapanHeatShield-C11-Audit-' + [guid]::NewGuid().ToString('N') + '.txt')
    [IO.File]::WriteAllText($reportPath, ($log -join "`r`n"), [Text.UTF8Encoding]::new($false))
    $log.Add("Audit report: $reportPath")
    $log.Add("Audit SHA256: $((Get-FileHash -LiteralPath $reportPath -Algorithm SHA256).Hash)")
    $log -join "`r`n" | Set-Clipboard
    Write-Host 'Audit report copied to clipboard.'
}
