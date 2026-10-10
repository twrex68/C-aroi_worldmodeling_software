param(
    [Parameter(Mandatory=$true)][string]$Report,
    [Parameter(Mandatory=$true)][datetime]$Since,
    [Parameter(Mandatory=$true)][string]$FaultReport,
    [Parameter(Mandatory=$true)][string]$PythonRoot,
    [Parameter(Mandatory=$true)][string]$SourceStore,
    [int]$MaxEvents = 2000,
    [int]$MaxReports = 512
)
# Read-only host metadata. No dumps, credentials, settings, installs or stress tests.
$ErrorActionPreference = 'Stop'
if ($MaxEvents -lt 1 -or $MaxEvents -gt 5000 -or $MaxReports -lt 1 -or $MaxReports -gt 1024) { throw 'Invalid metadata bounds' }
$reportPath = [IO.Path]::GetFullPath($Report)
if (Test-Path -LiteralPath $reportPath) { throw 'Evidence exists; choose a fresh report' }
$observedErrors = [Collections.Generic.List[string]]::new()
$scriptHash=(Get-FileHash -LiteralPath $PSCommandPath -Algorithm SHA256).Hash.ToLowerInvariant()
[IO.Directory]::CreateDirectory([IO.Path]::GetFullPath($SourceStore)) | Out-Null
$scriptStored=Join-Path ([IO.Path]::GetFullPath($SourceStore)) ($scriptHash+'.ps1')
if (-not (Test-Path -LiteralPath $scriptStored)) {[IO.File]::Copy($PSCommandPath,$scriptStored,$false)}
if ((Get-FileHash -LiteralPath $scriptStored -Algorithm SHA256).Hash.ToLowerInvariant() -ne $scriptHash) {throw 'Corrupt diagnostic source snapshot'}
function Read-WerMetadata([string]$Path) {
    $item = Get-Item -LiteralPath $Path
    if ($item.Length -gt 131072) { throw 'WER metadata exceeds 128 KiB bound' }
    $fields = @{}
    foreach ($line in [IO.File]::ReadAllLines($Path)) {
        $split = $line.IndexOf('=')
        if ($split -gt 0) { $fields[$line.Substring(0,$split)] = $line.Substring($split+1) }
    }
    $signatures = @{}
    for ($i=0; $i -lt 10; $i++) {
        $name = $fields["Sig[$i].Name"]
        if ($name) { $signatures[$name] = $fields["Sig[$i].Value"] }
    }
    $modules = @($fields.Keys | Where-Object {$_ -match '^LoadedModule\['} | Sort-Object { [int]($_ -replace '\D','') } | ForEach-Object {$fields[$_]})
    return [ordered]@{path=$Path; bytes=$item.Length; sha256=(Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant();
        event_type=$fields['EventType']; report_id=$fields['ReportIdentifier']; signatures=$signatures; modules=$modules}
}
function Read-Events([string]$Log, [string]$Provider, [int[]]$Ids) {
    $filter=@{LogName=$Log;StartTime=$Since}
    if ($Provider) { $filter.ProviderName=$Provider }
    if ($Ids.Count) { $filter.Id=$Ids }
    try {
        $rows=@(Get-WinEvent -FilterHashtable $filter -MaxEvents $MaxEvents -ErrorAction Stop)
        return [ordered]@{count=$rows.Count; truncated=($rows.Count -eq $MaxEvents); rows=@($rows | ForEach-Object {
            [ordered]@{utc=$_.TimeCreated.ToUniversalTime().ToString('o'); id=$_.Id; record_id=$_.RecordId; provider=$_.ProviderName; message=$_.Message}
        })}
    } catch {
        if ($_.FullyQualifiedErrorId -like 'NoMatchingEventsFound*') { return [ordered]@{count=0;truncated=$false;rows=@()} }
        $observedErrors.Add("Event read ${Log}/${Provider}: $($_.Exception.Message)")
        return [ordered]@{unavailable=$true;rows=@()}
    }
}
$target = Read-WerMetadata $FaultReport
$archive = Split-Path -Parent (Split-Path -Parent $FaultReport)
$directories = @(Get-ChildItem -LiteralPath $archive -Directory | Where-Object {$_.Name -like 'AppCrash_python.exe*' -and $_.LastWriteTime -ge $Since})
$summaries = @()
foreach ($directory in ($directories | Sort-Object Name | Select-Object -First $MaxReports)) {
    try {
        $wer = Read-WerMetadata (Join-Path $directory.FullName 'Report.wer')
        $summaries += [ordered]@{path=$wer.path;bytes=$wer.bytes;sha256=$wer.sha256;event_type=$wer.event_type;signatures=$wer.signatures}
    } catch { $observedErrors.Add("WER metadata: $($_.Exception.Message)") }
}
$runtime = @()
foreach ($name in @('python.exe','python313.dll','VCRUNTIME140.dll')) {
    $path = Join-Path $PythonRoot $name
    $item=Get-Item -LiteralPath $path
    $signature=Get-AuthenticodeSignature -LiteralPath $path
    $runtime += [ordered]@{path=$path;bytes=$item.Length;sha256=(Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant();
        version=$item.VersionInfo.FileVersion; signature_status=$signature.Status.ToString();signer=$signature.SignerCertificate.Subject}
}
$anomalousModules = @()
foreach ($module in $target.modules | Where-Object {$_ -match '\\(ntd1l|kern3l32)\.dll$'}) {
    $anomalousModules += [ordered]@{reported_path=$module;exists_now=(Test-Path -LiteralPath $module)}
}
function Read-RegistryField([string]$Subkey,[string]$Name) {
    $registryKey=$null
    try {
        $registryKey=[Microsoft.Win32.Registry]::LocalMachine.OpenSubKey($Subkey,$false)
        if (-not $registryKey) { throw 'Registry key unavailable' }
        return $registryKey.GetValue($Name,$null,[Microsoft.Win32.RegistryValueOptions]::DoNotExpandEnvironmentNames)
    } catch { $observedErrors.Add("Registry ${Subkey}/${Name}: $($_.Exception.Message)"); return $null }
    finally { if ($registryKey) { $registryKey.Dispose() } }
}
$cpuKey='HARDWARE\DESCRIPTION\System\CentralProcessor\0'
$biosKey='HARDWARE\DESCRIPTION\System\BIOS'
$diskCandidates=Read-Events 'System' '' @(7,51,55,129,153)
$diskRows=@($diskCandidates.rows | Where-Object {$_.provider -match '^(disk|Ntfs|Microsoft-Windows-Ntfs|storahci|stornvme|storport|Microsoft-Windows-StorPort)$'})
$applicationFaults=Read-Events 'Application' 'Application Error' @(1000)
$applicationCounts=@($applicationFaults.rows | ForEach-Object {if ($_.message -match 'Faulting application name: ([^,]+),') {$Matches[1]}} | Group-Object | Sort-Object Count -Descending | ForEach-Object {[ordered]@{name=$_.Name;count=$_.Count}})
$agentSignatures=@()
foreach ($module in $target.modules | Where-Object {$_ -match '\\SentinelOne\\'}) {
    try {$sig=Get-AuthenticodeSignature -LiteralPath $module; $agentSignatures+=[ordered]@{path=$module;status=$sig.Status.ToString();signer=$sig.SignerCertificate.Subject}}
    catch {$observedErrors.Add("Agent signature: $($_.Exception.Message)")}
}
$document=[ordered]@{
    schema='host-diagnostics-v1'; written_utc=[datetime]::UtcNow.ToString('o'); since_local=$Since.ToString('o');
    scope='Read-only bounded WER/event/runtime/CPU/BIOS metadata; no root-cause or machine-health certification';
    hardware=[ordered]@{cpu_name=Read-RegistryField $cpuKey 'ProcessorNameString';identifier=Read-RegistryField $cpuKey 'Identifier';vendor=Read-RegistryField $cpuKey 'VendorIdentifier';mhz=Read-RegistryField $cpuKey '~MHz';
        bios_vendor=Read-RegistryField $biosKey 'BIOSVendor';bios_version=Read-RegistryField $biosKey 'BIOSVersion';bios_date=Read-RegistryField $biosKey 'BIOSReleaseDate';board_vendor=Read-RegistryField $biosKey 'BaseBoardManufacturer';board_product=Read-RegistryField $biosKey 'BaseBoardProduct';system_product=Read-RegistryField $biosKey 'SystemProductName'};
    fault_report=$target; python_archive=[ordered]@{discovered=$directories.Count;truncated=($directories.Count -gt $MaxReports);reports=$summaries};
    runtime=$runtime; anomalous_loaded_modules=$anomalousModules;
    agent_signatures=$agentSignatures; application_faults=[ordered]@{count=$applicationFaults.count;truncated=$applicationFaults.truncated;by_application=$applicationCounts};
    whea=Read-Events 'System' 'Microsoft-Windows-WHEA-Logger' @();
    unexpected_shutdown=Read-Events 'System' '' @(41,6008);
    bugchecks=Read-Events 'System' 'Microsoft-Windows-WER-SystemErrorReporting' @(1001);
    disk_errors=[ordered]@{count=$diskRows.Count;truncated=$diskCandidates.truncated;rows=$diskRows;
        candidate_id_count=$diskCandidates.count;classification='Provider plus ID; unrelated providers excluded'};
    errors=$observedErrors;
    script_identity=[ordered]@{path=$PSCommandPath;sha256=$scriptHash;bytes=(Get-Item -LiteralPath $PSCommandPath).Length;stored=$scriptStored}
}
$raw=[Text.UTF8Encoding]::new($false).GetBytes(($document | ConvertTo-Json -Depth 12) + "`n")
if ($raw.Length -gt 8388608) { throw 'Diagnostic report exceeds 8 MiB bound' }
$stream=[IO.FileStream]::new($reportPath,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
try { $stream.Write($raw,0,$raw.Length); $stream.Flush($true) } finally { $stream.Dispose() }
[ordered]@{report=$reportPath;bytes=$raw.Length;python_reports=$summaries.Count;whea_count=$document.whea.count;
    shutdown_count=$document.unexpected_shutdown.count;disk_event_count=$document.disk_errors.count;errors=$observedErrors} | ConvertTo-Json -Depth 3
