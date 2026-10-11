"""Independent checks of saved fresh-source controls and numerical priorities."""
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
PROFILE=PKG/'profiles/saral_source_design_verify_v1.json'

def worker(report):
    p=load_json(PROFILE);d={k:read(r) for k,r in p['inputs'].items()};old=arrays(d['source']['payload']);a=arrays(d['designed']['payload']);prior=arrays(d['first_design']['payload']);bank=arrays(d['bank']['payload']);valley=arrays(d['valley']['payload']);b=d['designed']['native_bbox'];target=a['saral_design_target_m'];active=a['saral_design_active'];wet=a['carrand_selected_water'];core=a['saral_fixed_bank'];fixed=a['saral_design_fixed'];checks={}
    checks['native_registration_exact']=np.array_equal(a['native_bbox'],old['native_bbox'])
    checks['fixed_mask_is_only_water_and_bank']=np.array_equal(fixed,wet|core) and not np.any(wet&core)
    expected=old['z_start'].astype(float).copy();expected[active]+=target[active]-old['reference_m'][active];expected[core]=target[core];expected[wet]=a['carrand_water_surface_m'][wet]
    checks['initial_absolute_shift_and_priority_exact']=np.array_equal(expected,a['z_start'])
    checks['reference_and_held_bank_exact']=np.array_equal(a['carrand_reference_m'][active],target[active]) and np.array_equal(a['z_start'][core],target[core])
    checks['current_water_not_reconstructed_as_legacy_pool']=np.all(a['carrand_water_feature_id'][wet]>0) and np.array_equal(a['z_start'][wet],a['carrand_water_surface_m'][wet]) and np.all(a['carrand_water_bed_m'][wet]<a['carrand_water_surface_m'][wet])
    for k in ['u_shape','k_mult','acc_crit_km2','d_mult','family','protect','outlets','lem_extra','upl_type','upl_group']:
        checks[k+'_unchanged']=np.array_equal(a[k],old[k])
    finite=active&np.isfinite(old['ceiling']);headroom_error=float(np.max(np.abs((a['ceiling'][finite]-a['carrand_reference_m'][finite])-(old['ceiling'][finite].astype(float)-old['reference_m'][finite])),initial=0));checks['absolute_reference_ceiling_headroom']=headroom_error<=1e-9
    by,bx=bank['native_yx'].T;sel=(by>=b[0])&(by<b[1])&(bx>=b[2])&(bx<b[3]);yy=by[sel]-b[0];xx=bx[sel]-b[2];checks['all_native_bank_targets_exact']=np.array_equal(target[yy,xx],bank['bank_target_m'][sel])
    gy,gx=valley['native_yx'].T;gy-=b[0];gx-=b[2];inbank=np.isfinite(a['saral_bank_target_m'][gy,gx]);error=float(np.max(np.abs(target[gy,gx]-valley['target_m'])));checks['grade_targets_match_native_precision']=error<=.000122071;checks['nonbank_grade_targets_exact']=np.array_equal(target[gy[~inbank],gx[~inbank]],valley['target_m'][~inbank])
    checks['no_nonfinite_start_or_cap_violation']=np.isfinite(a['z_start']).all() and np.all(a['ceiling'][finite]<=8424)
    difference={k:float(np.nanmax(np.abs(a[k]-prior[k]),initial=0)) for k in ['z_start','carrand_reference_m','saral_source_shift_m']}
    stats=dict(core_cells=target.size,source_bank_targets=int(sel.sum()),source_grade_targets=len(gy),native_bank_grade_overlap=int(inbank.sum()),fixed_inner_bank_cells=int(core.sum()),wet_cells=int(wet.sum()),water_ids=np.unique(a['carrand_water_feature_id'][wet]).tolist(),native_grade_representation_difference_m=error,reference_ceiling_headroom_error_m=headroom_error,plain_mean_controls_in_core=int(a['saral_mean_control'].sum()),source_changes_from_radius_correction_m=difference)
    checks={k:bool(v) for k,v in checks.items()};write_new_json(report,dict(passed=all(checks.values()),checks=checks,measurements=stats,scope='Fresh source fields with accepted native geometry. This core contains no genuine held lake-plain controls: their current calibration is bound, but full-system mean migration is not proven here. Serialized design holds must still be consumed by the actual driver and downstream fits.'))

if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker))
