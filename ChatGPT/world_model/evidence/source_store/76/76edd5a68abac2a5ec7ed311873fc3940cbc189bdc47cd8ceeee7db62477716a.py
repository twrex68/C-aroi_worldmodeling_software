"""Bounded survey of the accepted Saral route and accepted lake-bed joins."""
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import inventory_carrand_v4 as inv
import survey_carrand_relief_v1 as survey

PROFILE=PKG/'profiles/saral_sections_survey_v1.json'

def worker(report):
    cfg=load_json(PROFILE)
    for row in cfg['inputs'].values():assert file_identity(ROOT/row['path'])['sha256']==row['sha256']
    route=load_json(ROOT/cfg['inputs']['route']['path']);main=np.array(route['features'][0]['course_native_yx'])
    world,frame=inv.geometry(load_json(ROOT/cfg['inputs']['geometry']['path']))
    t=frame.transform;r=world.planet.radius_m/1000
    lat=np.radians(t[3]+t[4]*main[:,1]+t[5]*main[:,0]);lon=np.radians(t[0]+t[1]*main[:,1]+t[2]*main[:,0])
    seg=2*r*np.arcsin(np.sqrt(np.clip(np.sin(np.diff(lat)/2)**2+np.cos(lat[:-1])*np.cos(lat[1:])*np.sin(np.diff(lon)/2)**2,0,1)))
    s=np.r_[0,np.cumsum(seg)]
    with np.load(ROOT/cfg['inputs']['mask']['path'],allow_pickle=False) as a:mask=a['water_feature_id']
    iy=np.rint(main[:,0]).astype(int)-1120;ix=np.rint(main[:,1]).astype(int)-2100
    code=mask[iy,ix]
    # Bind exact native bed support rather than deriving a new mouth depth.
    endpoint=[]
    for slug,idx in [('saral',0),('carrand',len(main)-1)]:
        rec=load_json(ROOT/cfg['inputs'][slug]['path'])
        with np.load(ROOT/rec['payload']['path'],allow_pickle=False) as a:
            y=int(round(main[idx,0]))-rec['origin_native_yx'][0];x=int(round(main[idx,1]))-rec['origin_native_yx'][1]
            hit=np.flatnonzero((a['cell_y']==y)&(a['cell_x']==x));assert hit.size==1
            dep=float(a['depth_m'][hit[0]])
        endpoint.append(dict(lake=slug,vertex=idx,native_yx=main[idx].tolist(),support_native_yx=[y+rec['origin_native_yx'][0],x+rec['origin_native_yx'][1]],water_m=rec['surface_m'],depth_m=dep,bed_m=rec['surface_m']-dep))
    pts=np.concatenate([np.array(f['course_native_yx']) for f in route['features']]);lo=np.floor(pts.min(axis=0)-30).astype(int);hi=np.ceil(pts.max(axis=0)+30).astype(int)+1
    bbox=[int(lo[0]),int(hi[0]),int(lo[1]),int(hi[1])]
    z=survey.read_crop(ROOT/cfg['inputs']['terrain']['path'],bbox)
    samples=[]
    for idx in np.unique(np.rint(np.linspace(0,len(main)-1,129)).astype(int)):
        y,x=np.rint(main[idx]).astype(int);yy=y-lo[0];xx=x-lo[1]
        local=z[max(0,yy-6):yy+7,max(0,xx-6):xx+7]
        samples.append(dict(vertex=int(idx),chainage_km=float(s[idx]),native_yx=main[idx].tolist(),feature_code=int(code[idx]),context_m=float(z[yy,xx]),context_p10_p50_p90_m=np.percentile(local,[10,50,90]).tolist()))
    wet_runs=[]
    for val in (1,4):
        ii=np.flatnonzero(code==val)
        wet_runs.append(dict(code=val,vertices=int(ii.size),first=int(ii.min()),last=int(ii.max()),first_chainage_km=float(s[ii.min()]),last_chainage_km=float(s[ii.max()])))
    out=report.parent/'SARAL_SECTION_SUPPORT_v1.json'
    data=dict(schema='saral-section-support-v1',inputs=cfg['inputs'],length_km=float(s[-1]),endpoint_beds=endpoint,main_feature_code_counts={str(int(k)):int(v) for k,v in zip(*np.unique(code,return_counts=True))},lake_runs=wet_runs,samples=samples,context_bbox=bbox,context_note='Inherited F80 only; new raised land is not assembled. No physical widths or hydraulic flow inferred.')
    write_new_json(out,data)
    npz=report.parent/'SARAL_SECTION_CONTEXT_v1.npz'
    with npz.open('xb') as f:np.savez_compressed(f,baseline_z=z,water_feature_id=mask[lo[0]-1120:hi[0]-1120,lo[1]-2100:hi[1]-2100],origin_native_yx=lo)
    write_new_json(report,dict(passed=True,control={'path':out.relative_to(ROOT).as_posix(),**file_identity(out)},context={'path':npz.relative_to(ROOT).as_posix(),**file_identity(npz)},length_km=float(s[-1]),endpoints=endpoint,lake_runs=wet_runs))

if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(inv.__file__),Path(survey.__file__)]))
