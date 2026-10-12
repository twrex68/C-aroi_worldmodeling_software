param([Parameter(Mandatory=$true)][ValidateSet('build','verify')][string]$Mode,[Parameter(Mandatory=$true)][string]$GrowthReceipt)
$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json -AsHashtable}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/'
$growth=Read-Json $GrowthReceipt;$gc=Read-Json $growth.result.control.path
if(!$growth.passed -or $growth.accounting.active_processes -ne 0 -or !$gc.raw_growth_complete -or $gc.completed_steps -ne 300){throw 'Complete 300-step growth required'}
$rr=Read-Json ($e+'carrand_return_rounding_verified_v1.json');$rc=Read-Json $rr.result.control.path
if(!$rr.passed -or !$rc.original_dtype_return_verified){throw 'Exact dtype return proof required'}
$base=Read-Json ($p+'carrand_driver_preparation_inventory_v3.json');$execution=$base.execution
$execution.policy=Ref ($p+'carrand_northern_execution_policy_v3.json')
$execution.prerequisites+=@(@{stage='growth';receipt=(Ref $GrowthReceipt);control=$growth.result.control},@{stage='return_rounding';receipt=(Ref ($e+'carrand_return_rounding_verified_v1.json'));control=$rr.result.control})
if($Mode -eq 'build'){
 $module='build_carrand_native_raw_growth_v1';$name='carrand_native_raw_growth_v1'
 $inputs=@{growth=$growth.result.control.path;preparation=($e+'carrand_native_preparation_verified_v1.work/CARRAND_NATIVE_PREPARATION_VERIFIED_v1.json');rounding_proof=$rr.result.control.path;fine_start=($e+'carrand_fine_start_v1.work/CARRAND_FINE_START_v1.json')}
}else{
 $r=Read-Json ($e+'carrand_native_raw_growth_v1.json');if(!$r.passed -or $r.accounting.active_processes -ne 0){throw 'Native raw producer must pass before verification'}
 $module='verify_carrand_native_raw_growth_v1';$name='carrand_native_raw_growth_verified_v1'
 $inputs=@{native_raw=$r.result.control.path;producer_profile=($p+'carrand_native_raw_growth_v1.json')}
 $execution.prerequisites+=@(@{stage='native_return';receipt=(Ref ($e+'carrand_native_raw_growth_v1.json'));control=$r.result.control})
}
& (Join-Path $taskRoot ($t+'prepare_carrand_followup_job_v1.ps1')) -Name $name -Module $module -AdditionalInputs $inputs -Settings @{execution=$execution} -ExtraSources @(($t+'carrand_native_return_v1.py'),($t+'launch_carrand_scoped_worker_v4.py'))
Write-Output ($e+$name+'.json')
