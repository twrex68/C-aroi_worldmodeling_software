$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
$cache=@{}
function Read-Json([string]$Relative) { [IO.File]::ReadAllText((Join-Path $taskRoot $Relative),[Text.Encoding]::UTF8)|ConvertFrom-Json }
function Identity([string]$Path) {
    $resolved=[IO.Path]::GetFullPath($Path)
    if(!$cache.ContainsKey($resolved)) {$cache[$resolved]=@{sha256=(Get-FileHash -LiteralPath $resolved -Algorithm SHA256).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $resolved).Length}}
    $cache[$resolved]
}
function Reference([string]$Relative) {$id=Identity (Join-Path $taskRoot $Relative);@{path=$Relative;sha256=$id.sha256;bytes=$id.bytes}}
function References($Value) {
    if($Value -is [array]) {foreach($child in $Value){References $child};return}
    if($Value -is [pscustomobject]) {
        if($Value.path -is [string] -and $Value.sha256 -is [string]) {$Value}
        foreach($p in $Value.PSObject.Properties){References $p.Value}
    }
}
$prefix='ChatGPT/world_model/evidence/'
$jobs=@('carrand_global_holes_v1','carrand_island_recipes_v1','carrand_global_upland_groups_v1','carrand_hole_island_support_verified_v1','carrand_global_upland_groups_verified_v1','carrand_global_pass_donors_v1','carrand_global_growth_support_v4','carrand_global_pass_donors_verified_v1','carrand_full_fit_support_v1','carrand_full_fit_support_verified_v1')
$policy=(Read-Json 'ChatGPT/world_model/profiles/bounded_host_policy_v1.json').limits
$rows=@()
foreach($name in $jobs) {
    $rel=$prefix+$name+'.json';$job=Read-Json $rel
    if(!$job.passed -or $job.accounting.active_processes -ne 0 -or $null -ne $job.reason -or $job.changed.Count -ne 0 -or $job.exit_code -ne 0) {throw "Unexpected job outcome: $name"}
    foreach($p in $policy.PSObject.Properties) {if($job.limits.($p.Name) -ne $p.Value){throw "Policy changed: $name"}}
    foreach($r in $job.identities) {if((Identity (Join-Path $taskRoot $r.path)).sha256 -ne $r.sha256){throw "Changed job source: $($r.path)"}}
    $rows+=@{name=$name;passed=$job.passed;exit_code=$job.exit_code;seconds=$job.seconds;receipt=(Reference $rel)}
}
$old=Read-Json ($prefix+'carrand_data_preservation_v13.json');$now=Read-Json ($prefix+'carrand_data_preservation_v14.json')
if(!$now.passed -or $now.failures.Count -ne 0 -or $now.summary.matching_existing_binding -ne $now.assets.Count){throw 'Preservation incomplete'}
$assets=@{};foreach($r in $now.assets){$assets[$r.path]=$r}
foreach($r in $old.assets){$n=$assets[$r.path];if($null -eq $n -or $n.sha256 -ne $r.sha256 -or $n.bytes -ne $r.bytes){throw "Prior asset changed: $($r.path)"}}
foreach($r in @($now.assets)+@($now.original_inputs)){$id=Identity (Join-Path $taskRoot $r.path);if($id.sha256 -ne $r.sha256 -or $id.bytes -ne $r.bytes){throw "Current asset changed: $($r.path)"}}
$contract=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v65.json'
$prior=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v64.json'
if($contract.solve_ready -or $null -ne $contract.pending_visual_decision -or $contract.lone_contact_source_preparation.current_source_complete -or $contract.lone_contact_source_preparation.current_summit_clearance_proven){throw 'Contract overclaims completion'}
$permitted=@('supersedes','status','data_retention','next_work','lone_contact_source_preparation')
$unchanged=0
foreach($p in $prior.PSObject.Properties){
    if($p.Name -in $permitted){continue}
    if(($p.Value|ConvertTo-Json -Depth 100 -Compress) -cne ($contract.($p.Name)|ConvertTo-Json -Depth 100 -Compress)){throw "Unexpected contract change: $($p.Name)"}
    $unchanged++
}
foreach($p in $prior.lone_contact_source_preparation.PSObject.Properties){
    if(($p.Value|ConvertTo-Json -Depth 100 -Compress) -cne ($contract.lone_contact_source_preparation.($p.Name)|ConvertTo-Json -Depth 100 -Compress)){throw "Changed prior source contract: $($p.Name)"}
    $unchanged++
}
$fresh=$contract.lone_contact_source_preparation.current_contact_source_carry
if(!$fresh.current_datum_carry_complete_for_saved_cores -or !$fresh.source_lake_ids_migrated_for_saved_cores -or $fresh.driver_ready -or $fresh.terrain_adopted -or $fresh.verification_checks -ne 75 -or $fresh.full_driver_pass_profile_proven -or $fresh.whole_system_source_carry_complete -or $fresh.production_lake_id_consumers_migrated -or $fresh.whole_driver_groups_closed -or $fresh.whole_upland_fit_groups_closed){throw 'Current source carry standing mismatch'}
$global=$contract.lone_contact_source_preparation.global_driver_support
if($global.verification_checks -ne 12 -or !$global.all_eight_rough_regions_have_complete_membership -or !$global.contact_mountains_share_refined_initial_upper_group -or $global.exact_prepared_driver_group -or $global.driver_absorbed_pass_pockets_covered -or $global.whole_fit_groups_proven -or $global.expanded_source_fields_complete -or $global.driver_ready -or $global.terrain_adopted){throw 'Global support standing mismatch'}
$refinement=$contract.lone_contact_source_preparation.prepared_support_refinement
if($refinement.independent_checks -ne 38 -or $refinement.transform_bound_replay_checks -ne 13 -or !$refinement.positive_prepass_upland_membership_proven -or !$refinement.held_pass_effect_excluded_for_northern_group -or $refinement.actual_u_shape_domain_closed -or $refinement.numeric_island_recipes_complete -or $refinement.whole_fitting_groups_closed -or $refinement.expanded_source_fields_complete -or $refinement.driver_ready -or $refinement.terrain_adopted){throw 'Refined eligibility standing mismatch'}
foreach($pair in @(@('pass_verification',15),@('upland_verification',11),@('topology_verification',12),@('transform_bound_replay',13))){
    $record=Read-Json $refinement.evidence.($pair[0]).path
    if(!$record.passed -or @($record.checks.PSObject.Properties).Count -ne $pair[1] -or @($record.checks.PSObject.Properties|Where-Object {!$_.Value}).Count){throw 'Independent verification mismatch'}
}
$exclude=@('ChatGPT/project_repository_20261009/TERRAIN_WORLDBUILDING_SOURCE_INDEX_2026-10-09.md','consulting - claude/README.md')
$support=$contract.lone_contact_source_preparation.full_source_group_support
if($support.independent_checks -ne 44 -or $support.support_survey_checks -ne 9 -or !$support.source_15km_spread_identity_dependency_closed -or $support.actual_u_shape_domain_closed -or $support.numeric_island_recipes_complete -or $support.actual_prepared_fitting_domain_closed -or $support.all_driver_postfit_dependencies_closed -or $support.expanded_source_fields_complete -or $support.driver_ready -or $support.terrain_adopted){throw 'New source-support standing mismatch'}
if($support.complete_source_group_cells -ne 5069775 -or $support.source_spread_dependency_groups.Count -ne 51 -or $support.direct_fitting_groups.Count -ne 28 -or $support.source_pass_donor_cells -ne 10029){throw 'New support measurement mismatch'}
foreach($pair in @(@('hole_island_verification',16),@('prepass_verification',10),@('donor_verification',12),@('fit_verification',6),@('fit_support',9))){
    $record=Read-Json $support.evidence.($pair[0]).path
    if(!$record.passed -or @($record.checks.PSObject.Properties).Count -ne $pair[1] -or @($record.checks.PSObject.Properties|Where-Object {!$_.Value}).Count){throw 'New independent verification mismatch'}
}
$files=@(& git -c core.quotepath=false ls-files --others --exclude-standard|Where-Object {
    $_ -notin $exclude -and $_ -match '^(ChatGPT/model_update_review_20261009/tools/|ChatGPT/world_model/)' -and [IO.Path]::GetExtension($_) -in @('.py','.ps1','.json')
})
$files+=@('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md','RUN_CONTROL.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md')|ForEach-Object {'ChatGPT/world_model/'+$_}
$priorRefs=[Collections.Generic.HashSet[string]]::new()
foreach($r in References $prior){[void]$priorRefs.Add($r.path+'|'+$r.sha256)}
$checked=0
foreach($rel in $files) {
    $path=Join-Path $taskRoot $rel
    if($rel.EndsWith('.ps1')){
        $tokens=$null;$errors=$null;[void][Management.Automation.Language.Parser]::ParseFile($path,[ref]$tokens,[ref]$errors)
        if($errors.Count -ne 0){throw "PowerShell syntax failure: $rel"}
    }
    if(!$rel.EndsWith('.json')){continue}
    foreach($r in References (Read-Json $rel)){
        if($priorRefs.Contains($r.path+'|'+$r.sha256)){continue}
        $target=if([IO.Path]::IsPathRooted($r.path)){$r.path}else{Join-Path $taskRoot $r.path}
        if(!(Test-Path -LiteralPath $target)){$target=Join-Path (Split-Path $path) $r.path}
        $id=Identity $target
        if($id.sha256 -ne $r.sha256 -or ($null -ne $r.bytes -and $id.bytes -ne $r.bytes)){throw "Reference mismatch: $rel -> $($r.path)"}
        $checked++
    }
}
$out=$prefix+'carrand_full_fit_support_delivery_v1.json';$files=@($files+$out|Sort-Object -Unique)
$result=[ordered]@{schema='carrand-full-fit-support-delivery-v1';passed=$true;contract=(Reference 'ChatGPT/world_model/profiles/carrand_system_contract_v65.json');preservation=(Reference ($prefix+'carrand_data_preservation_v14.json'));jobs=$rows;prior_assets_unchanged=$old.assets.Count;current_assets_reverified=$now.assets.Count;existing_contract_fields_unchanged=$unchanged;bound_references_checked=$checked;staged_files=$files;unrelated_files_preserved=$exclude;independent_backup_verified=$false;scope='Exact holes, island recipes, native group ownership and all source-pass donors verified by 44 independent checks. Initial support and the finite 15 km source-group dependency closure are retained. Actual numeric source fields, prepared driver domain, growth and carving remain; author decisions unchanged.'}
$stream=[IO.File]::Open((Join-Path $taskRoot $out),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
$writer=[IO.StreamWriter]::new($stream,[Text.UTF8Encoding]::new($false))
try{$writer.Write(($result|ConvertTo-Json -Depth 30));$writer.Write("`n")}finally{$writer.Dispose()}
& git add -- $files
if($LASTEXITCODE -ne 0){throw 'Git staging failed'}
@{passed=$true;jobs=$jobs.Count;prior_unchanged=$old.assets.Count;current_assets=$now.assets.Count;references=$checked;unchanged_contract_fields=$unchanged;staged=$files.Count}|ConvertTo-Json
