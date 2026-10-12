$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'))
$taskRaw=Get-Content -LiteralPath (Join-Path $taskRoot 'ChatGPT/world_model/profiles/carrand_raw_stamps_v1.json') -Raw|ConvertFrom-Json -AsHashtable
$taskInputs=@{}
foreach($taskK in @('source','z13','reference')){$taskInputs[$taskK]=$taskRaw.inputs[$taskK]}
foreach($taskPair in @(
    @('stamps','carrand_raw_stamps_v1.work/CARRAND_RAW_STAMPS_v1.json'),
    @('families','carrand_raw_stamp_families_v1.work/CARRAND_RAW_STAMP_FAMILIES_v1.json'),
    @('families_verified','carrand_raw_stamp_families_verified_v1.work/CARRAND_RAW_STAMP_FAMILIES_VERIFIED_v1.json'),
    @('seed','carrand_raw_stamp_texture_seed_v1.work/CARRAND_RAW_STAMP_TEXTURE_v1.json'),
    @('fabric','carrand_raw_stamp_texture_fabric_v1.work/CARRAND_RAW_STAMP_TEXTURE_v1.json'),
    @('seed_verified','carrand_raw_stamp_texture_verified_seed_v1.work/CARRAND_RAW_STAMP_TEXTURE_VERIFIED_v1.json'),
    @('fabric_verified','carrand_raw_stamp_texture_verified_fabric_v1.work/CARRAND_RAW_STAMP_TEXTURE_VERIFIED_v1.json')
)){
    $taskP='ChatGPT/world_model/evidence/'+$taskPair[1];$taskAbs=Join-Path $taskRoot $taskP
    $taskInputs[$taskPair[0]]=@{path=$taskP;bytes=(Get-Item -LiteralPath $taskAbs).Length;sha256=(Get-FileHash -LiteralPath $taskAbs -Algorithm SHA256).Hash.ToLowerInvariant()}
}
for($taskI=1;$taskI -le 4;$taskI++){
    $taskStart=($taskI-1)*350000
    $taskStop=[Math]::Min($taskI*350000,1349448)
    $taskCfg=@{inputs=$taskInputs;slice=@($taskStart,$taskStop);supersedes_invalid_profile=('ChatGPT/world_model/profiles/carrand_raw_stamp_prefix_'+$taskI+'_v1.json')}
    if($taskCfg.slice.Count -ne 2 -or $taskStart -ge $taskStop -or $taskInputs.Count -ne 10){throw 'Invalid batch profile'}
    $taskP=Join-Path $taskRoot ('ChatGPT/world_model/profiles/carrand_raw_stamp_prefix_'+$taskI+'_v2.json')
    if(Test-Path -LiteralPath $taskP){throw 'Fresh profile required'}
    [IO.File]::WriteAllText($taskP,($taskCfg|ConvertTo-Json -Depth 20),[Text.UTF8Encoding]::new($false))
}
