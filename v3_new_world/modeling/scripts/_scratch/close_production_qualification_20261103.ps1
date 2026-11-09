$ErrorActionPreference='Stop'
throw 'SUPERSEDED: source contributing-area masks are diagnostic, not physical-bank guidance. Do not request their adoption. Close the holistic placement phase using its actual review and all retained evidence.'
$project=(Get-Item -LiteralPath $PSScriptRoot).Parent.Parent.Parent.Parent.FullName
$ev=Join-Path $project 'ChatGPT/world_model/evidence/LP_R04_20261025'
$scripts=Join-Path $project 'v3_new_world/modeling/scripts'
function Read-Json([string]$path) { Get-Content -LiteralPath $path -Raw | ConvertFrom-Json -AsHashtable -DateKind String }
function Hash([string]$path) { (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash.ToLowerInvariant() }
function Save-Json([string]$path,$value) { $value | ConvertTo-Json -Depth 90 | Set-Content -LiteralPath $path -Encoding utf8 }
$ledgerPath=Join-Path $ev 'repair25_approved_cycle_20261101.json'
$j=Read-Json $ledgerPath
$names=@('production_rectangular_qualification_20261103','production_cover_qualification_20261103','production_sparse_qualification_20261103','production_parent_fit_20261103','production_source_banks_20261103')
$ownerRows=@()
foreach ($name in $names) {
    $path=Join-Path $project "ChatGPT/world_model/evidence/${name}_owner.result.json"
    $r=Read-Json $path
    if ($r.accounting.active_processes -ne 0 -or $r.state -ne 'WORKER_EXITED') { throw "Unsuccessful or running owner: $name" }
    $row=@{result=$path;seconds=$r.elapsed_seconds;state=$r.state;active_processes=0;peak_memory_bytes=$r.accounting.reported_peak_job_memory_bytes}
    $ownerRows+=,$row
    if (@($j.owners | Where-Object { $_.result -eq $path }).Count -eq 0) {
        $j.owners+=,$row
        $j.new_owned_seconds+=$r.elapsed_seconds
    }
}
$parent=Read-Json (Join-Path $ev 'production_parent_fit_20261103/READBACK.json')
if ($parent.status -ne 'PARENT_MASK_NUMERICAL_CAPACITY_PASS_NOT_TERRAIN') { throw 'Missing parent numerical proof' }
$sourceDir=Join-Path $ev 'production_source_banks_20261103'
$source=Read-Json (Join-Path $sourceDir 'READBACK.json')
$view=Read-Json (Join-Path $sourceDir 'visual/READBACK.json')
if ((Hash (Join-Path $sourceDir 'contexts.npz')) -ne $source.payload_sha256) { throw 'Source context hash' }
if ((Hash (Join-Path $sourceDir 'visual/comparison.png')) -ne $view.plate_sha256) { throw 'Plate hash' }
$accepted=$j.profile_repair_review
if ((Hash (Join-Path $project $accepted.surface)) -ne $accepted.surface_sha256) { throw 'Accepted pilot changed' }
$control=$j.production_receiving_plan.single_grid_review
if ((Hash (Join-Path $ev 'production_single_support_20261103/read_support.npz')) -ne 'c8c908f70c3d9501005a62b53df70296f40ed9dbcdffb225d267b0ea8b701863') { throw 'Accepted control field changed' }
$review=@{status='PENDING_AUTHOR_SOURCE_LATERAL_CONTEXT_FIELD_REVIEW';surface='ChatGPT/world_model/evidence/LP_R04_20261025/production_source_banks_20261103/contexts.npz';surface_sha256=$source.payload_sha256;plate='ChatGPT/world_model/evidence/LP_R04_20261025/production_source_banks_20261103/visual/comparison.png';plate_sha256=$view.plate_sha256;scope='Local lateral context along existing approved source courses; no new source footprint, actual target bank coverage or terrain admission.'}
if (-not $j.production_receiving_plan.ContainsKey('source_lateral_context_review')) { $j.new_layouts+=1 }
$j.production_receiving_plan.source_lateral_context_review=$review
$j.production_receiving_plan.pending_decision='Review new source lateral-context field before adopting it as local receiving-bank guidance.'
$j.pending_decision=$j.production_receiving_plan.pending_decision
$j.active_owner_report=$null
$j.status='NUMERICAL_PARENT_CAPACITY_QUALIFIED; SOURCE_LATERAL_CONTEXT_FIELD_REVIEW_PENDING; NO_TERRAIN'
$j.production_receiving_plan.status=$j.status
$j.new_execution_seconds_charged=$j.new_owned_seconds+$j.unowned_failed_launch_seconds
$j.new_execution_seconds_remaining=$j.new_owned_seconds_cap-$j.new_execution_seconds_charged
$allow=$j.production_receiving_plan.proposed_completion_allowance
$allow.used_seconds=$j.new_execution_seconds_charged-$allow.execution_baseline_seconds
$allow.remaining_seconds=$j.new_execution_seconds_remaining
$allow.remaining_layouts=$j.layout_cap-($j.layout_baseline+$j.new_layouts)
$qualification=@{status=$j.status;owners=$ownerRows;parent_capacity=$parent;source_review=$review;accepted_pilot_unchanged=$true;accepted_control_field_unchanged=$true;actual_target_fit_qualified=$false;actual_bank_coverage_qualified=$false;physical_steps=0;terrain_attempts_added=0;layouts_added=1;production_code=(@{plains='l3_plains_stage_v100.py';source='l3_source_support_v27.py';inspector='_scratch/earth_source_inspection_20261031_v46.py'});remaining_seconds=$j.new_execution_seconds_remaining;remaining_layouts=$allow.remaining_layouts;remaining_context_attempts=$j.candidate_attempts_max-$j.candidate_attempts_used}
$qualPath=Join-Path $sourceDir 'QUALIFICATION.json'
if (Test-Path -LiteralPath $qualPath) { throw 'Fresh qualification close required' }
Save-Json $qualPath $qualification
# Exact scoped payload accounting. Existing document/ledger edits are not new
# file payloads under the already-established retention accounting policy.
$files=@()
$dirs=@('production_rectangular_qualification_20261103','_w_prq_20261103','production_cover_qualification_20261103','_w_pcq_20261103','production_sparse_qualification_20261103','_w_psq_20261103','production_parent_fit_20261103','_w_ppf_20261103','production_source_banks_20261103','_w_psb_20261103')
foreach ($name in $dirs) { $files+=Get-ChildItem -LiteralPath (Join-Path $ev $name) -File -Recurse }
foreach ($name in $names) { foreach ($suffix in @('.start.json','.result.json','.lock')) { $files+=Get-Item -LiteralPath (Join-Path $project "ChatGPT/world_model/evidence/${name}_owner$suffix") } }
$code=@('l3_plains_stage_v97.py','l3_plains_stage_v98.py','l3_plains_stage_v99.py','l3_plains_stage_v100.py','l3_source_support_v27.py','_scratch/earth_source_inspection_20261031_v46.py','_s12_patchers/make_plains_stage_v97.py','_s12_patchers/make_plains_stage_v98.py','_s12_patchers/make_plains_stage_v99.py','_s12_patchers/make_plains_stage_v100.py','_s12_patchers/make_source_support_v27.py','_s12_patchers/make_earth_source_inspection_v46.py','_scratch/production_rectangular_qualification_20261103.py','_scratch/production_cover_qualification_20261103.py','_scratch/production_sparse_qualification_20261103.py','_scratch/production_parent_fit_20261103.py','_scratch/production_source_banks_20261103.py','_scratch/close_production_qualification_20261103.ps1')
foreach ($name in $code) { $files+=Get-Item -LiteralPath (Join-Path $scripts $name) }
$files=@($files | Sort-Object FullName -Unique)
$rows=@($files | ForEach-Object { @{path=$_.FullName;bytes=$_.Length;sha256=(Hash $_.FullName)} })
$payload=[long](($rows | Measure-Object -Property bytes -Sum).Sum)
$invPath=Join-Path $sourceDir 'RETENTION.json'
if (Test-Path -LiteralPath $invPath) { throw 'Inventory already exists; refuse double charge' }
$inv=@{schema='scoped-new-payload-inventory-v1';written_utc=[DateTime]::UtcNow.ToString('o');files=$rows;payload_bytes_excluding_inventory=$payload;inventory_bytes=0;new_payload_bytes=$payload;new_file_count=$rows.Count+1;excluded='Unchanged inputs, prior inventories and existing-document/ledger rewrites.'}
for ($i=0;$i -lt 8;$i++) {
    Save-Json $invPath $inv
    $length=(Get-Item -LiteralPath $invPath).Length
    if ($length -eq $inv.inventory_bytes) { break }
    $inv.inventory_bytes=$length;$inv.new_payload_bytes=$payload+$length
}
if ((Get-Item -LiteralPath $invPath).Length -ne $inv.inventory_bytes) { throw 'Inventory size did not converge' }
$j.new_cycle_payload_bytes+=$inv.new_payload_bytes
$j.new_payload_inventories+=,$invPath
$allow.used_new_payload_bytes=$j.new_cycle_payload_bytes-$allow.output_baseline_bytes
$j.written_utc=[DateTime]::UtcNow.ToString('o')
Save-Json $ledgerPath $j
$retPath=Join-Path $project 'v3_new_world/modeling/registry/RESOURCE_RETENTION_STATE.json'
$ret=Read-Json $retPath
$ret.new_payload_bytes_since_audit+=$inv.new_payload_bytes
$free=[IO.DriveInfo]::new([IO.Path]::GetPathRoot($project)).AvailableFreeSpace
$ret.current_free_disk_bytes=$free
$ret.reconciled_run_records+=,@{inventory=$invPath;sha256=(Hash $invPath);new_payload_bytes=$inv.new_payload_bytes;new_file_count=$inv.new_file_count;written_utc=$j.written_utc}
Save-Json $retPath $ret
$peak=$ownerRows[3].peak_memory_bytes/1GB
$mins=$ownerRows[3].seconds/60
$balance=[TimeSpan]::FromSeconds($j.new_execution_seconds_remaining)
$current="**3 November — PARENT NUMERICAL CAPACITY QUALIFIED; NEW SOURCE LATERAL-CONTEXT FIELD REVIEW PENDING.** Accepted single-grid control field and pilot-as-evidence decision remain approved. F100 preserves the inherited equations/default/recovery checks; actual12.46M-node locator topology in the full47.43Mvalid frame passes numerical constraints/KKT/held checks ($([math]::Round($mins,2))min, $([math]::Round($peak,2))GiB peak). The locator is not a frozen geographic boundary. Source27 separates open mainstem flow from missing lateral context in the six accepted GIS footprints; new field/plate: production_source_banks_20261103/visual/comparison.png, SHA$($view.plate_sha256). Review only these new masks before adopting local bank guidance; no repeated source/control/grid/budget question. Actual target banks, source-guided fit, all-positive flow, morphology/no-copy and terrain remain gated. All$($j.owners.Count)owners stopped; remaining$([int]$balance.TotalHours)h$($balance.Minutes)m$($balance.Seconds)s, layouts$($j.layout_baseline+$j.new_layouts)/$($j.layout_cap), attempts$($j.candidate_attempts_used)/$($j.candidate_attempts_max). Canonical LP repair plan and repair25 ledger govern."
$pointers=@('prompts/CEAROI_SESSION_PRIMER.md','CEAROI_CURRENT_STATE_MANIFEST.md','AUTHOR_DECISION_QUEUE.md','ChatGPT/world_model/LP_CANDIDATE_FIRST_HANDOFF_2026-10-27.md','ChatGPT/world_model/LP_FINE_GIS_REPAIR_PROGRESS_2026-10-31.md')
foreach ($name in $pointers) {
    $path=Join-Path $project $name;$text=Get-Content -LiteralPath $path -Raw
    if (-not $text.StartsWith('**3 November — SINGLE-GRID CONTROL FIELD AUTHOR ACCEPTED.**')) { throw "Changed status pointer: $name" }
    $newline=$text.IndexOf("`n")
    [IO.File]::WriteAllText($path,$current+"`r`n"+$text.Substring($newline+1),[Text.UTF8Encoding]::new($false))
}
@{owners=$j.owners.Count;charged_seconds=$j.new_execution_seconds_charged;remaining_seconds=$j.new_execution_seconds_remaining;new_payload_bytes=$inv.new_payload_bytes;files=$inv.new_file_count;cycle_payload_bytes=$j.new_cycle_payload_bytes;since_audit_bytes=$ret.new_payload_bytes_since_audit;free_bytes=$free;layouts_used=$j.layout_baseline+$j.new_layouts;layout_cap=$j.layout_cap;plate_sha256=$view.plate_sha256;surface_sha256=$source.payload_sha256} | ConvertTo-Json
