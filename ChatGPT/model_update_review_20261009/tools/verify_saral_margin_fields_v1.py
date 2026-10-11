"""Independent numerical checks of saved ordinary-margin source fields."""
from pathlib import Path
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,PKG,load_json,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
PROFILE=PKG/'profiles/saral_margin_fields_verify_v1.json'

def worker(report):
    p=load_json(PROFILE);d={k:read(r) for k,r in p['inputs'].items()};c=arrays(d['context']['payload']);n=arrays(d['noise']['payload']);f=arrays(d['fields']['payload']);g=arrays(d['grade']['payload']);b=d['context']['native_bbox'];y,x=f['native_yx'].T;iy,ix=y-b[0],x-b[2];mask=c['ordinary_margin'];checks={}
    checks['every_margin_once_exact']=np.array_equal(f['native_yx'],np.argwhere(mask)+[b[0],b[2]])
    distance=c['range_distance_km'][iy,ix];hint=c['range_back'][iy,ix]|(c['district_family_warped'][iy,ix]==5);dmf=c['district_family_warped'][iy,ix];base=c['reference_m'][iy,ix].astype(float);fraction=np.clip(distance/150,0,1)
    u=np.where(hint,.5*(1-fraction*fraction*(3-2*fraction)),.3*np.exp(-distance/25));u=np.where(dmf==13,.5*u,u);u*=np.where(hint,1+.3*n['margin_clipped_2'][iy,ix],1+.5*n['margin_clipped_2'][iy,ix])
    expected=dict(u_shape=np.maximum(u,0).astype(np.float32),k_mult=np.where(hint,.5,2).astype(np.float32),acc_crit_km2=np.where(hint,16,12).astype(np.float32),d_mult=np.where(hint,1,1.3).astype(np.float32),family=c['nearest_family'][iy,ix],ceiling=np.maximum(base+np.where(hint,.6,.35)*(c['nearest_ceiling_m'][iy,ix].astype(float)-base),base+50).astype(np.float32),z_start=(base+5*n['seed_noise'][iy,ix]+15*n['margin_start_clipped_2'][iy,ix]).astype(np.float32))
    differences={}
    for k,v in expected.items():
        differences[k]=float(np.max(np.abs(v.astype(float)-f[k].astype(float))));checks[k+'_source_equation_exact']=np.array_equal(v,f[k])
    # Original source resolution and classification determine which neighbour
    # fields are still required for the actual final Gaussian blending pass.
    radius=int(4*(12/((d['context']['dy_km']+d['context']['dx_km'])/2))+.5)
    support=ndi.minimum_filter(mask.astype(np.uint8),size=2*radius+1,mode='constant',cval=0)>0
    gy,gx=g['native_yx'].T;covered=mask[gy-b[0],gx-b[2]];complete=support[gy-b[0],gx-b[2]]
    checks['all_accepted_grade_cells_have_fresh_margin_terms']=bool(covered.all())
    checks={k:bool(v) for k,v in checks.items()}
    write_new_json(report,dict(passed=all(checks.values()),checks=checks,measurements=dict(source_cells=len(y),maximum_field_differences=differences,accepted_grade_cells=len(gy),final_blend_radius_native_cells=radius,grade_cells_with_all_margin_blend_support=int(complete.sum()),grade_cells_requiring_other_class_neighbours=int((~complete).sum())),scope='Independent equations for all ordinary margins. Final blend needs the declared surrounding range/plain source fields; this proof is not a completed C26 run.'))

if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker))
