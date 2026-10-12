"""Independent raw-grid eligibility, rectangular geometry and lone-field oracle."""
import faulthandler
faulthandler.enable(all_threads=True)
import argparse
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
from carrand_source_context_v1 import Members
from verify_carrand_fjord_numeric_v1 import direct_noise
import carrand_fjord_sparse_v1 as sparse


def worker(report,profile):
    cfg=load_json(profile);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    support=read(cfg['inputs']['support']);doc=read(cfg['inputs']['candidate']);a=arrays(doc['payload']);h,w=support['native_shape'];idx=a['native_index'];yy,xx=np.divmod(idx,w)
    membership=read(cfg['inputs']['membership']);global_a=arrays(membership['payloads']['accepted_membership']);full=arrays(support['payload']);mapping=global_a['provisional_to_final'];accepted=global_a['accepted_final_id']
    source=Members(dict(cls=(paths['partition'],'cls'),lake_id=(paths['partition'],'lake_id'),protect=(paths['aux'],'protect'),district=(paths['districts'],'lp'),labels=(ROOT/membership['payloads']['provisional_labels']['path'],'provisional_candidate_component')))
    pl=np.empty((h,w//8),np.uint8);pr=pl.copy();offset=0;checks={};classes={}
    for y in range(0,h,64):
        n=min(64,h-y);v=source.rows(n);cl=v['cls'];pl[y:y+n]=np.packbits(cl==5,axis=1,bitorder='little');pr[y:y+n]=np.packbits(cl==4,axis=1,bitorder='little')
        allowed=np.unpackbits(global_a['packed_accepted_cluster'][y:y+n],axis=1,bitorder='little').astype(bool)
        allowed[(v['protect']&191)!=0]=False;allowed[v['lake_id']!=0]=False;allowed[~np.isin(cl,[6,8,9,12])]=False;allowed[v['district']!=0]=False
        original_ids=np.flatnonzero(allowed).astype(np.int32)+y*w;stop=offset+len(original_ids);lab=mapping[v['labels'][allowed]]
        assert np.array_equal(full['native_index'][offset:stop],original_ids) and np.array_equal(full['candidate_component'][offset:stop],lab) and accepted[lab].all()
        cc,nn=np.unique(cl[allowed],return_counts=True)
        for c,t in zip(cc,nn):classes[str(c)]=classes.get(str(c),0)+int(t)
        offset=stop
    source.close();lo,hi=doc['slice'];checks['full_raw_grid_eligibility_and_cluster_ids_exact']=offset==len(full['native_index'])==support['cells'] and classes==support['eligible_classes']
    checks['complete_ordinal_slice_exact']=np.array_equal(idx,full['native_index'][lo:hi]);group=10000+full['candidate_component'][lo:hi];del full,global_a,v,cl,allowed,lab,original_ids
    raw=read(cfg['inputs']['raw_stamps']);stamps=arrays(raw['stamps']['lone']['payload']);li=stamps['native_index'];ll=stamps['stamp_label'];ref=np.load(paths['reference'],mmap_mode='r',allow_pickle=False)
    peaks=ndi.maximum(ref[li//w,li%w],ll,np.arange(253)).astype(np.float32);peaks[0]=0
    px=support['source_px_km'];sigma=45/px;halo=int(4*sigma+.5)+int(np.ceil(80/px))+9;env_radius=int(4*(20/px)+.5)+max(3,int(round(60/px))|1)//2
    assert halo>env_radius
    mem=np.empty(len(idx),np.float32);envelope=mem.copy();donor=np.empty(len(idx),np.int32);columns=(w+95)//96;tile=(yy//96)*columns+xx//96;clearance=np.inf;tiles=0
    for ident in np.unique(tile):
        sel=np.flatnonzero(tile==ident);ty,tx=divmod(int(ident),columns);b=[max(0,ty*96-halo),min(h,(ty+1)*96+halo),max(0,tx*96-halo),min(w,(tx+1)*96+halo)]
        lone=sparse.crop(pl,b,w);ranges=sparse.crop(pr,b,w);assert lone.any();d,(ny,nx)=ndi.distance_transform_edt(~lone,return_indices=True);ly,lx=yy[sel]-b[0],xx[sel]-b[2]
        sides=[]
        if b[0]>0:sides.append(ly+1)
        if b[1]<h:sides.append(b[1]-b[0]-ly)
        if b[2]>0:sides.append(lx+1)
        if b[3]<w:sides.append(b[3]-b[2]-lx)
        if sides:clearance=min(clearance,float(np.min(np.minimum.reduce(sides)-d[ly,lx])))
        donor[sel]=(ny[ly,lx]+b[0])*w+nx[ly,lx]+b[2]
        seed=lone|(ranges&(d*px<=80));smooth=ndi.gaussian_filter(seed.astype(np.float32),sigma);mem[sel]=smooth[ly,lx]
        cy,cx=np.nonzero(lone);positions=np.searchsorted(li,(cy+b[0])*w+cx+b[2]);top=np.zeros(lone.shape,np.float32);top[cy,cx]=peaks[ll[positions]]
        filtered=ndi.gaussian_filter(ndi.maximum_filter(top,size=max(3,int(round(60/px))|1)),20/px);envelope[sel]=filtered[ly,lx];tiles+=1
    checks['every_nearest_lone_has_complete_context']=clearance>0
    checks['whole_component_reference_summits_exact']=all(peaks[r['label']]==r['reference_max'] for r in raw['stamps']['lone']['components']['records'])
    del pl,pr,stamps,li,ll,peaks,lone,ranges,seed,smooth,top,filtered,d,ny,nx,positions,cy,cx
    fam=arrays(read(cfg['inputs']['raw_families'])['payload']);pos=np.searchsorted(fam['native_index'],donor);assert np.array_equal(fam['native_index'][pos],donor);family=fam['family'][pos].copy();del fam,pos
    seed=direct_noise([h,w],idx,read(cfg['inputs']['seed_reference'])['noise'],False);noise=direct_noise([h,w],idx,read(cfg['inputs']['lone_noise'])['noise'],True)
    b=ref[yy,xx];q=np.clip((mem-.06)/(.20-.06),0.,1.);q=q*q*(3.-2.*q);rel=np.maximum(envelope-b,0.)
    args=read(cfg['inputs']['args'])['sheets']['lp']['stageC']['args'];k=float(args[args.index('--lc-k')+1]);assert float(args[args.index('--lc-sigma-km')+1])==45.
    expected=dict(membership=mem,lone_summit_envelope_m=envelope,nearest_lone_native_index=donor,family=family,
        u_shape=q*(.7+.3*noise)+.3*(mem/max(membership['eligible_membership_global_max'],1e-6)),k_mult=k*(1.+.15*noise),
        z_start=b+5.*seed,upl_group=group,upl_mean=b+q*.25*rel,upl_peak=np.maximum(b+q*.45*rel,b+30.))
    errors={};tolerances=dict(u_shape=1e-6,k_mult=1e-6,z_start=2e-4)
    for key,value in expected.items():
        errors[key]=float(np.max(np.abs(value.astype(np.float64)-a[key].astype(np.float64))));checks[key+'_every_value_exact_or_toleranced']=errors[key]<=tolerances.get(key,0.)
    checks['constants_and_alias_exact']=doc['constants']==dict(acc_crit_km2=12.,d_mult=1.,upl_type=2,source_protect=False) and doc['aliases']==dict(ceiling='upl_peak')
    assert all(checks.values()),dict(checks=checks,errors=errors)
    out=report.parent/'CARRAND_LONE_UPLAND_NUMERIC_VERIFIED_v1.json'
    write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,slice=doc['slice'],cells=len(idx),full_eligible_cells=offset,eligible_classes=classes,maximum_absolute_errors=errors,tolerances=tolerances,membership_max=float(mem.max()),proof_tiles=tiles,minimum_complete_lone_clearance_pixels=clearance,
        scope='Full raw-grid eligibility/ID scan; independent 96-cell rectangular geometry from original packed class planes, original reference component peaks, original EDT donors and separately written numerical equations with direct-coordinate global noise. Every candidate value checked. Source prefix only.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    parser=argparse.ArgumentParser(add_help=False);parser.add_argument('--report',type=Path,required=True);parsed,_=parser.parse_known_args();stem=parsed.report.parent.stem if parsed.report.name=='worker.json' else parsed.report.stem
    profile=PKG/'profiles'/(stem+'.json');cfg=load_json(profile);r=cfg['inputs']['provenance_dependencies'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256'];extra=[]
    for row in load_json(ROOT/r['path'])['sources']:
        p=ROOT/row['path'];assert file_identity(p)['sha256']==row['sha256'];extra.append(p)
    extra.append(Path(__file__).with_name('verify_carrand_fjord_numeric_v1.py'))
    raise SystemExit(run(__file__,profile,lambda report:worker(report,profile),extra_sources=tuple(extra)))
