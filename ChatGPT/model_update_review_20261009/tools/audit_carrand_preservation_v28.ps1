param(
    [Parameter(Mandatory=$true)][string]$Previous,
    [Parameter(Mandatory=$true)][string]$Report
)
$ErrorActionPreference = 'Stop'
$taskRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
$evidenceRoot = Join-Path $taskRoot 'ChatGPT/world_model/evidence'
$reportPath = Join-Path $taskRoot $Report
if (Test-Path -LiteralPath $reportPath) { throw 'Fresh audit report required' }
$clock = [Diagnostics.Stopwatch]::StartNew()
function Read-Json([string]$Path) {
    return ([IO.File]::ReadAllText($Path, [Text.Encoding]::UTF8) | ConvertFrom-Json -AsHashtable)
}
function Get-Identity([string]$Path) {
    $before = Get-Item -LiteralPath $Path
    $size = $before.Length; $ticks = $before.LastWriteTimeUtc.Ticks
    $stream = [IO.File]::Open($Path, [IO.FileMode]::Open, [IO.FileAccess]::Read, [IO.FileShare]::Read)
    $hasher = [Security.Cryptography.SHA256]::Create()
    try { $hash = [BitConverter]::ToString($hasher.ComputeHash($stream)).Replace('-', '').ToLowerInvariant() }
    finally { $stream.Dispose(); $hasher.Dispose() }
    $after = Get-Item -LiteralPath $Path
    if ($size -ne $after.Length -or $ticks -ne $after.LastWriteTimeUtc.Ticks) { throw "Changed during audit: $Path" }
    return [ordered]@{sha256=$hash;bytes=$size}
}
function Write-NewJson([string]$Path, $Value) {
    $stream = [IO.File]::Open($Path,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
    $writer = [IO.StreamWriter]::new($stream,[Text.UTF8Encoding]::new($false))
    try { $writer.Write(($Value | ConvertTo-Json -Depth 60)); $writer.Write("`n") }
    finally { $writer.Dispose() }
}
$previousPath = Join-Path $taskRoot $Previous
$prior = Read-Json $previousPath
if (!$prior.passed) { throw 'Previous catalogue is not passing' }
$known = @{}
foreach ($asset in $prior.assets) { $known[$asset.path] = $asset }
$extraBindings = @{}
foreach ($item in @(
    @('carrand_contact_carry_1_v1.work/CARRAND_CONTACT_CARRIED_SOURCE_v1.json','payload'),
    @('carrand_contact_carry_2_v1.work/CARRAND_CONTACT_CARRIED_SOURCE_v1.json','payload'),
    @('carrand_receiving_rasters_v1.work/CARRAND_RECEIVING_RASTERS_v1.json','payload'),
    @('carrand_receiving_seals_v1.work/CARRAND_RECEIVING_SEALS_v1.json','control_npz'),
    @('carrand_receiving_seal_verified_v3.work/CARRAND_RECEIVING_SEAL_VERIFICATION_v1.json','payload'),
    @('carrand_receiving_network_part_1_v2.work/CARRAND_RECEIVING_NETWORK_PART_MANIFEST_v2.json','payload'),
    @('carrand_receiving_network_part_2_v2.work/CARRAND_RECEIVING_NETWORK_PART_MANIFEST_v2.json','payload'),
    @('carrand_receiving_network_part_3_v2.work/CARRAND_RECEIVING_NETWORK_PART_MANIFEST_v2.json','payload'),
    @('carrand_receiving_network_part_4_v2.work/CARRAND_RECEIVING_NETWORK_PART_MANIFEST_v2.json','payload'),
    @('carrand_network_consumer_verified_v1.work/CARRAND_FULL_NETWORK_OPERATOR_VERIFICATION_v1.json','payload')
)) {
    $record = Read-Json (Join-Path $evidenceRoot $item[0])
    $binding = $record.($item[1]); $extraBindings[$binding.path] = $binding
}
foreach ($item in @(
    @('carrand_contact_components_v1.work/CARRAND_CONTACT_COMPONENTS_v1.json','components'),
    @('carrand_contact_support_v1.work/CARRAND_CONTACT_SUPPORT_v1.json','domains'),
    @('carrand_contact_membership_v1.work/CARRAND_CONTACT_MEMBERSHIP_v1.json','domains'),
    @('carrand_contact_fjord_geometry_v3.work/CARRAND_CONTACT_FJORD_GEOMETRY_v3.json','domains')
)) {
    $record = Read-Json (Join-Path $evidenceRoot $item[0])
    if (!$record.passed) { throw 'New source-context control did not pass' }
    foreach ($row in $record.($item[1])) {
        $binding = $row.payload
        $extraBindings[$binding.path] = $binding
    }
}
foreach ($recordName in @(
    'carrand_contact_stamp_textures_v1.work/CARRAND_CONTACT_STAMP_TEXTURES_v1.json',
    'carrand_contact_upland_textures_v1.work/CARRAND_CONTACT_UPLAND_TEXTURES_v1.json',
    'carrand_contact_families_v1.work/CARRAND_CONTACT_FAMILIES_v1.json',
    'carrand_contact_holes_v1.work/CARRAND_CONTACT_HOLES_v1.json',
    'carrand_contact_fjord_fields_v1.work/CARRAND_CONTACT_BEFORE_LONE_FIELDS_v1.json',
    'carrand_contact_lone_context_v1.work/CARRAND_CONTACT_LONE_CONTEXT_v1.json',
    'carrand_contact_lone_fields_v1.work/CARRAND_CONTACT_BEFORE_ISLAND_FIELDS_v1.json',
    'carrand_contact_island_pass_context_v1.work/CARRAND_CONTACT_ISLAND_PASS_CONTEXT_v1.json',
    'carrand_contact_island_pass_fields_v1.work/CARRAND_CONTACT_BEFORE_BLEND_FIELDS_v1.json',
    'carrand_contact_base_support_v1.work/CARRAND_CONTACT_BASE_SUPPORT_v1.json',
    'carrand_contact_source_cores_v3.work/CARRAND_CONTACT_PRE_CARRY_SOURCE_v3.json',
    'carrand_contact_water_v1.work/CARRAND_CONTACT_WATER_v1.json',
    'carrand_contact_carry_support_v1.work/CARRAND_CONTACT_CARRY_SUPPORT_v1.json'
)) {
    $record = Read-Json (Join-Path $evidenceRoot $recordName)
    if (!$record.passed) { throw 'New source-prefix control did not pass' }
    foreach ($row in $record.domains) { $binding=$row.payload; $extraBindings[$binding.path]=$binding }
}
foreach ($recordName in @(
    'carrand_global_growth_support_v1.work/CARRAND_GLOBAL_GROWTH_SUPPORT_v1.json',
    'carrand_global_growth_support_v2.work/CARRAND_GLOBAL_GROWTH_SUPPORT_v2.json',
    'carrand_global_growth_support_v3.work/CARRAND_GLOBAL_GROWTH_SUPPORT_v3.json',
    'carrand_global_growth_support_v4.work/CARRAND_GLOBAL_GROWTH_SUPPORT_v4.json',
    'carrand_island_recipes_v1.work/CARRAND_ISLAND_RECIPES_v1.json',
    'carrand_full_fit_support_v1.work/CARRAND_FULL_FIT_SUPPORT_v1.json',
    'carrand_region_lp2_v1.work/CARRAND_REGION_LP-2_v2.json',
    'carrand_region_lp4_v1.work/CARRAND_REGION_LP-4_v2.json',
    'carrand_region_lp6_v1.work/CARRAND_REGION_LP-6_v2.json'
)) {
    $record = Read-Json (Join-Path $evidenceRoot $recordName)
    $binding=$record.payload; $extraBindings[$binding.path]=$binding
}
foreach ($recordName in @(
    'carrand_global_lone_membership_v1.work/CARRAND_GLOBAL_LONE_MEMBERSHIP_v1.json',
    'carrand_global_holes_v1.work/CARRAND_GLOBAL_HOLES_v1.json',
    'carrand_global_upland_groups_v1.work/CARRAND_GLOBAL_PREPASS_UPLAND_GROUPS_v1.json',
    'carrand_global_pass_donors_v1.work/CARRAND_GLOBAL_POSTPASS_UPLAND_GROUPS_v1.json',
    'carrand_global_land_membership_v1.work/CARRAND_GLOBAL_LAND_MEMBERSHIP_v1.json',
    'carrand_global_pass_release_v1.work/CARRAND_GLOBAL_PASS_RELEASE_v1.json',
    'carrand_held_pass_support_v1.work/CARRAND_HELD_PASS_SUPPORT_v1.json',
    'carrand_global_upland_eligibility_v1.work/CARRAND_GLOBAL_UPLAND_ELIGIBILITY_v1.json',
    'carrand_global_upland_eligibility_v2.work/CARRAND_GLOBAL_UPLAND_ELIGIBILITY_v1.json'
)) {
    $record=Read-Json (Join-Path $evidenceRoot $recordName)
    if (!$record.passed) {throw 'Global membership export not passing'}
    foreach ($binding in $record.payloads.Values) { $extraBindings[$binding.path]=$binding}
}
foreach ($kind in @('geometry','prefix')) {
    foreach ($part in 1..6) {
        $version=if($kind -eq 'prefix' -and $part -eq 5){2}else{1}
        $file=if($kind -eq 'geometry'){'CARRAND_RANGE_GEOMETRY_v1.json'}else{'CARRAND_RANGE_SOURCE_PREFIX_v1.json'}
        $record=Read-Json (Join-Path $evidenceRoot ('carrand_range_'+$kind+'_'+$part+'_v'+$version+'.work/'+$file))
        if(!$record.passed){throw 'Range source control failed'}
        foreach($row in $record.ranges){$binding=$row.payload;$extraBindings[$binding.path]=$binding}
    }
}
$record=Read-Json (Join-Path $evidenceRoot 'carrand_range_bases_v1.work/CARRAND_RANGE_BASES_v1.json')
if(!$record.passed){throw 'Range bases control failed'}
foreach($row in $record.ranges){$binding=$row.payload;$extraBindings[$binding.path]=$binding}
$marginRecords=@(
    'carrand_margin_support_v1.work/CARRAND_MARGIN_SUPPORT_v1.json',
    'carrand_margin_donors_v1.work/CARRAND_MARGIN_DONORS_v1.json',
    'carrand_margin_fields_1_v1.work/CARRAND_MARGIN_FIELDS_v1.json',
    'carrand_margin_fields_2_v1.work/CARRAND_MARGIN_FIELDS_v1.json',
    'carrand_hole_fields_v1.work/CARRAND_HOLE_FIELDS_v1.json'
)
foreach($kind in @('seed','margin','start','warp_y','warp_x')) {
    $marginRecords+='carrand_margin_texture_'+$kind+'_v1.work/CARRAND_MARGIN_TEXTURE_v1.json'
}
foreach($recordName in $marginRecords) {
    $record=Read-Json (Join-Path $evidenceRoot $recordName)
    if(!$record.passed){throw 'Margin/hole source control failed'}
    $binding=$record.payload; $extraBindings[$binding.path]=$binding
}
foreach($item in @(
    @('carrand_initial_source_domain_v2.work/CARRAND_INITIAL_SOURCE_DOMAIN_v2.json','payload'),
    @('carrand_initial_source_domain_v2.work/CARRAND_INITIAL_SOURCE_DOMAIN_v2.json','ledger'),
    @('carrand_northern_fixed_support_v1.work/CARRAND_NORTHERN_FIXED_SUPPORT_v1.json','payload'),
    @('carrand_northern_growth_membership_v1.work/CARRAND_NORTHERN_GROWTH_MEMBERSHIP_v1.json','payload')
)) {
    $record=Read-Json (Join-Path $evidenceRoot $item[0])
    if(!$record.passed){throw 'Source membership control failed'}
    $binding=$record.($item[1]);$extraBindings[$binding.path]=$binding
}
# The failed v1 mask has no accepted control; v2 pins its preserved bytes.
$record=Read-Json (Join-Path $evidenceRoot 'carrand_initial_source_domain_v2.work/CARRAND_INITIAL_SOURCE_DOMAIN_v2.json')
$binding=$record.inputs.failed_payload;$extraBindings[$binding.path]=$binding
$raw=Read-Json (Join-Path $evidenceRoot 'carrand_raw_stamps_v1.work/CARRAND_RAW_STAMPS_v1.json')
if(!$raw.passed){throw 'Raw stamp registry failed'}
foreach($key in @('lone','hill')){$binding=$raw.stamps.$key.payload;$extraBindings[$binding.path]=$binding}
$rawRecords=@(
    'carrand_raw_stamp_families_v1.work/CARRAND_RAW_STAMP_FAMILIES_v1.json',
    'carrand_raw_stamp_texture_seed_v1.work/CARRAND_RAW_STAMP_TEXTURE_v1.json',
    'carrand_raw_stamp_texture_fabric_v1.work/CARRAND_RAW_STAMP_TEXTURE_v1.json'
)
foreach($part in 1..4){$rawRecords+='carrand_raw_stamp_prefix_'+$part+'_v2.work/CARRAND_RAW_STAMP_PREFIX_v1.json'}
foreach($recordName in $rawRecords){
    $record=Read-Json (Join-Path $evidenceRoot $recordName)
    if(!$record.passed){throw 'Raw source field control failed'}
    $binding=$record.payload;$extraBindings[$binding.path]=$binding
}
$fjord=Read-Json (Join-Path $evidenceRoot 'carrand_fjord_source_support_v1.work/CARRAND_FJORD_SOURCE_SUPPORT_v1.json')
if(!$fjord.passed){throw 'Fjord support failed'}
foreach($binding in $fjord.payloads.Values){$extraBindings[$binding.path]=$binding}
foreach($part in 1..12){
    $version=if($part -le 9){1}else{2}
    $record=Read-Json (Join-Path $evidenceRoot ('carrand_fjord_numeric_'+$part+'_v'+$version+'.work/CARRAND_FJORD_NUMERIC_v1.json'))
    if(!$record.passed){throw 'Fjord numerical source failed'}
    $binding=$record.payload;$extraBindings[$binding.path]=$binding
}
$record=Read-Json (Join-Path $evidenceRoot 'carrand_fjord_lone_targets_v1.work/CARRAND_FJORD_LONE_TARGETS_v1.json')
if(!$record.passed){throw 'Fjord summit source failed'}
$binding=$record.payload;$extraBindings[$binding.path]=$binding
$loneRecords=@('carrand_lone_upland_support_v1.work/CARRAND_LONE_UPLAND_SUPPORT_v1.json')
foreach($part in 1..3){$loneRecords+='carrand_lone_upland_numeric_'+$part+'_v1.work/CARRAND_LONE_UPLAND_NUMERIC_v1.json'}
foreach($recordName in $loneRecords){
    $record=Read-Json (Join-Path $evidenceRoot $recordName)
    if(!$record.passed){throw 'Lone upland field failed'}
    $binding=$record.payload;$extraBindings[$binding.path]=$binding
}
$regional=Read-Json (Join-Path $evidenceRoot 'carrand_regional_source_support_v2.work/CARRAND_REGIONAL_SOURCE_SUPPORT_v1.json')
if(!$regional.passed){throw 'Regional support failed'}
foreach($binding in $regional.payloads.Values){$extraBindings[$binding.path]=$binding}
$regionalRecords=@('carrand_regional_lone_targets_v1.work/CARRAND_REGIONAL_LONE_TARGETS_v1.json')
foreach($i in 1..10){$regionalRecords+='carrand_regional_numeric_'+$i+'_v1.work/CARRAND_REGIONAL_NUMERIC_v1.json'}
foreach($recordName in $regionalRecords){
    $record=Read-Json (Join-Path $evidenceRoot $recordName)
    if(!$record.passed){throw 'Regional numerical source failed'}
    $binding=$record.payload;$extraBindings[$binding.path]=$binding
}
$islandRecords=@('carrand_island_numeric_support_v1.work/CARRAND_ISLAND_NUMERIC_SUPPORT_v1.json','carrand_legacy_island_numeric_v1.work/CARRAND_LEGACY_ISLAND_NUMERIC_v1.json')
foreach($i in 1..4){$islandRecords+='carrand_contract_island_numeric_'+$i+'_v1.work/CARRAND_CONTRACT_ISLAND_NUMERIC_v1.json'}
foreach($recordName in $islandRecords){
    $record=Read-Json (Join-Path $evidenceRoot $recordName)
    if(!$record.passed){throw 'Island numerical source failed'}
    $binding=$record.payload;$extraBindings[$binding.path]=$binding
}
foreach($recordName in @('carrand_background_family_v2.work/CARRAND_BACKGROUND_FAMILY_v1.json','carrand_source_prefix_v1.work/CARRAND_SOURCE_PREFIX_v1.json','carrand_assembled_prefix_verified_v1.work/CARRAND_SOURCE_PREFIX_VERIFIED_v1.json')) {
    $record=Read-Json (Join-Path $evidenceRoot $recordName)
    if(!$record.passed){throw 'Assembled source control failed'}
    $binding=$record.payload;$extraBindings[$binding.path]=$binding
}
$record=Read-Json (Join-Path $taskRoot 'ChatGPT/world_model/profiles/carrand_background_family_verified_v1.json')
$binding=$record.inputs.first_payload;$extraBindings[$binding.path]=$binding
$record=Read-Json (Join-Path $evidenceRoot 'carrand_finished_source_v1.work/CARRAND_FINISHED_SOURCE_v1.json')
if(!$record.passed){throw 'Finished source control failed'}
foreach($row in $record.windows){$binding=$row.payload;$extraBindings[$binding.path]=$binding}
foreach($recordName in @(
    'carrand_registered_blend_v1.work/CARRAND_REGISTERED_BLEND_v1.json',
    'carrand_northern_water_controls_v1.work/CARRAND_NORTHERN_WATER_CONTROLS_v1.json',
    'carrand_northern_fixed_fields_v1.work/CARRAND_NORTHERN_FIXED_FIELDS_v1.json',
    'carrand_northern_source_plan_v1.work/CARRAND_NORTHERN_SOURCE_PLAN_v1.json'
)){
    $record=Read-Json (Join-Path $evidenceRoot $recordName)
    if(!$record.passed){throw 'Registered source control failed'}
    $binding=$record.payload;$extraBindings[$binding.path]=$binding
}
$record=Read-Json (Join-Path $evidenceRoot 'carrand_northern_source_manifest_v1.work/CARRAND_NORTHERN_SOURCE_MANIFEST_v1.json')
if(!$record.passed){throw 'Complete movable source manifest failed'}
foreach($row in $record.tiles){$binding=$row.payload;$extraBindings[$binding.path]=$binding}
$record=Read-Json (Join-Path $evidenceRoot 'carrand_northern_background_plan_v2.work/CARRAND_NORTHERN_BACKGROUND_PLAN_v2.json')
if(!$record.passed){throw 'Background plan failed'}
$binding=$record.payload;$extraBindings[$binding.path]=$binding
$record=Read-Json (Join-Path $evidenceRoot 'carrand_northern_complete_source_v1.work/CARRAND_NORTHERN_COMPLETE_SOURCE_v1.json')
if(!$record.passed){throw 'Complete source failed'}
foreach($row in $record.background_tiles){$binding=$row.payload;$extraBindings[$binding.path]=$binding}
function Collect-NewReferences($value,$directory){
    if($value -is [array]){foreach($v in $value){Collect-NewReferences $v $directory};return}
    if($value -isnot [Collections.IDictionary]){return}
    if($value.path -is [string] -and $value.sha256 -is [string] -and $value.path -match '\.(npy|npz|bin|png|jpg|jpeg)$'){
        $candidate=Join-Path $taskRoot $value.path
        if(!(Test-Path -LiteralPath $candidate)){$candidate=Join-Path $directory $value.path}
        if(Test-Path -LiteralPath $candidate){
            $resolved=[IO.Path]::GetFullPath($candidate)
            if($resolved.StartsWith($evidenceRoot+[IO.Path]::DirectorySeparatorChar,[StringComparison]::OrdinalIgnoreCase)){
                $rel=$resolved.Substring($taskRoot.Length+1).Replace('\','/')
                $extraBindings[$rel]=@{path=$rel;sha256=$value.sha256;bytes=$value.bytes}
            }
        }
    }
    foreach($childValue in $value.Values){Collect-NewReferences $childValue $directory}
}
$newJobs=@('carrand_resource_ceiling_v1','carrand_resource_recovery_v1','carrand_driver_preparation_inventory_v1','carrand_driver_preparation_inventory_v2','carrand_driver_preparation_inventory_v3')
# Committed completed chain jobs can be newer than the prior asset catalogue.
# Include their producer/journal bindings independently of Git tracked status.
$newJobs+=@(Get-ChildItem -LiteralPath $evidenceRoot -File -Filter 'carrand_northern_segment_*_v*.json' | ForEach-Object {$_.BaseName})
# The reboot left step102 without a root receipt. Its immutable seed blob is
# nevertheless bound by the preserved parent-link/commit in this work folder.
$newJobs+='carrand_northern_segment_102_v2'
$newJobs+=@('fjord25','fjord8','fjord60','upland12','upland4','family12','family6','family3')|ForEach-Object {'carrand_driver_noise_'+$_+'_v1'}
foreach($name in $newJobs){
    foreach($file in Get-ChildItem -LiteralPath (Join-Path $evidenceRoot ($name+'.work')) -Recurse -File -Filter '*.json'){
        Collect-NewReferences (Read-Json $file.FullName) $file.DirectoryName
    }
}
$f=Join-Path $evidenceRoot 'carrand_resource_preparation_findings_v1.json';Collect-NewReferences (Read-Json $f) $evidenceRoot
# Every fresh bounded attempt, passing or failed, is retained and searched for
# producer-bound arrays/blobs. Earlier assets remain bound to the prior audit.
$freshRoots=@(& git -c core.quotepath=false ls-files --others --exclude-standard 'ChatGPT/world_model/evidence/*.json' | Where-Object {$_ -match '/evidence/[^/]+\.json$'})
foreach($relative in $freshRoots){
    $job=Read-Json (Join-Path $taskRoot $relative)
    if($null -eq $job.accounting){continue}
    $directory=Join-Path $evidenceRoot (([IO.Path]::GetFileNameWithoutExtension($relative))+'.work')
    if(Test-Path -LiteralPath $directory){foreach($file in Get-ChildItem -LiteralPath $directory -Recurse -File -Filter '*.json'){
        Collect-NewReferences (Read-Json $file.FullName) $file.DirectoryName
    }}
}
$assets = [Collections.Generic.List[object]]::new()
$failures = [Collections.Generic.List[object]]::new()
$counts = @{}; $seen = @{}; $totalBytes = 0L; $matched = 0
foreach ($file in Get-ChildItem -LiteralPath $evidenceRoot -File -Recurse) {
    $extension = $file.Extension.ToLowerInvariant()
    if ($extension -notin @('.npy','.npz','.bin','.png','.jpg','.jpeg')) { continue }
    $relative = $file.FullName.Substring($taskRoot.Length+1).Replace('\','/')
    $identity = Get-Identity $file.FullName
    $binding = if ($known.ContainsKey($relative)) { $known[$relative] } elseif ($extraBindings.ContainsKey($relative)) { $extraBindings[$relative] } else { $null }
    $ok = $null
    if ($null -ne $binding) {
        $ok = $identity.sha256 -eq $binding.sha256 -and $identity.bytes -eq $binding.bytes
        if ($ok) { $matched++ } else { $failures.Add(@{path=$relative;issue='Recorded bytes differ'}) }
    }
    if ($null -eq $binding) { $failures.Add(@{path=$relative;issue='Missing producer or prior-catalogue binding'}) }
    $assets.Add([ordered]@{path=$relative;sha256=$identity.sha256;bytes=$identity.bytes;existing_binding_matches=$ok;
        metadata_scope='Streaming hash/length only. Earlier header evidence remains valid for unchanged files; no new array-header or numerical semantic inspection in this audit.'})
    $seen[$relative]=$true; $counts[$extension]++; $totalBytes += $identity.bytes
}
foreach ($path in $known.Keys) { if (!$seen.ContainsKey($path)) { $failures.Add(@{path=$path;issue='Previously retained file missing'}) } }
$originals = @()
foreach ($source in $prior.original_inputs) {
    $id = Get-Identity (Join-Path $taskRoot $source.path)
    $ok = $id.sha256 -eq $source.sha256 -and $id.bytes -eq $source.bytes
    $originals += [ordered]@{name=$source.name;path=$source.path;sha256=$id.sha256;bytes=$id.bytes;passed=$ok;expected_sha256=$source.sha256}
    if (!$ok) { $failures.Add(@{path=$source.path;issue='Original input changed'}) }
}
$scriptIdentity = Get-Identity $PSCommandPath
$priorIdentity = Get-Identity $previousPath
$result = [ordered]@{
    schema='carrand-data-preservation-audit-v2-dotnet';written_utc=[DateTime]::UtcNow.ToString('o');passed=($failures.Count -eq 0)
    scope='All saved array/checkpoint/image assets under world_model/evidence, plus the same two original inputs; independent PowerShell/.NET streaming hashes.'
    previous_catalogue=@{path=$Previous;sha256=$priorIdentity.sha256;bytes=$priorIdentity.bytes}
    producer=@{path=$PSCommandPath.Substring($taskRoot.Length+1).Replace('\','/');sha256=$scriptIdentity.sha256;bytes=$scriptIdentity.bytes}
    summary=@{asset_count=$assets.Count;array_containers=($counts['.npy']+$counts['.npz']);checkpoint_blobs=$counts['.bin'];extension_counts=$counts;bytes=$totalBytes;matching_existing_binding=$matched;prior_assets_checked=$known.Count;original_inputs_checked=$originals.Count}
    assets=$assets.ToArray();original_inputs=$originals;failures=$failures.ToArray();seconds=$clock.Elapsed.TotalSeconds
    limitations=@('Integrity verification, not an independent backup.','This fallback audit verifies hashes and lengths only; it does not newly inspect array headers or numerical semantics.','Older world archives and external libraries are not re-audited.','The Python access violation has no established root cause and is not resolved by this successful independent hash check.')
}
Write-NewJson $reportPath $result
@{passed=$result.passed;summary=$result.summary;failures=$result.failures;seconds=$result.seconds} | ConvertTo-Json -Depth 8
if (!$result.passed) { exit 1 }
