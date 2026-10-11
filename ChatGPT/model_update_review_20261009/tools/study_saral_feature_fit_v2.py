"""Local source-relief fitting proposal at the three mountain-margin branch families."""
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import build_saral_native_bank_source_v1 as deps
PROFILE=PKG/'profiles/saral_feature_fit_study_v2.json'
def read(r):
    assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    return load_json(ROOT/r['path'])
def arrays(r):
    assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    with np.load(ROOT/r['path'],allow_pickle=False) as f:return {k:f[k] for k in f.files}
def batch(model,pts):
    parts=[model.sample_xyz(pts[i:i+1024]) for i in range(0,len(pts),1024)]
    return {k:np.concatenate([q[k] for q in parts]) for k in parts[0]}
def worker(report):
    p=load_json(PROFILE)
    for r in p['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    t=deps.reader.SaralSystemTerrain(ROOT/p['inputs']['manifest']['path']);diag=read(p['inputs']['diagnostics']);d=arrays(diag['payload']);feature=d['source_feature'];native=d['native_yx'][feature];points=t.saral.xyz(*native.T);cuts=(d['carried_reference_m']-d['proposed_feature_join_m'])[feature];dist=[]
    for family in p['families']:
        best=np.full(len(points),np.inf)
        for ident,m in zip(t.network.ids,t.network.models):
            if ident==family or ident.startswith(family+'.'):
                for start in range(0,len(points),512):best[start:start+512]=np.minimum(best[start:start+512],m.nearest(points[start:start+512])['distance_km'])
        dist.append(best)
    groups=np.argmin(np.stack(dist),axis=0);regional=arrays(diag['inputs']['regional']);assert file_identity(ROOT/diag['inputs']['reference']['path'])['sha256']==diag['inputs']['reference']['sha256'];reference=np.load(ROOT/diag['inputs']['reference']['path'],mmap_mode='r',allow_pickle=False);box=t.bank_source_bbox;saved={};rows=[];checks={};lc=t.saral.xyz(*t.saral.data['native_yx'][len(t.saral.data['native_yx'])//2]);lon=np.arctan2(lc[1],lc[0]);le=np.array([-np.sin(lon),np.cos(lon),0.]);ln=np.cross(lc,le)
    def project(pts,c,e,n):
        angle=np.arctan2(np.linalg.norm(np.cross(pts,c),axis=-1),np.clip(pts@c,-1,1));fac=np.divide(angle,np.sin(angle),out=np.ones_like(angle),where=angle>1e-12)*t.saral.radius;return np.c_[(pts@e)*fac,(pts@n)*fac]
    for i,m in enumerate(t.network.models):saved['locator_'+str(i)+'_en_km']=project(m.xyz(*m.data['native_yx'].T),lc,le,ln)
    centres=[]
    for g,family in enumerate(p['families']):
        chosen=np.flatnonzero(groups==g);sel=chosen[np.argmax(cuts[chosen])];centre=points[sel];centres.append(project(centre[None],lc,le,ln)[0]);lon=np.arctan2(centre[1],centre[0]);east=np.array([-np.sin(lon),np.cos(lon),0.]);north=np.cross(centre,east);axis=np.linspace(-p['half_extent_km'],p['half_extent_km'],p['pixels']);xx,yy=np.meshgrid(axis,axis);rho=np.hypot(xx,yy);dire=np.divide(xx[...,None]*east+yy[...,None]*north,rho[...,None],out=np.zeros((*rho.shape,3)),where=rho[...,None]>0);pts=(np.cos(rho/t.saral.radius)[...,None]*centre+np.sin(rho/t.saral.radius)[...,None]*dire).reshape(-1,3)
        def sample(pts):
            y,x=t.saral.native(pts);lo=np.floor([y.min(),x.min()]).astype(int)-2;hi=np.ceil([y.max(),x.max()]).astype(int)+3;ny,nx=np.meshgrid(np.arange(lo[0],hi[0]),np.arange(lo[1],hi[1]),indexing='ij');source_kind=t.bank_source_code[ny-box[0],nx-box[2]]&7;oldbase=map_coordinates(regional['coarse_reference_base_m'],[(ny-t.origin[0])/t.step,(nx-t.origin[1])/t.step],order=1,mode='nearest');newbase=map_coordinates(t.coarse,[(ny-t.origin[0])/t.step,(nx-t.origin[1])/t.step],order=1,mode='nearest');raw=reference[ny,nx].astype(float);carried=raw+np.maximum(newbase-oldbase,0);relief=np.where(source_kind==2,carried-newbase,0);r=map_coordinates(relief,[y-lo[0],x-lo[1]],order=1,mode='nearest');feature_weight=map_coordinates((source_kind==2).astype(float),[y-lo[0],x-lo[1]],order=1,mode='nearest');z=batch(t.bank_join,pts);source=z['regional_m']+r;fitted=np.where(z['bank_influence']>0,z['land_m']+(1-z['bank_influence'])*r,source);after=np.where(z['wet'],z['solid_m'],fitted);plain=np.where(z['wet'],z['solid_m'],z['land_m']);return dict(source_m=source,fit_m=after,plain_m=plain,regional_m=z['regional_m'],water_m=z['water_m'],depth_m=z['depth_m'],wet=z['wet'],influence=z['bank_influence'],feature_weight=feature_weight)
        out=sample(pts);ident=str(g);saved[ident+'_axis_km']=axis
        for ci,m in enumerate(t.network.models):saved[ident+'_course_'+str(ci)+'_en_km']=project(m.xyz(*m.data['native_yx'].T),centre,east,north)
        for key,v in out.items():saved[ident+'_'+key]=v.reshape(xx.shape)
        ss=np.linspace(-p['half_extent_km'],p['half_extent_km'],1001);linepts=np.cos(ss/t.saral.radius)[:,None]*centre+np.sin(ss/t.saral.radius)[:,None]*east;section=sample(linepts);saved[ident+'_section_distance_km']=ss
        for key in ['source_m','fit_m','plain_m','water_m','regional_m']:saved[ident+'_section_'+key]=section[key]
        dry=~out['wet'];active=dry&(out['influence']>0)&(out['feature_weight']>0);outside=dry&(out['influence']==0);core=dry&(out['influence']>1-1e-12);checks[family+'_finite_dry_fit']=bool(np.isfinite(out['fit_m'][dry]).all());checks[family+'_outside_join_source_exact']=bool(np.array_equal(out['source_m'][outside],out['fit_m'][outside]));checks[family+'_core_bank_shape_exact']=bool(np.allclose(out['fit_m'][core],out['plain_m'][core],atol=1e-8,rtol=0));checks[family+'_wet_bed_unchanged']=bool(np.array_equal(out['fit_m'][out['wet']],out['plain_m'][out['wet']]));delta=out['fit_m']-out['source_m'];rows.append(dict(id=ident,family=family,native_centre_yx=native[sel].tolist(),half_extent_km=p['half_extent_km'],pixel_step_km=float(axis[1]-axis[0]),family_native_feature_contacts=len(chosen),worst_native_source_cut_m=float(cuts[sel]),feature_fit_cut_fill_min_max_m=[float(delta[active].min()),float(delta[active].max())],dry_height_min_max_m=[float(min(out['source_m'][dry].min(),out['fit_m'][dry].min())),float(max(out['source_m'][dry].max(),out['fit_m'][dry].max()))]))
    saved['locator_centres_en_km']=np.stack(centres);dest=report.parent/'SARAL_FEATURE_FIT_STUDY_v2.npz'
    with dest.open('xb') as f:np.savez_compressed(f,**saved)
    output=report.parent/'SARAL_FEATURE_FIT_STUDY_v2.json';rec=dict(inputs=p['inputs'],payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),checks=checks,passed=all(checks.values()),patches=rows,approved=False,terrain_adopted=False,method='Within approved bank supports: fitted land = accepted plain-bank shape + (1-bank influence) * source relief. Outside supports: source exact. Bank influence is the exact linear source-datum coefficient complement of the accepted union. Wet controls fixed.',scope='New local mountain-margin source-fitting proposal for eleven tributaries. Relief comes from the carried original input reference and bilinear source ownership, not a generated/evolved final terrain surface. No plateau/range relief is removed beyond bank supports. Detailed Stage C/D morphology and seams still required.');write_new_json(output,rec);write_new_json(report,dict(passed=rec['passed'],checks=checks,patches=rows,control=dict(path=output.relative_to(ROOT).as_posix(),**file_identity(output))))
if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(deps.__file__),*[Path(m.__file__) for m in deps.MODULES]]))
