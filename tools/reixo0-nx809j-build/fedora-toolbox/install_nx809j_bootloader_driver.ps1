$ErrorActionPreference = 'Stop'
$resultPath = Join-Path $PSScriptRoot 'nx809j-driver-result.json'
$result = [ordered]@{ status = 'failed'; detail = ''; rebootRequired = $false }
try {
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = [Security.Principal.WindowsPrincipal]::new($identity)
    if (-not $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
        throw 'Administrator privileges required.'
    }
    $device = @(Get-PnpDevice -PresentOnly | Where-Object {
        $_.InstanceId -like 'USB\VID_18D1&PID_D00D\*'
    })
    if ($device.Count -ne 1) { throw 'Expected exactly one matching USB bootloader interface.' }
    $session = New-Object -ComObject Microsoft.Update.Session
    $session.ClientApplicationID = 'NX809J USB driver setup'
    $search = $session.CreateUpdateSearcher().Search("IsInstalled=0 and Type='Driver'")
    $collection = New-Object -ComObject Microsoft.Update.UpdateColl
    for ($i = 0; $i -lt $search.Updates.Count; $i++) {
        $update = $search.Updates.Item($i)
        if ($update.DriverHardwareID -ieq 'usb\vid_18d1&pid_d00d' -and
            $update.Title -match 'Android Bootloader Interface' -and $update.EulaAccepted) {
            [void]$collection.Add($update)
        }
    }
    if ($collection.Count -ne 1) { throw "Expected one matching driver, found $($collection.Count)." }
    $downloader = $session.CreateUpdateDownloader()
    $downloader.Updates = $collection
    $download = $downloader.Download()
    if ($download.ResultCode -ne 2) {
        throw "Download failed: $($download.ResultCode), HRESULT $($download.GetUpdateResult(0).HResult)."
    }
    $installer = $session.CreateUpdateInstaller()
    $installer.Updates = $collection
    $installed = $installer.Install()
    if ($installed.ResultCode -ne 2 -or $installed.GetUpdateResult(0).ResultCode -ne 2) {
        throw "Install failed: $($installed.ResultCode), HRESULT $($installed.GetUpdateResult(0).HResult)."
    }
    $result.status = 'installed'
    $result.detail = $collection.Item(0).Title
    $result.rebootRequired = [bool]$installed.RebootRequired
} catch {
    $result.detail = $_.Exception.Message
} finally {
    $result | ConvertTo-Json | Set-Content -LiteralPath $resultPath -Encoding UTF8
}
