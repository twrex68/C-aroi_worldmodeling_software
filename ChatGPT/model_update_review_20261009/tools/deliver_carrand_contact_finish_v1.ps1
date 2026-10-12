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
$jobs=@('carrand_contact_island_pass_context_v1','carrand_contact_island_pass_fields_v1','carrand_contact_source_cores_v1','carrand_contact_base_support_diagnosis_v1','carrand_contact_base_support_v1','carrand_contact_source_cores_v2','carrand_contact_start_ceiling_diagnosis_v1','carrand_contact_source_cores_v3','carrand_contact_source_finish_verified_v1','carrand_contact_source_finish_verified_v2')
$policy=(Read-Json 'ChatGPT/world_model/profiles/bounded_host_policy_v1.json').limits
$rows=@()
foreach($name in $jobs) {
    $rel=$prefix+$name+'.json';$job=Read-Json $rel
    $failed=$name -in @('carrand_contact_source_cores_v1','carrand_contact_source_cores_v2','carrand_contact_source_finish_verified_v1')
    if($job.passed -eq $failed -or $job.accounting.active_processes -ne 0 -or $null -ne $job.reason -or $job.changed.Count -ne 0) {throw "Unexpected job outcome: $name"}
    foreach($p in $policy.PSObject.Properties) {if($job.limits.($p.Name) -ne $p.Value){throw "Policy changed: $name"}}
    if($failed) {
        if($job.exit_code -ne 1){throw "Non-normal refusal: $name"}
        $pattern=switch($name){
            'carrand_contact_source_cores_v1' {'Expanded support insufficient'}
            'carrand_contact_source_cores_v2' {"contact_domain_1_source_peak_order': False"}
            'carrand_contact_source_finish_verified_v1' {'_ArrayMemoryError: Unable to allocate 4.52 MiB'}
        }
        if($job.result.error -notmatch [regex]::Escape($pattern)){throw "Unrecognized refusal: $name"}
    } elseif($job.exit_code -ne 0) {throw "Bad success exit: $name"}
    foreach($r in $job.identities) {if((Identity (Join-Path $taskRoot $r.path)).sha256 -ne $r.sha256){throw "Changed job source: $($r.path)"}}
    $rows+=@{name=$name;passed=$job.passed;exit_code=$job.exit_code;seconds=$job.seconds;receipt=(Reference $rel)}
}
$old=Read-Json ($prefix+'carrand_data_preservation_v8.json');$now=Read-Json ($prefix+'carrand_data_preservation_v9.json')
if(!$now.passed -or $now.failures.Count -ne 0 -or $now.summary.matching_existing_binding -ne $now.assets.Count){throw 'Preservation incomplete'}
$assets=@{};foreach($r in $now.assets){$assets[$r.path]=$r}
foreach($r in $old.assets){$n=$assets[$r.path];if($null -eq $n -or $n.sha256 -ne $r.sha256 -or $n.bytes -ne $r.bytes){throw "Prior asset changed: $($r.path)"}}
foreach($r in @($now.assets)+@($now.original_inputs)){$id=Identity (Join-Path $taskRoot $r.path);if($id.sha256 -ne $r.sha256 -or $id.bytes -ne $r.bytes){throw "Current asset changed: $($r.path)"}}
$contract=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v61.json'
$prior=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v60.json'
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
$fresh=$contract.lone_contact_source_preparation.fresh_source_prefix
if($fresh.source_complete -or $fresh.current_datum_carry_complete -or $fresh.driver_ready -or $fresh.terrain_adopted -or $fresh.verification_checks -ne 51){throw 'Fresh source prefix standing mismatch'}
$finished=$contract.lone_contact_source_preparation.finished_pre_carry_source
if(!$finished.source_equations_through_stamp_base_rise_complete_for_cores -or $finished.current_datum_carry_complete -or $finished.driver_ready -or $finished.terrain_adopted -or $finished.verification_checks -ne 37 -or $finished.full_driver_pass_profile_proven){throw 'Finished source standing mismatch'}
$exclude=@('ChatGPT/project_repository_20261009/TERRAIN_WORLDBUILDING_SOURCE_INDEX_2026-10-09.md','consulting - claude/README.md')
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
$out=$prefix+'carrand_contact_finish_delivery_v1.json';$files=@($files+$out|Sort-Object -Unique)
$result=[ordered]@{schema='carrand-contact-finish-delivery-v1';passed=$true;contract=(Reference 'ChatGPT/world_model/profiles/carrand_system_contract_v61.json');preservation=(Reference ($prefix+'carrand_data_preservation_v9.json'));jobs=$rows;prior_assets_unchanged=$old.assets.Count;current_assets_reverified=$now.assets.Count;existing_contract_fields_unchanged=$unchanged;bound_references_checked=$checked;staged_files=$files;unrelated_files_preserved=$exclude;independent_backup_verified=$false;scope='Actual C29 source through complete island/pass assignments and certified family blend/base-rise interiors; 37 independent checks reproduce source operators. Seven passing jobs and three diagnosed refusals retained. Current datum carry, driver groups/fits, final passes and summit clearance remain. All prior author controls remain exact.'}
$stream=[IO.File]::Open((Join-Path $taskRoot $out),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
$writer=[IO.StreamWriter]::new($stream,[Text.UTF8Encoding]::new($false))
try{$writer.Write(($result|ConvertTo-Json -Depth 30));$writer.Write("`n")}finally{$writer.Dispose()}
& git add -- $files
if($LASTEXITCODE -ne 0){throw 'Git staging failed'}
@{passed=$true;jobs=$jobs.Count;prior_unchanged=$old.assets.Count;current_assets=$now.assets.Count;references=$checked;unchanged_contract_fields=$unchanged;staged=$files.Count}|ConvertTo-Json
