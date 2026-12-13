"""Losslessly retain the completed batch receipt after its independent queue readback."""
import gzip
import hashlib
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT/'ChatGPT'))
from world_model.evidence_retention import retained_bytes
from world_model.safe_io import file_identity,load_json
HERE=Path(__file__).resolve().parent
control=load_json(HERE/'CONTROL.json')
for job in control['jobs']:
    assert load_json(HERE/(job['id']+'_owner.result.json'))['accounting']['active_processes']==0
check=load_json(HERE/'check_r1/out/CHECK.json')
assert check['status']=='PASS' and load_json(HERE/'check_r1_owner.result.json')['exit_code']==0
store=Path('F:/LP-terrain')
rows={tuple(row['tile']):row for row in load_json(store/check['queue'])['completed']}
file=HERE/'regional_r2/out/BUILT.json'
raw=file.read_bytes();batch=json.loads(raw)
assert batch['status']=='PASS'
for row in batch['products']:
    assert rows[tuple(row['tile'])]==row
    assert file_identity(store/row['terrain'])==row['identity']
digest=hashlib.sha256(raw).hexdigest()
archive=HERE/'archived-reports'/(digest+'.json.gz')
archive.parent.mkdir(exist_ok=True)
if not archive.exists():archive.write_bytes(gzip.compress(raw,mtime=0))
assert gzip.decompress(archive.read_bytes())==raw
index=HERE/'REPORT_ALIASES.json'
aliases=load_json(index) if index.exists() else dict(scope='Lossless completed report retention',aliases={})
aliases['aliases']['regional_r2/out/BUILT.json']=dict(retained=archive.relative_to(HERE).as_posix(),
    encoding='gzip',sha256=digest,bytes=len(raw))
index.write_text(json.dumps(aliases,indent=2)+'\n',encoding='utf-8')
file.unlink()
assert retained_bytes(file)==raw
(HERE/'BATCH_RETENTION.json').write_text(json.dumps(dict(status='PASS',source_sha256=digest,
    exact_products_in_verified_queue=len(batch['products']),queue=check['queue'],
    queue_identity=file_identity(store/check['queue']),original_bytes=len(raw),
    compressed_bytes=archive.stat().st_size),indent=2)+'\n',encoding='utf-8')
