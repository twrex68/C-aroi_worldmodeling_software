"""Bind current banks, grade, water and native mean controls to fresh C26."""
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
import carrand_saral_terrain_reader_v11 as reader
import saral_source_design_v1 as design
import build_carrand_fresh_carry_v1 as prior
import build_saral_native_bank_source_v1 as deps
import saral_valley_grade_reader_v1 as grade
from adopt_saral_feature_cuts_v2 import read,arrays
PROFILE=PKG/'profiles/saral_source_design_v2.json'

def overlay(target,native,values,bbox):
    y,x=native.T;inside=(y>=bbox[0])&(y<bbox[1])&(x>=bbox[2])&(x<bbox[3]);y=y[inside]-bbox[0];x=x[inside]-bbox[2]
    mask=np.zeros(target.shape,bool);mask[y,x]=True;target[y,x]=values[inside];return mask,inside

def worker(report):
    p=load_json(PROFILE);d={k:read(r) for k,r in p['inputs'].items()};src=d['source'];assert src['passed'] and src['source_equations_complete_for_core'];a=arrays(src['payload']);b=src['native_bbox'];shape=a['cls'].shape;y,x=np.mgrid[b[0]:b[1],b[2]:b[3]]
    t=reader.SaralSystemTerrain(ROOT/p['inputs']['terrain']['path']);cal=arrays(d['calibration']['payload']);bank=arrays(d['bank']['payload']);valley=arrays(d['valley']['payload'])
    observations={}
    for st in range(0,y.size,1024):
        z=t.sample_native(y.ravel()[st:st+1024],x.ravel()[st:st+1024])
        for k in ['kind','feature_id','water_m','solid_m','bank_core','minimum_land_m']:
            if k not in observations:observations[k]=np.empty(y.size,z[k].dtype)
            observations[k][st:st+1024]=z[k]
    observations={k:v.reshape(shape) for k,v in observations.items()};wet=observations['kind']==1;assert not np.any(observations['kind']==2),'Islands require their own explicit source consumer'
    box=t.bank_source_bbox;code=t.bank_source_code[y-box[0],x-box[2]];kind=code&7
    new=map_coordinates(t.coarse,[(y-t.origin[0])/t.step,(x-t.origin[1])/t.step],order=1,mode='nearest')
    old=map_coordinates(t.mapped_relief.oldbase,[(y-t.origin[0])/t.step,(x-t.origin[1])/t.step],order=1,mode='nearest')
    cb=d['calibration']['bbox'];width=cb[3]-cb[2];genuine=cal['genuine_plain_control'];idx=cal['native_plain_index'][genuine];values=cal['native_plain_datum_m'][genuine]
    # The bank-aware calibration supplies exact native values. Its prior scale
    # is not misread as a new single multiplicative scale; residual interpolation
    # starts from the already-approved regional lattice and holds each control.
    plain=prior.extended_target(t.coarse,idx,values,width,(cb[1]-cb[0],width),b,t.origin,t.step,p['parameters']['control_residual_radius_native_cells']).astype(float)
    source=a['reference_m'].astype(float);target=source.copy();feature=kind==2;plainmask=np.isin(kind,[1,3]);target[feature]=source[feature]+np.maximum(new-old,0)[feature];target[plainmask]=plain[plainmask]
    mean_yx=np.c_[idx//width+cb[0],idx%width+cb[2]];mean_mask,mean_sel=overlay(target,mean_yx,values,b)
    valley_mask,vs=overlay(target,valley['native_yx'],valley['target_m'],b)
    bank_mask,bs=overlay(target,bank['native_yx'],bank['bank_target_m'],b)
    active=feature|plainmask|mean_mask|valley_mask|bank_mask;active&=~wet;core=observations['bank_core']&bank_mask&~wet
    excluded={'cls','legacy_lake_id','reference_m','native_bbox'};fields={k:v for k,v in a.items() if k not in excluded};out=design.apply(fields,source,target,active,wet,core,observations['water_m'],observations['solid_m'],observations['feature_id'])
    out.update(cls=a['cls'],legacy_lake_id=a['legacy_lake_id'],native_bbox=np.array(b),saral_bank_target_m=np.where(bank_mask,target,np.nan),saral_valley_active=valley_mask,saral_mean_control=mean_mask,carrand_minimum_land_height_m=observations['minimum_land_m'])
    # The engine consumer must explicitly hold the serialized bank/wet mask;
    # leaving it in a sidecar is not a claim of downstream propagation.
    checks=dict(established_plain_residual_radius=p['parameters']['control_residual_radius_native_cells']==d['carry_policy']['parameters']['control_residual_radius_native_cells'],all_native_grade_controls_present=int(vs.sum())==1062,bank_dry_priority=not bool(np.any(bank_mask&wet)),all_genuine_mean_controls_retained=bool(np.array_equal(target[mean_yx[mean_sel,0]-b[0],mean_yx[mean_sel,1]-b[2]],values[mean_sel])),finite_initial_and_reference=bool(np.isfinite(out['z_start']).all() and np.isfinite(out['carrand_reference_m']).all()),inner_bank_source_exact=bool(np.array_equal(out['z_start'][core],target[core])),wet_source_surface_exact=bool(np.array_equal(out['z_start'][wet],observations['water_m'][wet])),source_protection_flags_exact=np.array_equal(out['protect'],fields['protect']))
    for k in ['u_shape','k_mult','acc_crit_km2','d_mult','family','upl_type','upl_group','lem_extra']:checks[k+'_relative_field_exact']=np.array_equal(out[k],fields[k])
    finite=active&np.isfinite(fields['ceiling']);checks['reference_to_ceiling_headroom_retained']=bool(np.allclose(out['ceiling'][finite]-out['carrand_reference_m'][finite],fields['ceiling'][finite].astype(float)-source[finite],atol=1e-9,rtol=0))
    checks['planetary_cap_not_exceeded']=bool(np.all(out['ceiling'][finite]<=8424))
    counts=dict(core_cells=y.size,source_features=int(feature.sum()),plain_cells=int(plainmask.sum()),current_wet_cells=int(wet.sum()),fixed_inner_bank_cells=int(core.sum()),bank_controls=int(bank_mask.sum()),valley_controls=int(valley_mask.sum()),genuine_mean_controls=int(mean_mask.sum()),source_shift_min_max_m=[float(out['saral_source_shift_m'].min()),float(out['saral_source_shift_m'].max())])
    dest=report.parent/'SARAL_DESIGNED_SOURCE_CORE_v2.npz'
    with dest.open('xb') as f:np.savez_compressed(f,**out)
    record=report.parent/'SARAL_DESIGNED_SOURCE_CORE_v2.json';checks={k:bool(v) for k,v in checks.items()}
    rec=dict(inputs=p['inputs'],parameters=p['parameters'],passed=all(checks.values()),checks=checks,measurements=counts,native_bbox=b,payload=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest)),source_design_carried=True,downstream_design_hold_proven=False,terrain_adopted=False,hydrology_computed=False,scope='Fresh complete C26 core with explicit approved source-reference shifts, unchanged relative erosion fields, exact native bank/mean priorities, separate water surface/bed/IDs, and a serialized inner-bank/water hold mask. The actual production driver must consume that mask and carry references through all fits; fine routing and terrain completion remain separate.')
    write_new_json(record,rec);write_new_json(report,dict(passed=rec['passed'],checks=checks,measurements=counts,control=dict(path=record.relative_to(ROOT).as_posix(),**file_identity(record))))

if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=[Path(m.__file__) for m in [reader,design,prior,deps,grade,*deps.MODULES]]))
