$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$encoding=[Text.UTF8Encoding]::new($false)
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json}
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Write-New($p,$v){$stream=[IO.File]::Open((Join-Path $taskRoot $p),[IO.FileMode]::CreateNew);$writer=[IO.StreamWriter]::new($stream,$encoding);try{$writer.Write(($v|ConvertTo-Json -Depth 100))}finally{$writer.Dispose()}}
$p='ChatGPT/world_model/profiles/';$t='ChatGPT/model_update_review_20261009/tools/'
$proposal=Read-Json ($p+'carrand_northern_execution_policy_proposal_v1.json')
if($proposal.proposed_limits.memory_bytes -ne 4294967296L -or $proposal.proposed_limits.output_bytes -ne 134217728L -or $proposal.proposed_limits.wall_seconds -ne 120 -or $proposal.proposed_limits.cpu_count -ne 1){throw 'Proposal mismatch'}
$approval=[ordered]@{schema='carrand-northern-execution-approval-v1';author_reply='Approved';date='2026-10-12';approved=$true;scope_id='carrand-northern-connected-group';proposal=(Ref ($p+'carrand_northern_execution_policy_proposal_v1.json'));approved_limits=$proposal.proposed_limits;scope=$proposal.scope;planned_sequence=$proposal.planned_sequence;geography_approval=$false;world_rollout_authorized=$false;ordinary_policy_unchanged=$true}
if((Read-Json ($p+'carrand_northern_execution_approval_v1.json')).author_reply -ne 'Approved'){throw 'Approval mismatch'}
$policy=[ordered]@{schema='bounded-host-scoped-policy-v1';scope_id=$approval.scope_id;approved=$true;active=$true;approval=(Ref ($p+'carrand_northern_execution_approval_v1.json'));prior_policy=$proposal.prior_policy;limits=$proposal.proposed_limits;serial_jobs=$true;automatic_retry=$false;stop_on_native_fault=$true;numerical_rollout_requires_measured_pilot=$true;allowed_phases=@('geometry','preparation','growth','recovery');scope=$proposal.scope}
if((Read-Json ($p+'carrand_northern_execution_policy_v1.json')).limits.memory_bytes -ne 4294967296L){throw 'Policy mismatch'}
$base=[IO.File]::ReadAllText((Join-Path $taskRoot ($t+'carrand_bounded_job_v1.py')))
$base=$base.Replace('def run(entry,profile,worker,extra_sources=()):','def run(entry,profile,worker,extra_sources=(),policy_path=None):')
$base=$base.Replace("policy_path=PKG/'profiles/bounded_host_policy_v1.json'; policy=load_json(policy_path); limits=asdict(JobLimits(**policy['limits']))","policy_path=Path(policy_path) if policy_path else PKG/'profiles/bounded_host_policy_v1.json'; policy=load_json(policy_path); limits=asdict(JobLimits(**policy['limits']))")
$base=$base.Replace("if reason: job.wait_stopped(seconds=5)","if reason: job.wait_stopped(seconds=5)")
$base=$base.Replace("account=job.accounting(); code=job.exit_code()`n    changed=", "account=job.accounting(); code=job.exit_code()`n    final_output_bytes=directory_usage(work,max_files=limits['max_files'])`n    if final_output_bytes>limits['output_bytes']: reason=reason or 'Final output limit'`n    changed=")
if(!$base.Contains('final_output_bytes=')){throw 'Runner patch anchor mismatch'}
$base=$base.Replace("schema='bounded-carrand-adapter-v1'","schema='bounded-carrand-adapter-v2'")
$base=$base.Replace("seconds=time.perf_counter()-start,accounting=account", "policy_path=policy_path.relative_to(ROOT).as_posix(),final_output_bytes=final_output_bytes,seconds=time.perf_counter()-start,accounting=account")
$base=$base.Replace('Uses the existing owned Windows job and unchanged operating policy. This is not', 'Uses the existing owned Windows job with a caller-validated policy. This is not')
$dest=Join-Path $taskRoot ($t+'carrand_bounded_job_v2.py');$s=[IO.File]::Open($dest,[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,$encoding);try{$w.Write($base)}finally{$w.Dispose()}
$profile=Read-Json ($p+'carrand_northern_driver_budget_v1.json')
$profile.worker_module='measure_carrand_northern_geometry_v1';$profile.worker_source=Ref ($t+'measure_carrand_northern_geometry_v1.py')
$profile.inputs|Add-Member -NotePropertyName budget -NotePropertyValue $proposal.evidence
$profile|Add-Member -NotePropertyName execution -NotePropertyValue ([ordered]@{scope_id=$approval.scope_id;phase='geometry';policy=(Ref ($p+'carrand_northern_execution_policy_v1.json'));prerequisites=@()})
$deps=Read-Json ($p+'carrand_driver_budget_dependencies_v1.json')
$deps.sources+=@(Ref ($t+'carrand_bounded_job_v2.py'));$deps.sources+=@(Ref ($t+'launch_carrand_source_worker_v3.py'));$deps.sources+=@(Ref ($t+'launch_carrand_scoped_worker_v1.py'))
$deps.sources=@($deps.sources|Sort-Object path -Unique)
Write-New ($p+'carrand_scoped_geometry_dependencies_v1.json') $deps
$profile.inputs.provenance_dependencies=Ref ($p+'carrand_scoped_geometry_dependencies_v1.json')
Write-New ($p+'carrand_northern_geometry_v1.json') $profile
@{approval_recorded=$true;memory_gib=4;output_mib=128;ordinary_policy_unchanged=((Ref ($p+'bounded_host_policy_v1.json')).sha256 -eq $proposal.prior_policy.sha256)}|ConvertTo-Json
