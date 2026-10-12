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
$contract=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v68.json'
$prior=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v67.json'
$membership=$contract.lone_contact_source_preparation.initial_source_and_northern_growth_membership
if($contract.solve_ready -or $null -ne $contract.pending_visual_decision -or $membership.driver_ready -or $membership.terrain_adopted -or $membership.numeric_source_preparation_complete -or $membership.source_assembler_applied_fixed_water_exclusions -or !$membership.northern_growth_membership_closed -or $membership.northern_growth_cells -ne 2383909 -or $membership.independent_check_total -ne 24){throw 'Contract standing mismatch'}
$policy=(Read-Json 'ChatGPT/world_model/profiles/bounded_host_policy_v1.json').limits
$rows=@();$peak=0
foreach($r in $membership.receipts){
    $job=Read-Json $r.path
    if(!$job.passed -or $job.accounting.active_processes -ne 0 -or $job.exit_code -ne 0 -or $null -ne $job.reason -or $job.changed.Count -ne 0){throw 'Job outcome mismatch'}
    foreach($p in $policy.PSObject.Properties){if($job.limits.($p.Name) -ne $p.Value){throw 'Limits changed'}}
    foreach($s in $job.identities){if((Identity (Join-Path $taskRoot $s.path)).sha256 -ne $s.sha256){throw 'Job source changed'}}
    $peak=[Math]::Max($peak,$job.accounting.reported_peak_job_memory_bytes)
    $rows+=@{receipt=(Ref $r.path);seconds=$job.seconds;active=0}
}
if($rows.Count -ne 5 -or $peak/1MB -ne $membership.maximum_successful_reported_peak_memory_mib){throw 'Execution totals mismatch'}
$old=Read-Json ($prefix+'carrand_data_preservation_v16.json');$now=Read-Json ($prefix+'carrand_data_preservation_v17.json')
if(!$now.passed -or $now.summary.matching_existing_binding -ne $now.assets.Count -or $old.assets.Count -ne 552 -or $now.assets.Count -ne 557){throw 'Preservation incomplete'}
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
foreach($key in @($membership.evidence.PSObject.Properties.Name|Where-Object {$_ -match 'verification'})){
    $r=Read-Json $membership.evidence.$key.path
    if(!$r.passed -or @($r.checks.PSObject.Properties|Where-Object {!$_.Value}).Count){throw 'Independent check failed'}
    $independent+=@($r.checks.PSObject.Properties).Count
}
if($independent -ne 24){throw 'Independent check total changed'}
$initial=Read-Json $membership.evidence.initial_source.path
$north=Read-Json $membership.evidence.northern_membership.path
if($initial.initial_source_domain_cells -ne 10996319 -or $initial.zero_margin_overridden -ne 240 -or $initial.zero_margin_still_excluded -ne 14580 -or $initial.repaired_v1_class11_hole_cells -ne 8281){throw 'Source reconciliation mismatch'}
if($north.target_growth_cells -ne 2383909 -or $north.target_dilated_cells -ne 2535406 -or $north.fixed_controls.Count -ne 4){throw 'Northern group mismatch'}
if($membership.retained_failures.Count -ne 2){throw 'Failed evidence missing'}
foreach($r in $membership.retained_failures){
    $failure=Read-Json $r.path
    if($failure.passed -or $failure.accounting.active_processes -ne 0 -or $failure.exit_code -ne 1 -or $failure.changed.Count -ne 0){throw 'Failed job standing mismatch'}
    foreach($p in $policy.PSObject.Properties){if($failure.limits.($p.Name) -ne $p.Value){throw 'Failure limits changed'}}
    foreach($s in $failure.identities){if((Identity (Join-Path $taskRoot $s.path)).sha256 -ne $s.sha256){throw 'Failed job source changed'}}
}
$failure=Read-Json $membership.retained_failures[0].path
if($failure.result.error -notlike '*removed_exactly_unoverridden_zero_margins*'){throw 'Predicate failure not retained'}
$failure=Read-Json $membership.retained_failures[1].path
if($failure.result.error -notlike '*Unable to allocate*'){throw 'Allocation failure not retained'}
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
$dest=$prefix+'carrand_growth_membership_delivery_v1.json';$files=@($files+$dest|Sort-Object -Unique)
$out=[ordered]@{passed=$true;contract=(Ref 'ChatGPT/world_model/profiles/carrand_system_contract_v68.json');preservation=(Ref ($prefix+'carrand_data_preservation_v17.json'));successful_jobs=$rows;retained_failed_jobs=$membership.retained_failures;independent_checks=$independent;prior_assets_unchanged=$old.assets.Count;current_assets_reverified=$now.assets.Count;existing_contract_fields_unchanged=$unchanged;bound_references_checked=$checked;files_to_stage=$files;unrelated_files_preserved=$exclude;independent_backup_verified=$false;scope='Initial source and northern growth membership/control proof only; approved geography preserved. Complete numeric source and driver preparation, actual growth, fitting, final carve and hydraulics remain.'}
$path=Join-Path $taskRoot $dest;if(Test-Path -LiteralPath $path){throw 'Fresh receipt required'}
[IO.File]::WriteAllText($path,($out|ConvertTo-Json -Depth 30),[Text.UTF8Encoding]::new($false))
@{passed=$true;jobs=$rows.Count;prior_unchanged=$old.assets.Count;current_assets=$now.assets.Count;references=$checked;unchanged_contract_fields=$unchanged;files=$files.Count}|ConvertTo-Json
