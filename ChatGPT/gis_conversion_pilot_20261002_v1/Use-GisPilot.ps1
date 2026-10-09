# Dot-source this file to add the isolated GIS environment to this shell's PATH.
# Example: . .\Use-GisPilot.ps1
$cearoiPilotRoot = $PSScriptRoot
. (Join-Path $cearoiPilotRoot '.venv\Scripts\Activate.ps1')
$env:PROJ_NETWORK = 'OFF'
$env:PYTHONDONTWRITEBYTECODE = '1'
Write-Host 'Cearoi GIS pilot environment active: python and rio are on this shell PATH.'
