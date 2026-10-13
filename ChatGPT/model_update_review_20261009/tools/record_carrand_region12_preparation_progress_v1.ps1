$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$enc=[Text.UTF8Encoding]::new($false);$cache=@{}
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json -AsHashtable}
function Ref($p){$f=Join-Path $taskRoot $p;if(!$cache.ContainsKey($f)){$cache[$f]=@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}};$cache[$f]}
function Check($r){$now=Ref $r.path;if($now.sha256 -ne $r.sha256 -or ($null -ne $r.bytes -and $now.bytes -ne $r.bytes)){throw ('Changed input '+$r.path)}}
function Write-New($p,$v){$s=[IO.File]::Open((Join-Path $taskRoot $p),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,$enc);try{$w.Write(($v|ConvertTo-Json -Depth 100))}finally{$w.Dispose()}}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/'
$names=@();foreach($i in 1..5){$names+=('carrand_fit_region_012_context_part_{0:D2}_v1' -f $i)}
$names+=@('carrand_fit_region_012_context_verified_v1','carrand_fit_region_012_water_donors_v1','carrand_fit_region_012_water_donors_v2')
foreach($kind in @('fjord25','fjord8','fjord60','upland12','upland4','family12','family6','family3')){$names+='carrand_fit_region_012_noise_'+$kind+'_v1'}
$names+=@('carrand_fit_region_012_preparation_part_1_v1','carrand_fit_region_012_preparation_part_2_v1','carrand_fit_region_012_preparation_verified_v1')
$expectedFailures=@('carrand_fit_region_012_context_verified_v1','carrand_fit_region_012_water_donors_v1');$jobs=@();$controls=@{}
foreach($name in $names){
 $r=Read-Json ($e+$name+'.json');if($r.accounting.active_processes -ne 0 -or $r.changed.Count -ne 0 -or ($r.passed -eq ($name -in $expectedFailures))){throw ('Unexpected job standing: '+$name)}
 $control=$null
 if($r.result.control){Check $r.result.control;$c=Read-Json $r.result.control.path;$controls[$name]=$c;$control=$r.result.control;if($c.payload){Check $c.payload}}
 $jobs+=@{receipt=(Ref ($e+$name+'.json'));control=$control;passed=$r.passed;seconds=$r.seconds;peak_memory_bytes=$r.accounting.reported_peak_job_memory_bytes;output_bytes=$r.final_output_bytes}
}
$context=$controls.carrand_fit_region_012_context_verified_v1;$water=$controls.carrand_fit_region_012_water_donors_v2;$prep=$controls.carrand_fit_region_012_preparation_verified_v1
if(@($context.checks.Keys|Where-Object {!$context.checks[$_]}).Count -ne 1 -or $context.checks.all_needed_fjord_water_donors_inside_complete_context -or $context.missing_water_donor_cells -ne 10389){throw 'Context failure differs'}
$failed=Read-Json ($e+'carrand_fit_region_012_water_donors_v1.json');if($failed.result.error -notmatch "KeyError: 'bytes'"){throw 'Water metadata failure differs'}
if(!$water.passed -or $water.unproven_cells -ne 0 -or !$prep.passed -or !$prep.full_driver_prepared -or $prep.terrain_grown -or $prep.owned_cells -ne 1547312 -or $prep.movable_floor_cells -ne 27){throw 'Preparation proof mismatch'}
foreach($r in $prep.payloads.Values){Check $r}
$presPath=$e+'carrand_data_preservation_v33.json';$pres=Read-Json $presPath
if(!$pres.passed -or $pres.summary.asset_count -ne $pres.summary.matching_existing_binding){throw 'Preservation incomplete'}
foreach($r in @($pres.assets)+@($pres.original_inputs)){Check $r}
$resumePath=$e+'carrand_chain_hold_region12_context_v1_resumed.json';$resume=Read-Json $resumePath
if(!$resume.applied -or !$resume.same_controller_resumed -or $resume.worker_or_launcher_suspended){throw 'Controller not resumed'}
$chain=$e+'carrand_northern_growth_chain_v1';$start=Read-Json ($chain+'/START.json');$proc=Get-Process -Id $start.controller_pid -ErrorAction Stop
if($proc.StartTime.ToUniversalTime().Ticks -ne ([datetime]$resume.controller_start_utc).ToUniversalTime().Ticks){throw 'Controller identity changed'}
foreach($r in $start.sources){Check $r}
if((Test-Path -LiteralPath (Join-Path $taskRoot ($chain+'/STOPPED.json'))) -or (Test-Path -LiteralPath (Join-Path $taskRoot ($chain+'/COMPLETE.json')))){throw 'Chain terminal; refresh state'}
if(!(Test-Path -LiteralPath (Join-Path $taskRoot ($chain+'/STEP_016_START.json')))){throw 'Resumed controller did not advance'}
$lastFile=Get-ChildItem -LiteralPath (Join-Path $taskRoot $chain) -Filter 'STEP_*_RESULT.json' -File|Sort-Object Name|Select-Object -Last 1
$lastPath=$lastFile.FullName.Substring($taskRoot.Length+1).Replace('\','/');$last=Read-Json $lastPath
foreach($r in @($last.receipt,$last.control,$last.checkpoint,$last.commit,$last.parent_link)){Check $r}
$finding=@{
 schema='carrand-region12-preparation-progress-v1';passed=$true;written_utc=[DateTime]::UtcNow.ToString('o');previous_goal_turn_classification='progress: complete regional source and actual native support committed as 24b4436'
 jobs=$jobs;successful_jobs=@($jobs|Where-Object passed).Count;preserved_failed_jobs=2
 context=@{control=(Ref ($e+'carrand_fit_region_012_context_verified_v1.work/CARRAND_FIT_REGION_CONTEXT_VERIFIED_v1.json'));cells=5072848;ring_cells=832048;ring_tiles=40;ring_batches=5;original_failed_water_cells=10389;all_other_context_checks_passed=$true;whole_lones=28;whole_hills=284;original_failed_attempt_retained=$true}
 water_repair=@{control=(Ref ($e+'carrand_fit_region_012_water_donors_v2.work/CARRAND_FIT_REGION_WATER_DONORS_v2.json'));support_bbox=$water.water_support_bbox;extra_water_search_cells=$water.extra_sampled_cells;needed_cells=$water.needed_cells;minimum_donor_clearance_px=$water.minimum_donor_clearance_px;unproven_cells=0;source_arrays_reexported=$false;all_interior_edges_checked=$true}
 noise=@{fields=8;whole_sheet_cells_per_field=62029824;original_global_hash_and_normalization_exact=$true;all_shared_unit_noise_cells_exact=$true;chain_complete=(Ref ($e+'carrand_fit_region_012_noise_chain_v1/COMPLETE.json'))}
 preparation=@{control=(Ref ($e+'carrand_fit_region_012_preparation_verified_v1.work/CARRAND_FIT_REGION_PREPARATION_VERIFIED_v1.json'));checks=$prep.checks.Count;native_bbox=$prep.native_bbox;native_shape=$prep.native_shape;source_cells=$prep.source_cells;owned_cells=$prep.owned_cells;movable_floor_cells=27;fixed_water_cells=$prep.fixed_water_cells;fixed_island_cells=$prep.fixed_island_cells;primary_fields_replayed=6;payloads=$prep.payloads;upland_share=$prep.upland_share;inherited_tile_steps=$prep.inherited_tile_steps;full_driver_prepared=$true;fine_resampling_complete=$false;terrain_grown=$false}
 issues=@(
  @{finding='Initial nearest-water closure failed for 10,389 cells.';fix='Expanded only physical-water search by 384 native pixels, clipping to the sheet; positive clearance to all omitted edges certifies donors.';original_evidence=$jobs[5].receipt},
  @{finding='First water-repair worker expected bytes in an inherited partition reference that provides SHA256 only.';fix='New v2 validates the inherited SHA256 explicitly; v1 source and terminal failure preserved.';original_evidence=$jobs[6].receipt},
  @{finding='Preparation profile setup joined two extra-source paths because PowerShell concatenation grouped the array unexpectedly. No job or profile was created.';fix='Version 2 parenthesizes each path expression; original helper retained.';original_source=(Ref ($t+'prepare_carrand_fit_region_native_job_v1.ps1'));corrected_source=(Ref ($t+'prepare_carrand_fit_region_native_job_v2.ps1'))},
  @{finding='Native preparation carries 27 finite source-owned minimum-height constraints despite zero direct bank/valley controls in the dependency source plan.';fix='These source/datum constraints are preserved and verified; they must be conservatively propagated through finer resampling and original native return. Do not infer zero floors from bank-control counts.'}
 )
 preservation=@{catalogue=(Ref $presPath);assets_verified=$pres.summary.asset_count;bytes=$pres.summary.bytes;originals_verified=2;stable_snapshot_through_step=15;all_assets_bound=$true;active_later_outputs_not_in_complete_snapshot=$true;independent_backup_verified=$false}
 controller=@{pid=$proc.Id;start_time_utc=$proc.StartTime.ToUniversalTime().ToString('o');observed_live=$true;latest_completed=$last.step;latest_result=(Ref $lastPath);hold=(Ref ($e+'carrand_chain_hold_region12_context_v1.json'));resume=(Ref $resumePath);active_sources_unchanged=$true;worker_or_launcher_interrupted=$false}
 terrain_complete=$false;whole_fits_complete=$false;hydrology_complete=$false;new_author_decision_required=$false
}
$findingPath=$e+'carrand_region12_preparation_progress_v1.json';Write-New $findingPath $finding
$contract=Read-Json ($p+'carrand_system_contract_v84.json');$contract.supersedes=Ref ($p+'carrand_system_contract_v84.json')
$contract.status='Region-12 native D47 preparation is complete and verified: complete context, repaired nearest-water search, exact original full-sheet noise, both saved preparation halves and 32 independent checks. All six primary arrays replay exactly. Preserve 27 source-owned minimum-height constraints through later fine-grid resampling and native return. Northern raw growth resumed after step fifteen. Required additional growth, whole fits, final terrain and hydrology remain unfinished.'
$contract.region12_preparation_progress_v85=Ref $findingPath
$contract.next_work[0]='Confirm the original northern controller PID/start and terminal records; continue the same raw-growth chain through 300. At a free serial boundary, derive region-12 actual fine-grid geometry and resampling from its accepted native preparation [268,1748,4415,7257]. Carry exact selected ownership, fixed physical controls and all 27 finite native minimum-height constraints through conservative model bounds and original float32-return proof. Measure bounded resources/checkpoint recovery before any additional region growth. Reuse all saved source/context/noise/preparation arrays; do not rerun or invent whole fitting-group statistics. Then complete the other required fit dependencies and the remaining terrain/hydrology stages.'
Write-New ($p+'carrand_system_contract_v85.json') $contract
$status='**Current Saral integration:** [Contract v85](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v85.json>) records complete native driver preparation for dependency region 12. The wider nearest-water search is certified, all eight noise fields match their original full-sheet values, six primary arrays replay exactly, and 32 independent checks pass. Preserve all 27 native minimum-height constraints during finer-grid conversion. Northern raw growth is running. Additional growth, whole fits, final terrain, review and hydrology remain.'
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md')){
 $file=Join-Path $taskRoot ('ChatGPT/world_model/'+$name);$text=[IO.File]::ReadAllText($file)
 if([regex]::Matches($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*').Count -ne 1){throw 'Current marker mismatch'}
 $text=[regex]::Replace($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',$status)
 $text=[regex]::Replace($text,'\[integrity catalogue v\d+\]\(<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v\d+\.json>\)','[integrity catalogue v33](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v33.json>)')
 if($name -eq 'HANDOFF_CARRAND_PILOT.md'){$text=[regex]::Replace($text,'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*','**Runtime follow-up:** Contract v85 / SI-202–205: the original northern controller (PID 51192, created 2026-10-12T23:23:14.4074856Z) resumed after step fifteen and the serial region-12 preparation slot. Native preparation is verified; region-12 fine geometry/resampling and growth remain. Confirm the actual live process and STOPPED/COMPLETE/results before any numerical launch. Current policy remains 600 seconds / four cores / 12 decimal GB / 256 MiB, serial, one attempt and no automatic retries. Catalogue v33 covers stable data through step fifteen, all preparation arrays and retained failed attempts.')}
 [IO.File]::WriteAllText($file,$text,$enc)
}
$audit=@"


## SI-202: complete region-12 context; nearest-water gap and repair

Five serial exports saved the 832,048-cell outer context ring in 40 tiles. Combined with the earlier source, the native context holds 5,072,848 cells. Coverage, ownership, current water/island flags, finite Gaussian support, stamp-clock donors, whole footprints for 28 lones and 284 hills, and the original global stamp-density normalization all pass. The original water-donor check failed for 10,389 relevant cells; its minimum clearance was -64.485 native pixels. That failed control and its geometry payload remain unchanged.

The correction extends physical-water search only to [0,2228,3935,7737], independently querying 3,398,008 additional cells with the approved terrain reader. Existing context water flags remain exact. Every interior edge is checked; true sheet edges are excluded from omitted-cell distance. All 1,841,948 required upland/halo donor queries are now certified, minimum clearance 199.655 native pixels, zero unproven. The original source/context terrain is not re-exported or modified. Seven repair checks pass.

The first repair worker stopped ordinarily on KeyError: bytes: an inherited partition reference supplies SHA256 but not size. Version 2 explicitly validates that inherited SHA256. Preserve v1 code and its terminal failure; no native fault or retry of the same job occurred.

## SI-203: original full-sheet noise and actual native driver preparation

All eight original noise fields were evaluated over 62,029,824 native LP cells and saved on this context. Each complete raw field hash, global normalization, and every shared unit-noise cell matches the preserved northern proof exactly. The original D47 pre-growth arithmetic then runs on certified operands; physical water/island precedence and held-pass exclusion are checked before preparation. Both saved halves retain the actual 1480 by 2842 tile: 4,206,160 cells, with exactly 1,547,312 selected source-owned cells. Unrelated buffer cells are not added to growth ownership.

A separate process reproduces all six primary arrays exactly; independent verification passes 32 checks. It preserves 23,977 fixed water cells, 155 fixed islands, source reference heights, original ownership and all retained field hashes. The native prepared upland share is $($prep.upland_share), giving the inherited 300-step recipe and factor two. No ceiling clamp is invented before erosion; later fitting remains mandatory. Both NPZs are retained (29,407,421 and 20,545,151 bytes). No erosion or finer-grid resampling has run for region 12.

The first profile-setup command failed before creating a profile or numerical job because PowerShell concatenation combined two extra-source paths. Helper v2 parenthesizes each path; helper v1 is preserved. This is a setup error, separate from the two bounded failed jobs.

## SI-204: native minimum-height constraints must survive resampling

The accepted regional source contains 27 finite source-owned minimum-height constraints, all preserved by the native preparation. Earlier absence of direct bank/valley controls in the dependency map does not imply absence of source/datum constraints. The next region-12 step must derive actual model geometry, conservative model-cell bounds, and the original native return with its intermediate float32 rounding; then measure full-grid resources and exact checkpoint recovery. No permission to skip these constraints or use partial whole-group statistics follows from native preparation passing.

## SI-205: all arrays retained; original growth resumed

Nineteen bounded jobs ran in this preparation slot: seventeen successful and two preserved ordinary failures. The original northern step fifteen finished normally in 206.287 seconds while only its orchestration shell was held. Catalogue v33 verifies $($pres.summary.asset_count) assets / $($pres.summary.bytes) bytes: 968 array containers, 144 checkpoint blobs and 66 images, all producer-bound; all 1,122 prior assets and both original inputs remain exact. No independent backup is asserted. The same controller resumed and step sixteen started; its source bindings remain unchanged. Later live outputs are outside this stable catalogue and separately bound by the chain. Contract v85 adopts native preparation only; complete terrain and hydrology remain unfinished. No new author design decision is needed at this checkpoint.
"@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md'),$audit,$enc)
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/RUN_CONTROL.md'),"`n`n## 12 October evening: region-12 native driver preparation verified`n`nContract v85 / SI-202–205: complete context, expanded water-donor closure, eight exact full-sheet noise fields and both original D47 preparation halves pass. Thirty-two independent checks certify native preparation; preserve 27 source-owned minimum-height constraints in subsequent finer-grid conversion. Two bounded failures and one pre-job setup error are retained with fixes. Catalogue v33 verifies 1,178 assets and both originals through northern step fifteen. The same northern controller resumed; confirm its actual process identity and terminal records before any next numerical launch. Region-12 fine resampling, growth, whole fits and remaining terrain/hydrology remain.`n",$enc)
@{passed=$true;contract='v85';live_controller=$proc.Id;last_completed=$last.step;retained_assets=$pres.summary.asset_count;preparation_checks=$prep.checks.Count;native_floor_cells=27}|ConvertTo-Json
