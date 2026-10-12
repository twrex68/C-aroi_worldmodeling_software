$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$enc=[Text.UTF8Encoding]::new($false);$cache=@{}
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json -AsHashtable}
function Ref($p){$f=Join-Path $taskRoot $p;if(!$cache.ContainsKey($f)){$cache[$f]=@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}};$cache[$f]}
function Check($r){$now=Ref $r.path;if($now.sha256 -ne $r.sha256 -or ($null -ne $r.bytes -and $now.bytes -ne $r.bytes)){throw ('Changed saved input '+$r.path)}}
function Write-New($p,$v){$s=[IO.File]::Open((Join-Path $taskRoot $p),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,$enc);try{$w.Write(($v|ConvertTo-Json -Depth 100))}finally{$w.Dispose()}}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/';$d='ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_mountain_lem_v47_saral.py'
$pres=Read-Json ($e+'carrand_data_preservation_v29.json');if(!$pres.passed){throw 'Previous catalogue failed'}
foreach($r in @($pres.assets)+@($pres.original_inputs)){Check $r}
$chain=$e+'carrand_northern_growth_chain_v1';$start=Read-Json ($chain+'/START.json');$process=Get-Process -Id $start.controller_pid -ErrorAction Stop
if((Test-Path -LiteralPath (Join-Path $taskRoot ($chain+'/STOPPED.json'))) -or (Test-Path -LiteralPath (Join-Path $taskRoot ($chain+'/COMPLETE.json')))){throw 'Chain is terminal; refresh the continuation before recording a live snapshot'}
$results=@(Get-ChildItem -LiteralPath (Join-Path $taskRoot $chain) -Filter 'STEP_*_RESULT.json' -File|Sort-Object Name)
if(!$results.Count){throw 'At least one controller result required'}
$finished=@();foreach($f in $results){
 $rel=$f.FullName.Substring($taskRoot.Length+1).Replace('\','/');$r=Read-Json $rel
 foreach($ref in @($r.receipt,$r.control,$r.checkpoint,$r.commit,$r.parent_link)){Check $ref}
 $receipt=Read-Json $r.receipt.path;if(!$r.passed -or !$receipt.passed -or $receipt.accounting.active_processes -ne 0){throw 'Completed chain result invalid'}
 $finished+=@{step=$r.step;result=(Ref $rel);receipt=$r.receipt;control=$r.control;checkpoint=$r.checkpoint;native_floor_margin_min_m=$r.native_floor_margin_min_m}
}
$fullPath=$e+'carrand_full_fit_support_v1.work/CARRAND_FULL_FIT_SUPPORT_v1.json';$full=Read-Json $fullPath
$nativePath=$e+'carrand_native_preparation_verified_v1.work/CARRAND_NATIVE_PREPARATION_VERIFIED_v1.json';$native=Read-Json $nativePath
if(!$full.passed -or !$native.passed){throw 'Support/preparation evidence failed'}
$box=$native.native_bbox;$inside=@();$outside=@()
foreach($g in $full.selected_group_records){$b=$g.bbox;if($b[0] -ge $box[0] -and $b[1] -le $box[1] -and $b[2] -ge $box[2] -and $b[3] -le $box[3]){$inside+=$g.group}else{$outside+=$g.group}}
if($inside.Count -ne 14 -or $outside.Count -ne 37 -or $full.selected_group_records.Count -ne 51){throw 'Fit containment observation changed'}
$sources=@((Ref ($t+'carrand_native_return_v1.py')),(Ref ($t+'verify_carrand_return_rounding_v1.py')),(Ref ($t+'build_carrand_native_raw_growth_v1.py')),(Ref ($t+'verify_carrand_native_raw_growth_v1.py')),(Ref ($t+'prepare_carrand_native_return_v1.ps1')))
$finding=@{
 schema='carrand-postgrowth-readiness-v1';written_utc=[DateTime]::UtcNow.ToString('o');passed=$true
 scope='Source-only readiness and committed-checkpoint audit while serial growth continues. New numerical return adapters have syntax/source checks only; numerical verification is queued, not passed.'
 previous_goal_turn_classification='progress: resource policy, two real full growth steps, recovery, segmentation proof and live serial continuation were delivered.'
 live_controller=@{pid=$process.Id;start_time_utc=$process.StartTime.ToUniversalTime().ToString('o');observed_live=$true;start_record=(Ref ($chain+'/START.json'));completed_at_snapshot=$finished[-1].step}
 completed_chain_results=$finished
 preservation=@{prior_catalogue=(Ref ($e+'carrand_data_preservation_v29.json'));prior_assets_reverified=$pres.assets.Count;original_inputs_reverified=$pres.original_inputs.Count;prior_bytes_unchanged=$true;active_work_excluded_from_complete_inventory=$true;reason='Do not scan or certify an evolving output directory as a complete retention snapshot. Completed chain checkpoint references are separately checked above.'}
 original_return=@{driver=(Ref $d);source_lines=@(1288,1291);ast_statements=6;precision_order=@('float64 checkpoint','float32 engine delivery','float64 Gaussian','float64 linear interpolation','float32 native result');finding='Earlier full-step/native-floor checks filtered the float64 checkpoint directly, omitting the original engine-delivery float32 rounding. Exact raw checkpoints are unaffected; certify the full original return before native publication.';current_input_arrays_changed=$false;current_growth_recipe_changed=$false;numerical_proof_complete=$false;queued_profile=(Ref ($p+'carrand_return_rounding_verified_v1.json'))}
 whole_fit_support=@{evidence=(Ref $fullPath);native_preparation=(Ref $nativePath);current_tile_bbox=$box;required_transitive_groups=$full.transitive_groups;required_group_count=51;source_group_cells=$full.complete_group_cells;complete_group_bbox=$full.complete_group_bbox;groups_bbox_contained=$inside;groups_extending_outside=$outside;standing='Bounding-box containment is only an exclusion check. It is not proof that all fit members are owned or grown. All actual prepared-domain memberships, raw states and operator supports still need verification.'}
 candidate_sources=$sources
 required_stage_order=@(
  @{stage='exact-return-proof';status='prepared, not numerically executed';requirement='Run the queued limiting-surface proof with both float32 casts. Every positive-weight movable contributor must be bounded; held contributions remain exact.'},
  @{stage='finish-raw-growth';status='running';requirement='Complete inherited steps through 300, preserving every exact state and ledger; stop on any failed gate.'},
  @{stage='native-raw-return';status='producer and independent verifier prepared, not run';requirement='Use the original driver AST return, assemble owned cells only, preserve held native heights, and compare every returned cell independently in column strips.'},
  @{stage='whole-fit-dependency-closure';status='incomplete';requirement='Complete all actual prepared-domain fit groups and required neighbouring raw states. Do not use held background or cropped partial means as grown group statistics.'},
  @{stage='whole-driver-fits';status='not implemented for complete system';requirement='Preserve original order: range/margin envelope, upland means and peak/fallback/local fits, neighbouring plateau-stamp carry, lones, ordinary/plateau hills, active passes, prominence cones, soft ceilings and final guards. Validate all shore floors after every potentially lowering transform; resolve conflicts inside fitting, not by a final height patch.'},
  @{stage='remaining-terrain-pipeline';status='incomplete';requirement='Complete seam/glacial/plain/interior/integrity and accepted bed/water/design carry with separate lake IDs, open channel, islands, variable shore grades and final terrain joins. Prove all author-ruling and model gates at complete-system scope.'},
  @{stage='review-and-hydrology';status='incomplete';requirement='Present necessary terrain plates for author decisions, then validate catchments, forcing, individual lake/system ledgers, hydraulic capacity and carving reuse on remaining plates.'}
 )
 terrain_complete=$false;hydrology_complete=$false;new_execution_approval_required=$false
}
Write-New ($e+'carrand_postgrowth_readiness_v1.json') $finding
$contract=Read-Json ($p+'carrand_system_contract_v80.json');$contract.supersedes=Ref ($p+'carrand_system_contract_v80.json')
$contract.status='Serial full northern raw growth continues. Original native-return precision omission identified in previous checks; exact return producer and independent verifier are prepared but await numerical proof and complete growth. Whole fitting requires complete neighbouring groups, not the northern crop. No raw checkpoint or growth input changed. Full terrain and hydrology remain unfinished.'
$contract.postgrowth_readiness_v81=Ref ($e+'carrand_postgrowth_readiness_v1.json')
$contract.next_work[0]='Inspect the live controller handle and chain terminal/result records before any launch. Continue the existing pinned raw-growth chain without duplicating it. At the next free serial slot, run the exact float32-delivery return-floor proof; original checks omitted that cast. After all 300 raw steps pass, build and independently verify native raw return, then complete all neighbouring fit memberships/raw states and full fitting support. No cropped whole-group fits or post-hoc shore clamp. Existing execution authorization remains sufficient for the scoped prepared proof.'
Write-New ($p+'carrand_system_contract_v81.json') $contract
$status='**Current Saral integration:** [Contract v81](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v81.json>) records the continuing serial northern raw-growth chain and preparation of the exact native-return stage. Earlier shoreline-return checks omitted the original intermediate float32 delivery; the corrected source adapter and independent verifier are prepared, with numerical proof pending. Raw checkpoints and growth inputs are unchanged. Whole fits require complete neighbouring groups; final terrain, review and hydrology remain.'
foreach($name in @('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md')){
 $file=Join-Path $taskRoot ('ChatGPT/world_model/'+$name);$text=[IO.File]::ReadAllText($file)
 if([regex]::Matches($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*').Count -ne 1){throw 'Current marker mismatch'}
 $text=[regex]::Replace($text,'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',$status)
 if($name -eq 'HANDOFF_CARRAND_PILOT.md'){$text=[regex]::Replace($text,'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*','**Runtime follow-up:** Contract v81 / SI-190–192: the pinned controller remains the live progress authority. Observe its actual process handle, then inspect per-step results or STOPPED/COMPLETE before launching anything. No second numerical job may overlap it. Exact float32-delivery return proof is queued; its source-only preparation is not a passed numerical check. Raw state recovery remains exact. Whole-fit dependency support extends beyond the northern tile. Current policy remains 600 seconds / four cores / 12 decimal GB / 256 MiB, serial and no automatic retries.')}
 [IO.File]::WriteAllText($file,$text,$enc)
}
$audit=@"


## SI-190: original native-return precision sequence recovered

Source inspection of D47 _tile_job lines 1288–1291 found that _grow returns float32 before the Gaussian promotes it back to float64. Previous fine-floor and full-step checks filtered the exact float64 checkpoint directly. Those checks therefore prove a slightly different return operator. The actual raw evolution and immutable float64 checkpoints remain valid and unchanged. No native terrain has yet been published from the 300-step solve.

Candidate native-return v1 executes the original six AST statements with the original float32 delivery boundary. A queued limiting-surface verifier checks every positive-weight movable contributor, both float32 boundaries and every native shore floor. Full raw-return producer and independent column-strip verifier are also prepared; both refuse incomplete 300-step growth. Source syntax and the six-statement source binding pass. Numerical verification has not run while the serial growth controller owns the numerical slot. Do not describe the precision issue as numerically resolved yet.

## SI-191: whole-fit scope must extend beyond the current tile

The existing full-fit support manifest contains 51 transitive source groups / 5,069,775 source cells over [62,3054,88,7463]. Only 14 group bounding boxes fit inside the current [104,1730,64,4828] tile; 37 extend beyond it. This is a metadata containment result, not a claim that the 14 are fully owned, grown or ready to fit. The earlier manifest itself explicitly excludes completed preparation/growth and other post-fit operator supports.

The next native-return output is raw terrain only. Actual full prepared-domain membership, neighbouring growth and finite/nonlocal fitting supports must be proven before whole means, percentiles, 15 km factor spreading, plateau-stamp carries, local hill scaling or lone prominence fits. Held context must not substitute for grown external group cells. Later fitting must recheck native shore constraints and final local ceilings at the actual affected scope; no final height patch is authorized as a substitute.

## SI-192: verified live continuation and preservation snapshot

Controller PID $($process.Id) was observed live at $([DateTime]::UtcNow.ToString('o')). All committed controller results through step $($finished[-1].step) were terminal/passing and their receipt, control, commit, parent link and checkpoint bytes verified. All 997 assets from catalogue v29 and both original inputs were rehashed unchanged. The active work directory is intentionally not certified as a complete new catalogue while it is changing; the chain independently binds each completed result. No source or policy pinned by the active controller changed. Contract v81 records the exact-return finding, prepared consumers and remaining whole-system requirements. No new terrain decision or approval is pending.
"@
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md'),$audit,$enc)
[IO.File]::AppendAllText((Join-Path $taskRoot 'ChatGPT/world_model/RUN_CONTROL.md'),"`n`n## 12 October: serial growth active; exact native return prepared`n`nContract v81 / SI-190–192 records source-only preparation of the original float32-delivery return and its full-cell verifier. Numerical proof remains queued behind the active controller. Observe controller PID from its START record and confirm the live process before waiting; inspect STOPPED/COMPLETE/results before any next launch. Whole fitting needs 51 source groups, 37 with bounds outside the current tile. All 997 prior retained assets and both originals rehash unchanged. Do not confuse prepared code or partial return checks with finished terrain.`n",$enc)
@{passed=$true;contract='v81';live_controller=$process.Id;completed_at_snapshot=$finished[-1].step;prior_assets_reverified=997;new_numerical_proof_executed=$false}|ConvertTo-Json
