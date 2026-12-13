"""Restore each coastal checkpoint type from F in a new working directory."""
import argparse
import os
import shutil
from pathlib import Path

from world_model import lp_coast_relief
from world_model.lp_coastal_ground import CoastalGround
from world_model.lp_reviewed_coast import ReviewedCoasts
from world_model.lp_seaward_plain import execute_seaward
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from publish import POLICY,save

def main(work,out):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    source=Path(load_json(POLICY)['destination'])
    work.mkdir(exist_ok=True,parents=True)
    coast=ReviewedCoasts(data)
    south=CoastalGround(data)
    seen={}
    for batch in sorted((source/'releases').glob('*.json')):
        record=load_json(batch)
        for name,identity in record['files'].items():
            if not name.endswith('/journal/commit-000001.json'):
                continue
            path=source/name
            doc=load_json(path)
            state=doc['state']
            if 'lp_seaward_plain.py' in state.get('code_sha256',{}):
                kind='first_mosaic'
            elif state.get('schema')=='lp-reviewed-coastal-height-v1':
                kind='southern' if 'lp_coastal_ground.py' in state['code_sha256'] else 'northern'
            elif batch.stem=='coastal-plain-relief-fit-7':
                kind='fitted'
            else:
                continue
            if kind in seen:
                continue
            site=work/kind
            shutil.copytree(path.parent,site/'journal')
            if kind=='first_mosaic':
                request=load_json(path.parent.parent/'BUILD.json')['request']
                restored=execute_seaward(request,data,site,resume=True)
            elif kind=='fitted':
                tile=path.parent.parent.name
                restored=lp_coast_relief.execute(data,tile,site,resume=True)
            else:
                tile=state['request']['id']
                restored=(south if kind=='southern' else coast).execute(tile,site,resume=True)
            assert restored==state
            assert file_identity(site/'journal'/path.name)==identity
            blob=doc['blob']
            assert file_identity(site/'journal'/blob['path'])=={k:blob[k] for k in ('bytes','sha256')}
            seen[kind]=dict(external_checkpoint=name,release=batch.stem,sha256=identity['sha256'])
    assert set(seen)=={'first_mosaic','northern','southern','fitted'},set(seen)
    save(out,dict(status='PASS',externally_restored=seen))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('out','work'):
        p.add_argument('--'+k,type=Path,required=True)
    args,_=p.parse_known_args()
    try:
        main(args.work,args.out)
    except Exception:
        import traceback
        args.out.mkdir(exist_ok=True,parents=True)
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
