$ErrorActionPreference='Stop';$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$encoding=[Text.UTF8Encoding]::new($false)
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json}
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Write-New($p,$v){$s=[IO.File]::Open((Join-Path $taskRoot $p),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,$encoding);try{$w.Write(($v|ConvertTo-Json -Depth 100))}finally{$w.Dispose()}}
$p='ChatGPT/world_model/profiles/';$t='ChatGPT/model_update_review_20261009/tools/'
$text=[IO.File]::ReadAllText((Join-Path $taskRoot ($t+'inspect_carrand_driver_preparation_v1.py')))
$old="    um = dom & (a['upl_type'] > 0)"
$new=@'
    all_dom = dom
    near = ndi.distance_transform_edt(~all_dom) <= 4
    labels, _ = ndi.label(near, np.ones((3,3),bool))
    selected = np.unique(labels[a['saved_own']]); assert len(selected) == 1 and selected[0] > 0
    dom = all_dom & (labels == selected[0])
    unrelated = all_dom & ~dom
    del labels, near
    um = all_dom & (a['upl_type'] > 0)
'@
if(!$text.Contains($old)){throw 'Inventory patch anchor mismatch'}
$text=$text.Replace($old,$new)
$text=$text.Replace("'CARRAND_PREPARATION_SUPPORT_v1.npz'","'CARRAND_PREPARATION_SUPPORT_v2.npz'").Replace("'CARRAND_DRIVER_PREPARATION_INVENTORY_v1.json'","'CARRAND_DRIVER_PREPARATION_INVENTORY_v2.json'")
$text=$text.Replace('movable_cells=int(dom.sum()),','movable_cells=int(dom.sum()),unrelated_buffer_domain_cells=int(unrelated.sum()),all_buffer_domain_cells=int(all_dom.sum()),')
$dest=Join-Path $taskRoot ($t+'inspect_carrand_driver_preparation_v2.py');$s=[IO.File]::Open($dest,[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,$encoding);try{$w.Write($text)}finally{$w.Dispose()}
$deps=Read-Json ($p+'carrand_resource_ceiling_dependencies_v1.json');$deps.sources+=@(Ref ($t+'inspect_carrand_driver_preparation_v2.py'))
Write-New ($p+'carrand_preparation_inventory_dependencies_v2.json') $deps
$cfg=Read-Json ($p+'carrand_driver_preparation_inventory_v1.json');$cfg.worker_module='inspect_carrand_driver_preparation_v2';$cfg.worker_source=Ref ($t+'inspect_carrand_driver_preparation_v2.py');$cfg.inputs.provenance_dependencies=Ref ($p+'carrand_preparation_inventory_dependencies_v2.json')
Write-New ($p+'carrand_driver_preparation_inventory_v2.json') $cfg
