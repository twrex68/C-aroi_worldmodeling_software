"""Search every 50 m cell of original red 795's width for a course that keeps the revised banks intact."""
import argparse
import importlib.util
from pathlib import Path
import os
import traceback
import numpy as np
from scipy import ndimage
from world_model.obligations import declared
from world_model.lp_authored_fjord_junction import on_line
from plan import HERE,MODEL,load_json,save,POLICY,file_identity
from north import test


def main(out):
    data=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[280,6270,390,6407],root=data)
    spec=importlib.util.spec_from_file_location('northern_mouth_shore',HERE.parent/'of28/build.py');of=importlib.util.module_from_spec(spec);spec.loader.exec_module(of)
    reg=load_json(of.FR/'locate_r1/out/REGISTRATION.json');new=reg['revised']
    assert file_identity(of.FR/'REVISED.png')['sha256']==new['sha256']
    src=next(r for r in load_json(HERE/'plan_r2/out/ROOTS.json')['roots'] if r['id']=='LP_trunk_795')
    store=Path(load_json(POLICY)['destination'])
    meta=load_json(store/'restart/fjords/r13-1/revised-grid.json');face=np.array(meta['face_native_yx'])
    mat=np.array(meta['native_to_along_across_m']);bounds=meta['circled_region_native_yxyx']
    rev=of.signed(of.water_image(of.FR/'REVISED.png')[0])
    with np.load(data/of.NATIVE) as z:cls=z['cls']
    y0,x0=np.floor(face-[130,200]).astype(int);local=(y0,x0,of.signed(cls[y0:y0+261,x0:x0+401]<=1))
    path=(np.array(src['polyline'])-face)@mat
    # Use the original native-stroke curve, exact 50 m grid shared with the signed R13 tile,
    # and enough surrounding context to connect to the exact sill and cover its entire source width.
    lo=np.floor(np.minimum(path.min(axis=0),0)/50).astype(int)-80
    hi=np.ceil(np.maximum(path.max(axis=0),0)/50).astype(int)+81
    xx,yy=np.meshgrid(np.arange(lo[0],hi[0])*50,np.arange(lo[1],hi[1])*50)
    nat=np.stack((xx,yy),axis=-1)@np.linalg.inv(mat)+face
    y,x=nat.transpose(2,0,1);box=list(map(int,[np.floor(y.min()),np.floor(x.min()),np.ceil(y.max()+1),np.ceil(x.max()+1)]))
    declared.require_inside('lp',box,root=data)
    chart=of.coastline(y,x,cls,local,rev,new,bounds)
    protected=(y>=bounds[0]-8)&(x>=bounds[1]-8)&(y<=bounds[2]+8)&(x<=bounds[3]+8)
    salt=np.zeros_like(chart);salt[-lo[1],-lo[0]]=True
    salt=ndimage.binary_propagation(salt,mask=chart)
    dist,sta,total=on_line(xx,yy,path)
    stations=src['source_metadata']['stations']
    width=np.interp(sta/total,[p['frac'] for p in stations],[1000*p['width_km'] for p in stations])
    envelope=dist<=width*.5
    allowed=envelope&(~protected|chart)
    cap=np.hypot(xx-path[0,0],yy-path[0,1])<=width.flat[0]*0+500*stations[0]['width_km']
    seeds=cap&salt&allowed
    reach=ndimage.binary_propagation(seeds,mask=allowed)
    reached=reach&~protected
    assert seeds.any()
    # More generous second calculation allows the FULL mouth width throughout the stroke.
    loose=dist<=500*stations[0]['width_km']
    max_possible=ndimage.binary_propagation(seeds,mask=loose&(~protected|chart))
    collision=max_possible&~protected
    nearest=ndimage.distance_transform_edt(~salt)*50
    head=src['polyline'][-1]
    distance=np.hypot(xx-path[0,0],yy-path[0,1]);shoulder=reach&protected
    report=dict(schema='lp-795-lateral-passage-v1',id=src['id'],plate='LP-F4',original_mouth_width_m=1000*stations[0]['width_km'],
         half_width_m=500*stations[0]['width_km'],source_length_km=total/1000,d120_source=reg['revised']['sha256'],step_m=50,
         native_bounds=box,shape=list(envelope.shape),d120_sill_face=face.tolist(),source_last_yx=head,
         physical_mouth=test(),protected_wet_mouth_samples=int(seeds.sum()),reachable_original_envelope_cells=int(reach.sum()),
         reachable_distance_inward_km=float(sta[reach].max()/1000),native_coast_outside_revised_area_reached=bool(reached.any()),
         generous_constant_full_width_test_reaches_beyond_revision=bool(collision.any()),
         largest_inward_distance_full_width_km=float(sta[max_possible].max()/1000),
         nearest_out_of_revision_station_km=float(sta[envelope&~protected].min()/1000) if np.any(envelope&~protected) else None)
    for d in np.arange(0, min(30000,total),250.):
        j=(sta>=d)&(sta<d+100)&loose
        if j.any() and np.all(protected[j]) and not chart[j].any():
            report['first_full_width_dry_transect_km']=d/1000
            report['dry_transect_nearest_water_m']=float(nearest[j].min());break
    save(out/'PASSAGE.json',report)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args();a.out.mkdir(exist_ok=True,parents=True)
    try:main(a.out)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
