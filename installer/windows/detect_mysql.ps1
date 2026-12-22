# Detect existing MySQL Windows services without changing them.
# Run: powershell -ExecutionPolicy Bypass -File .\installer\windows\detect_mysql.ps1

$ErrorActionPreference = "Stop"
$services = Get-CimInstance Win32_Service |
    Where-Object { $_.Name -match "mysql" -or $_.DisplayName -match "mysql" }
$results = @()

foreach ($service in $services) {
    $binaryPath = $service.PathName
    $exePath = $null
    $version = $null

    if ($binaryPath -match '^\s*"([^"]+)"') {
        $exePath = $Matches[1]
    } elseif ($binaryPath -match '^\s*(.+?\.exe)(?:\s|$)') {
        $exePath = $Matches[1]
    }

    if ($exePath -and (Test-Path $exePath)) {
        try {
            $versionOutput = & $exePath --version 2>&1 | Out-String
            $version = ($versionOutput -split "\n" | Select-Object -First 1).Trim()
        } catch {
            $version = "Could not read version"
        }
    }

    $results += [pscustomobject]@{
        ServiceName = $service.Name
        DisplayName = $service.DisplayName
        State = $service.State
        StartMode = $service.StartMode
        Executable = $exePath
        Version = $version
    }
}

$mysqlCli = Get-Command mysql.exe -ErrorAction SilentlyContinue
[pscustomobject]@{
    FoundWindowsServices = ($results.Count -gt 0)
    MysqlClientOnPath = [bool]$mysqlCli
    MysqlClientPath = if ($mysqlCli) { $mysqlCli.Source } else { $null }
    Services = @($results)
    Note = "Detection only. No service, database, port, or configuration was changed."
} | ConvertTo-Json -Depth 5
