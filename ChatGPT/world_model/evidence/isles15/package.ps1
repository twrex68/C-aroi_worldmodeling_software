$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$dir=Resolve-Path plates_r1/out
$images=@{}
foreach($file in Get-ChildItem "$dir/LP-ISL-*.png"){$images[$file.BaseName]=[Convert]::ToBase64String([IO.File]::ReadAllBytes($file.FullName))}
if($images.Count -ne 44){throw 'card count'}
$html=(Get-Content viewer.in -Raw).Replace('__MAP__',[Convert]::ToBase64String([IO.File]::ReadAllBytes("$dir/Locator.png"))).Replace('__ROWS__',(Get-Content "$dir/Islands.json" -Raw)).Replace('__IMGS__',($images|ConvertTo-Json -Compress))
$html|Set-Content Islands.html -Encoding utf8NoBOM
$html.Split('<script>')[1].Split('</script>')[0]|node --check
if($LASTEXITCODE){throw 'syntax'}
Compress-Archive -Path Islands.html,"$dir/LP-ISL-*.png","$dir/Plate-*.png","$dir/Locator.png","$dir/Islands.json" -DestinationPath Island-plates.zip -Force
