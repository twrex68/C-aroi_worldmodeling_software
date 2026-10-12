param([Parameter(Mandatory=$true)][ValidateSet('blend','verify_blend','water','fixed')][string]$Stage)
$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json -AsHashtable}
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Write-New($p,$v){$f=Join-Path $taskRoot $p;$stream=[IO.File]::Open($f,[IO.FileMode]::CreateNew);$writer=[IO.StreamWriter]::new($stream,[Text.UTF8Encoding]::new($false));try{$writer.Write(($v|ConvertTo-Json -Depth 100))}finally{$writer.Dispose()}}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/'
if($Stage -eq 'blend'){
    $sources=@{}
    foreach($row in (Read-Json ($p+'carrand_source_assembly_dependencies_v2.json')).sources){$sources[$row.path.Replace('\','/')]=$row}
    foreach($job in @('carrand_northern_fixed_support_v1','carrand_contact_carry_support_v1')){
        $receipt=Read-Json ($e+$job+'.json');if(!$receipt.passed){throw 'Unsuccessful dependency witness'}
        foreach($row in $receipt.identities){$path=$row.path.Replace('\','/');if($path.EndsWith('.py')){$sources[$path]=@{path=$path;sha256=$row.sha256;bytes=$row.bytes}}}
    }
    foreach($n in @('carrand_registered_datum_v1.py','saral_driver_controls_v1.py','carrand_source_support_v2.py')){$sources[$t+$n]=Ref ($t+$n)}
    foreach($row in $sources.Values){if((Ref $row.path).sha256 -ne $row.sha256){throw ('Source changed '+$row.path)}}
    Write-New ($p+'carrand_datum_dependencies_v1.json') @{sources=@($sources.Values|Sort-Object path);scope='Frozen successful assembly/contact/water dependencies with registered datum reader and existing driver controls.'}
    $prior=Read-Json ($p+'carrand_contact_carry_support_v1.json');$inputs=@{}
    foreach($key in @('raise_mask','regional_support','calibration','scaffold_control')){$inputs[$key]=$prior.inputs[$key]}
    $inputs.registration=Ref ($p+'carrand_inventory_v3.json')
    Write-New ($p+'carrand_registered_datum_v1.json') @{inputs=$inputs;radius_native_cells=32;native_shape=@(7572,8192);scope='Full registered original mask; previous coarse interpolation and exact control residual rule.'}
}
$inputs=@{provenance_dependencies=(Ref ($p+'carrand_datum_dependencies_v1.json'));runtime_probe=(Ref ($e+'carrand_runtime_probe_v4.json'))}
switch($Stage){
    blend {$name='carrand_registered_blend_v1';$module='export_carrand_registered_blend_v1';$inputs.binding=Ref ($p+'carrand_registered_datum_v1.json');$inputs.prior_contact_support=Ref ($e+'carrand_contact_carry_support_v1.work/CARRAND_CONTACT_CARRY_SUPPORT_v1.json')}
    verify_blend {$name='carrand_registered_blend_verified_v1';$module='verify_carrand_registered_blend_v1';$inputs.source=Ref ($e+'carrand_registered_blend_v1.work/CARRAND_REGISTERED_BLEND_v1.json')}
    water {$name='carrand_northern_water_controls_v1';$module='export_carrand_northern_water_controls_v1';$inputs.fixed_support=Ref ($e+'carrand_northern_fixed_support_v1.work/CARRAND_NORTHERN_FIXED_SUPPORT_v1.json');$inputs.terrain=Ref ($p+'carrand_saral_terrain_v16.json');$inputs.northern_partition=(Read-Json ($p+'carrand_contact_carry_support_v1.json')).inputs.northern_partition}
    fixed {$name='carrand_northern_fixed_fields_v1';$module='build_carrand_northern_fixed_fields_v1';$inputs.water=Ref ($e+'carrand_northern_water_controls_v1.work/CARRAND_NORTHERN_WATER_CONTROLS_v1.json');$inputs.source_binding=Ref ($p+'carrand_source_prefix_reader_v1.json');$inputs.identities=(Read-Json ($p+'carrand_contact_carry_support_v1.json')).inputs.identities}
}
$profile=@{worker_module=$module;worker_api='profile';worker_source=(Ref ($t+$module+'.py'));inputs=$inputs}
if($Stage -eq 'fixed'){$profile.dy_km=2.246173509136839;$profile.dx_km=1.8429919900679752}
Write-New ($p+$name+'.json') $profile
@{profile=($p+$name+'.json');receipt=($e+$name+'.json');source=$module}|ConvertTo-Json
