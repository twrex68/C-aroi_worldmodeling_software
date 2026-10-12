$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$cache=@{}
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json}
function Ref($p){$f=Join-Path $taskRoot $p;if(!$cache.ContainsKey($f)){$cache[$f]=@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}};$cache[$f]}
function Check($r){$now=Ref $r.path;if($now.sha256 -ne $r.sha256 -or ($null -ne $r.bytes -and $now.bytes -ne $r.bytes)){throw ('Changed input '+$r.path)}}
function Relative($path){[IO.Path]::GetFullPath($path).Substring($taskRoot.Length+1).Replace('\','/')}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/';$chain=$e+'carrand_northern_growth_chain_v1'
$old=Read-Json ($p+'carrand_system_contract_v81.json');$new=Read-Json ($p+'carrand_system_contract_v82.json');$same=0
foreach($prop in $old.PSObject.Properties){if($prop.Name -in @('status','supersedes','next_work')){continue};if(($prop.Value|ConvertTo-Json -Depth 100 -Compress) -cne ($new.($prop.Name)|ConvertTo-Json -Depth 100 -Compress)){throw ('Prior contract changed: '+$prop.Name)};$same++}
Check $new.return_proof_progress_v82;$progress=Read-Json $new.return_proof_progress_v82.path
if(!$progress.return_proof.original_dtype_return_verified -or !$progress.controller_hold.same_controller_resumed -or $progress.terrain_complete -or $progress.hydrology_complete){throw 'Progress standing incorrect'}
$pres=Read-Json ($e+'carrand_data_preservation_v30.json');if(!$pres.passed -or $pres.summary.asset_count -ne $pres.summary.matching_existing_binding){throw 'Preservation incomplete'}
foreach($r in @($pres.assets)+@($pres.original_inputs)){Check $r}
$start=Read-Json ($chain+'/START.json');foreach($r in $start.sources){Check $r};$live=Get-Process -Id $start.controller_pid -ErrorAction Stop
if($live.StartTime.ToUniversalTime().Ticks -ne ([datetime]$progress.live_controller.start_utc).ToUniversalTime().Ticks){throw 'Controller replaced'}
if((Test-Path -LiteralPath (Join-Path $taskRoot ($chain+'/STOPPED.json'))) -or (Test-Path -LiteralPath (Join-Path $taskRoot ($chain+'/COMPLETE.json')))){throw 'Chain terminal; refresh delivery'}
$fresh=[Collections.Generic.HashSet[string]]::new();foreach($path in @(& git -c core.quotepath=false ls-files --others --exclude-standard)){[void]$fresh.Add($path)}
$files=[Collections.Generic.HashSet[string]]::new()
foreach($name in @('control_carrand_chain_hold_v1.ps1','control_carrand_chain_hold_v2.ps1','inspect_carrand_postgrowth_groups_v1.py','audit_carrand_preservation_v25.ps1','record_carrand_return_proof_v1.ps1','deliver_carrand_return_proof_v1.ps1')){[void]$files.Add($t+$name)}
foreach($name in @('carrand_system_contract_v82.json')){[void]$files.Add($p+$name)}
foreach($name in @('carrand_chain_hold_rounding_v1.json','carrand_chain_hold_rounding_v1_resumed.json','carrand_data_preservation_v30.json','carrand_return_proof_progress_v1.json')){[void]$files.Add($e+$name)}
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md','RUN_CONTROL.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md')){[void]$files.Add('ChatGPT/world_model/'+$name)}
function Include-Job($receiptPath){
 $r=Read-Json $receiptPath;if(!$r.passed -or $r.accounting.active_processes -ne 0 -or $r.changed.Count -ne 0){throw 'Receipt not terminal/passing'}
 Check $r.result.control;$c=Read-Json $r.result.control.path;if(!$c.passed){throw 'Control failed'}
 [void]$files.Add($receiptPath);$stem=[IO.Path]::GetFileNameWithoutExtension($receiptPath);$work=Join-Path $taskRoot ($e+$stem+'.work')
 foreach($f in Get-ChildItem -LiteralPath $work -Recurse -File){$rp=Relative $f.FullName;if($fresh.Contains($rp) -and $f.Extension -in @('.json','.jsonl','.log','.py')){[void]$files.Add($rp)}}
 foreach($suffix in @('.json','_dependencies.json')){[void]$files.Add($p+$stem+$suffix)}
 $jobStart=Read-Json ($e+$stem+'.work/start.json')
 foreach($snapshot in $jobStart.snapshots){$rp=Relative $snapshot.stored;if($fresh.Contains($rp)){[void]$files.Add($rp)}}
}
foreach($name in @('carrand_return_rounding_verified_v1','carrand_postgrowth_groups_v1')){Include-Job ($e+$name+'.json')}
$completed=@();foreach($file in @(Get-ChildItem -LiteralPath (Join-Path $taskRoot $chain) -Filter 'STEP_*_RESULT.json' -File|Sort-Object Name)){
 $rel=Relative $file.FullName;$r=Read-Json $rel
 foreach($ref in @($r.receipt,$r.control,$r.commit,$r.checkpoint,$r.parent_link)){Check $ref}
 $control=Read-Json $r.control.path
 if(!$r.passed -or !$control.full_growth_step_verified -or $control.completed_steps -ne $r.step){throw 'Invalid completed controller result'}
 [void]$files.Add($rel);[void]$files.Add($chain+('/STEP_{0:D3}_START.json' -f $r.step));Include-Job $r.receipt.path
 $completed+=@{step=$r.step;result=(Ref $rel);receipt=$r.receipt;checkpoint=$r.checkpoint}
}
foreach($path in $files){if($path.EndsWith('.ps1')){$tokens=$null;$errors=$null;[void][Management.Automation.Language.Parser]::ParseFile((Join-Path $taskRoot $path),[ref]$tokens,[ref]$errors);if($errors.Count){throw ('PowerShell syntax '+$path)}}}
$dest=$e+'carrand_return_proof_delivery_v1.json';[void]$files.Add($dest)
$result=@{passed=$true;contract=(Ref ($p+'carrand_system_contract_v82.json'));progress=$new.return_proof_progress_v82;previous_contract_fields_unchanged=$same;assets_reverified=$pres.summary.asset_count;original_inputs_reverified=2;live_controller_pid=$live.Id;live_controller_start_utc=$live.StartTime.ToUniversalTime().ToString('o');completed_results=$completed;last_completed_at_snapshot=$completed[-1].step;original_return_proof_passed=$true;prepared_group_inventory_passed=$true;active_chain_sources_unchanged=$true;files_to_stage=@($files|Sort-Object);scope='Verified numerical return-floor proof, actual group membership and stable retained-data catalogue, plus individually verified completed checkpoints from the continuing serial chain. This does not certify the changing output directory as a complete inventory or final terrain/hydrology.'}
$s=[IO.File]::Open((Join-Path $taskRoot $dest),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,[Text.UTF8Encoding]::new($false));try{$w.Write(($result|ConvertTo-Json -Depth 100))}finally{$w.Dispose()}
@{passed=$true;files=$files.Count;unchanged_fields=$same;completed_snapshot=$completed[-1].step;live_controller=$live.Id}|ConvertTo-Json
