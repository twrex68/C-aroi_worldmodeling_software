$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$enc=[Text.UTF8Encoding]::new($false);$cache=@{}
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json -AsHashtable}
function Ref($p){$f=Join-Path $taskRoot $p;if(!$cache.ContainsKey($f)){$cache[$f]=@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}};$cache[$f]}
function Check($r){$now=Ref $r.path;if($now.sha256 -ne $r.sha256 -or ($null -ne $r.bytes -and $now.bytes -ne $r.bytes)){throw ('Changed input '+$r.path)}}
function Write-New($p,$v){$s=[IO.File]::Open((Join-Path $taskRoot $p),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,$enc);try{$w.Write(($v|ConvertTo-Json -Depth 100))}finally{$w.Dispose()}}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/'
$names=@('source_plan')+@(1..9|ForEach-Object {'source_part_{0:D2}' -f $_})+@('source_verified','saddle_geometry')
$jobs=@();$controls=@{}
foreach($suffix in $names){
 $name='carrand_fit_region_143_'+$suffix+'_v1';$r=Read-Json ($e+$name+'.json')
 if(!$r.passed -or $r.accounting.active_processes -ne 0 -or $r.changed.Count -ne 0){throw ('Nonpassing job '+$name)}
 Check $r.result.control;$c=Read-Json $r.result.control.path;if(!$c.passed){throw 'Failed control'}
 $controls[$suffix]=$c;$jobs+=@{receipt=(Ref ($e+$name+'.json'));control=$r.result.control;seconds=$r.seconds;peak_memory_bytes=$r.accounting.reported_peak_job_memory_bytes;output_bytes=$r.final_output_bytes;checks=$c.checks.Count}
}
$source=$controls.source_verified;$geo=$controls.saddle_geometry;$plan=$controls.source_plan
if(!$source.complete_numeric_source_serialized -or $source.actual_growth_ownership_verified -or $source.full_driver_prepared -or $source.complete_source_cells -ne 3125178 -or $source.movable_source_cells -ne 1396881 -or $source.shared_prior_source_cells -ne 6045 -or $source.checks.Count -ne 695){throw 'Source standing differs'}
if($geo.saddle_heights_applied -or $geo.actual_growth_ownership_verified -or $geo.full_driver_prepared -or $geo.held_candidates -ne 13 -or $geo.shaped -ne 4 -or $geo.skipped.small -ne 8 -or $geo.skipped.no_flank -ne 1 -or $geo.checks.Count -ne 46 -or $geo.fields.Count -ne 118){throw 'Geometry standing differs'}
Check $source.payload;Check $geo.payload
$presPath=$e+'carrand_data_preservation_v35.json';$pres=Read-Json $presPath
if(!$pres.passed -or $pres.summary.asset_count -ne $pres.summary.matching_existing_binding){throw 'Preservation incomplete'}
foreach($r in @($pres.assets)+@($pres.original_inputs)){Check $r}
$resumePath=$e+'carrand_chain_hold_region143_source_v1_resumed.json';$resume=Read-Json $resumePath
if(!$resume.applied -or !$resume.same_controller_resumed -or $resume.worker_or_launcher_suspended){throw 'Northern controller not resumed'}
$chain=$e+'carrand_northern_growth_chain_v1';$start=Read-Json ($chain+'/START.json');$proc=Get-Process -Id $start.controller_pid -ErrorAction Stop
if($proc.StartTime.ToUniversalTime().Ticks -ne ([datetime]$resume.controller_start_utc).ToUniversalTime().Ticks){throw 'Controller identity changed'}
foreach($r in $start.sources){Check $r}
if((Test-Path -LiteralPath (Join-Path $taskRoot ($chain+'/STOPPED.json'))) -or (Test-Path -LiteralPath (Join-Path $taskRoot ($chain+'/COMPLETE.json')))){throw 'Chain terminal; refresh state'}
if(!(Test-Path -LiteralPath (Join-Path $taskRoot ($chain+'/STEP_020_START.json')))){throw 'Resumed controller did not advance'}
$lastFile=Get-ChildItem -LiteralPath (Join-Path $taskRoot $chain) -Filter 'STEP_*_RESULT.json' -File|Sort-Object Name|Select-Object -Last 1
$lastPath=$lastFile.FullName.Substring($taskRoot.Length+1).Replace('\','/');$last=Read-Json $lastPath
foreach($r in @($last.receipt,$last.control,$last.checkpoint,$last.commit,$last.parent_link)){Check $r}
$policyPath=$p+'carrand_northern_execution_policy_v3.json';$policy=Read-Json $policyPath
if($policy.limits.wall_seconds -ne 600 -or $policy.limits.cpu_count -ne 4 -or $policy.limits.memory_bytes -ne 12000000000 -or $policy.limits.output_bytes -ne 268435456 -or !$policy.serial_jobs -or $policy.automatic_retry){throw 'Execution policy differs'}
$finding=@{
 schema='carrand-region143-source-geometry-progress-v1';passed=$true;written_utc=[DateTime]::UtcNow.ToString('o')
 previous_goal_turn_classification='progress: region-12 full fine-grid replay, actual growth and exact checkpoint continuation committed as 5e0dde7'
 jobs=$jobs;successful_jobs=12;failed_jobs=0;execution_policy=(Ref $policyPath)
 source=@{control=$jobs[10].control;payload=$source.payload;native_bbox=$source.native_bbox;native_shape=$source.native_shape;complete_buffer_cells=$source.complete_source_cells;source_owned_cells=$source.movable_source_cells;tiles=$source.source_tiles.Count;parts=9;checks=$source.checks.Count;shared_prior_cells=$source.shared_prior_source_cells;shared_prior_fields=$source.shared_prior_fields.Count;fixed_water_cells=$source.fixed_water_cells;fixed_island_cells=$source.fixed_island_cells;complete_numeric_source_serialized=$true;source_ownership_stage=$source.source_ownership_stage;actual_growth_ownership_verified=$false}
 geometry=@{control=$jobs[11].control;payload=$geo.payload;held_candidates=$geo.held_candidates;shaped=$geo.shaped;skipped=$geo.skipped;shaped_global_labels=@(2,3,4,14);no_flank_global_label=12;retained_arrays=$geo.fields.Count;checks=$geo.checks.Count;alternate_context_bbox=$geo.alternate_context_bbox;original_driver_geometry_replayed=$true;alternate_context_exact=$true;saddle_heights_applied=$false;actual_growth_ownership_verified=$false;full_driver_prepared=$false}
 preservation=@{catalogue=(Ref $presPath);assets_verified=$pres.summary.asset_count;bytes=$pres.summary.bytes;originals_verified=2;stable_snapshot_through_northern_step=19;stable_region12_steps=2;all_assets_bound=$true;active_later_outputs_not_in_complete_snapshot=$true;independent_backup_verified=$false}
 controller=@{pid=$proc.Id;start_time_utc=$proc.StartTime.ToUniversalTime().ToString('o');observed_live=$true;latest_completed=$last.step;latest_result=(Ref $lastPath);hold=(Ref ($e+'carrand_chain_hold_region143_source_v1.json'));resume=(Ref $resumePath);active_sources_unchanged=$true;worker_or_launcher_interrupted=$false}
 terrain_complete=$false;whole_fits_complete=$false;hydrology_complete=$false;new_author_decision_required=$false
}
$findingPath=$e+'carrand_region143_source_progress_v1.json';Write-New $findingPath $finding
$contract=Read-Json ($p+'carrand_system_contract_v86.json');$contract.supersedes=Ref ($p+'carrand_system_contract_v86.json')
$contract.status='Region 143 complete pre-saddle source and original held-pass geometry verified. The 3,125,178-cell buffer has 1,396,881 source-owned cells; all shared prior source cells and physical controls pass. Thirteen held components retain four shaped layouts, eight small skips and one no-flank skip under original rules. All 118 geometry arrays replay exactly in a second enclosing rectangle. Saddle heights, coefficients, protection changes and actual erosion ownership remain unapplied. Northern growth resumed after step nineteen; regional growth, whole fits, final terrain and hydrology remain.'
$contract.region143_source_geometry_progress_v87=Ref $findingPath
$contract.next_work[0]='Confirm the original northern controller PID/start and terminal records and continue that same serial chain. Region 143 has complete pre-saddle source and exact original held geometry, not completed driver preparation: preserve original global seeded saddle/rim noise, prove complete nearest-range coefficient donors, apply original saddle heights and protection changes before upland preparation, and verify resulting growth membership/support. Keep original skips for eight tiny marks and label 12 without suitable flanks unless separately reviewed. Prepare region 121 and other outstanding fit dependencies with complete support. Region 12 remains at two of 300 raw steps with step three prepared. Resume each exact state only at a free serial boundary. Whole fits need complete grown memberships; final joins, terrain review and hydrology follow.'
Write-New ($p+'carrand_system_contract_v87.json') $contract
$status='**Current Saral integration:** [Contract v87](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v87.json>) records complete source and original mountain-pass geometry for Region 143: 3.13 million buffer cells, 695 source checks and 46 geometry checks pass. All 118 geometry arrays are retained and reproduce exactly in a second enclosing window. Saddle heights and actual erosion ownership still need preparation. Northern growth resumed after step nineteen; Region 12 remains at two steps. Remaining growth, whole fits, final terrain, review and hydrology remain.'
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md')){
 $file=Join-Path $taskRoot ('ChatGPT/world_model/'+$name);$text=[IO.File]::ReadAllText($file)
 if([regex]::Matches($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*').Count -ne 1){throw 'Current marker mismatch'}
 $text=[regex]::Replace($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',$status)
 $text=[regex]::Replace($text,'\[integrity catalogue v\d+\]\(<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v\d+\.json>\)','[integrity catalogue v35](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v35.json>)')
 if($name -eq 'HANDOFF_CARRAND_PILOT.md'){$text=[regex]::Replace($text,'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*','**Runtime follow-up:** Contract v87 / SI-210-213: original northern controller PID 51192 (start 2026-10-12T23:23:14.4074856Z) resumed after step nineteen and serial region-143 source/geometry proofs. Region 143 is not yet saddle-shaped or driver-prepared; Region 12 remains at two of 300 raw steps with step three prepared. Confirm process identity and terminal records before any numerical launch. The approved limit is 600 seconds per job, four cores, 12 decimal GB and 256 MiB output, serial, one attempt and no automatic retries. Catalogue v35 covers stable data through northern step nineteen and regional step two, plus region-143 source and geometry. Whole fits and final terrain remain.')}
 [IO.File]::WriteAllText($file,$text,$enc)
}
$audit=@"


## SI-210: complete region-143 source, with held-saddle work explicitly pending

The v1 regional source planner refused held-pass dependencies. Its preserved v2 successor admits them only with exact inventory bindings and complete padded support inside the source buffer; it does not apply saddle effects or assert final erosion ownership. The complete region-143 buffer is [1715,3174,4425,6567], 3,125,178 cells, including 1,396,881 initial source-owned cells. Seventy-two tiles exported in nine serial parts using the unchanged previously verified complete-context source reader. The measured first part passed before the remainder ran. All twelve numerical jobs in this slot passed without retry.

The independent source verifier passes all 695 checks: complete nonoverlapping coverage, exact initial source component, separate lake IDs, all current fixed controls, routing semantics and all twenty fields on every one of the 6,045 shared prior-source cells. The complete buffer contains 84,107 fixed water cells and zero break-island cells; none belong to the initial movable component. Other inherited fields depend on the already verified bound reader; no fresh whole C29 command replay is claimed. The dense source archive is $($source.payload.bytes) bytes. Source verification used $([math]::Round($jobs[10].seconds,3)) seconds and peak $($jobs[10].peak_memory_bytes) bytes. Source masks remain explicitly before D47 saddle release and crest holding.

## SI-211: original pass geometry, finite support and inherited skips

The original D47 pass_geometry function and supporting constants/functions are executed on the complete source buffer and again on the alternate enclosure [2123,2494,5394,5914]. Every component retains its exact global identity, complete 36-cell padded frame and all geometry values in both contexts; external pass effects are disjoint. All 46 checks pass. All 118 arrays are retained, including candidate/approach/crest/rim/spur masks, distances and control heights, and saved bytes are reloaded and checked. Original source fields remain unchanged.

Thirteen held candidates include four shaped layouts (global labels 2, 3, 4 and 14). Eight are smaller than the original 20-cell threshold, and label 12 has no suitable flank under the original routine. These are inherited skip rules, not repaired geography or a reason to invent approaches. All skipped metadata and masks are retained. Geometry used $([math]::Round($jobs[11].seconds,3)) seconds and peak $($jobs[11].peak_memory_bytes) bytes; its archive is $($geo.payload.bytes) bytes. This proves geometry only: seeded saddle heights, nearest-range coefficient donors, released approaches, held crests/spurs/rims and resulting actual growth ownership are still unapplied.

## SI-212: preservation and continued northern growth

Northern step nineteen finished normally in 248.299 seconds while only its orchestration shell was held. Catalogue v35 verifies all $($pres.summary.asset_count) bound assets / $($pres.summary.bytes) bytes, including all $($pres.summary.prior_assets_checked) preceding assets and both original inputs unchanged. It contains 1,049 array containers, 155 checkpoint blobs and 66 review images, through northern step nineteen and region-12 step two, plus the new regional source and geometry. No independent backup is asserted. The same controller PID/start resumed with unchanged pinned sources and advanced to step twenty. Later live output is outside this stable catalogue and is separately bound by the controller. The approved 600-second / four-core / 12-decimal-GB / 256-MiB policy remains in force; serial execution, one attempt and no automatic retries remain enforced.

## SI-213: next preparation boundary and remaining work

The next region-143 boundary requires original globally seeded pass-start and pass-rim fields, exact nearest-range coefficient donors, original saddle application before transient upland preparation, and fresh post-saddle ownership/support checks. Region 121 also has held-pass dependencies and remains unexported. Region 12 remains at two actual steps with step three prepared but unexecuted. Do not substitute pre-saddle masks or partial group statistics for complete evolved membership. Whole fits, final joins, shore/relief checks, author plates and hydrology remain. Contract v87 preserves all previous contract fields and records no new author geography approval.
"@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md'),$audit,$enc)
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/RUN_CONTROL.md'),"`n`n## 12 October evening: complete region-143 source and original pass geometry verified`n`nContract v87 / SI-210-213: 3,125,178 source-buffer cells and 118 held-pass geometry arrays retained. All 695 source checks and 46 geometry checks pass. Four of thirteen candidates have shaped geometry; eight small and one no-flank skip follow original rules. Saddle application and actual erosion ownership remain pending. Original northern controller resumed after step nineteen; Region 12 remains at two steps. Catalogue v35 verifies 1,270 assets / 4,703,500,626 bytes and original inputs. Policy: 600 seconds per job, four cores, 12 decimal GB, 256 MiB output, serial, one attempt, no automatic retry. Continue complete preparation and exact checkpointed evolution before whole fits, final terrain and hydrology.`n",$enc)
@{passed=$true;contract='v87';last_northern_completed=$last.step;region143_source_checks=$source.checks.Count;geometry_checks=$geo.checks.Count;assets=$pres.summary.asset_count}|ConvertTo-Json
