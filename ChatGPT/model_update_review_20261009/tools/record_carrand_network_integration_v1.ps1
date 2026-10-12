$ErrorActionPreference = 'Stop'
$taskRoot = [IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
$encoding = [Text.UTF8Encoding]::new($false)
function Read-Json([string]$Relative) { [IO.File]::ReadAllText((Join-Path $taskRoot $Relative),[Text.Encoding]::UTF8) | ConvertFrom-Json }
function Ref([string]$Relative) { $p=Join-Path $taskRoot $Relative; return [ordered]@{path=$Relative;sha256=(Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $p).Length} }
function Write-New([string]$Relative,$Value) {
    $p=Join-Path $taskRoot $Relative
    $stream=[IO.File]::Open($p,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
    $writer=[IO.StreamWriter]::new($stream,$encoding)
    try {$writer.Write(($Value | ConvertTo-Json -Depth 100));$writer.Write("`n")} finally {$writer.Dispose()}
}
$prefix='ChatGPT/world_model/evidence/'
$runtime=Read-Json ($prefix+'carrand_runtime_probe_v1.json')
$network=Read-Json ($prefix+'carrand_receiving_network_verified_v1.json')
$consumer=Read-Json ($prefix+'carrand_network_consumer_verified_v1.json')
$preservation=Read-Json ($prefix+'carrand_data_preservation_v6.json')
if (!$runtime.passed -or !$network.passed -or !$consumer.passed -or !$preservation.passed) {throw 'Required evidence not passing'}
$contextPath=$prefix+'carrand_source_context_v1.work/CARRAND_SOURCE_CONTEXT_v1.json'
$surveyPath=$prefix+'carrand_receiving_rasters_v1.work/CARRAND_RECEIVING_RASTERS_v1.json'
$context=Read-Json $contextPath; $survey=Read-Json $surveyPath; $rows=@()
foreach ($link in $survey.links) {
    if (!$link.lone_stamp_contacts) {continue}
    $b=$link.bbox
    $candidates=@($context.components.lone_stamp.records | Where-Object {$_.bbox[0] -lt $b[1] -and $_.bbox[1] -gt $b[0] -and $_.bbox[2] -lt $b[3] -and $_.bbox[3] -gt $b[2]} | Select-Object label,px,bbox,centroid_yx)
    $rows+=@{feature=$link.id;contact_cells=$link.lone_stamp_contacts;link_window=$b;candidate_whole_components=$candidates}
}
$boundsPath=$prefix+'carrand_lone_contact_component_bounds_v1.json'
Write-New $boundsPath ([ordered]@{schema='carrand-lone-contact-bounds-v1';inputs=@{context=(Ref $contextPath);survey=(Ref $surveyPath)};features=$rows;scope='Bounding-box intersection only: nine contacts point to three possible full original lone components (100, 103, 108). Confirm actual original membership and rebuild source/driver components before current summit clearance. No elevation or summit acceptance inferred.'})
$contract=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v57.json'
$contract.supersedes=Ref 'ChatGPT/world_model/profiles/carrand_system_contract_v57.json'
$contract.status='Complete 3941-feature receiving pack and full-pack source/operator carry verified; all 26 seal cells preserved. C29/glacial15 supports the pack and refuses incomplete feature terrain context. Actual rebuilt whole-component terrain and full glacial execution remain. Bounded post-fault runtime probe passed; root cause unresolved.'
$contract | Add-Member -NotePropertyName receiving_control_pack -NotePropertyValue ([ordered]@{verification=(Ref ($prefix+'carrand_receiving_network_verified_v1.json'));manifest=$network.result.pack;measurements=$network.result.measurements;parts=4;all_features_exported=$true;full_terrain_proven=$false})
$contract | Add-Member -NotePropertyName previous_scoped_receiving_seal_migration -NotePropertyValue $contract.receiving_seal_migration
$contract.receiving_seal_migration=[ordered]@{
    contract=$network.result.seal_contract
    source_candidate=(Ref 'ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_uplift_field_v29_carrand.py')
    glacial_candidate=(Ref 'ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_glacial_v15_carrand.py')
    adapter=(Ref 'ChatGPT/model_update_review_20261009/tools/carrand_receiving_seals_v3.py')
    control_reader=(Ref 'ChatGPT/model_update_review_20261009/tools/carrand_control_pack_v1.py')
    verification=(Ref ($prefix+'carrand_network_consumer_verified_v1.json'))
    cells=26;seal_contact_features=6;control_features=3941;native_protection_unchanged=$true;installed=$false;whole_source_or_glacial_stage_proven=$false
    scope=$consumer.result.scope
}
$contract.glacial_consumer_repair.previous_candidate=$contract.glacial_consumer_repair.candidate
$contract.glacial_consumer_repair.candidate=$contract.receiving_seal_migration.glacial_candidate
$contract.glacial_consumer_repair.receiving_seal_option='Exact source signature and full-pack manifest, with every immutable part verified; width/depth scaling remains fixed. Legacy scoped contracts remain readable only with their original exact packs.'
$contract.glacial_consumer_repair.scope='Complete-pack reading and source/admission/profile/finalization proven on diagnostic windows. Full glacial entry still requires current elevations and complete feature terrain context. New full-pack path refuses out-of-window rounded centres before legacy edge clipping. This prevents false edge cuts; it does not implement tiled global capping/monotonicity.'
$contract.runtime_incident | Add-Member -NotePropertyName diagnostic -NotePropertyValue (Ref ($prefix+'carrand_runtime_probe_v1.json'))
$contract.runtime_incident | Add-Member -NotePropertyName bounded_continuation_probe_passed -NotePropertyValue $true
$contract.runtime_incident.scope='Access-violation cause remains unknown. One fresh bounded pinned-runtime import/JIT/actual-profile diagnostic passed. Subsequent bounded export/consumer jobs passed. No hardware/runtime repair or heavy-run stability claimed; stop on any new native fault.'
$contract | Add-Member -NotePropertyName lone_contact_component_bounds -NotePropertyValue (Ref $boundsPath)
$contract.data_retention.previous_audit=$contract.data_retention.audit
$contract.data_retention.audit=Ref ($prefix+'carrand_data_preservation_v6.json')
$contract.next_work=@(
    'Complete fresh source coverage and whole-component mountain fits. First confirm the nine actual contacts against original complete lone components 100, 103 and 108 (bounds survey only), then rebuild their current source/driver elevations; do not infer summit clearance from old heights or clipped stamps.',
    'Use C29/glacial15 with the exact complete receiving pack and source seal contract. Supply complete per-feature terrain context for capping and monotonicity before windowed carving; never clamp missing control points to a crop edge or reset upstream bed context. The guard is not a tiled solution. Preserve all 3941 feature identities and 26 exact seal cells.',
    'Complete source lake-ID migration, late accepted valley grading and dry-shore constraints through full glacial/seam/interior/integrity stages. Verify actual final terrain joins, fine islands, separate water/bed identities and full-chain recovery.',
    'Finish subcell estuary/coastal interfaces, tailwater, current catchments, compatible forcing and independent lake/system ledgers; then representative other-plate checks and final author visual review.',
    'The bounded runtime probe permits continued serial jobs under the unchanged one-CPU/256 MiB/120 s policy. Root cause remains unresolved; stop and preserve evidence on another native fault. Do not repeat the failed audit or change the pinned runtime silently.',
    'Before delivery compare retained assets with catalogue v6. All failed/partial/superseded generations remain preserved; independent backup has not been verified.'
)
Write-New 'ChatGPT/world_model/profiles/carrand_system_contract_v58.json' $contract
$status='**Current Saral integration:** [Contract v58](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v58.json>) binds the complete 3,941-feature receiving network in four immutable parts (372,892 dense points, all original geometry and stations retained). Opt-in C29/glacial v15 pass full-pack source/admission/profile/finalization checks for the unchanged 26 seal cells. A new guard refuses incomplete feature terrain context before edge clamping; actual whole-component terrain and full-stage carving remain. Nine mountain contacts need current summit checks. The bounded runtime diagnostic passed, with the earlier crash cause unresolved. All 435 prior assets are unchanged (440 now catalogued). No visual decision is pending.'
foreach ($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md')) {
    $path=Join-Path $taskRoot ('ChatGPT/world_model/'+$name); $text=[IO.File]::ReadAllText($path)
    $text=[regex]::Replace($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',$status)
    $text=$text.Replace('integrity catalogue v5','integrity catalogue v6').Replace('/evidence/carrand_data_preservation_v5.json','/evidence/carrand_data_preservation_v6.json')
    if ($name -eq 'HANDOFF_CARRAND_PILOT.md') {
        $text=[regex]::Replace($text,'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*','**Runtime follow-up:** One fresh bounded runtime probe passed, including numerical imports, a compiled integer kernel and the actual glacial profile against an independent formula. Subsequent bounded jobs passed. Resume under the existing serial limits; the native-fault cause remains unknown. See audit SI-89 onward and contract v58 for the exact next work.')
    }
    [IO.File]::WriteAllText($path,$text,$encoding)
}
$audit=@'


## SI-89: explicit bounded runtime probe and continued work

The previous goal turn made progress by preserving migration work and recording the static crash context. Runtime probe v1 is one new serial bounded job, not a retry of the failed preservation audit. It logs each import/phase and enables faulthandler. Python, NumPy, SciPy, Numba and llvmlite load; a compiled integer kernel matches its closed-form result; the actual glacial U-profile matches an independent formula on 357 diagnostic cells, with held cells unchanged. All four checks pass, zero active processes remain, and bounded work resumes. This does not identify the access-violation cause, repair the host or prove a long terrain run stable.

## SI-90: full receiving export and retained output-size refusal

Export v1 computes the complete 3,941-feature pack but refuses publication at its explicit size check: NPZ 10,560,646 bytes plus compact JSON 4,484,054 bytes. This exceeds the unchanged per-job 8 MiB output limit. The normal AssertionError/exit-1 receipt and source remain; no partial product is represented as complete and no native fault occurred. Successor v2 splits the same stable feature order into four jobs of 1,000/1,000/1,000/941. No coordinate, station, feature or sampling-density reduction is made. All four parts pass. Their NPZ files total 10,560,712 bytes; control JSON totals 4,485,626 bytes. The small differences are archive/part metadata.

Independent verification reopens every saved part: all 3,941 IDs appear exactly once in source order; 372,892 dense points reproduce the source polylines with zero coordinate error; every original vertex, station fraction, width, depth and receiving reference is retained. The exact six prior features also remain unchanged. The complete manifest binds each part, and seal contract v2 binds that manifest while preserving the same 26-cell vector. Complete export is now proven. Rebuilt terrain and hydrology are not inferred from this source proof.

## SI-91: complete-pack reader and window-context defect

Source inspection finds the inherited control loop rounds and clamps every centre to the processing-window boundary. Supplying the whole network to a small crop could therefore stamp distant features onto its edge. Filtering those points alone is also insufficient: the preceding terrain-dependent depth cap and downstream monotonicity need the full feature's terrain context. This is a newly recorded production-window limitation, not an author geography issue.

The opt-in C29/glacial15/helper3 candidates add an exact, immutable multi-part reader and seal binding. Original candidates remain untouched. The reader validates every part and unique feature key while retaining at most one open archive. The full-pack glacial path refuses an out-of-window rounded centre before legacy clipping. This prevents the false edge cut; it does not claim to implement tiled capping/monotonicity. Whole-feature terrain support must be supplied or explicitly carried before a complete windowed carve can proceed. Legacy pair input remains supported.

## SI-92: actual operators with the complete network

Full-network verification uses all 3,941 controls in the six registered diagnostic windows, exercising the actual candidate admission, U-profile and finalization. All 26 unique seal cells remain eligible, original source/protection fields remain unchanged, other protected cells remain held, and only the exact signed receiving pack may use the mask. Changed control/source signatures, hard bits, water and summit conflicts are refused. The actual candidate context guard accepts all native full-grid feature centres and rejects unsupported cropped context. All 18 checks pass. Heights remain explicitly diagnostic; full C29/glacial15 entry execution and final mountain/river terrain are still open.

The nine lone-contact windows intersect the bounds of only three original complete lone components: 100 (2,978 cells), 103 (5,621) and 108 (1,670). Saved bounds evidence narrows the next source/driver work. Bounding boxes do not prove actual component membership or current summit safety; verify those before clearing the contacts.

## SI-93: preservation and continuation

PowerShell/.NET catalogue v6 confirms all 435 prior assets unchanged and binds the five new arrays to their producer records. It inventories 440 assets totaling 192,362,275 bytes: 290 NPY/NPZ containers, 84 checkpoint blobs and 66 plates. All 440 producer/prior bindings and the two original inputs match. This is local integrity evidence, not independent backup or a new numerical/header audit.

All eight bounded jobs in this continuation use the unchanged serial one-CPU / 256 MiB / 120 s policy: runtime probe, retained export-size refusal, four corrected parts, independent full-pack verification and full-network operator verification. Each returns zero active processes. The runtime cause remains unresolved; there is no new native fault, installation, overwrite or deletion. Contract v58 preserves every author decision and advances the queue to complete source/component terrain and supported window integration, then the remaining terrain/hydraulic/rollout proofs. No new plate decision is needed for this technical milestone.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md'),$audit.Replace("`n","`r`n")+"`r`n",$encoding)
$run=@'


## Complete receiving pack and bounded runtime continuation

Contract v58 binds four immutable NPZ/JSON parts covering all 3,941 receiving features. The eight new jobs, including one preserved size refusal and four successful export parts, retain the original one-CPU/256 MiB/120 s policy. The explicit post-fault import/JIT/profile diagnostic passed; the old crash cause remains unknown. Catalogue v6 is the next retention baseline (440 assets, all 435 previous assets unchanged).

C29/glacial15/helper3 and the complete-pack reader remain opt-in candidates. A whole-network crop must supply complete feature terrain context for the depth cap and monotonicity operations. The new guard refuses missing context before old edge clamping; it is not a proof of tiled equivalence. Do not silence it by clipping points, dropping branches, resetting upstream minima or reusing historical elevations as current terrain. Preserve exact source/pack signatures, the 26-cell mask and all original native protection. Current whole-component source/driver work remains next; no production-wide launch is authorized by these component checks.
'@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/RUN_CONTROL.md'),$run.Replace("`n","`r`n")+"`r`n",$encoding)
Write-Output 'Recorded contract v58 and audit SI-89 through SI-93'
