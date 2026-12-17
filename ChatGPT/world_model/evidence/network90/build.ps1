param([string]$Mode="test")
$ErrorActionPreference='Stop'
$file="$PSScriptRoot/../rotate88/rotate_r2_source.py"
if((Get-FileHash $file).Hash -ne '8BBFD6FDB6D5575048DC81B1AB90F794DC22D1ACCE0E78A679795086EA491807'){throw 'Unexpected source'}
$a=Get-Content $file
$a[0]='"""Nonbinding resolution-independent drainage. Grid sampling as in rotate88."""'
$code=$a[0..141]+(Get-Content $PSScriptRoot/graph.in)
if($Mode -eq 'test'){
    $code+=$a[142..148]+@('    graph=shared[name]')+$a[149..207]+(Get-Content $PSScriptRoot/trial.in)
}else{$code+=Get-Content $PSScriptRoot/check.in}
$code|Set-Content $PSScriptRoot/worker.py

