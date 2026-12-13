$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot/../../..").Path
$here=(Get-Location).Path
if($here -ne $root -or $root -notlike '*\.claude\worktrees\obligations-registry' -or
   (git rev-parse --show-toplevel).Replace('/','\') -ne $root -or
   (git branch --show-current) -ne 'codex/lp-ruling-validation'){throw "Wrong checkout. Expected obligations-registry on codex/lp-ruling-validation."}
$commit=git rev-parse --verify HEAD
if($LASTEXITCODE){throw 'No commit'}
$state=Get-Content "$PSScriptRoot/CANDIDATES.json" -Raw | ConvertFrom-Json
if($state.schema -ne 'lp-candidate-loop-v1' -or !$state.candidates.Count -or
   ($state.candidates.id | Sort-Object -Unique).Count -ne $state.candidates.Count){throw 'Candidate state smoke test failed'}
"$root @ $commit | CANDIDATES.json read | unique IDs passed | latest $($state.candidates[-1].id)"
