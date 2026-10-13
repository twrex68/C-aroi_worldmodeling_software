param([Parameter(Mandatory=$true)][ValidateSet('1','2','verify')][string]$Part)
$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));Set-Location -LiteralPath $taskRoot
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/'
function Read-Json($path){[IO.File]::ReadAllText((Join-Path $taskRoot $path))|ConvertFrom-Json}
function Ref($path){$f=Join-Path $taskRoot $path;@{path=$path;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
$complete=Read-Json ($e+'carrand_fit_region_012_noise_chain_v1/COMPLETE.json')
if(!$complete.passed -or $complete.completed.Count -ne 8){throw 'Noise chain incomplete'}
$old=Read-Json ($p+'carrand_native_preparation_part_2_v5.json');$oldDeps=Read-Json $old.inputs.provenance_dependencies.path
$context=Read-Json ($p+'carrand_fit_region_012_context_verified_v1.json')
$inputs=@{};foreach($prop in $old.inputs.PSObject.Properties){if($prop.Name -notin @('primary_attempt','provenance_dependencies')){$inputs[$prop.Name]=$prop.Value.path}}
$inputs.plan=$context.inputs.plan.path;$inputs.regional_source=$context.inputs.regional_source.path
$inputs.context_attempt=$e+'carrand_fit_region_012_context_verified_v1.work/CARRAND_FIT_REGION_CONTEXT_VERIFIED_v1.json'
$inputs.water_donors=$e+'carrand_fit_region_012_water_donors_v2.work/CARRAND_FIT_REGION_WATER_DONORS_v2.json'
$noises=@{};foreach($name in $complete.completed){$path=$e+'carrand_fit_region_012_noise_'+$name+'_v1.work/CARRAND_FIT_REGION_NOISE_v1.json';$doc=Read-Json $path;if(!$doc.passed){throw 'Noise control failed'};$noises[$name]=Ref $path}
$extra=@($oldDeps.sources.path)+@(($t+'carrand_fit_region_context_reader_v1.py'),($t+'carrand_fit_region_native_preparation_v1.py'))
$settings=@{execution=(Read-Json ($p+'carrand_postgrowth_groups_v1.json')).execution;parts=$context.parts;noises=$noises}
if($Part -eq 'verify'){
 $module='verify_carrand_fit_region_preparation_v1';$name='carrand_fit_region_012_preparation_verified_v1'
 foreach($row in @(@('primary',1),@('secondary',2))){$stem='carrand_fit_region_012_preparation_part_'+$row[1]+'_v1';$receipt=$e+$stem+'.json';$r=Read-Json $receipt;if(!$r.passed -or $r.accounting.active_processes -ne 0){throw 'Preparation half not passed'};$inputs[$row[0]]=$r.result.control.path;$inputs[$row[0]+'_receipt']=$receipt}
}else{
 $module='build_carrand_fit_region_preparation_v1';$name='carrand_fit_region_012_preparation_part_'+$Part+'_v1';$settings.part=[int]$Part
 if($Part -eq '2'){$r=Read-Json ($e+'carrand_fit_region_012_preparation_part_1_v1.json');if(!$r.passed -or $r.accounting.active_processes -ne 0){throw 'Primary half not passed'};$inputs.primary=$r.result.control.path}
}
& ($t+'prepare_carrand_followup_job_v1.ps1') -Name $name -Module $module -AdditionalInputs $inputs -Settings $settings -ExtraSources ($extra|Sort-Object -Unique)
@{prepared=$name;numeric_job_launched=$false}|ConvertTo-Json
