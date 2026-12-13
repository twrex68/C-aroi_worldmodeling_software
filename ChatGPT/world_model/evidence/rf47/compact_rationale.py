"""Remove repeated control quotations from an ended round's descriptive declaration."""
import copy
import gzip
import hashlib
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
control=json.loads((HERE/'CONTROL.json').read_bytes())
for job in control['jobs']:
    assert json.loads((HERE/(job['id']+'_owner.result.json')).read_bytes())['accounting']['active_processes']==0
file=HERE/'OBLIGATIONS.json'
history=HERE/'RATIONALE_COMPACTION.json'
raw=gzip.decompress((HERE/json.loads(history.read_bytes())['exact_original']).read_bytes()) if history.exists() else file.read_bytes()
before=json.loads(raw);after=copy.deepcopy(before)
for row in after['accept']:
    assert 'Existing control:' in row['reason']
    row['reason']='Carry this bound control forward exactly; full original rationale archived.'
    assert 'D-114' in row['authority'] and '27 November 2026' in row['authority']
    row['authority']='D-114, 2026-11-27; existing controls'
assert after['regions']==before['regions']
assert [{k:v for k,v in row.items() if k not in ('reason','authority')} for row in after['accept']]==[
    {k:v for k,v in row.items() if k not in ('reason','authority')} for row in before['accept']]
digest=hashlib.sha256(raw).hexdigest()
archive=HERE/'archived-declarations'/(digest+'.json.gz')
if not archive.exists():archive.write_bytes(gzip.compress(raw,mtime=0))
assert gzip.decompress(archive.read_bytes())==raw
blob=(json.dumps(after,ensure_ascii=False,separators=(',',':'))+'\n').encode()
file.write_bytes(blob)
(HERE/'RATIONALE_COMPACTION.json').write_text(json.dumps(dict(
    original_sha256=digest,exact_original=archive.relative_to(HERE).as_posix(),
    current_sha256=hashlib.sha256(blob).hexdigest(),all_owners_stopped=True,
    annotations_compacted_after_execution=True,accepted_ids_and_regions_unchanged=True,
    authorization_identifiers_and_dates_preserved=True,
    registry_and_ruling_text_unchanged=True,saved_bytes=len(raw)-len(blob)),indent=2)+'\n',encoding='utf-8')
index=HERE/'REPORT_ALIASES.json';aliases=json.loads(index.read_bytes())
for job in control['jobs']:
    snapshot=HERE/(job['id']+'_source.py')
    if not snapshot.exists():continue
    data=snapshot.read_bytes();sha=hashlib.sha256(data).hexdigest();assert sha==job['sha256']
    target=HERE/'archived-reports'/(sha+'.py.gz')
    if not target.exists():target.write_bytes(gzip.compress(data,mtime=0))
    assert gzip.decompress(target.read_bytes())==data
    aliases['aliases'][snapshot.name]=dict(retained=target.relative_to(HERE).as_posix(),encoding='gzip',sha256=sha,bytes=len(data))
    for entry in aliases['aliases'].values():
        if entry['sha256']==sha and entry['bytes']==len(data):entry.update(retained=target.relative_to(HERE).as_posix(),encoding='gzip')
    index.write_text(json.dumps(aliases,indent=2)+'\n',encoding='utf-8')
    snapshot.unlink()
