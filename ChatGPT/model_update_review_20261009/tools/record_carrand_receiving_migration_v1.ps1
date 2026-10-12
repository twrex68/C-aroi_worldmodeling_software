$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
$world=Join-Path $taskRoot 'ChatGPT/world_model'
function Read-Json([string]$Relative) { return ([IO.File]::ReadAllText((Join-Path $taskRoot $Relative),[Text.Encoding]::UTF8) | ConvertFrom-Json) }
function Reference([string]$Relative) {
    $p=Join-Path $taskRoot $Relative
    return [ordered]@{path=$Relative;sha256=(Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $p).Length}
}
function Write-New([string]$Relative,$Value) {
    $p=Join-Path $taskRoot $Relative
    $stream=[IO.File]::Open($p,[IO.FileMode]::CreateNew,[IO.FileAccess]::Write,[IO.FileShare]::None)
    $writer=[IO.StreamWriter]::new($stream,[Text.UTF8Encoding]::new($false))
    try {$writer.Write(($Value | ConvertTo-Json -Depth 100));$writer.Write("`n")} finally {$writer.Dispose()}
}
function Append([string]$Relative,[string]$Text) { [IO.File]::AppendAllText((Join-Path $taskRoot $Relative),$Text,[Text.UTF8Encoding]::new($false)) }
function Property($Object,[string]$Name,$Value) { $Object | Add-Member -NotePropertyName $Name -NotePropertyValue $Value -Force }
$c=Read-Json 'ChatGPT/world_model/profiles/carrand_system_contract_v56.json'
$survey=Read-Json 'ChatGPT/world_model/evidence/carrand_receiving_rasters_v1.json'
$verify=Read-Json 'ChatGPT/world_model/evidence/carrand_receiving_seal_verified_v3.json'
$retention=Read-Json 'ChatGPT/world_model/evidence/carrand_data_preservation_v5.json'
if (!$survey.passed -or !$verify.passed -or !$retention.passed) { throw 'Missing passing evidence' }
$c.supersedes=Reference 'ChatGPT/world_model/profiles/carrand_system_contract_v56.json'
$c.status='All 148 appended links have measured registered profiler connectivity. A 26-cell receiving-only seal treatment is source-bound and operator-verified; actual rebuilt terrain carving and nine lone-stamp contacts remain. Arrays preserved. A read-only Python audit crashed; native runtime cause unresolved, independent .NET hashes pass.'
Property $c 'receiving_raster_joins' ([ordered]@{
    evidence=(Reference 'ChatGPT/world_model/evidence/carrand_receiving_rasters_v1.json')
    measurements=$survey.result.measurements
    scope='Eight-neighbour structural connectivity and actual U-profile support, using unit-height probes. No current full-terrain raster carve or hydraulic route claimed.'
})
Property $c 'receiving_seal_migration' ([ordered]@{
    contract=(Reference 'ChatGPT/world_model/evidence/carrand_receiving_seals_v1.work/CARRAND_RECEIVING_SEALS_v1.json')
    source_candidate=(Reference 'ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_uplift_field_v28_carrand.py')
    glacial_candidate=(Reference 'ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_glacial_v14_carrand.py')
    adapter=(Reference 'ChatGPT/model_update_review_20261009/tools/carrand_receiving_seals_v2.py')
    verification=(Reference 'ChatGPT/world_model/evidence/carrand_receiving_seal_verified_v3.json')
    diagnostic=(Reference 'ChatGPT/world_model/evidence/carrand_seal_admission_diagnostic_v1.json')
    retained_failures=@((Reference 'ChatGPT/world_model/evidence/carrand_receiving_seal_verified_v1.json'),(Reference 'ChatGPT/world_model/evidence/carrand_receiving_seal_verified_v2.json'))
    cells=26;features=6;native_protection_unchanged=$true;installed=$false;whole_source_or_glacial_stage_proven=$false
    scope=$verify.result.scope
})
Property $c.glacial_consumer_repair 'previous_candidate' $c.glacial_consumer_repair.candidate
$c.glacial_consumer_repair.candidate=$c.receiving_seal_migration.glacial_candidate
Property $c.glacial_consumer_repair 'receiving_seal_option' '--receiving-seal-contract requires the exact source signature, separate source mask and matching six-feature control pack; geometry-changing width/depth tuning is refused.'
$c.glacial_consumer_repair.scope='Prior floor/domain/full-width repairs retained. Opt-in C28 and glacial v14 carry a separate 26-cell receiving-only mask, leaving original protection active for native operations. Actual admission/profile/finalization passes on registered diagnostic windows. Current full terrain and all-3941-control export/integration remain.'
$c.data_retention.previous_audit=$c.data_retention.audit
$c.data_retention.audit=Reference 'ChatGPT/world_model/evidence/carrand_data_preservation_v5.json'
Property $c 'runtime_incident' ([ordered]@{
    evidence=(Reference 'ChatGPT/world_model/evidence/carrand_preservation_native_fault_v1.json')
    unresolved=$true
    scope='Read-only Python preservation audit exited before a report; Windows recorded python313.dll access violation 0xc0000005. No numerical run repeated. Independent .NET hashes passed. No cause attribution or runtime repair claimed.'
})
$c.blockers[6]='Full-stage current receiving-bed assembly remains. All 148 appended-link profiler footprints connect geometrically after the 26-cell receiving-only seal treatment; C28/glacial v14 source/consumer operators are verified but not installed or run end to end. Nine actual lone-stamp contacts require current summit safety, and complete original branch/parent corridors must be assessed beyond appended links.'
$c.next_work=@(
    'Diagnose the recorded Python access violation through bounded read-only runtime evidence before further numerical launches. Do not repeat the failed audit or attribute the fault to hardware without evidence; retain all successful scientific results and failed attempts.',
    'Use C28/glacial v14 only with the exact receiving-seal contract and source provenance. Expand the scoped six-feature pack to the complete receiving network with verified per-feature identities before full-stage production. Original native protection remains held; only the receiving operator uses the separate mask.',
    'Prove nine actual lone-stamp contacts against complete current post-fit mountain components. Three conservative-only contacts no longer intersect the actual appended-link profiler, but this does not establish whole-feature or summit clearance.',
    'Complete source coverage and whole-component range/mountain fits; carry accepted valley grading and dry-shore minima through current glacial, seam, interiors and integrity stages. Then verify actual final terrain joins, fine islands, separate water/bed identities and full-chain recovery.',
    'Finish subcell estuary/coastal interfaces, tailwater, current catchments, compatible forcing and independent per-lake/system water ledgers. No completed hydrology or all-plate readiness claimed.',
    'Before the next delivery compare all retained assets against preservation catalogue v5. Keep all failed, partial and superseded evidence; no independent backup has been verified.'
)
Write-New 'ChatGPT/world_model/profiles/carrand_system_contract_v57.json' $c
$url='C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/'
$paragraph="**Current Saral integration:** [Contract v57](<${url}profiles/carrand_system_contract_v57.json>) retains the accepted estuary/Falls/lake/island reader. All 148 appended tributary links have connected registered profiler footprints after a precisely bound 26-cell old-seal treatment. Opt-in C28/glacial v14 carry this mask only to the receiving operator; original native protection remains held. The source/consumer operator checks pass, while actual rebuilt terrain carving and nine lone-stamp summit checks remain. All 432 prior assets are unchanged (435 now catalogued). A later read-only Python audit crashed; the independent .NET hash audit passed, and the runtime cause remains unresolved. No visual decision is pending; full terrain and hydrology remain unfinished."
foreach ($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md')) {
    $path=Join-Path $world $name;$text=[IO.File]::ReadAllText($path,[Text.Encoding]::UTF8)
    if ([regex]::Matches($text,'\*\*Current Saral integration:\*\*[^\r\n]*').Count -ne 1) {throw "Current status missing: $name"}
    $text=[regex]::Replace($text,'\*\*Current Saral integration:\*\*[^\r\n]*',[Text.RegularExpressions.MatchEvaluator]{param($m) $paragraph})
    $text=$text.Replace('[integrity catalogue v3]','[integrity catalogue v5]').Replace('evidence/carrand_data_preservation_v3.json>','evidence/carrand_data_preservation_v5.json>')
    [IO.File]::WriteAllText($path,$text,[Text.UTF8Encoding]::new($false))
}
Append 'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md' @'


## SI-82: actual native footprints for all 148 appended links

Resumed from commit 3c0ce36 after the user's rollout-readiness question. The bounded survey uses the actual registered LP metric and glacial v12 U-profile function, with unchanged width/depth stations and original polylines subdivided to at most 0.125 km. It saves a unit-height response solely as an operator-footprint probe, never as terrain. All 148 child footprints are bounded, connected under eight-neighbour adjacency and overlap their parent profiles. There are 67,946 local grid cells across the retained windows. The broad conservative contact list narrows to 26 unique old-seal cells across six links. Their conditional treatment changes structural route counts from 142 to 148. No other hard-protected solid cell is in the measured appended-link footprint.

Nine links actually cross lone-stamp cells, down from twelve conservative flags; excluding the entire stamps leaves only 139 structural routes. The nine need current summit/topography proof. The survey does not establish final bed gradients, cardinal navigation, full-feature corridor safety or physical hydrology. All original geometry and author controls remain unchanged.

## SI-83: exact source and current-terrain eligibility

An independent producer rereads the original partition, lake labels and protection bytes for all 26 cells. Every cell is class 12, original lake ID zero, and protection byte exactly 1. The current v13 terrain reader confirms no accepted water, island, bank union or valley-grade control at those coordinates. The release union exactly matches the actual footprint and does not include the surrounding seal. An immutable contract binds all indices and an exact six-feature control NPZ/JSON pack with original whole-feature geometry and stations retained. This is a scoped consumer pack, not the completed all-3941-feature production export.

## SI-84: source-to-consumer implementation with native protection retained

Opt-in source candidate C28 attaches a separate receiving-seal field and contract signature. It leaves every original source field, including protection, unchanged. Native erosion and native glaciation still hold those cells. Glacial candidate v14 admits them only to the bound receiving control profile, requires matching source provenance and control bytes, full-width/receiving-bed modes, and unchanged depth/width scale factors. It refuses extra source protection bits, water conflicts, changed control/signature, missing receiving geometry or a current summit conflict. Finalization uses only the receiving-profile result on the selected cells and retains the remaining protected ground exactly.

Verification v3 exercises the source helper and actual glacial admission, profile and finalization statements on six registered windows. Every window supplies the complete six-feature pack, including overlaps. All 26 unique cells pass; source originals and the flag-off numerical result are exact. The height probes are deliberately diagnostic surfaces above the current bound receiving floors. They are not rebuilt Stage D terrain. The whole-source C28 entry is parsed but not executed, and neither candidate is installed or declared full-stage complete.

## SI-85: retained admission failures and verified correction

Verification v1 stops with a normal Python ValueError: the first admission guard requires every released cell to be a trunk centre, excluding legitimate profile flank cells. A new helper v2 and C28/glacial v14 require the actual receiving-only nearest-trunk profile footprint instead. Verification v2 still stops at admission. A separate read-only diagnostic confirms the six individual profiles cover their own selected cells, exposing the second cause: two windows overlap another selected link, while the verifier supplies only one feature but the correctly registered source mask includes both. Verification v3 supplies the full exact control pack and counts the unique union instead of duplicated local occurrences; it passes. No release cell or authored geometry was added during these corrections. Failed receipts, sources and C27/glacial v13 candidates remain preserved. Six bounded runs (survey, binding, two failures, diagnostic and final verification) used the unchanged serial one-CPU / 256 MiB / 120 s policy and ended with zero active processes.

## SI-86: read-only preservation audit native fault

The subsequent Python preservation audit intended to write catalogue v4 exits silently before issuing that file. The shell returns 1. Windows Application Error 1000 and WER 1001 record python.exe / python313.dll 3.13.9150.1013, exception 0xc0000005 at offset 0x0000000000091280, report 48ee3375-39eb-4a08-89b8-2991c92a22e1, at 18:08:49-50 local on 11 October. The process is terminal and no Python process remains. This is an observed access violation, with no established root cause; no hardware attribution, runtime repair or valid v4 audit is claimed. The incident is saved as carrand_preservation_native_fault_v1.json. No numerical run is repeated after the fault.

## SI-87: independent preservation check and remaining work

PowerShell/.NET catalogue v5 independently streams SHA256 and file lengths, checks stability during each read, and compares all 432 prior retained assets: all are unchanged. It inventories 435 assets totaling 181,789,975 bytes: 285 NPY/NPZ containers, 84 checkpoint blobs and 66 plates. All 435 prior/producer bindings match and both original input hashes match. This fallback verifies bytes and lengths; it does not newly inspect array headers or numerical semantics. Earlier header evidence still applies to unchanged files. The native-runtime cause remains unresolved, and independent backup or older world archives have not been newly verified.

Contract v57 records this proof scope and the runtime incident. Next complete a bounded read-only runtime diagnosis before further numerical launches; then source coverage, whole-component fitting and current summit checks, full receiving-network control export, and actual terrain-stage integration. Nine lone-stamp contacts and final real-elevation joins remain open. The 148 structural connections and diagnostic operator tests do not replace that proof. All accepted Carrand, Wuran, Osul and Saral levels, varying inland grades, Falls, islands, channels and estuary decisions remain fixed.
'@
Append 'ChatGPT/world_model/RUN_CONTROL.md' @'


## Receiving migration and audit-runtime incident, 11 October 2026

Contract v57 binds C28/glacial v14 and a separate 26-cell receiving-only seal mask. Native protection is not cleared globally. Only the exact matched receiving control pack may use the additional domain. The current six-feature pack and diagnostic operator evidence are not full-source or full-glacial completion. Continue through the existing serial supervisor and immutable checkpoints after the runtime diagnostic below.

The read-only Python preservation audit intended as v4 crashed before publication. Windows records python313.dll access violation 0xc0000005; evidence/carrand_preservation_native_fault_v1.json retains the observation. No cause is established and no process remains live. The independent PowerShell/.NET audit v5 passes all saved-file hashes and both original inputs, without retrying Python or changing its installation. This verifies retained data, not host stability. Diagnose the incident using bounded read-only evidence before more numerical launches. Do not automatically retry a failed generation, attribute the event to hardware, or replace the pinned runtime silently.
'@
'Recorded contract v57 and audit SI-82 through SI-87'
