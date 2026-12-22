# Run from the repository root. No installation or tracked changes.
$ErrorActionPreference = 'Stop'
$root = (Get-Location).Path
$report = Join-Path $env:TEMP ('JapanHeatShield-C9-Packing-' + [guid]::NewGuid().ToString('N') + '.json')
$log = [System.Collections.Generic.List[string]]::new()
try {
    if (-not (Test-Path -LiteralPath 'pyproject.toml')) { throw 'Run from repository root.' }
    $status = @(& git status --porcelain)
    if ($LASTEXITCODE -ne 0 -or $status.Count -ne 0) { throw 'Working tree is not clean.' }
    $python = Join-Path $root '.venv/Scripts/python.exe'
    $probe = Join-Path $PSScriptRoot 'probe_packing.py'
    $log.Add('===== Synthetic packing checks =====')
    $log.Add(((& $python $probe --selftest) -join "`n"))
    if ($LASTEXITCODE -ne 0) { throw 'Synthetic check failed.' }
    $log.Add('===== Independent binary inspection =====')
    & $python $probe | Set-Content -LiteralPath $report -Encoding UTF8
    if ($LASTEXITCODE -ne 0) { throw 'Binary probe failed.' }
    $p = Get-Content -LiteralPath $report -Raw | ConvertFrom-Json
    $log.Add(([ordered]@{
        scope = $p.scope
        raw_unchanged = $p.raw_unchanged
        surface_fields = $p.surface_fields
        temperature = $p.temperature | Select-Object -First 1
        humidity_cells = $p.humidity_cells
        humidity_above_100 = $p.humidity_above_100
        humidity_extrema_matches_eccodes = $p.humidity_extrema_matches_eccodes
        humidity = @($p.humidity)
        intervals = @($p.intervals)
        descriptor_counts = $p.descriptor_counts
        report_path = $report
        report_sha256 = (Get-FileHash -LiteralPath $report -Algorithm SHA256).Hash
    } | ConvertTo-Json -Depth 10))
    $log.Add('===== Git status after =====')
    $log.Add(((& git status --short --branch) -join "`n"))
    if ($LASTEXITCODE -ne 0) { throw 'Git status failed.' }
} catch {
    $log.Add("STOP: $($_.Exception.Message)")
    throw
} finally {
    $result = $log -join "`r`n"
    $result
    $result | Set-Clipboard
    Write-Host 'Report copied to clipboard.'
}
