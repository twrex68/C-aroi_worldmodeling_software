param([Parameter(Mandatory=$true)][string]$Name,[Parameter(Mandatory=$true)][string]$Module,[hashtable]$AdditionalInputs=@{},[hashtable]$Settings=@{},[string[]]$ExtraSources=@())
$ErrorActionPreference='Stop';$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$encoding=[Text.UTF8Encoding]::new($false)
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json}
function Write-New($p,$v){$s=[IO.File]::Open((Join-Path $taskRoot $p),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,$encoding);try{$w.Write(($v|ConvertTo-Json -Depth 100))}finally{$w.Dispose()}}
if($Name -notmatch '^carrand_[a-z0-9_]+$' -or $Module -notmatch '^[a-z0-9_]+$'){throw 'Invalid job name/module'}
$p='ChatGPT/world_model/profiles/';$t='ChatGPT/model_update_review_20261009/tools/'
$cfg=Read-Json ($p+'carrand_driver_preparation_inventory_v3.json');$deps=Read-Json ($p+'carrand_driver_noise_dependencies_v1.json')
$deps.sources+=@(Ref ($t+'inspect_carrand_driver_preparation_v3.py'));$deps.sources+=@(Ref ($t+$Module+'.py'))
foreach($path in $ExtraSources){$deps.sources+=@(Ref $path)}
$deps.sources=@($deps.sources|Sort-Object path -Unique)
Write-New ($p+$Name+'_dependencies.json') $deps
$cfg.worker_module=$Module;$cfg.worker_source=Ref ($t+$Module+'.py');$cfg.inputs.provenance_dependencies=Ref ($p+$Name+'_dependencies.json')
foreach($key in $AdditionalInputs.Keys){$cfg.inputs|Add-Member -Force $key (Ref $AdditionalInputs[$key])}
foreach($key in $Settings.Keys){$cfg|Add-Member -Force $key $Settings[$key]}
Write-New ($p+$Name+'.json') $cfg
