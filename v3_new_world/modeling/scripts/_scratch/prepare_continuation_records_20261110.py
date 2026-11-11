"""Publish verified provider text and test receipts, preserving original data.
REUSE CHECK: prepare_provider_records_20261110 verifies copied archive members.
Native HTTPS diagnostics contain transient cookies/IPs, so only selected public
status fields and the unmodified capability body are published from that probe.
"""
from pathlib import Path
import hashlib,json
import zipfile
root=Path(__file__).resolve().parents[4];cycle=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
out=cycle/'ea_pl_metadata_public_20261110';out.mkdir(exist_ok=True);rows=[]
for name in ['pl_python_recheck_20261110','pl_description_20261110','pl_sample_catalogue_20261110_r2']:
    folder=cycle/name/'out';m=read(folder/'manifest.json');archive=folder/'raw_gis_assets.zip'
    assert m['download_complete'] and sha(archive)==m['archive_sha256']
    with zipfile.ZipFile(archive) as z:
        for a in m['assets']:
            kind=a.get('content_type','')
            if not any(t in kind for t in ('xml','html','json')):continue
            raw=z.read(a['member']);assert hashlib.sha256(raw).hexdigest()==a['sha256'];raw.decode('utf-8')
            ext='json' if 'json' in kind else 'html' if 'html' in kind else 'xml'
            dest=out/(name+'_'+a['id']+'.'+ext)
            if not dest.exists():
                with dest.open('xb') as f:f.write(raw)
            assert sha(dest)==a['sha256']
            rows.append(dict(path=dest.relative_to(root).as_posix(),bytes=len(raw),sha256=a['sha256'],
                original_archive_sha256=m['archive_sha256'],member=a['member'],url=a['url']))
native=cycle/'pl_native_tls_probe_20261110/out';stats=read(native/'curl_stats.json');result=read(native/'RESULT.json')
assert result['returncode']==0 and stats['http_code']==200 and stats['ssl_verify_result']==0
raw=(native/'response.txt').read_bytes();assert hashlib.sha256(raw).hexdigest()==result['sha256']
dest=out/'native_tls_capabilities.xml'
with dest.open('xb') as f:f.write(raw)
assert sha(dest)==result['sha256']
reports=[]
for name in ['ea-pacing-local-20261110-r1.json','ea-pacing-local-20261110-r2.json']:
    p=root/'test-results'/name;r=read(p)
    reports.append(dict(path=p.relative_to(root).as_posix(),sha256=sha(p),tests=r['tests_run'],passed=r['passed'],
        skips=len(r['skipped']),seconds=r['seconds']))
assert reports[-1]['passed'] and reports[-1]['tests']==277 and reports[-1]['skips']==0
index=dict(schema='verified-provider-text-copies-v1',files=rows,
    native_tls=dict(body_path=dest.relative_to(root).as_posix(),body_sha256=result['sha256'],
        original_result_sha256=sha(native/'RESULT.json'),original_stats_sha256=sha(native/'curl_stats.json'),
        http_status=200,ssl_verify_result=0,client='curl 8.21.0 Windows Schannel',
        omitted='Transient response cookies and local/remote connection addresses remain only in local originals'),
    reports=reports,slow_wakeup_regression=read(root/'test-results/raw-pause-slow-baseline-20261110.json'),
    manifests=read(root/'test-results/ea-pacing-manifests-20261110.json'),scientific_acceptance=False)
with (out/'INDEX.json').open('x',encoding='utf-8') as f:json.dump(index,f,indent=2,ensure_ascii=False);f.write('\n')
assert read(out/'INDEX.json')==index
print(json.dumps(dict(public_texts=len(rows)+1,tests=reports[-1]['tests'])))
