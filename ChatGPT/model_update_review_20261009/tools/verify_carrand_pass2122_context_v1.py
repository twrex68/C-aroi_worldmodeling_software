"""Verify every exported context field and independent physical/source equations."""
import hashlib
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from verify_carrand_context_land_v2 import verify_land


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    plan=load_json(bound(cfg['inputs']['plan']));doc=load_json(bound(cfg['inputs']['candidate']))
    assert plan['passed'] and doc['passed'] and all(doc['checks'].values()) and doc['inputs']['plan']==cfg['inputs']['plan']
    assert len(doc['tiles'])==2 and [(r['id'],r['bbox']) for r in doc['tiles']]==[(r['id'],r['bbox']) for r in plan['tiles']]
    outer,inner=doc['tiles'];b=outer['bbox'];ib=inner['bbox'];shape=(b[1]-b[0],b[3]-b[2])
    s=(slice(ib[0]-b[0],ib[1]-b[0]),slice(ib[2]-b[2],ib[3]-b[2]))
    with np.load(bound(outer['payload']),allow_pickle=False) as f:a={k:f[k] for k in f.files}
    with np.load(bound(inner['payload']),allow_pickle=False) as f:other={k:f[k] for k in f.files}
    assert a.keys()==other.keys();checks={}
    for k,v in a.items():
        if k=='native_bbox':continue
        assert v.shape==shape and v.dtype==other[k].dtype,k
        checks[k+'_independent_enclosing_exports_exact']=np.array_equal(v[s],other[k],equal_nan=True)
    assert all(checks.values()),[k for k,v in checks.items() if not v]
    a.update(fixed=a['saral_design_fixed'],wet=a['carrand_selected_water'],island=a['carrand_island_active'],effective_water=a['carrand_effective_water'])
    a['saved_own']=np.zeros(shape,bool)
    a['post_saddle_domain']=~a['driver_protect']&(a['u_shape']>0)&(np.isin(a['cls'],(4,5,6,11))|a['lem_extra'])
    physical,counts=verify_land(cfg,a,b,[outer]);checks.update(physical)
    held=load_json(bound(cfg['inputs']['held_passes']))
    with np.load(bound(held['payloads']['provisional']),allow_pickle=False) as f:prov=f['provisional_held_pass_component'][b[0]:b[1],b[2]:b[3]]
    with np.load(bound(held['payloads']['remap']),allow_pickle=False) as f:labels=f['provisional_to_final'][prov]
    mask=np.isin(a['cls'],(7,9)) & a['driver_protect'] & ~a['pass_col']
    expected=[r['label'] for r in plan['held_pass_dependencies']];assert expected==[21,22]
    checks.update(exact_original_held_pass_masks=np.array_equal(mask,np.isin(labels,expected)),only_registered_passes_present=set(np.unique(labels))=={0,21,22},
        complete_registered_pass_cells=int(mask.sum())==sum(r['cells'] for r in plan['held_pass_dependencies'])==1816,no_erosion_ownership=not a['saved_own'].any(),finite_heights=bool(np.isfinite(a['z_start']).all()))
    assert all(checks.values()),[k for k,v in checks.items() if not v]
    payload=report.parent/'CARRAND_PASS2122_SOURCE_CONTEXT_v1.npz'
    with payload.open('xb') as f:np.savez_compressed(f,**a)
    fields={k:dict(shape=list(v.shape),dtype=v.dtype.str,sha256=hashlib.sha256(memoryview(np.ascontiguousarray(v)).cast('B')).hexdigest()) for k,v in a.items()}
    with np.load(payload,allow_pickle=False) as f:
        checks['all_saved_source_arrays_exact']=set(f.files)==set(a) and all(np.array_equal(f[k],v,equal_nan=True) and f[k].dtype==v.dtype for k,v in a.items())
    dest=report.parent/'CARRAND_PASS2122_SOURCE_CONTEXT_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},inputs=cfg['inputs'],
        initial_region=plan['initial_region'],native_bbox=b,native_shape=list(shape),alternate_export_bbox=ib,fields=fields,
        source_tiles=doc['tiles'],complete_source_cells=a['z_start'].size,movable_source_cells=0,
        source_domain_cells_in_buffer=int(a['post_saddle_domain'].sum()),physical_controls=counts,
        held_pass_dependencies=plan['held_pass_dependencies'],payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),
        source_context_only=True,source_ownership_stage='none_context_only',full_driver_prepared=False,terrain_grown=False,
        saddle_heights_applied=False,whole_fits_complete=False,
        scope='All source fields agree in independently exported enclosing windows; independent physical/source equations, land targets, separate lake identities and complete original held-pass mask checked. No erosion ownership. Original pass geometry, global-noise saddle application and final fitting remain separate.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
