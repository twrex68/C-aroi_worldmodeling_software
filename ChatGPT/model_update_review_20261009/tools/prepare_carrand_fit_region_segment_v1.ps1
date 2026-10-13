param([Parameter(Mandatory=$true)][ValidateRange(2,300)][int]$Step,[Parameter(Mandatory=$true)][string]$ParentReceipt)
$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$enc=[Text.UTF8Encoding]::new($false)
function Ref($path){$f=Join-Path $taskRoot $path;@{path=$path;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Read-Json($path){[IO.File]::ReadAllText((Join-Path $taskRoot $path))|ConvertFrom-Json -AsHashtable}
function Write-New($path,$v){$s=[IO.File]::Open((Join-Path $taskRoot $path),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,$enc);try{$w.Write(($v|ConvertTo-Json -Depth 100))}finally{$w.Dispose()}}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/'
$r=Read-Json $ParentReceipt
if(!$r.passed -or $r.accounting.active_processes -ne 0){throw 'Parent not terminal and passing'}
$parent=Read-Json $r.result.control.path
if(!$parent.full_growth_step_verified -or $parent.completed_steps -ne $Step-1 -or $parent.initial_region -ne 12){throw 'Wrong region or noncontiguous parent'}
$recoveryPath=$e+'carrand_fit_region_012_recovery_verified_v1.json';$recovery=Read-Json $recoveryPath
if(!$recovery.passed -or $recovery.accounting.active_processes -ne 0){throw 'Full-size regional recovery proof absent'}
$proofPath=$e+'carrand_segments_verified_v2.json';$proof=Read-Json $proofPath
if(!$proof.passed){throw 'Segment proof absent'}
$cfg=Read-Json ($p+'carrand_fit_region_012_growth_step_v1.json');$cfg.target_step=$Step
if($parent.algorithm_signature -ne $cfg.algorithm_signature){throw 'Parent algorithm differs'}
$cfg.inputs.original_worker=$cfg.worker_source;$cfg.inputs.previous_growth=$r.result.control;$cfg.inputs.segment_proof=$proof.result.control
$cfg.worker_module='grow_carrand_fit_region_segment_v1';$cfg.worker_source=Ref ($t+$cfg.worker_module+'.py')
$deps=Read-Json $cfg.inputs.provenance_dependencies.path
$deps.sources+=@($cfg.worker_source,(Ref ($t+'carrand_segmented_growth_v2.py')),(Ref ($t+'launch_carrand_scoped_worker_v4.py')))
$deps.sources=@($deps.sources|Sort-Object path -Unique)
$name='carrand_fit_region_012_segment_{0:D3}_v1' -f $Step
Write-New ($p+$name+'_dependencies.json') $deps
$cfg.inputs.provenance_dependencies=Ref ($p+$name+'_dependencies.json')
$cfg.execution.prerequisites+=@(@{stage='growth';receipt=(Ref $ParentReceipt);control=$r.result.control},@{stage='full_recovery';receipt=(Ref $recoveryPath);control=$recovery.result.control},@{stage='segmentation';receipt=(Ref $proofPath);control=$proof.result.control})
Write-New ($p+$name+'.json') $cfg
Write-Output ($e+$name+'.json')
