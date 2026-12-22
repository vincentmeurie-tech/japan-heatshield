# C11a: institutional terms snapshots only. No forecast archive acquisition.
# Run from the repository root in Windows PowerShell or PowerShell 7.
$ErrorActionPreference = 'Stop'
$root = Join-Path (Get-Location).Path 'data/raw/feasibility/terms'
$report = [System.Collections.Generic.List[object]]::new()
$invariant = [Globalization.CultureInfo]::InvariantCulture

$requests = @(
    @{ name = 'pdl-japanese.html'; url = 'https://www.digital.go.jp/resources/open_data/public_data_license_v1.0'; kind = 'HTML' },
    @{ name = 'pdl-english.html'; url = 'https://www.digital.go.jp/en/resources/open_data/public_data_license_v1.0'; kind = 'HTML' },
    @{ name = 'fdma-terms.html'; url = 'https://www.fdma.go.jp/about/others/post3.html'; kind = 'HTML' },
    @{ name = 'jma-terms.html'; url = 'https://www.jma.go.jp/jma/en/copyright.html'; kind = 'HTML' },
    @{ name = 'estat-terms.html'; url = 'https://www.e-stat.go.jp/en/terms-of-use'; kind = 'HTML' },
    @{ name = 'statistics-bureau-terms.html'; url = 'https://www.stat.go.jp/english/info/riyou.html'; kind = 'HTML' },
    @{ name = 'moe-wbgt-terms.html'; url = 'https://www.wbgt.env.go.jp/tos.php'; kind = 'HTML' },
    @{ name = 'mlit-terms.html'; url = 'https://nlftp.mlit.go.jp/ksj/other/agreement_01.html'; kind = 'HTML' },
    @{ name = 'mlit-faq.html'; url = 'https://nlftp.mlit.go.jp/ksj/other/faq.html'; kind = 'HTML' }
)

function Get-ResourceSummary {
    param([string]$Path, [string]$Kind)
    if ((Get-Item -LiteralPath $Path).Length -le 0) { throw 'Empty file.' }
    if ($Kind -eq 'HTML') {
        $str = [IO.File]::ReadAllText($Path)
        if ($str -notmatch '(?i)<html(?:\s|>)') { throw 'Expected HTML document.' }
        return [ordered]@{ kind = 'HTML'; title = [regex]::Match($str, '(?is)<title[^>]*>(.*?)</title>').Groups[1].Value.Trim() }
    }
    throw 'Only HTML reference pages are expected.'
}


try {
    if (-not (Test-Path -LiteralPath 'pyproject.toml')) { throw 'Run from the repository root.' }
    $null = & git check-ignore -- 'data/raw/feasibility/terms/probe.json'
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
                    $actualUri.Host -notin @('www.digital.go.jp','www.fdma.go.jp','www.jma.go.jp','www.data.jma.go.jp','www.e-stat.go.jp','www.stat.go.jp','www.wbgt.env.go.jp','nlftp.mlit.go.jp')) {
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
    Write-Host 'Terms acquisition report copied to clipboard.'
}
