#requires -Version 5.1
[CmdletBinding()]
param([string]$OutputPath = '.\health.json', [switch]$IncludeSharePoint)
$ErrorActionPreference = 'Stop'
$rows = New-Object 'System.Collections.Generic.List[object]'
function Add-Check([string]$Name, [string]$Status, [string]$Detail) {
    $rows.Add([pscustomobject]@{name=$Name; status=$Status; detail=$Detail})
}
foreach ($name in @('W3SVC','WAS','SPTimerV4','SPAdminV4')) {
    try {
        $s = Get-Service -Name $name -ErrorAction Stop
        $state = if ($s.Status -eq 'Running') {'ok'} else {'review'}
        Add-Check "Service: $name" $state ([string]$s.Status)
    } catch { Add-Check "Service: $name" 'unknown' 'Not found or inaccessible on this server' }
}
try {
    $certs = @(Get-ChildItem Cert:\LocalMachine\My -ErrorAction Stop)
    Add-Check 'Certificate inventory' 'ok' ("{0} certificates in LocalMachine\\My" -f $certs.Count)
    foreach ($cert in $certs) {
        $days = [math]::Floor(($cert.NotAfter - (Get-Date)).TotalDays)
        $state = if ($days -lt 0) {'critical'} elseif ($days -le 30) {'review'} else {'ok'}
        Add-Check 'Certificate expiry' $state ("{0}; days remaining: {1}" -f $cert.Thumbprint,$days)
    }
} catch { Add-Check 'Certificate inventory' 'unknown' 'Unable to access LocalMachine certificate store' }
if ($IncludeSharePoint) {
    try {
        if (-not (Get-PSSnapin Microsoft.SharePoint.PowerShell -ErrorAction SilentlyContinue)) {
            Add-PSSnapin Microsoft.SharePoint.PowerShell -ErrorAction Stop
        }
        foreach ($server in @(Get-SPServer -ErrorAction Stop)) {
            Add-Check 'SharePoint farm server' 'review' ("{0}; role={1}; status={2}" -f $server.Address,$server.Role,$server.Status)
        }
        foreach ($db in @(Get-SPDatabase -ErrorAction Stop)) {
            Add-Check 'SharePoint database registration' 'review' ("{0}; status={1}" -f $db.Name,$db.Status)
        }
    } catch { Add-Check 'SharePoint farm inventory' 'unknown' 'Snap-in unavailable or insufficient farm permissions' }
}
$report = [ordered]@{schema=1; collected_utc=[DateTime]::UtcNow.ToString('o'); checks=@($rows.ToArray())}
$report | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $OutputPath -Encoding UTF8
Write-Output "Report saved: $OutputPath"
