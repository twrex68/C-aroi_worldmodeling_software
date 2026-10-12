param([Parameter(Mandatory=$true)][ValidateSet('hold','resume')][string]$Action,[Parameter(Mandatory=$true)][string]$Record)
$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$enc=[Text.UTF8Encoding]::new($false)
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json -AsHashtable}
function Write-New($p,$v){$s=[IO.File]::Open((Join-Path $taskRoot $p),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,$enc);try{$w.Write(($v|ConvertTo-Json -Depth 40))}finally{$w.Dispose()}}
if($Record -notmatch '^ChatGPT/world_model/evidence/carrand_chain_hold_[a-z0-9_]+\.json$'){throw 'Scoped hold record path required'}
$startPath='ChatGPT/world_model/evidence/carrand_northern_growth_chain_v1/START.json';$start=Read-Json $startPath
$known=Read-Json 'ChatGPT/world_model/evidence/carrand_postgrowth_readiness_v1.json'
$proc=Get-Process -Id $start.controller_pid -ErrorAction Stop
$created=$proc.StartTime.ToUniversalTime().ToString('o')
if($proc.ProcessName -ne 'pwsh' -or $proc.Id -ne $known.live_controller.pid -or ($proc.StartTime.ToUniversalTime().Ticks -ne ([datetime]$known.live_controller.start_time_utc).ToUniversalTime().Ticks)){throw 'Controller identity/start time differs; refuse process control'}
# Affect only the explicitly identified orchestration shell. Its separate
# bounded launcher and worker continue to completion and retain their time cap.
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public static class CarrandControllerHold {
 [DllImport("kernel32.dll", SetLastError=true)] public static extern IntPtr OpenProcess(uint access, bool inherit, uint pid);
 [DllImport("kernel32.dll", SetLastError=true)] public static extern bool CloseHandle(IntPtr handle);
 [DllImport("ntdll.dll")] public static extern int NtSuspendProcess(IntPtr handle);
 [DllImport("ntdll.dll")] public static extern int NtResumeProcess(IntPtr handle);
}
'@
$handle=[CarrandControllerHold]::OpenProcess(0x0800,$false,[uint32]$proc.Id)
if($handle -eq [IntPtr]::Zero){throw 'Cannot obtain the exact controller suspend/resume handle'}
try{
 if($Action -eq 'hold'){
  if(Test-Path -LiteralPath (Join-Path $taskRoot $Record)){throw 'Fresh hold record required'}
  $status=[CarrandControllerHold]::NtSuspendProcess($handle)
  if($status -ne 0){throw ('Controller hold failed: NTSTATUS '+$status)}
  try{
   Write-New $Record @{schema='carrand-chain-boundary-hold-v1';action='hold';applied=$true;controller_pid=$proc.Id;controller_start_utc=$created;observed_utc=[DateTime]::UtcNow.ToString('o');start_record=(Ref $startPath);controller_only=$true;worker_or_launcher_suspended=$false;reason='Drain the current bounded step and use the free serial slot for the queued exact-return verification. Resume the same controller afterward; no terrain job is killed or retried.'}
  }catch{[void][CarrandControllerHold]::NtResumeProcess($handle);throw}
 }else{
  $prior=Read-Json $Record
  if(!$prior.applied -or $prior.action -ne 'hold' -or $prior.controller_pid -ne $proc.Id -or ([datetime]$prior.controller_start_utc).ToUniversalTime().Ticks -ne $proc.StartTime.ToUniversalTime().Ticks){throw 'Hold record does not identify this controller'}
  $dest=$Record.Replace('.json','_resumed.json');if(Test-Path -LiteralPath (Join-Path $taskRoot $dest)){throw 'This hold was already resumed'}
  $status=[CarrandControllerHold]::NtResumeProcess($handle)
  if($status -ne 0){throw ('Controller resume failed: NTSTATUS '+$status)}
  Write-New $dest @{schema='carrand-chain-boundary-hold-v1';action='resume';applied=$true;controller_pid=$proc.Id;controller_start_utc=$created;observed_utc=[DateTime]::UtcNow.ToString('o');hold=(Ref $Record);same_controller_resumed=$true;worker_or_launcher_suspended=$false}
 }
}finally{[void][CarrandControllerHold]::CloseHandle($handle)}
@{action=$Action;controller_pid=$proc.Id;applied=$true;record=$Record}|ConvertTo-Json
