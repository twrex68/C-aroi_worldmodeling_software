"""Independent complete regional envelope, nearest-family and field oracle."""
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
import carrand_fjord_sparse_v1 as rectangles


def worker(report,profile):
    cfg=load_json(profile);paths={k:ROOT/r['path'] for k,r in cfg['inputs'].items()}
    for k,p in paths.items():assert file_identity(p)['sha256']==cfg['inputs'][k]['sha256'],k
    assert read(cfg['inputs']['support_verified'])['passed']
    support=read(cfg['inputs']['support']);doc=read(cfg['inputs']['candidate']);actual=arrays(doc['payload']);idx=actual['native_index'];h,w=support['native_shape'];yy,xx=np.divmod(idx,w);g=read(cfg['inputs']['provinces']);px=(g['dy_km']+g['dx_km'])/2
    complete=arrays(support['payloads']['membership']);lo,hi=doc['slice'];checks=dict(complete_batch_membership_and_winning_ids=np.array_equal(idx,complete['native_index'][lo:hi]) and np.array_equal(actual['region_id'],complete['region_id'][lo:hi]));del complete
    m=np.zeros(len(idx),np.float32);fm=m.copy();fp=m.copy();tf=np.ones(len(idx),np.float32);rid=np.zeros(len(idx),np.int16)
    for region in support['regions']:
        b=region['bbox'];sel=np.flatnonzero((yy>=b[0])&(yy<b[1])&(xx>=b[2])&(xx<b[3]))
        if not len(sel):continue
        a=arrays(read(region['source'])['payload']);iy,ix=yy[sel]-b[0],xx[sel]-b[2];values=a['m'][iy,ix];better=values>m[sel];positions=sel[better];m[positions]=values[better];rid[positions]=region['source_index']
        fm[positions]=a['fm'][iy[better],ix[better]];fp[positions]=a['fp'][iy[better],ix[better]];tf[positions]=a['tf'][iy[better],ix[better]];del a
    checks['original_region_max_precedence_exact']=np.array_equal(rid,actual['region_id']) and np.array_equal(m,actual['region_m']) and bool((m>.01).all())
    ref=np.load(paths['reference'],mmap_mode='r',allow_pickle=False);raw=read(cfg['inputs']['raw_stamps']);allids=[];alltop=[];whole_peaks=True
    for kind in ('lone','hill'):
        a=arrays(raw['stamps'][kind]['payload']);li=a['native_index'];lab=a['stamp_label'];peaks=ndi.maximum(ref[li//w,li%w],lab,np.arange(raw['stamps'][kind]['components']['n_components']+1)).astype(np.float32);peaks[0]=0
        whole_peaks &= all(peaks[r['label']]==r['reference_max'] for r in raw['stamps'][kind]['components']['records']);allids.append(li);alltop.append(peaks[lab]);del a
    topids=np.concatenate(allids);topvalues=np.concatenate(alltop);order=np.argsort(topids);topids=topids[order];topvalues=topvalues[order];del order,allids,alltop,li,lab,peaks
    checks['every_whole_lone_and_hill_reference_summit_exact']=whole_peaks
    packed=arrays(support['payloads']['envelope_support'])['packed_region_support'];lone=np.empty((h,w//8),np.uint8);source=Members(dict(cls=(paths['partition'],'cls')))
    for y in range(0,h,64):n=min(64,h-y);lone[y:y+n]=np.packbits(source.rows(n)['cls']==5,axis=1,bitorder='little')
    source.close();donor=actual['nearest_lone_native_index'];cy,cx=np.divmod(donor,w);assert (((lone[cy,cx//8]>>(cx%8))&1)>0).all()
    upper=np.hypot(yy-cy,xx-cx);maximum_rect=0;clearance=np.inf;nearest=np.empty(len(idx),np.int32);envs=np.empty(len(idx),np.float32);cols=(w+127)//128;tile=(yy//128)*cols+xx//128
    size=max(3,int(round(60/px))|1);halo=size//2+int(4*(20/px)+.5)+int(4*(60/px)+.5)+11
    for ident in np.unique(tile):
        sel=np.flatnonzero(tile==ident);ty,tx=divmod(int(ident),cols);dhalo=int(np.ceil(upper[sel].max()))+3
        b=[max(0,ty*128-dhalo),min(h,(ty+1)*128+dhalo),max(0,tx*128-dhalo),min(w,(tx+1)*128+dhalo)]
        maximum_rect=max(maximum_rect,(b[1]-b[0])*(b[3]-b[2]));assert maximum_rect<=3000000,'Nearest-lone oracle requires smaller bounded context'
        mask=rectangles.crop(lone,b,w);assert mask.any();distance,(ny,nx)=ndi.distance_transform_edt(~mask,return_indices=True);iy,ix=yy[sel]-b[0],xx[sel]-b[2]
        sides=[]
        if b[0]>0:sides.append(iy+1)
        if b[1]<h:sides.append(b[1]-b[0]-iy)
        if b[2]>0:sides.append(ix+1)
        if b[3]<w:sides.append(b[3]-b[2]-ix)
        if sides:clearance=min(clearance,float(np.min(np.minimum.reduce(sides)-distance[iy,ix])))
        nearest[sel]=(ny[iy,ix]+b[0])*w+nx[iy,ix]+b[2];del mask,distance,ny,nx
        b=[max(0,ty*128-halo),min(h,(ty+1)*128+halo),max(0,tx*128-halo),min(w,(tx+1)*128+halo)];i,j=np.searchsorted(topids,[b[0]*w,b[1]*w]);sy,sx=np.divmod(topids[i:j],w);inside=(sx>=b[2])&(sx<b[3]);top=np.zeros((b[1]-b[0],b[3]-b[2]),np.float32);top[sy[inside]-b[0],sx[inside]-b[2]]=topvalues[i:j][inside]
        local=ndi.gaussian_filter(ndi.maximum_filter(top,size=size),20/px);local=np.maximum(local,ref[b[0]:b[1],b[2]:b[3]]);supp=rectangles.crop(packed,b,w)
        num=ndi.gaussian_filter(np.where(supp,local,0.).astype(np.float32),60/px);den=ndi.gaussian_filter(supp.astype(np.float32),60/px);corrected=np.where(supp&(den>1e-3),np.maximum(local,num/np.maximum(den,1e-3)),local).astype(np.float32)
        envs[sel]=corrected[yy[sel]-b[0],xx[sel]-b[2]]
    checks['all_nearest_queries_have_complete_EDT_support']=clearance>0;checks['every_original_nearest_lone_including_ties_exact']=np.array_equal(nearest,donor)
    del topids,topvalues,packed,lone,top,local,supp,num,den,corrected
    familydoc=read(cfg['inputs']['raw_families'])
    with np.load(ROOT/familydoc['payload']['path'],allow_pickle=False) as f:
        fi=f['native_index'];positions=np.searchsorted(fi,nearest);assert np.array_equal(fi[positions],nearest);family=f['family'][positions]
    del fi,positions
    seed=direct_noise([h,w],idx,read(cfg['inputs']['seed_reference'])['noise'],False);stats={r['name']:r for r in read(cfg['inputs']['regional_noise'])['fields']};ns={key:direct_noise([h,w],idx,stats[key],True) for key in ('region_lobes','region_k','region_sector')}
    base=ref[yy,xx];rel=np.maximum(envs-base,0.);lobes=np.clip(1.+.2*ns['region_lobes'],.5,1.5);mean=base+m*fm*rel*lobes*tf;peak=base+np.maximum(m*fp*rel*lobes*tf,30.*m)
    u=np.clip(m*(1.+.3*ns['region_k']+.3*(lobes-1.)),0.,None);k=3.*(1.+.15*ns['region_k'])*np.exp(.2*ns['region_sector']);overlap=np.zeros(len(idx),bool)
    for key in cfg['lone_parts']:
        old=arrays(read(cfg['inputs'][key])['payload']);oi=old['native_index'];positions=np.searchsorted(oi,idx);take=np.flatnonzero(positions<len(oi));take=take[oi[positions[take]]==idx[take]];p=positions[take];assert not overlap[take].any();overlap[take]=True;weight=1.-m[take]
        mean[take]+=weight*np.maximum(old['upl_mean'][p]-mean[take],0.);peak[take]+=weight*np.maximum(old['upl_peak'][p]-peak[take],0.);u[take]+=weight*np.maximum(old['u_shape'][p]-u[take],0.);k[take]=m[take]*k[take]+weight*old['k_mult'][p];del old
    expected=dict(region_m=m,regional_summit_envelope_m=envs,family=family,prior_lone_upland=overlap,u_shape=u,k_mult=k,z_start=base+5.*seed,upl_group=40000+rid.astype(np.int32),upl_mean=mean,upl_peak=np.maximum(np.maximum(peak,mean+1.),base+5.*seed+1.))
    errors={};tolerances=dict(u_shape=1e-6,k_mult=2e-6,z_start=2e-4,upl_mean=2e-4,upl_peak=2e-4)
    for key,value in expected.items():
        errors[key]=float(np.max(np.abs(value.astype(np.float64)-actual[key].astype(np.float64))));checks[key+'_every_value_matches_oracle']=errors[key]<=tolerances.get(key,0.)
    checks['constants_and_alias_exact']=doc['constants']==dict(acc_crit_km2=12.,d_mult=1.,upl_type=2,source_protect=False) and doc['aliases']==dict(ceiling='upl_peak')
    assert all(checks.values()),dict(checks=checks,errors=errors)
    out=report.parent/'CARRAND_REGIONAL_NUMERIC_VERIFIED_v1.json';write_new_json(out,dict(passed=True,inputs=cfg['inputs'],checks=checks,slice=doc['slice'],cells=len(idx),maximum_absolute_errors=errors,tolerances=tolerances,overlapping_lone_upland_cells=int(overlap.sum()),maximum_nearest_lone_distance_pixels=float(upper.max()),maximum_original_EDT_rectangle_cells=maximum_rect,minimum_context_clearance_pixels=clearance,
        scope='Independent original reference maxima, different 128-cell envelope rectangles with expanded complete halo, raw full-class EDT for every donor including ties, separate regional formulas/convex blend and direct native noise. Complete source membership already independently proven. No terrain or whole-lone prominence claim.'))
    write_new_json(report,dict(passed=True,checks=checks,control=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out))))


if __name__=='__main__':
    parser=argparse.ArgumentParser(add_help=False);parser.add_argument('--report',type=Path,required=True);parsed,_=parser.parse_known_args();stem=parsed.report.parent.stem if parsed.report.name=='worker.json' else parsed.report.stem
    profile=PKG/'profiles'/(stem+'.json');cfg=load_json(profile);r=cfg['inputs']['provenance_dependencies'];assert file_identity(ROOT/r['path'])['sha256']==r['sha256'];extra=[]
    for row in load_json(ROOT/r['path'])['sources']:
        p=ROOT/row['path'];assert file_identity(p)['sha256']==row['sha256'];extra.append(p)
    extra.append(Path(__file__).with_name('verify_carrand_fjord_numeric_v1.py'))
    raise SystemExit(run(__file__,profile,lambda report:worker(report,profile),extra_sources=tuple(extra)))
