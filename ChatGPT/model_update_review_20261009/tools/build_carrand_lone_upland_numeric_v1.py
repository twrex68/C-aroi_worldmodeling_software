"""Complete original lone-upland equations in bounded sparse ordinal batches."""
import faulthandler
faulthandler.enable(all_threads=True)
import argparse
import ast
import io
from pathlib import Path
from types import SimpleNamespace
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
import carrand_fjord_sparse_v1 as sparse
from carrand_source_context_v1 import Members


def mask(index,b,w,value=None):
    i,j=np.searchsorted(index,[b[0]*w,b[1]*w]);y,x=np.divmod(index[i:j],w);take=(x>=b[2])&(x<b[3])
    out=np.zeros((b[1]-b[0],b[3]-b[2]),np.float32 if value is not None else bool)
    out[y[take]-b[0],x[take]-b[2]]=value[i:j][take] if value is not None else True
    return out


def equations(path):
    tree=ast.parse(path.read_text(encoding='utf-8'));main=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='main')
    branch=next(n for n in main.body if isinstance(n,ast.If) and ast.unparse(n.test)=='a.lone_uplands and n_l');inside=next(n for n in branch.body if isinstance(n,ast.If) and ast.unparse(n.test)=='nc')
    def assigned(n,name):return isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets)
    first=next(i for i,n in enumerate(inside.body) if assigned(n,'wq'));last=next(i for i,n in enumerate(inside.body) if isinstance(n,ast.Assign) and any(isinstance(t,ast.Subscript) and isinstance(t.value,ast.Name) and t.value.id=='upl_rep' for t in n.targets))
    nodes=[]
    for n in inside.body[first:last]:
        if assigned(n,'memn') or (isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Tuple)) or isinstance(n,ast.Delete):continue
        if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Subscript) and ast.unparse(n.targets[0].value)=='family':continue
        nodes.append(n)
    constants={};wanted={'LC_THR','LC_THR_HI','LC_ACC','LC_MEAN_FRAC','LC_PEAK_FRAC'}
    decl=[n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id in wanted for target in n.targets for t in ast.walk(target))]
    exec(compile(ast.Module(decl,[]),str(path)+'[constants]','exec'),constants)
    return compile(ast.Module(nodes,[]),str(path)+'[lone-numeric]','exec'),{k:constants[k] for k in wanted}


def worker(report,profile):
    cfg=load_json(profile);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    support=read(cfg['inputs']['support']);a=arrays(support['payload']);lo,hi=cfg['slice'];idx=a['native_index'][lo:hi].copy();lab=a['candidate_component'][lo:hi].copy();del a
    h,w=support['native_shape'];yy,xx=np.divmod(idx,w);px=support['source_px_km'];sigma=support['source_sigma_km']/px;radius=int(4*sigma+.5);reach=int(np.ceil(80/px));halo=radius+reach+1
    raw=read(cfg['inputs']['raw_stamps']);a=arrays(raw['stamps']['lone']['payload']);lone=a['native_index'];llab=a['stamp_label'];peaks=np.zeros(253,np.float32)
    for r in raw['stamps']['lone']['components']['records']:peaks[r['label']]=r['reference_max']
    tops=peaks[llab];del a,llab
    ranges=[];src=Members(dict(cls=(paths['partition'],'cls')))
    for y in range(0,h,96):ranges.append(np.flatnonzero(src.rows(min(96,h-y))['cls']==4).astype(np.int32)+y*w)
    src.close();ranges=np.concatenate(ranges)
    mem=np.empty(len(idx),np.float32);envs=mem.copy();donor=np.empty(len(idx),np.int32);columns=(w+191)//192;tile=(yy//192)*columns+xx//192;clearance=np.inf;maxDistance=0.;tiles=0
    rpx=max(3,int(round(60/px))|1)
    for ident in np.unique(tile):
        sel=np.flatnonzero(tile==ident);ty,tx=divmod(int(ident),columns);b=[max(0,ty*192-halo),min(h,(ty+1)*192+halo),max(0,tx*192-halo),min(w,(tx+1)*192+halo)]
        l=mask(lone,b,w);r=mask(ranges,b,w);assert l.any();d,(ny,nx)=ndi.distance_transform_edt(~l,return_indices=True);ly,lx=yy[sel]-b[0],xx[sel]-b[2]
        sides=[]
        if b[0]>0:sides.append(ly+1)
        if b[1]<h:sides.append(b[1]-b[0]-ly)
        if b[2]>0:sides.append(lx+1)
        if b[3]<w:sides.append(b[3]-b[2]-lx)
        if sides:clearance=min(clearance,float(np.min(np.minimum.reduce(sides)-d[ly,lx])))
        maxDistance=max(maxDistance,float(d[ly,lx].max()));donor[sel]=(ny[ly,lx]+b[0])*w+nx[ly,lx]+b[2]
        seed=l|(r&(d*px<=80.));smooth=ndi.gaussian_filter(seed.astype(np.float32),sigma);mem[sel]=smooth[ly,lx]
        top=mask(lone,b,w,tops);env=ndi.gaussian_filter(ndi.maximum_filter(top,size=rpx),20/px);envs[sel]=env[ly,lx];tiles+=1
    assert clearance>0 and (mem>.06).all();del lone,ranges,tops,top,env,seed,smooth,d,ny,nx,l,r,peaks
    famdoc=read(cfg['inputs']['raw_families']);fam=arrays(famdoc['payload']);pos=np.searchsorted(fam['native_index'],donor);assert np.array_equal(fam['native_index'][pos],donor);family=fam['family'][pos].copy();del fam,pos
    seed=sparse.noise_points([h,w],idx,read(cfg['inputs']['seed_reference'])['noise'],'value')
    noise=sparse.noise_points([h,w],idx,read(cfg['inputs']['lone_noise'])['noise'],'unit')
    ref=np.load(paths['reference'],mmap_mode='r',allow_pickle=False)[yy,xx];code,constants=equations(paths['source']);args=read(cfg['inputs']['args'])['sheets']['lp']['stageC']['args'];lc_k=float(args[args.index('--lc-k')+1])
    output=dict(native_index=idx,family=family,membership=mem,lone_summit_envelope_m=envs,nearest_lone_native_index=donor)
    mapping={'u':'u_shape','k':'k_mult','acc':'acc_crit_km2','dm':'d_mult','zs':'z_start','ceiling':'ceiling','upl_type':'upl_type','upl_group':'upl_group','upl_mean':'upl_mean','upl_peak':'upl_peak'}
    fields={name:np.zeros(len(idx),np.int32 if name=='upl_group' else np.float32) for name in mapping}
    def smoothstep(t):t=np.clip(t,0.,1.);return t*t*(3.-2.*t)
    scope=dict(np=np,lc=np.ones(len(idx),bool),mem=mem,memn=mem/max(support['eligible_membership_global_max'],1e-6),labc=lab,envs=envs,z_rec=ref,noise5=5.*seed,a=SimpleNamespace(lc_k=lc_k),smoothstep=smoothstep,unit_noise=lambda km,key:noise,**constants,**fields)
    exec(code,scope);output.update({mapping[k]:v for k,v in fields.items()})
    checks=dict(nearest_lone_context_complete=clearance>0,original_global_sigma_45km=support['source_sigma_km']==45.,eligible_membership_above_threshold=bool((mem>.06).all()),global_normalization_not_exceeded=float(mem.max())<=support['eligible_membership_global_max'],all_finite=all(np.isfinite(v).all() for v in output.values()),mean_peak_order=bool((output['upl_peak']>=output['upl_mean']).all()))
    witnesses=[]
    for win in read(cfg['inputs']['previous_fields'])['domains']:
        b=win['bbox'];sel=(yy>=b[0])&(yy<b[1])&(xx>=b[2])&(xx<b[3]);old=arrays(win['payload']);errs={}
        for k,v in output.items():
            oldkey={'u_shape':'u','k_mult':'k'}.get(k,k)
            if oldkey not in old or not sel.any():continue
            errs[k]=float(np.max(np.abs(v[sel]-old[oldkey][yy[sel]-b[0],xx[sel]-b[2]])))
        checks[win['id']+'_source_fields_exact']=all(v==0 for v in errs.values());witnesses.append(dict(id=win['id'],cells=int(sel.sum()),errors=errs))
    assert all(checks.values()),dict(checks=checks,witnesses=witnesses)
    redundant={k:output.pop(k) for k in ('acc_crit_km2','d_mult','upl_type','ceiling')}
    assert (redundant['acc_crit_km2']==12).all() and (redundant['d_mult']==1).all() and (redundant['upl_type']==2).all() and np.array_equal(redundant['ceiling'],output['upl_peak'])
    buf=io.BytesIO();np.savez_compressed(buf,**output);assert buf.tell()<7*1024*1024,'Split output into smaller bounded parts'
    dest=report.parent/'CARRAND_LONE_UPLAND_NUMERIC_v1.npz';dest.write_bytes(buf.getvalue());out=report.parent/'CARRAND_LONE_UPLAND_NUMERIC_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,slice=[lo,hi],cells=len(idx),membership_max=float(mem.max()),complete_geometry=dict(tiles=tiles,halo=halo,minimum_nearest_lone_clearance_pixels=clearance,maximum_distance_pixels=maxDistance),lc_k=lc_k,
        constants=dict(acc_crit_km2=12.,d_mult=1.,upl_type=2,source_protect=False),aliases=dict(ceiling='upl_peak'),prior_witnesses=witnesses,payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),source_complete=False,driver_ready=False,
        scope='Original lone-upland source fields at every eligible point in this ordinal batch. Membership and summit envelopes use complete finite halos; original full-component reference summits and nearest-lone families are retained. Global membership/noise normalization is unchanged. Subsequent regions/islands, passes and final source carry remain.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    parser=argparse.ArgumentParser(add_help=False);parser.add_argument('--report',type=Path,required=True);parsed,_=parser.parse_known_args();stem=parsed.report.parent.stem if parsed.report.name=='worker.json' else parsed.report.stem
    profile=PKG/'profiles'/(stem+'.json');cfg=load_json(profile);r=cfg['inputs']['provenance_dependencies'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256'];extra=[]
    for row in load_json(ROOT/r['path'])['sources']:
        p=ROOT/row['path'];assert file_identity(p)['sha256']==row['sha256'];extra.append(p)
    raise SystemExit(run(__file__,profile,lambda report:worker(report,profile),extra_sources=tuple(extra)))
