$ErrorActionPreference='Stop'
$p="$PSScriptRoot/../erode86/worker.py"
if((Get-FileHash $p).Hash -ne '2C1C24B8009452B4223AC2DE2D0BCC4C64A60EA557E884EA6743B3BA4BDEAC21'){throw 'baseline changed'}
$a=Get-Content $p
# Reuse verified registration, fork transport, audit and measurement routines.
$parts=$a[0..154]+@("D=E/'erode86'")+$a[344..493]+$a[555..567]+$a[599..602]+$a[619..644]
($parts -join "`n").Replace("out/'restored.npy'","D/'context_r1/out/restored.npy'")+"`n"+(Get-Content "$PSScriptRoot/check.in" -Raw)|Set-Content "$PSScriptRoot/worker.py"



