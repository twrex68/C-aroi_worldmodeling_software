"""Measure the installed projected master at two source-qualified marked junctions."""
import argparse
import json
import os
from pathlib import Path
import traceback

import numpy as np
import rasterio
from rasterio.windows import Window
from rasterio.warp import transform
from cearoi_native_geom_v1 import NativeTransform
from world_model.obligations import declared
from world_model.safe_io import load_json, file_identity

HERE = Path(__file__).resolve().parent
STORE = Path('F:/LP-terrain')
VRT = 'terrain/fjords/s13/combined-c7337ef845d11d/LP-northern-fjords-50m.vrt'
PRO = 'drainage/fjords/s13/carve-profiles-v1.npz'
FRAME = 'v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json'
NORWAY = 'v3_new_world/modeling/intermediates/archive_s12_20260925/session_ce718594_20261004_06/builder_RET/code/norway_branching_stats.json'
MARKS = HERE.parent/'fb28/plan_r5/out/JUNCTIONS.json'
POLICY = HERE.parent/'rg28/EXTERNAL_RETENTION.json'
GEOG = '+proj=longlat +R=10512070 +no_defs'

def gate():
    root = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    return root

def save(path, value):
    path.write_text(json.dumps(value,indent=2,allow_nan=False)+'\n',encoding='utf-8')

def dispatch(fn):
    parser=argparse.ArgumentParser()
    for arg in ('out','work','root'):
        parser.add_argument('--'+arg,type=Path,required=True)
    a=parser.parse_args()
    a.out.mkdir(parents=True,exist_ok=True);a.work.mkdir(parents=True,exist_ok=True)
    try:fn(a)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise

def worldxy(tf,crs,co):
    la,lo=tf.latlon(*np.array(co).T)
    return np.array(transform(GEOG,crs,np.atleast_1d(lo),np.atleast_1d(la))).T

def survey(a):
    root=gate();tf=NativeTransform.from_json(root/FRAME)
    with np.load(STORE/PRO,allow_pickle=False) as z, rasterio.open(STORE/VRT) as ds:
        p={k:z[k] for k in ('feature_id','feature_offsets','parent_index','source_role','stage_m','status','native_yx','width_m','floor_m','chainage_m','source_start_m','root_index')}
        info=[]
        for mark in (q for q in load_json(MARKS) if q['trunk']['id'] in ('LP_trunk_258','LP_trunk_531')):
            ids=p['feature_id'];pair=np.array([np.flatnonzero(ids==mark[t]['id'])[0] for t in ('trunk','branch')],int)
            rows=[]
            for i in np.r_[pair,np.flatnonzero((p['parent_index']==pair[0])|(p['parent_index']==pair[1]))]:
                a0,a1=p['feature_offsets'][i:i+2];co=p['native_yx'][a0:a1];s=p['chainage_m'][a0:a1];xy=worldxy(tf,ds.crs,co)
                rows.append(dict(id=str(ids[i]),i=int(i),parent=int(p['parent_index'][i]),role=int(p['source_role'][i]),stage=float(p['stage_m'][i]),
                       width=np.around(p['width_m'][[a0,a1-1]],1).tolist(),floor=np.around(p['floor_m'][[a0,a1-1]],2).tolist(),
                       length=int(s[-1]),attach=int(p['source_start_m'][i]),first=xy[0].round().tolist(),last=xy[-1].round().tolist(),points=len(co)))
            ca=rows[1]['first'];ri,ci=ds.index(*ca);win=Window(ci-200,ri-200,400,400)
            data=ds.read(window=win)
            vals=np.isfinite(data)&(data!=ds.nodata)
            info.append(dict(pair=pair.tolist(),window=[int(win.col_off),int(win.row_off),400,400],bands=ds.descriptions,counts=[int(b.sum()) for b in vals],
                        features=rows,raw=[dict(id=r['id'],raw=r['raw_ink_hits'],n=len(r['native_poly'])) for r in mark['original_sources']]))
        save(a.out/'SCOUT.json',dict(candidates=info,profile_keys=z.files))
if __name__=='__main__':dispatch(survey)
