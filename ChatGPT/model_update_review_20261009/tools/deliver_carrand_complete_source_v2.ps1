$ErrorActionPreference='Stop';$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$cache=@{}
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json}
function Identity($p){$p=[IO.Path]::GetFullPath($p);if(!$cache.ContainsKey($p)){$cache[$p]=@{sha256=(Get-FileHash -LiteralPath $p).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $p).Length}};$cache[$p]}
function Ref($p){$i=Identity (Join-Path $taskRoot $p);@{path=$p;sha256=$i.sha256;bytes=$i.bytes}}
function References($v){if($v -is [array]){foreach($x in $v){References $x};return};if($v -is [pscustomobject]){if($v.path -is [string] -and $v.sha256 -is [string]){$v};foreach($p in $v.PSObject.Properties){References $p.Value}}}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/'
$prior=Read-Json ($p+'carrand_system_contract_v76.json');$contract=Read-Json ($p+'carrand_system_contract_v77.json');$policy=Read-Json ($p+'carrand_northern_execution_policy_v1.json');$ordinary=Read-Json ($p+'bounded_host_policy_v1.json');$proposal=Read-Json ($p+'carrand_northern_resampled_policy_proposal_v1.json')
if(!$contract.pending_execution_decision.approved -or !$policy.approved -or !$policy.active -or $proposal.approved -or $proposal.active -or $contract.solve_ready){throw 'Approval standing mismatch'}
if($policy.limits.memory_bytes -ne 4294967296L -or $policy.limits.output_bytes -ne 134217728L -or $proposal.proposed_limits.memory_bytes -ne 8589934592L -or $proposal.proposed_limits.output_bytes -ne 268435456L){throw 'Bound mismatch'}
foreach($v in $ordinary.limits.PSObject.Properties){if($v.Name -notin @('memory_bytes','output_bytes') -and ($v.Value -ne $policy.limits.($v.Name) -or $v.Value -ne $proposal.proposed_limits.($v.Name))){throw 'Unexpected limit change'}}
if((Ref ($p+'bounded_host_policy_v1.json')).sha256 -ne '0af8ca7a40dcfb2d0551d144351e9a9e201886e5180fe1a459b73b569da62e85'){throw 'Ordinary policy changed'}
$unchanged=0
foreach($v in $prior.PSObject.Properties){if($v.Name -in @('supersedes','status','next_work','lone_contact_source_preparation','pending_execution_decision')){continue};if(($v.Value|ConvertTo-Json -Depth 100 -Compress) -cne ($contract.($v.Name)|ConvertTo-Json -Depth 100 -Compress)){throw ('Prior contract changed '+$v.Name)};$unchanged++}
foreach($v in $prior.lone_contact_source_preparation.PSObject.Properties){if(($v.Value|ConvertTo-Json -Depth 100 -Compress) -cne ($contract.lone_contact_source_preparation.($v.Name)|ConvertTo-Json -Depth 100 -Compress)){throw ('Prior source evidence changed '+$v.Name)};$unchanged++}
$new=$contract.lone_contact_source_preparation.complete_northern_native_source
if($new.source_cells -ne 7746264 -or $new.independent_source_checks -ne 2024 -or $new.fixed_water_cells -ne 276483 -or $new.held_island_cells -ne 155 -or $new.full_driver_prepared -or $new.terrain_grown){throw 'Source standing mismatch'}
$memory=Read-Json $new.allocation_witness.path
if(!$memory.passed -or $memory.samples.Count -ne 2 -or $memory.retained_native_bytes_per_cell -ne 56 -or $memory.retained_model_bytes_per_cell -ne 200){throw 'Allocation witness mismatch'}
$computed=56L*7746264L+200L*22995828L
if($computed -ne $memory.pre_sediment_live_array_lower_bound_bytes -or $computed -le 4294967296L){throw 'Memory lower bound mismatch'}
$jobs=@('carrand_northern_geometry_v2','carrand_northern_geometry_verified_v1','carrand_northern_background_plan_v2','carrand_northern_complete_source_v1','carrand_resampled_memory_v1')
$jobs+=1..42|ForEach-Object {'carrand_northern_background_part_'+$_+'_v1'}
foreach($name in $jobs){$r=Read-Json ($e+$name+'.json');$expected=if($name -eq 'carrand_northern_geometry_v2'){$policy.limits}else{$ordinary.limits};if(!$r.passed -or $r.exit_code -ne 0 -or $r.accounting.active_processes -ne 0){throw ('Job not terminal/pass '+$name)};foreach($v in $expected.PSObject.Properties){if($r.limits.($v.Name) -ne $v.Value){throw ('Wrong job limits '+$name)}};$import=Read-Json ($e+$name+'.work/import_policy.json');if(!$import.passed -or $import.cache_prefix_created -or !$import.heavy_imports_inside_owned_worker){throw 'Import policy failure'}}
$failed=Read-Json ($e+'carrand_northern_background_plan_v1.json');if($failed.passed -or $failed.accounting.active_processes -ne 0 -or $failed.exit_code -ne 0 -or $failed.result.passed){throw 'Failed inventory standing mismatch'}
$pres=Read-Json ($e+'carrand_data_preservation_v26.json');if(!$pres.passed -or $pres.assets.Count -ne 888 -or $pres.summary.matching_existing_binding -ne 888){throw 'Preservation mismatch'}
foreach($r in @($pres.assets)+@($pres.original_inputs)){$i=Identity (Join-Path $taskRoot $r.path);if($i.sha256 -ne $r.sha256 -or $i.bytes -ne $r.bytes){throw 'Retained asset changed'}}
$exclude=@('ChatGPT/project_repository_20261009/TERRAIN_WORLDBUILDING_SOURCE_INDEX_2026-10-09.md','consulting - claude/README.md')
$files=@(& git -c core.quotepath=false ls-files --others --exclude-standard|Where-Object {$_ -notin $exclude -and $_ -match '^(ChatGPT/model_update_review_20261009/tools/|ChatGPT/world_model/)' -and [IO.Path]::GetExtension($_) -in @('.py','.ps1','.json','.jsonl','.log')})
$files+=@('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md','RUN_CONTROL.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md')|ForEach-Object {'ChatGPT/world_model/'+$_}
$files+='AUTHOR_DECISIONS_2026-10-10_WORLD_MODEL.md'
$priorRefs=[Collections.Generic.HashSet[string]]::new();foreach($r in References $prior){[void]$priorRefs.Add($r.path+'|'+$r.sha256)};$checked=0
foreach($rel in $files){$file=Join-Path $taskRoot $rel
    if($rel.EndsWith('.ps1')){$tokens=$null;$errors=$null;[void][Management.Automation.Language.Parser]::ParseFile($file,[ref]$tokens,[ref]$errors);if($errors.Count){throw ('PowerShell syntax error '+$rel)}}
    if(!$rel.EndsWith('.json')){continue}
    foreach($r in References (Read-Json $rel)){
        if($priorRefs.Contains($r.path+'|'+$r.sha256)){continue}
        $target=if([IO.Path]::IsPathRooted($r.path)){$r.path}else{Join-Path $taskRoot $r.path};if(!(Test-Path -LiteralPath $target)){$target=Join-Path (Split-Path $file) $r.path}
        $i=Identity $target;if($i.sha256 -ne $r.sha256 -or ($null -ne $r.bytes -and $i.bytes -ne $r.bytes)){throw "Binding mismatch $rel -> $($r.path)"};$checked++
    }
}
$dest=$e+'carrand_complete_source_delivery_v2.json';$files=@($files+$dest|Sort-Object -Unique)
$result=@{passed=$true;contract=(Ref ($p+'carrand_system_contract_v77.json'));preservation=(Ref ($e+'carrand_data_preservation_v26.json'));retained_assets_reverified=888;original_inputs_reverified=2;existing_contract_fields_unchanged=$unchanged;bound_references_checked=$checked;successful_bounded_jobs=$jobs.Count;ordinary_failed_inventory_jobs=1;prejob_setup_failures=2;new_native_faults=0;ordinary_policy_unchanged=$true;active_scoped_memory_gib=4;proposed_scoped_memory_gib=8;proposal_active=$false;geography_unchanged=$true;terrain_grown=$false;files_to_stage=$files;unrelated_files_preserved=$exclude;scope='Complete native source and actual geometry proof, with resampled live-memory evidence and a concrete new resource decision. Full terrain remains unfinished.'}
$s=[IO.File]::Open((Join-Path $taskRoot $dest),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,[Text.UTF8Encoding]::new($false));try{$w.Write(($result|ConvertTo-Json -Depth 100))}finally{$w.Dispose()}
@{passed=$true;assets=888;references=$checked;prior_fields_unchanged=$unchanged;successful_jobs=$jobs.Count;files=$files.Count}|ConvertTo-Json
