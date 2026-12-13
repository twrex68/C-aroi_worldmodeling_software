"""Losslessly archive stopped source snapshots and the superseded declaration copy."""
import gzip
import hashlib
import json
from pathlib import Path
import re
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[2]))
from world_model.evidence_retention import retained_bytes
control=json.loads((HERE/'CONTROL.json').read_bytes())
files=[(HERE/'OBLIGATIONS_before.json',None)]
for job in control['jobs']:
    assert re.fullmatch(r'[a-z]+_r[0-9]+',job['id'])
    result=json.loads((HERE/(job['id']+'_owner.result.json')).read_bytes())
    assert result['accounting']['active_processes']==0
    files.append((HERE/(job['id']+'_source.py'),job['sha256']))
index=HERE/'REPORT_ALIASES.json';doc=json.loads(index.read_bytes())
count=0;saved=0
for file,expected in files:
    if not file.exists():continue
    assert file.resolve().is_relative_to(HERE)
    raw=file.read_bytes();digest=hashlib.sha256(raw).hexdigest()
    if expected is not None:assert digest==expected
    archive=HERE/'archived-reports'/(digest+'.gz')
    if not archive.exists():archive.write_bytes(gzip.compress(raw,mtime=0))
    assert gzip.decompress(archive.read_bytes())==raw
    relative=archive.relative_to(HERE).as_posix()
    doc['aliases'][file.relative_to(HERE).as_posix()]=dict(retained=relative,encoding='gzip',sha256=digest,bytes=len(raw))
    for value in doc['aliases'].values():
        if value['sha256']==digest and value['bytes']==len(raw):value.update(retained=relative,encoding='gzip')
    index.write_text(json.dumps(doc,indent=2)+'\n',encoding='utf-8')
    file.unlink();assert retained_bytes(file)==raw
    count+=1;saved+=len(raw)-archive.stat().st_size
(HERE/'SOURCE_RETENTION.json').write_text(json.dumps(dict(status='PASS',retired_duplicate_source_files=count,
    saved_bytes=saved,exact_bytes_retained=True,current_executable_sources_unchanged=True),indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(files=count,saved_bytes=saved)))
