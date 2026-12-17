param([string]$Part)
$ErrorActionPreference='Stop'
$a=Get-Content "$PSScriptRoot/../spills91/verify_r1_source.py"
if($a[210] -notmatch '^def inventory'){throw 'source drift'}
$code=$a[0..209]+(Get-Content "$PSScriptRoot/common.in")+(Get-Content "$PSScriptRoot/$Part.in")
$code|Set-Content "$PSScriptRoot/worker.py"
