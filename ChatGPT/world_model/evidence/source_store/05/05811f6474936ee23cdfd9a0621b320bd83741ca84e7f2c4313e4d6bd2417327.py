"""Verify extended source values and correct inherited pre-extension summaries."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from inspect_carrand_driver_preparation_v3 import KEYS,assemble
from carrand_saral_terrain_reader_v14 import SaralSystemTerrain


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    source=load_json(bound(cfg['inputs']['regional_source']));assert source['passed']
    with np.load(bound(source['payload']),allow_pickle=False) as f:a={k:f[k] for k in f.files}
    b=source['native_bbox'];parent=load_json(bound(source['previous_source']));pb=parent['native_bbox'];cut=pb[3]-pb[2]
    with np.load(bound(parent['payload']),allow_pickle=False) as f:
        checks={k+'_parent_values_exact':np.array_equal(a[k][:,:cut],f[k],equal_nan=True) for k in f.files if k!='native_bbox'}
    original=load_json(bound(cfg['inputs']['northern_source']));n=assemble(original);nb=original['native_bbox']
    overlap=[max(b[0],nb[0]),min(b[1],nb[1]),max(b[2],nb[2]),min(b[3],nb[3])]
    left=(slice(overlap[0]-b[0],overlap[1]-b[0]),slice(overlap[2]-b[2],overlap[3]-b[2]))
    right=(slice(overlap[0]-nb[0],overlap[1]-nb[0]),slice(overlap[2]-nb[2],overlap[3]-nb[2]))
    for k in KEYS:checks[k+'_entire_northern_overlap_exact']=np.array_equal(a[k][left],n[k][right],equal_nan=True)
    del n
    terrain=SaralSystemTerrain(bound(cfg['inputs']['terrain']));yy,xx=np.mgrid[pb[0]:pb[1],pb[3]:b[3]];y,x=yy.ravel(),xx.ravel();parts=[]
    for i in range(0,len(y),257):parts.append(terrain.sample_native(y[i:i+257],x[i:i+257]))
    z={k:np.concatenate([q[k] for q in parts]).reshape(yy.shape) for k in ('kind','water_m','solid_m','bank_contributors','bank_core','valley_grade_applied')}
    checks.update(additional_water_mask_exact=np.array_equal(a['wet'][:,cut:],z['kind']==1),
        additional_island_mask_exact=np.array_equal(a['island'][:,cut:],z['kind']==2),
        additional_bank_mask_exact=np.array_equal(a['saral_native_bank_active'][:,cut:],z['bank_contributors']>0),
        additional_inner_bank_mask_exact=np.array_equal(a['saral_native_inner_bank'][:,cut:],z['bank_core']&(z['bank_contributors']>0)),
        additional_valley_mask_exact=np.array_equal(a['saral_native_valley_active'][:,cut:],z['valley_grade_applied']))
    inv=load_json(bound(cfg['inputs']['land_inventory']));assert inv['passed']
    with np.load(bound(inv['payload']),allow_pickle=False) as f:
        target=np.full(a['z_start'].shape,np.nan)
        for name,key in (('valley','target_m'),('bank','bank_target_m')):
            ix=f['approved_'+name+'_native_index'];target[ix//8192-b[0],ix%8192-b[2]]=f['approved_'+name+'_'+key]
    active=np.isfinite(target);core=a['saral_native_inner_bank'];fixed=a['fixed'];wet=a['wet']
    checks.update(all_native_land_references_exact=np.array_equal(a['carrand_reference_m'][active],target[active]),
        all_inner_bank_heights_exact=np.array_equal(a['z_start'][core],target[core]),
        all_inner_banks_protected=bool(a['driver_protect'][core].all()),
        inner_banks_never_water_outlets_or_owned=not bool((core&(a['effective_water']|a['driver_outlets']|a['saved_own'])).any()),
        all_water_held_as_outlets=bool(a['driver_protect'][wet].all() and a['driver_outlets'][wet].all()),
        fixed_mask_exact=np.array_equal(fixed,wet|a['island']|core))
    dom=~a['driver_protect']&(a['u_shape']>0)&(np.isin(a['cls'],(4,5,6,11))|a['lem_extra'])
    corrected=dict(source_domain_cells_in_buffer=int(dom.sum()),unrelated_buffer_source_cells=int((dom&~a['saved_own']).sum()),
        shared_prior_source_cells=(overlap[1]-overlap[0])*(overlap[3]-overlap[2]),
        source_tile_bytes=sum(r['payload']['bytes'] for r in source['source_tiles']))
    corrections={k:dict(inherited=source[k],correct=value) for k,value in corrected.items() if source[k]!=value}
    cp=report.parent/'CARRAND_REGION121_EXTENDED_SOURCE_VERIFIED_v1.json'
    write_new_json(cp,dict(passed=all(checks.values()),checks={k:bool(v) for k,v in checks.items()},inputs=cfg['inputs'],
        native_bbox=b,complete_source_cells=a['z_start'].size,movable_source_cells=int(a['saved_own'].sum()),
        corrected_metadata=corrected,metadata_corrections=corrections,
        source_arrays_changed=False,source_and_saddle_numerics_invalidated=False,
        scope='All original values and the entire newly enlarged northern overlap verified independently. A different physical-query batch checks the extension. All native land targets and fixed-routing semantics rechecked. These corrected summaries supersede four inherited pre-extension summary values in the bound source record; its arrays, geometry inputs and saddle results remain unchanged.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=cp.relative_to(ROOT).as_posix(),**file_identity(cp))))
