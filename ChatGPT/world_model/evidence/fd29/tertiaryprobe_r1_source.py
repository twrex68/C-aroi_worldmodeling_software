"""Measure the actual physical fork and reachable extent of the three procedural tertiary arms."""
import argparse,traceback,os
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from world_model.obligations import declared
from world_model.lp_fjord_terrain import project
from inlet import atlas,save,NativeTransform
from finish import canonical
from heads import encode,sampled
from joint import TILE
def run(args):
    base=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=base)
    store,_,_,_,_,_,_=atlas.get_inputs();tf=NativeTransform.from_json(base/atlas.FRAME);p,_,_=canonical(store,tf)
    with np.load(store/TILE) as z:v={k:z[k] for k in z.files}
    g=v['grid_rc'];h=v['height_m'];own=v['feature'];r=v['source_root'];result=[]
    for f in np.unique(v['unconnected_source_feature']):
        a,b=p['feature_offsets'][f:f+2];pidx=p['parent_index'][f];root=p['root_index'][f];xy=p['native_yx'][a:b];arc=p['chainage_m'][a:b]
        y,x,sc=project(*tf.latlon(*xy.T));pts=np.column_stack((y,x));samples=sampled(p,tf,[f]);start=pts[0];end=pts[-1]
        rows={}
        for lab,mask in [('feature',own==f),('parent',own==pidx),('family',r==root)]:
            ids=np.flatnonzero(mask)
            if not len(ids):rows[lab]=None;continue
            dist,loc=cKDTree(g[ids]+.5).query(pts[[0,-1]]);j=ids[loc]
            rows[lab]=dict(first_last_cells=g[j].tolist(),first_last_own=own[j].tolist(),height_m=h[j].tolist(),distance_m=(dist*50/sc[[0,-1]]).tolist(),installed=len(ids),chain_range=[float(v['physical_source_station_m'][ids].min()),float(v['physical_source_station_m'][ids].max())])
        result.append(dict(feature=int(f),name=str(p['feature_id'][f]),parent=int(pidx),root=int(root),stage=float(p['stage_m'][f]),floor_range=p['floor_m'][[a,b-1]].tolist(),width=p['width_m'][[a,b-1]].tolist(),total_km=float(arc[-1]/1000),axis_first_last=pts[[0,-1]].tolist(),installed=rows))
    save(args.out/'PROBE.json',result)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for k in ('out','work','root'):ap.add_argument('--'+k,type=Path,required=True)
    a=ap.parse_args();a.out.mkdir(exist_ok=True,parents=True)
    try:run(a)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
