param([Parameter(Mandatory=$true)][ValidateSet('plan','context')][string]$Stage)
$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));Set-Location -LiteralPath $taskRoot
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/'
function Read-Json($path){[IO.File]::ReadAllText((Join-Path $taskRoot $path))|ConvertFrom-Json -AsHashtable}
function Ref($path){$f=Join-Path $taskRoot $path;@{path=$path;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Passed($name){$r=Read-Json ($e+$name+'.json');if(!$r.passed -or $r.accounting.active_processes -ne 0 -or $r.changed.Count){throw ('Nonterminal prerequisite '+$name)};$now=Ref $r.result.control.path;if($now.sha256 -ne $r.result.control.sha256 -or $now.bytes -ne $r.result.control.bytes){throw 'Prerequisite changed'};$r}
$base=Read-Json ($p+'carrand_fit_region_012_context_verified_v1.json');$deps=Read-Json $base.inputs.provenance_dependencies.path
$inputs=@{};foreach($key in $base.inputs.Keys){if($key -notin @('provenance_dependencies','plan','regional_source')){$inputs[$key]=$base.inputs[$key].path}}
$inputs.held_passes=$e+'carrand_held_pass_support_v1.work/CARRAND_HELD_PASS_SUPPORT_v1.json'
$inputs.previous_failed_support_receipt=$e+'carrand_fit_region_143_preparation_support_v1.json'
$inputs.previous_failed_support_payload=$e+'carrand_fit_region_143_preparation_support_v1.work/CARRAND_FIT_REGION_PREPARATION_SUPPORT_v2.npz'
foreach($row in @(@('regional_source','source_verified'),@('saddle_application','saddles_applied'),@('saddle_verified','saddles_verified'),@('held_geometry','saddle_geometry'))){$r=Passed ('carrand_fit_region_143_'+$row[1]+'_v1');$inputs[$row[0]]=$r.result.control.path}
$settings=@{execution=$base.execution};$extra=@($deps.sources.path)+@(($t+'carrand_fit_region_context_reader_v2.py'))
if($Stage -eq 'plan'){$name='carrand_fit_region_143_preparation_support_v2';$module='inspect_carrand_fit_region_preparation_v2'}else{
 $name='carrand_fit_region_143_context_verified_v1';$module='verify_carrand_fit_region_context_v2'
 $r=Passed 'carrand_fit_region_143_preparation_support_v2';$inputs.plan=$r.result.control.path;$plan=Read-Json $r.result.control.path
 $parts=@();foreach($part in $plan.parts){$stem='carrand_fit_region_143_context_part_{0:D2}_v1' -f $part.part;$r=Passed $stem;$parts+=@{receipt=(Ref ($e+$stem+'.json'));control=$r.result.control}}
 $settings.parts=$parts
}
& ($t+'prepare_carrand_followup_job_v1.ps1') -Name $name -Module $module -AdditionalInputs $inputs -Settings $settings -ExtraSources ($extra|Sort-Object -Unique)
Write-Output $name
