"""Compare accepted cuts with proposed surrounding grading in registered views."""
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import build_saral_native_bank_source_v1 as deps
import carrand_saral_terrain_reader_v9 as reader
import saral_mapped_relief_v1 as relief
import saral_valley_grade_reader_v1 as grading
import build_saral_valley_context_v1 as geom
PROFILE=PKG/'profiles/saral_valley_grade_study_v1.json'

def batch(model,points,keys):
    out={k:np.empty(len(points),bool if k in ('wet','bank_core') else float) for k in keys}
    for st in range(0,len(points),1024):
        z=model.sample_xyz(points[st:st+1024])
        for k in keys:out[k][st:st+1024]=z[k]
    return out

def worker(report):
    p=load_json(PROFILE)
    for r in p['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    t=reader.SaralSystemTerrain(ROOT/p['inputs']['manifest']['path']);m=grading.ValleyGrade(t,ROOT/p['inputs']['grade']['path']);old=load_json(ROOT/p['inputs']['cut_study']['path']);r=old['payload'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    with np.load(ROOT/r['path'],allow_pickle=False) as f:previous={k:f[k] for k in f.files}
    saved={k:v for k,v in previous.items() if k.startswith('locator_')};rows=[];checks={};keys=['cut_m','graded_m','additional_lowering_m','wet','bank_core','depth_m','water_m']
    for row in old['patches']:
        ident=row['id'];centre=t.saral.xyz(*row['native_centre_yx']);lon=np.arctan2(centre[1],centre[0]);east=np.array([-np.sin(lon),np.cos(lon),0]);north=np.cross(centre,east)
        # Reproduce the entire accepted 40 km map through the promoted source reader.
        axis=previous[ident+'_axis_km'];xx,yy=np.meshgrid(axis,axis);pts=geom.inverse(np.c_[xx.ravel(),yy.ravel()],centre,east,north,t.saral.radius);z=batch(m,pts,keys)
        checks[ident+'_accepted_cuts_replayed']=bool(np.allclose(z['cut_m'],previous[ident+'_fit_m'].ravel(),atol=1e-8,rtol=0));checks[ident+'_accepted_water_exact']=bool(np.array_equal(z['water_m'],previous[ident+'_water_m'].ravel(),equal_nan=True))
        # Expanded views show the surrounding hills, using one shared grading field.
        axis=np.linspace(-p['half_extent_km'],p['half_extent_km'],p['pixels']);xx,yy=np.meshgrid(axis,axis);pts=geom.inverse(np.c_[xx.ravel(),yy.ravel()],centre,east,north,t.saral.radius);z=batch(m,pts,keys);saved[ident+'_axis_km']=axis
        for k,v in z.items():saved[ident+'_'+k]=v.reshape(xx.shape)
        for ci,course in enumerate(t.network.models):saved[ident+'_course_'+str(ci)+'_en_km']=geom.project(course.xyz(*course.data['native_yx'].T),centre,east,north,t.saral.radius)
        ss=np.linspace(-p['half_extent_km'],p['half_extent_km'],1201);pts=geom.inverse(np.c_[ss,np.zeros_like(ss)],centre,east,north,t.saral.radius);section=batch(m,pts,keys);saved[ident+'_section_distance_km']=ss
        for k in ['cut_m','graded_m','water_m']:saved[ident+'_section_'+k]=section[k]
        fixed=z['wet']|z['bank_core'];dry=~z['wet'];active=z['additional_lowering_m']>1e-8
        checks[ident+'_wet_and_inner_banks_exact']=bool(np.array_equal(z['cut_m'][fixed],z['graded_m'][fixed]));checks[ident+'_finite_grade']=bool(np.isfinite(z['graded_m']).all());checks[ident+'_only_lowering']=bool(np.all(z['graded_m']<=z['cut_m']))
        rows.append(dict(id=ident,family=row['family'],half_extent_km=p['half_extent_km'],spacing_km=float(axis[1]-axis[0]),native_centre_yx=row['native_centre_yx'],changed_points=int(active.sum()),additional_lowering_max_m=float(z['additional_lowering_m'].max()),additional_lowering_mean_m=float(z['additional_lowering_m'][active].mean()) if active.any() else 0.,dry_height_min_max_m=[float(min(z['graded_m'][dry].min(),z['cut_m'][dry].min())),float(max(z['graded_m'][dry].max(),z['cut_m'][dry].max()))]))
    dest=report.parent/'SARAL_VALLEY_GRADE_STUDY_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,**saved)
    out=report.parent/'SARAL_VALLEY_GRADE_STUDY_v1.json';rec=dict(inputs=p['inputs'],payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),checks=checks,passed=all(checks.values()),patches=rows,approved=False,terrain_adopted=False,scope='Expanded 80 km views comparing accepted canyon cuts and newly requested surrounding mountain/hill grading. Both use inherited source relief; final fine terrain and hydrology remain separate. Fixed water and inner bank shapes are retained analytically.')
    write_new_json(out,rec);write_new_json(report,dict(passed=rec['passed'],checks=checks,patches=rows,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))
if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(m.__file__) for m in [deps,reader,relief,grading,geom,*deps.MODULES]]))
