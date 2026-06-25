param(
    [string]$OutputPath = "data\pilot\raw\private\windows_firewall_management_events.json"
)

$ErrorActionPreference = "Stop"
$projectRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$destination = Join-Path $projectRoot $OutputPath
$destinationDir = Split-Path -Parent $destination
New-Item -ItemType Directory -Path $destinationDir -Force | Out-Null

$logName = "Microsoft-Windows-Windows Firewall With Advanced Security/Firewall"
$records = Get-WinEvent -LogName $logName | ForEach-Object {
    $event = $_
    $xml = [xml]$event.ToXml()
    $eventData = [ordered]@{}
    if ($xml.Event.EventData.Data) {
        foreach ($dataNode in $xml.Event.EventData.Data) {
            $fieldName = [string]$dataNode.Name
            if (-not $fieldName) {
                $fieldName = "unnamed_$($eventData.Count)"
            }
            $eventData[$fieldName] = [string]$dataNode.'#text'
        }
    }

    [ordered]@{
        timestamp = $event.TimeCreated.ToString("o")
        event_id = [int]$event.Id
        record_id = [long]$event.RecordId
        level = [int]$event.Level
        computer = [string]$xml.Event.System.Computer
        provider = [string]$event.ProviderName
        system_user_id = [string]$xml.Event.System.Security.UserID
        process_id = [string]$xml.Event.System.Execution.ProcessID
        thread_id = [string]$xml.Event.System.Execution.ThreadID
        event_data = $eventData
    }
}

@($records) | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $destination -Encoding UTF8

[ordered]@{
    output_path = $destination
    exported_rows = @($records).Count
    log_name = $logName
    exported_at = (Get-Date).ToString("o")
} | ConvertTo-Json -Depth 3
