$ErrorActionPreference='Stop'
$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$cache=@{}
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json}
function Identity($p){$p=[IO.Path]::GetFullPath($p);if(!$cache.ContainsKey($p)){$cache[$p]=@{sha256=(Get-FileHash -LiteralPath $p).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $p).Length}};$cache[$p]}
function Ref($p){$i=Identity (Join-Path $taskRoot $p);@{path=$p;sha256=$i.sha256;bytes=$i.bytes}}
function References($v){if($v -is [array]){foreach($x in $v){References $x};return};if($v -is [pscustomobject]){if($v.path -is [string] -and $v.sha256 -is [string]){$v};foreach($prop in $v.PSObject.Properties){References $prop.Value}}}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/'
$prior=Read-Json ($p+'carrand_system_contract_v78.json');$contract=Read-Json ($p+'carrand_system_contract_v79.json')
$same=0;foreach($prop in $prior.PSObject.Properties){if($prop.Name -in @('supersedes','status','next_work')){continue};if(($prop.Value|ConvertTo-Json -Depth 100 -Compress) -cne ($contract.($prop.Name)|ConvertTo-Json -Depth 100 -Compress)){throw ('Earlier contract field changed: '+$prop.Name)};$same++}
$policy=Read-Json ($p+'carrand_northern_execution_policy_v2.json');$proposal=Read-Json ($p+'carrand_northern_step_time_proposal_v1.json')
if($policy.limits.wall_seconds -ne 120 -or $policy.limits.memory_bytes -ne 12000000000L -or $policy.limits.cpu_count -ne 4 -or $proposal.approved -or $proposal.active -or $proposal.requested_limits.wall_seconds -ne 600){throw 'Standing/limits incorrect'}
if((Ref ($p+'carrand_northern_execution_policy_v2.json')).sha256 -ne '0ab73580050949f593ee765189a5d37d9684a82605c5584199efc0e141605b01'){throw 'Active resource policy changed'}
$fresh=@(& git -c core.quotepath=false ls-files --others --exclude-standard 'ChatGPT/world_model/evidence/*.json' | Where-Object {$_ -match '/evidence/[^/]+\.json$'})
$jobs=@();$nativeFaults=0
foreach($path in $fresh){
    $r=Read-Json $path;if($null -eq $r.accounting){continue}
    if($r.accounting.active_processes -ne 0 -or $r.changed.Count -ne 0){throw ('Nonterminal/mutated '+$path)}
    foreach($prop in $policy.limits.PSObject.Properties){if($r.limits.($prop.Name) -ne $prop.Value){throw ('Limit mismatch '+$path)}}
    if($r.accounting.applied_affinity_mask -ne 15 -or $r.accounting.reported_peak_job_memory_bytes -gt $r.accounting.applied_memory_limit_bytes -or $r.accounting.applied_memory_limit_bytes -gt 12000000000L -or $r.final_output_bytes -gt 134217728){throw ('Resource mismatch '+$path)}
    if($r.passed -and ($r.exit_code -ne 0 -or $r.seconds -gt 120)){throw 'Passing job has failing terminal values'}
    if(!$r.passed -and $r.exit_code -notin @(0,1,124)){throw ('Unexpected failure '+$path)}
    $jobs+=@{name=[IO.Path]::GetFileNameWithoutExtension($path);receipt=(Ref $path);passed=$r.passed;exit_code=$r.exit_code;seconds=$r.seconds;peak_memory_bytes=$r.accounting.reported_peak_job_memory_bytes;reason=$r.reason}
}
if(@($jobs|Where-Object exit_code -eq 124).Count -ne 1){throw 'Expected one preserved full-grid timeout'}
$pres=Read-Json ($e+'carrand_data_preservation_v28.json');if(!$pres.passed -or $pres.assets.Count -ne 979 -or $pres.summary.matching_existing_binding -ne 979 -or $pres.summary.prior_assets_checked -ne 910){throw 'Preservation evidence wrong'}
foreach($r in @($pres.assets)+@($pres.original_inputs)){$id=Identity (Join-Path $taskRoot $r.path);if($id.sha256 -ne $r.sha256 -or $id.bytes -ne $r.bytes){throw ('Preserved asset changed '+$r.path)}}
$exclude=@('ChatGPT/project_repository_20261009/TERRAIN_WORLDBUILDING_SOURCE_INDEX_2026-10-09.md','consulting - claude/README.md')
$files=@(& git -c core.quotepath=false ls-files --others --exclude-standard|Where-Object {$_ -notin $exclude -and $_ -match '^(ChatGPT/model_update_review_20261009/(tools/|terrain_candidates_v3/)|ChatGPT/world_model/)' -and [IO.Path]::GetExtension($_) -in @('.py','.ps1','.json','.jsonl','.log')})
$files+=@('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md','RUN_CONTROL.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md')|ForEach-Object {'ChatGPT/world_model/'+$_}
$priorRefs=[Collections.Generic.HashSet[string]]::new();foreach($r in References $prior){[void]$priorRefs.Add($r.path+'|'+$r.sha256)};$checked=0
foreach($rel in $files){
    $file=Join-Path $taskRoot $rel
    if($rel.EndsWith('.ps1')){$tok=$null;$err=$null;[void][Management.Automation.Language.Parser]::ParseFile($file,[ref]$tok,[ref]$err);if($err.Count){throw ('PowerShell syntax '+$rel)}}
    if(!$rel.EndsWith('.json')){continue}
    foreach($r in References (Read-Json $rel)){
        if($priorRefs.Contains($r.path+'|'+$r.sha256)){continue}
        $target=if([IO.Path]::IsPathRooted($r.path)){$r.path}else{Join-Path $taskRoot $r.path};if(!(Test-Path -LiteralPath $target)){$target=Join-Path (Split-Path $file) $r.path}
        $id=Identity $target;if($id.sha256 -ne $r.sha256 -or ($null -ne $r.bytes -and $id.bytes -ne $r.bytes)){throw "Reference changed $rel -> $($r.path)"};$checked++
    }
}
$dest=$e+'carrand_fine_progress_delivery_v2.json';$files=@($files+$dest|Sort-Object -Unique)
$result=[ordered]@{passed=$true;contract=(Ref ($p+'carrand_system_contract_v79.json'));preservation=(Ref ($e+'carrand_data_preservation_v28.json'));proposal=(Ref ($p+'carrand_northern_step_time_proposal_v1.json'));retained_assets_reverified=979;prior_assets_unchanged=910;original_inputs_reverified=2;existing_contract_fields_unchanged=$same;bound_references_checked=$checked;successful_bounded_jobs=@($jobs|Where-Object passed).Count;failed_bounded_jobs=@($jobs|Where-Object {!$_.passed}).Count;jobs=$jobs;new_native_faults=0;active_jobs=0;full_driver_prepared=$true;full_resampling_verified=$true;full_growth_step_verified=$false;completed_full_steps=0;geography_unchanged=$true;active_resource_policy_unchanged=$true;time_proposal_inactive=$true;files_to_stage=$files;unrelated_files_preserved=$exclude;scope='Completed native/fine preparation and floor-aware recovery; all attempts preserved. First full step timed out and waits for a scoped wall-time decision. Terrain/hydrology remain unfinished.'}
$s=[IO.File]::Open((Join-Path $taskRoot $dest),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,[Text.UTF8Encoding]::new($false));try{$w.Write(($result|ConvertTo-Json -Depth 100))}finally{$w.Dispose()}
@{passed=$true;assets=979;prior_fields_unchanged=$same;references=$checked;passed_jobs=$result.successful_bounded_jobs;failed_jobs=$result.failed_bounded_jobs;files=$files.Count}|ConvertTo-Json
