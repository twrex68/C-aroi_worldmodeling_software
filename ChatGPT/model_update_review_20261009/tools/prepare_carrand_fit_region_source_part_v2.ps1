param([Parameter(Mandatory=$true)][int]$Part,[Parameter(Mandatory=$true)][ValidateRange(1,999)][int]$Region)
$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json -AsHashtable}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/'
$receiptPath=$e+('carrand_fit_region_{0:D3}_source_plan_v1.json' -f $Region);$receipt=Read-Json $receiptPath
if(!$receipt.passed -or $receipt.accounting.active_processes -ne 0){throw 'Region source plan not terminal/passing'}
$controlRef=$receipt.result.control;$identity=Ref $controlRef.path
if($identity.sha256 -ne $controlRef.sha256 -or $identity.bytes -ne $controlRef.bytes){throw 'Source plan changed'}
$plan=Read-Json $controlRef.path
if(!$plan.passed -or $plan.initial_region -ne $Region -or @($plan.parts|Where-Object part -eq $Part).Count -ne 1){throw 'Invalid region or part'}
$base=Read-Json ($p+'carrand_postgrowth_groups_v1.json');$execution=$base.execution
$execution.prerequisites+=@(@{stage='fit_dependency_source_plan';receipt=(Ref $receiptPath);control=$controlRef})
$name='carrand_fit_region_{0:D3}_source_part_{1:D2}_v1' -f $Region,$Part
& (Join-Path $taskRoot ($t+'prepare_carrand_followup_job_v1.ps1')) -Name $name -Module 'export_carrand_preparation_context_v1' -AdditionalInputs @{
 plan=$controlRef.path
 background_profile=($p+'carrand_northern_background_part_1_v1.json')
 terrain=($p+'carrand_saral_terrain_v16.json')
} -Settings @{execution=$execution;part=$Part} -ExtraSources @(($t+'launch_carrand_scoped_worker_v4.py'))
Write-Output ($e+$name+'.json')
