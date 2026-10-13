param([Parameter(Mandatory=$true)][ValidateSet('start','K','D','U','acc','rounding','verify')][string]$Stage)
$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));Set-Location -LiteralPath $taskRoot
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/'
function Read-Json($path){[IO.File]::ReadAllText((Join-Path $taskRoot $path))|ConvertFrom-Json}
function Ref($path){$f=Join-Path $taskRoot $path;@{path=$path;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Gate($stageName,$stem){$path=$e+$stem+'.json';$r=Read-Json $path;$c=Read-Json $r.result.control.path;if(!$r.passed -or !$c.passed -or $r.accounting.active_processes -ne 0){throw ('Required job incomplete: '+$stem)};@{stage=$stageName;receipt=(Ref $path);control=$r.result.control}}
$sourceGate=Gate 'native_source' 'carrand_fit_region_012_source_verified_v1'
$geoGate=Gate 'geometry' 'carrand_fit_region_012_geometry_v1'
$prepGate=Gate 'driver_preparation' 'carrand_fit_region_012_preparation_verified_v1'
$execution=(Read-Json ($p+'carrand_postgrowth_groups_v1.json')).execution
$execution.prerequisites=@($sourceGate,$geoGate,$prepGate)
$inputs=@{source=$sourceGate.control.path;regional_source=$sourceGate.control.path;preparation=$prepGate.control.path;geometry=$geoGate.control.path}
$settings=@{execution=$execution}
$extra=@((Read-Json ($p+'carrand_fine_start_v1_dependencies.json')).sources.path)+@(($t+'carrand_fit_region_native_source_v1.py'),($t+'carrand_native_return_v1.py'))
if($Stage -eq 'start'){$module='build_carrand_fit_region_fine_start_v1';$name='carrand_fit_region_012_fine_start_v1'}else{
 $start=Gate 'fine_start' 'carrand_fit_region_012_fine_start_v1';$inputs.fine_start=$start.control.path
 if($Stage -eq 'rounding'){$module='verify_carrand_fit_region_return_rounding_v1';$name='carrand_fit_region_012_return_rounding_v1'}elseif($Stage -eq 'verify'){
  $module='verify_carrand_fit_region_fine_grid_v1';$name='carrand_fit_region_012_fine_verified_v1'
  $rounding=Gate 'return_rounding' 'carrand_fit_region_012_return_rounding_v1';$inputs.return_rounding=$rounding.control.path
  $pairs=@();foreach($field in @('K','D','U','acc')){$gate=Gate $field ('carrand_fit_region_012_fine_'+$field.ToLowerInvariant()+'_v1');$pairs+=@{receipt=$gate.receipt;control=$gate.control}}
  $settings.parameters=$pairs
 }else{$module='build_carrand_fit_region_fine_parameters_v1';$name='carrand_fit_region_012_fine_'+$Stage.ToLowerInvariant()+'_v1';$settings.field=$Stage}
}
& ($t+'prepare_carrand_followup_job_v1.ps1') -Name $name -Module $module -AdditionalInputs $inputs -Settings $settings -ExtraSources ($extra|Sort-Object -Unique)
@{prepared=$name;numeric_job_launched=$false}|ConvertTo-Json
