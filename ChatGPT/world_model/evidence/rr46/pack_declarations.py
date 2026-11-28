"""Keep exact prior declaration bytes while compacting their current JSON formatting."""
import gzip
import hashlib
import json
from pathlib import Path
import sys
BASE=Path(__file__).resolve().parents[1]
name=sys.argv[1]
assert name in ('rr46','rf47')
folder=BASE/name
assert not (folder/'checkpoint/CHECKPOINT.json').exists()
control=json.loads((folder/'CONTROL.json').read_bytes())
for job in control['jobs']:
    result=json.loads((folder/(job['id']+'_owner.result.json')).read_bytes())
    assert result['accounting']['active_processes']==0
index=folder/'DECLARATION_FORMAT.json'
records=json.loads(index.read_bytes()) if index.exists() else []
for file in [folder/'OBLIGATIONS.json',folder/'OBLIGATIONS_before.json']:
    if not file.exists():continue
    before=file.read_bytes();data=json.loads(before)
    after=(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n').encode()
    if before==after:continue
    digest=hashlib.sha256(before).hexdigest()
    archive=folder/'archived-declarations'/(digest+'.json.gz')
    archive.parent.mkdir(exist_ok=True)
    if not archive.exists():archive.write_bytes(gzip.compress(before,mtime=0))
    assert gzip.decompress(archive.read_bytes())==before and json.loads(after)==data
    file.write_bytes(after)
    assert json.loads(file.read_bytes())==data
    records.append(dict(file=file.name,original_sha256=digest,original_bytes=len(before),
        exact_original=archive.relative_to(folder).as_posix(),current_sha256=hashlib.sha256(after).hexdigest(),
        current_bytes=len(after),semantic_change=False))
index.write_text(json.dumps(records,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(round=name,archived_originals=len(records))))
