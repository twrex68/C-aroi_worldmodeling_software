$ErrorActionPreference='Stop';$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json -AsHashtable}
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Write-New($p,$v){$s=[IO.File]::Open((Join-Path $taskRoot $p),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,[Text.UTF8Encoding]::new($false));try{$w.Write(($v|ConvertTo-Json -Depth 100))}finally{$w.Dispose()}}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/'
$plan=Read-Json ($e+'carrand_northern_background_plan_v2.work/CARRAND_NORTHERN_BACKGROUND_PLAN_v2.json');$parts=@()
foreach($part in $plan.parts){$name='carrand_northern_background_part_'+$part.part+'_v1';$r=Read-Json ($e+$name+'.json');if(!$r.passed -or $r.accounting.active_processes -ne 0){throw 'Background part failed/not stopped'};$parts+=@{receipt=(Ref ($e+$name+'.json'));control=(Ref ($e+$name+'.work/CARRAND_NORTHERN_BACKGROUND_PART_v1.json'))}}
$first=Read-Json ($p+'carrand_northern_background_part_1_v1.json')
$inputs=@{plan=$first.inputs.plan;movable_source=(Ref ($e+'carrand_northern_source_manifest_v1.work/CARRAND_NORTHERN_SOURCE_MANIFEST_v1.json'));identities=$first.inputs.identities;ordinary_policy=(Ref ($p+'bounded_host_policy_v1.json'));runtime_probe=$first.inputs.runtime_probe;provenance_dependencies=$first.inputs.provenance_dependencies}
$cfg=@{worker_module='verify_carrand_northern_background_v1';worker_api='profile';worker_source=(Ref ($t+'verify_carrand_northern_background_v1.py'));inputs=$inputs;parts=$parts}
Write-New ($p+'carrand_northern_complete_source_v1.json') $cfg
'Full source verification profile prepared.'
