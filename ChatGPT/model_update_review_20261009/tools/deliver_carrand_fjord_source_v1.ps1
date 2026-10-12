$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
$cache=@{}
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json}
function Identity($p){$p=[IO.Path]::GetFullPath($p);if(!$cache.ContainsKey($p)){$cache[$p]=@{sha256=(Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $p).Length}};$cache[$p]}
function Ref($p){$id=Identity (Join-Path $taskRoot $p);@{path=$p;sha256=$id.sha256;bytes=$id.bytes}}
function References($value){
    if($value -is [array]){foreach($child in $value){References $child};return}
    if($value -is [pscustomobject]){
        if($value.path -is [string] -and $value.sha256 -is [string]){$value}
        foreach($p in $value.PSObject.Properties){References $p.Value}
    }
}
$prefix='ChatGPT/world_model/evidence/'
$contract=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v70.json'
$prior=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v69.json'
$milestone=$contract.lone_contact_source_preparation.complete_fjord_source_fields
if($contract.solve_ready -or $null -ne $contract.pending_visual_decision -or $milestone.driver_ready -or $milestone.terrain_adopted -or $milestone.remaining_upland_numeric_fields_complete -or $milestone.full_source_assembler_complete -or !$milestone.complete_initial_fjord_numeric_fields -or !$milestone.complete_lone_summit_rule -or $milestone.initial_eligible_cells -ne 4167292 -or $milestone.independent_check_total -ne 124){throw 'Contract standing mismatch'}
$policy=(Read-Json 'ChatGPT/world_model/profiles/bounded_host_policy_v1.json').limits
$rows=@();$peak=0
foreach($r in $milestone.receipts){
    $job=Read-Json $r.path
    if(!$job.passed -or $job.accounting.active_processes -ne 0 -or $job.exit_code -ne 0 -or $null -ne $job.reason -or $job.changed.Count -ne 0){throw 'Job outcome mismatch'}
    foreach($p in $policy.PSObject.Properties){if($job.limits.($p.Name) -ne $p.Value){throw 'Limits changed'}}
    foreach($s in $job.identities){if((Identity (Join-Path $taskRoot $s.path)).sha256 -ne $s.sha256){throw 'Job source changed'}}
    $peak=[Math]::Max($peak,$job.accounting.reported_peak_job_memory_bytes)
    $rows+=@{receipt=(Ref $r.path);seconds=$job.seconds;active=0}
}
if($rows.Count -ne 29 -or $peak/1MB -ne $milestone.maximum_successful_reported_peak_memory_mib){throw 'Execution totals mismatch'}
$fault=Read-Json $milestone.runtime_incident.path;$probe=Read-Json $milestone.runtime_probe.path
if($fault.exception -ne '0xc0000005' -or $fault.worker_started -or $fault.work_folder_created -or !$probe.passed -or @($probe.result.checks.PSObject.Properties).Count -ne 6 -or @($probe.result.checks.PSObject.Properties|Where-Object {!$_.Value}).Count){throw 'Runtime evidence mismatch'}
if(Test-Path -LiteralPath (Join-Path $taskRoot $fault.attempted_report)){throw 'Original failed launch was rerun'}
if(Test-Path -LiteralPath (Join-Path $taskRoot ([IO.Path]::ChangeExtension($fault.attempted_report,'.work')))){throw 'Unexpected original work folder'}
foreach($r in $milestone.retained_unstarted_profiles){
    if((Identity (Join-Path $taskRoot $r.path)).sha256 -ne $r.sha256){throw 'Original launch profile changed'}
}
foreach($r in $milestone.dependency_manifests){
    $manifest=Read-Json $r.path
    foreach($s in $manifest.sources){if((Identity (Join-Path $taskRoot $s.path)).sha256 -ne $s.sha256){throw 'Frozen dependency changed'}}
}
$invocation=Read-Json $milestone.invocation_correction.path
if($invocation.worker_started -or $invocation.work_created -or $invocation.numerical_payload_created -or $invocation.native_fault -or $invocation.observed_error -notlike '*--report*'){throw 'Invocation correction mismatch'}
$old=Read-Json ($prefix+'carrand_data_preservation_v18.json');$now=Read-Json ($prefix+'carrand_data_preservation_v19.json')
if(!$now.passed -or $now.summary.matching_existing_binding -ne $now.assets.Count -or $old.assets.Count -ne 566 -or $now.assets.Count -ne 584){throw 'Preservation incomplete'}
$assets=@{};foreach($r in $now.assets){$assets[$r.path]=$r}
foreach($r in $old.assets){$n=$assets[$r.path];if($null -eq $n -or $r.sha256 -ne $n.sha256 -or $r.bytes -ne $n.bytes){throw 'Prior asset changed'}}
foreach($r in @($now.assets)+@($now.original_inputs)){$id=Identity (Join-Path $taskRoot $r.path);if($id.sha256 -ne $r.sha256 -or $id.bytes -ne $r.bytes){throw 'Asset hash mismatch'}}
$unchanged=0
foreach($p in $prior.PSObject.Properties){
    if($p.Name -in @('supersedes','status','data_retention','next_work','lone_contact_source_preparation')){continue}
    if(($p.Value|ConvertTo-Json -Depth 100 -Compress) -cne ($contract.($p.Name)|ConvertTo-Json -Depth 100 -Compress)){throw "Prior contract field changed: $($p.Name)"};$unchanged++
}
foreach($p in $prior.lone_contact_source_preparation.PSObject.Properties){
    if(($p.Value|ConvertTo-Json -Depth 100 -Compress) -cne ($contract.lone_contact_source_preparation.($p.Name)|ConvertTo-Json -Depth 100 -Compress)){throw "Prior source field changed: $($p.Name)"};$unchanged++
}
$independent=0
foreach($key in @($milestone.evidence.PSObject.Properties.Name|Where-Object {$_ -match 'verification'})){
    $r=Read-Json $milestone.evidence.$key.path
    if(!$r.passed -or @($r.checks.PSObject.Properties|Where-Object {!$_.Value}).Count){throw 'Independent check failed'}
    $independent+=@($r.checks.PSObject.Properties).Count
}
if($independent -ne 124){throw 'Independent check total changed'}
$support=Read-Json $milestone.evidence.support.path;$lone=Read-Json $milestone.evidence.lone_targets.path
if($support.counts.eligible_fjord -ne 4167292 -or $support.counts.region -ne 4565277 -or $lone.components -ne 252 -or $lone.contact_components.Count -ne 110 -or $lone.region_contact_cells -ne 357952 -or $lone.changed_components.Count -ne 0 -or $lone.maximum_peak_increment_m -ne 0){throw 'Complete source counts mismatch'}
$stop=0;$ties=0;$maxDistance=0
foreach($i in 1..12){
    $b=Read-Json $milestone.evidence.('part_'+$i).path;$q=Read-Json $milestone.evidence.('part_'+$i+'_verification').path
    if($b.slice[0] -ne $stop -or $b.slice[1]-$b.slice[0] -ne $b.cells -or $b.slice[1] -ne $q.slice[1] -or $b.slice[0] -ne $q.slice[0]){throw 'Ordinal gap or overlap'}
    $stop=$b.slice[1];$ties+=$b.water_context.ambiguous_water_points;$maxDistance=[Math]::Max($maxDistance,$b.water_context.maximum_native_distance_pixels)
    if($b.constants.family -ne 8 -or $b.constants.upl_type -ne 1 -or $b.constants.acc_crit_km2 -ne 10 -or $b.constants.d_mult -ne 1 -or $b.constants.source_protect -or $b.aliases.ceiling -ne 'upl_peak'){throw 'Original source constants changed'}
    foreach($p in $q.maximum_absolute_errors.PSObject.Properties){if($p.Value -ne 0){throw 'Numerical field mismatch'}}
    foreach($witness in $b.prior_witnesses){foreach($p in $witness.maximum_errors.PSObject.Properties){if($p.Value -ne 0){throw 'Prior source witness changed'}}}
}
if($stop -ne 4167292 -or $ties -ne 170678 -or $maxDistance -ne 298){throw 'Complete coverage/geometry mismatch'}
$exclude=@('ChatGPT/project_repository_20261009/TERRAIN_WORLDBUILDING_SOURCE_INDEX_2026-10-09.md','consulting - claude/README.md')
$files=@(& git -c core.quotepath=false ls-files --others --exclude-standard|Where-Object {$_ -notin $exclude -and $_ -match '^(ChatGPT/model_update_review_20261009/tools/|ChatGPT/world_model/)' -and [IO.Path]::GetExtension($_) -in @('.py','.ps1','.json','.jsonl','.log')})
$files+=@('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md','RUN_CONTROL.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md')|ForEach-Object {'ChatGPT/world_model/'+$_}
$priorRefs=[Collections.Generic.HashSet[string]]::new();foreach($r in References $prior){[void]$priorRefs.Add($r.path+'|'+$r.sha256)}
$checked=0
foreach($rel in $files){
    $path=Join-Path $taskRoot $rel
    if($rel.EndsWith('.ps1')){$tokens=$null;$errors=$null;[void][Management.Automation.Language.Parser]::ParseFile($path,[ref]$tokens,[ref]$errors);if($errors.Count){throw 'PowerShell syntax failure'}}
    if(!$rel.EndsWith('.json')){continue}
    foreach($r in References (Read-Json $rel)){
        if($priorRefs.Contains($r.path+'|'+$r.sha256)){continue}
        $target=if([IO.Path]::IsPathRooted($r.path)){$r.path}else{Join-Path $taskRoot $r.path}
        if(!(Test-Path -LiteralPath $target)){$target=Join-Path (Split-Path $path) $r.path}
        $id=Identity $target
        if($id.sha256 -ne $r.sha256 -or ($null -ne $r.bytes -and $id.bytes -ne $r.bytes)){throw "Reference mismatch: $rel -> $($r.path)"};$checked++
    }
}
$dest=$prefix+'carrand_fjord_source_delivery_v1.json';$files=@($files+$dest|Sort-Object -Unique)
$out=[ordered]@{passed=$true;contract=(Ref 'ChatGPT/world_model/profiles/carrand_system_contract_v70.json');preservation=(Ref ($prefix+'carrand_data_preservation_v19.json'));successful_jobs=$rows;preserved_native_incident=$milestone.runtime_incident;runtime_probe=$milestone.runtime_probe;independent_checks=$independent;runtime_checks=6;prior_assets_unchanged=$old.assets.Count;current_assets_reverified=$now.assets.Count;existing_contract_fields_unchanged=$unchanged;bound_references_checked=$checked;files_to_stage=$files;unrelated_files_preserved=$exclude;independent_backup_verified=$false;scope='Complete initial fjord source fields and whole-component summit rule only. Approved geography preserved. Other upland/source assembly, actual driver growth/fitting, final carve and hydraulics remain. Native crash cause remains unresolved; explicit bounded continuation passed.'}
$path=Join-Path $taskRoot $dest;if(Test-Path -LiteralPath $path){throw 'Fresh receipt required'}
[IO.File]::WriteAllText($path,($out|ConvertTo-Json -Depth 30),[Text.UTF8Encoding]::new($false))
@{passed=$true;jobs=$rows.Count;prior_unchanged=$old.assets.Count;current_assets=$now.assets.Count;references=$checked;unchanged_contract_fields=$unchanged;files=$files.Count}|ConvertTo-Json
