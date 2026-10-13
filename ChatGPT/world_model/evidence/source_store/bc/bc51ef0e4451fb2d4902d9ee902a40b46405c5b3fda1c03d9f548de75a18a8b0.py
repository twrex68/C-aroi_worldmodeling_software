"""Schedule every missing texture-support cell without adding growth ownership."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    context=load_json(bound(cfg['inputs']['postfit_context']))
    proof=load_json(bound(cfg['inputs']['postfit_verified']))
    assert context['passed'] and proof['passed'] and proof['inputs']['candidate']==cfg['inputs']['postfit_context']
    with np.load(bound(context['payload']),allow_pickle=False) as f:ids=f['texture_uncovered_index']
    h,w=context['native_shape'];yy,xx=ids//w,ids%w;block=128
    keys=(yy//block)*((w+block-1)//block)+xx//block
    tiles=[];parts=[];part=[];cells=0
    for number,key in enumerate(np.unique(keys),1):
        use=keys==key;y,x=yy[use],xx[use]
        b=[int(y.min()),int(y.max()+1),int(x.min()),int(x.max()+1)]
        count=(b[1]-b[0])*(b[3]-b[2])
        tile=dict(id='texture_%03d'%number,bbox=b,cells=count,required_cells=int(use.sum()))
        if cells+count>200000 and part:
            parts.append(dict(part=len(parts)+1,tiles=part,cells=cells));part=[];cells=0
        tiles.append(tile);part.append(tile);cells+=count
    if part:parts.append(dict(part=len(parts)+1,tiles=part,cells=cells))
    payload=report.parent/'CARRAND_TEXTURE_SOURCE_PLAN_v1.npz'
    with payload.open('xb') as stream:np.savez_compressed(stream,native_index=ids)
    dest=report.parent/'CARRAND_TEXTURE_SOURCE_PLAN_v1.json'
    checks=dict(all_required_cells_scheduled=sum(t['required_cells'] for t in tiles)==len(ids)==context['texture']['uncovered_source_cells'],
        nonoverlapping_block_tiling=len(tiles)==len(np.unique(keys)),all_parts_bounded=all(p['cells']<=200000 for p in parts))
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],native_shape=[h,w],parts=parts,
        payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),required_cells=len(ids),
        exported_rectangle_cells=sum(p['cells'] for p in parts),tiles=len(tiles),block_pixels=block,
        new_growth_cells=0,scope='Read current-datum source values for every missing composed texture-support cell. Rectangle extras provide overlap checks; neither raw erosion nor fitted values are synthesized.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
