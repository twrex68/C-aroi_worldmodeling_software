"""Build one bounded chunk of approved plain frontages and retain resumable geometry."""
import argparse
import json
import os
from pathlib import Path
import traceback
import numpy as np
from terrain import PLAN,ROOT,HERE,profile,build,batches,NativeTransform,TRANSFORM,TRANSFORM_SHA,checked_sha
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity

def run(out):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    checked_sha(root/TRANSFORM,TRANSFORM_SHA)
    tr=NativeTransform.from_json(root/TRANSFORM);prof=profile()
    chunks=batches(load_json(PLAN)['tiles'])
    batch=int(os.environ['LP_DL_BATCH'])
    repair=bool(os.environ.get('LP_DL_REPAIR'))
    if repair:
        assert batch==len(chunks)
        src=load_json(HERE/'verify_r1/out/VERIFIED.json')
        held={r['id'] for r in src['held_for_shape']+src['unresolved_construction']}
        rows=[t for seq in chunks for t in seq if t['id'] in held]
    else:
        rows=chunks[batch]
    if os.environ.get('LP_DL_PILOT')=='1':rows=rows[:3]
    result=dict(batch=batch,plan=file_identity(PLAN),chunk_count=len(chunks),total=len(rows),built=[],held=[],failures=[])
    for tile in rows:
        try:
            result_row,arrays=build(root,tile,tr,prof,repair_shape=repair)
            if arrays is None:
                result['held'].append(dict(id=tile['id'],**result_row))
            else:
                blob=out/(tile['id']+'.npz')
                np.savez_compressed(blob,**arrays)
                result['built'].append(dict(**tile,**result_row,blob=file_identity(blob)))
        except Exception:
            result['failures'].append(dict(id=tile['id'],error=traceback.format_exc()))
            if len(result['failures'])>=3 and not result['built']:break
        finally:
            (out/'BUILD.json').write_text(json.dumps(result,allow_nan=False)+'\n',encoding='utf-8')
    if not result['built']:raise RuntimeError('No measured elevations from this batch')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True)
    a,_=p.parse_known_args();a.out.mkdir(exist_ok=True,parents=True)
    try:run(a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
