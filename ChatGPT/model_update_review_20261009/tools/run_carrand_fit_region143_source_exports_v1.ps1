$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));Set-Location -LiteralPath $taskRoot
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/'
$dest=Join-Path $taskRoot ($e+'carrand_fit_region_143_source_exports_v1');$enc=[Text.UTF8Encoding]::new($false)
function Read-Json($path){[IO.File]::ReadAllText((Join-Path $taskRoot $path))|ConvertFrom-Json -AsHashtable}
function Ref($path){$f=Join-Path $taskRoot $path;@{path=$path;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Check($ref){$now=Ref $ref.path;if($now.sha256 -ne $ref.sha256 -or $now.bytes -ne $ref.bytes){throw ('Pinned source changed: '+$ref.path)}}
function Write-New($name,$value){$s=[IO.File]::Open((Join-Path $dest $name),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,$enc);try{$w.Write(($value|ConvertTo-Json -Depth 100))}finally{$w.Dispose()}}
if(Test-Path -LiteralPath $dest){throw 'Fresh source-export chain required; no automatic restart'}
$hold=Read-Json ($e+'carrand_chain_hold_region143_source_v1.json');$proc=Get-Process -Id $hold.controller_pid -ErrorAction Stop
if(!$hold.applied -or $proc.StartTime.ToUniversalTime().Ticks -ne ([datetime]$hold.controller_start_utc).ToUniversalTime().Ticks -or (Test-Path -LiteralPath ($e+'carrand_chain_hold_region143_source_v1_resumed.json'))){throw 'Northern controller is not held at the expected boundary'}
$planReceipt=Read-Json ($e+'carrand_fit_region_143_source_plan_v1.json');Check $planReceipt.result.control;$plan=Read-Json $planReceipt.result.control.path
$pilot=Read-Json ($e+'carrand_fit_region_143_source_part_01_v1.json');Check $pilot.result.control;$pilotControl=Read-Json $pilot.result.control.path
if(!$pilot.passed -or $pilot.accounting.active_processes -ne 0 -or !$pilotControl.passed -or !$plan.passed -or $plan.parts.Count -ne 9){throw 'Measured source pilot missing'}
$cfg=Read-Json ($p+'carrand_fit_region_143_source_part_01_v1.json');$deps=Read-Json $cfg.inputs.provenance_dependencies.path
$pinned=@($deps.sources)+@($cfg.inputs.Values)+@((Ref ($t+'prepare_carrand_fit_region_source_part_v2.ps1')),(Ref ($t+'launch_carrand_scoped_worker_v4.py')),(Ref ($p+'carrand_northern_execution_policy_v3.json')))
$pinned=@($pinned|Sort-Object path -Unique)
[void][IO.Directory]::CreateDirectory($dest);$part=2;$completed=1
try{
 foreach($r in $pinned){Check $r}
 Write-New 'START.json' @{controller_pid=$PID;started_utc=[DateTime]::UtcNow.ToString('o');northern_controller_hold=(Ref ($e+'carrand_chain_hold_region143_source_v1.json'));source_plan=$planReceipt.result.control;measured_pilot=(Ref ($e+'carrand_fit_region_143_source_part_01_v1.json'));sources=$pinned;serial=$true;automatic_retry=$false;first_part=2;last_part=9;terrain_growth_launched=$false}
 for($part=2;$part -le 9;$part++){
  foreach($r in $pinned){Check $r}
  Write-New ('PART_{0:D2}_START.json' -f $part) @{part=$part;started_utc=[DateTime]::UtcNow.ToString('o')}
  $receiptPath=& (Join-Path $taskRoot ($t+'prepare_carrand_fit_region_source_part_v2.ps1')) -Part $part -Region 143
  & 'C:/Users/Zakalwe/AppData/Local/Programs/Python/Python313/python.exe' -X faulthandler -B (Join-Path $taskRoot ($t+'launch_carrand_scoped_worker_v4.py')) --report $receiptPath
  if($LASTEXITCODE -ne 0){throw ('Source part failed: '+$part)}
  $r=Read-Json $receiptPath;Check $r.result.control;$c=Read-Json $r.result.control.path
  if(!$r.passed -or $r.accounting.active_processes -ne 0 -or $r.changed.Count -ne 0 -or !$c.passed -or $c.part -ne $part){throw 'Source part did not pass terminal checks'}
  foreach($tile in $c.tiles){Check $tile.payload}
  Write-New ('PART_{0:D2}_RESULT.json' -f $part) @{passed=$true;part=$part;receipt=(Ref $receiptPath);control=$r.result.control;seconds=$r.seconds;peak_memory_bytes=$r.accounting.reported_peak_job_memory_bytes;output_bytes=$r.final_output_bytes}
  $completed=$part
 }
 Write-New 'COMPLETE.json' @{passed=$true;completed_utc=[DateTime]::UtcNow.ToString('o');parts_complete=$completed;numeric_source_export_complete=$true;independent_source_verification_complete=$false;terrain_grown=$false;next='Verify complete coverage, source ownership, current controls and every shared source cell before native driver preparation.'}
}catch{
 Write-New 'STOPPED.json' @{passed=$false;part=$part;last_completed_part=$completed;error=$_.Exception.Message;automatic_retry=$false;northern_controller_still_held=$true;next='Inspect the failed evidence. Preserve all data; resume the same northern controller when the serial preparation slot is released.'}
 throw
}
