"""Bind independently verified preparation inputs and source-table fallback."""
def worker(report,profile):
    import numpy as np
    from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
    from launch_carrand_scoped_worker_v5 import bound
    def identity(p):return dict(path=p.relative_to(ROOT).as_posix(),**file_identity(p))
    def legacy(r):
        p=ROOT/r['path'];i=file_identity(p);assert i['sha256']==r['sha256'];return p
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    spatial=load_json(bound(cfg['inputs']['spatial_contexts']));geo=load_json(bound(cfg['inputs']['geometry_verified']));stamp=load_json(bound(cfg['inputs']['stamp_verified']));noise=load_json(bound(cfg['inputs']['noise_verified']));saddle=load_json(bound(cfg['inputs']['saddle_verified']))
    assert spatial['passed'] and spatial['all_local_spatial_gates_passed'] and geo['passed'] and stamp['passed'] and noise['passed'] and saddle['passed']
    assert geo['inputs']['spatial_contexts']==noise['inputs']['spatial_contexts']==cfg['inputs']['spatial_contexts']
    assert stamp['inputs']['geometry_verified']==cfg['inputs']['geometry_verified'] and stamp['global_current_stamp_mask_equal_original']
    assert saddle['inputs']['candidate']==spatial['inputs']['candidate']
    binding=load_json(bound(cfg['inputs']['source_binding']));regions=load_json(legacy(binding['inputs']['regions']))
    br=load_json(bound(cfg['inputs']['region_bindings']))['regions']
    fallback=[k for k,v in br.items() if v.get('sheet')=='lp'];mapping=[]
    for row in regions['regions']:
        d=load_json(legacy(row['source']));r=d['region'];i=row['source_index']
        assert fallback[i-1]==row['id']==r['id'] and r['source_index']==i and r['upl_group']==40000+i
        assert not br[row['id']].get('province_kinds') and not r['reg'].get('province_kinds')
        assert r['reg']['kind']==br[row['id']]['kind']
        assert d['inputs']['bindings']['sha256']==cfg['inputs']['region_bindings']['sha256']
        mapping.append(dict(region=row['id'],index=i,group=40000+i,kind=br[row['id']]['kind'],source=row['source']))
    assert len(mapping)==len(fallback)==8
    bygeo={r['initial_region']:r for r in geo['regions']};bynoise={r['initial_region']:r for r in noise['regions']}
    rows=[]
    for row in spatial['regions']:
        label=row['initial_region'];g=bygeo[label];n=bynoise[label];sp=load_json(bound(row['control']))
        assert row['payload']==g['payload']==n['payload'] and row['geometry']==g['geometry']==n['geometry']
        assert g['native_bbox']==n['native_bbox']==row['native_bbox'] and all(g['checks'].values())
        assert not sp['failed_preparation_checks'] and len(n['noises'])==11
        with np.load(bound(row['payload']),allow_pickle=False) as f:
            initial=int(f['saved_own'].sum());owned=int(f['candidate_growth_own'].sum())
        assert owned==row['owned_cells']
        dest=report.parent/('CARRAND_GROWTH_PREPARATION_INPUT_%03d_v1.json'%label)
        checks=dict(original_source_and_saddles_independently_verified=True,all_local_spatial_checks=True,independent_donor_geometry=True,whole_required_island_group_maxima=True,global_current_density_equivalence=True,all11_noise_operands_verified=True,original_region_table_fallback_proven=True)
        d=dict(passed=True,checks=checks,initial_region=label,native_bbox=row['native_bbox'],core_bbox=row['core_bbox'],payload=row['payload'],geometry=row['geometry'],spatial_source=row['control'],independent_geometry=cfg['inputs']['geometry_verified'],independent_saddle_source=cfg['inputs']['saddle_verified'],initial_owned_cells=initial,owned_cells=owned,ownership_rule='On disk saved_own remains initial; adapter exposes candidate_growth_own as computation saved_own and separately retains initial_saved_own.',noises=n['noises'])
        write_new_json(dest,d)
        rows.append(dict(row,context=identity(dest),initial_owned_cells=initial,noises=n['noises'],spatial_checks=checks,spatial_context_complete=True,water_completion=None,preparation_inputs_complete=True,full_driver_prepared=False))
    assert sum(r['owned_cells'] for r in rows)==1377734 and sum(r['initial_owned_cells'] for r in rows)==1374641 and len(rows)==52
    dest=report.parent/'CARRAND_GROWTH_PREPARATION_INPUTS_v1.json'
    write_new_json(dest,dict(passed=True,inputs=cfg['inputs'],regions=rows,source_region_mapping=mapping,original_table_fallback_mapping_verified=True,province_blend_needed=False,initial_owned_cells=1374641,owned_cells=1377734,preparation_inputs_complete=True,full_driver_prepared=False,new_erosion_admitted=False,scope='Source, saddle, spatial, original global operands and exact source-table fallback bound for52 contexts. No native numerical outputs or erosion admission implied.'))
    write_new_json(report,dict(passed=True,control=identity(dest)))
