"""Bounded morphology survey of existing water; no current or level inference."""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import inventory_carrand_v4 as inv
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_flow_guidance_v3.json'

def worker(report):
    cfg=load_json(PROFILE)
    for key in ('source_view','outlet_patch','previous_inventory','receiving_bindings'):
        assert file_identity(ROOT/cfg[key]['path'])['sha256']==cfg[key]['sha256'],key
    with np.load(ROOT/cfg['source_view']['path'],allow_pickle=False) as a: water=a['water_feature_id']
    with np.load(ROOT/cfg['outlet_patch']['path'],allow_pickle=False) as a: wet=a['wet_after']
    old=load_json(ROOT/cfg['previous_inventory']['path'])
    assert file_identity(ROOT/old['payload']['path'])['sha256']==old['payload']['sha256']
    with np.load(ROOT/old['payload']['path'],allow_pickle=False) as a: domain=a['domain']
    world,frame=inv.geometry(load_json(PKG/'profiles/carrand_inventory_v3.json'))
    dy=inv.length_km([[1700,4250],[1701,4250]],world,frame)
    dx=inv.length_km([[1700,4250],[1700,4251]],world,frame)
    clearance=ndi.distance_transform_edt(wet,sampling=(dy,dx))
    oy,ox=old['origin_yx']; rows=[]
    for radius in (10,15,20,25,30):
        labels,n=ndi.label(domain&(clearance>=radius),structure=ndi.generate_binary_structure(2,1))
        parts=[]
        for i,sl in enumerate(ndi.find_objects(labels),1):
            if sl is None: continue
            ys,xs=np.nonzero(labels[sl]==i)
            if len(ys)<25: continue
            ys+=sl[0].start; xs+=sl[1].start
            parts.append({'cells':len(ys),'centroid_native_yx':[float(ys.mean()+oy),float(xs.mean()+ox)],
                'bbox_native':[int(ys.min()+oy),int(ys.max()+oy+1),int(xs.min()+ox),int(xs.max()+ox+1)],
                'maximum_clearance_km':float(clearance[ys,xs].max())})
        rows.append({'radius_km':radius,'core_components':sorted(parts,key=lambda p:p['cells'],reverse=True)})
    bindings=load_json(ROOT/cfg['receiving_bindings']['path'])
    mouths={k:v['mouth_native_yx'] for k,v in bindings['primary_bindings'].items() if v['receiving_code']==5}
    write_new_json(report,{'passed':True,'sampling_km':[dy,dx],'survey':rows,'mouths':mouths,
        'scope':'Existing bank clearance, sampled in a local anisotropic metric. Core radius is an exploratory morphology threshold, not a physical width, bed, lake level or confluence boundary.'})

if __name__=='__main__': raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),)))
