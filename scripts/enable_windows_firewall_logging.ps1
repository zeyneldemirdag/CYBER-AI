param()

$ErrorActionPreference = "Stop"
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$reportDir = Join-Path $projectRoot "reports\windows_firewall_local"
New-Item -ItemType Directory -Path $reportDir -Force | Out-Null

Set-NetFirewallProfile `
    -Profile Domain, Private, Public `
    -LogBlocked True `
    -LogAllowed False `
    -LogMaxSizeKilobytes 32767

$profiles = Get-NetFirewallProfile | ForEach-Object {
    [ordered]@{
        name = $_.Name
        enabled = $_.Enabled
        log_file_name = $_.LogFileName
        log_allowed = $_.LogAllowed
        log_blocked = $_.LogBlocked
        log_max_size_kilobytes = $_.LogMaxSizeKilobytes
    }
}

$status = [ordered]@{
    configured_at = (Get-Date).ToString("o")
    blocked_logging_enabled = ($profiles | Where-Object { -not $_.log_blocked }).Count -eq 0
    allowed_logging_enabled = ($profiles | Where-Object { $_.log_allowed }).Count -gt 0
    firewall_rules_changed = $false
    profiles = @($profiles)
}

$status | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $reportDir "logging_configuration.json") -Encoding UTF8
$status | ConvertTo-Json -Depth 5
