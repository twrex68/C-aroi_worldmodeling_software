param([Parameter(Mandatory=$true)][ValidateSet('verify','geometry')][string]$Stage)
$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));Set-Location -LiteralPath $taskRoot
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/'
function Read-Json($path){[IO.File]::ReadAllText((Join-Path $taskRoot $path))|ConvertFrom-Json}
function Ref($path){$f=Join-Path $taskRoot $path;@{path=$path;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
$r=Read-Json ($e+'carrand_fit_region_143_source_plan_v1.json');$plan=Read-Json $r.result.control.path
if(!$r.passed -or !$plan.passed -or $r.accounting.active_processes -ne 0 -or $plan.initial_region -ne 143){throw 'Plan not passed'}
$inputs=@{plan=$r.result.control.path;terrain=$p+'carrand_saral_terrain_v16.json';background_profile=$p+'carrand_northern_background_part_1_v1.json';held_passes=$e+'carrand_held_pass_support_v1.work/CARRAND_HELD_PASS_SUPPORT_v1.json'}
$base=Read-Json ($p+'carrand_fit_region_012_source_verified_v1.json');$deps=Read-Json $base.inputs.provenance_dependencies.path
$settings=@{execution=$base.execution}
if($Stage -eq 'verify'){
 $module='verify_carrand_fit_region_source_v2';$name='carrand_fit_region_143_source_verified_v1';$parts=@()
 foreach($part in $plan.parts){$path=$e+('carrand_fit_region_143_source_part_{0:D2}_v1.json' -f $part.part);$r=Read-Json $path;if(!$r.passed -or $r.accounting.active_processes -ne 0){throw 'Source part not terminal/passing'};$parts+=@{receipt=(Ref $path);control=$r.result.control}}
 $settings.parts=$parts
}else{
 $module='build_carrand_held_region_geometry_v1';$name='carrand_fit_region_143_saddle_geometry_v1'
 $r=Read-Json ($e+'carrand_fit_region_143_source_verified_v1.json');if(!$r.passed -or $r.accounting.active_processes -ne 0){throw 'Complete source not terminal/passing'}
 $inputs.regional_source=$r.result.control.path
}
& ($t+'prepare_carrand_followup_job_v1.ps1') -Name $name -Module $module -AdditionalInputs $inputs -Settings $settings -ExtraSources $deps.sources.path
@{prepared=$name;numeric_job_launched=$false}|ConvertTo-Json
