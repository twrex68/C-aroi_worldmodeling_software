$ErrorActionPreference='Stop';$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$cache=@{}
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json}
function Identity($p){$p=[IO.Path]::GetFullPath($p);if(!$cache.ContainsKey($p)){$cache[$p]=@{sha256=(Get-FileHash -LiteralPath $p).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $p).Length}};$cache[$p]}
function Ref($p){$i=Identity (Join-Path $taskRoot $p);@{path=$p;sha256=$i.sha256;bytes=$i.bytes}}
function References($v){if($v -is [array]){foreach($x in $v){References $x};return};if($v -is [pscustomobject]){if($v.path -is [string] -and $v.sha256 -is [string]){$v};foreach($p in $v.PSObject.Properties){References $p.Value}}}
$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/'
$prior=Read-Json ($p+'carrand_system_contract_v75.json');$contract=Read-Json ($p+'carrand_system_contract_v76.json')
$proposal=Read-Json ($p+'carrand_northern_execution_policy_proposal_v1.json');$proof=Read-Json ($e+'carrand_northern_driver_budget_v1.work/CARRAND_NORTHERN_DRIVER_BUDGET_v1.json');$receipt=Read-Json ($e+'carrand_northern_driver_budget_v1.json')
$policy=Read-Json ($p+'bounded_host_policy_v1.json')
if($proposal.active -or $proposal.approved -or $contract.pending_execution_decision.approved -or $contract.solve_ready -or !$proof.passed -or !$receipt.passed -or $receipt.accounting.active_processes -ne 0){throw 'Execution standing mismatch'}
if($proof.driver_tile_cells -ne 7746264 -or $proof.retained_lower_bound_mib -le 256 -or $proof.pre_growth_lower_bound_mib -le 256 -or $proof.full_tile_growth_launched){throw 'Resource evidence mismatch'}
if((Ref ($p+'bounded_host_policy_v1.json')).sha256 -ne $proposal.prior_policy.sha256){throw 'Existing policy changed'}
foreach($v in $policy.limits.PSObject.Properties){if($receipt.limits.($v.Name) -ne $v.Value){throw 'Audit limits changed'};if($v.Name -notin @('memory_bytes','output_bytes') -and $proposal.proposed_limits.($v.Name) -ne $v.Value){throw 'Unexpected proposed limit change'}}
if($proposal.proposed_limits.memory_bytes -ne 4294967296L -or $proposal.proposed_limits.output_bytes -ne 134217728L){throw 'Proposed bounds mismatch'}
$ip=Read-Json ($e+'carrand_northern_driver_budget_v1.work/import_policy.json');if(!$ip.passed -or !$ip.heavy_imports_inside_owned_worker -or $ip.cache_prefix_created){throw 'Import policy mismatch'}
$unchanged=0
foreach($v in $prior.PSObject.Properties){if($v.Name -in @('supersedes','status','next_work','lone_contact_source_preparation')){continue};if(($v.Value|ConvertTo-Json -Depth 100 -Compress) -cne ($contract.($v.Name)|ConvertTo-Json -Depth 100 -Compress)){throw 'Prior contract changed'};$unchanged++}
foreach($v in $prior.lone_contact_source_preparation.PSObject.Properties){if(($v.Value|ConvertTo-Json -Depth 100 -Compress) -cne ($contract.lone_contact_source_preparation.($v.Name)|ConvertTo-Json -Depth 100 -Compress)){throw 'Prior source evidence changed'};$unchanged++}
$pres=Read-Json ($e+'carrand_data_preservation_v25.json');if(!$pres.passed -or $pres.assets.Count -ne 719){throw 'Preservation baseline mismatch'}
foreach($r in @($pres.assets)+@($pres.original_inputs)){$i=Identity (Join-Path $taskRoot $r.path);if($i.sha256 -ne $r.sha256 -or $i.bytes -ne $r.bytes){throw 'Preserved asset changed'}}
$exclude=@('ChatGPT/project_repository_20261009/TERRAIN_WORLDBUILDING_SOURCE_INDEX_2026-10-09.md','consulting - claude/README.md')
$files=@(& git -c core.quotepath=false ls-files --others --exclude-standard|Where-Object {$_ -notin $exclude -and $_ -match '^(ChatGPT/model_update_review_20261009/tools/|ChatGPT/world_model/)' -and [IO.Path]::GetExtension($_) -in @('.py','.ps1','.json','.jsonl','.log')})
$files+=@('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md','RUN_CONTROL.md','SARAL_INTEGRATION_AUDIT_2026-10-11.md')|ForEach-Object {'ChatGPT/world_model/'+$_}
$priorRefs=[Collections.Generic.HashSet[string]]::new();foreach($r in References $prior){[void]$priorRefs.Add($r.path+'|'+$r.sha256)};$checked=0
foreach($rel in $files){
    $file=Join-Path $taskRoot $rel
    if($rel.EndsWith('.ps1')){$tokens=$null;$errors=$null;[void][Management.Automation.Language.Parser]::ParseFile($file,[ref]$tokens,[ref]$errors);if($errors.Count){throw ('PowerShell syntax error '+$rel)}}
    if(!$rel.EndsWith('.json')){continue}
    foreach($r in References (Read-Json $rel)){
        if($priorRefs.Contains($r.path+'|'+$r.sha256)){continue}
        $target=if([IO.Path]::IsPathRooted($r.path)){$r.path}else{Join-Path $taskRoot $r.path};if(!(Test-Path -LiteralPath $target)){$target=Join-Path (Split-Path $file) $r.path}
        $i=Identity $target;if($i.sha256 -ne $r.sha256 -or ($null -ne $r.bytes -and $i.bytes -ne $r.bytes)){throw "Binding mismatch $rel -> $($r.path)"};$checked++
    }
}
$dest=$e+'carrand_driver_budget_delivery_v1.json';$files=@($files+$dest|Sort-Object -Unique)
$result=@{passed=$true;contract=(Ref ($p+'carrand_system_contract_v76.json'));proposal=(Ref ($p+'carrand_northern_execution_policy_proposal_v1.json'));preflight=(Ref ($e+'carrand_northern_driver_budget_v1.json'));retained_assets_reverified=719;original_inputs_reverified=2;existing_contract_fields_unchanged=$unchanged;bound_references_checked=$checked;existing_policy_unchanged=$true;larger_pilot_authorized=$false;larger_pilot_launched=$false;files_to_stage=$files;unrelated_files_preserved=$exclude;scope='Safe source-defined full-driver budget preflight and concrete pending author decision; full terrain remains unfinished.'}
$stream=[IO.File]::Open((Join-Path $taskRoot $dest),[IO.FileMode]::CreateNew);$writer=[IO.StreamWriter]::new($stream,[Text.UTF8Encoding]::new($false));try{$writer.Write(($result|ConvertTo-Json -Depth 100))}finally{$writer.Dispose()}
@{passed=$true;assets=719;references=$checked;unchanged_contract_fields=$unchanged;files=$files.Count}|ConvertTo-Json
