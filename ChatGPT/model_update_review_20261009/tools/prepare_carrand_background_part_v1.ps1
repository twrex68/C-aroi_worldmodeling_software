param([Parameter(Mandatory=$true)][int]$Part)
$ErrorActionPreference='Stop';$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json -AsHashtable}
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/'
$plan=Read-Json ($e+'carrand_northern_background_plan_v2.work/CARRAND_NORTHERN_BACKGROUND_PLAN_v2.json')
if(!$plan.passed -or $Part -lt 1 -or $Part -gt $plan.parts.Count){throw 'Invalid background part'}
if($Part -gt 1){$pilot=Read-Json ($e+'carrand_northern_background_part_1_v1.json');if(!$pilot.passed -or $pilot.accounting.active_processes -ne 0){throw 'Pilot not passed/stopped'}}
$cfg=Read-Json ($p+'carrand_northern_source_part_1_v2.json');$cfg.part=$Part;$cfg.worker_module='export_carrand_northern_background_v1';$cfg.worker_source=Ref ($t+$cfg.worker_module+'.py')
$cfg.inputs.plan=Ref ($e+'carrand_northern_background_plan_v2.work/CARRAND_NORTHERN_BACKGROUND_PLAN_v2.json')
$prior=Read-Json ($p+'carrand_contact_carry_support_v1.json');$cfg.inputs.northern_partition=$prior.inputs.northern_partition
$fixed=Read-Json ($p+'carrand_northern_fixed_fields_v1.json');$cfg.inputs.identities=$fixed.inputs.identities
$path=Join-Path $taskRoot ($p+'carrand_northern_background_part_'+$Part+'_v1.json');$stream=[IO.File]::Open($path,[IO.FileMode]::CreateNew);$writer=[IO.StreamWriter]::new($stream,[Text.UTF8Encoding]::new($false));try{$writer.Write(($cfg|ConvertTo-Json -Depth 100))}finally{$writer.Dispose()}
@{part=$Part;profile=$path}|ConvertTo-Json
