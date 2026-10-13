"""Verify full source equations and save every required missing context sample."""
import copy
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from verify_carrand_context_land_v2 import verify_land
from verify_carrand_fit_fields_v3 import source_samples


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():assert file_identity(ROOT/r['path'])['sha256']==r['sha256']
    plan=load_json(bound(cfg['inputs']['plan']));assert plan['passed']
    context=load_json(bound(cfg['inputs']['postfit_context']))
    with np.load(bound(context['payload']),allow_pickle=False) as f:
        ids=f['texture_uncovered_index'];owners=f['owners']
        assert not owners.ravel()[ids].any()
        del owners
    with np.load(bound(plan['payload']),allow_pickle=False) as f:assert np.array_equal(ids,f['native_index'])
    expected={t['id']:t for p in plan['parts'] for t in p['tiles']}
    verify_cfg=copy.deepcopy(cfg)
    for key in ('native_bank_control','native_valley_control'):
        r=cfg['inputs'][key];verify_cfg['inputs'][key]=dict(path=r['path'],**file_identity(ROOT/r['path']))
    rows=[];seen=np.zeros(len(ids),bool);out={};checks={};tile_number=np.zeros(len(ids),np.int32)
    yi,xi=ids//8192,ids%8192
    for pair in cfg['parts']:
        receipt=load_json(bound(pair['receipt']));part=load_json(bound(pair['control']))
        assert receipt['passed'] and not receipt['changed'] and receipt['accounting']['active_processes']==0
        assert receipt['result']['control']==pair['control'] and part['passed'] and part['inputs']['plan']==cfg['inputs']['plan']
        for row in part['tiles']:
            wanted=expected.pop(row['id']);b=row['bbox'];assert b==wanted['bbox']
            with np.load(bound(row['payload']),allow_pickle=False) as f:a={k:f[k] for k in f.files}
            fields=[k for k,v in a.items() if v.ndim==2]
            assert np.array_equal(a['native_bbox'],b)
            a.update(wet=a['carrand_selected_water'],island=a['carrand_island_active'],fixed=a['saral_design_fixed'],effective_water=a['carrand_effective_water'])
            domain=~a['driver_protect']&(a['u_shape']>0)&(np.isin(a['cls'],(4,5,6,11))|a['lem_extra'])
            a['post_saddle_domain']=domain
            land_checks,counts=verify_land(verify_cfg,a,b,[row])
            assert all(land_checks.values()),(row['id'],[k for k,v in land_checks.items() if not v])
            use=(yi>=b[0])&(yi<b[1])&(xi>=b[2])&(xi<b[3]);y,x=yi[use]-b[0],xi[use]-b[2]
            assert use.sum()==wanted['required_cells'] and not seen[use].any()
            for k in fields:
                values=a[k][y,x]
                if k not in out:out[k]=np.empty(len(ids),values.dtype)
                assert out[k].dtype==values.dtype
                out[k][use]=values
            if 'pre_saddle_growth_candidate' not in out:out['pre_saddle_growth_candidate']=np.zeros(len(ids),bool)
            out['pre_saddle_growth_candidate'][use]=domain[y,x]
            tile_number[use]=len(rows)+1;seen[use]=True
            rows.append(dict(id=row['id'],bbox=b,payload=row['payload'],required_cells=int(use.sum()),checks=land_checks,
                physical_control_counts=counts,required_growth_candidates=int(domain[y,x].sum())))
            print(row['id'],int(use.sum()),'required source cells verified',flush=True)
    assert not expected and seen.all()
    checks.update(all_missing_indices_once=True,all_complete_source_equations_and_physical_controls=all(all(r['checks'].values()) for r in rows),
        all_missing_values_finite=bool(np.isfinite(out['z_start']).all() and np.isfinite(out['carrand_reference_m']).all()),
        all_required_shore_floors_met=bool((out['z_start']>=out['carrand_minimum_land_height_m']-.002).all()))
    payload=report.parent/'CARRAND_TEXTURE_MISSING_SOURCE_v1.npz'
    with payload.open('xb') as f:np.savez_compressed(f,native_index=ids,tile_number=tile_number,**out)
    checks['output_within_budget']=payload.stat().st_size<120*1048576
    dest=report.parent/'CARRAND_TEXTURE_SOURCE_VERIFIED_v1.json'
    unique,counts=np.unique(out['cls'],return_counts=True)
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],parts=cfg['parts'],tiles=rows,
        payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),required_cells=len(ids),
        required_source_growth_candidates=int(out['pre_saddle_growth_candidate'].sum()),
        required_protected_cells=int(out['driver_protect'].sum()),required_water_cells=int(out['carrand_selected_water'].sum()),
        required_island_cells=int(out['carrand_island_active'].sum()),required_upland_cells=int((out['upl_type']>0).sum()),
        source_class_counts={str(int(k)):int(v) for k,v in zip(unique,counts)},
        full_source_coverage_complete=True,actual_raw_and_fitted_context_exported=False,whole_fits_complete=False,
        scope='All missing texture source samples saved with complete current-datum source equations, independent physical sampling and native land target checks. Pre-saddle growth eligibility is reported, not silently excluded. This closes source coverage only; ordered preparation, actual raw/fitted context and numerical texture application remain.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
