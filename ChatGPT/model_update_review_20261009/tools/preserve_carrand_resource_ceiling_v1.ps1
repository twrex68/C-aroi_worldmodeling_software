$ErrorActionPreference='Stop';$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$encoding=[Text.UTF8Encoding]::new($false)
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Write-New($p,$v){$s=[IO.File]::Open((Join-Path $taskRoot $p),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,$encoding);try{$w.Write(($v|ConvertTo-Json -Depth 100))}finally{$w.Dispose()}}
$e='ChatGPT/world_model/evidence/';$t='ChatGPT/model_update_review_20261009/tools/'
$findings=[ordered]@{schema='carrand-resource-preparation-findings-v1';new_native_faults=0;failed_inventory=@{receipt=(Ref ($e+'carrand_driver_preparation_inventory_v1.json'));error=(Ref ($e+'carrand_driver_preparation_inventory_v1.work/worker.json'));preserved_payload=(Ref ($e+'carrand_driver_preparation_inventory_v1.work/CARRAND_PREPARATION_SUPPORT_v1.npz'));finding='Initial inventory compared every movable cell in the buffered tile with ownership of the selected connected group. It failed without a native fault. The driver intentionally holds unrelated groups within a tile buffer.';fix='v2 uses the original distance <=4 pixels and eight-connected grouping, selects the single group containing saved ownership, and proves exact membership. The 629,200 other domain cells stay outside the selected solve.'};diagnostic_correction=@{previous=(Ref ($e+'carrand_driver_preparation_inventory_v2.work/CARRAND_DRIVER_PREPARATION_INVENTORY_v2.json'));current=(Ref ($e+'carrand_driver_preparation_inventory_v3.work/CARRAND_DRIVER_PREPARATION_INVENTORY_v3.json'));finding='The optional family-relief diagnostic wrongly restricted the original family mask to class 4. v3 removes this restriction, finding 2,405 family-5 target cells. v2 remains a passing ownership record, not the current family diagnostic.'};prejob_setup=@{source=(Ref ($t+'prepare_carrand_driver_noise_v1.ps1'));fix=(Ref ($t+'prepare_carrand_driver_noise_v2.ps1'));finding='PowerShell comma/concatenation precedence produced one combined filename while assembling dependencies. No worker was launched or output created. v2 parenthesizes each concatenated path.'};known_future_requirements=@('Complete full-context Gaussian/nearest-water/stamp and whole-group statistics before driver preparation is certified.','The source contains current physical water as a separate mask; water-derived driver geometry must use it, including the removed barrier, while accepted islands remain dry.','The 1,555 movable dry-floor constraints require enforcement inside actual resampled erosion; source preservation alone is not an erosion proof.','The 126 MiB blob limit with a 128 MiB per-job output limit is an explicit storage bound, not proof that full fine-grid evolved checkpoints fit. Preserve every attempt; measure actual checkpoint size and cumulative journal output.')}
Write-New ($e+'carrand_resource_preparation_findings_v1.json') $findings
$base=[IO.File]::ReadAllText((Join-Path $taskRoot ($t+'audit_carrand_preservation_v22.ps1')))
$insert=@'
function Collect-NewReferences($value,$directory){
    if($value -is [array]){foreach($v in $value){Collect-NewReferences $v $directory};return}
    if($value -isnot [pscustomobject]){return}
    if($value.path -is [string] -and $value.sha256 -is [string] -and $value.path -match '\.(npy|npz|bin|png|jpg|jpeg)$'){
        $candidate=Join-Path $taskRoot $value.path
        if(!(Test-Path -LiteralPath $candidate)){$candidate=Join-Path $directory $value.path}
        if(Test-Path -LiteralPath $candidate){
            $resolved=[IO.Path]::GetFullPath($candidate)
            if($resolved.StartsWith($evidenceRoot+[IO.Path]::DirectorySeparatorChar,[StringComparison]::OrdinalIgnoreCase)){
                $rel=$resolved.Substring($taskRoot.Length+1).Replace('\','/')
                $extraBindings[$rel]=@{path=$rel;sha256=$value.sha256;bytes=$value.bytes}
            }
        }
    }
    foreach($prop in $value.PSObject.Properties){Collect-NewReferences $prop.Value $directory}
}
$newJobs=@('carrand_resource_ceiling_v1','carrand_resource_recovery_v1','carrand_driver_preparation_inventory_v1','carrand_driver_preparation_inventory_v2','carrand_driver_preparation_inventory_v3')
$newJobs+=@('fjord25','fjord8','fjord60','upland12','upland4','family12','family6','family3')|ForEach-Object {'carrand_driver_noise_'+$_+'_v1'}
foreach($name in $newJobs){
    foreach($file in Get-ChildItem -LiteralPath (Join-Path $evidenceRoot ($name+'.work')) -Recurse -File -Filter '*.json'){
        Collect-NewReferences (Read-Json $file.FullName) $file.DirectoryName
    }
}
$f=Join-Path $evidenceRoot 'carrand_resource_preparation_findings_v1.json';Collect-NewReferences (Read-Json $f) $evidenceRoot
'@
$anchor='$assets = [Collections.Generic.List[object]]::new()'
if(!$base.Contains($anchor)){throw 'Preservation insertion anchor absent'}
$base=$base.Replace($anchor,$insert+"`n"+$anchor)
$dest=Join-Path $taskRoot ($t+'audit_carrand_preservation_v23.ps1');$s=[IO.File]::Open($dest,[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,$encoding);try{$w.Write($base)}finally{$w.Dispose()}
& $dest -Previous ($e+'carrand_data_preservation_v26.json') -Report ($e+'carrand_data_preservation_v27.json')
