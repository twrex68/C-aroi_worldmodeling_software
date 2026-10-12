$ErrorActionPreference='Stop';$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$encoding=[Text.UTF8Encoding]::new($false)
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json}
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Write-New($p,$v){$s=[IO.File]::Open((Join-Path $taskRoot $p),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,$encoding);try{$w.Write(($v|ConvertTo-Json -Depth 100))}finally{$w.Dispose()}}
$p='ChatGPT/world_model/profiles/';$t='ChatGPT/model_update_review_20261009/tools/';$s='v3_new_world/modeling/scripts/'
$deps=Read-Json ($p+'carrand_preparation_inventory_dependencies_v2.json')
foreach($path in @(($t+'build_carrand_driver_noise_v1.py'),($s+'cearoi_noise_v1.py'),($s+'cearoi_seeds_v1.py'))){$deps.sources+=@(Ref $path)}
$deps.sources=@($deps.sources|Sort-Object path -Unique);Write-New ($p+'carrand_driver_noise_dependencies_v1.json') $deps
$specs=@(@{id='fjord25';scale_km=25;keys=@('lp','lem_v12','fjord_plateau',25);octaves=3},@{id='fjord8';scale_km=8;keys=@('lp','lem_v12','fjord_plateau',8);octaves=3},@{id='fjord60';scale_km=60;keys=@('lp','lem_v12','fjord_plateau_big',60);octaves=2},@{id='upland12';scale_km=12;keys=@('lp','lem_v12','upland_rough',12);octaves=2},@{id='upland4';scale_km=4;keys=@('lp','lem_v12','upland_rough',4);octaves=2})
foreach($spec in $specs){
    $cfg=Read-Json ($p+'carrand_driver_preparation_inventory_v2.json');$cfg.worker_module='build_carrand_driver_noise_v1';$cfg.worker_source=Ref ($t+'build_carrand_driver_noise_v1.py');$cfg.inputs.provenance_dependencies=Ref ($p+'carrand_driver_noise_dependencies_v1.json')
    $cfg.inputs|Add-Member noise_source (Ref ($s+'cearoi_noise_v1.py'))
    $cfg|Add-Member noise $spec
    Write-New ($p+'carrand_driver_noise_'+$spec.id+'_v1.json') $cfg
}
