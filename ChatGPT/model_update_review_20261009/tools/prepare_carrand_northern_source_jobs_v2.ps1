param([Parameter(Mandatory=$true)][ValidateSet('plan','part','manifest')][string]$Stage,[int]$Part=0)
$ErrorActionPreference='Stop';$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json -AsHashtable}
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Write-New($p,$v){$stream=[IO.File]::Open((Join-Path $taskRoot $p),[IO.FileMode]::CreateNew);$writer=[IO.StreamWriter]::new($stream,[Text.UTF8Encoding]::new($false));try{$writer.Write(($v|ConvertTo-Json -Depth 100))}finally{$writer.Dispose()}}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/'
$inputs=@{provenance_dependencies=(Ref ($p+'carrand_datum_dependencies_v2.json'));runtime_probe=(Ref ($e+'carrand_runtime_probe_v4.json'))}
switch($Stage){
    plan {$name='carrand_northern_source_plan_v1';$module='plan_carrand_northern_source_v1';$inputs.group=Ref ($e+'carrand_northern_growth_membership_v1.work/CARRAND_NORTHERN_GROWTH_MEMBERSHIP_v1.json');$inputs.terrain=Ref ($p+'carrand_saral_terrain_v16.json')}
    part {
        if($Part -lt 1){throw 'Positive part required'}
        $plan=Read-Json ($e+'carrand_northern_source_plan_v1.work/CARRAND_NORTHERN_SOURCE_PLAN_v1.json')
        if(!$plan.passed -or $Part -gt $plan.parts.Count){throw 'Part outside schedule'}
        if($Part -gt 1){$pilot=Read-Json ($e+'carrand_northern_source_part_1_v2.json');if(!$pilot.passed){throw 'Measured pilot not passing'}}
        $name='carrand_northern_source_part_'+$Part+'_v2';$module='export_carrand_northern_source_part_v2'
        $inputs.plan=Ref ($e+'carrand_northern_source_plan_v1.work/CARRAND_NORTHERN_SOURCE_PLAN_v1.json')
        $inputs.reader_verified=Ref ($e+'carrand_cached_pass_reader_verified_v1.work/CARRAND_CACHED_PASS_READER_VERIFIED_v1.json');$inputs.source_binding=Ref ($p+'carrand_source_prefix_reader_v2.json');$inputs.datum_binding=Ref ($p+'carrand_registered_datum_v1.json')
        $prior=Read-Json ($p+'carrand_contact_carry_support_v1.json');$inputs.scaffold=$prior.inputs.scaffold;$inputs.northern_levels=$prior.inputs.northern_levels
    }
    manifest {
        $name='carrand_northern_source_manifest_v1';$module='verify_carrand_northern_source_manifest_v1'
        $inputs.plan=Ref ($e+'carrand_northern_source_plan_v1.work/CARRAND_NORTHERN_SOURCE_PLAN_v1.json');$inputs.fixed_fields=Ref ($e+'carrand_northern_fixed_fields_v1.work/CARRAND_NORTHERN_FIXED_FIELDS_v1.json')
        $plan=Read-Json $inputs.plan.path;$parts=@()
        foreach($row in $plan.parts){$job='carrand_northern_source_part_'+$row.part+'_v2';$receipt=Read-Json ($e+$job+'.json');if(!$receipt.passed){throw 'Part not passing'};$parts+=@{receipt=(Ref ($e+$job+'.json'));control=(Ref ($e+$job+'.work/CARRAND_NORTHERN_SOURCE_PART_v1.json'))}}
    }
}
$profile=@{worker_module=$module;worker_api='profile';worker_source=(Ref ($t+$module+'.py'));inputs=$inputs}
if($Stage -eq 'part'){$profile.part=$Part;$profile.dy_km=2.246173509136839;$profile.dx_km=1.8429919900679752}
if($Stage -eq 'manifest'){$profile.parts=$parts}
Write-New ($p+$name+'.json') $profile
@{profile=($p+$name+'.json');receipt=($e+$name+'.json');source=$module}|ConvertTo-Json
