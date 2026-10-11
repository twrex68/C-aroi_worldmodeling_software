"""Independently recompute named-lake coverage, volume, depths and fixed joins."""
from pathlib import Path
import math
import numpy as np
import inventory_carrand_v4 as inv
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_named_lake_beds_review_v2.json'


def worker(report):
    cfg=load_json(PROFILE);checks={};measure=[]
    stats=load_json(ROOT/cfg['inputs']['mask_record']['path'])
    first=load_json(ROOT/cfg['inputs']['carrand']['path'])
    with np.load(ROOT/first['inputs']['mask']['path'],allow_pickle=False) as a:whole=a['water_feature_id']
    world,frame=inv.geometry(load_json(ROOT/first['inputs']['geometry']['path']));t=frame.transform;R=world.planet.radius_m/1000
    if t[2]!=0 or t[4]!=0:raise ValueError('Verifier requires declared LP degree-axis grid')
    selection=load_json(ROOT/first['inputs']['selection']['path']);mask_origin=np.array([1120,2100])
    for lake in ['carrand','wuran','osul','saral']:
        ref=cfg['inputs'][lake];p=ROOT/ref['path'];r=load_json(p);checks[lake+'_control_identity']=file_identity(p)['sha256']==ref['sha256'];pp=ROOT/r['payload']['path']
        checks[lake+'_payload_identity']=file_identity(pp)['sha256']==r['payload']['sha256']
        with np.load(pp,allow_pickle=False) as a:y=a['cell_y'];x=a['cell_x'];depth=a['depth_m']
        lo=np.array(r['origin_native_yx']);gy,gx=y+lo[0],x+lo[1];cy,cx=gy-mask_origin[0],gx-mask_origin[1]
        checks[lake+'_exact_unique_named_cells']=len(y)==stats['area_by_code'][str(r['code'])]['cells'] and len(np.unique(gy*8192+gx))==len(y) and np.all(whole[cy,cx]==r['code'])
        # Independent exact spherical latitude-strip formula, not the
        # producer's cosine/sinc expression.
        phi=np.radians(t[3]+t[5]*gy);half=abs(math.radians(t[5]))/2;dl=abs(math.radians(t[1]));area=R*R*dl*(np.sin(phi+half)-np.sin(phi-half))
        total=float(area.sum());mean=float(np.dot(area,depth)/total);volume=float(np.dot(area,depth)/1000)
        checks[lake+'_area_matches_original']=abs(total/stats['area_by_code'][str(r['code'])]['area_km2']-1)<1e-10
        checks[lake+'_mean_recomputed']=abs(mean-r['parameters']['proposal_mean_depth_m'])<1e-7
        checks[lake+'_maximum_recomputed']=float(depth.max())==r['parameters']['proposal_maximum_depth_m']
        checks[lake+'_volume_recomputed']=abs(volume/r['volume_km3']-1)<1e-10
        checks[lake+'_positive_finite_depths']=np.isfinite(depth).all() and np.all(depth>0)
        checks[lake+'_individual_flat_water_preserved']=r['surface_m']==selection['lakes'][lake]['design_surface_m']
        cell_keys=y.astype(np.int64)*r['shape'][1]+x
        fixed={};interfaces=0;primaries=0;levels_exact=True
        for a in r['anchors']:
            yy,xx=a['cell_yx'];key=yy*r['shape'][1]+xx;fixed[key]=max(fixed.get(key,0),a['depth_m'])
            if a['kind']=='selected_northern_interface':interfaces+=1;levels_exact &= a['adjacent_surface_m']==r['surface_m']
            if a['kind']=='authored_primary_mouth':primaries+=1
        checks[lake+'_fixed_depth_support_exact']=all(float(depth[np.searchsorted(cell_keys,k)])==v for k,v in fixed.items())
        checks[lake+'_no_mouth_support_collisions']=len(r['coarse_anchor_collisions'])==0
        checks[lake+'_northern_surface_join_exact']=levels_exact
        checks[lake+'_all_28_osul_mouths_included']=primaries==(28 if lake=='osul' else 0)
        section=r['section'];section_depth=np.array(section['depth_m']);checks[lake+'_section_reaches_recorded_deepest']=float(section_depth.max())==r['maximum_depth_m'] and len(section_depth)==len(section['distance_km'])
        checks[lake+'_no_approval_or_hydrology_claim']=not r['bed_design_approved'] and not r['hydrology_computed'] and not r['terrain_adopted']
        measure.append(dict(lake=lake,area_km2=total,mean_depth_m=mean,maximum_depth_m=float(depth.max()),volume_km3=volume,interface_cells=interfaces,primary_mouths=primaries))
        del cell_keys
    checks['all_review_inputs_unchanged']=all(file_identity(ROOT/ref['path'])['sha256']==ref['sha256'] for ref in cfg['inputs'].values())
    write_new_json(report,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},check_count=len(checks),lakes=measure,scope='Independent candidate bed and separate-lake accounting checks; no scientific bathymetry validation or hydraulic solution.'))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(inv.__file__),)))
