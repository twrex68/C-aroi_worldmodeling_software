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
$contract=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v69.json'
$prior=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v68.json'
$milestone=$contract.lone_contact_source_preparation.complete_raw_lone_hill_prefix
if($contract.solve_ready -or $null -ne $contract.pending_visual_decision -or $milestone.driver_ready -or $milestone.terrain_adopted -or $milestone.expanded_upland_numeric_fields_complete -or $milestone.full_source_assembler_complete -or !$milestone.complete_raw_numeric_prefix -or $milestone.all_raw_cells -ne 1349448 -or $milestone.independent_check_total -ne 59){throw 'Contract standing mismatch'}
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
if($rows.Count -ne 13 -or $peak/1MB -ne $milestone.maximum_successful_reported_peak_memory_mib){throw 'Execution totals mismatch'}
if($milestone.retained_failures.Count -ne 1 -or $milestone.retained_invalid_profiles.Count -ne 4){throw 'Failed evidence missing'}
foreach($r in $milestone.retained_failures){
    $failure=Read-Json $r.path
    if($failure.passed -or $failure.accounting.active_processes -ne 0 -or $failure.exit_code -ne 1 -or $failure.changed.Count -ne 0 -or $failure.result.error -notlike '*NoneType*'){throw 'Failed job standing mismatch'}
    foreach($p in $policy.PSObject.Properties){if($failure.limits.($p.Name) -ne $p.Value){throw 'Failure limits changed'}}
    foreach($s in $failure.identities){if((Identity (Join-Path $taskRoot $s.path)).sha256 -ne $s.sha256){throw 'Failed job source changed'}}
}
foreach($r in $milestone.retained_invalid_profiles){if($null -ne (Read-Json $r.path)){throw 'Failed null profile altered'}}
$old=Read-Json ($prefix+'carrand_data_preservation_v17.json');$now=Read-Json ($prefix+'carrand_data_preservation_v18.json')
if(!$now.passed -or $now.summary.matching_existing_binding -ne $now.assets.Count -or $old.assets.Count -ne 557 -or $now.assets.Count -ne 566){throw 'Preservation incomplete'}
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
if($independent -ne 59){throw 'Independent check total changed'}
$raw=Read-Json $milestone.evidence.components.path;$fam=Read-Json $milestone.evidence.families.path;$numeric=Read-Json $milestone.evidence.fields_verification.path
if($raw.stamps.lone.components.n_components -ne 252 -or $raw.stamps.hill.components.n_components -ne 2223 -or $raw.stamps.lone.components.pixels -ne 862505 -or $raw.stamps.hill.components.pixels -ne 486943){throw 'Complete component totals mismatch'}
if($fam.cells -ne 1349448 -or $fam.near_range_cells -ne 448140 -or $fam.fallback_cells -ne 901308 -or $fam.ambiguous_cells -ne 139){throw 'Family totals mismatch'}
if($numeric.diagnostics.unprotected_starts_above_ceiling -ne 290 -or $numeric.diagnostics.unprotected_negative_ceiling -ne 2 -or $numeric.diagnostics.protected_cells -ne 2130){throw 'Source diagnostics mismatch'}
foreach($p in $numeric.maximum_absolute_errors.PSObject.Properties){if($p.Value -ne 0){throw 'Raw numeric field mismatch'}}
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
$dest=$prefix+'carrand_raw_stamps_delivery_v1.json';$files=@($files+$dest|Sort-Object -Unique)
$out=[ordered]@{passed=$true;contract=(Ref 'ChatGPT/world_model/profiles/carrand_system_contract_v69.json');preservation=(Ref ($prefix+'carrand_data_preservation_v18.json'));successful_jobs=$rows;retained_failed_jobs=$milestone.retained_failures;independent_checks=$independent;prior_assets_unchanged=$old.assets.Count;current_assets_reverified=$now.assets.Count;existing_contract_fields_unchanged=$unchanged;bound_references_checked=$checked;files_to_stage=$files;unrelated_files_preserved=$exclude;independent_backup_verified=$false;scope='Complete raw lone/hill source prefix only; approved geography preserved. Expanded regional/upland assembly, final source carry, numerical driver preparation, actual growth, whole fitting groups, final carve and hydraulics remain.'}
$path=Join-Path $taskRoot $dest;if(Test-Path -LiteralPath $path){throw 'Fresh receipt required'}
[IO.File]::WriteAllText($path,($out|ConvertTo-Json -Depth 30),[Text.UTF8Encoding]::new($false))
@{passed=$true;jobs=$rows.Count;prior_unchanged=$old.assets.Count;current_assets=$now.assets.Count;references=$checked;unchanged_contract_fields=$unchanged;files=$files.Count}|ConvertTo-Json
