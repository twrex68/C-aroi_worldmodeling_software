"""Read back every registry field, original source images, and both location lookups independently."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry
from register import HERE, REG, ROOT, PREVIOUS, digest, read, save

def check(out):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    old=subprocess.check_output(['git','show','ac70cc631:'+REG.relative_to(ROOT).as_posix()],cwd=ROOT)
    assert hashlib.sha256(old).hexdigest()==read(PREVIOUS/'BINDING_INPUTS.json')['registry_sha256']
    rows={r['obligation_id']:r for r in Registry(str(root),str(REG)).rows}
    for old_row in json.loads(old)['obligations']:
        assert rows[old_row['obligation_id']]==old_row
    manifest=read(HERE/'BINDING_INPUTS.json')
    assert declared.record()['registry_sha256']==digest(REG)==manifest['registry_sha256']
    for file,sha in manifest['files'].items():
        assert digest(ROOT/file)==sha,file
    with REG.with_suffix('.csv').open(newline='',encoding='utf-8') as fp:
        records=list(csv.DictReader(fp))
    assert len(records)==len(rows)==422
    for record in records:
        r=rows[record['obligation_id']]
        projected=dict(r,sheets=' '.join(r['sheets']),values='; '.join(map(str,r['values'])),has_locator=bool(r['locator']))
        assert all(v==('' if projected[k] is None else str(projected[k])) for k,v in record.items())
    for id in manifest['fjord_obligations']:
        r=rows[id]
        s=(ROOT/r['source_file']).read_text(encoding='utf-8-sig').splitlines()[r['source_line']-1:]
        assert s[0].startswith(('> '+r['author_verbatim'],'> *"'+r['author_verbatim'].split(' ')[0]))
    outlines=read(HERE/'locate_r1/out/REGISTRATION.json')
    checks=[]
    for m in outlines['mouths']:
        y,x=map(int,m['native_face'])
        matches={r['obligation_id'] for r in Registry(str(root),str(REG)).check({'bbox':[y-1,x-1,y+2,x+2]})['hits']}
        assert {'OBL-D119-R13-OFFSHORE-VALLEYS','OBL-D120-R13-SHORELINE-CLEARANCE'}<=matches
        assert m['face_inside_circle_bounds']
        checks.append(m)
    assert read(HERE/'CARRY_OVER_LP.json')['rows']==read(PREVIOUS/'CARRY_OVER_LP.json')['rows']
    save(out/'CHECK.json',dict(status='PASS',registry_rows=len(rows),prior_unchanged=410,new_rows=12,mouths=checks,
                                registry_sha256=digest(REG),csv_sha256=digest(REG.with_suffix('.csv'))))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',required=True,type=Path)
    args,_=p.parse_known_args()
    args.out.mkdir(parents=True,exist_ok=True)
    check(args.out)
