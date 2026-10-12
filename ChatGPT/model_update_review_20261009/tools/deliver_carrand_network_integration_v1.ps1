$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
$cache=@{}
function Read-Json([string]$Relative) { [IO.File]::ReadAllText((Join-Path $taskRoot $Relative),[Text.Encoding]::UTF8) | ConvertFrom-Json }
function Identity([string]$Path) {
    $resolved=[IO.Path]::GetFullPath($Path)
    if (!$cache.ContainsKey($resolved)) { $cache[$resolved]=@{sha256=(Get-FileHash -LiteralPath $resolved -Algorithm SHA256).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $resolved).Length} }
    return $cache[$resolved]
}
function Reference([string]$Relative) { $id=Identity (Join-Path $taskRoot $Relative); return @{path=$Relative;sha256=$id.sha256;bytes=$id.bytes} }
function References($Value) {
    if ($Value -is [array]) { foreach ($child in $Value) { References $child }; return }
    if ($Value -is [pscustomobject]) {
        if ($Value.path -is [string] -and $Value.sha256 -is [string]) { $Value }
        foreach ($property in $Value.PSObject.Properties) { References $property.Value }
    }
}
$prefix='ChatGPT/world_model/evidence/'
$jobs=@('carrand_runtime_probe_v1','carrand_receiving_network_v1','carrand_receiving_network_part_1_v2','carrand_receiving_network_part_2_v2','carrand_receiving_network_part_3_v2','carrand_receiving_network_part_4_v2','carrand_receiving_network_verified_v1','carrand_network_consumer_verified_v1')
$policy=(Read-Json 'ChatGPT/world_model/profiles/bounded_host_policy_v1.json').limits
$jobRows=@()
foreach ($name in $jobs) {
    $rel=$prefix+$name+'.json';$job=Read-Json $rel
    $failed=$name -in @('carrand_receiving_network_v1')
    if ($job.passed -eq $failed -or $job.accounting.active_processes -ne 0 -or $null -ne $job.reason -or $job.changed.Count -ne 0) { throw "Bad job outcome: $name" }
    foreach ($p in $policy.PSObject.Properties) { if ($job.limits.($p.Name) -ne $p.Value) {throw "Changed policy: $name"} }
    if ($job.accounting.reported_peak_job_memory_bytes -gt $policy.memory_bytes) {throw 'Reported peak exceeded policy'}
    if ($failed) {
        if ($job.exit_code -ne 1 -or $job.result.error -notmatch 'AssertionError: \(10560646, 4484054\)') {throw 'Unexpected retained failure'}
    } elseif ($job.exit_code -ne 0) {throw "Unexpected success exit: $name"}
    foreach ($id in $job.identities) { if ((Identity (Join-Path $taskRoot $id.path)).sha256 -ne $id.sha256) {throw "Changed source: $($id.path)"} }
    $jobRows+=@{name=$name;passed=$job.passed;exit_code=$job.exit_code;seconds=$job.seconds;peak_job_memory_bytes=$job.accounting.reported_peak_job_memory_bytes;receipt=(Reference $rel)}
}
$old=Read-Json ($prefix+'carrand_data_preservation_v5.json');$current=Read-Json ($prefix+'carrand_data_preservation_v6.json')
if (!$current.passed -or $current.failures.Count -ne 0) {throw 'Preservation audit failed'}
$currentByPath=@{};foreach ($a in $current.assets) {$currentByPath[$a.path]=$a}
foreach ($a in $old.assets) { $now=$currentByPath[$a.path]; if ($null -eq $now -or $now.sha256 -ne $a.sha256 -or $now.bytes -ne $a.bytes) {throw "Prior asset changed: $($a.path)"} }
foreach ($a in @($current.assets)+@($current.original_inputs)) { $id=Identity (Join-Path $taskRoot $a.path);if ($id.sha256 -ne $a.sha256 -or $id.bytes -ne $a.bytes) {throw "Asset changed: $($a.path)"} }
$contract=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v58.json'
if ($contract.solve_ready -or $null -ne $contract.pending_visual_decision -or $contract.receiving_seal_migration.cells -ne 26 -or $contract.receiving_seal_migration.installed) {throw 'Contract standing mismatch'}
$runtime=Read-Json ($prefix+'carrand_runtime_probe_v1.json')
if (!$runtime.passed -or $contract.receiving_control_pack.measurements.features -ne 3941 -or $contract.receiving_seal_migration.control_features -ne 3941) {throw 'Current complete-pack/runtime standing mismatch'}
$incident=Read-Json ($prefix+'carrand_preservation_native_fault_v1.json')
if ($incident.report_exists -or $incident.active_python_processes.Count -ne 0 -or $incident.events.Count -ne 2) {throw 'Native incident evidence mismatch'}
$exclude=@('ChatGPT/project_repository_20261009/TERRAIN_WORLDBUILDING_SOURCE_INDEX_2026-10-09.md','consulting - claude/README.md')
$files=@(& git -c core.quotepath=false ls-files --others --exclude-standard | Where-Object {
    $_ -notin $exclude -and $_ -match '^(ChatGPT/model_update_review_20261009/(tools|terrain_candidates_v2)/|ChatGPT/world_model/)' -and [IO.Path]::GetExtension($_) -in @('.py','.ps1','.json')
})
$files+=@('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md','RUN_CONTROL.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md') | ForEach-Object {'ChatGPT/world_model/'+$_}
$oldRefs=[Collections.Generic.HashSet[string]]::new()
foreach ($r in References (Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v57.json')) { [void]$oldRefs.Add($r.path+'|'+$r.sha256) }
$checked=0
foreach ($rel in $files) {
    $path=Join-Path $taskRoot $rel
    if ($rel.EndsWith('.ps1')) {
        $tokens=$null;$errors=$null;[void][Management.Automation.Language.Parser]::ParseFile($path,[ref]$tokens,[ref]$errors)
        if ($errors.Count -ne 0) {throw "PowerShell syntax error: $rel"}
    }
    if (!$rel.EndsWith('.json')) {continue}
    foreach ($r in References (Read-Json $rel)) {
        if ($oldRefs.Contains($r.path+'|'+$r.sha256)) {continue}
        $target=if ([IO.Path]::IsPathRooted($r.path)) {$r.path} else {Join-Path $taskRoot $r.path}
        if (!(Test-Path -LiteralPath $target)) {$target=Join-Path (Split-Path $path) $r.path}
        $id=Identity $target
        if ($id.sha256 -ne $r.sha256 -or ($null -ne $r.bytes -and $id.bytes -ne $r.bytes)) {throw "Reference mismatch: $rel -> $($r.path)"}
        $checked++
    }
}
$out=$prefix+'carrand_network_integration_delivery_v1.json'
$files=@($files+$out | Sort-Object -Unique)
$result=[ordered]@{schema='carrand-network-integration-delivery-v1';passed=$true;contract=(Reference 'ChatGPT/world_model/profiles/carrand_system_contract_v58.json');preservation=(Reference ($prefix+'carrand_data_preservation_v6.json'));runtime_incident=(Reference ($prefix+'carrand_preservation_native_fault_v1.json'));jobs=$jobRows;prior_assets_unchanged=$old.assets.Count;current_assets_reverified=$current.assets.Count;bound_references_checked=$checked;staged_files=$files;unrelated_files_preserved=$exclude;independent_backup_verified=$false;scope='Complete 3941-feature export and exact 26-cell full-pack source/operator carry verified. All original geometry/stations preserved; context guard prevents edge clamping but complete terrain context and full-stage carving remain. One fresh bounded runtime diagnostic passed; crash cause unresolved. Candidate sources AST-parsed and actual source/operator statements exercised. All saved arrays preserved.'}
$stream=[IO.File]::Open((Join-Path $taskRoot $out),[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
$writer=[IO.StreamWriter]::new($stream,[Text.UTF8Encoding]::new($false))
try {$writer.Write(($result | ConvertTo-Json -Depth 30));$writer.Write("`n")} finally {$writer.Dispose()}
& git add -- $files
if ($LASTEXITCODE -ne 0) {throw 'Git staging failed'}
@{passed=$true;jobs=$jobs.Count;prior_unchanged=$old.assets.Count;assets=$current.assets.Count;references=$checked;staged=$files.Count} | ConvertTo-Json
