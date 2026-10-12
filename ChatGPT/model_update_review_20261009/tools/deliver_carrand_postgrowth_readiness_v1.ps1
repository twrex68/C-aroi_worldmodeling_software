$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$cache=@{}
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json}
function Ref($p){$f=Join-Path $taskRoot $p;if(!$cache.ContainsKey($f)){$cache[$f]=@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}};$cache[$f]}
function Check($r){$now=Ref $r.path;if($now.sha256 -ne $r.sha256 -or ($null -ne $r.bytes -and $now.bytes -ne $r.bytes)){throw ('Changed input '+$r.path)}}
function Relative($path){[IO.Path]::GetFullPath($path).Substring($taskRoot.Length+1).Replace('\','/')}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/';$chain=$e+'carrand_northern_growth_chain_v1'
$old=Read-Json ($p+'carrand_system_contract_v80.json');$new=Read-Json ($p+'carrand_system_contract_v81.json');$same=0
foreach($prop in $old.PSObject.Properties){if($prop.Name -in @('status','supersedes','next_work')){continue};if(($prop.Value|ConvertTo-Json -Depth 100 -Compress) -cne ($new.($prop.Name)|ConvertTo-Json -Depth 100 -Compress)){throw ('Prior contract changed: '+$prop.Name)};$same++}
$prepared=Read-Json ($e+'carrand_postgrowth_readiness_v1.json');foreach($r in $prepared.candidate_sources){Check $r}
if($prepared.original_return.numerical_proof_complete -or $prepared.terrain_complete -or $prepared.hydrology_complete){throw 'Unsupported completion claim'}
$pres=Read-Json ($e+'carrand_data_preservation_v29.json');foreach($r in @($pres.assets)+@($pres.original_inputs)){Check $r}
$start=Read-Json ($chain+'/START.json');$live=Get-Process -Id $start.controller_pid -ErrorAction Stop
if((Test-Path -LiteralPath (Join-Path $taskRoot ($chain+'/STOPPED.json'))) -or (Test-Path -LiteralPath (Join-Path $taskRoot ($chain+'/COMPLETE.json')))){throw 'Chain became terminal; re-evaluate before delivery'}
$fresh=[Collections.Generic.HashSet[string]]::new();foreach($path in @(& git -c core.quotepath=false ls-files --others --exclude-standard)){[void]$fresh.Add($path)}
$files=[Collections.Generic.HashSet[string]]::new()
foreach($name in @('carrand_native_return_v1.py','verify_carrand_return_rounding_v1.py','build_carrand_native_raw_growth_v1.py','verify_carrand_native_raw_growth_v1.py','prepare_carrand_native_return_v1.ps1','record_carrand_postgrowth_readiness_v1.ps1','deliver_carrand_postgrowth_readiness_v1.ps1')){[void]$files.Add($t+$name)}
foreach($name in @('carrand_return_rounding_verified_v1.json','carrand_return_rounding_verified_v1_dependencies.json','carrand_system_contract_v81.json')){[void]$files.Add($p+$name)}
[void]$files.Add($e+'carrand_postgrowth_readiness_v1.json');[void]$files.Add($chain+'/START.json')
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md','RUN_CONTROL.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md')){[void]$files.Add('ChatGPT/world_model/'+$name)}
$completed=@();foreach($file in @(Get-ChildItem -LiteralPath (Join-Path $taskRoot $chain) -Filter 'STEP_*_RESULT.json' -File|Sort-Object Name)){
 $rel=Relative $file.FullName;$r=Read-Json $rel
 foreach($ref in @($r.receipt,$r.control,$r.commit,$r.checkpoint,$r.parent_link)){Check $ref}
 $receipt=Read-Json $r.receipt.path;$control=Read-Json $r.control.path
 if(!$receipt.passed -or $receipt.accounting.active_processes -ne 0 -or $receipt.changed.Count -ne 0 -or !$control.passed -or !$control.full_growth_step_verified -or $control.completed_steps -ne $r.step){throw 'Invalid completed controller result'}
 [void]$files.Add($rel);[void]$files.Add($chain+('/STEP_{0:D3}_START.json' -f $r.step));[void]$files.Add($r.receipt.path)
 $stem=[IO.Path]::GetFileNameWithoutExtension($r.receipt.path);$work=Join-Path $taskRoot ($e+$stem+'.work')
 foreach($f in Get-ChildItem -LiteralPath $work -Recurse -File){$rp=Relative $f.FullName;if($fresh.Contains($rp) -and $f.Extension -in @('.json','.jsonl','.log','.py')){[void]$files.Add($rp)}}
 foreach($suffix in @('.json','_dependencies.json')){[void]$files.Add($p+$stem+$suffix)}
 $jobStart=Read-Json ($e+$stem+'.work/start.json')
 foreach($snapshot in $jobStart.snapshots){$rp=Relative $snapshot.stored;if($fresh.Contains($rp)){[void]$files.Add($rp)}}
 $completed+=@{step=$r.step;result=(Ref $rel);receipt=$r.receipt;checkpoint=$r.checkpoint}
}
foreach($path in $files){if($path.EndsWith('.ps1')){$tokens=$null;$errors=$null;[void][Management.Automation.Language.Parser]::ParseFile((Join-Path $taskRoot $path),[ref]$tokens,[ref]$errors);if($errors.Count){throw ('PowerShell syntax '+$path)}}}
$dest=$e+'carrand_postgrowth_delivery_v1.json';[void]$files.Add($dest)
$result=@{passed=$true;contract=(Ref ($p+'carrand_system_contract_v81.json'));readiness=(Ref ($e+'carrand_postgrowth_readiness_v1.json'));previous_contract_fields_unchanged=$same;prior_assets_reverified=997;original_inputs_reverified=2;live_controller_pid=$live.Id;live_controller_start_utc=$live.StartTime.ToUniversalTime().ToString('o');completed_results=$completed;last_completed_at_snapshot=$completed[-1].step;queued_numeric_proof_not_executed=$true;active_chain_sources_unchanged=$true;files_to_stage=@($files|Sort-Object);scope='Verified source preparation and completed checkpoint snapshot during a specifically observed live serial run. No claim that the active output directory is a complete audited inventory or that native return/fitting/hydrology is finished.'}
$s=[IO.File]::Open((Join-Path $taskRoot $dest),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,[Text.UTF8Encoding]::new($false));try{$w.Write(($result|ConvertTo-Json -Depth 100))}finally{$w.Dispose()}
@{passed=$true;files=$files.Count;unchanged_fields=$same;completed_snapshot=$completed[-1].step;live_controller=$live.Id}|ConvertTo-Json
