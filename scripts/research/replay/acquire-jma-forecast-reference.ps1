# C9a: public JMA sample and institutional reference acquisition only.
# Run from the repository root in Windows PowerShell or PowerShell 7.
$ErrorActionPreference = 'Stop'
$root = Join-Path (Get-Location).Path 'data/raw/jma/forecast'
$report = [System.Collections.Generic.List[object]]::new()
$invariant = [Globalization.CultureInfo]::InvariantCulture
Add-Type -AssemblyName System.IO.Compression.FileSystem

$requests = @(
    @{ name = 'reference/jma-sample-catalogue.html'; url = 'https://www.data.jma.go.jp/developer/gpv_sample.html'; kind = 'HTML' },
    @{ name = 'reference/jma-terms.html'; url = 'https://www.jma.go.jp/jma/en/copyright.html'; kind = 'HTML' },
    @{ name = 'reference/jmbsc-msm.html'; url = 'https://www.jmbsc.or.jp/jp/online/file/f-online10200.html'; kind = 'HTML' },
    @{ name = 'reference/kyoto-rish.html'; url = 'https://database.rish.kyoto-u.ac.jp/arch/jmadata/'; kind = 'HTML' },
    @{ name = 'reference/kyoto-original-gpv.html'; url = 'https://database.rish.kyoto-u.ac.jp/arch/jmadata/gpv-original.html'; kind = 'HTML' },
    @{ name = 'reference/dias-gpv.html'; url = 'https://search.diasjp.net/en/dataset/GPV'; kind = 'HTML' },
    @{ name = 'reference/dias-terms.html'; url = 'https://diasjp.net/en/terms/'; kind = 'HTML' },
    @{ name = 'reference/dias-download-help.html'; url = 'https://diasjp.net/en/use/howto_download/'; kind = 'HTML' },
    @{ name = 'reference/jma-wis-gsm.html'; url = 'https://www.wis-jma.go.jp/cms/gsm/'; kind = 'HTML' },
    @{ name = 'pilot/mesmodel_171205.zip'; url = 'https://www.data.jma.go.jp/developer/gpv_sample/mesmodel_171205.zip'; kind = 'ZIP' }
)

function Get-ResourceSummary {
    param([string]$Path, [string]$Kind)
    if ((Get-Item -LiteralPath $Path).Length -le 0) { throw 'Empty file.' }
    if ($Kind -eq 'HTML') {
        $str = [IO.File]::ReadAllText($Path)
        if ($str -notmatch '(?i)<html(?:\s|>)') { throw 'Expected HTML document.' }
        return [ordered]@{ kind = 'HTML'; title = [regex]::Match($str, '(?is)<title[^>]*>(.*?)</title>').Groups[1].Value.Trim() }
    }
    $zip = [IO.Compression.ZipFile]::OpenRead($Path)
    try {
        $entries = @(
            foreach ($entry in $zip.Entries) {
                if ($entry.Name) {
                    $stream = $entry.Open()
                    try {
                        $buffer = New-Object byte[] 4
                        $n = $stream.Read($buffer, 0, 4)
                        $magic = [Text.Encoding]::ASCII.GetString($buffer, 0, $n)
                    } finally { $stream.Dispose() }
                    [ordered]@{
                        path = $entry.FullName
                        size_bytes = $entry.Length
                        compressed_size_bytes = $entry.CompressedLength
                        grib_magic = ($magic -ceq 'GRIB')
                    }
                }
            }
        )
        if ($entries.Count -eq 0) { throw 'Empty ZIP.' }
        return [ordered]@{
            kind = 'ZIP'
            file_count = $entries.Count
            grib_magic_count = @($entries | Where-Object { $_.grib_magic }).Count
            entries = $entries
        }
    } finally { $zip.Dispose() }
}


try {
    if (-not (Test-Path -LiteralPath 'pyproject.toml')) { throw 'Run from the repository root.' }
    $null = & git check-ignore -- 'data/raw/jma/forecast/probe.json'
    if ($LASTEXITCODE -ne 0) { throw 'Raw forecast data is not excluded from Git.' }
    $null = & git status --porcelain
    if ($LASTEXITCODE -ne 0) { throw 'git status failed.' }

    if (@(& git status --porcelain).Count -ne 0) { throw 'Working tree is not clean.' }

    foreach ($request in $requests) {
        $path = Join-Path $root $request.name
        $sidecar = "$path.metadata.json"
        # Braces prevent PowerShell from treating the question mark as part of a variable name.
        $url = $request.url
        $temp = $null
        $metaTemp = $null
        try {
            if ((Test-Path -LiteralPath $path) -or (Test-Path -LiteralPath $sidecar)) {
                if (-not ((Test-Path -LiteralPath $path) -and (Test-Path -LiteralPath $sidecar))) {
                    throw 'Partial existing acquisition; refusing to overwrite.'
                }
                $meta = [IO.File]::ReadAllText($sidecar) | ConvertFrom-Json
                $hash = (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash
                if ($meta.sha256 -ne $hash -or $meta.requested_url -cne $url -or
                    $meta.http_status -ne 200 -or $meta.size_bytes -ne (Get-Item $path).Length) {
                    throw 'Existing resource or metadata is inconsistent; refusing to overwrite.'
                }
                $state = 'REUSED'
            } else {
                $null = New-Item -ItemType Directory -Force -Path (Split-Path -Parent $path)
                $temp = "$path.$([Guid]::NewGuid().ToString('N')).tmp"
                $metaTemp = "$sidecar.$([Guid]::NewGuid().ToString('N')).tmp"
                Write-Host "Acquiring $($request.name)"
                $started = [DateTime]::UtcNow.ToString('o', $invariant)
                $response = Invoke-WebRequest -UseBasicParsing -Uri $url -OutFile $temp -PassThru -TimeoutSec 600
                $completed = [DateTime]::UtcNow.ToString('o', $invariant)
                if ([int]$response.StatusCode -ne 200) { throw "HTTP $($response.StatusCode)" }
                $effective = $null
                if ($response.BaseResponse.ResponseUri) {
                    $effective = $response.BaseResponse.ResponseUri.AbsoluteUri
                } elseif ($response.BaseResponse.RequestMessage) {
                    $effective = $response.BaseResponse.RequestMessage.RequestUri.AbsoluteUri
                }
                if ([string]::IsNullOrWhiteSpace($effective)) { throw 'Effective URL unavailable.' }
                $actualUri = [Uri]$effective
                if ($actualUri.Scheme -ne 'https' -or
                    $actualUri.Host -notin @('www.jma.go.jp','www.data.jma.go.jp','www.wis-jma.go.jp','nezumi-demekin.wis-jma.go.jp','search.diasjp.net','diasjp.net','www.jmbsc.or.jp','database.rish.kyoto-u.ac.jp')) {
                    throw "Unexpected effective endpoint: $effective"
                }
                $null = Get-ResourceSummary $temp $request.kind
                $hash = (Get-FileHash -LiteralPath $temp -Algorithm SHA256).Hash
                $meta = [ordered]@{
                    requested_url = $url
                    effective_url = $effective
                    retrieval_started_at_utc = $started
                    retrieval_completed_at_utc = $completed
                    http_status = 200
                    content_type = [string]($response.Headers['Content-Type'] -join '; ')
                    size_bytes = (Get-Item -LiteralPath $temp).Length
                    sha256 = $hash
                }
                [IO.File]::WriteAllText($metaTemp, (($meta | ConvertTo-Json -Depth 4) + "`n"),
                    [Text.UTF8Encoding]::new($false))
                [IO.File]::Move($temp, $path)
                [IO.File]::Move($metaTemp, $sidecar)
                $state = 'ACQUIRED'
            }
            $summary = Get-ResourceSummary $path $request.kind
            $report.Add([ordered]@{
                path = $request.name
                state = $state
                sha256 = $hash
                metadata_sha256 = (Get-FileHash -LiteralPath $sidecar -Algorithm SHA256).Hash
                size_bytes = (Get-Item -LiteralPath $path).Length
                summary = $summary
            })
            Write-Host "$state $($request.name) : $($summary.kind)"
        } catch {
            $report.Add([ordered]@{
                path = $request.name
                state = 'FAILED'
                error = $_.Exception.Message
            })
            Write-Warning "$($request.name): $($_.Exception.Message)"
        } finally {
            if ($temp -and (Test-Path -LiteralPath $temp)) { Remove-Item -LiteralPath $temp }
            if ($metaTemp -and (Test-Path -LiteralPath $metaTemp)) { Remove-Item -LiteralPath $metaTemp }
            # No retries or parallel calls; respect the institutional access request.
            Start-Sleep -Seconds 5
        }
    }

} catch {
    $report.Add([ordered]@{ state = 'STOP'; error = $_.Exception.Message })
} finally {
    $out = [ordered]@{
        expected = $requests.Count
        preserved = @($report | Where-Object { $_.state -in @('ACQUIRED','REUSED') }).Count
        failures = @($report | Where-Object { $_.state -in @('FAILED','STOP') }).Count
        resources = @($report.ToArray())
    } | ConvertTo-Json -Depth 10
    $out
    $out | Set-Clipboard
    Write-Host 'Report copied to clipboard. No Git changes or historical archive download.'
}
