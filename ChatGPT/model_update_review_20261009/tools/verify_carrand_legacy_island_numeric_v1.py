"""Independently reconstruct complete legacy-island numerical fields."""
import sys
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from adopt_saral_feature_cuts_v2 import read,arrays
from verify_carrand_fjord_numeric_v1 import direct_noise
sys.path.insert(0,str(ROOT/'v3_new_world/modeling/scripts'))
import cearoi_seeds_v1 as SS
import cearoi_noise_v1 as NZ


def worker(report,profile):
    cfg=load_json(profile)
    for key,ref in cfg['inputs'].items():assert file_identity(ROOT/ref['path'])['sha256']==ref['sha256'],key
    doc=read(cfg['inputs']['candidate']);actual=arrays(doc['payload']);support=read(cfg['inputs']['support']);data=arrays(support['payload'])
    reference=np.load(ROOT/cfg['inputs']['reference']['path'],mmap_mode='r',allow_pickle=False)
    h,w=support['native_shape'];idx=actual['native_index'];yy,xx=np.divmod(idx,w)
    seed=direct_noise([h,w],idx,read(cfg['inputs']['seed_reference'])['noise'],False)
    expected_z=reference[yy,xx]+5.*seed
    metric=read(cfg['inputs']['metrics']);dy,dx=metric['dy_km'],metric['dx_km'];px=(dy+dx)/2
    expected_u=np.empty(len(idx),np.float32);expected_p=np.empty(len(idx),np.float32);expected_g=np.empty(len(idx),np.int32)
    examined=0;diagnostics=[];reported={r['island']:r for r in doc['islands']}
    for record in support['legacy_components']:
        ident=record['label'];take=data['legacy_component']==ident;native=data['native_index'][take];gy,gx=np.divmod(native,w)
        b=[int(gy.min()),int(gy.max())+1,int(gx.min()),int(gx.max())+1];assert b==record['bbox']
        shape=(b[1]-b[0],b[3]-b[2]);ly,lx=gy-b[0],gx-b[2];mask=np.zeros(shape,bool);mask[ly,lx]=True
        selected=data['source_free'][take];free=np.zeros(shape,bool);free[ly,lx]=selected
        rng=SS.rng(20260918,'lp','uplift_field_v9','island',b[0],b[2]);r=float(rng.random())
        kind=0 if r<.1 else 1 if r<.45 else 2 if r<.8 else 3
        names=('flat','rolling','hilly','rugged');limits=((20.,60.),(100.,400.),(300.,900.),(700.,2000.))
        peak=float(rng.uniform(*limits[kind]));area=record['size_km2']
        if kind:peak*=float(np.clip((area/5000.)**.25,1.,2.2))
        peak=max(20.,min(peak,55.*float(np.sqrt(area))))
        stamped=np.isin(data['cls'][take],(4,5))
        stamp_top=float(reference[gy[stamped],gx[stamped]].max()) if stamped.any() else None
        peak=max(20.,min(peak,.6*stamp_top)) if stamp_top is not None else min(peak,2000.)
        coast=ndimage.distance_transform_edt(np.pad(mask,1))[1:-1,1:-1]
        dn=(coast/max(float(coast.max()),1.))**.6
        y,x=np.nonzero(mask);yc=y-y.mean();xc=x-x.mean();ev,vec=np.linalg.eigh(np.cov(np.vstack((yc,xc))))
        axis=vec[:,np.argmin(ev)];across=np.zeros(shape,np.float32);across[y,x]=np.abs(yc*axis[0]+xc*axis[1]);half=max(float(across[mask].max()),1.)
        ridge=np.clip(1.-across/half,0.,1.)
        noise=NZ.value_noise(shape,max(2.,8./px),'lp','uplift_field_v9','island_n',b[0],b[2],octaves=3)
        noise=np.clip((noise-noise.mean())/max(float(noise.std()),1e-9),-2.5,2.5)
        u=(.7*dn+.3*ridge)*(.75+.25*noise)
        if kind and mask.sum()>=60:
            radius=float(np.sqrt(area/np.pi));centres=int(min(5,1+area//20000.));inner=np.argwhere(mask&(dn>.35))
            if inner.size:
                ygrid,xgrid=np.indices(shape);bumps=np.zeros(shape,np.float64)
                for _ in range(centres):
                    cy,cx=inner[int(rng.integers(len(inner)))];width=float(rng.uniform(.2,.45))*radius;height=float(rng.uniform(.55,1.))
                    distance2=((ygrid-cy)*dy)**2+((xgrid-cx)*dx)**2
                    bumps=np.maximum(bumps,height*np.exp(-.5*distance2/width**2))
                u=np.maximum(.55*u,bumps*(.8+.2*noise)*np.clip(dn/.15,0.,1.))
        oi=np.searchsorted(idx,native[selected]);assert np.array_equal(idx[oi],native[selected]);examined+=len(oi)
        expected_u[oi]=u[free];expected_p[oi]=np.maximum(peak,reference[gy[selected],gx[selected]]+5.);expected_g[oi]=20000+ident
        row=reported[ident];assert row['character']==names[kind] and row['full_precision_peak_m']==peak and row['cells']==len(oi) and row['stamp_top_m']==(round(stamp_top,1) if stamp_top is not None else None)
        diagnostics.append(dict(island=ident,cells=len(oi),character=names[kind],peak_m=peak))
    errors={k:float(np.max(np.abs(value.astype(np.float64)-actual[k].astype(np.float64)))) for k,value in dict(u_shape=expected_u,z_start=expected_z,upl_peak=expected_p,upl_group=expected_g).items()}
    tolerances=dict(u_shape=1e-6,z_start=2e-4,upl_peak=0.,upl_group=0.)
    checks={key+'_matches_independent_formula':value<=tolerances[key] for key,value in errors.items()}
    checks.update(every_legacy_free_cell_examined=examined==len(idx)==194270,all_45_whole_component_recipes_exact=len(diagnostics)==45,
        constants_exact=doc['constants']==dict(k_mult=1.,acc_crit_km2=10.,d_mult=1.,family=1,upl_type=3),
        ceiling_peak_alias_exact=doc['aliases']==dict(ceiling='upl_peak'),prior_mean_and_protection_preserved=doc['unchanged_source_fields']==['upl_mean','source_protect'])
    assert all(checks.values()),dict(checks=checks,errors=errors)
    out=report.parent/'CARRAND_LEGACY_ISLAND_NUMERIC_VERIFIED_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,cells=examined,components=len(diagnostics),maximum_absolute_errors=errors,tolerances=tolerances,islands=diagnostics,
        scope='Independent complete-body geometry and separately written original character, stamp/size cap, coast/PCA ridge, highland-centre equations and direct-coordinate native seeded starts. Original noise/RNG primitives shared as pinned dependencies; no producer AST numerical block or helper reused.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))
