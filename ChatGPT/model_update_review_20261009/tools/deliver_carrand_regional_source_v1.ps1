$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
$cache=@{}
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json}
function Identity($p){$p=[IO.Path]::GetFullPath($p);if(!$cache.ContainsKey($p)){$cache[$p]=@{sha256=(Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $p).Length}};$cache[$p]}
function Ref($p){$id=Identity (Join-Path $taskRoot $p);@{path=$p;sha256=$id.sha256;bytes=$id.bytes}}
function References($value){
    if($value -is [array]){foreach($child in $value){References $child};return}
    if($value -is [pscustomobject]){if($value.path -is [string] -and $value.sha256 -is [string]){$value};foreach($p in $value.PSObject.Properties){References $p.Value}}
}
$prefix='ChatGPT/world_model/evidence/'
$contract=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v72.json';$prior=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v71.json'
$milestone=$contract.lone_contact_source_preparation.complete_regional_source_fields
if($contract.solve_ready -or $null -ne $contract.pending_visual_decision -or $milestone.driver_ready -or $milestone.terrain_adopted -or $milestone.island_numeric_fields_complete -or $milestone.full_source_assembler_complete -or !$milestone.complete_regional_numeric_fields -or !$milestone.complete_regional_lone_targets -or $milestone.initial_eligible_cells -ne 1903615){throw 'Contract standing mismatch'}
$policy=(Read-Json 'ChatGPT/world_model/profiles/bounded_host_policy_v1.json').limits
$rows=@();$peak=0L
foreach($r in $milestone.receipts){
    $job=Read-Json $r.path
    if(!$job.passed -or $job.accounting.active_processes -ne 0 -or $job.exit_code -ne 0 -or $null -ne $job.reason -or $job.changed.Count -ne 0){throw 'Job outcome mismatch'}
    foreach($p in $policy.PSObject.Properties){if($job.limits.($p.Name) -ne $p.Value){throw 'Limits changed'}}
    foreach($s in $job.identities){if((Identity (Join-Path $taskRoot $s.path)).sha256 -ne $s.sha256){throw 'Job source changed'}}
    $peak=[Math]::Max([long]$peak,[long]$job.accounting.reported_peak_job_memory_bytes);$rows+=@{receipt=(Ref $r.path);seconds=$job.seconds;active=0}
}
if($rows.Count -ne 25 -or $peak/1MB -ne $milestone.maximum_successful_reported_peak_memory_mib){throw 'Execution totals mismatch'}
$old=Read-Json ($prefix+'carrand_data_preservation_v20.json');$now=Read-Json ($prefix+'carrand_data_preservation_v21.json')
if(!$now.passed -or $now.summary.matching_existing_binding -ne $now.assets.Count -or $old.assets.Count -ne 588 -or $now.assets.Count -ne 601){throw 'Preservation incomplete'}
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
if($independent -ne 179 -or $independent -ne $milestone.independent_check_total){throw 'Independent check total changed'}
$support=Read-Json $milestone.evidence.support.path
if($support.cells -ne 1903615 -or $support.regions.Count -ne 8){throw 'Source eligibility mismatch'}
$stop=0;$overlap=0;$ties=0;$distance=0.0;$clearance=[double]::PositiveInfinity;$errors=@{}
foreach($i in 1..10){
    $b=Read-Json $milestone.evidence.('part_'+$i).path;$q=Read-Json $milestone.evidence.('part_'+$i+'_verification').path
    if($b.slice[0] -ne $stop -or $b.slice[1]-$b.slice[0] -ne $b.cells -or $b.slice[1] -ne $q.slice[1] -or $b.slice[0] -ne $q.slice[0]){throw 'Source coverage mismatch'}
    $stop=$b.slice[1];$overlap+=$b.overlapping_lone_upland_cells;$ties+=$b.nearest_lone_context.ambiguous_cells
    $distance=[Math]::Max([double]$distance,[double]$q.maximum_nearest_lone_distance_pixels);$clearance=[Math]::Min([double]$clearance,[double]$q.minimum_context_clearance_pixels)
    if($b.constants.acc_crit_km2 -ne 12 -or $b.constants.d_mult -ne 1 -or $b.constants.upl_type -ne 2 -or $b.constants.source_protect -or $b.aliases.ceiling -ne 'upl_peak'){throw 'Source constant mismatch'}
    foreach($p in $q.maximum_absolute_errors.PSObject.Properties){$tol=$q.tolerances.($p.Name);if($null -eq $tol){$tol=0.0};if($p.Value -gt $tol){throw 'Numerical field mismatch'};$errors[$p.Name]=[Math]::Max([double]$errors[$p.Name],[double]$p.Value)}
    foreach($witness in $b.prior_witnesses){foreach($p in $witness.errors.PSObject.Properties){if($p.Value -ne 0){throw 'Prior source witness changed'}}}
}
if($stop -ne 1903615 -or $overlap -ne $milestone.overlapping_lone_upland_cells -or $ties -ne $milestone.ambiguous_nearest_lone_cells -or $distance -ne $milestone.maximum_nearest_lone_distance_pixels -or $clearance -ne $milestone.minimum_independent_context_clearance_pixels -or $clearance -le 0){throw 'Complete source geometry mismatch'}
foreach($key in $errors.Keys){if($errors[$key] -ne $milestone.field_maximum_absolute_errors.$key){throw 'Summary error mismatch'}}
if($errors.u_shape -ne 7.450580596923828e-9){throw 'Known source-shape rounding discrepancy not recorded'}
$targets=Read-Json $milestone.evidence.lone_targets.path
if($targets.components -ne 252 -or $targets.contact_components -ne 81 -or $targets.raised_components.Count -ne 1 -or $targets.raised_components[0] -ne 148 -or $targets.raised_cells -ne 30){throw 'Mountain target mismatch'}
$probe=Read-Json ($prefix+'carrand_runtime_probe_v4.work/worker.json')
if(!$probe.passed -or @($probe.checks.PSObject.Properties).Count -ne 7 -or @($probe.checks.PSObject.Properties|Where-Object {!$_.Value}).Count){throw 'Runtime diagnostic mismatch'}
$recovered=@('carrand_regional_lone_targets_v1','carrand_regional_lone_targets_verified_v1')
foreach($i in 6..10){$recovered+='carrand_regional_numeric_verified_'+$i+'_v2'}
foreach($name in $recovered){$p=Read-Json ($prefix+$name+'.work/import_policy.json');if(!$p.passed -or !$p.heavy_imports_inside_owned_worker -or $p.parent_imported_numerical_modules -or !$p.bytecode_writes_disabled -or $p.cache_prefix_created -or (Test-Path -LiteralPath $p.pycache_prefix)){throw 'Import isolation mismatch'}}
if((Test-Path -LiteralPath (Join-Path $taskRoot ($prefix+'carrand_regional_numeric_verified_6_v1.json'))) -or (Test-Path -LiteralPath (Join-Path $taskRoot ($prefix+'carrand_regional_numeric_verified_6_v1.work')))){throw 'Parent fault wrongly represented as worker receipt'}
$failed=Read-Json $milestone.failed_packing_attempt.path;if($failed.passed){throw 'Packing failure lost'}
$exclude=@('ChatGPT/project_repository_20261009/TERRAIN_WORLDBUILDING_SOURCE_INDEX_2026-10-09.md','consulting - claude/README.md')
$files=@(& git -c core.quotepath=false ls-files --others --exclude-standard|Where-Object {$_ -notin $exclude -and $_ -match '^(ChatGPT/model_update_review_20261009/tools/|ChatGPT/world_model/)' -and [IO.Path]::GetExtension($_) -in @('.py','.ps1','.json','.jsonl','.log')})
$files+=@('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md','RUN_CONTROL.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md')|ForEach-Object {'ChatGPT/world_model/'+$_}
$priorRefs=[Collections.Generic.HashSet[string]]::new();foreach($r in References $prior){[void]$priorRefs.Add($r.path+'|'+$r.sha256)}
$checked=0
foreach($rel in $files){
    $path=Join-Path $taskRoot $rel
    if($rel.EndsWith('.ps1')){$tokens=$null;$parseErrors=$null;[void][Management.Automation.Language.Parser]::ParseFile($path,[ref]$tokens,[ref]$parseErrors);if($parseErrors.Count){throw 'PowerShell syntax failure'}}
    if(!$rel.EndsWith('.json')){continue}
    foreach($r in References (Read-Json $rel)){
        if($priorRefs.Contains($r.path+'|'+$r.sha256)){continue}
        $target=if([IO.Path]::IsPathRooted($r.path)){$r.path}else{Join-Path $taskRoot $r.path}
        if(!(Test-Path -LiteralPath $target)){$target=Join-Path (Split-Path $path) $r.path}
        $id=Identity $target
        if($id.sha256 -ne $r.sha256 -or ($null -ne $r.bytes -and $id.bytes -ne $r.bytes)){throw "Reference mismatch: $rel -> $($r.path)"};$checked++
    }
}
$dest=$prefix+'carrand_regional_source_delivery_v1.json';$files=@($files+$dest|Sort-Object -Unique)
$out=[ordered]@{passed=$true;contract=(Ref 'ChatGPT/world_model/profiles/carrand_system_contract_v72.json');preservation=(Ref ($prefix+'carrand_data_preservation_v21.json'));successful_jobs=$rows;independent_checks=$independent;runtime_diagnostic_checks=7;runtime_faults_this_milestone=1;normal_failed_jobs=1;field_maximum_absolute_errors=$errors;prior_assets_unchanged=$old.assets.Count;current_assets_reverified=$now.assets.Count;existing_contract_fields_unchanged=$unchanged;bound_references_checked=$checked;files_to_stage=$files;unrelated_files_preserved=$exclude;independent_backup_verified=$false;scope='Complete regional source fields and regional whole-mountain targets only; approved geography and prior arrays preserved. Tiny source-shape rounding difference passes its original tolerance. Island fields, source assembly, actual driver growth/fitting, carving and hydraulics remain.'}
$path=Join-Path $taskRoot $dest;if(Test-Path -LiteralPath $path){throw 'Fresh receipt required'}
[IO.File]::WriteAllText($path,($out|ConvertTo-Json -Depth 30),[Text.UTF8Encoding]::new($false))
@{passed=$true;jobs=$rows.Count;prior_unchanged=$old.assets.Count;current_assets=$now.assets.Count;references=$checked;unchanged_contract_fields=$unchanged;files=$files.Count}|ConvertTo-Json
