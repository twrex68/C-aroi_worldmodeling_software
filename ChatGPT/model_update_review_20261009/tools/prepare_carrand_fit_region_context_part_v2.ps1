param([Parameter(Mandatory=$true)][int]$Part,[Parameter(Mandatory=$true)][ValidateRange(1,999)][int]$Region,[ValidateRange(1,99)][int]$PlanVersion=1)
$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json -AsHashtable}
function Check($r){$a=Ref $r.path;if($a.sha256 -ne $r.sha256 -or $a.bytes -ne $r.bytes){throw 'Changed preparation dependency'}}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/'
$stem='carrand_fit_region_{0:D3}' -f $Region
$sourcePath=$e+$stem+'_source_verified_v1.json';$source=Read-Json $sourcePath
$planPath=$e+$stem+('_preparation_support_v{0}.json' -f $PlanVersion);$receipt=Read-Json $planPath
foreach($r in @($source,$receipt)){if(!$r.passed -or $r.accounting.active_processes -ne 0){throw 'Preceding proof not terminal/passing'};Check $r.result.control}
$plan=Read-Json $receipt.result.control.path
if(!$plan.passed -or $plan.initial_region -ne $Region -or @($plan.parts|Where-Object part -eq $Part).Count -ne 1){throw 'Invalid region context part'}
$base=Read-Json ($p+'carrand_postgrowth_groups_v1.json');$execution=$base.execution
$execution.prerequisites+=@(@{stage='fit_region_source';receipt=(Ref $sourcePath);control=$source.result.control},@{stage='fit_region_context_plan';receipt=(Ref $planPath);control=$receipt.result.control})
$name=$stem+('_context_part_{0:D2}_v1' -f $Part)
& (Join-Path $taskRoot ($t+'prepare_carrand_followup_job_v1.ps1')) -Name $name -Module 'export_carrand_preparation_context_v1' -AdditionalInputs @{
 plan=$receipt.result.control.path
 background_profile=($p+'carrand_northern_background_part_1_v1.json')
 terrain=($p+'carrand_saral_terrain_v16.json')
} -Settings @{execution=$execution;part=$Part} -ExtraSources @(($t+'launch_carrand_scoped_worker_v4.py'))
Write-Output ($e+$name+'.json')
