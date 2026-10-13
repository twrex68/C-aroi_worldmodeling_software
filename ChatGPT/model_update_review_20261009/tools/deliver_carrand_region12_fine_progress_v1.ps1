$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$cache=@{}
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json}
function Ref($p){$f=Join-Path $taskRoot $p;if(!$cache.ContainsKey($f)){$cache[$f]=@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}};$cache[$f]}
function Check($r){$now=Ref $r.path;if($now.sha256 -ne $r.sha256 -or ($null -ne $r.bytes -and $now.bytes -ne $r.bytes)){throw ('Changed reference '+$r.path)}}
function Relative($path){[IO.Path]::GetFullPath($path).Substring($taskRoot.Length+1).Replace('\','/')}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/';$chain=$e+'carrand_northern_growth_chain_v1'
$old=Read-Json ($p+'carrand_system_contract_v85.json');$new=Read-Json ($p+'carrand_system_contract_v86.json');$same=0
foreach($prop in $old.PSObject.Properties){if($prop.Name -in @('status','supersedes','next_work')){continue};if(($prop.Value|ConvertTo-Json -Depth 100 -Compress) -cne ($new.($prop.Name)|ConvertTo-Json -Depth 100 -Compress)){throw ('Prior contract changed: '+$prop.Name)};$same++}
Check $new.region12_fine_growth_progress_v86;$progress=Read-Json $new.region12_fine_growth_progress_v86.path
if(!$progress.fine_grid.full_resampling_verified -or $progress.growth.completed_steps -ne 2 -or !$progress.growth.full_size_exact_recovery -or $progress.fine_grid.native_floor_cells -ne 27 -or $progress.terrain_complete -or $progress.hydrology_complete){throw 'Progress standing incorrect'}
$pres=Read-Json ($e+'carrand_data_preservation_v34.json');if(!$pres.passed -or $pres.summary.asset_count -ne $pres.summary.matching_existing_binding){throw 'Preservation incomplete'}
foreach($r in @($pres.assets)+@($pres.original_inputs)){Check $r}
$start=Read-Json ($chain+'/START.json');foreach($r in $start.sources){Check $r};$live=Get-Process -Id $start.controller_pid -ErrorAction Stop
if($live.StartTime.ToUniversalTime().Ticks -ne ([datetime]$progress.controller.start_time_utc).ToUniversalTime().Ticks){throw 'Controller replaced'}
if((Test-Path -LiteralPath (Join-Path $taskRoot ($chain+'/STOPPED.json'))) -or (Test-Path -LiteralPath (Join-Path $taskRoot ($chain+'/COMPLETE.json')))){throw 'Chain terminal; refresh delivery'}
$fresh=[Collections.Generic.HashSet[string]]::new();foreach($path in @(& git -c core.quotepath=false ls-files --others --exclude-standard)){[void]$fresh.Add($path)}
$files=[Collections.Generic.HashSet[string]]::new()
foreach($name in @('measure_carrand_fit_region_geometry_v1.py','carrand_fit_region_native_source_v1.py','build_carrand_fit_region_fine_start_v1.py','build_carrand_fit_region_fine_parameters_v1.py','verify_carrand_fit_region_return_rounding_v1.py','verify_carrand_fit_region_fine_grid_v1.py','prepare_carrand_fit_region_fine_job_v1.ps1','grow_carrand_fit_region_step_v1.py','grow_carrand_fit_region_segment_v1.py','verify_carrand_fit_region_recovery_v1.py','prepare_carrand_fit_region_growth_job_v1.ps1','prepare_carrand_fit_region_segment_v1.ps1','record_carrand_region12_fine_progress_v1.ps1','deliver_carrand_region12_fine_progress_v1.ps1')){[void]$files.Add($t+$name)}
[void]$files.Add($t+'record_carrand_region12_fine_progress_v1_parser_failure.ps1.txt')
[void]$files.Add($p+'carrand_system_contract_v86.json')
foreach($name in @('carrand_chain_hold_region12_fine_v1.json','carrand_chain_hold_region12_fine_v1_resumed.json','carrand_data_preservation_v34.json','carrand_region12_fine_progress_v1.json')){[void]$files.Add($e+$name)}
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md','RUN_CONTROL.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md')){[void]$files.Add('ChatGPT/world_model/'+$name)}
$expectedFailures=@()
function Include-Job($receiptPath){
 $stem=[IO.Path]::GetFileNameWithoutExtension($receiptPath);$r=Read-Json $receiptPath
 if($r.accounting.active_processes -ne 0 -or $r.changed.Count -ne 0 -or ($r.passed -eq ($stem -in $expectedFailures))){throw ('Unexpected terminal standing '+$stem)}
 if($r.result.control){Check $r.result.control;$c=Read-Json $r.result.control.path;if($c.passed -ne $r.passed){throw 'Control/receipt standing differs'}}
 [void]$files.Add($receiptPath);$work=Join-Path $taskRoot ($e+$stem+'.work')
 foreach($f in Get-ChildItem -LiteralPath $work -Recurse -File){$rp=Relative $f.FullName;if($fresh.Contains($rp) -and $f.Extension -in @('.json','.jsonl','.log','.py')){[void]$files.Add($rp)}}
 foreach($suffix in @('.json','_dependencies.json')){[void]$files.Add($p+$stem+$suffix)}
 $jobStart=Read-Json ($e+$stem+'.work/start.json')
 foreach($snapshot in $jobStart.snapshots){$rp=Relative $snapshot.stored;if($fresh.Contains($rp)){[void]$files.Add($rp)}}
}
foreach($job in $progress.jobs){Check $job.receipt;Include-Job $job.receipt.path}
foreach($suffix in @('.json','_dependencies.json')){[void]$files.Add($p+'carrand_fit_region_012_segment_003_v1'+$suffix)}
$completed=@();foreach($file in @(Get-ChildItem -LiteralPath (Join-Path $taskRoot $chain) -Filter 'STEP_*_RESULT.json' -File|Sort-Object Name)){
 $rel=Relative $file.FullName;$r=Read-Json $rel
 foreach($ref in @($r.receipt,$r.control,$r.commit,$r.checkpoint,$r.parent_link)){Check $ref}
 $control=Read-Json $r.control.path
 if(!$r.passed -or !$control.full_growth_step_verified -or $control.completed_steps -ne $r.step){throw 'Invalid completed controller result'}
 [void]$files.Add($rel);[void]$files.Add($chain+('/STEP_{0:D3}_START.json' -f $r.step));Include-Job $r.receipt.path
 $completed+=@{step=$r.step;result=(Ref $rel);receipt=$r.receipt;checkpoint=$r.checkpoint}
}
foreach($path in $files){if($path.EndsWith('.ps1')){$tokens=$null;$errors=$null;[void][Management.Automation.Language.Parser]::ParseFile((Join-Path $taskRoot $path),[ref]$tokens,[ref]$errors);if($errors.Count){throw ('PowerShell syntax '+$path)}}}
$dest=$e+'carrand_region12_fine_delivery_v1.json';[void]$files.Add($dest)
$result=@{passed=$true;contract=(Ref ($p+'carrand_system_contract_v86.json'));progress=$new.region12_fine_growth_progress_v86;previous_contract_fields_unchanged=$same;assets_reverified=$pres.summary.asset_count;original_inputs_reverified=2;live_controller_pid=$live.Id;live_controller_start_utc=$live.StartTime.ToUniversalTime().ToString('o');completed_results=$completed;last_completed_at_snapshot=$completed[-1].step;region12_native_preparation_verified=$true;region12_fine_resampling_complete=$true;additional_region_erosion_steps=2;active_chain_sources_unchanged=$true;files_to_stage=@($files|Sort-Object);scope='Original-driver fine-grid replay, exact rounded native constraints, two actual regional growth steps and fresh recovery verified. Stable catalogue through northern step seventeen and regional step two, plus individually verified subsequent completed northern checkpoints. Remaining evolution, fits and terrain/hydrology still required.'}
$s=[IO.File]::Open((Join-Path $taskRoot $dest),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,[Text.UTF8Encoding]::new($false));try{$w.Write(($result|ConvertTo-Json -Depth 100))}finally{$w.Dispose()}
@{passed=$true;files=$files.Count;unchanged_fields=$same;completed_snapshot=$completed[-1].step;live_controller=$live.Id}|ConvertTo-Json
