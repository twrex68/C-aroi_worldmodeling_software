$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$dir=Resolve-Path build_r2/out
$images=[ordered]@{}
foreach($name in 'Base','Index','Borders','Geology','Structure','Local','Rivers','Lakes','IDs','Basins'){
    $images[$name]=[Convert]::ToBase64String([IO.File]::ReadAllBytes("$dir/$name.png"))
}
$review=Get-Content "$dir/Review.json" -Raw
$data=$review|ConvertFrom-Json
if($data.districts.Count -ne 105 -or $data.basins.Count -ne 21 -or $data.edges.Count -ne 19){throw 'coverage'}
$html=(Get-Content viewer.in -Raw).Replace('__DATA__',$review).Replace('__IMAGES__',($images|ConvertTo-Json -Compress))
$html|Set-Content LP-review.html -Encoding utf8NoBOM
$html.Split('<script>')[1].Split('</script>')[0]|node --check
if($LASTEXITCODE){throw 'script'}
Compress-Archive -Path LP-review.html,"$dir/*.csv","$dir/Plate.png","$dir/Map.png","$dir/Base.png" -DestinationPath LP-review.zip -Force
Get-ChildItem LP-review*|Select-Object Name,Length
