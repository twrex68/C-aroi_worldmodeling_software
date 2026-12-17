$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$dir=Resolve-Path ../../obligations/records/landforms_20261215
$v=Get-Content current-view.in -Raw
$panel='<details><summary>Earth examples for regional variety</summary><p>Optional inspiration for local terrain. No annotations needed.</p><select id="landChoice" style="width:100%"><option value="">Regional variety</option></select><p id="landDetail"></p></details>'
$v=$v.Replace('<details open><summary>Jump to a review area',$panel+'<details open><summary>Jump to a review area').Replace("el('track').onchange=switchPlate",((Get-Content land-panel.in -Raw)+"`nel('track').onchange=switchPlate"))
$v|Set-Content land-view.in
$s=(Get-Content current.ps1 -Raw).Replace('current-view.in','land-view.in').Replace('$images=@{}',('$data.landforms=Get-Content "'+$dir+'/landforms.json" -Raw|ConvertFrom-Json -AsHashtable'+"`n"+'$images=@{}')).Replace('-DestinationPath LP-current.zip',(',"'+$dir+'/landforms.json","'+$dir+'/LANDFORMS.txt" -DestinationPath LP-current.zip')).Replace('" ,"','","')
$s|Set-Content package-land.ps1
./package-land.ps1
Copy-Item LP-current.html LP-landforms.html -Force


