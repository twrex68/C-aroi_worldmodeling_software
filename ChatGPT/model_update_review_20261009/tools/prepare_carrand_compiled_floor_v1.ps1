$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
$enc=[Text.UTF8Encoding]::new($false)
function Write-New($p,$text){$s=[IO.File]::Open((Join-Path $taskRoot $p),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,$enc);try{$w.Write($text)}finally{$w.Dispose()}}
$c='ChatGPT/model_update_review_20261009/terrain_candidates_v3/'
$t='ChatGPT/model_update_review_20261009/tools/'
$engine=[IO.File]::ReadAllText((Join-Path $taskRoot ($c+'cearoi_erosion_v8_carrand.py')))
$engine=$engine.Replace('import carrand_erosion_floor_v1 as FLOOR','import carrand_erosion_floor_v2 as FLOOR')
$engine=$engine.Replace('route_sediment]  # Optional kernels below are explicit Python/NumPy; no false JIT claim.','route_sediment, FLOOR._incise, FLOOR._diffuse]  # Actual serial compiled floor kernels.')
Write-New ($c+'cearoi_erosion_v9_carrand.py') $engine
$state=[IO.File]::ReadAllText((Join-Path $taskRoot ($t+'saral_driver_growth_state_v3.py')))
$state=$state.Replace('checkpoint_max_blob_bytes=8*1048576):','checkpoint_max_blob_bytes=8*1048576,bed_floor=None):')
$state=$state.Replace('if checkpoint_max_blob_bytes == 8*1048576:', 'if checkpoint_max_blob_bytes == 8*1048576 and bed_floor is None:')
$state=$state.Replace('    signature=_implementation(engine,', "    if bed_floor is not None:args['bed_floor']=np.asarray(bed_floor,np.float64)`n    signature=_implementation(engine,")
Write-New ($t+'saral_driver_growth_state_v4.py') $state
'Created compiled floor engine and floor-signed checkpoint path; originals unchanged.'
