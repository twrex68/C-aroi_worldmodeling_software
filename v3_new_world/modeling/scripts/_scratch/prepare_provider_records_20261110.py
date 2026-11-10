"""Publish hash-checked text metadata from the retained provider archives.
REUSE CHECK: prepare_session_records_20261110 verifies original archive/member
identities. These public service URLs have no signed credentials to redact.
"""
from pathlib import Path
import hashlib, json, zipfile
root=Path(__file__).resolve().parents[4];cycle=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
out=cycle/'provider_metadata_public_20261110';out.mkdir();rows=[]
for name in ['ign_metadata_20261110','ea_metadata_20261110','ea_services_20261110','ea_catalogue_20261110']:
    folder=cycle/name/'out';m=read(folder/'manifest.json');archive=folder/'raw_gis_assets.zip'
    assert sha(archive)==m['archive_sha256'] and m['download_complete']
    with zipfile.ZipFile(archive) as z:
        for a in m['assets']:
            raw=z.read(a['member']);assert hashlib.sha256(raw).hexdigest()==a['sha256']
            raw.decode('utf-8')
            kind=a['content_type'];ext='json' if 'json' in kind else 'xml' if 'xml' in kind else 'html'
            dest=out/(name+'_'+a['id']+'.'+ext)
            with dest.open('xb') as f:f.write(raw)
            assert sha(dest)==a['sha256']
            rows.append(dict(path=dest.relative_to(root).as_posix(),bytes=len(raw),sha256=a['sha256'],
                original_archive_sha256=m['archive_sha256'],member=a['member'],url=a['url']))
responses=cycle/'ign_protocol_20261110/out'
for p in sorted(responses.glob('response_*.bin')):
    raw=p.read_bytes();assert json.loads(raw)=={'message':'Forbidden'}
    dest=out/('ign_'+p.stem+'.json')
    with dest.open('xb') as f:f.write(raw)
    assert sha(dest)==sha(p)
    rows.append(dict(path=dest.relative_to(root).as_posix(),bytes=len(raw),sha256=sha(p),
        original_path=p.relative_to(root).as_posix()))
testpath=root/'test-results/foreign-source-round-20261110-r1.json';test=read(testpath)
assert test['passed'] and test['tests_run']==270 and not test['skipped']
result=dict(schema='verified-provider-text-copies-v1',files=rows,derivation='Byte-identical public text copies; original ZIPs retained locally.',
    test_report=dict(path=testpath.relative_to(root).as_posix(),sha256=sha(testpath),tests=270,skips=0,seconds=test['seconds']),
    manifests=dict(v1_valid=True,v2_valid=True,production_ready=False),scientific_acceptance=False)
with (out/'INDEX.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2,ensure_ascii=False);f.write('\n')
assert read(out/'INDEX.json')==result
features=read(out/'ea_catalogue_20261110_survey_footprints.json')
print(json.dumps(dict(copies=len(rows),survey_matched=features['numberMatched'],survey_returned=features['numberReturned'],
    resolutions=sorted({str(f['properties']['resolution']) for f in features['features']}),
    years=sorted({str(f['properties']['year']) for f in features['features']}))))
