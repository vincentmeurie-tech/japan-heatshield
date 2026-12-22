# Execute from japan-heatshield repository root. No tracked changes.
$ErrorActionPreference = 'Stop'
$root = (Get-Location).Path
$log = [System.Collections.Generic.List[string]]::new()
$probeEnv = Join-Path $env:TEMP ('JapanHeatShield-C9-eccodes-' + [guid]::NewGuid().ToString('N'))
$report = Join-Path $env:TEMP ('JapanHeatShield-C9-GRIB-Probe-' + [guid]::NewGuid().ToString('N') + '.json')
$stderr = "$report.stderr.txt"
function Invoke-Checked {
    param([string]$Label, [string]$Exe, [string[]]$Arguments)
    $log.Add("===== $Label =====")
    & $Exe @Arguments
    $code = $LASTEXITCODE
    $log.Add("Exit code: $code")
    if ($code -ne 0) { throw "$Label failed ($code)." }
}
try {
    if (-not (Test-Path -LiteralPath 'pyproject.toml')) { throw 'Run from repository root.' }
    $status = @(& git status --porcelain)
    if ($LASTEXITCODE -ne 0 -or $status.Count -ne 0) { throw 'Working tree is not clean.' }
    $basePython = Join-Path $root '.venv/Scripts/python.exe'
    $sample = 'data/raw/jma/forecast/pilot/mesmodel_171205.zip'
    if ((Get-FileHash -LiteralPath $sample -Algorithm SHA256).Hash -ne '8DC4C542DF80174D0A53BE3926696189918046A1992A4FEF1B5ED35DF2FBE5BA') {
        throw 'Sample fingerprint differs.'
    }
    if ((Get-FileHash -LiteralPath "$sample.metadata.json" -Algorithm SHA256).Hash -ne '4E7D4D2DE8F93F12F3E055B9977E7D314FAC1F31ECD2D3D3927C76DD1D9ED32E') {
        throw 'Sample metadata fingerprint differs.'
    }
    $probe = Join-Path $PSScriptRoot 'probe_grib.py'
    Invoke-Checked 'Synthetic binary framing checks' $basePython @($probe,'--selftest')
    Invoke-Checked 'Temporary isolated decoder environment' $basePython @('-m','venv',$probeEnv)
    $python = Join-Path $probeEnv 'Scripts/python.exe'
    Invoke-Checked 'Install pinned ecCodes Windows wheel' $python @('-m','pip','install','--only-binary=:all:','eccodes==2.51.0','numpy==2.5.5')
    Invoke-Checked 'Decoder import and version' $python @('-c','import eccodes; print(eccodes.__version__, eccodes.codes_get_api_version())')
    $log.Add('===== Offline inspection =====')
    # Redirect stdout and stderr independently, without mixing diagnostic warnings into JSON.
    $process = Start-Process -FilePath $python -ArgumentList @(('"' + $probe + '"')) -WorkingDirectory $root -RedirectStandardOutput $report -RedirectStandardError $stderr -Wait -PassThru
    $code = $process.ExitCode
    $log.Add("Exit code: $code")
    if ($code -ne 0) { throw 'GRIB probe failed.' }
    $p = Get-Content -LiteralPath $report -Raw | ConvertFrom-Json
    $summary = [ordered]@{
        scope = $p.scope
        python = $p.python
        eccodes_python = $p.eccodes_python
        eccodes_library = $p.eccodes_library
        numpy = $p.numpy
        raw_unchanged = $p.raw_unchanged
        report_path = $report
        report_sha256 = (Get-FileHash -LiteralPath $report -Algorithm SHA256).Hash
        members = @(
            foreach ($m in $p.members) {
                [ordered]@{
                    name = $m.name
                    size_bytes = $m.size_bytes
                    sha256 = $m.sha256
                    binary_framing = $m.binary_framing
                    eccodes_fields = $m.eccodes_fields
                    field_counts_match = $m.field_counts_match
                    duplicate_descriptor_time_keys = $m.duplicate_descriptor_time_keys
                    decoded_surface_values = $m.decoded_surface_values
                    descriptor_groups = @($m.groups).Count
                    surface_fields = @(
                        if ($m.name -like '*_Lsurf_*') {
                            foreach ($g in $m.groups) {
                                [ordered]@{
                                    descriptor = $g.descriptor
                                    time_support = $g.time_support
                                    fields = $g.fields
                                    decoded_cells = $g.decoded_cells
                                    missing_cells = $g.missing_cells
                                    nonfinite_cells = $g.nonfinite_cells
                                    minimum = $g.minimum
                                    maximum = $g.maximum
                                    number_of_missing_disagreements = $g.number_of_missing_disagreements
                                }
                            }
                        }
                    )
                }
            }
        )
    }
    $log.Add(($summary | ConvertTo-Json -Depth 12))
    if (@($p.members | Where-Object { -not $_.field_counts_match }).Count -gt 0) {
        $log.Add('WARNING: physical field count and decoded field count differ.')
    }
    $log.Add("Full report: $report")
    $log.Add('===== Git status after =====')
    $log.Add(((& git status --short --branch) -join "`n"))
} catch {
    $log.Add("STOP: $($_.Exception.Message)")
    if (Test-Path -LiteralPath $stderr) {
        $log.Add((Get-Content -LiteralPath $stderr -Raw))
    }
    throw
} finally {
    if (Test-Path -LiteralPath $probeEnv) { Remove-Item -LiteralPath $probeEnv -Recurse -Force }
    $result = $log -join "`r`n"
    $result
    $result | Set-Clipboard
    Write-Host 'Report copied to clipboard.'
}
