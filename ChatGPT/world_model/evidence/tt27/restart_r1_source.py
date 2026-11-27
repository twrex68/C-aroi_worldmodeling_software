"""Interrupt publication before the commit and verify recovered tile bytes against a clean run."""
import argparse
import json
import os
from pathlib import Path

from world_model.district_carver import execute
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json, resolve_asset


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for key in ('root','work','out'):
        p.add_argument('--'+key,type=Path,required=True)
    args=p.parse_args()
    args.work.mkdir(parents=True,exist_ok=True)
    args.out.mkdir(parents=True,exist_ok=True)
    here=Path(__file__).resolve().parent
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    req=here/'build_r1/w/p14_30.json'
    clean=here/'build_r1/out/p14_30/journal'
    target=args.out/'restarted'
    reached=[]

    class PlannedInterruption(Exception):
        pass

    def stop(phase):
        reached.append(phase)
        if phase=='blob_published':
            raise PlannedInterruption()

    try:
        execute(req,root,target,on_phase=stop)
    except PlannedInterruption:
        pass
    assert 'blob_published' in reached and not (target/'journal/commit-000001.json').exists()
    state=execute(req,root,target,resume=True)
    journal=target/'journal'
    clean_rec=load_json(clean/'commit-000001.json')
    recovered=load_json(journal/'commit-000001.json')
    assert state==clean_rec['state']==recovered['state']
    assert file_identity(clean/'commit-000001.json')==file_identity(journal/'commit-000001.json')
    identity=file_identity(resolve_asset(journal,recovered['blob']['path']))
    assert identity==file_identity(resolve_asset(clean,clean_rec['blob']['path']))
    result=dict(basin='P14',tiles=len(state['trunk_tiles']),stopped_at=reached[-1],
                clean_and_recovered_payload=identity,
                clean_and_recovered_commit=file_identity(journal/'commit-000001.json'))
    (args.out/'RESTART.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
