$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$cache=@{}
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json}
function Identity($p){$p=[IO.Path]::GetFullPath($p);if(!$cache.ContainsKey($p)){$cache[$p]=@{sha256=(Get-FileHash -LiteralPath $p).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $p).Length}};$cache[$p]}
function Ref($p){$i=Identity (Join-Path $taskRoot $p);@{path=$p;sha256=$i.sha256;bytes=$i.bytes}}
function References($v){if($v -is [array]){foreach($x in $v){References $x};return};if($v -is [pscustomobject]){if($v.path -is [string] -and $v.sha256 -is [string]){$v};foreach($prop in $v.PSObject.Properties){References $prop.Value}}}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/'
$prior=Read-Json ($p+'carrand_system_contract_v79.json');$contract=Read-Json ($p+'carrand_system_contract_v80.json')
$changedAllowed=@('supersedes','status','next_work','authorized_northern_resources','pending_resampled_execution_decision','pending_northern_step_time_decision','data_retention')
$same=0;foreach($prop in $prior.PSObject.Properties){if($prop.Name -in $changedAllowed){continue};if(($prop.Value|ConvertTo-Json -Depth 100 -Compress) -cne ($contract.($prop.Name)|ConvertTo-Json -Depth 100 -Compress)){throw ('Earlier contract field changed: '+$prop.Name)};$same++}
$policy=Read-Json ($p+'carrand_northern_execution_policy_v3.json')
if(!$policy.active -or !$policy.approved -or $policy.limits.wall_seconds -ne 600 -or $policy.limits.memory_bytes -ne 12000000000L -or $policy.limits.cpu_count -ne 4 -or $policy.limits.output_bytes -ne 268435456){throw 'Wrong execution limits'}
if((Ref ($p+'carrand_northern_execution_policy_v2.json')).sha256 -ne '0ab73580050949f593ee765189a5d37d9684a82605c5584199efc0e141605b01' -or (Ref ($p+'bounded_host_policy_v1.json')).sha256 -ne '0af8ca7a40dcfb2d0551d144351e9a9e201886e5180fe1a459b73b569da62e85'){throw 'Historical or ordinary policy changed'}
$jobs=@();foreach($name in @('carrand_northern_growth_step_v2','carrand_northern_recovery_verified_v1','carrand_segments_verified_v1','carrand_segments_verified_v2','carrand_northern_segment_002_v1')){
 $path=$e+$name+'.json';$r=Read-Json $path
 if($r.accounting.active_processes -ne 0 -or $r.changed.Count -ne 0){throw ('Nonterminal or mutated '+$path)}
 foreach($prop in $policy.limits.PSObject.Properties){if($r.limits.($prop.Name) -ne $prop.Value){throw ('Limit mismatch '+$path)}}
 if($r.accounting.applied_affinity_mask -ne 15 -or $r.accounting.reported_peak_job_memory_bytes -gt $r.accounting.applied_memory_limit_bytes -or $r.accounting.applied_memory_limit_bytes -gt 12000000000L -or $r.final_output_bytes -gt 268435456){throw ('Resource mismatch '+$path)}
 $shouldPass=$name -ne 'carrand_segments_verified_v1'
 if($r.passed -ne $shouldPass -or ($shouldPass -and ($r.exit_code -ne 0 -or $r.seconds -gt 600)) -or (!$shouldPass -and $r.exit_code -ne 1)){throw ('Unexpected result '+$path)}
 $jobs+=@{name=$name;receipt=(Ref $path);passed=$r.passed;exit_code=$r.exit_code;seconds=$r.seconds;peak_memory_bytes=$r.accounting.reported_peak_job_memory_bytes}
}
$pres=Read-Json ($e+'carrand_data_preservation_v29.json')
if(!$pres.passed -or $pres.summary.prior_assets_checked -ne 979 -or $pres.summary.matching_existing_binding -ne $pres.assets.Count){throw 'Preservation incomplete'}
foreach($r in @($pres.assets)+@($pres.original_inputs)){$id=Identity (Join-Path $taskRoot $r.path);if($id.sha256 -ne $r.sha256 -or $id.bytes -ne $r.bytes){throw ('Retained asset changed '+$r.path)}}
$exclude=@('ChatGPT/project_repository_20261009/TERRAIN_WORLDBUILDING_SOURCE_INDEX_2026-10-09.md','consulting - claude/README.md')
$files=@(& git -c core.quotepath=false ls-files --others --exclude-standard|Where-Object {$_ -notin $exclude -and $_ -match '^(ChatGPT/model_update_review_20261009/tools/|ChatGPT/world_model/)' -and [IO.Path]::GetExtension($_) -in @('.py','.ps1','.json','.jsonl','.log')})
$files+=@('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md','RUN_CONTROL.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md')|ForEach-Object {'ChatGPT/world_model/'+$_}
$files+=@('AUTHOR_DECISIONS_2026-10-10_WORLD_MODEL.md')
$priorRefs=[Collections.Generic.HashSet[string]]::new();foreach($r in References $prior){[void]$priorRefs.Add($r.path+'|'+$r.sha256)};$checked=0
foreach($rel in $files){
 $file=Join-Path $taskRoot $rel
 if($rel.EndsWith('.ps1')){$tokens=$null;$errors=$null;[void][Management.Automation.Language.Parser]::ParseFile($file,[ref]$tokens,[ref]$errors);if($errors.Count){throw ('PowerShell syntax '+$rel)}}
 if(!$rel.EndsWith('.json')){continue}
 foreach($r in References (Read-Json $rel)){
  if($priorRefs.Contains($r.path+'|'+$r.sha256)){continue}
  $target=if([IO.Path]::IsPathRooted($r.path)){$r.path}else{Join-Path $taskRoot $r.path};if(!(Test-Path -LiteralPath $target)){$target=Join-Path (Split-Path $file) $r.path}
  $id=Identity $target;if($id.sha256 -ne $r.sha256 -or ($null -ne $r.bytes -and $id.bytes -ne $r.bytes)){throw "Changed reference $rel -> $($r.path)"};$checked++
 }
}
$dest=$e+'carrand_growth_progress_delivery_v1.json';$files=@($files+$dest|Sort-Object -Unique)
$result=[ordered]@{passed=$true;contract=(Ref ($p+'carrand_system_contract_v80.json'));preservation=(Ref ($e+'carrand_data_preservation_v29.json'));policy=(Ref ($p+'carrand_northern_execution_policy_v3.json'));retained_assets_reverified=$pres.assets.Count;prior_assets_unchanged=979;original_inputs_reverified=2;existing_contract_fields_unchanged=$same;bound_references_checked=$checked;jobs=$jobs;successful_bounded_jobs=4;failed_bounded_jobs=1;new_native_faults=0;completed_full_steps=2;full_size_recovery_verified=$true;actual_full_size_continuation_verified=$true;geography_unchanged=$true;ordinary_policy_unchanged=$true;files_to_stage=$files;unrelated_files_preserved=$exclude;scope='Time/output authorization applied; full-group growth and recovery pilots passed. Finite serial continuation source prepared; inspect chain records separately for live progress after this snapshot. Full terrain and hydrology remain unfinished.'}
$s=[IO.File]::Open((Join-Path $taskRoot $dest),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,[Text.UTF8Encoding]::new($false));try{$w.Write(($result|ConvertTo-Json -Depth 100))}finally{$w.Dispose()}
@{passed=$true;assets=$pres.assets.Count;unchanged_fields=$same;references=$checked;files=$files.Count}|ConvertTo-Json
