param([Parameter(Mandatory=$true)][string]$Campaign,[Parameter(Mandatory=$true)][string]$Script,[string]$Config='', [int]$Seconds=1200,[long]$Memory=1073741824,[long]$Bytes=536870912,[int]$Cpu=1)
$ErrorActionPreference='Stop'
$root=(Get-Location).Path
if ($Campaign -notmatch '^district_[a-z0-9_]+$' -or $Script -notmatch '^[a-z0-9_]+[.]py$') { throw 'Explicit safe campaign and script names required' }
if ($Seconds -lt 1 -or $Seconds -gt 3600 -or $Memory -gt 17179869184 -or $Bytes -gt 4294967296 -or $Cpu -gt 2) { throw 'Bounded collection envelope required' }
$py=Join-Path $root 'ChatGPT/gis_conversion_pilot_20261002_v1/.venv/Scripts/python.exe'
$env:PYTHONPATH=(Join-Path $root 'ChatGPT')+';'+(Join-Path $root 'v3_new_world/modeling/scripts')
$env:PYTHONDONTWRITEBYTECODE='1'
$env:OPENBLAS_NUM_THREADS='1'; $env:OMP_NUM_THREADS='1'; $env:MKL_NUM_THREADS='1'
$camp=Join-Path $root "ChatGPT/world_model/evidence/LP_R04_20261025/$Campaign"
if (!(Test-Path -LiteralPath $camp)) { New-Item -ItemType Directory -Path $camp | Out-Null }
$argsList=@('-B','-m','world_model.owned_process_v3','--project',$root,'--cwd',$root,'--work',"$camp/work",'--out',"$camp/out",'--report',(Join-Path $root "ChatGPT/world_model/evidence/${Campaign}_owner"),'--memory-bytes',$Memory,'--output-bytes',$Bytes,'--min-free-bytes',68719476736,'--wall-seconds',$Seconds,'--cpu-count',$Cpu,'--',$py,'-B',(Join-Path $root "v3_new_world/modeling/scripts/_scratch/$Script"))
if ($Config) { $argsList += (Join-Path $root $Config) }
& $py @argsList
exit $LASTEXITCODE
