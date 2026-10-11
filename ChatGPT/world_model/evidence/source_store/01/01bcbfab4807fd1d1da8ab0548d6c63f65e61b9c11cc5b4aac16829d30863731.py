"""Bound complete source-contact groups before surrounding valley grading."""
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import build_saral_native_bank_source_v1 as deps
import carrand_saral_terrain_reader_v9 as reader
import saral_mapped_relief_v1 as relief
PROFILE=PKG/'profiles/saral_grade_domains_v2.json'
def worker(report):
    p=load_json(PROFILE)
    for r in p['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    t=reader.SaralSystemTerrain(ROOT/p['inputs']['manifest']['path']);study=load_json(ROOT/p['inputs']['study']['path']);native=load_json(ROOT/p['inputs']['native_bank']['path']);r=native['payload'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    with np.load(ROOT/r['path'],allow_pickle=False) as f:yx=f['native_yx'][f['bank_source_kind']==2]
    points=t.saral.xyz(*yx.T);dist=[]
    for row in study['patches']:
        best=np.full(len(yx),np.inf);family=row['family']
        for ident,m in zip(t.network.ids,t.network.models):
            if ident==family or ident.startswith(family+'.'):
                for start in range(0,len(points),512):best[start:start+512]=np.minimum(best[start:start+512],m.nearest(points[start:start+512])['distance_km'])
        dist.append(best)
    groups=np.argmin(np.stack(dist),axis=0);rows=[]
    for g,row in enumerate(study['patches']):
        pts=points[groups==g];centre=t.saral.xyz(*row['native_centre_yx']);lon=np.arctan2(centre[1],centre[0]);east=np.array([-np.sin(lon),np.cos(lon),0]);north=np.cross(centre,east);angle=np.arctan2(np.linalg.norm(np.cross(pts,centre),axis=1),np.clip(pts@centre,-1,1));fac=np.divide(angle,np.sin(angle),out=np.ones_like(angle),where=angle>1e-12)*t.saral.radius;en=np.c_[(pts@east)*fac,(pts@north)*fac];extent=float(np.ceil((np.max(abs(en))+p['context_margin_km'])/5)*5)
        rows.append(dict(id=row['id'],family=row['family'],native_centre_yx=row['native_centre_yx'],native_contacts=len(pts),contact_bounds_en_km=[en.min(axis=0).tolist(),en.max(axis=0).tolist()],half_extent_km=extent,step_km=p['step_km'],pixels=int(2*extent/p['step_km'])+1,source_context_margin_km=p['context_margin_km']))
    out=report.parent/'SARAL_GRADE_DOMAINS_v2.json';rec=dict(inputs=p['inputs'],domains=rows,passed=sum(r['native_contacts'] for r in rows)==637,scope='Complete native mapped bank contacts grouped to the nearest of the three branch families, with 25 km additional physical context. Not a hydrologic catchment boundary.')
    write_new_json(out,rec);write_new_json(report,dict(passed=rec['passed'],domains=rows,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))
if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(reader.__file__),Path(relief.__file__),Path(deps.__file__),*[Path(m.__file__) for m in deps.MODULES]]))
