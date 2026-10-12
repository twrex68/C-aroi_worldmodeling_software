$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$cache=@{}
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json}
function Identity($p){$p=[IO.Path]::GetFullPath($p);if(!$cache.ContainsKey($p)){$cache[$p]=@{sha256=(Get-FileHash -LiteralPath $p).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $p).Length}};$cache[$p]}
function Ref($p){$i=Identity (Join-Path $taskRoot $p);@{path=$p;sha256=$i.sha256;bytes=$i.bytes}}
function References($v){if($v -is [array]){foreach($x in $v){References $x};return};if($v -is [pscustomobject]){if($v.path -is [string] -and $v.sha256 -is [string]){$v};foreach($p in $v.PSObject.Properties){References $p.Value}}}
$e='ChatGPT/world_model/evidence/';$p='ChatGPT/world_model/profiles/';$contract=Read-Json ($p+'carrand_system_contract_v75.json');$prior=Read-Json ($p+'carrand_system_contract_v74.json');$m=$contract.lone_contact_source_preparation.registered_current_source
if($contract.solve_ready -or $null -ne $contract.pending_visual_decision -or $m.terrain_adopted -or $m.full_driver_prepared -or !$m.complete_northern_movable_source_serialized){throw 'Standing mismatch'}
$policy=(Read-Json ($p+'bounded_host_policy_v1.json')).limits;$jobs=@();$peak=0L
foreach($r in $m.receipts){
    $job=Read-Json $r.path
    if(!$job.passed -or $job.exit_code -ne 0 -or $job.reason -or $job.accounting.active_processes -ne 0 -or $job.changed.Count){throw 'Job outcome mismatch'}
    foreach($v in $policy.PSObject.Properties){if($job.limits.($v.Name) -ne $v.Value){throw 'Limits changed'}}
    foreach($s in $job.identities){if((Identity (Join-Path $taskRoot $s.path)).sha256 -ne $s.sha256){throw 'Source changed'}}
    $peak=[Math]::Max([long]$peak,[long]$job.accounting.reported_peak_job_memory_bytes)
    $ip=Read-Json ($r.path.Replace('.json','.work/import_policy.json'))
    if(!$ip.passed -or !$ip.heavy_imports_inside_owned_worker -or $ip.parent_imported_numerical_modules -or !$ip.bytecode_writes_disabled -or $ip.cache_prefix_created -or (Test-Path -LiteralPath $ip.pycache_prefix)){throw 'Import isolation mismatch'}
    $jobs+=@{receipt=(Ref $r.path);seconds=$job.seconds;peak_bytes=$job.accounting.reported_peak_job_memory_bytes}
}
if($jobs.Count -ne 28 -or $peak/1MB -ne $m.maximum_successful_peak_memory_mib){throw 'Job totals mismatch'}
foreach($ref in $m.failed_receipts){$r=Read-Json $ref.path;if($r.passed -or $r.exit_code -ne 1 -or $r.accounting.active_processes -ne 0 -or $r.reason){throw 'Failure standing mismatch'}}
$old=Read-Json ($e+'carrand_data_preservation_v23.json');$now=Read-Json ($e+'carrand_data_preservation_v25.json')
if(!$now.passed -or $old.assets.Count -ne 618 -or $now.assets.Count -ne 719 -or $now.summary.matching_existing_binding -ne 719){throw 'Preservation incomplete'}
$assets=@{};foreach($r in $now.assets){$assets[$r.path]=$r}
foreach($r in $old.assets){$n=$assets[$r.path];if($null -eq $n -or $n.sha256 -ne $r.sha256 -or $n.bytes -ne $r.bytes){throw 'Prior asset changed'}}
foreach($r in @($now.assets)+@($now.original_inputs)){$i=Identity (Join-Path $taskRoot $r.path);if($i.sha256 -ne $r.sha256 -or $i.bytes -ne $r.bytes){throw 'Asset identity mismatch'}}
$partial=Read-Json $m.partial_source_preservation.path
if(!$partial.passed -or !$partial.bytes_identical -or $partial.failed_partial.sha256 -ne $partial.complete_part_counterpart.sha256){throw 'Partial source counterpart missing'}
$unchanged=0
foreach($v in $prior.PSObject.Properties){if($v.Name -in @('supersedes','status','data_retention','next_work','lone_contact_source_preparation')){continue};if(($v.Value|ConvertTo-Json -Depth 100 -Compress) -cne ($contract.($v.Name)|ConvertTo-Json -Depth 100 -Compress)){throw 'Prior contract changed'};$unchanged++}
foreach($v in $prior.lone_contact_source_preparation.PSObject.Properties){if(($v.Value|ConvertTo-Json -Depth 100 -Compress) -cne ($contract.lone_contact_source_preparation.($v.Name)|ConvertTo-Json -Depth 100 -Compress)){throw 'Prior source evidence changed'};$unchanged++}
$checks=0
foreach($v in $m.evidence.PSObject.Properties){$r=Read-Json $v.Value.path;if(!$r.passed -or @($r.checks.PSObject.Properties|Where-Object {!$_.Value}).Count){throw 'Evidence failed'};if($v.Name -match 'verification'){$checks+=@($r.checks.PSObject.Properties).Count}}
if($checks -ne 1125 -or $checks -ne $m.independent_check_total){throw 'Check total mismatch'}
$manifest=Read-Json $m.evidence.manifest_verification.path;$blend=Read-Json $m.evidence.blend_verification.path;$reader=Read-Json $m.evidence.reader_verification.path
if($manifest.complete_movable_source_cells -ne 2383909 -or $manifest.separate_fixed_water_cells -ne 4 -or $manifest.tiles.Count -ne 96 -or $manifest.parts.Count -ne 20 -or $manifest.full_driver_prepared -or $manifest.terrain_grown){throw 'Source coverage mismatch'}
if($blend.checked_cells -ne 6689018 -or $blend.differences -ne 0 -or $reader.differences -ne 0 -or $reader.pass_cells -ne 10029){throw 'Numerical comparison mismatch'}
$exclude=@('ChatGPT/project_repository_20261009/TERRAIN_WORLDBUILDING_SOURCE_INDEX_2026-10-09.md','consulting - claude/README.md')
$files=@(& git -c core.quotepath=false ls-files --others --exclude-standard|Where-Object {$_ -notin $exclude -and $_ -match '^(ChatGPT/model_update_review_20261009/tools/|ChatGPT/world_model/)' -and [IO.Path]::GetExtension($_) -in @('.py','.ps1','.json','.jsonl','.log')})
$files+=@('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md','RUN_CONTROL.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md')|ForEach-Object {'ChatGPT/world_model/'+$_}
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
$dest=$e+'carrand_registered_source_delivery_v1.json';$files=@($files+$dest|Sort-Object -Unique)
$result=[ordered]@{passed=$true;contract=(Ref ($p+'carrand_system_contract_v75.json'));preservation=(Ref ($e+'carrand_data_preservation_v25.json'));successful_jobs=$jobs;independent_checks=$checks;new_native_faults=0;ordinary_failed_bounded_jobs=2;prior_assets_unchanged=618;current_assets_reverified=719;existing_contract_fields_unchanged=$unchanged;bound_references_checked=$checked;files_to_stage=$files;unrelated_files_preserved=$exclude;independent_backup_verified=$false;scope='Complete northern movable source and four physical fixed-water source controls, full registered datum support and numerically identical cached-pass source readers. Full driver background/boundary/fitting support, growth/carving and hydrology remain.'}
$stream=[IO.File]::Open((Join-Path $taskRoot $dest),[IO.FileMode]::CreateNew);$writer=[IO.StreamWriter]::new($stream,[Text.UTF8Encoding]::new($false));try{$writer.Write(($result|ConvertTo-Json -Depth 100))}finally{$writer.Dispose()}
@{passed=$true;jobs=$jobs.Count;checks=$checks;assets=719;references=$checked;unchanged_contract_fields=$unchanged;files=$files.Count}|ConvertTo-Json
