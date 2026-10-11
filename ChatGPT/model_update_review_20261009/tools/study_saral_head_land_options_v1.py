"""Compare two local head-bank treatments on the approved moved course."""
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import saral_bank_join_candidate_v2 as candidate
import saral_branch_banks_v1 as branch
import saral_wet_network_v2 as network
import saral_confluence_reader_v2 as confluence
import saral_width_revision_reader_v1 as mr
import saral_bank_preview_v2 as banks
import saral_continuous_terrain_v2 as original
import inventory_carrand_v4 as inv
PROFILE=PKG/'profiles/saral_head_land_options_v1.json'

def batch(model,pts):
    parts=[model.sample_xyz(pts[i:i+1024]) for i in range(0,len(pts),1024)]
    return {k:np.concatenate([p[k] for p in parts]) for k in parts[0]}

def worker(report):
    p=load_json(PROFILE)
    for r in p['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    prior=load_json(ROOT/p['inputs']['study']['path']);inp=prior['inputs']
    for r in inp.values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    main=mr.SaralWidthRevision(ROOT/inp['main']['path']);net=network.SaralWetNetwork(main,ROOT/inp['tributaries']['path']);k=net.ids.index(p['branch']);m=net.models[k];data=m.data;weight=np.clip(1-data['chainage_km']/p['head_taper_km'],0,1);weight=weight*weight*(3-2*weight);h=net.rows[k]['dry_terrace_height_m'];gentle={}
    for side in ['left','right']:
        key=side+'_rim_above_water_m';target=np.minimum(data[key],np.maximum(h+p['gentle_minimum_rim_above_terrace_m'],data['regional_support_m']-data['water_m']));gentle[key]=data[key]*(1-weight)+target*weight
    wide={'outer_join_km':prior['parameters']['branch_outer_join_km']['3']+(p['wide_head_outer_join_km']-prior['parameters']['branch_outer_join_km']['3'])*weight}
    with np.load(ROOT/inp['regional_support']['path'],allow_pickle=False) as f:coarse=f['coarse_plain_datum_m'];origin=f['native_origin_yx']
    step=load_json(ROOT/inp['scaffold']['path'])['parameters']['coarse_step_native_cells'];centre=m.xyz(*data['native_yx'][0]);lon=np.arctan2(centre[1],centre[0]);east=np.array([-np.sin(lon),np.cos(lon),0.]);north=np.cross(centre,east)
    def project(points):
        dot=np.clip(points@centre,-1,1);angle=np.arctan2(np.linalg.norm(np.cross(points,centre),axis=-1),dot);factor=np.divide(angle,np.sin(angle),out=np.ones_like(angle),where=angle>1e-12)*main.radius;return np.c_[(points@east)*factor,(points@north)*factor]
    axis=np.linspace(-p['half_extent_km'],p['half_extent_km'],p['pixels']);xx,yy=np.meshgrid(axis,axis);rho=np.hypot(xx,yy);direction=np.divide(xx[...,None]*east+yy[...,None]*north,rho[...,None],out=np.zeros((*rho.shape,3)),where=rho[...,None]>0);pts=(np.cos(rho/main.radius)[...,None]*centre+np.sin(rho/main.radius)[...,None]*direction).reshape(-1,3)
    near=main.nearest(centre[None]);j=near['segment'][0];ang=near['fraction'][0]*main.theta[j];foot=np.cos(ang)*main.a[j]+np.sin(ang)*main.tangent[j];tangent=foot-(foot@centre)*centre;tangent/=np.linalg.norm(tangent);ss=np.linspace(-2,float(near['distance_km'][0])+4,2001);section_pts=np.cos(ss/main.radius)[:,None]*centre+np.sin(ss/main.radius)[:,None]*tangent
    wet=batch(net,pts);saved=dict(axis_km=axis,head_course_en_km=project(m.xyz(*data['native_yx'].T)),main_locator_en_km=project(main.xyz(*main.data['native_yx'].T)),section_distance_km=ss,section_map_en_km=project(section_pts));checks={};rows=[]
    for tag,overrides in [('gentle',gentle),('wide',wide)]:
        model=candidate.SaralBankJoinCandidate(net,coarse,origin,step,prior['parameters'],{p['branch']:overrides});out=batch(model,pts);section=batch(model,section_pts)
        for key in ['solid_m','wet','water_m','depth_m','regional_m']:saved[tag+'_'+key]=out[key].reshape(xx.shape)
        for key in ['solid_m','water_m','regional_m']:saved[tag+'_section_'+key]=section[key]
        for key,value in overrides.items():saved[tag+'_override_'+key]=value
        checks[tag+'_accepted_water_and_bed_exact']=bool(np.array_equal(out['wet'],wet['wet']) and np.array_equal(out['water_m'],wet['water_m'],equal_nan=True) and np.array_equal(out['solid_m'][wet['wet']],wet['bed_m'][wet['wet']]))
        checks[tag+'_finite_surface']=bool(np.isfinite(out['solid_m']).all())
        checks[tag+'_bank_controls_after_8km_exact']=all(np.array_equal(v[weight==0],data[key][weight==0]) for key,v in overrides.items() if key in data)
        mb=model.models[k];heads={key:float(mb.data[key][0]) for key in ['left_rim_above_water_m','right_rim_above_water_m']};dry=~out['wet'];mainward=(ss>0)&(ss<float(near['distance_km'][0]));rows.append(dict(id=tag,head_rims_above_water_m=heads,outer_join_at_head_km=float(wide['outer_join_km'][0]) if tag=='wide' else 1.,head_water_m=float(data['water_m'][0]),dry_min_max_m=[float(out['solid_m'][dry].min()),float(out['solid_m'][dry].max())],mainward_section_highest_land_m=float(section['solid_m'][mainward].max()),bank_adjustment_taper_km=p['head_taper_km']))
    dest=report.parent/'SARAL_HEAD_LAND_OPTIONS_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,**saved)
    out=report.parent/'SARAL_HEAD_LAND_OPTIONS_v1.json';rec=dict(inputs=p['inputs'],upstream_inputs=inp,parameters={key:v for key,v in p.items() if key!='inputs'},payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),alternatives=rows,checks=checks,passed=all(checks.values()),selected=None,approved=False,scope='Only dry-bank treatment within the first 8 km of the selected moved head. Gentle retains the 4 m terrace and eases rims to local source support with a 6 m minimum, tapering back to original rims. Wide retains original rims and broadens the outer join from 1 to 4 km at the head, tapering back over 8 km. Wet controls and all other branch bank inputs are exact. Representative plain-source fitting; final land means and hydraulics remain unproven.')
    write_new_json(out,rec);write_new_json(report,dict(passed=rec['passed'],checks=checks,alternatives=rows,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))

if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(m.__file__) for m in [candidate,branch,network,confluence,mr,banks,original,inv]]))
