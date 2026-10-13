$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$enc=[Text.UTF8Encoding]::new($false);$cache=@{}
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json -AsHashtable}
function Ref($p){$f=Join-Path $taskRoot $p;if(!$cache.ContainsKey($f)){$cache[$f]=@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}};$cache[$f]}
function Check($r){$now=Ref $r.path;if($now.sha256 -ne $r.sha256 -or ($null -ne $r.bytes -and $now.bytes -ne $r.bytes)){throw ('Changed input '+$r.path)}}
function Write-New($p,$v){$s=[IO.File]::Open((Join-Path $taskRoot $p),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,$enc);try{$w.Write(($v|ConvertTo-Json -Depth 100))}finally{$w.Dispose()}}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/'
$names=@('saddle_noise_start12','saddle_noise_start6','saddle_noise_start3','saddle_noise_rim6','saddle_donors','saddles_applied','saddles_verified')
$jobs=@();$controls=@{}
foreach($suffix in $names){
 $name='carrand_fit_region_143_'+$suffix+'_v1';$r=Read-Json ($e+$name+'.json')
 if(!$r.passed -or $r.accounting.active_processes -ne 0 -or $r.changed.Count -ne 0){throw ('Nonpassing job '+$name)}
 Check $r.result.control;$c=Read-Json $r.result.control.path;if(!$c.passed){throw 'Failed control'}
 if($c.payload){Check $c.payload};if($c.witness){Check $c.witness}
 $controls[$suffix]=$c;$jobs+=@{receipt=(Ref ($e+$name+'.json'));control=$r.result.control;seconds=$r.seconds;peak_memory_bytes=$r.accounting.reported_peak_job_memory_bytes;output_bytes=$r.final_output_bytes;checks=$c.checks.Count}
}
$applied=$controls.saddles_applied;$verified=$controls.saddles_verified;$donors=$controls.saddle_donors
if(!$verified.saddle_application_verified -or !$verified.post_saddle_component_closure_verified -or $verified.actual_growth_ownership_verified -or $verified.full_driver_prepared -or $verified.checks.Count -ne 54 -or $applied.checks.Count -ne 30 -or $applied.fields.Count -ne 27){throw 'Saddle proof standing differs'}
if($donors.donor_queries -ne 2500 -or $verified.counts.post_saddle_selected -ne 1399172 -or $verified.counts.ps_spur -ne 209 -or $verified.counts.ps_crest -ne 295 -or $verified.counts.ps_uzone -ne 5168){throw 'Saddle counts differ'}
$presPath=$e+'carrand_data_preservation_v36.json';$pres=Read-Json $presPath
if(!$pres.passed -or $pres.summary.asset_count -ne $pres.summary.matching_existing_binding){throw 'Preservation incomplete'}
foreach($r in @($pres.assets)+@($pres.original_inputs)){Check $r}
$resumePath=$e+'carrand_chain_hold_region143_saddles_v1_resumed.json';$resume=Read-Json $resumePath
if(!$resume.applied -or !$resume.same_controller_resumed -or $resume.worker_or_launcher_suspended){throw 'Northern controller not resumed'}
$chain=$e+'carrand_northern_growth_chain_v1';$start=Read-Json ($chain+'/START.json');$proc=Get-Process -Id $start.controller_pid -ErrorAction Stop
if($proc.StartTime.ToUniversalTime().Ticks -ne ([datetime]$resume.controller_start_utc).ToUniversalTime().Ticks){throw 'Controller identity changed'}
foreach($r in $start.sources){Check $r}
if((Test-Path -LiteralPath (Join-Path $taskRoot ($chain+'/STOPPED.json'))) -or (Test-Path -LiteralPath (Join-Path $taskRoot ($chain+'/COMPLETE.json')))){throw 'Chain terminal; refresh state'}
if(!(Test-Path -LiteralPath (Join-Path $taskRoot ($chain+'/STEP_022_START.json')))){throw 'Resumed controller did not advance'}
$lastFile=Get-ChildItem -LiteralPath (Join-Path $taskRoot $chain) -Filter 'STEP_*_RESULT.json' -File|Sort-Object Name|Select-Object -Last 1
$lastPath=$lastFile.FullName.Substring($taskRoot.Length+1).Replace('\','/');$last=Read-Json $lastPath
foreach($r in @($last.receipt,$last.control,$last.checkpoint,$last.commit,$last.parent_link)){Check $r}
$finding=@{
 schema='carrand-region143-saddle-progress-v1';passed=$true;written_utc=[DateTime]::UtcNow.ToString('o')
 previous_goal_turn_classification='progress: complete region-143 source, original held-pass geometry and retained evidence committed as 347d4af'
 jobs=$jobs;successful_jobs=7;failed_jobs=0;execution_policy=(Ref ($p+'carrand_northern_execution_policy_v3.json'))
 documentation_setup_issue='A delivery-helper patch initially expected old helper names after the new file had already been renamed. The patch refused without changes; it was corrected against the actual copied text before any helper execution. No numerical job or saved result was affected.'
 noise=@{original_global_cells=62029824;fields=4;start_driver_dtype='float32';rim_driver_dtype='float64';raw_and_normalized_support_retained=$true;full_field_hashes_and_moments_retained=$true;local_normalization=$false;measured_first_job=$jobs[0]}
 donors=@{control=$jobs[4].control;payload=$donors.payload;queries=$donors.donor_queries;minimum_omitted_clearance_pixels=$donors.minimum_omitted_clearance_pixels;minimum_alternate_clearance_pixels=$donors.minimum_alternate_clearance_pixels;independent_nearest_distance_verified=$true;exact_ties_in_alternate_context=$true;original_range_fallback_inactive=$true}
 application=@{control=$jobs[5].control;payload=$applied.payload;retained_arrays=$applied.fields.Count;native_bbox=$applied.native_bbox;counts=$applied.counts;original_saddle_block_sha256=$applied.execution.original_block_sha256;original_arithmetic_unmodified=$true;saddle_heights_applied=$true;fixed_controls_and_native_floors_preserved=$true}
 verification=@{control=$jobs[6].control;witness=$verified.witness;checks=$verified.checks.Count;exact_alternate_context_replay=$true;independent_start_formula_and_crest_heights=$true;independent_post_saddle_component_selection=$true;post_saddle_component_closure_verified=$true;actual_growth_ownership_verified=$false;full_driver_prepared=$false}
 preservation=@{catalogue=(Ref $presPath);assets_verified=$pres.summary.asset_count;bytes=$pres.summary.bytes;originals_verified=2;stable_snapshot_through_northern_step=21;stable_region12_steps=2;all_assets_bound=$true;active_later_outputs_not_in_complete_snapshot=$true;independent_backup_verified=$false}
 controller=@{pid=$proc.Id;start_time_utc=$proc.StartTime.ToUniversalTime().ToString('o');observed_live=$true;latest_completed=$last.step;latest_result=(Ref $lastPath);hold=(Ref ($e+'carrand_chain_hold_region143_saddles_v1.json'));resume=(Ref $resumePath);active_sources_unchanged=$true;worker_or_launcher_interrupted=$false}
 terrain_complete=$false;whole_fits_complete=$false;hydrology_complete=$false;new_author_decision_required=$false
}
$findingPath=$e+'carrand_region143_saddle_progress_v1.json';Write-New $findingPath $finding
$contract=Read-Json ($p+'carrand_system_contract_v87.json');$contract.supersedes=Ref ($p+'carrand_system_contract_v87.json')
$contract.status='Region 143 original saddle heights and slope controls applied and independently verified. Four original globally normalized noise fields and all 2,500 nearest-range donors are retained. Unedited D47 saddle arithmetic releases 2,500 approaches, holds 295 crest cells and 209 spur/rim cells, and fades uplift on 5,168 margin cells. The selected post-saddle component contains 1,399,172 movable cells and is fully enclosed. All 54 independent checks pass. Remaining transient preparation, final erosion ownership/fine-grid conversion, regional evolution, whole fits and final terrain/hydrology remain. Northern growth resumed after step twenty-one.'
$contract.region143_saddle_progress_v88=Ref $findingPath
$contract.next_work[0]='Confirm the original northern controller PID/start and terminal records and keep that same chain serial. Carry the verified region-143 saddle output into complete transient driver preparation: overlay changed source fields and held/released masks before evaluating upland donors, Gaussian context and regional maxima, preserve original pass masks for later fits/ramp/proofs, verify final erosion ownership and native/fine conversion, then measure growth/recovery. Do not reuse the pre-saddle ownership count. Region 121 still needs complete source and saddle preparation; remaining fitting dependencies also need complete evolution. Region 12 remains at two of 300 raw steps with step three prepared. Advance exact checkpoints only in free serial slots. Whole fits, final joins, terrain review and hydrology follow complete grown memberships.'
Write-New ($p+'carrand_system_contract_v88.json') $contract
$status='**Current Saral integration:** [Contract v88](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v88.json>) records applied and independently verified mountain saddles for Region 143. Original texture fields and all 2,500 mountain donors are preserved; 54 independent checks pass, including exact replay in a second window, held crest heights, shore constraints and complete post-saddle membership. The selected component has 1,399,172 movable cells. Northern growth resumed after step twenty-one. Later preparation, remaining growth, whole fits, final terrain, review and hydrology remain.'
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md')){
 $file=Join-Path $taskRoot ('ChatGPT/world_model/'+$name);$text=[IO.File]::ReadAllText($file)
 if([regex]::Matches($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*').Count -ne 1){throw 'Current marker mismatch'}
 $text=[regex]::Replace($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',$status)
 $text=[regex]::Replace($text,'\[integrity catalogue v\d+\]\(<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v\d+\.json>\)','[integrity catalogue v36](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/evidence/carrand_data_preservation_v36.json>)')
 if($name -eq 'HANDOFF_CARRAND_PILOT.md'){$text=[regex]::Replace($text,'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*','**Runtime follow-up:** Contract v88 / SI-214-217: original northern controller PID 51192 (start 2026-10-12T23:23:14.4074856Z) resumed after step twenty-one and serial region-143 saddle application/verification. Region 143 has complete post-saddle membership, but later transient preparation, final growth ownership and the fine-grid proof remain. Region 12 remains at two of 300 raw steps with step three prepared. Confirm process identity and terminal records before numerical launches. Limits remain 600 seconds, four cores, 12 decimal GB and 256 MiB per job, serial, one attempt and no automatic retries. Catalogue v36 covers stable data through northern step twenty-one, regional step two and all new saddle fields. Whole fits and final terrain remain.')}
 [IO.File]::WriteAllText($file,$text,$enc)
}
$audit=@"


## SI-214: original seeded saddle operands and complete range donors

The four original LP pass-noise calls were evaluated over all 62,029,824 cells. Pass starts retain the original float32 cast before normalization at 12, 6 and 3 km; the 6 km rim uses the original float64 cast and moments. Raw float32 and cast-correct normalized support are saved, with whole-field hashes, exact moments, seeds and source bindings. The first measured call used $([math]::Round($jobs[0].seconds,3)) seconds, peak $($jobs[0].peak_memory_bytes) bytes; all remaining calls ran serially after it passed. No cropped normalization or new seed was introduced.

Every one of the 2,500 released-approach cells has a certified original range donor. Local range-source existence proves the global fallback is inactive. An independent KD-tree agrees on every nearest distance, and EDT reproduces every chosen donor and tie in the alternate enclosure. Minimum omitted-donor separation is $($donors.minimum_omitted_clearance_pixels) pixels on the full source buffer and $($donors.minimum_alternate_clearance_pixels) pixels on the smaller enclosure. All donor coordinates and original K, diffusion, accumulation and family values are retained.

## SI-215: actual saddle heights, held ridges and approach grading

The original D47 saddle block executes with its arithmetic statements unmodified. The noise adapter changes storage extent only: it supplies exact raw saved values and the original whole-sheet mean/std at the original cast boundary. Original pass geometry and nearest-range lookup run on complete certified support. The resulting 27 arrays retain start heights, ceilings, uplift and erosion coefficients, source family, protection/outlet fields, pass masks, approach weights, selected component and each shaped start surface.

All 30 application checks pass. There are 2,500 released approach cells, 295 held crest cells, 209 held spur/rim cells and 5,168 margin cells with faded uplift. The affected component remains one fully enclosed region: 1,396,881 initial source-owned cells plus 2,500 released cells minus 209 held spur/rim cells gives 1,399,172 selected cells. Original fixed physical values, water routing and all existing native shore constraints remain exact or above their floor. Application used $([math]::Round($jobs[5].seconds,3)) seconds and peak $($jobs[5].peak_memory_bytes) bytes; the retained output archive is $($applied.payload.bytes) bytes. No fitting, erosion or new geography approval is implied.

## SI-216: independent replay and post-saddle closure

Fresh verification runs the unedited original saddle block in the previously proven alternate enclosure and matches all fifteen output fields exactly. Separately, retained normalized texture operands reproduce each pass start formula, and every held crest equals its recorded control height. A Euclidean radius-four disk dilation independently reconstructs the selected connected component; every newly selected cell is a released approach and every removed source cell is a held spur/rim. All 54 checks pass. The packed independent membership witness is retained. Verification used $([math]::Round($jobs[6].seconds,3)) seconds and peak $($jobs[6].peak_memory_bytes) bytes. Full driver preparation and final erosion ownership remain explicitly false: the later transient preparation and fine-grid conversion must consume these actual saddle fields first.

## SI-217: preservation, continuation and next terrain boundary

All seven numerical jobs passed without failure or retry. Northern step twenty-one finished normally in 182.201 seconds while only the orchestration shell was held. Catalogue v36 verifies $($pres.summary.asset_count) assets / $($pres.summary.bytes) bytes, all $($pres.summary.prior_assets_checked) prior assets and both original inputs unchanged. It includes 1,056 array containers, 159 checkpoint blobs and 66 review images, through northern step twenty-one, region-12 step two and the new saddle fields. This is integrity preservation, not a verified independent backup. The same northern controller resumed and started step twenty-two with unchanged pinned sources.

A delivery-helper patch initially expected old helper names after the copied file was renamed; the patch refused without changes. Correcting its context resolved the setup issue before helper execution. No numerical job or saved result was affected.

Carry the applied saddle fields and masks into the subsequent transient preparation, including changed upland donors, complete Gaussian support and any affected global group maxima. Preserve pass masks for later fits, ramp and route proofs. Region 121 and other fit dependencies remain; Region 12 still has 298 raw steps remaining. Whole fits require complete grown memberships. Contract v88 retains all previous contract fields; remaining joins, terrain review and hydrology stay open. No author question is required for this existing numerical recipe.
"@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md'),$audit,$enc)
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/RUN_CONTROL.md'),"`n`n## 12 October evening: Region 143 saddle heights and slopes applied and verified`n`nContract v88 / SI-214-217: original full-sheet pass textures, 2,500 certified mountain donors and the unedited saddle block produce 1,399,172 post-saddle selected cells. All 30 application checks and 54 independent checks pass. Fixed water and shore constraints remain preserved. Catalogue v36 verifies 1,281 assets / 5,132,773,726 bytes. The same northern controller resumed after step twenty-one. Continue complete transient preparation with the new held/released masks, then final ownership/fine-grid proofs and exact checkpointed growth. Other fit dependencies, whole fits, final terrain and hydrology remain. Scoped policy stays 600 seconds / four cores / 12 decimal GB / 256 MiB, serial, one attempt, no automatic retries.`n",$enc)
@{passed=$true;contract='v88';last_northern_completed=$last.step;independent_checks=$verified.checks.Count;post_saddle_selected=$verified.counts.post_saddle_selected;assets=$pres.summary.asset_count}|ConvertTo-Json
