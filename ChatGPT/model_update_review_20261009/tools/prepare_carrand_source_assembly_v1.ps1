$ErrorActionPreference='Stop'
$root=(Get-Location).Path
function Ref([string]$Path) { $f=Get-Item -LiteralPath $Path; return @{path=$Path.Replace('\','/');sha256=(Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLower();bytes=$f.Length} }
function Save([string]$Path,$Value) { if(Test-Path -LiteralPath $Path){throw "Existing $Path"}; [System.IO.File]::WriteAllText((Join-Path $root $Path),($Value|ConvertTo-Json -Depth 60)+[Environment]::NewLine) }
$profiles='ChatGPT/world_model/profiles/';$evidence='ChatGPT/world_model/evidence/';$tools='ChatGPT/model_update_review_20261009/tools/'
$old=Get-Content -LiteralPath ($profiles+'carrand_island_numeric_support_v1.json') -Raw|ConvertFrom-Json -AsHashtable
$base=Get-Content -LiteralPath ($profiles+'carrand_background_family_v2.json') -Raw|ConvertFrom-Json -AsHashtable
$cfg=@{worker_module='verify_carrand_background_families_v1';worker_api='profile';worker_source=(Ref ($tools+'verify_carrand_background_families_v1.py'));inputs=@{}}
foreach($k in @('warp_y','warp_x','district_data','provenance_dependencies','runtime_probe')) {$cfg.inputs[$k]=$base.inputs[$k]}
$cfg.inputs.background=Ref ($evidence+'carrand_background_family_v2.work/CARRAND_BACKGROUND_FAMILY_v1.json')
$cfg.inputs.first_payload=Ref ($evidence+'carrand_background_family_v1.work/CARRAND_BACKGROUND_FAMILY_v1.npz')
Save ($profiles+'carrand_background_family_verified_v1.json') $cfg
$margin=Get-Content -LiteralPath ($profiles+'carrand_margin_fields_1_v1.json') -Raw|ConvertFrom-Json -AsHashtable
$families=Get-Content -LiteralPath ($profiles+'carrand_families_v1.json') -Raw|ConvertFrom-Json -AsHashtable
$binding=@{schema='carrand-source-prefix-reader-v1';native_shape=@(7572,8192);inputs=@{};layers=@();scope='Original source assembly through pass inheritance and uplift clamp. Family blending, stamp-base rise, current datum carry and driver growth remain.'}
foreach($k in @('partition','aux')) {$binding.inputs[$k]=$old.inputs[$k]}
foreach($k in @('reference','district_data','source')) {$binding.inputs[$k]=$margin.inputs[$k]}
$binding.inputs.args=$families.inputs.inherited_arguments
$binding.inputs.background=$cfg.inputs.background
$binding.inputs.regions=Ref ($evidence+'carrand_regional_source_support_v2.work/CARRAND_REGIONAL_SOURCE_SUPPORT_v1.json')
$binding.inputs.donors=Ref ($evidence+'carrand_global_pass_donors_v1.work/CARRAND_GLOBAL_POSTPASS_UPLAND_GROUPS_v1.json')
$binding.inputs.seed=Ref ($evidence+'carrand_seeded_starts_v1.work/CARRAND_SEEDED_STARTS_v1.json')
for($i=1;$i -le 6;$i++) { $ver=if($i -eq 5){2}else{1};$path=$evidence+"carrand_range_prefix_${i}_v${ver}.work/CARRAND_RANGE_SOURCE_PREFIX_v1.json"; $doc=Get-Content -LiteralPath $path -Raw|ConvertFrom-Json -AsHashtable;for($r=0;$r -lt $doc.ranges.Count;$r++){$binding.layers+=@{kind='ranges';range_position=$r;control=(Ref $path)}} }
for($i=1;$i -le 4;$i++) {$binding.layers+=@{kind='raw_stamps';control=(Ref ($evidence+"carrand_raw_stamp_prefix_${i}_v2.work/CARRAND_RAW_STAMP_PREFIX_v1.json"))}}
for($i=1;$i -le 2;$i++) {$binding.layers+=@{kind='margins';control=(Ref ($evidence+"carrand_margin_fields_${i}_v1.work/CARRAND_MARGIN_FIELDS_v1.json"))}}
$binding.layers+=@{kind='holes';control=(Ref ($evidence+'carrand_hole_fields_v1.work/CARRAND_HOLE_FIELDS_v1.json'))}
for($i=1;$i -le 12;$i++) {$ver=if($i -le 9){1}else{2};$binding.layers+=@{kind='fjords';control=(Ref ($evidence+"carrand_fjord_numeric_${i}_v${ver}.work/CARRAND_FJORD_NUMERIC_v1.json"))}}
$binding.layers+=@{kind='fjord_targets';control=(Ref ($evidence+'carrand_fjord_lone_targets_v1.work/CARRAND_FJORD_LONE_TARGETS_v1.json'))}
for($i=1;$i -le 3;$i++) {$binding.layers+=@{kind='lone_uplands';control=(Ref ($evidence+"carrand_lone_upland_numeric_${i}_v1.work/CARRAND_LONE_UPLAND_NUMERIC_v1.json"))}}
$binding.layers+=@{kind='legacy_islands';control=(Ref ($evidence+'carrand_legacy_island_numeric_v1.work/CARRAND_LEGACY_ISLAND_NUMERIC_v1.json'))}
for($i=1;$i -le 10;$i++) {$binding.layers+=@{kind='regions';control=(Ref ($evidence+"carrand_regional_numeric_${i}_v1.work/CARRAND_REGIONAL_NUMERIC_v1.json"))}}
$binding.layers+=@{kind='regional_targets';control=(Ref ($evidence+'carrand_regional_lone_targets_v1.work/CARRAND_REGIONAL_LONE_TARGETS_v1.json'))}
for($i=1;$i -le 4;$i++) {$binding.layers+=@{kind='contract_islands';control=(Ref ($evidence+"carrand_contract_island_numeric_${i}_v1.work/CARRAND_CONTRACT_ISLAND_NUMERIC_v1.json"))}}
Save ($profiles+'carrand_source_prefix_reader_v1.json') $binding
@{layers=$binding.layers.Count;range_layers=@($binding.layers|Where-Object kind -eq 'ranges').Count}|ConvertTo-Json -Compress
