param(
    [string]$OutputPath = "data\pilot\raw\private\windows_firewall_packet.log"
)

$ErrorActionPreference = "Stop"
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$source = Join-Path $env:SystemRoot "System32\LogFiles\Firewall\pfirewall.log"
$destination = Join-Path $projectRoot $OutputPath
New-Item -ItemType Directory -Path (Split-Path -Parent $destination) -Force | Out-Null

if (-not (Test-Path -LiteralPath $source)) {
    throw "Windows Firewall packet log does not exist yet: $source"
}

Copy-Item -LiteralPath $source -Destination $destination -Force
$dataRows = @(Get-Content -LiteralPath $destination | Where-Object { $_ -and -not $_.StartsWith("#") }).Count

[ordered]@{
    source = $source
    output_path = $destination
    bytes = (Get-Item -LiteralPath $destination).Length
    data_rows = $dataRows
    exported_at = (Get-Date).ToString("o")
} | ConvertTo-Json -Depth 3
