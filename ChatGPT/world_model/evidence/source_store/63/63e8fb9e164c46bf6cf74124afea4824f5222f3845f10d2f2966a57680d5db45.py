"""Fresh complete-owner range terms for the Saral neighbour rectangle."""
from pathlib import Path
import gc
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import carrand_gap_source_v1 as adapter
import carrand_source_context_v1 as stream
import build_carrand_enclosed_holes_v1 as holes
import inspect_carrand_source_support_v1 as crops
import build_carrand_families_v1 as families
import cearoi_seeds_v1 as seeds
import cearoi_native_geom_v1 as geometry
from adopt_saral_feature_cuts_v2 import read,arrays
PROFILE=PKG/'profiles/saral_range_fields_v1.json'

def worker(report):
    p=load_json(PROFILE);paths={k:ROOT/r['path'] for k,r in p['inputs'].items()}
    for k,path in paths.items():assert file_identity(path)['sha256']==p['inputs'][k]['sha256'],k
    ctx=load_json(paths['context']);assert ctx['passed'];b=ctx['native_bbox'];h,w=ctx['native_shape'];raw=arrays(ctx['payload']);m=raw['cls']==4;yy,xx=np.nonzero(m);yy+=b[0];xx+=b[2]
    assert len(ctx['ranges'])==1 and ctx['ranges'][0]['range_id']==1
    rb=ctx['ranges'][0]['bbox'];box=[rb[0]-64,rb[1]+64,rb[2]-64,rb[3]+64];assert (box[1]-box[0])*(box[3]-box[2])<2500000
    geo=load_json(paths['margin_context']);px=(geo['dy_km']+geo['dx_km'])/2
    st=stream.Members(dict(cls=(paths['partition'],'cls'),lake_id=(paths['partition'],'lake_id'),protect=(paths['aux'],'protect')))
    classification,labels,filled=holes.scan(st,[box],geo['dy_km']*geo['dx_km'],1000.);fill=filled[0];del labels,filled
    old=load_json(paths['holes']);checks=dict(global_holes_exact=classification['components']==old['components'] and classification['accepted_labels']==old['accepted_labels']);del classification,old
    cls=crops.member_crops(paths['partition'],'cls',[box])[0];owner=crops.member_crops(paths['ranges'],'owner',[box])[0];mask=(cls==4)&(owner==1);del cls,owner
    checks['complete_owner_cells']=int(mask.sum())==ctx['ranges'][0]['cells']
    lab,_=ndi.label(mask|fill,np.ones((3,3),bool));hit=np.unique(lab[mask]);edge=np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]]);checks['distance_support_not_clipped']=not bool(np.any(np.isin(hit,edge)));del lab,hit,edge
    api=adapter.range_api(paths['source']);z13=np.load(paths['z13'],mmap_mode='r',allow_pickle=False);closed=ndi.grey_closing(np.array(z13[box[0]:box[1],box[2]:box[3]]),size=(9,9));del z13
    gy,gx,pp,qq,low=api['comp_norm_filled'](closed,mask,fill);del closed,mask,fill;gy+=box[0];gx+=box[2]
    ruled={r['range_id']:r for r in load_json(paths['ruled'])['ranges'] if r['sheet']=='lp'};code=ruled[1]['family_code'];cv=api['CARVE'][code]
    api.update(ys=gy,xs=gx,p=pp,q=qq,rid=1,code=code,ruled=ruled);exec(api['shape_equations'],api)
    key=gy.astype(np.int64)*w+gx;wanted=yy.astype(np.int64)*w+xx;ix=np.searchsorted(key,wanted);assert np.array_equal(key[ix],wanted)
    u=api['s'][ix].astype(np.float32);source_p=pp[ix].copy();source_q=qq[ix].copy();del key,wanted,ix,gy,gx,pp,qq,api;gc.collect()
    atlas={r['range_id']:r for r in load_json(paths['atlas'])['sheets']['lp']['ranges']};axis=atlas[1]['axis_bearing_deg'];bearing={'across':axis+90.,'along':axis}.get(cv[4],axis)
    api=adapter.range_api(paths['source']);anis=api['aniso_noise']((rb[1]-rb[0],rb[3]-rb[2]),bearing,20/px,cv[3] if cv[4]!='none' else 1,seeds.rng(20260918,'lp','uplift_field_v2','carve',1));k=(np.float32(cv[5])*(1.+cv[2]*np.clip(anis[yy-rb[0],xx-rb[2]],-2,2)).astype(np.float32));del anis,api;gc.collect()
    fabric=adapter.sample_normalized(load_json(paths['fabric'])['fabric_noise'],[b])[0]
    with np.load(paths['structure'],allow_pickle=False) as f:coherence=f['coherence']
    coh=np.clip(families.block_lookup(coherence,yy,xx),0,1);u*=1.+.12*fabric[m]*(.5+.5*coh);del fabric,coherence,coh
    margin=arrays(geo['payload']);protected=margin['source_protect'][m];u[protected]=0;k[protected]=1
    acc=np.full(len(yy),cv[0],np.float32);dm=np.full(len(yy),cv[1],np.float32);acc[protected]=0;dm[protected]=1
    noise=arrays(load_json(paths['noise'])['payload']);stats={r['label']:r for r in ctx['components']['range_stamp']['records']};labels=raw['range_stamp_label'][m];base=np.array([stats[int(q)]['z13_min'] for q in labels],np.float32)
    zz=raw['z13'][m];ref=raw['reference'][m];start=base+.12*(zz-base)+5*noise['seed_noise'][m];start[protected]=ref[protected];start=np.maximum(start,np.minimum(ref,.5))
    env=np.float32(load_json(paths['v13_report'])['envelopes']['1']);native=geometry.NativeTransform.from_json(paths['transform']);lat,_=native.latlon(yy.astype(float),xx.astype(float));taper=1.-.15*np.clip((lat-55.)/(84.9-55.),0,1)-.15*np.clip((-lat-60.)/(75.-60.),0,1);ceiling=(env*taper).astype(np.float32)
    checks['finite_source_terms']=bool(all(np.isfinite(v).all() for v in [u,k,acc,dm,start,ceiling]));checks['source_protection_retained']=bool(np.all(u[protected]==0) and np.array_equal(start[protected],ref[protected]))
    dest=report.parent/'SARAL_RANGE_FIELDS_v1.npz'
    with dest.open('xb') as f:np.savez_compressed(f,native_yx=np.c_[yy,xx],u_shape=u,k_mult=k,acc_crit_km2=acc,d_mult=dm,family=np.full(len(yy),code,np.uint8),z_start=start,ceiling=ceiling,source_p=source_p,source_q=source_q,source_protected=protected)
    record=report.parent/'SARAL_RANGE_FIELDS_v1.json';out=dict(inputs=p['inputs'],payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),checks=checks,passed=all(checks.values()),local_range_cells=len(yy),complete_owner_cells=ctx['ranges'][0]['cells'],owner_bbox=rb,processing_bbox=box,source_family=code,axis_bearing_deg=axis,scope='Original complete-owner shape and anisotropic carving, original full-native fabric, global connected-component start and native polar ceiling in the Saral rectangle. Enclosed-gap funnel effects must be checked before claiming final range uplift; this does not alter k/start fields required by ordinary-margin final blending.',fresh_stage_c_complete=False)
    write_new_json(record,out);write_new_json(report,dict(passed=out['passed'],checks=checks,local_range_cells=len(yy),control=dict(path=record.relative_to(ROOT).as_posix(),**file_identity(record))))

if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(m.__file__) for m in [adapter,stream,holes,crops,families,seeds,geometry]]))
