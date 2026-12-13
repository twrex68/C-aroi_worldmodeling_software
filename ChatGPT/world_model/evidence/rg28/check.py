"""Verify current ruling projection and geographic applicability against the earlier registry."""
import argparse
import csv
import json
import os
from pathlib import Path
import subprocess

from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry, parse_place
from register import HERE, REG, ROOT, PREVIOUS, digest, read, save

def check(out):
    data_root = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data_root)
    registry=Registry(str(data_root),str(REG))
    fields={r['obligation_id']:r for r in registry.rows}
    manifest=read(HERE/'BINDING_INPUTS.json')
    assert manifest['registry_sha256']==digest(REG)==declared.record()['registry_sha256']
    old_path=REG.relative_to(ROOT).as_posix()
    old_bytes=subprocess.check_output(['git','show','84a15f4da24acd4bb51cd45d8f984d13b820eb60:'+old_path],cwd=ROOT)
    import hashlib
    assert hashlib.sha256(old_bytes).hexdigest()==read(PREVIOUS/'BINDING_INPUTS.json')['registry_sha256']
    prior={r['obligation_id']:r for r in json.loads(old_bytes)['obligations']}
    new=set(fields)-set(prior)
    assert new==set(read(HERE/'register_r2/out/CHECK.json')['ids'])
    assert all(fields[k]==v for k,v in prior.items())
    for path,hashcode in manifest['files'].items():
        assert digest(ROOT/path)==hashcode,path
    with REG.with_suffix('.csv').open(encoding='utf-8',newline='') as stream:
        table=list(csv.DictReader(stream))
    assert len(table)==len(fields)
    for row in table:
        data=fields[row['obligation_id']]
        projected=dict(data,sheets=' '.join(data['sheets']),values='; '.join(map(str,data['values'])),has_locator=bool(data['locator']))
        assert all(v==('' if projected[k] is None else str(projected[k])) for k,v in row.items())
    for key in new:
        row=fields[key]
        assert (ROOT/row['source_file']).read_text(encoding='utf-8').splitlines()[row['source_line']-1]=='> '+row['author_verbatim']
    matches={}
    for query in ('2349,7130','2990,5600'):
        spec,_=parse_place(registry,query)
        hits={r['obligation_id'] for r in registry.check(spec)['hits']}
        matches[query]=sorted(hits&new)
        assert {'OBL-D116-LP-FULL-BUILD','OBL-D117-LP-PRODUCTION-STORE'}<=hits
        assert ('OBL-D116-LP-24-74-CHANNEL-STAGES' in hits)==(query=='2349,7130')
    assert read(HERE/'CARRY_OVER_LP.json')['rows']==read(PREVIOUS/'CARRY_OVER_LP.json')['rows']
    save(out/'CHECK.json',dict(status='PASS',prior_rows=len(prior),registry_rows=len(fields),coordinate_lookups=matches,
         policy=read(HERE/'EXTERNAL_RETENTION.json'),registry_sha256=digest(REG)))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',required=True,type=Path)
    args,_=p.parse_known_args()
    args.out.mkdir(exist_ok=True,parents=True)
    try:
        check(args.out)
    except Exception:
        import traceback
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
