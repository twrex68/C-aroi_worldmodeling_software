param([Parameter(Mandatory=$true)][ValidateRange(9,12)][int]$Part,[Parameter(Mandatory=$true)][ValidateSet('build','verify')][string]$Phase)
$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
function TaskRef($p){$f=Join-Path $taskRoot $p;@{path=$p;bytes=(Get-Item -LiteralPath $f).Length;sha256=(Get-FileHash -LiteralPath $f -Algorithm SHA256).Hash.ToLowerInvariant()}}
$taskBase='ChatGPT/world_model/profiles/carrand_fjord_numeric_'+$Part+'_v1.json'
$taskCfg=Get-Content -LiteralPath (Join-Path $taskRoot $taskBase) -Raw|ConvertFrom-Json -AsHashtable
$taskCfg.worker_kind=$Phase
$taskCfg.inputs.provenance_dependencies=TaskRef ('ChatGPT/world_model/profiles/carrand_fjord_'+$Phase+'_dependencies_v1.json')
$taskCfg.inputs.runtime_probe=TaskRef 'ChatGPT/world_model/evidence/carrand_runtime_probe_v3.json'
$taskCfg.versioned_continuation=@{incident=TaskRef 'ChatGPT/world_model/evidence/carrand_fjord_native_fault_v1.json';original_profile=TaskRef $taskBase;scope='Same numerical worker; pinned prior source closure replaces repeated unbounded parent AST collection. Runtime root cause remains unresolved. No installation, policy change or automatic retry.'}
if($Phase -eq 'verify'){
    $taskVersion=if($Part -eq 9){1}else{2}
    $taskCandidate='ChatGPT/world_model/evidence/carrand_fjord_numeric_'+$Part+'_v'+$taskVersion+'.work/CARRAND_FJORD_NUMERIC_v1.json'
    $taskDoc=Get-Content -LiteralPath (Join-Path $taskRoot $taskCandidate) -Raw|ConvertFrom-Json
    if(!$taskDoc.passed){throw 'Candidate must pass'}
    $taskCfg.inputs.candidate=TaskRef $taskCandidate
}
$taskKind=if($Phase -eq 'verify'){'verified_'}else{''}
$taskOut=Join-Path $taskRoot ('ChatGPT/world_model/profiles/carrand_fjord_numeric_'+$taskKind+$Part+'_v2.json')
if(Test-Path -LiteralPath $taskOut){throw 'Fresh profile required'}
[IO.File]::WriteAllText($taskOut,($taskCfg|ConvertTo-Json -Depth 20),[Text.UTF8Encoding]::new($false))
