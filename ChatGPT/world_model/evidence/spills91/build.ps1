param([string]$Part='native')
$ErrorActionPreference='Stop'
$p="$PSScriptRoot/../rotate88/rotate_r2_source.py"
$q="$PSScriptRoot/../spill80/stable_r3_source.py"
if((Get-FileHash $p).Hash -ne '8BBFD6FDB6D5575048DC81B1AB90F794DC22D1ACCE0E78A679795086EA491807' -or (Get-FileHash $q).Hash -ne 'C7B7D7F35F9C866E24BCB94706D98BFDE64044B1299DA6FAF373CA38AE8E0967'){throw 'Source mismatch'}
$a=Get-Content $p
$a[0]='"""Diagnostic spill paths. Keep depression identity and original heights."""'
$code=$a[0..141]+(Get-Content $q)[79..105]+(Get-Content "$PSScriptRoot/../network90/verify_r1_source.py")[143..149]+(Get-Content "$PSScriptRoot/common.in")
if($Part -eq 'charts'){$code+=$a[142..207]}
$code+=Get-Content "$PSScriptRoot/$Part.in"
($code -join "`n").Replace("if visited[j]:continue","if j<0 or j>=h.size or visited[j]:continue").Replace("level+.0005","level")|Set-Content "$PSScriptRoot/worker.py"
