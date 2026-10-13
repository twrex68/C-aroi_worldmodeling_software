param([Parameter(Mandatory=$true)][ValidateSet('first','recovery')][string]$Stage)
$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));Set-Location -LiteralPath $taskRoot
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/'
function Read-Json($path){[IO.File]::ReadAllText((Join-Path $taskRoot $path))|ConvertFrom-Json}
function Ref($path){$f=Join-Path $taskRoot $path;@{path=$path;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Gate($stageName,$stem){$path=$e+$stem+'.json';$r=Read-Json $path;$c=Read-Json $r.result.control.path;if(!$r.passed -or !$c.passed -or $r.accounting.active_processes -ne 0){throw ('Prerequisite incomplete: '+$stem)};@{stage=$stageName;receipt=(Ref $path);control=$r.result.control}}
$prior=Read-Json ($p+'carrand_northern_growth_step_v2.json');$deps=Read-Json $prior.inputs.provenance_dependencies.path
$source=Gate 'native_source' 'carrand_fit_region_012_source_verified_v1'
$prep=Gate 'driver_preparation' 'carrand_fit_region_012_preparation_verified_v1'
$fine=Gate 'resampling' 'carrand_fit_region_012_fine_verified_v1'
$geo=Gate 'geometry' 'carrand_fit_region_012_geometry_v1'
$round=Gate 'rounded_return' 'carrand_fit_region_012_return_rounding_v1'
$checkpoint=Gate 'checkpoint' 'carrand_floor_recovery_verified_v1'
$execution=$prior.execution;$execution.prerequisites=@($source,$prep,$fine,$geo,$round,$checkpoint)
$inputs=@{};foreach($prop in $prior.inputs.PSObject.Properties){if($prop.Name -ne 'provenance_dependencies'){$inputs[$prop.Name]=$prop.Value.path}}
$inputs.source=$source.control.path;$inputs.fine_grid=$fine.control.path;$inputs.native_geometry=$geo.control.path
$inputs.fine_start=$e+'carrand_fit_region_012_fine_start_v1.work/CARRAND_FIT_REGION_FINE_START_v1.json'
$inputs.return_rounding=$round.control.path
$worker=$t+'grow_carrand_fit_region_step_v1.py'
$extra=@($deps.sources.path)+@(($t+'carrand_native_return_v1.py'),$worker)
$signature='carrand-fit-region-012-fine-floor-v1|'+$fine.control.sha256+'|'+(Ref $inputs.engine).sha256+'|'+(Ref ($t+'saral_driver_growth_state_v4.py')).sha256+'|'+(Ref ($t+'carrand_erosion_floor_v2.py')).sha256
if($Stage -eq 'first'){$module='grow_carrand_fit_region_step_v1';$name='carrand_fit_region_012_growth_step_v1'}else{
 $growth=Gate 'growth' 'carrand_fit_region_012_growth_step_v1';$execution.phase='recovery';$execution.prerequisites+=@($growth)
 $inputs.previous_growth=$growth.control.path;$inputs.original_worker=$worker
 $module='verify_carrand_fit_region_recovery_v1';$name='carrand_fit_region_012_recovery_verified_v1'
}
& ($t+'prepare_carrand_followup_job_v1.ps1') -Name $name -Module $module -AdditionalInputs $inputs -Settings @{execution=$execution;algorithm_signature=$signature} -ExtraSources ($extra|Sort-Object -Unique)
@{prepared=$name;numeric_job_launched=$false}|ConvertTo-Json
