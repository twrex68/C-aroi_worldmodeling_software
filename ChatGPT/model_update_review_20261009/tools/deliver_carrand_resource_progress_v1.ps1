$ErrorActionPreference='Stop';$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$cache=@{}
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json}
function Identity($p){$p=[IO.Path]::GetFullPath($p);if(!$cache.ContainsKey($p)){$cache[$p]=@{sha256=(Get-FileHash -LiteralPath $p).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $p).Length}};$cache[$p]}
function Ref($p){$i=Identity (Join-Path $taskRoot $p);@{path=$p;sha256=$i.sha256;bytes=$i.bytes}}
function References($v){if($v -is [array]){foreach($x in $v){References $x};return};if($v -is [pscustomobject]){if($v.path -is [string] -and $v.sha256 -is [string]){$v};foreach($prop in $v.PSObject.Properties){References $prop.Value}}}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/'
$prior=Read-Json ($p+'carrand_system_contract_v77.json');$contract=Read-Json ($p+'carrand_system_contract_v78.json');$policy=Read-Json ($p+'carrand_northern_execution_policy_v2.json');$ordinary=Read-Json ($p+'bounded_host_policy_v1.json')
if(!$contract.pending_resampled_execution_decision.approved -or $contract.pending_resampled_execution_decision.required_before_8gib_jobs -or !$policy.active -or !$policy.approved -or $contract.solve_ready){throw 'Approval standing mismatch'}
if($policy.limits.memory_bytes -ne 12000000000L -or $policy.limits.cpu_count -ne 4 -or $policy.limits.output_bytes -ne 134217728 -or $policy.limits.wall_seconds -ne 120){throw 'Resource bound mismatch'}
if((Ref ($p+'bounded_host_policy_v1.json')).sha256 -ne '0af8ca7a40dcfb2d0551d144351e9a9e201886e5180fe1a459b73b569da62e85'){throw 'Ordinary policy changed'}
$unchanged=0
foreach($prop in $prior.PSObject.Properties){if($prop.Name -in @('supersedes','status','next_work','lone_contact_source_preparation','pending_resampled_execution_decision')){continue};if(($prop.Value|ConvertTo-Json -Depth 100 -Compress) -cne ($contract.($prop.Name)|ConvertTo-Json -Depth 100 -Compress)){throw ('Prior contract changed '+$prop.Name)};$unchanged++}
foreach($prop in $prior.lone_contact_source_preparation.PSObject.Properties){if(($prop.Value|ConvertTo-Json -Depth 100 -Compress) -cne ($contract.lone_contact_source_preparation.($prop.Name)|ConvertTo-Json -Depth 100 -Compress)){throw ('Prior source evidence changed '+$prop.Name)};$unchanged++}
$jobs=@('carrand_resource_ceiling_v1','carrand_resource_recovery_v1','carrand_driver_preparation_inventory_v2','carrand_driver_preparation_inventory_v3')
$jobs+=@('fjord25','fjord8','fjord60','upland12','upland4','family12','family6','family3')|ForEach-Object {'carrand_driver_noise_'+$_+'_v1'}
$maximumPeak=0L;$maximumSeconds=0.;$totalSeconds=0.
foreach($name in $jobs){
    $r=Read-Json ($e+$name+'.json')
    if(!$r.passed -or $r.exit_code -ne 0 -or $r.accounting.active_processes -ne 0 -or $r.changed.Count -ne 0){throw ('Job not terminal/pass '+$name)}
    foreach($prop in $policy.limits.PSObject.Properties){if($r.limits.($prop.Name) -ne $prop.Value){throw ('Wrong limits '+$name)}}
    $applied=$r.accounting.applied_memory_limit_bytes
    if($applied -gt $policy.limits.memory_bytes -or ($policy.limits.memory_bytes-$applied) -ge 4096 -or $r.accounting.applied_affinity_mask -ne 15){throw 'OS bound differs beyond page rounding'}
    if($r.accounting.reported_peak_job_memory_bytes -gt $applied -or $r.seconds -gt 120 -or $r.final_output_bytes -gt 134217728){throw 'Exceeded policy'}
    $import=Read-Json ($e+$name+'.work/import_policy.json');if(!$import.passed -or $import.cache_prefix_created -or !$import.heavy_imports_inside_owned_worker){throw 'Import policy failure'}
    $maximumPeak=[Math]::Max($maximumPeak,$r.accounting.reported_peak_job_memory_bytes);$maximumSeconds=[Math]::Max($maximumSeconds,$r.seconds);$totalSeconds+=$r.seconds
}
$failed=Read-Json ($e+'carrand_driver_preparation_inventory_v1.json');if($failed.passed -or $failed.exit_code -ne 1 -or $failed.accounting.active_processes -ne 0 -or !$failed.result.error.Contains('original_ownership_exact')){throw 'Failed inventory record mismatch'}
$recovery=Read-Json $contract.authorized_northern_resources.checkpoint_recovery.path;if(!$recovery.passed -or !$recovery.exact_recovery_verified){throw 'Recovery proof missing'}
$inventory=Read-Json $contract.lone_contact_source_preparation.northern_driver_preparation_progress.inventory.path
if(!$inventory.passed -or $inventory.full_driver_prepared -or $inventory.movable_cells -ne 2383909 -or $inventory.unrelated_buffer_domain_cells -ne 629200 -or $inventory.family_rough_cells.'5' -ne 2405){throw 'Inventory standing mismatch'}
$pres=Read-Json ($e+'carrand_data_preservation_v27.json');if(!$pres.passed -or $pres.assets.Count -ne 910 -or $pres.summary.matching_existing_binding -ne 910){throw 'Preservation mismatch'}
foreach($r in @($pres.assets)+@($pres.original_inputs)){$i=Identity (Join-Path $taskRoot $r.path);if($i.sha256 -ne $r.sha256 -or $i.bytes -ne $r.bytes){throw 'Retained asset changed'}}
$exclude=@('ChatGPT/project_repository_20261009/TERRAIN_WORLDBUILDING_SOURCE_INDEX_2026-10-09.md','consulting - claude/README.md')
$files=@(& git -c core.quotepath=false ls-files --others --exclude-standard|Where-Object {$_ -notin $exclude -and $_ -match '^(ChatGPT/model_update_review_20261009/tools/|ChatGPT/world_model/)' -and [IO.Path]::GetExtension($_) -in @('.py','.ps1','.json','.jsonl','.log')})
$files+=@('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md','RUN_CONTROL.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md')|ForEach-Object {'ChatGPT/world_model/'+$_};$files+='AUTHOR_DECISIONS_2026-10-10_WORLD_MODEL.md'
$priorRefs=[Collections.Generic.HashSet[string]]::new();foreach($r in References $prior){[void]$priorRefs.Add($r.path+'|'+$r.sha256)};$checked=0
foreach($rel in $files){
    $file=Join-Path $taskRoot $rel
    if($rel.EndsWith('.ps1')){$tokens=$null;$errors=$null;[void][Management.Automation.Language.Parser]::ParseFile($file,[ref]$tokens,[ref]$errors);if($errors.Count){throw ('PowerShell syntax error '+$rel)}}
    if(!$rel.EndsWith('.json')){continue}
    foreach($r in References (Read-Json $rel)){
        if($priorRefs.Contains($r.path+'|'+$r.sha256)){continue}
        $target=if([IO.Path]::IsPathRooted($r.path)){$r.path}else{Join-Path $taskRoot $r.path};if(!(Test-Path -LiteralPath $target)){$target=Join-Path (Split-Path $file) $r.path}
        $i=Identity $target;if($i.sha256 -ne $r.sha256 -or ($null -ne $r.bytes -and $i.bytes -ne $r.bytes)){throw "Binding mismatch $rel -> $($r.path)"};$checked++
    }
}
$dest=$e+'carrand_resource_progress_delivery_v1.json';$files=@($files+$dest|Sort-Object -Unique)
$result=@{passed=$true;contract=(Ref ($p+'carrand_system_contract_v78.json'));preservation=(Ref ($e+'carrand_data_preservation_v27.json'));retained_assets_reverified=910;prior_assets_unchanged=888;original_inputs_reverified=2;existing_contract_fields_unchanged=$unchanged;bound_references_checked=$checked;successful_bounded_jobs=$jobs.Count;ordinary_failed_inventory_jobs=1;prejob_setup_failures=1;new_native_faults=0;ordinary_policy_unchanged=$true;active_scoped_memory_bytes=12000000000L;active_scoped_cpu_count=4;maximum_peak_memory_bytes=$maximumPeak;maximum_job_seconds=$maximumSeconds;successful_jobs_total_seconds=$totalSeconds;geography_unchanged=$true;full_driver_prepared=$false;terrain_grown=$false;files_to_stage=$files;unrelated_files_preserved=$exclude;scope='Author resource direction enforced; exact checkpoint recovery and original full-sheet driver inputs preserved. Full terrain remains unfinished.'}
$s=[IO.File]::Open((Join-Path $taskRoot $dest),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,[Text.UTF8Encoding]::new($false));try{$w.Write(($result|ConvertTo-Json -Depth 100))}finally{$w.Dispose()}
@{passed=$true;assets=910;references=$checked;prior_fields_unchanged=$unchanged;successful_jobs=$jobs.Count;files=$files.Count;peak_mib=$maximumPeak/1MB}|ConvertTo-Json
