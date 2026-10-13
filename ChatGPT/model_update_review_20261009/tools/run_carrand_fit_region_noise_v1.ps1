$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));Set-Location -LiteralPath $taskRoot
$e='ChatGPT/world_model/evidence/';$p='ChatGPT/world_model/profiles/';$t='ChatGPT/model_update_review_20261009/tools/'
$dest=Join-Path $taskRoot ($e+'carrand_fit_region_012_noise_chain_v1');$enc=[Text.UTF8Encoding]::new($false)
function Read-Json($path){[IO.File]::ReadAllText((Join-Path $taskRoot $path))|ConvertFrom-Json -AsHashtable}
function Ref($path){$f=Join-Path $taskRoot $path;@{path=$path;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Check($ref){$now=Ref $ref.path;if($now.sha256 -ne $ref.sha256 -or $now.bytes -ne $ref.bytes){throw ('Changed reference: '+$ref.path)}}
function Write-New($name,$value){$s=[IO.File]::Open((Join-Path $dest $name),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,$enc);try{$w.Write(($value|ConvertTo-Json -Depth 100))}finally{$w.Dispose()}}
if(Test-Path -LiteralPath $dest){throw 'Fresh chain required; no automatic restart'}
$holdPath=$e+'carrand_chain_hold_region12_context_v1.json';$hold=Read-Json $holdPath;$proc=Get-Process -Id $hold.controller_pid -ErrorAction Stop
if(!$hold.applied -or $proc.StartTime.ToUniversalTime().Ticks -ne ([datetime]$hold.controller_start_utc).ToUniversalTime().Ticks -or (Test-Path -LiteralPath ($e+'carrand_chain_hold_region12_context_v1_resumed.json'))){throw 'Expected held northern controller absent'}
$waterReceipt=$e+'carrand_fit_region_012_water_donors_v2.json';$r=Read-Json $waterReceipt;Check $r.result.control;$water=Read-Json $r.result.control.path
if(!$r.passed -or $r.accounting.active_processes -ne 0 -or !$water.passed -or $water.unproven_cells -ne 0){throw 'Water donor repair not terminal/passing'}
$names=@('fjord25','fjord8','fjord60','upland12','upland4','family12','family6','family3')
$pinned=@();foreach($name in $names){$profile=$p+'carrand_fit_region_012_noise_'+$name+'_v1.json';$cfg=Read-Json $profile;$deps=Read-Json $cfg.inputs.provenance_dependencies.path;$pinned+=@(Ref $profile)+@($deps.sources)+@($cfg.inputs.Values)}
$pinned=@($pinned|Sort-Object path -Unique);foreach($r in $pinned){Check $r}
[void][IO.Directory]::CreateDirectory($dest);$completed=@();$name=$null
try{
 Write-New 'START.json' @{controller_pid=$PID;started_utc=[DateTime]::UtcNow.ToString('o');northern_hold=(Ref $holdPath);water_repair=(Ref $waterReceipt);sources=$pinned;serial=$true;automatic_retry=$false;names=$names}
 foreach($name in $names){
  foreach($r in $pinned){Check $r}
  Write-New ($name+'_START.json') @{started_utc=[DateTime]::UtcNow.ToString('o');name=$name}
  $receipt=$e+'carrand_fit_region_012_noise_'+$name+'_v1.json'
  & 'C:/Users/Zakalwe/AppData/Local/Programs/Python/Python313/python.exe' -X faulthandler -B ($t+'launch_carrand_scoped_worker_v4.py') --report $receipt
  if($LASTEXITCODE -ne 0){throw ('Noise job failed: '+$name)}
  $r=Read-Json $receipt;Check $r.result.control;$c=Read-Json $r.result.control.path
  if(!$r.passed -or $r.accounting.active_processes -ne 0 -or $r.changed.Count -ne 0 -or !$c.passed){throw 'Noise terminal checks failed'}
  Check $c.payload
  Write-New ($name+'_RESULT.json') @{passed=$true;receipt=(Ref $receipt);control=$r.result.control;seconds=$r.seconds;peak_memory_bytes=$r.accounting.reported_peak_job_memory_bytes}
  $completed+=@($name)
 }
 Write-New 'COMPLETE.json' @{passed=$true;completed_utc=[DateTime]::UtcNow.ToString('o');completed=$completed;full_driver_prepared=$false;terrain_grown=$false}
}catch{
 Write-New 'STOPPED.json' @{passed=$false;name=$name;completed=$completed;error=$_.Exception.Message;automatic_retry=$false;northern_controller_still_held=$true}
 throw
}
