"""Independent all-point fjord equations with rectangular EDT/Gaussian oracles."""
import faulthandler
faulthandler.enable(all_threads=True)
import argparse
import ast
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from scipy.interpolate import PchipInterpolator
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
import carrand_fjord_source_v1 as geometry
import carrand_fjord_sparse_v1 as sparse
import carrand_source_noise_v1 as noise
from build_carrand_contact_fjord_fields_v1 import constants


def direct_noise(shape,index,stats,unit):
    h,w=shape;value=np.zeros(len(index),np.float64);persistence=stats.get('persistence',.5)
    for octave in range(stats['octaves']):
        coeff,step,pad=noise.coefficients(shape,stats['scale_px'],stats['seed_keys'],octave)
        for start in range(0,len(index),32768):
            stop=min(len(index),start+32768);yy,xx=np.divmod(index[start:stop],w)
            coords=np.array([(yy+.5)*step[0]-.5+pad,(xx+.5)*step[1]-.5+pad])
            value[start:stop]+=persistence**octave*ndi.map_coordinates(coeff,coords,order=3,mode='nearest',prefilter=False)
        del coeff
    value/=sum(persistence**k for k in range(stats['octaves']))
    if not unit:return ((value-stats['raw_mean'])/stats['raw_std']).astype(np.float32)
    value=((value-stats['first_mean'])/stats['first_std']).astype(np.float32)
    return np.clip((value-np.float32(stats['stagec_mean']))/np.float32(stats['stagec_std']),-2.5,2.5)


def worker(report,profile):
    cfg=load_json(profile);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    support=read(cfg['inputs']['support']);doc=read(cfg['inputs']['candidate']);actual=arrays(doc['payload']);idx=actual['native_index'];h,w=support['native_shape'];yy,xx=np.divmod(idx,w)
    checks=dict(exact_complete_membership_batch=np.array_equal(idx,sparse.indices(support,*doc['slice'])))
    seed=direct_noise([h,w],idx,read(cfg['inputs']['seed_reference'])['noise'],False)
    stats=read(cfg['inputs']['fjord_noise'])['noise'];n1=direct_noise([h,w],idx,stats['fjord'],True);kn=direct_noise([h,w],idx,stats['fjord_k'],True)
    gy,gx=geometry.metric_rows(paths['transform'],paths['erosion_metric'],[h,w]);g=read(cfg['inputs']['provinces']);dy,dx=g['dy_km'],g['dx_km']
    wet=sparse.packed(support,'water');nonreg=sparse.packed(support,'nonregion_land')
    raw=read(cfg['inputs']['raw_stamps']);stamps=np.sort(np.concatenate([arrays(raw['stamps'][k]['payload'])['native_index'] for k in ('lone','hill')]))
    sigma=support['stamp_density_sigma_px'];radius=int(4*sigma+.5);halo=max(int(np.ceil(doc['water_context']['maximum_native_distance_pixels']))+5,int(np.ceil(150/min(dy,dx)))+5)
    t=np.empty(len(idx),np.float32);weight=t.copy();dwat=t.copy();density=t.copy();columns=(w+95)//96;tile=(yy//96)*columns+xx//96;clearance=np.inf;tiles=0
    for ident in np.unique(tile):
        sel=np.flatnonzero(tile==ident);ty,tx=divmod(int(ident),columns);b=[ty*96,min(h,(ty+1)*96),tx*96,min(w,(tx+1)*96)]
        context=[max(0,b[0]-halo),min(h,b[1]+halo),max(0,b[2]-halo),min(w,b[3]+halo)]
        assert (context[1]-context[0])*(context[3]-context[2])<=2500000
        m=sparse.crop(wet,context,w);assert m.any();d,(ny,nx)=ndi.distance_transform_edt(~m,return_indices=True);ly,lx=yy[sel]-context[0],xx[sel]-context[2]
        sides=[]
        if context[0]>0:sides.append(ly+1)
        if context[1]<h:sides.append(context[1]-context[0]-ly)
        if context[2]>0:sides.append(lx+1)
        if context[3]<w:sides.append(context[3]-context[2]-lx)
        if sides:clearance=min(clearance,float(np.min(np.minimum.reduce(sides)-d[ly,lx])))
        dwat[sel]=np.hypot((yy[sel]-ny[ly,lx]-context[0])*gy[yy[sel]],(xx[sel]-nx[ly,lx]-context[2])*gx[yy[sel]]).astype(np.float32)
        m=sparse.crop(nonreg,context,w)
        if m.any():
            distances=ndi.distance_transform_edt(~m,sampling=(dy,dx));v=np.clip(distances[ly,lx]/150.,0.,1.);weight[sel]=(v*v*(3.-2.*v)).astype(np.float32)
        else:weight[sel]=1.
        t[sel]=geometry.coordinate_t(support['axis'],gy,gx,b)[yy[sel]-b[0],xx[sel]-b[2]]
        db=[max(0,b[0]-radius),min(h,b[1]+radius),max(0,b[2]-radius),min(w,b[3]+radius)]
        i,j=np.searchsorted(stamps,[db[0]*w,db[1]*w]);sy,sx=np.divmod(stamps[i:j],w);inside=(sx>=db[2])&(sx<db[3]);m=np.zeros((db[1]-db[0],db[3]-db[2]),np.float32);m[sy[inside]-db[0],sx[inside]-db[2]]=1.
        smooth=ndi.gaussian_filter(m,sigma);density[sel]=smooth[yy[sel]-db[0],xx[sel]-db[2]];tiles+=1
    checks['every_water_query_has_complete_original_EDT_context']=clearance>0
    density/=max(support['stamp_density_global_max'],1e-6)
    ref=np.load(paths['reference'],mmap_mode='r',allow_pickle=False)[yy,xx];c=constants(paths['source'])
    mean=PchipInterpolator([0.,1./3.,1.],c['FJ_MEAN'])(np.abs(t)).astype(np.float32)
    peak=PchipInterpolator([0.,1./3.,1.],c['FJ_PEAK'])(np.abs(t)).astype(np.float32)
    ramp=(np.interp(dwat,[0,1,3.5,7.5,15,30],[30,110,427,653,914,1165])/1165.).astype(np.float32)
    expected=dict(u_shape=weight*ramp*(.8+.2*n1)+.25*weight*density,k_mult=1.*(1.+.15*kn),z_start=ref+5.*seed,
        upl_group=64+np.clip(((t+1.)/2.*32).astype(np.int32),0,31),upl_mean=weight*mean+(1.-weight)*ref,
        upl_peak=np.maximum(weight*peak+(1.-weight)*(ref+100.),ref+50.))
    tolerances=dict(u_shape=1e-6,k_mult=5e-7,z_start=2e-4,upl_group=0.,upl_mean=0.,upl_peak=0.);errors={}
    for key,v in expected.items():
        errors[key]=float(np.max(np.abs(v-actual[key])));checks[key+'_every_value_matches_independent_oracle']=errors[key]<=tolerances[key]
    checks['source_constants_and_ceiling_alias_exact']=doc['constants']==dict(family=8,upl_type=1,acc_crit_km2=10.,d_mult=1.,source_protect=False) and doc['aliases']==dict(ceiling='upl_peak')
    assert all(checks.values()),dict(checks=checks,maximum_errors=errors,constants=doc['constants'])
    out=report.parent/'CARRAND_FJORD_NUMERIC_VERIFIED_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,slice=doc['slice'],cells=len(idx),proof_tiles=tiles,minimum_water_context_clearance_pixels=clearance,
        maximum_absolute_errors=errors,tolerances=tolerances,
        scope='All-point independent direct-coordinate noise, original full-water EDT in certified rectangles, density from original complete stamp membership with finite Gaussian halos, and separately written numerical equations. Only noise interpolation roundoff is tolerated; target profiles and group assignments must be exact.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    parser=argparse.ArgumentParser(add_help=False);parser.add_argument('--report',type=Path,required=True);parsed,_=parser.parse_known_args()
    stem=parsed.report.parent.stem if parsed.report.name=='worker.json' else parsed.report.stem
    profile=PKG/'profiles'/(stem+'.json');assert stem.startswith('carrand_fjord_numeric_verified_') and profile.exists()
    roots=(Path(__file__).parent,ROOT/'v3_new_world/modeling/scripts');seen=set();queue=[Path(__file__)]
    while queue:
        for node in ast.walk(ast.parse(queue.pop().read_text(encoding='utf-8'))):
            names=[node.module] if isinstance(node,ast.ImportFrom) and node.module else [a.name for a in node.names] if isinstance(node,ast.Import) else []
            for name in names:
                child=next((r/(name.split('.')[0]+'.py') for r in roots if (r/(name.split('.')[0]+'.py')).exists()),None)
                if child is not None and child not in seen:seen.add(child);queue.append(child)
    raise SystemExit(run(__file__,profile,lambda report:worker(report,profile),extra_sources=tuple(sorted(seen))))
