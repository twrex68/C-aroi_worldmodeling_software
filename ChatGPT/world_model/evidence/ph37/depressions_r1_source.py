"""Measure separate native-grid closure footprints and the number of true valley paths needed to reach them."""

import os
from pathlib import Path

import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree

from world_model.evidence.ph37.carve import load_controls
from world_model.evidence.ph37.guidecuts import inherited_paths
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json


HERE=Path(__file__).resolve().parent


def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination']);fields,key=load_controls(store)
    history=load_json(HERE/'route_r1/out/TERRAIN.json');assert history['source_key']==key
    packet=store/history['restart'];assert file_identity(packet)==history['identity']
    with np.load(packet) as f:
        p=f['coords'];z=f['height'];box=f['bbox'];chart=f['chart']; h,w=z.shape[1:]
    declared.require_inside('lp',box.tolist(),root=root)
    raw=np.empty_like(z)
    for stage in HERE.glob('carve_r*/out/CARVED.json'):
        part=load_json(stage)
        if part['source_key']!=key:continue
        source=store/part['restart'];assert file_identity(source)==part['identity']
        with np.load(source) as f:raw[f['indices']]=f['height']
    change=z-raw
    lo=p.min(axis=0); hi=p.max(axis=0)+1
    mask=np.zeros((hi-lo)*[h,w],bool)
    for k,(r,c) in enumerate((p-lo)*[h,w]):mask[r:r+h,c:c+w]=change[k]>25.
    labels,num=nd.label(mask); del mask
    sizes=np.bincount(labels.ravel());sizes[0]=0
    minimum=np.full(num+1,np.inf); max_depth=np.zeros(num+1)
    for k,(y,x) in enumerate((p-lo)*[h,w]):
        lab=labels[y:y+h,x:x+w]; i=lab>0
        np.minimum.at(minimum,lab[i],raw[k][i]); np.maximum.at(max_depth,lab[i],change[k][i])
    pos=np.full((num+1,4),-1,int)
    for k,(y,x) in enumerate((p-lo)*[h,w]):
        lab=labels[y:y+h,x:x+w]; hit=(lab>0)&(raw[k]==minimum[lab])
        iy,ix=np.where(hit); pos[lab[hit]]=np.column_stack((np.full(len(iy),k),iy,ix,np.ones(len(ix),int)))
    marked=np.argsort(sizes)[::-1][:100]
    controls=store/history['curved_control']
    with np.load(controls) as f:
        a=f['start_yx_km']; b=f['end_yx_km']; bed=f['start_bed_m']; weight=f['start_area_age_development_width_depth'][:,0]
    tree=cKDTree((a+b)*.5)
    chosen=np.zeros(len(a),bool);out=[]
    pitch=10512.070*np.radians(chart[2:])
    for i in marked:
        if sizes[i]==0:continue
        k,y,x,_=pos[i];assert k>=0
        point=(p[k]+[(y+.5)/h-.5,(x+.5)/w-.5])*fields['step_km']
        range_,segs=tree.query(point,k=128)
        true=weight[segs]>3.8
        suitable=true&(bed[segs]<raw[k,y,x]+35.)
        pick=int(np.flatnonzero(suitable)[0]) if suitable.any() else int(np.flatnonzero(true)[0]) if true.any() else 0
        if sizes[i]>=1000:chosen[segs[pick]]=True
        area=float(sizes[i]*np.prod(pitch)*np.cos(np.radians(chart[0]-p[k,0]*h*chart[2])))
        out.append(dict(samples=int(sizes[i]),dry_area_km2=area,native=p[k].tolist(),fine_rc=[int(y),int(x)],raw_floor_m=float(minimum[i]),
                        largest_old_fill_m=float(max_depth[i]),nearest_suitable_curve_km=float(range_[pick]),curve_segment=int(segs[pick]),
                        curve_area_km2=float(weight[segs[pick]]),curve_start_bed_m=float(bed[segs[pick]])))
    kept=inherited_paths(a,b,bed,chosen)
    write(args.out/'DEPRESSION_COMPONENTS.json',dict(status='DIAGNOSED',floor_rise_screen_m=25.,components=num,
          counts_over_sample_area=[int(np.count_nonzero(sizes>=v)) for v in (100,1000,10000,100000)],
          source_curve_segments=len(a),targeted_guides=int(chosen.sum()),targeted_segments_including_downstream=int(kept.sum()),
          covered_by_first_100=int(sum(v['samples'] for v in out)),all_samples_over_25m=int(sizes.sum()),components_detail=out))


if __name__=='__main__':dispatch(main)
