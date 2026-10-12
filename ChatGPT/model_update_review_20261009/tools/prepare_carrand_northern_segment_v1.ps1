param([Parameter(Mandatory=$true)][int]$Step,[Parameter(Mandatory=$true)][string]$ParentReceipt)
$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$encoding=[Text.UTF8Encoding]::new($false)
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json -AsHashtable}
function Write-New($p,$v){$s=[IO.File]::Open((Join-Path $taskRoot $p),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,$encoding);try{$w.Write(($v|ConvertTo-Json -Depth 100))}finally{$w.Dispose()}}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/'
if($Step -lt 2 -or $Step -gt 300){throw 'Inherited step range required'}
$receipt=Read-Json $ParentReceipt
if(!$receipt.passed -or $receipt.accounting.active_processes -ne 0){throw 'Parent not successful and terminal'}
$parent=Read-Json $receipt.result.control.path
if(!$parent.full_growth_step_verified -or $parent.completed_steps -ne ($Step-1)){throw 'Noncontiguous parent'}
$proofReceipt=Read-Json ($e+'carrand_segments_verified_v2.json')
if(!$proofReceipt.passed){throw 'Journal segment proof absent'}
$recoveryReceipt=Read-Json ($e+'carrand_northern_recovery_verified_v1.json')
if(!$recoveryReceipt.passed){throw 'Full-grid recovery proof absent'}
$cfg=Read-Json ($p+'carrand_northern_growth_step_v2.json');$cfg.target_step=$Step
$cfg.inputs.original_worker=$cfg.worker_source;$cfg.inputs.previous_growth=$receipt.result.control;$cfg.inputs.segment_proof=$proofReceipt.result.control
$cfg.worker_module='grow_carrand_northern_segment_v1';$cfg.worker_source=Ref ($t+$cfg.worker_module+'.py')
$deps=Read-Json $cfg.inputs.provenance_dependencies.path
$deps.sources+=@($cfg.worker_source,(Ref ($t+'carrand_segmented_growth_v2.py')),(Ref ($t+'launch_carrand_scoped_worker_v4.py')))
$name='carrand_northern_segment_{0:D3}_v1' -f $Step
Write-New ($p+$name+'_dependencies.json') $deps
$cfg.inputs.provenance_dependencies=Ref ($p+$name+'_dependencies.json')
$cfg.execution.prerequisites+=@(@{stage='growth';receipt=(Ref $ParentReceipt);control=$receipt.result.control},@{stage='full_recovery';receipt=(Ref ($e+'carrand_northern_recovery_verified_v1.json'));control=$recoveryReceipt.result.control},@{stage='segmentation';receipt=(Ref ($e+'carrand_segments_verified_v2.json'));control=$proofReceipt.result.control})
Write-New ($p+$name+'.json') $cfg
Write-Output ($e+$name+'.json')
