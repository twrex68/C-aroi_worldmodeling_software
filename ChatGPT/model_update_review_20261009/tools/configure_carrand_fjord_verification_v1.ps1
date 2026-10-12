param([Parameter(Mandatory=$true)][ValidateRange(1,12)][int]$Part)
$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
$taskCfg=Get-Content -LiteralPath (Join-Path $taskRoot ('ChatGPT/world_model/profiles/carrand_fjord_numeric_'+$Part+'_v1.json')) -Raw|ConvertFrom-Json -AsHashtable
$taskP='ChatGPT/world_model/evidence/carrand_fjord_numeric_'+$Part+'_v1.work/CARRAND_FJORD_NUMERIC_v1.json'
$taskAbs=Join-Path $taskRoot $taskP
$taskCandidate=Get-Content -LiteralPath $taskAbs -Raw|ConvertFrom-Json
if(!$taskCandidate.passed){throw 'Candidate must pass before verification configuration'}
$taskCfg.inputs.candidate=@{path=$taskP;bytes=(Get-Item -LiteralPath $taskAbs).Length;sha256=(Get-FileHash -LiteralPath $taskAbs -Algorithm SHA256).Hash.ToLowerInvariant()}
$taskOut=Join-Path $taskRoot ('ChatGPT/world_model/profiles/carrand_fjord_numeric_verified_'+$Part+'_v1.json')
if(Test-Path -LiteralPath $taskOut){throw 'Fresh profile required'}
[IO.File]::WriteAllText($taskOut,($taskCfg|ConvertTo-Json -Depth 20),[Text.UTF8Encoding]::new($false))
