"""Diagnose guide samples inside full named-lake openings; no terrain writes."""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
import build_carrand_families_v1 as families
PROFILE=PKG/'profiles/carrand_channel_levels_v1.json'
def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError(k)
    part=families.payload(load_json(paths['partition']));domain=part['feature_code']>0;oy,ox=part['native_origin_yx']
    study=load_json(paths['study']);design=load_json(paths['design']);selection=load_json(paths['selection'])
    with np.load(paths['source_view'],allow_pickle=False) as a:water=a['water_feature_id']
    rows=[]
    for code,name in [(1,'carrand'),(2,'wuran'),(3,'osul')]:
        body=water==code
        if code==1:
            for pocket in study['lake_side_pockets']:
                for y,x in pocket['native_cells_yx']:body[y-oy,x-ox]=True
        mouth=ndi.binary_dilation(body,np.ones((3,3),bool))&domain;level=selection['lakes'][name]['design_surface_m'];hits=[]
        for edge in study['reaches']:
            p=np.array(edge['course_native_yx']);v=np.array(design['proposed_guide_m'] if edge['source']=='carrand' else edge['scenario_profiles_m'][1]);inside=mouth[p[:,0]-oy,p[:,1]-ox]
            for i in np.flatnonzero(inside):hits.append(dict(source=edge['source'],index=int(i),native_yx=p[i].tolist(),guide_m=float(v[i]),lake_m=level,difference_m=float(v[i]-level),feature_code=int(part['feature_code'][p[i,0]-oy,p[i,1]-ox])))
        rows.append(dict(lake=name,mouth_cells=int(mouth.sum()),samples=hits))
    write_new_json(report,dict(passed=True,openings=rows,scope='Read-only diagnosis of guide samples against actual full lake mouths.'))
if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(families.__file__),)))
