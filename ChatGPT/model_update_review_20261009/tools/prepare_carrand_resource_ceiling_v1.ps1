$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$encoding=[Text.UTF8Encoding]::new($false)
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json}
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Write-New($p,$v){$s=[IO.File]::Open((Join-Path $taskRoot $p),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,$encoding);try{$w.Write(($v|ConvertTo-Json -Depth 100))}finally{$w.Dispose()}}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/'
$old=Read-Json ($p+'carrand_northern_execution_policy_v1.json');$limits=$old.limits
$limits.memory_bytes=12000000000L;$limits.cpu_count=4
$approval=[ordered]@{schema='carrand-northern-execution-approval-v2';author_reply='Max memory allocation can be as high as 4 cores and 12 gb mem';date='2026-10-12';approved=$true;scope_id=$old.scope_id;responds_to_proposal=(Ref ($p+'carrand_northern_resampled_policy_proposal_v1.json'));previous_scoped_policy=(Ref ($p+'carrand_northern_execution_policy_v1.json'));approved_limits=$limits;unit_interpretation='12 decimal GB = 12,000,000,000 bytes (conservative, below 12 GiB); up to four CPU affinity slots, serial jobs. Numerical library threads stay at one for deterministic reductions. Existing 128 MiB output limit remains.';scope=$old.scope;geography_approval=$false;world_rollout_authorized=$false;ordinary_policy_unchanged=$true}
Write-New ($p+'carrand_northern_execution_approval_v2.json') $approval
$policy=[ordered]@{schema='bounded-host-scoped-policy-v2';scope_id=$old.scope_id;approved=$true;active=$true;approval=(Ref ($p+'carrand_northern_execution_approval_v2.json'));prior_policy=$old.prior_policy;limits=$limits;serial_jobs=$true;automatic_retry=$false;stop_on_native_fault=$true;numerical_rollout_requires_measured_pilot=$true;allowed_phases=@('policy-check','checkpoint-check','preparation','growth','recovery');scope=$old.scope}
Write-New ($p+'carrand_northern_execution_policy_v2.json') $policy
$base=[IO.File]::ReadAllText((Join-Path $taskRoot ($t+'saral_driver_growth_state_v2.py')))
$base=$base.Replace('import numpy as np','import numpy as np'+"`n"+'import saral_driver_growth_state_v2 as legacy')
$base=$base.Replace('def _store(path,signature):','def _store(path,signature,max_blob_bytes):').Replace('max_blob_bytes=8*1048576,max_entries=256','max_blob_bytes=max_blob_bytes,max_entries=256')
$base=$base.Replace('def _save(path,z,pits,hist,records,sig,done,stopped,report):','def _save(path,z,pits,hist,records,sig,done,stopped,report,max_blob_bytes):')
$base=$base.Replace('_store(path,sig)','_store(path,sig,max_blob_bytes)').Replace('_store(path,signature)','_store(path,signature,checkpoint_max_blob_bytes)')
$base=$base.Replace("pause_after_steps=None):", "pause_after_steps=None,checkpoint_max_blob_bytes=8*1048576):`n    if type(checkpoint_max_blob_bytes) is not int or not 8*1048576 <= checkpoint_max_blob_bytes <= 126*1048576:raise ValueError('Checkpoint blob must fit the explicit 128 MiB output policy with metadata reserve')`n    if checkpoint_max_blob_bytes == 8*1048576:`n        return legacy.grow(engine,z_in,geom,prot,outl,K,D,U,acc,track,path,sig,max_steps,dt,no_stop,routing=routing,chunk_steps=chunk_steps,pause_after_steps=pause_after_steps)")
$base=$base.Replace('_implementation(engine,_digest(sig,z_in,args,max_steps,no_stop),chunk_steps)',"_implementation(engine,_digest((sig,'blob_limit',checkpoint_max_blob_bytes),z_in,args,max_steps,no_stop),chunk_steps)")
$base=$base.Replace('_save(path,z,pits,hist,records,signature,done,stopped,clean)','_save(path,z,pits,hist,records,signature,done,stopped,clean,checkpoint_max_blob_bytes)')
if(!$base.Contains('return legacy.grow') -or !$base.Contains('checkpoint_max_blob_bytes)')){throw 'Checkpoint patch anchor mismatch'}
$dest=Join-Path $taskRoot ($t+'saral_driver_growth_state_v3.py');$s=[IO.File]::Open($dest,[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,$encoding);try{$w.Write($base)}finally{$w.Dispose()}
$deps=Read-Json ($p+'carrand_resampled_memory_dependencies_v1.json')
foreach($name in @('launch_carrand_scoped_worker_v3.py','saral_driver_growth_state_v3.py','verify_carrand_resource_ceiling_v1.py','inspect_carrand_driver_preparation_v1.py')){$deps.sources+=@(Ref ($t+$name))}
$deps.sources=@($deps.sources|Sort-Object path -Unique)
Write-New ($p+'carrand_resource_ceiling_dependencies_v1.json') $deps
foreach($item in @(@{name='carrand_resource_ceiling_v1';module='verify_carrand_resource_ceiling_v1';phase='policy-check'},@{name='carrand_driver_preparation_inventory_v1';module='inspect_carrand_driver_preparation_v1';phase='preparation'})){
    $gates=@()
    if($item.phase -eq 'preparation'){
        $gates=@(@{stage='native_source';receipt=(Ref ($e+'carrand_northern_complete_source_v1.json'));control=(Ref ($e+'carrand_northern_complete_source_v1.work/CARRAND_NORTHERN_COMPLETE_SOURCE_v1.json'))},@{stage='geometry';receipt=(Ref ($e+'carrand_northern_geometry_verified_v1.json'));control=(Ref ($e+'carrand_northern_geometry_verified_v1.work/CARRAND_NORTHERN_GEOMETRY_VERIFIED_v1.json'))})
    }
    $profile=[ordered]@{worker_api='profile';worker_module=$item.module;worker_source=(Ref ($t+$item.module+'.py'));inputs=@{runtime_probe=(Ref ($e+'carrand_runtime_probe_v4.json'));provenance_dependencies=(Ref ($p+'carrand_resource_ceiling_dependencies_v1.json'));source=(Ref ($e+'carrand_northern_complete_source_v1.work/CARRAND_NORTHERN_COMPLETE_SOURCE_v1.json'));driver=(Ref 'ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_mountain_lem_v47_saral.py');source_binding=(Ref ($p+'carrand_source_prefix_reader_v2.json'))};execution=@{scope_id=$old.scope_id;policy=(Ref ($p+'carrand_northern_execution_policy_v2.json'));phase=$item.phase;prerequisites=$gates}}
    Write-New ($p+$item.name+'.json') $profile
}
@{approved=$true;memory_bytes=$limits.memory_bytes;cpu_count=$limits.cpu_count;output_bytes=$limits.output_bytes}|ConvertTo-Json
