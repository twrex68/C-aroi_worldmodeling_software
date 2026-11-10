"""Prepare reviewable source metadata and solver evidence without changing originals.
REUSE CHECK: close_linz_source_round_20261110 verifies archive/member identities.
Reuse that pattern; strip signed URL query strings only in public derivatives.
"""
from pathlib import Path
import hashlib, json, shutil, zipfile
from urllib.parse import urlsplit, urlunsplit
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence';cycle=ev/'LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(p,j):
    with p.open('x',encoding='utf-8') as f:json.dump(j,f,indent=2,ensure_ascii=False);f.write('\n')
def sanitize(v):
    if isinstance(v,dict):return {k:sanitize(x) for k,x in v.items()}
    if isinstance(v,list):return [sanitize(x) for x in v]
    if isinstance(v,str) and v.startswith(('https://','http://')):
        u=urlsplit(v);return urlunsplit((u.scheme,u.netloc,u.path,'',''))
    return v
out=cycle/'source_metadata_public_20261110';out.mkdir()
for folder in sorted(cycle.glob('elvis*20261110')):
    mpath=folder/'out/manifest.json'
    if not mpath.exists():continue
    manifest=read(mpath);archive=mpath.with_name('raw_gis_assets.zip')
    assert sha(archive)==manifest['archive_sha256']
    save(out/(folder.name+'_manifest.json'),dict(derivation='URL query strings removed; original unchanged locally',
        original_manifest_sha256=sha(mpath),manifest=sanitize(manifest)))
    with zipfile.ZipFile(archive) as z:
        for a in manifest['assets']:
            if a.get('bytes',0)>2_000_000 or 'member' not in a:continue
            raw=z.read(a['member']);assert hashlib.sha256(raw).hexdigest()==a['sha256']
            try:parsed=json.loads(raw)
            except (ValueError,UnicodeDecodeError):continue
            save(out/(folder.name+'_'+a['id']+'.json'),dict(original_member_sha256=a['sha256'],
                original_archive_sha256=manifest['archive_sha256'],derivation='URL query strings removed',data=sanitize(parsed)))
envdir=cycle/'solver_environment_20261110';install=root/'ChatGPT/world_model/.venv_install_20261110'
for name in ['BEFORE.json','WHEELS.json','INSTALLATION.json','pip_install_report.json','pip_check.log']:
    shutil.copy2(install/name,envdir/name)
reports=[]
for stem in ['solver-missing-baseline-20261110','solver-missing-fixed-20261110',
             'elvis-solver-local-20261110-r1','elvis-solver-local-20261110-r2']:
    p=root/'test-results'/f'{stem}.json';r=read(p)
    reports.append(dict(path=str(p),sha256=sha(p),passed=r['passed'],tests_run=r['tests_run'],
        skips=len(r['skipped']),errors=len(r['errors']),failures=len(r['failures']),seconds=r['seconds'],
        required_dependencies=r.get('required_dependencies')))
assert reports[-1]['passed'] and reports[-1]['tests_run']==270 and reports[-1]['skips']==0
save(envdir/'VERIFICATION.json',dict(reports=reports,installation_sha256=sha(envdir/'INSTALLATION.json'),
    isolated_user_site_probe=True,full_suite_env=dict(PYTHONNOUSERSITE='1',
    PYTHONUSERBASE='ChatGPT/world_model/.venv_install_20261110/absent-user-site'),
    failed_r1_cause='Supervisor fixture runtime DLL path assumed no venv',
    final_result='270 pass, zero skips; missing solver fails before discovery',production_acceptance=False))
p=root/'AGENTS.md';raw=p.read_bytes();nl=b'\r\n' if raw.split(b'\n',1)[0].endswith(b'\r') else b'\n'
entry=('**10 November author instruction - required solver and isolated project environment.** '
    'The author requested failure when Clarabel is missing and relocation out of Windows Roaming user-site. '
    'Use `ChatGPT/world_model/.venv/Scripts/python.exe` for local numerical/test work and '
    '`run_contract_tests_v5.py`, which requires an actual Clarabel import in every environment. '
    'The project environment is installed and verified: all 270 tests pass without skips with user-site unavailable. '
    'Keep the separate GIS pilot environment for rasterio/pyproj. Record: '
    '`ChatGPT/world_model/SOLVER_ENVIRONMENT_REPAIR_2026-11-10.md`. No terrain or mask hold is released.')
p.write_bytes(entry.encode()+nl+nl+raw)
p=root/'ChatGPT/project_repository_20261009/VERSION_CONTROL.md';raw=p.read_bytes()
raw=raw.replace(b"git config --local cearoi.python 'C:/Users/Zakalwe/AppData/Local/Programs/Python/Python313/python.exe'",
    b'git config --local cearoi.python "$(pwd -W)/ChatGPT/world_model/.venv/Scripts/python.exe"')
p.write_bytes(raw)
print('Sanitized provider derivatives and solver verification written; original records unchanged.')
