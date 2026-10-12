$ErrorActionPreference='Stop';$taskRoot=[IO.Path]::GetFullPath((Join-Path $PSScriptRoot '../../..'));$encoding=[Text.UTF8Encoding]::new($false)
function Read-Json($p){[IO.File]::ReadAllText((Join-Path $taskRoot $p))|ConvertFrom-Json}
function Ref($p){$f=Join-Path $taskRoot $p;@{path=$p;sha256=(Get-FileHash -LiteralPath $f).Hash.ToLowerInvariant();bytes=(Get-Item -LiteralPath $f).Length}}
function Write-Text($p,$v){$s=[IO.File]::Open((Join-Path $taskRoot $p),[IO.FileMode]::CreateNew);$w=[IO.StreamWriter]::new($s,$encoding);try{$w.Write($v)}finally{$w.Dispose()}}
function Write-New($p,$v){Write-Text $p ($v|ConvertTo-Json -Depth 100)}
$t='ChatGPT/model_update_review_20261009/tools/';$p='ChatGPT/world_model/profiles/';$e='ChatGPT/world_model/evidence/'
$runner=[IO.File]::ReadAllText((Join-Path $taskRoot ($t+'carrand_bounded_job_v2.py')))
$runner=$runner.Replace('*extra_sources,*sorted',"*(p for p in extra_sources if p.suffix=='.py'),*sorted")
$runner=$runner.Replace("configs=[Path(profile),policy_path,", "configs=[*(p for p in extra_sources if p.suffix=='.json'),Path(profile),policy_path,")
$runner=$runner.Replace("schema='bounded-carrand-adapter-v2'","schema='bounded-carrand-adapter-v3'")
Write-Text ($t+'carrand_bounded_job_v3.py') $runner
$launcher=[IO.File]::ReadAllText((Join-Path $taskRoot ($t+'launch_carrand_scoped_worker_v1.py'))).Replace('from carrand_bounded_job_v2 import','from carrand_bounded_job_v3 import')
Write-Text ($t+'launch_carrand_scoped_worker_v2.py') $launcher
$deps=Read-Json ($p+'carrand_scoped_geometry_dependencies_v1.json')
$deps.sources+=@(Ref ($t+'carrand_bounded_job_v3.py'));$deps.sources+=@(Ref ($t+'launch_carrand_scoped_worker_v2.py'))
Write-New ($p+'carrand_scoped_geometry_dependencies_v2.json') $deps
$profile=Read-Json ($p+'carrand_northern_geometry_v1.json');$profile.inputs.provenance_dependencies=Ref ($p+'carrand_scoped_geometry_dependencies_v2.json')
Write-New ($p+'carrand_northern_geometry_v2.json') $profile
Write-New ($e+'carrand_scoped_launcher_setup_findings_v1.json') ([ordered]@{schema='carrand-scoped-launcher-setup-findings-v1';numerical_jobs_started=0;native_faults=0;findings=@(
    @{source=(Ref ($t+'prepare_carrand_scoped_geometry_v1.ps1'));issue='CRLF-specific patch anchor failed on LF source after approval/policy had been saved; no runner or numerical worker created.';fix=(Ref ($t+'prepare_carrand_scoped_geometry_v2.ps1'));preservation='Existing approval/policy retained; v2 resumes setup with LF anchor.'},
    @{source=(Ref ($t+'launch_carrand_scoped_worker_v1.py'));runner=(Ref ($t+'carrand_bounded_job_v2.py'));issue='Parent provenance snapshot refused JSON approval/config files passed in the extra-source list. No Windows job started; empty v1 work folder retained.';fix=(Ref ($t+'carrand_bounded_job_v3.py'));launcher=(Ref ($t+'launch_carrand_scoped_worker_v2.py'));preservation='Separate Python source and JSON config snapshots; exact identities retained. Fresh v2 report/profile.'}
)} )
'Prepared corrected source/config snapshot separation; original files retained.'
