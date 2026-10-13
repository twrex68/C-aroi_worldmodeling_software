$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json -AsHashtable}
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Check($r){$current=Ref $r.path;if($current.sha256 -ne $r.sha256 -or $current.bytes -ne $r.bytes){throw ('Changed dependency '+$r.path)}}
function Save($p,$v){$s=[IO.File]::Open((Join-Path $taskRoot $p),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,[Text.UTF8Encoding]::new($false));try{$w.Write(($v|ConvertTo-Json -Depth 60))}finally{$w.Dispose()}}
$e='ChatGPT/world_model/evidence/'
$dest=$e+'carrand_time_policy_controller_handoff_v1.json'
if(Test-Path -LiteralPath (Join-Path $taskRoot $dest)){throw 'Fresh handoff evidence required'}
$holdPath=$e+'carrand_chain_hold_region143_preparation_v1.json';$hold=Read-Json $holdPath
if(!$hold.applied -or $hold.action -ne 'hold' -or !$hold.controller_only -or $hold.worker_or_launcher_suspended){throw 'Expected controller-only hold absent'}
if(Test-Path -LiteralPath (Join-Path $taskRoot $holdPath.Replace('.json','_resumed.json'))){throw 'Old controller hold already released'}
$start=Read-Json ($e+'carrand_northern_growth_chain_v1/START.json')
foreach($r in $start.sources){Check $r}
$rows=@()
foreach($name in @('carrand_northern_segment_023_v1','carrand_northern_segment_024_v2')){
 $rp=$e+$name+'.json';$r=Read-Json $rp
 if(!$r.passed -or $r.accounting.active_processes -ne 0 -or $r.changed.Count){throw 'Numerical worker incomplete'}
 Check $r.result.control;$c=Read-Json $r.result.control.path
 if(!$c.passed -or !$c.full_growth_step_verified){throw 'Numerical checkpoint not verified'}
 foreach($b in @($c.checkpoint,$c.commit,$c.parent_link)){Check $b}
 $rows+=@{receipt=(Ref $rp);control=$r.result.control;checkpoint=$c.checkpoint;completed_steps=$c.completed_steps;limits=$r.limits}
}
if($rows[0].completed_steps -ne 23 -or $rows[1].completed_steps -ne 24 -or $rows[1].limits.wall_seconds -ne 1800){throw 'Checkpoint handoff differs'}
$proc=Get-Process -Id $hold.controller_pid -ErrorAction Stop
if($proc.ProcessName -ne 'pwsh' -or $proc.Id -ne $start.controller_pid -or $proc.StartTime.ToUniversalTime().Ticks -ne ([datetime]$hold.controller_start_utc).ToUniversalTime().Ticks){throw 'Controller identity changed'}
$children=@(Get-CimInstance Win32_Process -Filter ('ParentProcessId='+$proc.Id))
if($children.Count){throw 'Controller still has a live child; do not retire'}
# The exclusive lock also proves no numerical job owns the serial slot.
$lock=[IO.File]::Open((Join-Path $taskRoot ($e+'host_serial.lock')),[IO.FileMode]::OpenOrCreate,[IO.FileAccess]::ReadWrite,[IO.FileShare]::None)
try{
 Save ($e+'carrand_time_policy_controller_retire_intent_v1.json') @{action='retire-held-orchestrator';hold=(Ref $holdPath);controller_pid=$proc.Id;controller_start_utc=$hold.controller_start_utc;numerical_children=0;verified_checkpoints=$rows;reason='Author increased wall limit to 1800 seconds. New versioned controller continues after checkpoint 24.'}
 Stop-Process -Id $proc.Id -ErrorAction Stop
 $proc.WaitForExit(10000)|Out-Null
 if(!$proc.HasExited){throw 'Owned controller did not exit'}
 Save $dest @{passed=$true;written_utc=[DateTime]::UtcNow.ToString('o');old_controller_stopped=$true;old_controller_pid=$proc.Id;old_controller_start_utc=$hold.controller_start_utc;hold=(Ref $holdPath);intent=(Ref ($e+'carrand_time_policy_controller_retire_intent_v1.json'));last_verified_step=24;verified_checkpoints=$rows;old_chain_sources_unchanged=$true;worker_or_launcher_interrupted=$false;serial_lock_acquired=$true;reason='Controller-only policy transition at exact completed checkpoints; not a failed numerical run or a retry.'}
}finally{$lock.Dispose()}
@{passed=$true;retired_controller=$proc.Id;last_verified_step=24;wall_seconds=1800}|ConvertTo-Json
