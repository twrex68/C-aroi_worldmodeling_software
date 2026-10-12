$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$encoding=[Text.UTF8Encoding]::new($false)
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json -AsHashtable}
function Write-New($p,$v){$s=[IO.File]::Open((Join-Path $taskRoot $p),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,$encoding);try{$w.Write(($v|ConvertTo-Json -Depth 100))}finally{$w.Dispose()}}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/'
$receipt=Read-Json ($e+'carrand_northern_growth_step_v2.json')
if(!$receipt.passed -or $receipt.accounting.active_processes -ne 0){throw 'Full growth pilot has not passed'}
$cfg=Read-Json ($p+'carrand_northern_growth_step_v2.json')
$deps=Read-Json $cfg.inputs.provenance_dependencies.path
$cfg.inputs.original_worker=$cfg.worker_source
$cfg.inputs.previous_growth=$receipt.result.control
$cfg.worker_module='verify_carrand_northern_recovery_v1';$cfg.worker_source=Ref ($t+$cfg.worker_module+'.py')
$deps.sources+=@($cfg.worker_source,(Ref ($t+'launch_carrand_scoped_worker_v4.py')))
Write-New ($p+'carrand_northern_recovery_verified_v1_dependencies.json') $deps
$cfg.inputs.provenance_dependencies=Ref ($p+'carrand_northern_recovery_verified_v1_dependencies.json')
$cfg.execution.phase='recovery';$cfg.execution.prerequisites=@(@{stage='growth';receipt=(Ref ($e+'carrand_northern_growth_step_v2.json'));control=$receipt.result.control})
Write-New ($p+'carrand_northern_recovery_verified_v1.json') $cfg
Write-Output 'Fresh-process read-only recovery profile prepared from the passed full-step receipt.'
