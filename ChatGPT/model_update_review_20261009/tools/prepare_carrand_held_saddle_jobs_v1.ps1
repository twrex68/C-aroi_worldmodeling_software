param([Parameter(Mandatory=$true)][ValidateSet('noise','donors','application','verification')][string]$Stage)
$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));Set-Location -LiteralPath $taskRoot
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/'
function Read-Json($path){[IO.File]::ReadAllText((Join-Path $taskRoot $path))|ConvertFrom-Json -AsHashtable}
function Ref($path){$f=Join-Path $taskRoot $path;@{path=$path;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Passed($name){$r=Read-Json ($e+$name+'.json');if(!$r.passed -or $r.accounting.active_processes -ne 0 -or $r.changed.Count){throw ('Prerequisite not terminal/passing '+$name)};$now=Ref $r.result.control.path;if($now.sha256 -ne $r.result.control.sha256 -or $now.bytes -ne $r.result.control.bytes){throw 'Prerequisite changed'};$r}
$source=Passed 'carrand_fit_region_143_source_verified_v1';$geo=Passed 'carrand_fit_region_143_saddle_geometry_v1'
$base=Read-Json ($p+'carrand_fit_region_143_saddle_geometry_v1.json');$deps=Read-Json $base.inputs.provenance_dependencies.path
$inputs=@{regional_source=$source.result.control.path;held_geometry=$geo.result.control.path;noise_source='v3_new_world/modeling/scripts/cearoi_noise_v1.py'}
$extras=@($deps.sources.path)+@(($t+'carrand_held_saddles_v1.py'))
if($Stage -eq 'noise'){
 $specs=@(12,6,3|ForEach-Object {@{id=('start'+$_);scale_km=$_;keys=@('lp','lem_v19','pass_start',$_);octaves=2;driver_dtype='<f4'}})
 $specs+=@{id='rim6';scale_km=6;keys=@('lp','lem_v20','pass_rim',6);octaves=2;driver_dtype='<f8'}
 foreach($spec in $specs){$name='carrand_fit_region_143_saddle_noise_'+$spec.id+'_v1';& ($t+'prepare_carrand_followup_job_v1.ps1') -Name $name -Module 'build_carrand_held_noise_v1' -AdditionalInputs $inputs -Settings @{execution=$base.execution;noise=$spec} -ExtraSources $extras;Write-Output $name}
}else{
 $settings=@{execution=$base.execution}
 if($Stage -eq 'donors'){$name='carrand_fit_region_143_saddle_donors_v1';$module='build_carrand_held_donors_v1'}else{
  $donors=Passed 'carrand_fit_region_143_saddle_donors_v1';$inputs.saddle_donors=$donors.result.control.path
  $noises=@{};foreach($id in @('start12','start6','start3','rim6')){$r=Passed ('carrand_fit_region_143_saddle_noise_'+$id+'_v1');$noises[$id]=$r.result.control}
  $settings.noises=$noises
  if($Stage -eq 'application'){$name='carrand_fit_region_143_saddles_applied_v1';$module='build_carrand_held_saddles_v1'}else{
   $r=Passed 'carrand_fit_region_143_saddles_applied_v1';$inputs.saddle_application=$r.result.control.path
   $name='carrand_fit_region_143_saddles_verified_v1';$module='verify_carrand_held_saddles_v1'
  }
 }
 & ($t+'prepare_carrand_followup_job_v1.ps1') -Name $name -Module $module -AdditionalInputs $inputs -Settings $settings -ExtraSources $extras
 Write-Output $name
}
