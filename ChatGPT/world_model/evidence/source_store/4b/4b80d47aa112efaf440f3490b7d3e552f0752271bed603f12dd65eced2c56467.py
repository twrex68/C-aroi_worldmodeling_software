"""One shared physical grid for surrounding terrain; no independent patch seams."""
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import build_saral_native_bank_source_v1 as deps
import carrand_saral_terrain_reader_v9 as reader
import saral_mapped_relief_v1 as relief
PROFILE=PKG/'profiles/saral_valley_context_v1.json'

def project(pts,c,e,n,radius):
    angle=np.arctan2(np.linalg.norm(np.cross(pts,c),axis=-1),np.clip(pts@c,-1,1))
    f=np.divide(angle,np.sin(angle),out=np.ones_like(angle),where=angle>1e-12)*radius
    return np.c_[(pts@e)*f,(pts@n)*f]

def inverse(en,c,e,n,radius):
    distance=np.linalg.norm(en,axis=1)
    direction=np.divide(en[:,0,None]*e+en[:,1,None]*n,distance[:,None],out=np.zeros((len(en),3)),where=distance[:,None]>0)
    return np.cos(distance/radius)[:,None]*c+np.sin(distance/radius)[:,None]*direction

def worker(report):
    p=load_json(PROFILE)
    for r in p['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    t=reader.SaralSystemTerrain(ROOT/p['inputs']['manifest']['path']);rec=load_json(ROOT/p['inputs']['native_bank']['path']);r=rec['payload'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    with np.load(ROOT/r['path'],allow_pickle=False) as f:yx=f['native_yx'][f['bank_source_kind']==2]
    centre=t.saral.xyz(*np.mean(yx,axis=0));lon=np.arctan2(centre[1],centre[0]);east=np.array([-np.sin(lon),np.cos(lon),0]);north=np.cross(centre,east)
    en=project(t.saral.xyz(*yx.T),centre,east,north,t.saral.radius)
    lo=np.floor((en.min(axis=0)-p['margin_km'])/5)*5;hi=np.ceil((en.max(axis=0)+p['margin_km'])/5)*5;step=p['step_km']
    xs=np.arange(lo[0],hi[0]+step/2,step);ys=np.arange(lo[1],hi[1]+step/2,step);shape=(len(ys),len(xs));count=int(np.prod(shape))
    fields={k:np.empty(count,dtype=dtype) for k,dtype in [('source_m','f8'),('cut_m','f8'),('regional_m','f8'),('influence','f8'),('feature_weight','f8'),('wet','?'),('bank_core','?'),('protected','?'),('mean_held','?')]}
    for start in range(0,count,1024):
        indices=np.arange(start,min(start+1024,count));coords=np.c_[xs[indices%shape[1]],ys[indices//shape[1]]];pts=inverse(coords,centre,east,north,t.saral.radius);z=t.mapped_relief.cut_xyz(pts)
        for k in ['source_m','cut_m','regional_m','feature_weight','wet','bank_core']:fields[k][indices]=z[k]
        fields['influence'][indices]=z['bank_influence'];y,x=t.saral.native(pts);box=t.bank_source_bbox;code=t.bank_source_code[np.rint(y).astype(int)-box[0],np.rint(x).astype(int)-box[2]];fields['protected'][indices]=(code&8)>0;fields['mean_held'][indices]=(code&16)>0
    saved={k:v.reshape(shape) for k,v in fields.items()};saved.update(x_km=xs,y_km=ys,centre_xyz=centre,east_xyz=east,north_xyz=north,native_contact_en_km=en)
    for i,m in enumerate(t.network.models):saved['course_'+str(i)+'_en_km']=project(m.xyz(*m.data['native_yx'].T),centre,east,north,t.saral.radius)
    checks=dict(all_637_contacts_covered=bool(np.all(en>=lo+p['margin_km']) and np.all(en<=hi-p['margin_km']) and len(en)==637),finite_source_and_cut=bool(np.isfinite(fields['source_m']).all() and np.isfinite(fields['cut_m']).all()),no_held_mean_feature_overlap=not bool(np.any((fields['feature_weight']>0)&fields['mean_held'])),finite_influence=bool(np.all((fields['influence']>=0)&(fields['influence']<=1+1e-12))))
    dest=report.parent/'SARAL_VALLEY_CONTEXT_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,**saved)
    out=report.parent/'SARAL_VALLEY_CONTEXT_v1.json';rec=dict(inputs=p['inputs'],payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),checks=checks,passed=all(checks.values()),grid=dict(shape=list(shape),step_km=step,extent_en_km=[lo.tolist(),hi.tolist()],radius_km=t.saral.radius),source_feature_points=int(np.sum(fields['feature_weight']>0)),protected_feature_points=int(np.sum((fields['feature_weight']>0)&fields['protected'])),scope='One common azimuthal-equidistant source/cut grid covering all 637 mapped bank contacts plus 25 km context. 500 m regional grading lattice; accepted narrow channels/inner banks remain analytic. Inherited source relief, not fresh production terrain.')
    write_new_json(out,rec);write_new_json(report,dict(passed=rec['passed'],checks=checks,grid=rec['grid'],control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))
if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(reader.__file__),Path(relief.__file__),Path(deps.__file__),*[Path(m.__file__) for m in deps.MODULES]]))
