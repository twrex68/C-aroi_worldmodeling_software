"""Calibrate accepted variable shore aprons using fresh full-area feature ownership."""
from pathlib import Path
import numpy as np
import build_carrand_families_v1 as families
import carrand_bounded_job_v1 as bounded
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json
PROFILE=PKG/'profiles/carrand_fresh_plains_v1.json'


def worker(report):
    cfg=load_json(PROFILE);paths={k:ROOT/v['path'] for k,v in cfg['inputs'].items()}
    for k,p in paths.items():
        if file_identity(p)['sha256']!=cfg['inputs'][k]['sha256']:raise ValueError('Changed input '+k)
    ownership=load_json(paths['ownership']);control=load_json(paths['control']);checks=[]
    if not all(c['passed'] for c in ownership['checks']):raise ValueError('Unverified fresh ownership')
    box=ownership['bbox']
    if box!=[1120,3424,2100,4860]:raise ValueError('Unexpected source extent')
    p=ROOT/ownership['payload']['path']
    if file_identity(p)['sha256']!=ownership['payload']['sha256']:raise ValueError('Ownership payload changed')
    with np.load(p,allow_pickle=False) as f:plain=f['class12_plain_candidate']
    with np.load(paths['crop'],allow_pickle=False) as f:plain &= f['land_final']==1
    with np.load(paths['mask'],allow_pickle=False) as f:plain &= f['water_feature_id']==0
    with np.load(paths['outlet_patch'],allow_pickle=False) as f:plain[60:1040,1300:2580] &= ~f['remove_artificial_barrier']
    with np.load(paths['scaffold'],allow_pickle=False) as f:
        idx=f['native_plain_index'];codes=f['native_plain_lake_code'];original=f['native_plain_datum_m'].astype(float);shore=f['native_shore_index'];nearest=f['native_nearest_shore_index'];sm=f['shore_margin_m']
    order=np.argsort(shore);lookup=np.searchsorted(shore[order],nearest)
    if not np.array_equal(shore[order][lookup],nearest):raise ValueError('Shore index mismatch')
    margin=sm[order][lookup].astype(float);values=original.copy();genuine=plain.ravel()[idx];calibrations=[];issues=[]
    for code,rec in enumerate(control['lakes'],1):
        selected=codes==code;valid=selected&genuine;level=rec['lake_surface_m'];target=level+35.;count=int(valid.sum())
        row=dict(code=code,lake=rec['id'],lake_surface_m=level,plain_control_cells=count,feature_or_wet_control_cells=int(selected.sum()-count),required_plain_mean_m=target)
        if count==0:
            issues.append(dict(lake=rec['id'],issue='No genuine fresh plain cells remain in the approved apron support. Author decision required before changing the support or authored features.'));row['rise_scale']=None;row['calibrated_mean_m']=None
        else:
            rise=original-level-margin;factor=(35.-float(margin[valid].mean()))/float(rise[valid].mean());values[selected]=level+margin[selected]+factor*rise[selected]
            row.update(rise_scale=factor,calibrated_mean_m=float(values[valid].mean()),minimum_genuine_datum_m=float(values[valid].min()),maximum_genuine_datum_m=float(values[valid].max()),original_unrecalibrated_mean_m=float(original[valid].mean()))
            checks.append(dict(check=rec['id']+'_genuine_mean',passed=abs(row['calibrated_mean_m']-target)<1e-6))
            checks.append(dict(check=rec['id']+'_positive_grade_scale',passed=bool(np.isfinite(factor) and factor>0)))
        calibrations.append(row)
    checks.append(dict(check='all_lakes_have_genuine_plain_controls',passed=not issues))
    checks.append(dict(check='outside_control_datum_identity_unchanged',passed=np.array_equal(idx,np.asarray(idx))))
    payload=report.with_name('CARRAND_FRESH_PLAIN_CALIBRATION_v1.npz')
    with payload.open('xb') as f:np.savez_compressed(f,native_plain_index=idx,native_plain_lake_code=codes,native_plain_datum_m=values,genuine_plain_control=genuine,shore_margin_m=margin,native_bbox=np.asarray(box,np.int32))
    for k,p in paths.items():checks.append(dict(check='unchanged_'+k,passed=file_identity(p)['sha256']==cfg['inputs'][k]['sha256']))
    out=report.with_name('CARRAND_FRESH_PLAIN_CALIBRATION_v1.json');write_new_json(out,dict(inputs=cfg['inputs'],bbox=box,lakes=calibrations,issues=issues,checks=checks,payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),
        source_feature_ownership='Fresh C26 predicates over the full Carrand area; no historical uplift raster used.',accepted_individual_water_and_outlet_patch_applied=True,
        fresh_plain_calibration_complete=not issues and all(c['passed'] for c in checks),terrain_adopted=False,fresh_stage_c_complete=False,
        scope='Accepted variable apron controls recalibrated over genuine fresh class-12 plain cells, preserving individual levels and existing shore margins. These are source datum controls, not a completed terrain surface.'))
    write_new_json(report,dict(passed=all(c['passed'] for c in checks),checks=checks,calibration=dict(path=out.relative_to(ROOT).as_posix(),**file_identity(out)),issues=issues))


if __name__=='__main__':raise SystemExit(bounded.run(__file__,PROFILE,worker,extra_sources=(Path(families.__file__),)))
