$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$cache=@{}
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json -AsHashtable}
function Ref($p){$f=Join-Path $taskRoot $p;if(!$cache.ContainsKey($f)){$cache[$f]=@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}};$cache[$f]}
function Check($r){$now=Ref $r.path;if($now.sha256 -ne $r.sha256 -or ($null -ne $r.bytes -and $now.bytes -ne $r.bytes)){throw ('Changed reference '+$r.path)}}
function Relative($path){[IO.Path]::GetFullPath($path).Substring($taskRoot.Length+1).Replace('\','/')}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/';$chain=$e+'carrand_northern_growth_chain_v1'
$old=Read-Json ($p+'carrand_system_contract_v86.json');$new=Read-Json ($p+'carrand_system_contract_v87.json');$same=0
foreach($key in $old.Keys){if($key -in @('status','supersedes','next_work')){continue};if(($old[$key]|ConvertTo-Json -Depth 100 -Compress) -cne ($new[$key]|ConvertTo-Json -Depth 100 -Compress)){throw ('Prior contract changed: '+$key)};$same++}
Check $new.region143_source_geometry_progress_v87;$progress=Read-Json $new.region143_source_geometry_progress_v87.path
if(!$progress.source.complete_numeric_source_serialized -or $progress.source.checks -ne 695 -or $progress.source.actual_growth_ownership_verified -or !$progress.geometry.alternate_context_exact -or $progress.geometry.checks -ne 46 -or $progress.geometry.retained_arrays -ne 118 -or $progress.geometry.saddle_heights_applied -or $progress.geometry.full_driver_prepared -or $progress.terrain_complete -or $progress.hydrology_complete){throw 'Progress standing incorrect'}
$pres=Read-Json ($e+'carrand_data_preservation_v35.json');if(!$pres.passed -or $pres.summary.asset_count -ne $pres.summary.matching_existing_binding){throw 'Preservation incomplete'}
foreach($r in @($pres.assets)+@($pres.original_inputs)){Check $r}
$start=Read-Json ($chain+'/START.json');foreach($r in $start.sources){Check $r};$live=Get-Process -Id $start.controller_pid -ErrorAction Stop
if($live.StartTime.ToUniversalTime().Ticks -ne ([datetime]$progress.controller.start_time_utc).ToUniversalTime().Ticks){throw 'Controller replaced'}
if((Test-Path -LiteralPath (Join-Path $taskRoot ($chain+'/STOPPED.json'))) -or (Test-Path -LiteralPath (Join-Path $taskRoot ($chain+'/COMPLETE.json')))){throw 'Chain terminal; refresh delivery'}
$fresh=[Collections.Generic.HashSet[string]]::new();foreach($path in @(& git -c core.quotepath=false ls-files --others --exclude-standard)){[void]$fresh.Add($path)}
$files=[Collections.Generic.HashSet[string]]::new()
foreach($name in @('plan_carrand_fit_region_source_v2.py','prepare_carrand_fit_region_source_part_v2.ps1','run_carrand_fit_region143_source_exports_v1.ps1','verify_carrand_fit_region_source_v2.py','build_carrand_held_region_geometry_v1.py','prepare_carrand_held_region_source_jobs_v1.ps1','record_carrand_region143_source_progress_v1.ps1','deliver_carrand_region143_source_progress_v1.ps1')){[void]$files.Add($t+$name)}
[void]$files.Add($p+'carrand_system_contract_v87.json')
foreach($name in @('carrand_chain_hold_region143_source_v1.json','carrand_chain_hold_region143_source_v1_resumed.json','carrand_data_preservation_v35.json','carrand_region143_source_progress_v1.json')){[void]$files.Add($e+$name)}
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md','RUN_CONTROL.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md')){[void]$files.Add('ChatGPT/world_model/'+$name)}
$batchPath=$e+'carrand_fit_region_143_source_exports_v1';$batch=Read-Json ($batchPath+'/COMPLETE.json')
if(!$batch.passed -or $batch.parts_complete -ne 9){throw 'Source export batch incomplete'}
foreach($file in Get-ChildItem -LiteralPath (Join-Path $taskRoot $batchPath) -Filter '*.json' -File){[void]$files.Add((Relative $file.FullName))}
function Include-Job($receiptPath){
 $stem=[IO.Path]::GetFileNameWithoutExtension($receiptPath);$r=Read-Json $receiptPath
 if(!$r.passed -or $r.accounting.active_processes -ne 0 -or $r.changed.Count -ne 0){throw ('Unexpected terminal standing '+$stem)}
 Check $r.result.control;$c=Read-Json $r.result.control.path;if(!$c.passed){throw 'Control/receipt standing differs'}
 [void]$files.Add($receiptPath);$work=Join-Path $taskRoot ($e+$stem+'.work')
 foreach($f in Get-ChildItem -LiteralPath $work -Recurse -File){$rp=Relative $f.FullName;if($fresh.Contains($rp) -and $f.Extension -in @('.json','.jsonl','.log','.py')){[void]$files.Add($rp)}}
 foreach($suffix in @('.json','_dependencies.json')){[void]$files.Add($p+$stem+$suffix)}
 $jobStart=Read-Json ($e+$stem+'.work/start.json')
 foreach($snapshot in $jobStart.snapshots){$rp=Relative $snapshot.stored;if($fresh.Contains($rp)){[void]$files.Add($rp)}}
}
foreach($job in $progress.jobs){Check $job.receipt;Include-Job $job.receipt.path}
$completed=@();foreach($file in @(Get-ChildItem -LiteralPath (Join-Path $taskRoot $chain) -Filter 'STEP_*_RESULT.json' -File|Sort-Object Name)){
 $rel=Relative $file.FullName;$r=Read-Json $rel
 foreach($ref in @($r.receipt,$r.control,$r.commit,$r.checkpoint,$r.parent_link)){Check $ref}
 $control=Read-Json $r.control.path
 if(!$r.passed -or !$control.full_growth_step_verified -or $control.completed_steps -ne $r.step){throw 'Invalid completed controller result'}
 [void]$files.Add($rel);[void]$files.Add($chain+('/STEP_{0:D3}_START.json' -f $r.step));Include-Job $r.receipt.path
 $completed+=@{step=$r.step;result=(Ref $rel);receipt=$r.receipt;checkpoint=$r.checkpoint}
}
foreach($path in $files){if($path.EndsWith('.ps1')){$tokens=$null;$errors=$null;[void][Management.Automation.Language.Parser]::ParseFile((Join-Path $taskRoot $path),[ref]$tokens,[ref]$errors);if($errors.Count){throw ('PowerShell syntax '+$path)}}}
$dest=$e+'carrand_region143_source_delivery_v1.json';[void]$files.Add($dest)
$result=@{passed=$true;contract=(Ref ($p+'carrand_system_contract_v87.json'));progress=$new.region143_source_geometry_progress_v87;previous_contract_fields_unchanged=$same;assets_reverified=$pres.summary.asset_count;original_inputs_reverified=2;live_controller_pid=$live.Id;live_controller_start_utc=$live.StartTime.ToUniversalTime().ToString('o');completed_results=$completed;last_completed_at_snapshot=$completed[-1].step;region143_source_verified=$true;region143_held_geometry_verified=$true;region143_saddle_heights_applied=$false;region143_actual_growth_ownership_verified=$false;active_chain_sources_unchanged=$true;files_to_stage=@($files|Sort-Object);scope='Complete pre-saddle source, exact original pass geometry in two complete contexts and retained array evidence. Stable catalogue through northern step nineteen and region-12 step two, plus individually verified later completed northern checkpoints. Saddle application, actual growth membership, remaining evolution, whole fits, final terrain and hydrology remain.'}
$s=[IO.File]::Open((Join-Path $taskRoot $dest),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,[Text.UTF8Encoding]::new($false));try{$w.Write(($result|ConvertTo-Json -Depth 100))}finally{$w.Dispose()}
@{passed=$true;files=$files.Count;unchanged_fields=$same;completed_snapshot=$completed[-1].step;live_controller=$live.Id}|ConvertTo-Json
