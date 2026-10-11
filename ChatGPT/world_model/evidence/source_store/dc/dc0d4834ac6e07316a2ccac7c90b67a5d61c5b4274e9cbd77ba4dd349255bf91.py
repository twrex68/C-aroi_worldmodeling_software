"""Carry authored absolute source shapes without confusing relief and datum."""
import numpy as np

def apply(fields,reference,target,active,wet,core,water,bed,feature_id):
    if not all(a.shape==reference.shape for a in [target,active,wet,core,water,bed,feature_id]):raise ValueError('Native shape mismatch')
    if np.any(wet&core) or not np.isfinite(target[active]).all():raise ValueError('Invalid design priority or target')
    out={k:v.copy() for k,v in fields.items()};delta=np.where(active,target-reference,0.)
    # Move absolute datum quantities together. Relative uplift/carving and
    # source ownership remain separate from the explicit design hold mask.
    for key in ['z_start','ceiling']:
        old=fields[key].astype(float);use=active&np.isfinite(old);value=old.copy();value[use]+=delta[use];out[key]=value
    for key,domain in [('upl_mean',fields['upl_type']>0),('upl_peak',fields['upl_type']>0),('lone_target',fields['lone_target']>0),('canyon_base',fields['canyon_h']>0)]:
        old=fields[key].astype(float);use=active&domain;value=old.copy();value[use]+=delta[use];out[key]=value
    out['z_start'][core]=target[core]
    out['z_start'][wet]=water[wet]
    moved_reference=np.where(active,target,reference).astype(float);moved_reference[wet]=water[wet]
    out.update(carrand_reference_m=moved_reference,saral_source_shift_m=delta,
        saral_design_target_m=np.where(active,target,np.nan),saral_design_active=active.copy(),
        saral_design_fixed=(core|wet),saral_fixed_bank=core.copy(),carrand_selected_water=wet.copy(),
        carrand_water_feature_id=feature_id.copy(),carrand_water_surface_m=water.copy(),
        carrand_water_bed_m=bed.copy())
    return out
