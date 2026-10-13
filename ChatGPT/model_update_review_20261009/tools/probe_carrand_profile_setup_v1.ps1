param([Parameter(Mandatory=$true)][string]$Report)
$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
if(Test-Path -LiteralPath $Report){throw 'Fresh diagnostic required'}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/'
$source=[IO.File]::ReadAllText((Join-Path $taskRoot ($p+'carrand_postgrowth_groups_v1.json')))|ConvertFrom-Json -AsHashtable
$receipt=[IO.File]::ReadAllText((Join-Path $taskRoot ($e+'carrand_fit_region_143_preparation_support_v2.json')))|ConvertFrom-Json -AsHashtable
$plan=[IO.File]::ReadAllText((Join-Path $taskRoot $receipt.result.control.path))|ConvertFrom-Json -AsHashtable
$checks=@{profile_parsed=$source.execution.policy.path.EndsWith('carrand_northern_execution_policy_v3.json');support_passed=$receipt.passed;five_parts=$plan.parts.Count -eq 5}
$records=@()
foreach($part in $plan.parts){
 $sample=@{part=$part.part;tiles=$part.tiles;policy=$source.execution.policy;name=('carrand_fit_region_143_context_part_{0:D2}_v2' -f $part.part)}
 $json=$sample|ConvertTo-Json -Depth 50 -Compress;$round=$json|ConvertFrom-Json -AsHashtable
 $records+=@{part=$round.part;tiles=$round.tiles.Count;identical_name=$round.name -eq $sample.name}
}
$checks.dynamic_json_roundtrip=(@($records|Where-Object {!$_.identical_name}).Count -eq 0)
$parameter=[Linq.Expressions.Expression]::Parameter([int],'value')
$body=[Linq.Expressions.Expression]::Add($parameter,[Linq.Expressions.Expression]::Constant(7))
$lambda=[Linq.Expressions.Expression]::Lambda([Func[int,int]],$body,[Linq.Expressions.ParameterExpression[]]@($parameter))
$compiled=$lambda.Compile();$checks.dynamic_expression_compiled=$compiled.Invoke(5) -eq 12
$checks.profile_bytes_unchanged=(Get-FileHash -LiteralPath (Join-Path $taskRoot $receipt.result.control.path)).Hash.ToLowerInvariant() -eq $receipt.result.control.sha256
$out=@{passed=(@($checks.Values|Where-Object {!$_}).Count -eq 0);checks=$checks;records=$records;ps_version=$PSVersionTable.PSVersion.ToString();runtime=[Runtime.InteropServices.RuntimeInformation]::FrameworkDescription;fixture_only=$true;profiles_created=$false;terrain_launched=$false;host_stability_proven=$false;cause_established=$false}
$s=[IO.File]::Open($Report,[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,[Text.UTF8Encoding]::new($false));try{$w.Write(($out|ConvertTo-Json -Depth 40))}finally{$w.Dispose()}
if(!$out.passed){exit 1}
