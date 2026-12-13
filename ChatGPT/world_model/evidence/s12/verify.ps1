param([string]$Job='sample_r2')
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
$owner=Get-Content "$PSScriptRoot/${Job}_owner.result.json" -Raw | ConvertFrom-Json
$gate=Get-Content "$PSScriptRoot/${Job}_owner.obligations.json" -Raw | ConvertFrom-Json
if(!$gate.allowed -or $owner.exit_code -ne 0 -or $owner.accounting.active_processes -ne 0 -or
    $owner.accounting.reported_peak_job_memory_bytes -gt 4294967296 -or $owner.elapsed_seconds -gt 600){throw 'Owner check failed'}
$catalog='F:/LP-terrain/restart/whole-LP/catalog-2fafd9e80655/products.csv'
if((Get-FileHash $catalog).Hash -ne 'fbbed9f76a110ea3c3d777601828c2beab85cff951bbee7f8f6d09b5d8ea764f'){throw 'Catalog changed'}
$index=@{}
Import-Csv $catalog|ForEach-Object {$index.Add($_.relative_file,$_)}
$packets=Get-Content "$PSScriptRoot/$Job/out/packets.jsonl"|ConvertFrom-Json
$families=Import-Csv "$PSScriptRoot/$Job/out/families.csv"
if(($packets.path|Sort-Object -Unique).Count -ne $packets.Count -or
   ($packets.family|Sort-Object -Unique).Count -ne $families.Count){throw 'Packet coverage'}
foreach($family in $families){
    $rows=@($packets|Where-Object family -eq $family.family)
    $bytes=0L
    $cells=0L
    $valid=0L
    $compressed=0L
    foreach($row in $rows){
        if($index[$row.path].sha256 -ne $row.sha256){throw $row.path}
        foreach($file in @($row.path)+@($row.companions)){$bytes+=[long]$index[$file].bytes}
        $cells+=$row.cells
        $valid+=$row.finite
        $compressed+=$row.field_bytes
    }
    if($bytes -ne $family.retained_bytes -or $cells -ne $family.cells -or $valid -ne $family.finite -or
       $rows.Count -ne $family.sampled -or [Math]::Abs($bytes/$cells-[double]$family.bytes_per_cell) -gt 1e-9 -or
       [Math]::Abs($compressed/$cells-[double]$family.field_only_per_cell) -gt 1e-9 -or
       ($valid -and [Math]::Abs($bytes/$valid-[double]$family.bytes_per_finite) -gt 1e-9)){throw $family.family}
}
"Verified $($packets.Count) packets, $($families.Count) families against $($index.Count) catalog records."
