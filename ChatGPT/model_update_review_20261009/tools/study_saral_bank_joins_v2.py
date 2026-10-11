"""Measure physical local dry-bank joins without applying them to terrain."""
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
PROFILE=PKG/'profiles/saral_bank_join_study_v2.json'

def batched(model,pts):
    parts=[model.sample_xyz(pts[i:i+1024]) for i in range(0,len(pts),1024)]
    return {k:np.concatenate([p[k] for p in parts]) for k in parts[0]}

def worker(report):
    p=load_json(PROFILE)
    for r in p['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    assert load_json(ROOT/p['inputs']['network_verified']['path'])['passed']
    main=mr.SaralWidthRevision(ROOT/p['inputs']['main']['path']);net=network.SaralWetNetwork(main,ROOT/p['inputs']['tributaries']['path'])
    with np.load(ROOT/p['inputs']['regional_support']['path'],allow_pickle=False) as f:coarse=f['coarse_plain_datum_m'];origin=f['native_origin_yx']
    step=load_json(ROOT/p['inputs']['scaffold']['path'])['parameters']['coarse_step_native_cells'];model=candidate.SaralBankJoinCandidate(net,coarse,origin,step,p['parameters'])
    own=load_json(ROOT/p['inputs']['ownership']['path']);r=own['payload'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    with np.load(ROOT/r['path'],allow_pickle=False) as f:feature=f['generated_feature_except_pass_cols']
    box=own['bbox'];saved={};rows=[];checks={}
    lc=main.xyz(*main.data['native_yx'][len(main.data['native_yx'])//2]);ll=np.arctan2(lc[1],lc[0]);le=np.array([-np.sin(ll),np.cos(ll),0.]);ln=np.cross(lc,le)
    def project(points,c,e,n):
        dot=np.clip(points@c,-1,1);angle=np.arctan2(np.linalg.norm(np.cross(points,c),axis=-1),dot);factor=np.divide(angle,np.sin(angle),out=np.ones_like(angle),where=angle>1e-12)*main.radius;return np.c_[(points@e)*factor,(points@n)*factor]
    for index,course in enumerate(net.models):saved['locator_'+str(index)+'_en_km']=project(course.xyz(*course.data['native_yx'].T),lc,le,ln)
    saved['locator_patch_en_km']=np.stack([project(net.models[net.ids.index(q['branch'])].xyz(*net.models[net.ids.index(q['branch'])].data['native_yx'][0 if q['station']=='head' else -1])[None],lc,le,ln)[0] for q in p['patches']])
    for patch in p['patches']:
        ident=patch['id'];k=net.ids.index(patch['branch']);m=net.models[k];station=0 if patch['station']=='head' else -1;centre=m.xyz(*m.data['native_yx'][station]);lon=np.arctan2(centre[1],centre[0]);east=np.array([-np.sin(lon),np.cos(lon),0.]);north=np.cross(centre,east);axis=np.linspace(-patch['half_extent_km'],patch['half_extent_km'],patch['pixels']);xx,yy=np.meshgrid(axis,axis);rho=np.hypot(xx,yy);direction=np.divide(xx[...,None]*east+yy[...,None]*north,rho[...,None],out=np.zeros((*rho.shape,3)),where=rho[...,None]>0);pts=(np.cos(rho/main.radius)[...,None]*centre+np.sin(rho/main.radius)[...,None]*direction).reshape(-1,3);out=batched(model,pts);wet=batched(net,pts)
        for key,val in out.items():saved[ident+'_'+key]=val.reshape(xx.shape)
        saved[ident+'_course_en_km']=project(m.xyz(*m.data['native_yx'].T),centre,east,north)
        saved[ident+'_axis_km']=axis;ny,nx=main.native(pts);iy=np.rint(ny).astype(int)-box[0];ix=np.rint(nx).astype(int)-box[2];inside=(iy>=0)&(iy<feature.shape[0])&(ix>=0)&(ix<feature.shape[1]);feat=np.zeros(len(pts),bool);feat[inside]=feature[iy[inside],ix[inside]];saved[ident+'_feature']=feat.reshape(xx.shape)
        if patch['station']=='head':
            nearest=main.nearest(centre[None]);j=nearest['segment'][0];ang=nearest['fraction'][0]*main.theta[j];foot=np.cos(ang)*main.a[j]+np.sin(ang)*main.tangent[j];tangent=foot-(foot@centre)*centre;tangent/=np.linalg.norm(tangent);length=float(nearest['distance_km'][0]);ss=np.linspace(-2,length+4,1601);section_direction=tangent
        else:ss=np.linspace(-patch['half_extent_km'],patch['half_extent_km'],1601);section_direction=east
        section_pts=np.cos(ss/main.radius)[:,None]*centre+np.sin(ss/main.radius)[:,None]*section_direction;section=batched(model,section_pts);saved[ident+'_section_distance_km']=ss
        for key in ['solid_m','water_m','regional_m','bank_contributors']:saved[ident+'_section_'+key]=section[key]
        saved[ident+'_section_map_en_km']=np.c_[ss*(section_direction@east),ss*(section_direction@north)]
        # Independently test the dry shore limit at 1 mm and 1 cm outwards,
        # excluding spots already inside another accepted water course.
        b=model.models[k];ids=np.arange(0,len(b.data['chainage_km']),max(1,len(b.data['chainage_km'])//20));err=0.;nprobe=0
        for sign in [-1,1]:
            for epsilon in [1e-6,1e-5]:
                points=b.offset_points(ids,sign*(b.data['width_km'][ids]/2+epsilon));join=batched(model,points);raw=b.sample_xyz(points);use=(~join['wet'])&(raw['distance_km']-raw['width_km']/2<epsilon*1.01)&(raw['distance_km']>=raw['width_km']/2);err=max(err,float(np.max(abs(join['land_m'][use]-raw['minimum_land_m'][use]),initial=0)));nprobe+=int(use.sum())
        checks[ident+'_finite_surface']=bool(np.isfinite(out['solid_m']).all())
        checks[ident+'_accepted_wet_fields_exact']=bool(np.array_equal(out['wet'],wet['wet']) and np.array_equal(out['solid_m'][wet['wet']],wet['bed_m'][wet['wet']]) and np.array_equal(out['water_m'],wet['water_m'],equal_nan=True))
        checks[ident+'_dry_shore_limit']=err<.001 and nprobe>0
        checks[ident+'_source_ownership_available']=bool(inside.all())
        dry=~out['wet'];delta=out['solid_m']-out['regional_m'];rows.append(dict(**patch,native_centre_yx=m.data['native_yx'][station].tolist(),spacing_m=float(axis[1]-axis[0])*1000,dry_cells=int(dry.sum()),mapped_feature_dry_cells=int((dry&feat).sum()),dry_target_minus_regional_min_max_m=[float(delta[dry].min()),float(delta[dry].max())],maximum_dry_shore_probe_error_m=err,dry_shore_probes=nprobe,maximum_dry_bank_contributors=int(out['bank_contributors'][dry].max()),reference_water_at_centre_m=float(m.data['water_m'][station]),scope='Local source-datum fitting candidate. Detailed inherited feature relief is not rendered or overwritten.'))
    dest=report.parent/'SARAL_BANK_JOIN_STUDY_v2.npz'
    with dest.open('xb') as f:np.savez_compressed(f,**saved)
    out=report.parent/'SARAL_BANK_JOIN_STUDY_v2.json';rec=dict(inputs=p['inputs'],parameters=p['parameters'],reader=dict(path=Path(candidate.__file__).relative_to(ROOT).as_posix(),**file_identity(Path(candidate.__file__))),payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),patches=rows,checks=checks,passed=all(checks.values()),approved=False,terrain_adopted=False,hydrology_computed=False,scope='Local candidate dry-bank union, outer-source joins and moved-head divide. Original wet geometry exact; the selected wider head is applied and shown only for context. Existing feature relief and whole-area plain means remain protected integration work. Proposed 4/2/1 km branch outer joins need visual review; 15 km main outer transition inherits the existing source-join scale.')
    write_new_json(out,rec);write_new_json(report,dict(passed=rec['passed'],checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out)),patches=rows))

if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(m.__file__) for m in [candidate,branch,network,confluence,mr,banks,original,inv]]))
