$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$cache=@{}
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json}
function Identity($p){$p=[IO.Path]::GetFullPath($p);if(!$cache.ContainsKey($p)){$cache[$p]=@{sha256=(Get-FileHash -LiteralPath $p).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $p).Length}};$cache[$p]}
function Ref($p){$id=Identity (Join-Path $taskRoot $p);@{path=$p;sha256=$id.sha256;bytes=$id.bytes}}
function References($v){if($v -is [array]){foreach($x in $v){References $x};return};if($v -is [pscustomobject]){if($v.path -is [string] -and $v.sha256 -is [string]){$v};foreach($p in $v.PSObject.Properties){References $p.Value}}}
$prefix='ChatGPT/world_model/evidence/';$contract=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v73.json';$prior=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v72.json';$m=$contract.lone_contact_source_preparation.complete_island_source_fields
if($contract.solve_ready -or $null -ne $contract.pending_visual_decision -or $m.driver_ready -or $m.terrain_adopted -or $m.full_source_assembler_complete -or !$m.complete_legacy_and_contract_numeric_passes){throw 'Standing mismatch'}
$policy=(Read-Json 'ChatGPT/world_model/profiles/bounded_host_policy_v1.json').limits;$jobs=@();$peak=0L
foreach($r in $m.receipts){
    $job=Read-Json $r.path
    if(!$job.passed -or $job.exit_code -ne 0 -or $null -ne $job.reason -or $job.accounting.active_processes -ne 0 -or $job.changed.Count){throw 'Job outcome mismatch'}
    foreach($p in $policy.PSObject.Properties){if($job.limits.($p.Name) -ne $p.Value){throw 'Limits changed'}}
    foreach($s in $job.identities){if((Identity (Join-Path $taskRoot $s.path)).sha256 -ne $s.sha256){throw 'Source changed'}}
    $peak=[Math]::Max([long]$peak,[long]$job.accounting.reported_peak_job_memory_bytes)
    $ip=Read-Json ($r.path.Replace('.json','.work/import_policy.json'))
    if(!$ip.passed -or !$ip.heavy_imports_inside_owned_worker -or $ip.parent_imported_numerical_modules -or !$ip.bytecode_writes_disabled -or $ip.cache_prefix_created -or (Test-Path -LiteralPath $ip.pycache_prefix)){throw 'Import isolation mismatch'}
    $jobs+=@{receipt=(Ref $r.path);seconds=$job.seconds;peak_bytes=$job.accounting.reported_peak_job_memory_bytes}
}
if($jobs.Count -ne 12 -or $peak/1MB -ne $m.maximum_successful_reported_peak_memory_mib){throw 'Job totals mismatch'}
$old=Read-Json ($prefix+'carrand_data_preservation_v21.json');$now=Read-Json ($prefix+'carrand_data_preservation_v22.json')
if(!$now.passed -or $old.assets.Count -ne 601 -or $now.assets.Count -ne 607 -or $now.summary.matching_existing_binding -ne 607){throw 'Preservation incomplete'}
$assets=@{};foreach($r in $now.assets){$assets[$r.path]=$r}
foreach($r in $old.assets){$n=$assets[$r.path];if($null -eq $n -or $n.sha256 -ne $r.sha256 -or $n.bytes -ne $r.bytes){throw 'Prior asset changed'}}
foreach($r in @($now.assets)+@($now.original_inputs)){$id=Identity (Join-Path $taskRoot $r.path);if($id.sha256 -ne $r.sha256 -or $id.bytes -ne $r.bytes){throw 'Asset identity mismatch'}}
$unchanged=0
foreach($p in $prior.PSObject.Properties){if($p.Name -in @('supersedes','status','data_retention','next_work','lone_contact_source_preparation')){continue};if(($p.Value|ConvertTo-Json -Depth 100 -Compress) -cne ($contract.($p.Name)|ConvertTo-Json -Depth 100 -Compress)){throw 'Prior contract changed'};$unchanged++}
foreach($p in $prior.lone_contact_source_preparation.PSObject.Properties){if(($p.Value|ConvertTo-Json -Depth 100 -Compress) -cne ($contract.lone_contact_source_preparation.($p.Name)|ConvertTo-Json -Depth 100 -Compress)){throw 'Prior source evidence changed'};$unchanged++}
$checks=0
foreach($p in $m.evidence.PSObject.Properties){$r=Read-Json $p.Value.path;if(!$r.passed -or @($r.checks.PSObject.Properties|Where-Object {!$_.Value}).Count){throw 'Control failed'};if($p.Name -match 'verification'){$checks+=@($r.checks.PSObject.Properties).Count;foreach($e in $r.maximum_absolute_errors.PSObject.Properties){if($e.Value -ne 0){throw 'Numerical mismatch'}}}}
if($checks -ne 80 -or $checks -ne $m.independent_check_total){throw 'Check total mismatch'}
$support=Read-Json $m.evidence.support.path;$legacy=Read-Json $m.evidence.legacy.path
if($support.cells -ne 1583813 -or $support.contract_bodies.Count -ne 124 -or $support.legacy_components.Count -ne 45 -or $legacy.cells -ne 194270 -or ($legacy.unchanged_source_fields -join ',') -ne 'upl_mean,source_protect'){throw 'Support/legacy mismatch'}
$seen=[Collections.Generic.HashSet[int]]::new();$cells=0;$built=0;$skipped=0
foreach($i in 1..4){
    $r=Read-Json $m.evidence.('part_'+$i).path;$v=Read-Json $m.evidence.('part_'+$i+'_verification').path
    if($r.cells -ne $v.cells -or ($r.bodies -join ',') -ne ($v.bodies -join ',')){throw 'Part coverage mismatch'}
    foreach($b in $r.bodies){if(!$seen.Add([int]$b)){throw 'Repeated body'}}
    $cells+=$r.cells;$built+=$r.islands.Count;$skipped+=$r.skipped.Count
    if($r.constants.family -ne 1 -or $r.constants.upl_type -ne 3 -or $r.aliases.ceiling -ne 'upl_peak'){throw 'Plateau constants mismatch'}
}
if($seen.Count -ne 124 -or $cells -ne 663130 -or $built -ne 65 -or $skipped -ne 59){throw 'Whole plateau totals mismatch'}
foreach($b in $support.contract_bodies){if(!$seen.Contains([int]$b.label)){throw 'Body omitted'}}
$exclude=@('ChatGPT/project_repository_20261009/TERRAIN_WORLDBUILDING_SOURCE_INDEX_2026-10-09.md','consulting - claude/README.md')
$files=@(& git -c core.quotepath=false ls-files --others --exclude-standard|Where-Object {$_ -notin $exclude -and $_ -match '^(ChatGPT/model_update_review_20261009/tools/|ChatGPT/world_model/)' -and [IO.Path]::GetExtension($_) -in @('.py','.ps1','.json','.jsonl','.log')})
$files+=@('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md','RUN_CONTROL.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md')|ForEach-Object {'ChatGPT/world_model/'+$_}
$priorRefs=[Collections.Generic.HashSet[string]]::new();foreach($r in References $prior){[void]$priorRefs.Add($r.path+'|'+$r.sha256)};$checked=0
foreach($rel in $files){
    $p=Join-Path $taskRoot $rel
    if($rel.EndsWith('.ps1')){$tokens=$null;$errors=$null;[void][Management.Automation.Language.Parser]::ParseFile($p,[ref]$tokens,[ref]$errors);if($errors.Count){throw 'PowerShell syntax error'}}
    if(!$rel.EndsWith('.json')){continue}
    foreach($r in References (Read-Json $rel)){
        if($priorRefs.Contains($r.path+'|'+$r.sha256)){continue}
        $target=if([IO.Path]::IsPathRooted($r.path)){$r.path}else{Join-Path $taskRoot $r.path};if(!(Test-Path -LiteralPath $target)){$target=Join-Path (Split-Path $p) $r.path}
        $id=Identity $target;if($id.sha256 -ne $r.sha256 -or ($null -ne $r.bytes -and $id.bytes -ne $r.bytes)){throw "Binding mismatch $rel -> $($r.path)"};$checked++
    }
}
$dest=$prefix+'carrand_island_source_delivery_v1.json';$files=@($files+$dest|Sort-Object -Unique)
$result=[ordered]@{passed=$true;contract=(Ref 'ChatGPT/world_model/profiles/carrand_system_contract_v73.json');preservation=(Ref ($prefix+'carrand_data_preservation_v22.json'));successful_jobs=$jobs;independent_checks=$checks;runtime_faults_this_milestone=0;failed_bounded_jobs=0;prior_assets_unchanged=601;current_assets_reverified=607;existing_contract_fields_unchanged=$unchanged;bound_references_checked=$checked;files_to_stage=$files;unrelated_files_preserved=$exclude;independent_backup_verified=$false;scope='Complete original island numeric passes and all selected complete bodies. All measured field differences zero. Final source assembly/pass inheritance/blending/base rise/current carry, driver preparation, growth/fitting/carving and hydrology remain.'}
$path=Join-Path $taskRoot $dest;if(Test-Path -LiteralPath $path){throw 'Fresh delivery required'};[IO.File]::WriteAllText($path,($result|ConvertTo-Json -Depth 30),[Text.UTF8Encoding]::new($false))
@{passed=$true;jobs=$jobs.Count;checks=$checks;assets=607;references=$checked;unchanged_contract_fields=$unchanged;files=$files.Count}|ConvertTo-Json
